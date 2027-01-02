# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""Where the fitted curves of part 1 and 2 have their lows and highs (docs/GAIN_CELL_STUDY.md), for every number and position of knots, every fold and the made-up hardware."""
from fold import *
V = np.linspace(-1.4, .9, 461)
def line(r, z):
    S = Setup(r["unit"], r["channel"], r["model"], r["start"], r["options"]); t = S.curve(np.array(z)); return [20 * np.log10(np.interp((V + 2) * 64, np.arange(512), t[b])) for b in ((0, 3) if S.split else (3,))]
def turns(d, size=.15): # lows and highs that stand out by 0.15 dB on both sides
    out, last, up_ = [], 0, None
    for i in range(1, len(d)):
        if up_ is None: up_ = d[i] > d[0] if abs(d[i] - d[0]) > size else None; last = i if up_ is not None else last; continue
        if (d[i] > d[last]) == up_ and d[i] != d[last]: last = i
        elif abs(d[i] - d[last]) > size: out.append(("high" if up_ else "low", V[last], d[last])); up_, last = not up_, i
    return out
if __name__ == "__main__":
    for f in sorted(LAB.glob("fold_*old*.json")):
        r = json.loads(f.read_text())
        if r["model"] != "both": continue
        for which, z in [("all", r["z"])] + [("without " + a["out"], a["z"]) for a in r["folds"]]:
            for part, d in zip(("bands 1, 2", "bands 3, 4") if int(r["options"].get("split", 0)) else ("",), line(r, z)): print(f"{r['unit']} ch{r['channel']} {r['start']} {' '.join(f'{a}={b}' for a, b in r['options'].items() if a != 'threads')} {which} {part}: " + "  ".join(f"{k} {v:+.2f} V {g:+.1f}" for k, v, g in turns(d)))
