# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""leftout.py [MODEL ...]: sine bursts and slow ramps that a fit of fold.py hasn't seen (leave=...), against 0.1.0, which has seen them all, and against B4 under the same exclusion (docs/GATE_NETWORK_STUDY.md)."""
from fold import *
CUTS = ("500Hz", "5000Hz", "18000Hz", "_10ms", "_100ms")
if __name__ == "__main__":
    F = [r for f in sorted(LAB.glob("fold_*leave*.json")) if "fake" not in (r := json.loads(f.read_text()))["options"]]; models = sys.argv[1:] or ["B4", "D4", "T4", "GE"]
    for g in sorted({(r["unit"], r["channel"]) for r in F}):
        print(f"{g[0]} ch{g[1]}: recovery and attack of the bursts left out, steady error of the ramps left out, dB; (change against 0.1.0)"); total = {}
        for cut in CUTS:
            for m in ["0.1.0"] + models:
                r = next((r for r in F if (r["unit"], r["channel"]) == g and r["options"]["leave"] == cut and r["model"] == (models[0] if m == "0.1.0" else m)), None)
                if r is None: print(f"  without {cut:8s} {m:6s} missing"); continue
                k = [i for i, a in enumerate(r["names"]) if a.startswith(cut) or a.endswith(cut)]; s = r["released"] if m == "0.1.0" else r["fitted"]; out = []
                for what in ("recovery", "attack", "steady"):
                    v = [(s[i][what], r["released"][i][what]) for i in k if what in s[i] and (what == "steady" or "steady" not in s[i])]
                    if v: a, b = (float(np.sqrt(np.mean(np.square(c)))) for c in zip(*v)); out.append(f"{what} {a:.3f} ({a - b:+.3f})"); total.setdefault((m, what), []).append(a - b)
                print(f"  without {cut:8s} {m:6s}", " | ".join(out))
        for (m, what), v in total.items():
            if m != "0.1.0": print(f"  mean of the exclusions {m:6s} {what:9s} {np.mean(v):+.3f}, worst {max(v):+.3f}")
