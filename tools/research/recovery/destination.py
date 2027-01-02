# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""destination.py TAG ...: how the lateness in recordings left out depends on the level after the fall and the voltage before it, released and fitted (fold_*_TAG.json)."""
from fold import *
from matched import fit_, states
if __name__ == "__main__":
    T = [t for t in takes() if t.u == "363"]; P = cf.ThreadPoolExecutor(4); St = [states(t, l) if states.__code__.co_argcount > 1 else states(t) for t, l in zip(T, list(P.map(lambda t: t.run(log=True)[1], T)))]
    for tag in ["released"] + sys.argv[1:]:
        for u in ("363",):
            R = []
            for i, t in enumerate(T):
                f = json.loads((LAB / f"fold_{t.u}{t.c}_{tag if tag != 'released' else sys.argv[1]}.json").read_text()); l = np.array(f["released"][f["names"].index(t.name)]["late"] if tag == "released" else next(a for a in f["folds"] if a["out"] == t.name)["score"]["late"], float)
                R += [(St[i]["start"][j] * 10, t.goal[j] / 10, l[j], i) for j in range(len(l)) if np.isfinite(l[j])]
            R = np.array(R); c, e, _ = fit_(R[:, :2], [0, 1], R[:, 2], R[:, 3]); print(f"  363 {tag:22s} start {c[0]:+.2f}±{e[0]:.2f} ms per 0.1 V, destination {c[1]:+.2f}±{e[1]:.2f} ms per 10 dB, lateness RMS {rms(R[:, 2]):.2f}, mean {R[:, 2].mean():+.2f}")
