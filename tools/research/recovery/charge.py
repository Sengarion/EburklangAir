# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""charge.py UNIT:CHANNEL [NAME ...]: where the error after a sudden rise sits (docs/CHARGING_362_STUDY.md). Training recordings only. For 0.1.0 and each fit of fold.py (the middle of fold_*.json):
mean and RMS error in dB over range and time after the rise; with -v also by level before and after. A positive mean: the model is louder, so it has turned the band down too little."""
from network import *
BIN = np.array([1, 2, 3, 4, 6, 8, 10, 12, 16, 22, 30, 40]); NAMES8 = ("170-700", "700-2k", "2-5k", "5-8k", "8-10k", "10-12k", "12-15k", "15-18k")
class Rise:
    def __init__(s, t):
        a = jumps(t.x); s.a = a[a + 41 * 44 + 10 < len(t.x)]; e = (BIN * 44.1).astype(int); s.cut = lambda P: 10 * np.log10(np.diff(P[:, s.a[:, None] + e], axis=2) + 1e-12); s.before = np.array([lev(t.x[p - 573:p - 132]) for p in s.a]); s.after = np.array([lev(t.x[p + 44:p + 530]) for p in s.a])
        l = np.array([[lev(t.x[p + u:p + v]) for u, v in zip(e, e[1:])] for p in s.a]); s.ok = (np.maximum.accumulate(np.abs(l - l[:, :1]), 1) < 8)[None]; hw = s.cut(power8(t.hw)); s.hw = hw + LOST8[:, None, None]; s.ok = s.ok & (hw > -62)
    def error(s, y): return np.where(s.ok, s.cut(power8(y)) - s.hw, np.nan)
def grid(E, f): return "\n".join(f"    {n:8s}" + " ".join(f"{v:+6.2f}" if np.isfinite(v) else "     ." for v in r) for n, r in zip(NAMES8, f(E)))
if __name__ == "__main__":
    import warnings; warnings.simplefilter("ignore"); baseline(); wordy = "-v" in sys.argv; (u, c), names = sys.argv[1].split(":"), [a for a in sys.argv[2:] if a != "-v"]; c = int(c); T = takes([(u, c, n) for n in TRAINING[u, c]]); J = [Rise(t) for t in T]
    zero = Setup(u, c, "control", "010", {}); sets = {"0.1.0": (zero, zero.z0)} | {n: load(f"{u}{c}_{n}")[1:] for n in names}; P = cf.ThreadPoolExecutor(8); b, a = (np.concatenate([getattr(j, k) for j in J]) for k in ("before", "after"))
    print(f"{u} ch{c}: {len(b)} rises, before {np.round(np.sort(b)).astype(int).tolist()}, after {np.round(np.sort(a)).astype(int).tolist()} dBFS\n    ms      " + " ".join(f"{v:>3d}-{w:<2d}" for v, w in zip(BIN, BIN[1:])))
    for n, (S, z) in sets.items():
        E = np.concatenate(list(P.map(lambda q: q[1].error(down(S.out(z, q[0].up), 4)), zip(T, J))), 1); print(f"{n}: RMS 2 to 12 ms, above 5 kHz {rms(E[3:, :, 1:7]):.3f}, below {rms(E[:3, :, 1:7]):.3f}; 12 to 40 ms {rms(E[3:, :, 7:]):.3f}, {rms(E[:3, :, 7:]):.3f}\n  mean\n" + grid(E, lambda e: np.nanmean(e, 1)))
        if wordy:
            print("  RMS\n" + grid(E, lambda e: np.sqrt(np.nanmean(e ** 2, 1)))); cuts = np.quantile(a, (1 / 3, 2 / 3)); cb = np.median(b)
            for name, k in ((f"after below {cuts[0]:.0f}", a < cuts[0]), ("after between", (a >= cuts[0]) & (a < cuts[1])), (f"after above {cuts[1]:.0f}", a >= cuts[1]), (f"before below {cb:.0f}", b < cb), (f"before above {cb:.0f}", b >= cb)): print(f"  {name} ({k.sum()}): highs " + " ".join(f"{v:+5.2f}" for v in np.nanmean(E[3:, k], (0, 1))) + " | lows " + " ".join(f"{v:+5.2f}" for v in np.nanmean(E[:3, k], (0, 1))))
