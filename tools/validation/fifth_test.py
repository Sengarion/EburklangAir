# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""The fifth final check, for the model since 0.0.8, on noise recordings that nobody has downloaded. Method and limits: docs/FIFTH_TEST.md.

  fifth_test.py select     draws the recordings; only names, nothing is downloaded or opened
  fifth_test.py rehearse   the same measurements on the validation recordings, printed only
  fifth_test.py download   fetches the drawn recordings, about 190 MB
  fifth_test.py test       opens them. Works once: from a committed state, and not when a result exists
  fifth_test.py again      once there is a result: measures them with the model in this folder and only prints, to compare another version"""
import concurrent.futures as cf, datetime, json, random, sys
from evidence import *
OUT = ROOT / "docs/fifth_test"; SELECTION = OUT / "selection.json"; RESULT = OUT / "result.json"
SEED, EACH, FACTOR = "Eburklang Air, fifth test", 12, 4
OPENED = {f"training_probe_{n}" for n in ("00000", "00018", "00006", "00048", "00058", "00067")} # in the first final test, and below those of the second to fourth
OPENED |= {r["input"].split("/")[-1].removesuffix("_input.wav") for t in ("second_test", "third_test", "fourth_test") for u in json.loads((ROOT / f"docs/{t}/selection.json").read_text())["recordings"].values() for r in u}
LIMITS = {"level": 0.20, "waveform": -27.0, "phase": 1.5, "offset": 0.20}
command = sys.argv[1] if len(sys.argv) == 2 else sys.exit(__doc__)

def draw():
    import pyarrow.parquet as pq
    from recordings import RAW
    def rows(split): return pq.read_table(RAW / f"Metadata/Subsets/probes-362_363/{split}.parquet").to_pylist()
    known = {r[k] for s in ("train", "validation") for r in rows(s) for k in ("input_id", "group_id")}; test = rows("test"); chosen = {}
    for u in UNITS:
        free = sorted((r for r in test if r["unit_id"] == u and r["input_id"] not in OPENED), key=lambda r: r["input_id"])
        assert not any(r["input_id"] in known or r["group_id"] in known for r in free), "shares an input with the recordings used so far"
        assert not any((RAW / r[k]).exists() for r in free for k in ("audio_in_path", "audio_out_path")), "already downloaded"
        chosen[u] = [{"input": r["audio_in_path"], "output": r["audio_out_path"]} for r in sorted(random.Random(f"{SEED}, {u}").sample(free, EACH), key=lambda r: r["input_id"])]
    return {"seed": SEED, "unopened_before": {u: sum(r["unit_id"] == u and r["input_id"] not in OPENED for r in test) for u in UNITS}, "recordings": chosen}

if command == "select":
    if SELECTION.exists(): sys.exit("Already drawn: docs/fifth_test/selection.json")
    OUT.mkdir(exist_ok=True); SELECTION.write_text(json.dumps(draw(), indent=1) + "\n"); sys.exit()
if command == "download":
    sys.path.insert(0, str(ROOT / "tools/dataset")); import fetch
    if not clean(): sys.exit("Commit first: the model and the method have to be fixed.")
    known = json.loads(fetch.MANIFEST.read_text()); wanted = [r[k] for u in json.loads(SELECTION.read_text())["recordings"].values() for r in u for k in ("input", "output")]
    with cf.ThreadPoolExecutor(4) as pool: known["files"].update(dict(pool.map(fetch.fetch, wanted)))
    known["files"] = dict(sorted(known["files"].items())); fetch.MANIFEST.write_text(json.dumps(known, indent=1) + "\n"); sys.exit(f"{len(wanted)} files ready. Commit the manifest, then run the test.")
if command not in ("rehearse", "test", "again"): sys.exit(__doc__)
if command == "again" and not RESULT.exists(): sys.exit("The test comes first.")
if command == "test":
    if RESULT.exists(): sys.exit("These recordings have been opened already; the result is in docs/fifth_test/result.json.")
    if not clean(): sys.exit("Commit first: the model and the method have to be fixed.")
    if "EburklangAir.git" not in git("remote", "-v"): sys.exit("Run this in a clone of the public repository, so that the commit in the result can be looked up.")

from waveform import *
SHORT = len(EDGES) - 2; Q = {u: np.array(values(u)) for u in UNITS}
def files(u): return [(r["input"], r["output"]) for r in json.loads(SELECTION.read_text())["recordings"][u]] if command != "rehearse" else split_files("validation", u)

def measure(u, pin, pout):
    """All errors of one recording. Attack and recovery: the first 12 ms and the time from 12 to 105 ms after the input's level rose or fell by 10 dB or more."""
    n, p = Noise(pin, pout, 27), Phase(pin, pout, 27); y = run(Q[u], n.x, FACTOR); other = UNITS[1 - UNITS.index(u)]
    everything = bands(y) - n.target; everything[~n.ok] = np.nan; e = np.split(everything, [n.low]); short = e[1].reshape(-1, SHORT)
    level = 10 * np.log10(np.mean(n.x[:len(short) * 512].reshape(-1, 512) ** 2, 1) + 1e-12); step = np.r_[0, np.diff(level)]; up, down = (np.flatnonzero(s >= 10) for s in (step, -step))
    after_step = lambda at, first, last: short[np.unique([i + k for i in at for k in range(first, last) if i + k < len(short)]).astype(int)].ravel()
    x, h = read(pin), read(pout); w = waveform_error(after(run(Q[u], heard(x), FACTOR)), h)
    return {"by_range": [e[0]] + [short[:, i] for i in range(SHORT)], "attack": after_step(up, 0, 1), "recovery": after_step(down, 1, 9), "other": n.error(run(Q[other], n.x, FACTOR)), "none": n.error(n.x),
            "phase": p.parts(y)[1] * 6.6, "waveform": float(w[0]), "waveform_none": float(waveform_error(converters(x), h)[0])}

