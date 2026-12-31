# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""distortion.py harmonics       : third and second harmonic on the slow sine ramps, hardware and model
distortion.py swing 5 10 20  : the third harmonic for several values of swing
distortion.py aliasing       : what the model folds back into the audible range at 1x to 8x, steady sines
distortion.py bursts         : the same for 4 ms bursts and two tones"""
import concurrent.futures as cf, json, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "fit"))
from fit import *
Q = {u: np.array([json.loads((ROOT / f"tools/fit/params/{u}.json").read_text())[n] for n in NAMES]) for u in ("362", "363")}
GRID = [-50, -42, -36, -30, -26, -22, -18, -14]; W = 22050

def ramps(): return [r for r in probes() if r["probe_type"] == "sine_ramp" and r["frequency"] < 6000]
def harmonic(y, x, f, k):
    """k-th harmonic against the fundamental at the levels of GRID, dB. NaN within 6 dB of the noise next to it."""
    a = lambda g: np.abs(phasor(y, g, W, W // 2)[1]); lx = db(phasor(x, f, W, W // 2)[1]); near = np.sqrt((a(k * f - 9.1) ** 2 + a(k * f + 9.1) ** 2) / 2)
    h = np.interp(GRID, lx, db(a(k * f) / a(f))); h[np.interp(GRID, lx, db(a(k * f) / near)) < 6] = np.nan; return h
show = lambda h: " ".join("    ." if np.isnan(v) else f"{v:5.0f}" for v in h)

def harmonics():
    print("dB below the fundamental; '.': not clear of the noise\ninput, dBFS peak          ", " ".join(f"{g:5d}" for g in GRID))
    for r in ramps():
        f = r["frequency"]; x = read(r["audio_in_path"]); y = {f"{u}_ch{c}": read(r[f"encode_path_{u}_ch{c}"]) for u in Q for c in "12"} | {f"model {u}": run(Q[u], x) for u in Q}
        y["converters"] = read(r["DA_AD_path"])
        for k in (3, 2, 5):
            if k * f < 20000:
                for n, s in y.items(): print(f"{f:5.0f} Hz, H{k} {n:12s}", show(harmonic(s, x, f, k)))

def swing(values):
    for u in Q:
        for r in ramps()[1:]:
            f = r["frequency"]; x = read(r["audio_in_path"]); print(f"{u}, {f:g} Hz    ", " ".join(f"{g:5d}" for g in GRID))
            for c in "12": print(f"  hardware ch{c}  ", show(harmonic(read(r[f"encode_path_{u}_ch{c}"]), x, f, 3)))
            for s in values: q = Q[u].copy(); q[NAMES.index("swing")] = s; print(f"  swing {s:5g}   ", show(harmonic(run(q, x), x, f, 3)))

def folded(q, k, level, factor, n=16384, use=(1, 1, 1, 1), model=None):
    """Loudest folded component and all of them together below 20 kHz, dB against the fundamental. The sine has a whole number of cycles in n samples,
    so harmonics below half the sample rate fall on multiples of k and anything else is folded."""
    t = np.arange(5 * n * factor); x = 10 ** (level / 20) * np.sin(2 * np.pi * k * t / (n * factor))
    X = np.abs(np.fft.rfft(run_up(q, x, factor, use)[-n * factor:])) if model is None else np.abs(np.fft.rfft(model(x)[-n:]))
    P = X[:int(20000 / FS * n)] ** 2; own = P[k]; P[0] = 0; P[np.arange(0, len(P), k)] = 0; return 10 * np.log10(P.max() / own + 1e-30), 10 * np.log10(P.sum() / own + 1e-30)

def aliasing():
    print("Folded into 20 Hz to 20 kHz, all together, dB against the fundamental (362 / 363)\ninput            ", "".join(f"{f}x".rjust(15) for f in (1, 2, 4, 8)))
    jobs = [(k, a) for k in (743, 1861, 3719, 5573, 6689) for a in (-40, -30, -20, -12, 0)]
    with cf.ThreadPoolExecutor(6) as pool:
        for (k, a), res in zip(jobs, pool.map(lambda j: [[folded(Q[u], *j, f)[1] for u in Q] for f in (1, 2, 4, 8)], jobs)):
            print(f"{k * FS / 16384:6.0f} Hz {a:4d} dBFS", "".join(f"{p:8.0f} /{r:5.0f}" for p, r in res))

def periodic(signal, factor, n=16384):
    """Four times n samples of a signal that repeats every n, with everything above 20 kHz taken out first: a recording has no more than that either."""
    X = rfft(signal(np.arange(16 * n) / (16 * n))) / 16; Y = np.zeros(n * factor // 2 + 1, complex); top = int(20000 / FS * n); Y[:top] = X[:top]
    return np.tile(irfft(Y, n * factor) * factor, 4)

def bursts():
    """Everything repeats 7 times in n samples, so true products lie on multiples of 7 in the spectrum. Folded ones don't: n isn't a multiple of 7."""
    n = 16384; tone = lambda k, t: np.sin(2 * np.pi * 7 * k * t)
    def burst(k, a, t):
        ms = (t * 7) % 1 * n / 7 / FS * 1000; g = np.clip(np.minimum(ms, 4 - ms) / 0.4, 0, 1); return a * (10 ** -1.5 + 0.5 - 0.5 * np.cos(np.pi * g)) * tone(k, t)
    S = {f"tones 15 + 17.5 kHz, {a} dBFS each": lambda t, a=a: 10 ** (a / 20) * (tone(796, t) + tone(929, t)) for a in (-30, -12)}
    S |= {f"4 ms at {k * 7 * FS / n / 1000:.0f} kHz, {a} dBFS, 30 dB up": lambda t, k=k, a=a: burst(k, 10 ** (a / 20), t) for k in (106, 266, 531, 796) for a in (-12, 0)}
    F = (1, 2, 4, 8, 16); print("Folded below 20 kHz, all together, dB against the whole signal (362 / 363)\n" + " " * 36 + "".join(f"{f}x".rjust(13) for f in F))
    def one(name):
        o = []
        for f in F:
            for u in Q: P = np.abs(rfft(run_up(Q[u], periodic(S[name], f), f)[-n * f:]))[:int(20000 / FS * n)] ** 2; total = P.sum(); P[::7] = 0; o.append(10 * np.log10(P.sum() / total + 1e-30))
        return o
    with cf.ThreadPoolExecutor(6) as pool:
        for name, o in zip(S, pool.map(one, S)): print(f"{name:36s}" + "".join(f"{o[i]:7.0f} /{o[i + 1]:4.0f}" for i in range(0, len(o), 2)))

if __name__ == "__main__":
    {"harmonics": harmonics, "swing": lambda: swing([float(v) for v in sys.argv[2:]]), "aliasing": aliasing, "bursts": bursts}[sys.argv[1]]()
