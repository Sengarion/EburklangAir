# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""Refuses a candidate or a recording that isn't what the protocol says (docs/RECOVERY_MECHANISM.md). check.py FOLDER: tries it on the archived rounds of docs/TRIAL_FALLS.md."""
import hashlib, json, math, pathlib, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parents[3]; sys.path[:0] = [str(ROOT / "tools/fit"), str(ROOT / "tools/validation")]
from guards import Refused, need
from parameters import NAMES, SECOND, load, load_second
BASELINE = {"Source/dsp/Encoder.h": "c2ecf193be5ecff9a9031b3e875a9ee886981d5a3d06530cd8b859bd7219348d", "tools/fit/params/362.json": "489e17faa7fb6a574ea55d764c27ff5d0aa3d04396f7959c73bb2a591416037c",
            "tools/fit/params/363.json": "91de40030dfbde14c4793228b8879eb878ea93ec15e0a86d8a6c63f594cc66f3", "tools/fit/params/second.json": "1422e5aca836b40890280585d32a3120b4488bc25e6c1c8028e4b9c758ca7dd6"}
TRAINING = {("362", 1): ("00002", "00010", "00012"), ("362", 2): ("00005",), ("363", 1): ("00004", "00008", "00014"), ("363", 2): ("00001", "00003", "00011", "00013", "00015")}
# The trial's extra parts and their neutral values. "hold" scales R435, "cap" C406. downOhms: 0 and 1 ohm are both neutral.
PARTS = dict(hold=1, linger=1, cap=1, recSl=.049, leakA=.5, upSl=.1, downSl=.049, bypassV=1.25, half=.5, downOhms=1, reach1=1, reach2=1, sink=1, apart=0, curve=0)
MAY = {"Own": set(), "Light": set(), "Parts": {"cap"}}
sha = lambda f: hashlib.sha256(pathlib.Path(f).read_bytes()).hexdigest()

def baseline():
    for f, s in BASELINE.items(): need(sha(ROOT / f) == s, f"{f} isn't the released one")
    return {f: s[:12] for f, s in BASELINE.items()} | {"commit": subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, text=True, capture_output=True).stdout.strip()}
def recording(unit, channel, name, split): need(split == "train" and name in TRAINING[unit, channel], f"{unit} {name} ({split}) isn't a training recording of channel {channel}")
def candidate(kind, unit, channel, q):
    """q: the numbers by name. Raises Refused with every reason at once."""
    first = load(unit); why = []; same = lambda a, b: math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-12)
    product = q["swing"] * q["fet"] / first["swing"] / first["fet"]
    if abs(product - 1) > 1e-6: why.append(f"swing x steepness is {product:.3f} times the released product")
    if moved := [f"{k} = {q[k]:.4g}" for k, v in PARTS.items() if k in q and k not in MAY[kind] and not same(q[k], v) and not (k == "downOhms" and q[k] in (0, 1))]: why.append("changed without leave: " + ", ".join(moved))
    if unit == "362" and not same(q["roll"], first["roll"]): why.append("roll is the schematic's in the 362")
    if unit == "363" and kind != "Parts" and not same(q["idle"], first["idle"]): why.append("idle may only move in Parts")
    if channel == 1 and any(q[f"downBy{b}"] for b in "1234"): why.append("downBy belongs to the second channel")
    need(not why, "; ".join(why))
def effective(q):
    """What the circuit gets, ohms and farads, bands 1 to 4: after construction, so a factor that slips in twice shows."""
    f = lambda k: q.get(k, PARTS.get(k)); return {"R435": [f("hold") * (q["hold1"] if b == 0 else 1) * r for b, r in enumerate((560e3, 560e3, 270e3, 270e3))], "R436 and R437": [q["feed"] * r for r in (20e3, 20e3, 10e3, 10e3)], "C406": [f("cap") * c for c in (2.2e-6, 2.2e-6, 1e-6, 1e-6)]}

if __name__ == "__main__":
    print(baseline()); folder = pathlib.Path(sys.argv[1])
    for where, form in (("first round", "first_round/round1_{}_{}{}.json"), ("second round", "{}_{}{}.json")):
        for kind in MAY:
            for unit in ("362", "363"):
                own = json.loads((folder / form.format(kind, unit, "")).read_text())
                for channel in (1, 2):
                    q = json.loads((folder / form.format(kind, unit, "" if channel == 1 else "_second")).read_text())
                    try:
                        candidate(kind, unit, channel, q)
                        need(channel == 1 or not (odd := [k for k in q if k not in SECOND and q[k] != own[k]]), f"second channel differs in {odd if channel == 2 else ''}"); print(f"{where}, {kind}, {unit}, channel {channel}: as defined", {k: [float(f"{x:.4g}") for x in v[2:]] for k, v in effective(q).items()} if channel == 1 else "")
                    except Refused as e: print(f"{where}, {kind}, {unit}, channel {channel}: REFUSED, {e}")
