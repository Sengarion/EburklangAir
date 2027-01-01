# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""fit.py UNIT [seconds] : continue the fit of the encoder to channel 1 of a unit (362 or 363).
Fits level against time, with extra weight on attack and recovery, and the low end as gain, phase and waveform. Held out: channel 2, 1000 ms bursts, the validation and test splits."""
import os; os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import concurrent.futures as cf, json, sys, time
import pyarrow.parquet as pq
from scipy.optimize import least_squares
from scipy.signal import bilinear, butter, lfilter, sosfilt
from model import *
from recordings import DATA, FS, RAW, db, phasor, probes, read

LOSS = np.array([0.13, 0.13, 0.13, 0.13, 0.13, 0.15])   # converter loss in dB for each range of EDGES, tools/measurement/characterise.py
EDGES = np.array([30, 170, 700, 2000, 5000, 10000, 18000])
FACTOR = 4

def bands(x):
    """Levels in dB, flat: 30-170 Hz from long frames, the rest from short ones. A 512-point frame has one
    bin below 170 Hz, whose random dips say nothing about the gain."""
    def level(n, edges):
        m = len(x) // n; X = np.abs(np.fft.rfft(x[:m * n].reshape(m, n) * np.hanning(n), axis=1)) ** 2 / n
        f = np.fft.rfftfreq(n, 1 / FS)
        return 10 * np.log10(np.stack([X[:, (f >= a) & (f < b)].sum(1) for a, b in zip(edges[:-1], edges[1:])], 1) + 1e-12)
    return np.concatenate([level(4096, EDGES[:2]).ravel(), level(512, EDGES[1:]).ravel()])

def _cut():
    """What the converters take off above 18 kHz, dB by frequency, from the recording made without the hardware."""
    r = next(r for r in probes() if r["probe_type"] == "mls_ramp"); x, c = read(r["audio_in_path"]), read(r["DA_AD_path"]); n = 4096; w = np.hanning(n)
    power = lambda s: np.mean([np.abs(np.fft.rfft(s[i:i + n] * w)) ** 2 for i in range(20 * FS, 29 * FS, n // 2)], 0)
    f = np.fft.rfftfreq(n, 1 / FS); g = 10 * np.log10(power(c) / power(x)); g = np.minimum(g - np.mean(g[(f > 15000) & (f < 17500)]), 0); g[f < 17800] = 0; return f, g
CUT = _cut()
def cut_at(f): return np.interp(f, *CUT)
def heard(x, share=0.5):
    """The noise files go up to 22 kHz, but the hardware only got what the first converter let through. Assumed: half of the cut (in dB) is before it."""
    n = next_fast_len(len(x) + 4096, real=True); return irfft(rfft(x, n) * 10 ** (cut_at(np.fft.rfftfreq(n, 1 / FS)) * share / 20), n)[:len(x)]

def split_files(split, unit):
    t = pq.read_table(RAW / f"Metadata/Subsets/probes-362_363/{split}.parquet").to_pylist()
    return sorted((r["audio_in_path"], r["audio_out_path"]) for r in t if r["unit_id"] == unit and (RAW / r["audio_out_path"]).exists())

class Sine:
    def __init__(s, r, ch, seconds):
        f = s.f = r["frequency"]; n = int(FS * seconds); s.ramp = r["probe_type"] == "sine_ramp"
        s.win = 11025 if s.ramp else int(FS * max(2 / f, 0.001)); s.hop = 6615 if s.ramp else 88
        x = read(r["audio_in_path"])[:n]; s.x = x
        s.zx = phasor(x, f, s.win, s.hop)[1]
        s.target = db(phasor(read(r[f"encode_path_{ch}"])[:n], f, s.win, s.hop)[1] / phasor(read(r["DA_AD_path"])[:n], f, s.win, s.hop)[1])
        lev = db(s.zx); s.ok = lev > -62; s.ok[:3] = False
        if not s.ramp:                      # leave out frames that straddle a step: their gain is a mixture
            jump = np.abs(np.gradient(lev)) > 0.5; s.ok &= ~np.convolve(jump, np.ones(3), "same").astype(bool)
        s.weight = (3.0 if s.ramp else 1.0) / np.sqrt(s.ok.sum())
    def error(s, y): return (db(phasor(y, s.f, s.win, s.hop)[1] / s.zx) - s.target)[s.ok]

class Timing:
    """The first 10 ms of a burst and the first 60 ms after it (100 ms at 500 Hz), in 0.5 ms steps. Whole-recording scores hide these."""
    def __init__(s, r, ch):
        f = s.f = r["frequency"]; s.win = int(FS * max(2 / f, 0.001)); s.hop = 22; low = f <= 500
        x = read(r["audio_in_path"])[:int((1.1 if r["feature_length_ms"] < 1000 else 2.6) * FS)]; s.x = x; n = len(x)
        s.zx = phasor(x, f, s.win, s.hop)[1]; t = (np.arange(len(s.zx)) * s.hop + s.win / 2) / FS
        loud = db(s.zx) > -27; on = t[1:][loud[1:] & ~loud[:-1]][0]; off = t[1:][~loud[1:] & loud[:-1]][0]
        s.target = db(phasor(read(r[f"encode_path_{ch}"])[:n], f, s.win, s.hop)[1] / phasor(read(r["DA_AD_path"])[:n], f, s.win, s.hop)[1])
        s.recovery = (t > off + (0.010 if low else 0.005)) & (t < off + (0.1 if low else 0.06))
        s.attack = (t > on + (0.005 if low else 0.001)) & (t < min(on + 0.01, off - s.win / FS))
        s.ok = s.recovery | s.attack; s.weight = 2 / np.sqrt(s.ok.sum())
    def every(s, y): return db(phasor(y, s.f, s.win, s.hop)[1] / s.zx) - s.target
    def error(s, y): return s.every(y)[s.ok]

def _half():
    """Half of the converters' response, for one of the two: half the level in dB and half the phase, from the recording made without the hardware."""
    r = next(r for r in probes() if r["probe_type"] == "mls_ramp"); x, c = read(r["audio_in_path"]), read(r["DA_AD_path"]); n = 1 << 21
    X, C = rfft(x, n), rfft(c, n); ir = irfft(C * np.conj(X) / (np.abs(X) ** 2 + 1e-4 * np.mean(np.abs(X) ** 2)), n); ir = np.r_[ir[-1024:], ir[:1024]] * np.hanning(2048)
    H = rfft(np.roll(np.r_[ir, np.zeros(6144)], -1024)); phase = np.unwrap(np.angle(H)); top = np.argmax(np.arange(len(H)) * FS / 8192 > 21000); phase[top:] = phase[top]
    return np.sqrt(np.abs(H)) * np.exp(0.5j * phase)
