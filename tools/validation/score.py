# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""score.py UNIT : level error (dB RMS) of the fitted model. The test split is never read here."""
import json, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "fit"))
from fit import *
unit = sys.argv[1]; q = np.array(list(json.loads((ROOT / f"tools/fit/params/{unit}.json").read_text()).values()))
rms = lambda e: float(np.sqrt(np.mean(np.concatenate(e) ** 2)))
rows = probes(); res = {}
def sines(kind, ms, ch, secs): return [Sine(r, ch, secs) for r in rows if r["probe_type"] == kind and (ms is None or r["feature_length_ms"] == ms)]
def noise(split): return [Noise(a, b, 27) for a, b in split_files(split, unit)]
sets = {"settled gain, fitted channel": sines("sine_ramp", None, unit + "_ch1", 30), "settled gain, channel 2 (held out)": sines("sine_ramp", None, unit + "_ch2", 30),
        "noise probes, training split": noise("train"), "noise probes, validation split (held out)": noise("validation")}
print(f"\n{unit}: level error, dB RMS, 4x oversampling")
for name, items in sets.items():
    e = [i.error(run(q, i.x, 4)) for i in items]; res[name] = rms(e); print(f"  {name:45s} {rms(e):5.2f}   median {np.median(np.abs(np.concatenate(e))):.2f}   per item {[round(rms([k]),2) for k in e]}")
hw = {}
for c, held in ((1, ""), (2, ", channel 2 (held out)")):
    for part, lengths in (("attack", (100, 1000)), ("recovery", (100, 1000)), ("recovery", (10,))):
        items = [i for ms in lengths for i in timing(rows, ms, f"{unit}_ch{c}")]; name = f"{part}, {'10 ms bursts' if lengths == (10,) else 'long bursts'}"
        hw[name, c] = [i.target[getattr(i, part)] for i in items]
        res[name + held] = rms([i.every(run(q, i.x, 4))[getattr(i, part)] for i in items]); print(f"  {name + held:45s} {res[name + held]:5.2f}")
for c, held in ((1, ""), (2, ", channel 2 (held out)")):
    items = peaks(rows, f"{unit}_ch{c}"); name = "first peak at 40, 500, 5000, 18000 Hz" + held; res[name] = [float(i.error(run(q, i.x, 4))[0]) for i in items]
    print(f"  {name}", *(f"{e:+.2f}" for e in res[name]))
a, b = ([i.target[i.ok] for i in sines("sine_ramp", None, f"{unit}_ch{c}", 30)] for c in (1, 2))
print("  The hardware's channel 1 against its channel 2: settled gain", f"{rms([p - r for p, r in zip(a, b)]):.2f}", *(f"| {n} {rms([p - r for p, r in zip(hw[n, 1], hw[n, 2])]):.2f}" for n, c in hw if c == 1))
(DATA / f"results/score_{unit}.json").write_text(json.dumps(res, indent=1))
