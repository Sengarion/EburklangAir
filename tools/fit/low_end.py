# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""low_end.py UNIT [write] : fits the coupling of the whole signal and that of the band signals to channel 1 of a unit (362 or 363).
From the 40 Hz bursts as waveforms, and from gain and phase of the slow noise ramp between 40 and 200 Hz. Run fit.py afterwards."""
import json, sys
from fit import *
from scipy.signal import bilinear, lfilter
UNIT = sys.argv[1]; FILE = ROOT / f"tools/fit/params/{UNIT}.json"; NOW = json.loads(FILE.read_text()); KEYS = ("coupling", "couplingQ", "added")
def model(p, x): return run([{**NOW, **dict(zip(KEYS, np.abs(p)))}[n] for n in NAMES], x)
def highpass(x, f): return lfilter(*bilinear([1, 0], [1, 2 * np.pi * f], FS), x)
def delayed(x, d): n = 2 * len(x); X = rfft(x, n); return irfft(X * np.exp(-2j * np.pi * np.arange(len(X)) * d / n), n)[:len(x)]

class Burst:
    """The converters are two first-order high-passes, 0.77 and 1.44 Hz, from the recording without the hardware (left over: -69 dB). One before, one after: assumed."""
    def __init__(s, r, ch):
        n = int(0.9 * FS); x = read(r["audio_in_path"])[:n]; a = np.flatnonzero(np.abs(x) > 10 ** (-27 / 20))[0]
        s.x = highpass(x, 0.77); s.part = slice(a - 2000, a + 9000); s.target = read(r[f"encode_path_{ch}"])[:n] * 10 ** (LOSS[0] / 20)
    def error(s, p):
        y = highpass(model(p, s.x), 1.44); es = [(delayed(y, d) - s.target)[s.part] for d in np.arange(0.5, 2.01, 0.25)]
        return min(es, key=lambda e: np.sum(e ** 2)) / np.std(s.target[s.part])

class Steady:
    N, CENTRES, PARTS = 8192, (40, 50, 63, 80, 100, 125, 160, 200), ((3, 6), (9, 12), (15, 18), (20, 23), (26, 29))
    def __init__(s, r, ch):
        x = read(r["audio_in_path"]); s.x = heard(x); s.f = np.fft.rfftfreq(s.N, 1 / FS); s.X = s.spectra(x); s.target = s.transfer(read(r[f"encode_path_{ch}"])) / s.transfer(read(r["DA_AD_path"]))
        e = s.ratio([NOW[k] for k in KEYS])[4]; k = (s.f > 800) & (s.f < 12000); s.slope = np.angle(np.sum(e[k][1:] * np.conj(e[k][:-1]))) # the hardware's delay
    def spectra(s, y): return [np.fft.rfft(np.lib.stride_tricks.sliding_window_view(y[a * FS:b * FS], s.N)[::s.N // 4] * np.hanning(s.N)) for a, b in s.PARTS]
    def transfer(s, y): return np.array([(Y * np.conj(X)).sum(0) / (np.abs(X) ** 2).sum(0) for X, Y in zip(s.X, s.spectra(y))])
    def ratio(s, p): return s.transfer(model(p, s.x)) / s.target
    def error(s, p):
        e = s.ratio(p) * np.exp(-1j * s.slope * np.arange(len(s.f))); return np.concatenate([e[:, (s.f > c / 1.12) & (s.f < c * 1.12)].mean(1) for c in s.CENTRES]) - 1

if __name__ == "__main__":
    rows = probes(); sines = {int(r["feature_length_ms"]): r for r in rows if r["probe_type"] == "sine_burst" and r["frequency"] == 40}; noise = next(r for r in rows if r["probe_type"] == "mls_ramp")
    burst, steady = Burst(sines[100], f"{UNIT}_ch1"), Steady(noise, f"{UNIT}_ch1"); rms = lambda e: np.sqrt(np.mean(np.abs(e) ** 2))
    def residuals(p): b, e = burst.error(p)[::10], steady.error(p); return np.r_[b / np.sqrt(len(b)), e.real / np.sqrt(len(e)), e.imag / np.sqrt(len(e))]
    first = np.array([NOW[k] for k in KEYS]); p = np.abs(least_squares(residuals, first, diff_step=0.03, max_nfev=7).x)
    for name, q in (("now", first), ("fitted", p)): print(UNIT, name, dict(zip(KEYS, np.round(q, 2).tolist())), f"steady {100 * rms(steady.error(q)):.1f}%, burst {db(rms(burst.error(q))):.1f} dB")
    held = [("steady, channel 2", 100 * rms(Steady(noise, f"{UNIT}_ch2").error(p)), "%")] + [(f"{ms} ms burst, channel {c}", db(rms(Burst(sines[ms], f"{UNIT}_ch{c}").error(p))), " dB") for ms, c in ((100, 2), (10, 1), (1000, 1))]
    print("held out:", ", ".join(f"{n} {v:.1f}{u}" for n, v, u in held))
    if "write" in sys.argv: FILE.write_text(json.dumps({**NOW, **dict(zip(KEYS, np.round(p, 2).tolist()))}, indent=1) + "\n")
