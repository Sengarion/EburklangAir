# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""hybrid.py NAME ...: some bands from a fit of fold.py, the rest from 0.1.0, numbers as they are (docs/GATE_NETWORK_STUDY.md). Recovery error in each range, mean over the recordings of the fit itself."""
from network import *
NAMES_ = ["170-700", "700-2k", "2-5k", "5-20k", "attack", "steady", "low"]
def row(items, ys):
    R = []
    for i, y in zip(items, ys):
        E, S, _ = i.errors(y); E = np.where(i.ok, E, np.nan); s = i.score(y); R.append([rms(E[0]), rms(E[1]), rms(E[2]), s["recovery"], s["attack"], s["steady"], s["steady_low"]])
    return np.mean(R, 0)
if __name__ == "__main__":
    baseline(); print(" " * 46, " ".join(f"{a:>8s}" for a in NAMES_))
    for name in sys.argv[1:]:
        r, S, z = load(name); q0 = numbers(S.u, S.c_); items = [Rec(t) for t in takes([(S.u, S.c_, n) for n in TRAINING[S.u, S.c_]])]; P = cf.ThreadPoolExecutor(2)
        def out(bands): S.bands = bands; return list(P.map(lambda i: down(S.out(z, i.up), 4), items))
        base = row(items, list(P.map(lambda i: down(cell_out(q0, neutral(q0), i.up), 4), items))); print(f"{name:34s} {'0.1.0':11s}", " ".join(f"{a:8.3f}" for a in base))
        for b in ("1", "2", "3", "4", "12", "34", "234", "1234"): print(f"{'':34s} bands {b:5s}", " ".join(f"{a:+8.3f}" for a in row(items, out(b)) - base))
