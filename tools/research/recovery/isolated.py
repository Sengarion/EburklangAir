# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""The test of docs/GAIN_CELL_STUDY.md, part 1: what the left-out recording holds can't reach the fit of its fold."""
from fold import *
if __name__ == "__main__":
    P = cf.ThreadPoolExecutor(14); I = load_items("363", 1, True); S = Setup("363", 1, "both", "schem", {}); W = WEIGHT(True, 2); out = I[1]; train = [i for i in I if i is not out]; f = lambda: fit(S, train, W, True, P, 3)
    a, ia = f(); before = out.score(down(S.out(a, out.up), 4))["recovery"]; out.hear(np.random.default_rng(1).normal(0, .05, len(out.t.hw))); b, ib = f(); after = out.score(down(S.out(b, out.up), 4))["recovery"]
    print("numbers the same bit for bit:", np.array_equal(a, b), "| losses the same:", ia == ib, f"| score of the left-out recording {before:.3f} > {after:.3f} dB (has to change)")
