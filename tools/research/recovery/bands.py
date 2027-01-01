# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""Does the lateness belong to band 3, band 4 or both (H6)? Each range's error is split by what each band does to the coherent sum there. After loop.py."""
from loop import *
from matched import fit_, states
if __name__ == "__main__":
    T = takes(); P = cf.ThreadPoolExecutor(5); O = pickle.load(open(LAB / "loop.pkl", "rb")); key = lambda t: f"{t.u} {t.c} {t.name}"
    def one(t):
        y, log = t.run(log=True); b = t.pieces(power(y)); S = np.stack([(t.pieces(power(t.run(mode=1, table=only(c, TENTH)))) - b) / .1 for c in range(4)], -1)
        r = t.row(t.at[:, None] + (TIME * 44.1).astype(int)); C = 20 * np.log10(np.stack([log["cell"][r + k] for k in range(-8, 8)]).mean(0)); return S, np.gradient(C, TIME, axis=1), states(t, log)
    Z = list(P.map(one, T)); print("How much each band moves each range, dB per dB, after falls (mean), bands 1-4 | the recovery's speed, dB/ms")
    for r in range(6): print(f"  {RANGE[r][0] // 1000:2d}-{RANGE[r][1] // 1000:2d} kHz", " ".join(f"{np.mean([np.nanmean(z[0][r, :, :, b]) for z in Z]):+.2f}" for b in range(4)))
    print("\nLateness by range, ms: mean ± standard error over recordings, RMS; and per 10 dB of destination")
    for u in ("362", "363"):
        M = []
        for r in range(6):
            m = np.array([np.nanmean(O[key(t)]["R"]["late"][r]) for t in T if t.u == u]); M.append(m); rows = [(St["start"][k] * 10, t.goal[k] / 10, l, i) for i, (t, (_, _, St)) in enumerate(zip(T, Z)) if t.u == u for k, l in enumerate(O[key(t)]["R"]["late"][r]) if np.isfinite(l)]; R = np.array(rows); c, e, _ = fit_(R[:, :2], [0, 1], R[:, 2], R[:, 3])
            print(f"  {u} {RANGE[r][0] // 1000:2d}-{RANGE[r][1] // 1000:2d} kHz {m.mean():+.2f} ± {m.std(ddof=1) / np.sqrt(len(m)):.2f}, RMS {rms(R[:, 2]):.2f}; destination {c[1]:+.2f}±{e[1]:.2f}, start {c[0]:+.2f}±{e[0]:.2f}")
        d = M[1] - M[5]; print(f"  {u} 5-8 minus 15-18 kHz, per recording: {d.mean():+.2f} ± {d.std(ddof=1) / np.sqrt(len(d)):.2f} ms")
    print("\nA shift for band 3 and one for band 4, fitted to all ranges from 5 kHz of each fall, against one shift for both: error left, dB; then what each band's shift depends on")
    for u in ("362", "363"):
        res, rows = [], []
        for i, (t, (S, g, St)) in enumerate(zip(T, Z)):
            if t.u != u: continue
            E = O[key(t)]["R"]["E"]
            for k in range(len(t.at)):
                e = E[1:, k]; m = np.isfinite(e)
                if m.sum() < 20: continue
                A = -np.stack([S[1:, k, :, b] * g[k, :, b] for b in range(4)], -1)[m]; e = e[m]; one_ = A.sum(1, keepdims=True); two = np.c_[A[:, 2], A[:, 3]]; s1, s2 = (np.linalg.lstsq(a, e, rcond=None)[0] for a in (one_, two))
                if np.linalg.norm(one_) < .5: continue
                res.append((rms(e), rms(e - one_ @ s1), rms(e - two @ s2), *s2, np.corrcoef(two.T)[0, 1])); rows.append((St["start"][k] * 10, t.goal[k] / 10, i))
        R, W = np.array(res), np.array(rows); print(f"  {u}: {len(R)} falls, error {rms(R[:, 0]):.3f} > one shift {rms(R[:, 1]):.3f} > two shifts {rms(R[:, 2]):.3f}; shifts of band 3 {rms(R[:, 3]):.1f} ms, band 4 {rms(R[:, 4]):.1f} ms, correlation between them {np.corrcoef(R[:, 3], R[:, 4])[0, 1]:+.2f}; the two columns correlate {np.median(R[:, 5]):+.2f}")
        for b, n in ((3, "band 3"), (4, "band 4")): k = np.abs(R[:, b]) < 15; c, e, r2 = fit_(W[k][:, :2], [0, 1], R[k, b], W[k][:, 2]); print(f"    {n}: start {c[0]:+.2f}±{e[0]:.2f}, destination {c[1]:+.2f}±{e[1]:.2f} ms per 10 dB, R2 {r2:+.2f}")
