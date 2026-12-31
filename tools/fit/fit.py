# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""fit.py UNIT [seconds] : fit the encoder to channel 1 of a unit (362 or 363).
Fits level against time. Held out: 10 ms bursts, noise bursts, the validation and test splits, channel 2."""
import concurrent.futures as cf, json, sys, time
import pyarrow.parquet as pq
from scipy.optimize import least_squares
from model import *
from recordings import DATA, FS, RAW, db, phasor, probes, read

CONVERTER = 10 ** (0.29 / 20)              # converter loss, tools/measurement/characterise.py
EDGES = np.array([30, 170, 700, 2000, 5000, 10000, 20000])
FACTOR = 2

def bands(x):
    """Levels in dB, flat: 30-170 Hz from long frames, the rest from short ones. A 512-point frame has one
    bin below 170 Hz, whose random dips say nothing about the gain."""
    def level(n, edges):
        m = len(x) // n; X = np.abs(np.fft.rfft(x[:m * n].reshape(m, n) * np.hanning(n), axis=1)) ** 2 / n
        f = np.fft.rfftfreq(n, 1 / FS)
        return 10 * np.log10(np.stack([X[:, (f >= a) & (f < b)].sum(1) for a, b in zip(edges[:-1], edges[1:])], 1) + 1e-12)
    return np.concatenate([level(4096, EDGES[:2]).ravel(), level(512, EDGES[1:]).ravel()])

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

class Noise:
    def __init__(s, pin, pout, seconds, start=2.0):
        a, n = int(start * FS), int(FS * seconds); s.x = read(pin)[a:a + n]; hw = read(pout)[a:a + n] * CONVERTER
        s.target = bands(hw); s.ok = (s.target > -65) & (bands(s.x) > -72)
        s.low = len(s.x) // 4096; s.ok[:2] = False; s.ok[s.low:s.low + 100] = False
        s.weight = 2.0 / np.sqrt(s.ok.sum())
    def error(s, y): return (bands(y) - s.target)[s.ok]

def prepare(items):
    for i in items: i.up = resample_poly(i.x, FACTOR, 1)
    return items
def simulate(q, i): return i.error(resample_poly(run_up(q, i.up, FACTOR), 1, FACTOR)[:len(i.x)])

if __name__ == "__main__":
    unit, budget = sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 45
    ch = f"{unit}_ch1"; rows = probes(); began = time.time()
    items = prepare([Sine(r, ch, 30) for r in rows if r["probe_type"] == "sine_ramp"]
        + [Sine(r, ch, 2.6 if r["feature_length_ms"] == 1000 else 1.1) for r in rows if r["probe_type"] == "sine_burst" and r["feature_length_ms"] >= 100]
        + [Noise(a, b, 6) for a, b in split_files("train", unit)[:8]])
    pool = cf.ThreadPoolExecutor(7)
    def residuals(lp):
        return np.concatenate([e * i.weight for e, i in zip(pool.map(lambda i: simulate(np.exp(lp), i), items), items)])
    def jac(lp):
        h = 1e-3; P = [lp] + [lp + h * np.eye(len(lp))[k] for k in range(len(lp))]
        jobs = [[pool.submit(simulate, np.exp(p), i) for i in items] for p in P]
        R = [np.concatenate([j.result() * i.weight for j, i in zip(js, items)]) for js in jobs]
        return np.stack([(r - R[0]) / h for r in R[1:]], 1)
    lo, hi = np.log(START / 200), np.log(START * 200); lo[0], hi[0] = np.log(0.8), np.log(1.1)
    old = ROOT / f"tools/fit/params/{unit}.json"
    first = np.array(list(json.loads(old.read_text()).values())) if old.exists() else START
    best = [np.inf, np.clip(np.log(first), lo + 1e-6, hi - 1e-6)]
    class Done(Exception): pass
    def tracked(lp):
        r = residuals(lp); c = 2 * np.sum(np.sqrt(1 + r ** 2 / 1) - 1)
        if c < best[0]: best[:] = [c, lp.copy()]
        if time.time() - began > budget: raise Done
        return r
    try: least_squares(tracked, best[1], jac, bounds=(lo, hi), loss="soft_l1", x_scale=1.0, max_nfev=60); why = "converged"
    except Done: why = "time limit"
    q = np.exp(best[1])
    (ROOT / "tools/fit/params").mkdir(exist_ok=True)
    (ROOT / f"tools/fit/params/{unit}.json").write_text(json.dumps(dict(zip(NAMES, q.tolist())), indent=1) + "\n")
    print(unit, why, f"{time.time()-began:.0f} s cost {best[0]:.4f}", {n: float(f"{v:.4g}") for n, v in zip(NAMES, q)})
