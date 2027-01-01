# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""Tables and figures of docs/RECOVERY_MECHANISM.md from the results in EBURKLANGAIR_LAB. figures.py [FOLDER]; without FOLDER docs/figures."""
from bound import *
from matched import fit_, states
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
INK, SOFT, GRID, BLUE, ORANGE = "#191919", "#666666", "#e4e4e4", "#257de0", "#f47230"
plt.rcParams.update({"font.family": ["DejaVu Sans"], "font.size": 10.5, "text.color": INK, "axes.edgecolor": GRID, "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": SOFT, "axes.grid": True, "grid.color": GRID, "axes.axisbelow": True, "lines.linewidth": 2, "xtick.major.size": 0, "ytick.major.size": 0, "savefig.dpi": 150, "axes.titlelocation": "left", "axes.titlesize": 11})
def bare(a): [a.spines[s].set_visible(False) for s in ("top", "right", "left")]
def load_(n): d = {}; [d.update(json.loads(f.read_text())) for u, c in GROUPS for f in (LAB / f"joint_{n}_{u}{c}.json", LAB / f"joint_{n}_long_{u}{c}.json") if f.exists()]; return d   # the longer fit, where there is one
if __name__ == "__main__":
    OUT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "docs/figures"; O = pickle.load(open(LAB / "loop.pkl", "rb")); N, _ = pickle.load(open(LAB / "steady.pkl", "rb")); T = takes(); P = cf.ThreadPoolExecutor(6); key = lambda t: f"{t.u} {t.c} {t.name}"; logs = list(P.map(lambda t: t.run(log=True)[1], T)); St = [states(t, l) for t, l in zip(T, logs)]
    V = ["control_released", "curve_released", "both_released", "both_schematic", "control_released_bursts", "curve_released_bursts", "both_released_bursts", "both_schematic_bursts"]; J = {v: load_(v) for v in V}
    print("What the lateness depends on, in recordings left out: ms per 0.1 V of starting voltage, per 10 dB of destination; RMS"); D_ = {}
    for u in ("362", "363"):
        for v in ["released"] + V:
            R = []
            for i, t in enumerate(T):
                if t.u != u or (u, t.c) == ("362", 2) or v != "released" and f"{u} {t.c}" not in J[v]: continue
                L = np.array(O[key(t)]["R"]["late"][1:] if v == "released" else J[v][f"{u} {t.c}"]["rows"][[o.name for o in T if (o.u, o.c) == (t.u, t.c)].index(t.name)]["late"], float); l = np.nanmean(L, 0); R += [(St[i]["start"][j] * 10, t.goal[j] / 10, l[j], i) for j in range(len(l)) if np.isfinite(l[j])]
            if not R: continue
            R = np.array(R); c, e, _ = fit_(R[:, :2], [0, 1], R[:, 2], R[:, 3]); D_[u, v] = R; print(f"  {u} {v:24s} start {c[0]:+.2f}±{e[0]:.2f}, destination {c[1]:+.2f}±{e[1]:.2f}, RMS {rms(R[:, 2]):.2f}, mean {R[:, 2].mean():+.2f}")
    minus = lambda a: a.xaxis.set_major_formatter(lambda x, _: f"{x:g}".replace("-", "\u2212"))
    # 1 steady and recovery error at the same gate voltage
    fig, ax = plt.subplots(1, 2, figsize=(10, 4), sharey=True); B = np.arange(-1.3, .9, .15)
    for a, u in zip(ax, ("362", "363")):
        sx, se, rx, re_ = [], [], [], []
        for i, t in enumerate(T):
            if t.u != u or t.c != 1: continue
            s = next(s for s in N if (s.u, s.c, s.name) == (t.u, t.c, t.name)); sx.append(s.x[4][:, 3]); se.append(np.nanmean(s.error[:, 3:], 1))
            for j, p in enumerate(t.at): rx.append(logs[i]["gate"][t.row(p + (TIME * 44.1).astype(int)), 3] - t.q[12]); re_.append(np.nanmean(O[key(t)]["R"]["E"][3:, j], 0))
        for x, e, c, n in ((np.concatenate(sx), np.concatenate(se), BLUE, "steady sound"), (np.concatenate(rx), np.concatenate(re_), ORANGE, "recovery, 4 to 80 ms after a fall")):
            m = [(b + .075, np.nanmean(e[k]), np.nanstd(e[k]) / np.sqrt(k.sum() / 4)) for b in B if (k := (x >= b) & (x < b + .15) & np.isfinite(e)).sum() > 9]; m = np.array(m); a.fill_between(m[:, 0], m[:, 1] - m[:, 2], m[:, 1] + m[:, 2], color=c, alpha=.15, lw=0); a.plot(*m[:, :2].T, color=c, marker="o", ms=5, label=n)
        bare(a); a.axhline(0, color=SOFT, lw=1); a.set_title(f"{u}, channel 1"); a.set_xlabel("Gate voltage of band 4, relative to the FET's start, V"); minus(a)
    ax[0].set_ylabel("Model minus hardware, 10 to 18 kHz, dB"); ax[0].yaxis.set_major_formatter(lambda x, _: f"{x:+.1f}".replace("-", "\u2212")); ax[0].legend(frameon=False, loc="lower left"); fig.tight_layout(); fig.savefig(OUT / "recovery_same_voltage.png"); plt.close(fig)
    # 2 lateness by destination, released and with both
    fig, ax = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
    for a, u in zip(ax, ("362", "363")):
        for v, c, n in (("released", BLUE, "0.1.0"), ("both_schematic_bursts", ORANGE, "curve and control path fitted together")): R = D_[u, v]; a.scatter(R[:, 1] * 10, R[:, 2], s=34, color=c, edgecolor="white", lw=1, label=n, alpha=.9); g = np.polyfit(R[:, 1] * 10, R[:, 2], 1); x = np.array([-58, -26]); a.plot(x, np.polyval(g, x), color=c)
        bare(a); a.axhline(0, color=SOFT, lw=1); a.set_title(u + (", channel 1" if u == "362" else ", both channels")); a.set_xlabel("Level after the fall, dBFS"); minus(a)
    ax[0].set_ylabel("Lateness of the model, ms"); ax[0].legend(frameon=False, loc="upper left"); fig.tight_layout(); fig.savefig(OUT / "recovery_destination.png"); plt.close(fig)
    # 3 the curves
    fig, ax = plt.subplots(1, 2, figsize=(10, 4), sharey=True); kn = np.linspace(-1.5, 1, 14)
    for a, u in zip(ax, ("362", "363")):
        for c, col in ((1, BLUE), (2, ORANGE))[:1 if u == "362" else 2]: a.plot(kn, J["both_released_bursts"][f"{u} {c}"]["curve"], color=col, label=f"channel {c}"); a.plot(kn, J["both_schematic_bursts"][f"{u} {c}"]["curve"], color=col, lw=1.2, ls=(0, (4, 3)))
        bare(a); a.axhline(0, color=SOFT, lw=1); a.set_title(u); a.set_xlabel("Gate voltage relative to the FET's start, V"); minus(a)
    ax[0].set_ylabel("Change of the cell's gain, dB"); ax[1].legend(frameon=False, loc="lower left"); ax[0].text(-1.5, -3, "solid: started from 0.1.0\ndashed: started from the schematic", color=SOFT, va="center"); ax[0].set_title("362, channel 1"); fig.tight_layout(); fig.savefig(OUT / "recovery_curves.png"); plt.close(fig)
    # 4 the profile
    if (f := LAB / "profile.jsonl").exists():
        R = [json.loads(l) for l in f.read_text().splitlines()]; fig, ax = plt.subplots(1, 3, figsize=(11, 3.8)); print("\nProfile of feed, 363 channel 1. Loss at each factor (lower of the two starts; difference between them), then single errors"); need(all(r["invariant"] for r in R), "swing x steepness moved")
        for w, c in ((0., "#84b9f3"), (1.5, "#257de0"), (3., "#0e3d7e")):
            by = {}; [by.setdefault(r["feed"], []).append(r) for r in R if r["falls"] == w]; x = sorted(by); b = [min(by[i], key=lambda r: r["loss"]) for i in x]; gap = [max(r["loss"] for r in by[i]) / m["loss"] - 1 for i, m in zip(x, b)]
            if not b: continue
            print(f"  falls x {w}: " + "  ".join(f"{i:.2f}: {m['loss']:.3f} ({100 * g:.0f}%)" for i, m, g in zip(x, b, gap))); print("     " + "\n     ".join(f"{i:.2f} ({m['start']:8s}) " + " ".join(f"{k_} {v:.3f}" for k_, v in m["parts"].items()) + f" | fet {m['fet']:.1f} soft {m['soft']:.3f} below {m['below']:.2f} down {m['down']:.2f}" for i, m in zip(x, b)))
            ax[0].plot(x, [m["loss"] / min(q["loss"] for q in b) for m in b], color=c, marker="o", ms=5, label=f"{w:g}"); ax[1].plot(x, [m["parts"]["Falls"] for m in b], color=c, marker="o", ms=5); ax[2].plot(x, [m["parts"]["SineRamp"] for m in b], color=c, marker="o", ms=5)
        for a, t in zip(ax, ("Whole loss, 1 = best", "Recovery after falls, dB", "Steady sines, dB")): bare(a); a.set_title(t); a.set_xlabel("Factor on R436 + R437")
        ax[0].legend(frameon=False, title="weight of the falls", alignment="left"); fig.tight_layout(); fig.savefig(OUT / "recovery_profile.png"); plt.close(fig)
