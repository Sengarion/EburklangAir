# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""Attenuation of a fitted cell over the gate voltage, against the released one: does it fall steadily, and does two FETs' difference from the released law have the two dips? From fold_*.json."""
from fold import *
def gain(q, e, b, v): # volts of the gate, dB
    w0 = q[13] * q[14] / 13300; u = v - q[9 + b]; x = dict(zip(EXTRA, e)); f = lambda u, k, s: w0 * k * np.logaddexp(0, u / (q[14] * s)); w1, w2 = f(u + x["sep"] + x[f"sep{b + 1}"], x["k1"], x["s1"]), f(u, x["k2"], x["s2"] * (x["slant2"] if b == 1 else x["slant4"] if b == 3 else 1)); w2 = w2 / (1 + x["series"] * w2); r = 10e3 * x["r408"] if b == 1 else 47e3; z1, z2 = 3300 * w1 + 1, r * w2 + 1
    return 20 * np.log10(z1 / (z1 * z2 + 10e3 * (w1 * z2 + w2 * z1)))
if __name__ == "__main__":
    for f in sorted(LAB.glob("fold_*D*first1*.json")):
        r = json.loads(f.read_text())
        if r["model"] not in ("D", "D4", "DS") or "leave" in r["options"]: continue
        u, c = r["unit"], r["channel"]; S = Setup(u, c, r["model"], r["start"], r["options"]); q, e, _, _ = S.model(np.array(r["z"])); v = np.linspace(-1.5, 1, 251); b = 3; g = gain(q, e, b, v + numbers(u, c)[12]); g0 = gain(numbers(u, c), neutral(numbers(u, c)), b, v + numbers(u, c)[12]); d = g - g0; lows = [i for i in range(1, 250) if d[i] < d[i - 1] and d[i] <= d[i + 1]]
        print(f"{u} ch{c} {r['model']}: falls steadily {bool((np.diff(g) <= 1e-9).all())}; band 4 against the released law, dB at -1.0 -.75 -.5 -.35 -.15 0 .25 .5 .75 1:", " ".join(f"{np.interp(a, v, d):+.1f}" for a in (-1, -.75, -.5, -.35, -.15, 0, .25, .5, .75, 1)), "| lowest at", " ".join(f"{v[i]:+.2f} V ({d[i]:+.1f})" for i in lows))
