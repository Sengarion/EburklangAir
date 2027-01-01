# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""The sixth check, for the second channel since 0.0.9, on noise recordings that nobody has downloaded. Method and limits: docs/SIXTH_TEST.md.

  sixth_test.py select     draws the recordings; only names, nothing is downloaded or opened
  sixth_test.py rehearse   the same measurements on the training and validation recordings; writes docs/sixth_test/rehearsal.json
  sixth_test.py download   fetches the drawn recordings, about 290 MB
  sixth_test.py test       opens them. Works once: from a committed and public state, and not when a result exists"""
import concurrent.futures as cf, datetime, json, sys
from evidence import *
import guards
OUT = ROOT / "docs/sixth_test"; SELECTION, RESULT, OPENING, REHEARSAL = (OUT / f"{n}.json" for n in ("selection", "result", "opened", "rehearsal"))
SEED, EACH, FACTOR, LEAST = "Eburklang Air, sixth test", {"362": 24, "363": 12}, 4, 4
OPENED = {f"training_probe_{n}" for n in ("00000", "00018", "00006", "00048", "00058", "00067")} # in the first final test, and below those of the second to fifth
OPENED |= {r["input"].split("/")[-1].removesuffix("_input.wav") for t in ("second", "third", "fourth", "fifth") for u in json.loads((ROOT / f"docs/{t}_test/selection.json").read_text())["recordings"].values() for r in u}
# Hum in the silent parts, dBFS peak: below the first number one channel, above the second the other, in between not assigned. Which is which: docs/SIXTH_TEST.md.
HUM = {"362": {"hz": 120, "below": -100.0, "above": -98.5, "low_is": 1, "identity": "inferred, firm"}, "363": {"hz": 60, "below": -94.8, "above": -93.3, "low_is": 2, "identity": "inferred, likely"}}
LIMITS = {"level": 0.20, "offset": 0.20, "waveform": -27.0, "margin": 0.05}

def tidy(x): # NaN isn't JSON
    return {k: tidy(v) for k, v in x.items()} if isinstance(x, dict) else [tidy(v) for v in x] if isinstance(x, list) else None if isinstance(x, float) and x != x else x
def channel(unit, hum):
    h = HUM[unit]; return None if hum is None or h["below"] <= hum <= h["above"] else h["low_is"] if hum < h["below"] else 3 - h["low_is"]
def select():
    import pyarrow.parquet as pq
    from recordings import RAW
    rows = {s: pq.read_table(RAW / f"Metadata/Subsets/probes-362_363/{s}.parquet").to_pylist() for s in ("train", "validation", "test")}
    known = {r[k] for s in ("train", "validation") for r in rows[s] for k in ("input_id", "group_id")}
    return {"seed": SEED, "unopened_before": {u: sum(r["unit_id"] == u and r["input_id"] not in OPENED for r in rows["test"]) for u in UNITS},
            "recordings": {u: guards.draw(rows["test"], known, OPENED, RAW, u, EACH[u], SEED) for u in UNITS}}

def main(command):
    if command == "select":
        guards.unused(SELECTION, "Already drawn"); chosen = select(); OUT.mkdir(exist_ok=True); SELECTION.write_text(json.dumps(chosen, indent=1) + "\n"); return
    if command == "download":
        guards.public(ROOT, "EburklangAir.git"); guards.unused(RESULT, "Opened already"); sys.path.insert(0, str(ROOT / "tools/dataset")); import fetch
        known = json.loads(fetch.MANIFEST.read_text()); wanted = [r[k] for u in json.loads(SELECTION.read_text())["recordings"].values() for r in u for k in ("input", "output")]
        with cf.ThreadPoolExecutor(4) as pool: known["files"].update(dict(pool.map(fetch.fetch, wanted)))
        known["files"] = dict(sorted(known["files"].items())); fetch.MANIFEST.write_text(json.dumps(known, indent=1) + "\n"); print(f"{len(wanted)} files ready. Commit the manifest and push, then run the test."); return
    guards.need(command in ("rehearse", "test"), __doc__)
    if command == "test": guards.unused(RESULT, "Opened already"); guards.public(ROOT, "EburklangAir.git", OPENING.relative_to(ROOT).as_posix()); guards.begin(OPENING, git("rev-parse", "HEAD"), str(datetime.date.today()))
    result = {"date": str(datetime.date.today()), "recordings_are": "unopened" if command == "test" else "training and validation, used before", "made_with": {**evidence(__file__, FACTOR), "second_sha256": sha(ROOT / "tools/fit/params/second.json"),
              "more_files_sha256": {f: sha(ROOT / f) for f in ("tools/validation/guards.py", "tools/validation/paired.py", "tools/research/channels.py")}}, "limits": LIMITS, "hum": HUM, "units": {}}
    if command == "rehearse": result["made_with"].update(commit=None, committed=None) # only the test itself has to come from a public commit
    else: result["made_with"]["committed"] = True # public() has just checked it; evidence() would count the note of begin() as a change
    import paired
    for u in UNITS:
        files = [(r["input"], r["output"], "test") for r in json.loads(SELECTION.read_text())["recordings"][u]] if command == "test" else [(*f, s) for s in ("train", "validation") for f in paired.split_files(s, u)]
        result["units"][u] = paired.unit(u, files, HUM[u]["hz"], lambda hum, u=u: channel(u, hum), LIMITS, LEAST, FACTOR); paired.show(u, result["units"][u])
    (RESULT if command == "test" else REHEARSAL).write_text(json.dumps(tidy(result), indent=1, allow_nan=False) + "\n")
if __name__ == "__main__":
    try: main(sys.argv[1] if len(sys.argv) == 2 else None)
    except guards.Refused as e: sys.exit(str(e))
