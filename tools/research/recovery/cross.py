# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""cross.py MODEL START [name=value]: one channel's gain cell and control path in the unit's other channel, whose own band gains, detector gains and starts stay as released plus the same shift (docs/GAIN_CELL_STUDY.md, reported); and how far the folds' numbers scatter."""
from fold import *
if __name__ == "__main__":
    m, st = sys.argv[1:3]; o = [a for a in sys.argv[3:]]; baseline(); P = cf.ThreadPoolExecutor(4); tag = "_".join([m, st] + [a.replace("=", "") for a in o])
    R = {c: json.loads((LAB / f"fold_363{c}_{tag}.json").read_text()) for c in (1, 2)}; S = {c: Setup("363", c, m, st, R[c]["options"]) for c in (1, 2)}
    for a, b in ((1, 2), (2, 1)):
        I = [Rec(t) for t in takes([("363", b, n) for n in TRAINING["363", b]])]; z = np.array(R[a]["z"]); zero = Setup("363", b, "control", "010", {}); rel = list(P.map(lambda i: down(zero.out(zero.z0, i.up), 4), I)); new = list(P.map(lambda i: down(S[b].out(z, i.up), 4), I))
        for i, y in zip(I, rel): i.released = i.t.pieces(power8(y))
        x = [(i.score(p), i.score(q)) for i, p, q in zip(I, rel, new)]; print(f"ch{a}'s changes in ch{b}: recovery", " ".join(f"{100 * (1 - q['recovery'] / p['recovery']):+.0f}" for p, q in x), "| steady", " ".join(f"{100 * (1 - q['steady'] / p['steady']):+.0f}" for p, q in x))
    for c in (1, 2):
        Z = [S[c].model(np.array(f["z"]))[3] for f in R[c]["folds"]]; v = S[c].model(np.array(R[c]["z"]))[3]; print(f"ch{c}, full fit (folds' range):", "  ".join(f"{k} {v[k]:.3g} ({min(z[k] for z in Z):.3g}-{max(z[k] for z in Z):.3g})" for k in v))
