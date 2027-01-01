# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""The seventh check, for the 363's second channel of 0.1.0, on noise recordings that nobody has downloaded. Method and limits: docs/SEVENTH_TEST.md.

  seventh_test.py select     draws the recordings; only names, nothing is downloaded or opened
  seventh_test.py rehearse   the same measurements on the training and validation recordings; writes docs/seventh_test/rehearsal.json
  seventh_test.py download   fetches the drawn recordings, about 190 MB
  seventh_test.py test       opens them. Works once: from a committed and public state, and not when a result exists"""
import concurrent.futures as cf, datetime, json, sys
from evidence import *
import guards, sixth_test
from sixth_test import HUM, LIMITS, channel, tidy
OUT = ROOT / "docs/seventh_test"; SELECTION, RESULT, OPENING, REHEARSAL, BEFORE = (OUT / f"{n}.json" for n in ("selection", "result", "opened", "rehearsal", "second_0.0.9"))
UNIT, SEED, EACH, FACTOR, LEAST = "363", "Eburklang Air, seventh test", 24, 4, 6
OPENED = sixth_test.OPENED | {r["input"].split("/")[-1].removesuffix("_input.wav") for u in json.loads(sixth_test.SELECTION.read_text())["recordings"].values() for r in u}

def select():
    import pyarrow.parquet as pq
    from recordings import RAW
    rows = {s: pq.read_table(RAW / f"Metadata/Subsets/probes-362_363/{s}.parquet").to_pylist() for s in ("train", "validation", "test")}
    known = {r[k] for s in ("train", "validation") for r in rows[s] for k in ("input_id", "group_id")}
    return {"seed": SEED, "unopened_before": {UNIT: sum(r["unit_id"] == UNIT and r["input_id"] not in OPENED for r in rows["test"])}, "recordings": {UNIT: guards.draw(rows["test"], known, OPENED, RAW, UNIT, EACH, SEED)}}

def compare(files):
    """Three sets of numbers on the same recordings: the first channel's, the second channel's of 0.0.9, and that of 0.1.0 (now)."""
    import numpy as np, paired as p
    first = p.load(UNIT); sets = {"first": first, "0.0.9": {**first, **json.loads(BEFORE.read_text())}, "now": p.load_second(UNIT)}; sets = {k: np.array([v[n] for n in p.NAMES]) for k, v in sets.items()}
    def one(f): level, silent = p.hum(f[0], f[1], HUM[UNIT]["hz"]); return {"input": f[0][-15:-10], "split": f[2], "hum_dbfs": level, "silent_tenths": silent, "channel": channel(UNIT, level), **p.measure(f[0], f[1], sets, FACTOR)}
    with cf.ThreadPoolExecutor(8) as pool: rows = list(pool.map(one, files))
    group = {c: [r for r in rows if r["channel"] == c] for c in (1, 2)}; mean = lambda rs, s, k: np.nanmean([r[s][k] for r in rs], 0)
    out = {"recordings": rows, "assigned": {"channel 1": len(group[1]), "channel 2": len(group[2]), "neither": len(rows) - len(group[1]) - len(group[2])}, "enough": len(group[2]) >= LEAST}
    for c, rs in group.items():
        if rs: out[f"channel {c}"] = {"error": {s: {k: float(np.sqrt(np.nanmean([r[s][k] ** 2 for r in rs]))) for k in p.PARTS} | {"offset_by_range": mean(rs, s, "offset_by_range").tolist(), "waveform_worst": max(r[s]["waveform"] for r in rs)} for s in sets},
                                      **{f"now_minus_{s}": {k: p.interval([r["now"][k] - r[s][k] for r in rs]) for k in p.PARTS} for s in ("first", "0.0.9")}}
    if group[1] and group[2]: own = mean(group[1], "first", "steady_offset_by_range"); out["balance_error_by_range"] = {s: (mean(group[2], s, "steady_offset_by_range") - own).tolist() for s in sets}
    if group[2]:
        two = out["channel 2"]; e = two["error"]["now"]; out["verdict"] = {s: {k: p.verdict(two[f"now_minus_{s}"][k], LIMITS["margin"]) for k in p.PARTS} for s in ("first", "0.0.9")}; v = out["verdict"]
        out["met"] = {"enough recordings": out["enough"], "recovery better than the first channel's numbers": v["first"]["recovery"] == "better", "recovery better than 0.0.9": v["0.0.9"]["recovery"] == "better",
                      "attack, steady and level no worse than the first channel's numbers": all(v["first"][k] in ("better", "no worse") for k in ("attack", "steady", "level")),
                      "level": e["level"] <= LIMITS["level"], "offset": max(map(abs, e["offset_by_range"])) <= LIMITS["offset"], "waveform": e["waveform_worst"] <= LIMITS["waveform"]}
    out["release"] = bool(group[2]) and all(out["met"].values()); return out

def show(o):
    print(f"{UNIT}: {o['assigned']}"); nan = float("nan"); parts = ("level", "steady", "attack", "recovery", "recovery_highs")
    for r in o["recordings"]: print(f"  {r['input']} {r['split']:10s} hum {r['hum_dbfs'] if r['hum_dbfs'] is not None else nan:7.1f} channel {r['channel']}  first > 0.0.9 > now:", "  ".join(f"{k} " + " > ".join(f"{r[s][k]:.3f}" for s in ("first", "0.0.9", "now")) for k in parts))
    for c in ("channel 1", "channel 2"):
        if c not in o: continue
        print(f"  {c}:", "  ".join(f"{k} " + " > ".join(f"{o[c]['error'][s][k]:.3f}" for s in ("first", "0.0.9", "now")) for k in parts))
        for s in ("first", "0.0.9"): print(f"    now minus {s}:", "  ".join(f"{k} {d['mean']:+.3f} ({d['low']:+.3f} to {d['high']:+.3f}), better in {d['better_in']}/{d['recordings']}" for k, d in o[c][f"now_minus_{s}"].items()))
    for k in ("balance_error_by_range", "verdict", "met", "release"):
        if k in o: print(f"  {k}:", {a: [round(x, 3) for x in b] if isinstance(b, list) else b for a, b in o[k].items()} if isinstance(o[k], dict) else o[k])

def main(command):
    if command == "select":
        guards.unused(SELECTION, "Already drawn"); SELECTION.write_text(json.dumps(select(), indent=1) + "\n"); return
    if command == "download":
        guards.public(ROOT, "EburklangAir.git"); guards.unused(RESULT, "Opened already"); sys.path.insert(0, str(ROOT / "tools/dataset")); import fetch
        known = json.loads(fetch.MANIFEST.read_text()); wanted = [r[k] for r in json.loads(SELECTION.read_text())["recordings"][UNIT] for k in ("input", "output")]
        with cf.ThreadPoolExecutor(6) as pool: known["files"].update(dict(pool.map(fetch.fetch, wanted)))
        known["files"] = dict(sorted(known["files"].items())); fetch.MANIFEST.write_text(json.dumps(known, indent=1) + "\n"); print(f"{len(wanted)} files ready. Commit the manifest and push, then run the test."); return
    guards.need(command in ("rehearse", "test"), __doc__); opening = command == "test"
    if opening: guards.unused(RESULT, "Opened already"); guards.public(ROOT, "EburklangAir.git", OPENING.relative_to(ROOT).as_posix()); guards.begin(OPENING, git("rev-parse", "HEAD"), str(datetime.date.today()))
    made = {**evidence(__file__, FACTOR), "second_sha256": sha(ROOT / "tools/fit/params/second.json"), "more_files_sha256": {f: sha(ROOT / f) for f in ("tools/validation/guards.py", "tools/validation/paired.py", "tools/validation/sixth_test.py", "tools/research/channels.py", "docs/seventh_test/second_0.0.9.json")}}
    made.update(committed=True) if opening else made.update(commit=None, committed=None) # public() has just checked it
    import paired
    files = [(r["input"], r["output"], "test") for r in json.loads(SELECTION.read_text())["recordings"][UNIT]] if opening else [(*f, s) for s in ("train", "validation") for f in paired.split_files(s, UNIT)]
    out = compare(files); show(out)
    (RESULT if opening else REHEARSAL).write_text(json.dumps(tidy({"date": str(datetime.date.today()), "recordings_are": "unopened" if opening else "training and validation, used before", "made_with": made, "limits": LIMITS, "least": LEAST, "hum": HUM[UNIT], "units": {UNIT: out}}), indent=1, allow_nan=False) + "\n")
if __name__ == "__main__":
    try: main(sys.argv[1] if len(sys.argv) == 2 else None)
    except guards.Refused as e: sys.exit(str(e))