real = lambda v: v[~np.isnan(v)]
def numbers(ms):
    """The figures of docs/FIFTH_TEST.md for these recordings together."""
    join = lambda k: real(np.concatenate([m[k] for m in ms])); ranges = [real(np.concatenate([m["by_range"][i] for m in ms])) for i in range(SHORT + 1)]; own = np.concatenate(ranges); size = np.abs(own)
    return {"level": rms(own), "offset": float(np.mean(own)), "median": float(np.median(size)), "p95": float(np.percentile(size, 95)), "largest": float(size.max()), "level_by_range": [rms(v) for v in ranges],
            "offset_by_range": [float(np.mean(v)) for v in ranges], "attack": rms(join("attack")), "recovery": rms(join("recovery")), "phase": rms(join("phase")),
            "level_other": rms(join("other")), "level_none": rms(join("none")), "waveform_worst": max(m["waveform"] for m in ms), "waveform_none_best": min(m["waveform_none"] for m in ms)}

result = {"date": str(datetime.date.today()), "made_with": evidence(__file__, FACTOR), "limits": LIMITS, "ranges_hz": EDGES.tolist(), "units": {}}; held = True
for u in UNITS:
    names = files(u)
    with cf.ThreadPoolExecutor(6) as pool: ms = list(pool.map(lambda f: measure(u, *f), names))
    s = numbers(ms); rng = np.random.default_rng(1); draws = [numbers([ms[i] for i in rng.integers(0, len(ms), len(ms))]) for _ in range(200)]
    s["interval_95"] = {k: [float(np.percentile([d[k] for d in draws], p)) for p in (2.5, 97.5)] for k in ("level", "offset", "attack", "recovery", "phase", "level_other")}
    s["met"] = {"level": s["level"] <= LIMITS["level"], "waveform": s["waveform_worst"] <= LIMITS["waveform"], "phase": s["phase"] <= LIMITS["phase"], "offset": max(map(abs, s["offset_by_range"])) <= LIMITS["offset"], "own_model": s["level"] < s["level_other"]}
    held &= all(s["met"].values()); s["recordings"] = {pin[-15:-10]: numbers([m]) for (pin, _), m in zip(names, ms)}; result["units"][u] = s
    print(f"{u}, {len(ms)} recordings:"); [print(f"  {k:20s}", [round(x, 2) for x in v] if isinstance(v, list) else round(v, 3)) for k, v in s.items() if isinstance(v, (float, list))]; print("  95% intervals      ", {k: [round(x, 3) for x in v] for k, v in s["interval_95"].items()}, "\n  limits met         ", s["met"])
print("All limits met" if held else "NOT all limits met")
if command == "test": RESULT.write_text(json.dumps(result, indent=1) + "\n")
