# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""wiki_figures.py [FOLDER] : draws the figures of the wiki from the plugin's own engine (wiki_figures.cpp), about 5 s.
FOLDER is where they go, for example the images folder of a clone of the wiki; without it docs/wiki/images, where the guide's master pages are kept."""
import pathlib, subprocess, sys, tempfile
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
HERE = pathlib.Path(__file__).resolve().parent; OUT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parents[1] / "docs/wiki/images"; OUT.mkdir(parents=True, exist_ok=True)
with tempfile.TemporaryDirectory() as t:
    subprocess.run(["clang++", "-std=c++20", "-O2", str(HERE / "wiki_figures.cpp"), "-o", t + "/figures"], check=True)
    rows = [l.split() for l in subprocess.run([t + "/figures"], check=True, capture_output=True, text=True).stdout.splitlines()]
def line(kind, *key): r = [list(map(float, x[1:])) for x in rows if x[0] == kind and [float(v) for v in x[1:1 + len(key)]] == list(key)]; return [x[-2] for x in r], [x[-1] for x in r]
INK, SOFT, GRID, STEPS = "#191919", "#666666", "#e4e4e4", ("#6aabf1", "#257de0", "#0e3d7e")
plt.rcParams.update({"font.family": ["DejaVu Sans"], "font.size": 11, "text.color": INK, "axes.edgecolor": GRID, "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": SOFT,
                     "axes.grid": True, "grid.color": GRID, "grid.linewidth": 1, "axes.axisbelow": True, "lines.linewidth": 2, "lines.solid_capstyle": "round", "xtick.major.size": 0, "ytick.major.size": 0, "savefig.dpi": 160})
def bare(a): [a.spines[s].set_visible(False) for s in ("top", "right", "left")]

fig, axes = plt.subplots(2, 3, figsize=(10, 6), sharey=True); axes = axes.ravel()
for m, name in enumerate(("Full", "Air", "Air Smooth", "Presence", "Silk")):
    a = axes[m]; bare(a); a.set_title(name, loc="left", fontsize=12, fontweight="bold")
    for dbfs, c in zip((-50, -35, -20), STEPS): a.plot(*line("mode", m, dbfs), color=c, label=f"{dbfs} dBFS".replace("-", "\u2212"))
    a.set_xscale("log"); a.set_xlim(40, 18000); a.set_ylim(-6, 20); a.set_yticks(range(-6, 19, 6)); a.set_xticks([100, 1000, 10000], ["100 Hz", "1 kHz", "10 kHz"]); a.minorticks_off(); a.axhline(0, color=SOFT, lw=1)
for a in (axes[0], axes[3]): a.set_ylabel("Lift, dB")
axes[5].axis("off"); axes[5].legend(*axes[0].get_legend_handles_labels(), loc="center left", frameon=False, title="Input level, peak", alignment="left")
fig.tight_layout(); fig.savefig(OUT / "modes.png"); plt.close(fig)

fig, a = plt.subplots(figsize=(7.5, 4)); bare(a)
for g, c in zip((-12, 0, 12), STEPS): a.plot(*line("level", g), color=c, label=f"{g:+d} dB".replace("-", "\u2212").replace("+0", "0"))
a.set(xlabel="Input level, dBFS peak", ylabel="Lift at 5 kHz, dB", xlim=(-60, 0), ylim=(0, 12)); a.set_yticks(range(0, 13, 3)); a.legend(frameon=False, title="Calibration", alignment="left", loc="upper right"); fig.tight_layout(); fig.savefig(OUT / "calibration.png"); plt.close(fig)

fig, a = plt.subplots(figsize=(7.5, 4)); bare(a); a.axvspan(0, 100, color="#f3f3f3", lw=0); a.text(50, 11.2, "loud: \u221220 dBFS", ha="center", color=SOFT); a.text(170, 11.2, "quiet: \u221250 dBFS", ha="center", color=SOFT)
for m, (name, c) in enumerate((("Vintage", "#257de0"), ("Modern", "#f47230"))): a.plot(*line("burst", m), color=c, label=name)
a.set(xlabel="Time, ms", ylabel="Lift at 5 kHz, dB", xlim=(-20, 240), ylim=(0, 12)); a.set_yticks(range(0, 13, 3)); a.legend(frameon=False, loc="lower right"); fig.tight_layout(); fig.savefig(OUT / "burst.png"); plt.close(fig)
for k in ("mode", "level", "burst"): print(k, sum(r[0] == k for r in rows), "points")
for m in range(5): print("mode", m, "lowest", [round(min(line("mode", m, d)[1]), 1) for d in (-50, -35, -20)], "highest", [round(max(line("mode", m, d)[1]), 1) for d in (-50, -35, -20)])
for m in (0, 1): t, g = line("burst", m); print("burst", m, [(round(a), round(b, 1)) for a, b in zip(t, g) if round(a, 1) in (-10, 2, 5, 99, 102, 110, 120, 130, 140, 160, 200)])
