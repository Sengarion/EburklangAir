# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""Why does the 363's second channel fit sine bursts better and long noise slightly worse? Takes the recovery apart: by range, by level before the fall, by which numbers were changed, and on
the bursts whose channel the dataset names. Diagnosis only, nothing is fitted or chosen; no test recordings. Result: docs/MEASUREMENTS.md, "The second channel". second_channel_noise.py UNIT, 30 s."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "validation"))
from paired import *
u = sys.argv[1]; second = load_second(u); first = dict(zip(NAMES, values(u)))
SETS = {"first": first, "second": second, "only the bands' strength": first | {n: second[n] for n in NAMES if n.startswith("weight")}, "only down": first | {"down": second["down"]}, "only below": first | {"below": second["below"]}}
if u == "362": SETS["only idle"] = first | {"idle": second["idle"]}
SETS = {k: np.array(list(v.values())) for k, v in SETS.items()}; pool = cf.ThreadPoolExecutor(6); LEVELS = ((-60, -28), (-28, -20), (-20, 0)); r = lambda v: np.sqrt(np.nanmean(v ** 2)) if np.isfinite(v).any() else nan
HIGH = {"362": -99.25, "363": -94.05}[u]; HZ = {"362": 120, "363": 60}[u]; two = (lambda h: h > HIGH) if u == "362" else (lambda h: h < HIGH)
files = [f for s in ("train", "validation") for f in split_files(s, u)]; group = {2: [f for f in files if two(hum(*f, HZ)[0])]}; group[1] = [f for f in files if f not in group[2]]
def falls(f):
    """Error for each set, fall, frame from 12 to 105 ms after it, and range; and the level before the fall."""
    n = Noise(f[0], f[1], 27); m = (len(n.target) - n.low) // SHORT; l = 10 * np.log10(np.mean(n.x[:m * 512].reshape(-1, 512) ** 2, 1) + 1e-12); at = [i for i in np.flatnonzero(np.diff(l) <= -10) + 1 if i + 9 < m and i > 3]
    out = []
    for q in SETS.values(): e = bands(run(q, n.x, 4)) - n.target; e[~n.ok] = np.nan; e = e[n.low:].reshape(-1, SHORT); out.append([e[i + 1:i + 9] for i in at])
    return np.array(out), np.array([l[i - 3:i - 1].mean() for i in at])
for c in (2, 1):
    got = list(pool.map(falls, group[c])); E = np.concatenate([a for a, _ in got], 1); L = np.concatenate([b for _, b in got]); print(f"\n{u} long noise of channel {c} (inferred), {len(group[c])} recordings, {len(L)} falls. RMS (mean) in dB by range: {' '.join(f'{a}-{b}' for a, b in zip(EDGES[1:-1], EDGES[2:]))} Hz")
    for k, name in enumerate(SETS): print(f"  {name:26s}", " ".join(f"{r(E[k][..., j]):.2f}({np.nanmean(E[k][..., j]):+.2f})" for j in range(SHORT)), " | level before the fall", "  ".join(f"{a} to {b}: {r(E[k][(L > a) & (L <= b)]):.2f}({np.nanmean(E[k][(L > a) & (L <= b)]):+.2f}) n={int(((L > a) & (L <= b)).sum())}" for a, b in LEVELS))
rows = probes()
for c in "21":
    for ms in (10, 100, 1000):
        ts = prepare(timing(rows, ms, f"{u}_ch{c}")); res = {k: [t.every(run_up(q, t.up, 4)[::4])[t.recovery] for t in ts] for k, q in SETS.items()}; fs = [t.f for t in ts]
        print(f"\n{u} sine bursts of channel {c} (named), {ms} ms" + (", fitted" if c == "2" and ms < 1000 else ", not fitted" if c == "2" else "")); [print(f"  {k:26s} all {r(np.concatenate(v)):.2f} |", " ".join(f"{f} Hz {r(e):.2f}({e.mean():+.2f})" for f, e in zip(fs, v))) for k, v in res.items()]
