# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""final_test.py validation|test : the final check on noise recordings. Method and limits: docs/FINAL_TEST.md.
"test" opens the test split. It works once: only from a committed state, and not when a result exists."""
import datetime, hashlib, json, subprocess, sys, pathlib
split = sys.argv[1]; assert split in ("validation", "test")
ROOT = pathlib.Path(__file__).resolve().parents[2]; OUT = ROOT / f"docs/final_{split}.json"
if split == "test":
    if OUT.exists(): sys.exit("The test split has been opened already; the result is in docs/final_test.json.")
    if subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT, text=True).strip(): sys.exit("Commit first: the model and the method have to be fixed.")
from waveform import *
rows = {}; print(f"{split} split\n unit file   level dB: own | other model | none   by range {EDGES.tolist()} Hz   phase deg   waveform dB: own | none")
Q = {u: np.array([json.loads((ROOT / f"tools/fit/params/{u}.json").read_text())[n] for n in NAMES]) for u in ("362", "363")}
pool = {u: {k: [] for k in ("own", "other", "none", "phase")} for u in Q}; summary = {}
for u in Q:
    for pin, pout in split_files(split, u):
        n, p = Noise(pin, pout, 27), Phase(pin, pout, 27); y = run(Q[u], n.x, 4)
        e = {"own": n.error(y), "other": n.error(run(Q["363" if u == "362" else "362"], n.x, 4)), "none": n.error(n.x), "phase": p.error(y) * 6.6}
        full = np.full(len(n.ok), np.nan); full[n.ok] = e["own"]; k = n.low; parts = [full[:k]] + [full[k:].reshape(-1, len(EDGES) - 2)[:, i] for i in range(len(EDGES) - 2)]
        x, h = read(pin), read(pout); w = waveform_error(after(run(Q[u], heard(x), 4)), h); w0 = waveform_error(converters(x), h)
        for name in e: pool[u][name].append(e[name])
        rows[pin[-15:-10]] = r = {"unit": u, **{f"level_{m}": rms(e[m]) for m in ("own", "other", "none")}, "level_by_range": [rms(v[~np.isnan(v)]) for v in parts],
            "offset_by_range": [float(np.nanmean(v)) for v in parts], "phase": rms(e["phase"]), "waveform": float(w[0]), "waveform_no_gain": float(w[1]), "waveform_none": float(w0[0])}
        print(f"  {u} {pin[-15:-10]}   {r['level_own']:.2f} | {r['level_other']:.2f} | {r['level_none']:.2f}  ", *(f"{a:.2f}({b:+.2f})" for a, b in zip(r["level_by_range"], r["offset_by_range"])), f"  {r['phase']:.1f}   {w[0]:.1f} | {w0[0]:.1f}")
    a = {m: np.concatenate(v) for m, v in pool[u].items()}
    summary[u] = {**{f"level_{m}": rms(a[m]) for m in ("own", "other", "none")}, "median": float(np.median(np.abs(a["own"]))), "p95": float(np.percentile(np.abs(a["own"]), 95)), "phase": rms(a["phase"]),
        "waveform_worst": max(r["waveform"] for r in rows.values() if r["unit"] == u)}
    print(f"{u} together:", {k: round(v, 3) for k, v in summary[u].items()})
commit = subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, text=True).strip()
sha = {u: hashlib.sha256((ROOT / f"tools/fit/params/{u}.json").read_bytes()).hexdigest()[:16] for u in Q}
OUT.write_text(json.dumps({"date": str(datetime.date.today()), "commit": commit, "parameters_sha256": sha, "summary": summary, "recordings": rows}, indent=1) + "\n")
