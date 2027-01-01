# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""release() against the exact solution of R440, D408 and Q409 (H5, N3). After loop.py."""
from loop import *
from matched import window
if __name__ == "__main__":
    T = takes(); P = cf.ThreadPoolExecutor(5); O = pickle.load(open(LAB / "loop.pkl", "rb")); key = lambda t: f"{t.u} {t.c} {t.name}"
    print("Current out of C406, band 4, uA: released | exact | exact with Q409's voltage moving with its current; slope, uA/V")
    for u, c in GROUPS:
        for e in (0.0, 0.4, 1.0):
            v = e + np.linspace(.02, 1.8, 90); out = np.empty(270); tool.lab_give(ptr(np.ascontiguousarray(numbers(u, c), float)), 3, e, ptr(v), ptr(out), 90); g = out.reshape(-1, 3) * 1e6; d = np.gradient(g, v, axis=0); k = [np.argmin(np.abs(v - e - s)) for s in (.3, .6, .8, 1.0, 1.2, 1.5)]
            print(f"  {u} ch{c} emitter {e:.1f} V; v2 - emitter .3 .6 .8 1.0 1.2 1.5:", "  ".join("/".join(f"{x:.1f}" for x in g[i]) for i in k), "| slopes", "  ".join(f"{d[i, 0]:.0f}/{d[i, 1]:.0f}" for i in k[1:]), f"| largest difference {np.max(np.abs(g[:, 1] - g[:, 0])):.1f} uA at {v[np.argmax(np.abs(g[:, 1] - g[:, 0]))] - e:.2f} V")
    def one(t):
        o = O[key(t)]["R"]; G = o["G"]; w = window(t); y, log = t.run(log=True); row = {"exact": measure(t, t.run(solver=1), G), "exact, Q409": measure(t, t.run(solver=2), G)}
        n = min(len(w), len(log["d"])); a = (w[:n] > 0)[:, None] & (log["d"][:n] < 0); s = np.maximum(-log["d"][:n], 0); q = t.q; dn = q[NAMES.index("down")]; i440 = np.minimum(s, dn) / 47e3; left = log["i0"][:n] - i440
        return row, [float((left[:, b][a[:, b]] <= 1e-7).mean()) for b in (2, 3)], [float((left[:, b][a[:, b]] < 5e-6).mean()) for b in (2, 3)]
    Z = list(P.map(one, T)); print("\nN3, share of the time after falls in which Q409 is cut off in the model, %, bands 3 and 4; and with less than 5 uA to spare")
    for g in GROUPS: z = [z for t, z in zip(T, Z) if (t.u, t.c) == g]; print("  ", *g, " ".join(f"{100 * np.mean([x[1][b] for x in z]):.1f}" for b in (0, 1)), "|", " ".join(f"{100 * np.mean([x[2][b] for x in z]):.1f}" for b in (0, 1)))
    print("\nWith the exact solution: change of the lateness, ms (RMS over falls, 5-18 kHz), its correlation with the error, and RMS of lateness and recovery error, released > exact")
    for g in GROUPS:
        for v in ("exact", "exact, Q409"):
            a = np.concatenate([O[key(t)]["R"]["late"][1:].ravel() for t in T if (t.u, t.c) == g]); b = np.concatenate([z[0][v]["late"][1:].ravel() for t, z in zip(T, Z) if (t.u, t.c) == g]); m = np.isfinite(a) & np.isfinite(b); d = (b - a)[m]
            print(f"  {g[0]} ch{g[1]} {v:12s} {rms(d):.2f} ms (mean {d.mean():+.2f}, largest {np.abs(d).max():.1f}), correlation {np.corrcoef(d, a[m])[0, 1]:+.2f} | lateness {rms(a[m]):.2f} > {rms(b[m]):.2f} ms | recovery", f"{np.mean([O[key(t)]['R']['recovery'] for t in T if (t.u, t.c) == g]):.3f} > {np.mean([z[0][v]['recovery'] for t, z in zip(T, Z) if (t.u, t.c) == g]):.3f} dB")