HALF = _half()
def converter(x): # short signals only
    n = 8192
    if len(x) >= n - 2048: raise ValueError("too long for converter()")
    return irfft(rfft(x, n) * HALF, n)[:len(x)]

class Peak:
    """Peak level in the first 3 ms after a step up (one cycle at 40 Hz). Timing starts too late to see it.
    The converters are in it: their steep filter alone makes the first 0.3 ms at 18 kHz quieter."""
    def __init__(s, r, ch):
        x = read(r["audio_in_path"]); a = np.flatnonzero(np.abs(x) > 10 ** (-27 / 20))[0]; n = int(max(0.003, 1 / r["frequency"]) * FS)
        s.through = converter if r["frequency"] > 200 else lambda y: y * 10 ** (-LOSS[0] / 20) # a short piece says nothing about 40 Hz, where the converters only lose level
        s.x = converter(x[a - 3000:a + n + 1000]) if r["frequency"] > 200 else x[a - 3000:a + n + 1000]; s.part = slice(2990, 3000 + n); s.weight = 0.5; s.target = db(np.abs(read(r[f"encode_path_{ch}"])[a - 10:a + n]).max())
    def error(s, y): return np.array([db(np.abs(s.through(y)[s.part]).max()) - s.target])

class Third:
    """Third harmonic against the fundamental on the slow sine ramps, dB, where the hardware's is clear of the noise."""
    def __init__(s, r, ch):
        s.f = r["frequency"]; s.x = read(r["audio_in_path"]); w = s.w = 22050; hw = read(r[f"encode_path_{ch}"])
        a = lambda f: np.abs(phasor(hw, f, w, w // 2)[1]); s.target = s.level(hw); s.input = db(phasor(s.x, s.f, w, w // 2)[1])
        s.ok = db(a(3 * s.f) / np.sqrt((a(3 * s.f + 9.1) ** 2 + a(3 * s.f - 9.1) ** 2) / 2)) > 8
    def level(s, y): return db(phasor(y, 3 * s.f, s.w, s.w // 2)[1] / phasor(y, s.f, s.w, s.w // 2)[1])
    def error(s, y): return (s.level(y) - s.target)[s.ok]

def highpass(x, f): return lfilter(*bilinear([1, 0], [1, 2 * np.pi * f], FS), x)
def delayed(x, d): n = 2 * len(x); X = rfft(x, n); return irfft(X * np.exp(-2j * np.pi * np.arange(len(X)) * d / n), n)[:len(x)]

class LowBurst:
    """A 40 Hz burst as a waveform, in dB of error signal: 11.5% is as far off as 1 dB. The converters are two first-order high-passes,
    0.77 and 1.44 Hz, from the recording without the hardware (left over: -69 dB). One before, one after: assumed."""
    def __init__(s, r, ch):
        n = int(0.9 * FS); x = read(r["audio_in_path"])[:n]; a = np.flatnonzero(np.abs(x) > 10 ** (-27 / 20))[0]
        s.x = highpass(x, 0.77); s.part = slice(a - 2000, a + 9000); s.target = read(r[f"encode_path_{ch}"])[:n] * 10 ** (LOSS[0] / 20); s.weight = 1 / np.sqrt(1100)
    def error(s, y):
        y = highpass(y, 1.44); es = [(delayed(y, d) - s.target)[s.part] for d in np.arange(0.5, 2.01, 0.25)]
        return 8.7 * min(es, key=lambda e: np.sum(e ** 2))[::10] / np.std(s.target[s.part])

class LowSteady:
    """Gain and phase from 40 to 200 Hz on the slow noise ramp, at five levels, in dB of error signal. Nothing above 200 Hz is fitted to this recording."""
    N, CENTRES, PARTS = 8192, (40, 50, 63, 80, 100, 125, 160, 200), ((3, 6), (9, 12), (15, 18), (20, 23), (26, 29))
    def __init__(s, r, ch):
        x = read(r["audio_in_path"]); s.x = heard(x); s.f = np.fft.rfftfreq(s.N, 1 / FS); s.X = s.spectra(x)
        s.target = s.transfer(read(r[f"encode_path_{ch}"])) / s.transfer(read(r["DA_AD_path"])); s.weight = 1.5 / np.sqrt(2 * len(s.CENTRES) * len(s.PARTS))
    def spectra(s, y): return [np.fft.rfft(np.lib.stride_tricks.sliding_window_view(y[a * FS:b * FS], s.N)[::s.N // 4] * np.hanning(s.N)) for a, b in s.PARTS]
    def transfer(s, y): return np.array([(Y * np.conj(X)).sum(0) / (np.abs(X) ** 2).sum(0) for X, Y in zip(s.X, s.spectra(y))])
    def error(s, y):
        e = s.transfer(y) / s.target; k = (s.f > 800) & (s.f < 12000); slope = np.angle(np.sum(e[4][k][1:] * np.conj(e[4][k][:-1]))) # the hardware's delay
        e = e * np.exp(-1j * slope * np.arange(len(s.f))); e = 8.7 * (np.concatenate([e[:, (s.f > c / 1.12) & (s.f < c * 1.12)].mean(1) for c in s.CENTRES]) - 1); return np.r_[e.real, e.imag]

def timing(rows, ms, ch): return [Timing(r, ch) for r in rows if r["probe_type"] == "sine_burst" and r["frequency"] >= 500 and r["feature_length_ms"] == ms]
def peaks(rows, ch): return [Peak(r, ch) for r in rows if r["probe_type"] == "sine_burst" and r["feature_length_ms"] == 100]

class Noise:
    def __init__(s, pin, pout, seconds, start=2.0):
        a, n = int(start * FS), int(FS * seconds); s.x = heard(read(pin))[a:a + n]; hw = read(pout)[a:a + n]
        s.target = bands(hw) + np.r_[np.full(len(hw) // 4096, LOSS[0]), np.tile(LOSS[1:], len(hw) // 512)]; s.ok = (s.target > -65) & (bands(s.x) > -72)
        s.low = len(s.x) // 4096; s.ok[:2] = False; s.ok[s.low:s.low + 100] = False
        s.weight = 2.0 / np.sqrt(s.ok.sum())
    def error(s, y): return (bands(y) - s.target)[s.ok]

MS = np.array([0, 1, 2, 3, 4, 6, 8, 12]); BANDS = [butter(3, b, "band", fs=FS, output="sos") for b in zip(EDGES[1:-1], EDGES[2:])]
def jumps(x):
    """Where noise rises by 10 dB or more within 3 ms."""
    n = 44; l = 10 * np.log10(np.convolve(x ** 2, np.ones(n) / n, "valid")[::n] + 1e-12); out = []; last = -FS
    level = lambda y: 10 * np.log10(np.mean(y ** 2) + 1e-12)
    for a in np.flatnonzero(l[3:] - l[:-3] >= 9) * n:
        if a - last < 15 * n: continue
        b = a + 4 * n; after, before = level(x[b:b + 441]), level(x[max(a - 441, 0):a])
        if after - before < 10: continue
        last = a; p = a + np.argmax(np.convolve(x[a:b + n] ** 2, np.ones(8) / 8, "same") > 10 ** ((max(before, -70) + after) / 20))
        if p > FS // 5 and p + 600 < len(x): out.append(p)
    return np.array(out, int)
class Phase:
    """Gain and phase of the noise files at eight frequencies. Gain: at five levels, in dB. The ranges of Noise are so wide that too much at
    12 kHz and too little at 18 kHz cancel out there. The level of five bands in the first 12 ms after each jump, in dB. Phase: how the phase turns between loud and quiet passages. Compared with the loudest
    passages, the converters and the delay cancel out. In dB of error signal: 6.6 degrees are as far off as 1 dB."""
    N, CENTRES = 1024, np.array([2000, 3000, 4500, 6500, 9000, 12000, 15000, 17000])
    def __init__(s, pin, pout, seconds, start=2.0):
        a, n = int(start * FS), int(FS * seconds); s.x = heard(read(pin))[a:a + n]; X = s.spectra(s.x); hw = s.spectra(read(pout)[a:a + n])
        level = 10 * np.log10(np.sum(np.abs(X) ** 2, 1) / s.N ** 2 / 0.375 * 2 + 1e-12); s.groups = [(level > lo) & (level <= hi) for lo, hi in ((-60, -46), (-46, -39), (-39, -33), (-33, -27), (-20, 0))]
        f = np.fft.rfftfreq(s.N, 1 / FS); s.bins = [(f > c / 1.1) & (f < c * 1.1) for c in s.CENTRES]; s.X = X; full = [g.sum() > 40 for g in s.groups]
        s.ok = np.repeat(full[:4], len(s.CENTRES)) & full[4]; s.target = s.turn(hw); s.weight = 1.5 / np.sqrt(max(s.ok.sum(), 1))
        s.loss = np.interp(f, (EDGES[:-1] + EDGES[1:]) / 2, LOSS) - cut_at(f) / 2; s.all = np.repeat(full, len(s.CENTRES)); s.levels = s.gain(hw * 10 ** (s.loss / 20)); s.at = jumps(s.x); s.rises = s.rise(read(pout)[a:a + n]) + LOSS[1:, None, None]; s.clear = s.rises > -62; s.extra = 1 / np.sqrt(s.rises.size) / s.weight
    def spectra(s, x): return np.fft.rfft(np.lib.stride_tricks.sliding_window_view(x, s.N)[::s.N // 2] * np.hanning(s.N))
    def turn(s, Y):
        cross = [(Y[g] * np.conj(s.X[g])).sum(0) for g in s.groups]; loud = cross[4]
        return np.array([np.sum(c[b] * np.conj(loud[b])) for c in cross[:4] for b in s.bins])
    def gain(s, Y):
        cross = [(Y[g] * np.conj(s.X[g])).sum(0) / (np.abs(s.X[g]) ** 2).sum(0) if g.any() else np.ones(s.X.shape[1]) for g in s.groups]
        return np.array([np.mean(db(c[b])) for c in cross for b in s.bins])
    def rise(s, y):
        out = []
        for k in BANDS: e = np.r_[0, np.cumsum(sosfilt(k, y) ** 2)]; out.append(10 * np.log10(np.diff(e[s.at[:, None] + (MS * 44.1).astype(int)], axis=1) + 1e-12))
        return np.array(out)        # band, jump, part of MS
    def parts(s, y): Y = s.spectra(y); return (s.gain(Y) - s.levels)[s.all], np.degrees(np.angle(s.turn(Y) * np.conj(s.target)))[s.ok] / 6.6
    def error(s, y): return np.concatenate([e * k for e, k in zip(s.parts(y), (2 * np.sqrt(s.ok.sum() / s.all.sum()), 1))] + [((s.rise(y) - s.rises) * s.clear).ravel() * s.extra])

def prepare(items):
    for i in items: i.up = up(i.x, FACTOR)
    return items
def simulate(q, i):
    y = run_up(q, i.up, FACTOR)     # the phasors are narrow, so sines need no filter before every fourth sample is taken
    return i.error(y[::FACTOR] if isinstance(i, (Sine, Timing)) else down(y, FACTOR))

# Not fitted here. The swing comes from the third harmonic (tools/validation/distortion.py swing): fitted with the levels, it would pull them off.
FIXED = {"swing", "downBy1", "downBy2", "downBy3", "downBy4"}
LOW, HIGH = np.array([RANGES[n] for n in NAMES]).T
VOLTS = np.array([n.startswith(("start", "downBy")) for n in NAMES])      # may move by volts, everything else by a factor

def search(items, first, fitted, budget, began):
    """Changes the fitted ones of the numbers first until the items fit best. Returns the numbers, why it stopped, and the costs."""
    pool = cf.ThreadPoolExecutor(7)
    def full(z):
        change = np.zeros(len(first)); change[fitted] = z; return np.clip(np.where(VOLTS, first + change, first * np.exp(change)), LOW, HIGH)
    def residuals(z):
        return np.concatenate([e * i.weight for e, i in zip(pool.map(lambda i: simulate(full(z), i), items), items)])
    def jac(z):
        h = 1e-3; jobs = [[pool.submit(simulate, full(p), i) for i in items] for p in [z] + [z + h * e for e in np.eye(len(z))]]
        R = [np.concatenate([j.result() * i.weight for j, i in zip(js, items)]) for js in jobs]
        return np.stack([(r - R[0]) / h for r in R[1:]], 1)
    best = [np.inf, np.zeros(int(fitted.sum()))]; costs = []
    class Done(Exception): pass
    def tracked(z):
        r = residuals(z); costs.append(2 * np.sum(np.sqrt(1 + r ** 2) - 1))
        if costs[-1] < best[0]: best[:] = [costs[-1], z.copy()]
        if time.time() - began > budget: raise Done
        return r
    try: least_squares(tracked, best[1], jac, bounds=(-4, 4), loss="soft_l1", x_scale=0.3, ftol=1e-4, max_nfev=60); why = "converged"
    except Done: why = "time limit"
    return full(best[1]), why, costs, best[0]

if __name__ == "__main__":
    unit, budget = sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 45
    ch = f"{unit}_ch1"; rows = probes(); began = time.time()
    items = prepare([Sine(r, ch, 30) for r in rows if r["probe_type"] == "sine_ramp"]
        + [Sine(r, ch, 1.1) for r in rows if r["probe_type"] == "sine_burst" and r["feature_length_ms"] == 100]
        + timing(rows, 10, ch) + timing(rows, 100, ch) + peaks(rows, ch) + [Noise(a, b, 6) for a, b in split_files("train", unit)[:4]]
        + [Phase(a, b, 12) for a, b in split_files("train", unit)[:4]]
        + [LowSteady(r, ch) for r in rows if r["probe_type"] == "mls_ramp"] + [LowBurst(r, ch) for r in rows if r["probe_type"] == "sine_burst" and r["frequency"] == 40 and r["feature_length_ms"] == 100])
    fitted = np.array([n not in FIXED and n != {"362": "roll", "363": "idle"}[unit] for n in NAMES])     # the 362's roll is the schematic's: C403 with 6.45k. The 363 shows no limit, and its circuit is unknown.
    q, why, costs, least = search(items, np.array(values(unit)), fitted, budget, began); save(unit, dict(zip(NAMES, q.tolist())))
    print(unit, why, f"{time.time()-began:.0f} s, cost {costs[0]:.4f} to {least:.4f} in {len(costs)} steps", {n: float(f"{v:.4g}") for n, v in zip(NAMES, q)})
