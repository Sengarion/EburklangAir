# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""carried.py NAME ...: changes fitted in one channel (fold_*.json, the middle of its name), applied to the numbers of the unit's other channel and scored on that channel's training noise (docs/CHARGING_362_STUDY.md)."""
from network import *
def carried(n):
    r, S, z = load(n); u, c = r["unit"], 3 - r["channel"]; q0 = numbers(u, c); N = Setup(u, c, r["model"], r["start"], r["options"]) # z holds changes: factors, or differences where a number is added
    out = []
    for t in takes([(u, c, k) for k in TRAINING[u, c]]):
        R = Rec(t); y0 = down(cell_out(q0, neutral(q0), R.up), 4); R.released = R.t.pieces(power8(y0)); a, b = R.score(y0), R.score(down(N.out(z, R.up), 4)); out.append((1 - b["recovery"] / a["recovery"], *(b[k] - a[k] for k in ("recovery_low", "steady_low", "steady", "attack"))))
    m = np.mean(out, 0); print(f"{n:62s} to channel {c}: recovery {100 * m[0]:+.0f}% | below 5 kHz {m[1]:+.3f} {m[2]:+.3f} | steady {m[3]:+.3f} | attack {m[4]:+.3f}", flush=True)
if __name__ == "__main__": baseline(); [carried(n) for n in sys.argv[1:]]
