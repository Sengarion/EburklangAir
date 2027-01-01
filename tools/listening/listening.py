# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""Blind listening tests. What to play, how to judge and what counts: docs/LISTENING.md.

  listening.py prepare MATERIAL SESSION [--amount 100] [--model Vintage] [--seed WORDS]   renders every piece in all five modes, equally loud, under neutral names
  listening.py evaluate SESSION                                                            opens the key once ratings.csv is complete, and prints what was heard
  listening.py compare SESSION SESSION                                                     the same pieces on two days: what was repeated?
  listening.py check                                                                       tries all of it out with noise

MATERIAL is a folder of WAV or FLAC files with a sources.csv: file,source,licence. Files without a line there are refused. SESSION is a new folder, outside the project."""
import argparse, csv, ctypes, datetime, hashlib, json, os, pathlib, random, subprocess, sys, tempfile
import numpy as np, soundfile as sf
from scipy.signal import lfilter
ROOT = pathlib.Path(__file__).resolve().parents[2]; BUILD = pathlib.Path(os.environ.get("EBURKLANGAIR_BUILD", ROOT / "build"))
MODES = ("Full", "Air", "Air Smooth", "Presence", "Silk"); MODELS = ("Vintage", "Modern"); QUESTIONS = ("overall", "openness", "clarity", "harshness", "s_sounds", "noise", "balance"); INPUT = "input"
WITHIN, CEILING = 0.1, -1.0 # dB: how equal the loudness has to be; highest sample peak
class Refused(Exception): pass
def need(true, why):
    if not true: raise Refused(why)

def engine():
    name = {"darwin": "libairengine.dylib", "win32": "airengine.dll"}.get(sys.platform, "libairengine.so"); need((BUILD / name).exists(), f"Build first: {BUILD / name} is missing.")
    lib = ctypes.CDLL(str(BUILD / name)); p = ctypes.POINTER(ctypes.c_float); lib.engine_latency.argtypes = [ctypes.c_double]
    lib.engine_run.argtypes = [ctypes.c_int] * 3 + [ctypes.c_double] * 3 + [ctypes.c_int, p, p, ctypes.c_int]; lib.engine_run.restype = None; return lib
def render(lib, x, fs, mode, model, amount):
    """Samples by channels, in Stereo, as late as the input."""
    late = lib.engine_latency(fs); y = [np.ascontiguousarray(np.r_[c, np.zeros(late)], np.float32) for c in x.T]; p = [c.ctypes.data_as(ctypes.POINTER(ctypes.c_float)) for c in y]
    lib.engine_run(mode, 0, model, amount, amount, fs, len(y), p[0], p[-1], len(y[0])); return np.stack(y, 1)[late:].astype(float)

def loudness(x, fs):
    """Integrated loudness after ITU-R BS.1770-4, LUFS, for one or two channels. The weighting is calculated for the rate as in Source/dsp/AutoGain.h."""
    gain = 10 ** (3.999843853973347 / 20); mid = gain ** 0.4996667741545416; k = np.tan(np.pi * 1681.974450955533 / fs); q = k / 0.7071752369554196; a = 1 + q + k * k
    h = np.tan(np.pi * 38.13547087602444 / fs); w = h / 0.5003270373238773; d = 1 + w + h * h
    y = lfilter([(gain + mid * q + k * k) / a, 2 * (k * k - gain) / a, (gain - mid * q + k * k) / a], [1, 2 * (k * k - 1) / a, (1 - q + k * k) / a], x, axis=0); y = lfilter([1, -2, 1], [1, 2 * (h * h - 1) / d, (1 - w + h * h) / d], y, axis=0)
    n, hop = round(0.4 * fs), round(0.1 * fs); need(len(y) >= n, "shorter than 0.4 s"); s = np.r_[0, np.cumsum(np.sum(y ** 2, 1))]; at = np.arange(0, len(y) - n + 1, hop); z = (s[at + n] - s[at]) / n
    lufs = lambda v: -0.691 + 10 * np.log10(v + 1e-20); z = z[lufs(z) > -70]; need(len(z), "silent"); return float(lufs(z[lufs(z) > lufs(z.mean()) - 10].mean()))

def sources(folder):
    """The pieces, each with where it comes from and why it may be used."""
    table = folder / "sources.csv"; need(table.exists(), f"{table} is missing: one line per file with file,source,licence.")
    rows = {r["file"]: r for r in csv.DictReader(table.open(newline="", encoding="utf-8"))}; files = sorted(f for f in folder.iterdir() if f.suffix.lower() in (".wav", ".flac")); need(files, "no WAV or FLAC files there")
    for f in files: need(f.name in rows and all((rows[f.name].get(k) or "").strip() for k in ("source", "licence")), f"{f.name}: source or licence is missing in sources.csv")
    need("training_probe" not in "".join(f.name for f in files) and "EburklangAir-data" not in str(folder.resolve()), "Nothing from the measurement dataset."); return [(f, rows[f.name]) for f in files]
def sha(f): return hashlib.sha256(pathlib.Path(f).read_bytes()).hexdigest()

def prepare(material, session, amount=100, model="Vintage", seed="1"):
    """The order comes from the seed and the names of the pieces alone, so it can be made again."""
    need(0 < amount <= 100, "Amount: 1 to 100"); need(not session.exists(), f"{session} exists already"); need(ROOT not in session.resolve().parents, "Choose a folder outside the project."); lib = engine(); pieces = sources(material); rng = random.Random(f"{seed}|{amount}|{model}|" + "|".join(f.name for f, _ in pieces)); rng.shuffle(pieces)
    key = {"date": str(datetime.date.today()), "seed": seed, "amount": amount, "model": model, "channels": "Stereo", "version": (ROOT / "CMakeLists.txt").read_text().split("project(EburklangAir VERSION ")[1].split()[0],
           "commit": subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True, capture_output=True).stdout.strip(), "pieces": {}}; ready = []
    for number, (f, source) in enumerate(pieces, 1):
        x, fs = sf.read(f, always_2d=True, dtype="float64"); need(x.shape[1] <= 2, f"{f.name}: more than two channels"); need(44100 <= fs <= 192000, f"{f.name}: {fs} Hz")
        made = {INPUT: x, **{m: render(lib, x, fs, i, MODELS.index(model), amount / 100) for i, m in enumerate(MODES)}}; goal = loudness(x, fs); gains = {m: goal - loudness(y, fs) for m, y in made.items()}
        made = {m: y * 10 ** (gains[m] / 20) for m, y in made.items()}; down = min(0.0, CEILING - 20 * np.log10(max(np.abs(y).max() for y in made.values()))) # one gain for all versions, so they stay equally loud
        made = {m: y * 10 ** (down / 20) for m, y in made.items()}; level = {m: loudness(y, fs) for m, y in made.items()}; need(max(level.values()) - min(level.values()) <= WITHIN, f"{f.name}: the loudness can't be matched: {level}")
        names = list("ABCDEF"); rng.shuffle(names); ready.append((number, fs, {n: made[m] for n, m in zip(names, made)}))
        key["pieces"][f"{number:02d}"] = {"file": f.name, "sha256": sha(f), "source": source["source"], "licence": source["licence"], "versions": {n: {"mode": m, "gain_db": round(gains[m] + down, 6), "loudness_lufs": round(level[m], 3)} for n, m in zip(names, made)}}
    session.mkdir(parents=True)
    for number, fs, versions in ready:
        for n in sorted(versions): sf.write(session / f"{number:02d}{n}.wav", versions[n], fs, subtype="PCM_24") # float files would hold the time they were written
    with (session / "ratings.csv").open("w", newline="", encoding="utf-8") as t:
        w = csv.writer(t); w.writerow(["piece", "version", *QUESTIONS, "notes"]); [w.writerow([f"{number:02d}", n] + [""] * (len(QUESTIONS) + 1)) for number, _, v in ready for n in sorted(v)]
    (session / "listener.txt").write_text("listener:\nheadphones or speakers:\ndate:\n", encoding="utf-8")
    (session / "KEY - open after rating.json").write_text(json.dumps(key, indent=1, ensure_ascii=False) + "\n", encoding="utf-8"); return key

def ratings(session):
    key = json.loads((session / "KEY - open after rating.json").read_text(encoding="utf-8")); out = {}
    for r in csv.DictReader((session / "ratings.csv").open(newline="", encoding="utf-8")):
        v = key["pieces"].get(r["piece"], {}).get("versions", {}).get(r["version"]); need(v, f"unknown: {r['piece']}{r['version']}"); marks = {}
        for q in QUESTIONS:
            try: marks[q] = float(r[q])
            except (TypeError, ValueError): raise Refused(f"{r['piece']}{r['version']}, {q}: no rating yet. The key stays closed until every line is filled in.") from None
            need(-3 <= marks[q] <= 3, f"{r['piece']}{r['version']}, {q}: -3 to 3")
        need((key["pieces"][r["piece"]]["file"], v["mode"]) not in out, f"twice: {r['piece']}{r['version']}"); out[key["pieces"][r["piece"]]["file"], v["mode"]] = marks
    need(len(out) == sum(len(p["versions"]) for p in key["pieces"].values()), "lines are missing in ratings.csv"); return key, out
def evaluate(session):
    """Each version minus the hidden input of the same piece, because nobody uses a scale the same way twice."""
    key, marks = ratings(session); files = [p["file"] for p in key["pieces"].values()]; result = {"session": {k: v for k, v in key.items() if k != "pieces"}, "listener": (session / "listener.txt").read_text(encoding="utf-8"), "pieces": len(files), "modes": {}}
    for m in MODES: result["modes"][m] = {q: {"mean": float(np.mean(d := [marks[f, m][q] - marks[f, INPUT][q] for f in files])), "lowest": min(d), "highest": max(d), "better_in": sum(v > 0 for v in d), "worse_in": sum(v < 0 for v in d)} for q in QUESTIONS}
    (session / "result.json").write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n", encoding="utf-8"); return result
def compare(a, b):
    """How often both days agree on better, worse or equal, and how far apart the marks are."""
    (ka, x), (kb, y) = ratings(a), ratings(b); same = ("amount", "model", "version"); need(all(ka[k] == kb[k] for k in same), "different settings or versions"); files = sorted({f for f, _ in x} & {f for f, _ in y}); need(files, "no piece in common"); out = {}
    for m in MODES: d = [(x[f, m][q] - x[f, INPUT][q], y[f, m][q] - y[f, INPUT][q]) for f in files for q in QUESTIONS]; out[m] = {"same_direction": sum(np.sign(p) == np.sign(q) for p, q in d), "of": len(d), "mean_distance": float(np.mean([abs(p - q) for p, q in d]))}
    return out

def check():
    """Noise instead of music: says whether the tools work, nothing about sound."""
    for fs in (44100, 48000, 96000): # BS.1770: 997 Hz at 0 dBFS in one channel reads -3.01 LUFS
        t = np.arange(5 * fs) / fs; s = np.sin(2 * np.pi * 997 * t); need(abs(loudness(s[:, None], fs) + 3.01) < 0.02 and abs(loudness(np.stack([s, s], 1), fs)) < 0.02, f"loudness at {fs} Hz")
    lib = engine(); rng = np.random.default_rng(1); refused = 0
    def stops(call):
        nonlocal refused
        try: call()
        except Refused: refused += 1
        else: raise SystemExit("something that must be refused was not")
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t); m = t / "material"; m.mkdir()
        for i, (fs, channels) in enumerate(((48000, 2), (44100, 1), (96000, 2))): sf.write(m / f"noise{i}.wav", rng.normal(0, 0.2, (3 * fs, channels)) * np.repeat([1, 0.03, 0.3], fs)[:, None], fs, subtype="FLOAT")
        stops(lambda: prepare(m, t / "a")); lines = ["file,source,licence"] + [f"noise{i}.wav,made by listening.py,own" for i in range(3)]; (m / "sources.csv").write_text("\n".join(lines[:-1])); stops(lambda: prepare(m, t / "a")); (m / "sources.csv").write_text("\n".join(lines))
        stops(lambda: prepare(m, ROOT / "listening")); key = prepare(m, t / "a", seed="x"); again = prepare(m, t / "b", seed="x"); other = prepare(m, t / "c", seed="y"); stops(lambda: prepare(m, t / "a")); need(key["pieces"] == again["pieces"] and key["pieces"] != other["pieces"], "the order isn't reproducible")
        need({f.name: sha(f) for f in (t / "a").glob("*.wav")} == {f.name: sha(f) for f in (t / "b").glob("*.wav")}, "the files aren't reproducible"); need(len(list((t / "a").glob("*.wav"))) == 18, "not six versions of each piece")
        for n, p in key["pieces"].items():
            x, fs = sf.read(m / p["file"], always_2d=True); heard = {v["mode"]: sf.read(t / "a" / f"{n}{k}.wav", always_2d=True)[0] for k, v in p["versions"].items()}; gain = {v["mode"]: v["gain_db"] for v in p["versions"].values()}
            l = {k: loudness(y, fs) for k, y in heard.items()}; need(max(l.values()) - min(l.values()) <= WITHIN and max(np.abs(y).max() for y in heard.values()) <= 10 ** (CEILING / 20) * 1.0001, f"loudness or peak: {l}")
            need(np.allclose(heard[INPUT], x * 10 ** (gain[INPUT] / 20), atol=2e-5), "the hidden input isn't the input"); need(len({np.round(y[fs // 2:fs], 4).tobytes() for y in heard.values()}) == 6, "two versions are the same")
            low = lambda y: lfilter([1 - 0.995], [1, -0.995], y[:, 0])[2000:]; need(all(np.argmax(np.correlate(low(y)[2000:6000], low(x)[2000:6000], "full")) == 3999 for k, y in heard.items() if k != "Full"), "a version is late")
        stops(lambda: evaluate(t / "a"))
        def rate(s, k, f):
            rows = list(csv.reader((s / "ratings.csv").open(newline=""))); rows[1:] = [[p, v] + [f(k["pieces"][p]["versions"][v]["mode"])] * len(QUESTIONS) + [""] for p, v, *_ in rows[1:]]; csv.writer((s / "ratings.csv").open("w", newline="")).writerows(rows)
        rate(t / "a", key, lambda mode: {"Air": 2, INPUT: 1}.get(mode, 0)); rate(t / "c", other, lambda mode: {"Air": 1, INPUT: 0}.get(mode, -2)); r = evaluate(t / "a")["modes"]; need(r["Air"]["overall"]["mean"] == 1 and r["Silk"]["overall"]["mean"] == -1 and r["Air"]["overall"]["better_in"] == 3, "evaluation")
        c = compare(t / "a", t / "c"); need(c["Air"] == {"same_direction": 21, "of": 21, "mean_distance": 0} and c["Silk"]["mean_distance"] == 1, f"comparison {c}"); rate(t / "a", key, lambda mode: 4); stops(lambda: evaluate(t / "a"))
    print(f"Works: loudness, equal level, same start, neutral names, same order from the same seed, evaluation; {refused} mistakes refused.")

if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); c = a.add_subparsers(dest="command", required=True); p = c.add_parser("prepare"); p.add_argument("material", type=pathlib.Path); p.add_argument("session", type=pathlib.Path)
    p.add_argument("--amount", type=int, default=100); p.add_argument("--model", choices=MODELS, default="Vintage"); p.add_argument("--seed", default="1"); c.add_parser("evaluate").add_argument("session", type=pathlib.Path); p = c.add_parser("compare"); p.add_argument("first", type=pathlib.Path); p.add_argument("second", type=pathlib.Path); c.add_parser("check"); o = a.parse_args()
    try:
        if o.command == "prepare": print(f"{len(prepare(o.material, o.session, o.amount, o.model, o.seed)['pieces'])} pieces in {o.session}. Listen, fill in ratings.csv and listener.txt, and only then open the key with evaluate.")
        elif o.command == "check": check()
        elif o.command == "evaluate":
            r = evaluate(o.session); print(f"Against the hidden input, {r['pieces']} pieces, -6 to +6. Mean (better/worse in)"); print(f"{'':12s}", *(f"{q:>16s}" for q in QUESTIONS)); [print(f"{m:12s}", *(f"{v['mean']:+7.1f} ({v['better_in']}/{v['worse_in']})".rjust(16) for v in d.values())) for m, d in r["modes"].items()]
        else: [print(f"{m:12s} same direction {d['same_direction']} of {d['of']}, {d['mean_distance']:.1f} apart on average") for m, d in compare(o.first, o.second).items()]
    except Refused as e: sys.exit(str(e))
