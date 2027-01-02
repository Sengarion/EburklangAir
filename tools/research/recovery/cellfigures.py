# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""Figures of docs/GAIN_CELL_STUDY.md from fold_*.json. cellfigures.py [FOLDER]; without FOLDER docs/figures."""
from fold import *
from cellgain import gain
from dips import line, V
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
import matplotlib.ticker as mt
INK, SOFT, GRID, BLUE, ORANGE = "#191919", "#666666", "#e4e4e4", "#257de0", "#f47230"
plt.rcParams.update({"font.family": ["DejaVu Sans"], "font.size": 10.5, "text.color": INK, "axes.edgecolor": GRID, "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": SOFT, "axes.grid": True, "grid.color": GRID, "axes.axisbelow": True, "lines.linewidth": 2, "xtick.major.size": 0, "ytick.major.size": 0, "savefig.dpi": 150, "svg.fonttype": "none"})
def bare(a): [a.spines[s].set_visible(False) for s in ("top", "right", "left")]
def get(u, c, rest): f = LAB / f"fold_{u}{c}_{rest}.json"; return json.loads(f.read_text()) if f.exists() else None
if __name__ == "__main__":
    OUT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "docs/figures"; C = (("363", 1), ("363", 2), ("362", 1))
    # 1 improvement in recordings left out, one dot each
    fig, ax = plt.subplots(1, 3, figsize=(10.5, 3.7), sharey=True); M = (("B4_schem", "one FET,\nall free"), ("D4_first1", "two FETs"), ("GE_first1_third.05", "two FETs,\nsignal moves\nthem"), ("H4_schem", "free curve"))
    for a, (u, c) in zip(ax, C):
        for k, (m, n) in enumerate(M):
            if (r := get(u, c, m)) is None or not r["folds"]: continue
            old = dict(zip(r["names"], r["released"])); y = [100 * (1 - f["score"]["recovery"] / old[f["out"]]["recovery"]) for f in r["folds"]]; a.bar(k, np.mean(y), .55, color=ORANGE if m[0] in "DG" else BLUE, alpha=.9); a.plot([k] * len(y), y, "o", ms=6, color=INK, mec="white", mew=1); a.annotate(f"{np.mean(y):.0f}", (k, max(max(y), 0)), xytext=(0, 6), textcoords="offset points", ha="center")
        bare(a); a.axhline(40, color=SOFT, lw=1, ls=(0, (4, 3))); a.axhline(0, color=SOFT, lw=1); a.set_title(f"{u}, channel {c}"); a.set_xticks(range(len(M)), [n for _, n in M], fontsize=8.5); a.grid(False, axis="x")
    ax[0].set_ylabel("Recovery error removed, %"); ax[0].text(-.4, 41.5, "limit 40%", color=SOFT, fontsize=9); ax[0].set_ylim(0, 75); fig.tight_layout(); fig.savefig(OUT / "cell_improvement.png"); plt.close(fig)
    # 2 where the two FETs start: attenuation over the detector's level, steady: the voltage scale differs between fits, so the gate is given in units of the detector's gain
    fig, ax = plt.subplots(1, 2, figsize=(10, 4), sharey=True); v = np.linspace(-.3, 3.5, 400)
    for a, c in zip(ax, (1, 2)):
        for m, col, n in ((None, BLUE, "0.1.0, one start"), ("D4_first1", ORANGE, "two FETs")):
            r = get("363", c, m) if m else None; q = numbers("363", c)
            if r: S = Setup("363", c, r["model"], r["start"], r["options"]); q, e, _, _ = S.model(np.array(r["z"]))
            else: e = neutral(q)
            s = q[NAMES.index("sense4")]; x = v / s * 1000; g = gain(q, e, 3, v); a.plot(x, g, color=col, label=n)
            if r:
                for st, t in ((q[NAMES.index("start4")] - e[0], "FET 1 starts"), (q[NAMES.index("start4")], "FET 2 starts")): a.axvline(st / s * 1000, color=SOFT, lw=1, ls=(0, (4, 3))); a.text(st / s * 1000 + (.5 if "2" in t else -.5), 0 if "2" in t else -46, t, color=SOFT, fontsize=9, ha="left" if "2" in t else "right", va="center")
        bare(a); a.set_title(f"363, channel {c}, band 4"); a.set_xlabel("Gate voltage over the detector's gain, x 1000"); a.set_xlim(0, 60); a.set_ylim(-50, 2); a.xaxis.set_major_formatter(mt.StrMethodFormatter("{x:.0f}")); a.yaxis.set_major_formatter(lambda x, _: f"{x:g}".replace("-", "\u2212"))
    ax[0].set_ylabel("Gain of the cell, dB"); ax[1].legend(frameon=False, loc="upper right"); fig.tight_layout(); fig.savefig(OUT / "cell_law.png"); plt.close(fig)
    # 3 knots and made-up hardware
    fig, ax = plt.subplots(1, 3, figsize=(11, 3.8), sharey=True); K = [("", "14")] + [(f"_knots{k}", str(k)) for k in (10, 20, 28)] + [(f"_shift{s}", "") for s in ("-0.25", "0.25", "0.5")] + [("_cubic1", "")]
    for a, c in zip(ax, (1, 2)):
        for i, (k, n) in enumerate(K):
            if r := get("363", c, f"both_schem_old{k}"): a.plot(V, line(r, r["z"])[-1], color=BLUE, lw=1.4, alpha=.55)
        a.set_title(f"363, channel {c}: other knots")
    for f, col, n in (("none", SOFT, "0.1.0 itself"), ("detector", BLUE, "another detector"), ("signal", "#84b9f3", "signal-dependent FET"), ("twofets", ORANGE, "two FETs")):
        if r := get("363", 1, f"both_010_old_fake{f}"): ax[2].plot(V, line(r, r["z"])[-1], color=col, label=n)
    ax[2].set_title("Made-up hardware"); ax[2].legend(frameon=False, fontsize=9)
    for a in ax: bare(a); a.axhline(0, color=SOFT, lw=1); a.set_xlabel("Gate voltage from the released start, V"); a.xaxis.set_major_formatter(lambda x, _: f"{x:g}".replace("-", "\u2212"))
    ax[0].set_ylabel("Change of the cell's gain, dB"); fig.tight_layout(); fig.savefig(OUT / "cell_dips.png"); plt.close(fig)
