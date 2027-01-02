# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""screen.py [MODEL ...]: holds the fits of fold.py against the limits of docs/GAIN_CELL_STUDY.md. Noise from recordings left out, sines from the full fit."""
from fold import *
from cellgain import gain
def slope(rows): # lateness against the destination level, ms per 10 dB, each recording's own mean taken out
    a = [(np.array(l), np.array(s)) for l, s in rows]; x, y = (np.concatenate([(v[i] - np.nanmean(v[i][np.isfinite(v[0]) & np.isfinite(v[1])]))[np.isfinite(v[0]) & np.isfinite(v[1])] for v in a]) for i in (1, 0)); return 10 * float(x @ y / (x @ x))
RANGE_ = dict(cap2=(.8, 1.2), cap34=(.8, 1.2), film2=(.8, 1.2), film34=(.8, 1.2), r408=(.9, 1.1), source=(0, 5e3), bypass=(1., 1.4)) # docs/CHARGING_362_STUDY.md
def possible(v): return all(lo <= v[a] <= hi for a, (lo, hi) in RANGE_.items() if a in v) and all(.8 <= v["alpha"] + v[a] <= 1 for a in ("alpha2", "alpha4", "gate2", "gate4") if a in v)
def judge(r, where):
    u, c, I = r["unit"], r["channel"], r["names"]; R, F = r["released"], r["fitted"]; n = [i for i, a in enumerate(I) if "recovery_low" in R[i]]; left = [f["score"] for f in r["folds"]] or [F[i] for i in n]; R0 = [R[i] for i in n]; d = lambda k: np.array([b[k] - a[k] for a, b in zip(R0, left)]); share = np.array([1 - b["recovery"] / a["recovery"] for a, b in zip(R0, left)])
    B = [(I[i], F[i]["recovery"] - R[i]["recovery"], F[i]["attack"] - R[i]["attack"], F[i]["recovery"], R[i]["recovery"]) for i in range(len(I)) if "steady" not in R[i]]; S = [(I[i], F[i]["steady"] - R[i]["steady"], F[i]["steady"], R[i]["steady"], None if R[i]["third"] is None else F[i]["third"] - R[i]["third"]) for i in range(len(I)) if "third" in R[i]]
    q2 = lambda v: float(np.sqrt(np.mean(np.square(v)))); ten, hundred = (q2([b[3] for b in B if b[0].endswith(f"_{m}ms")]) - q2([b[4] for b in B if b[0].endswith(f"_{m}ms")]) for m in (10, 100)); st = q2([s[2] for s in S]) - q2([s[3] for s in S])
    M = Setup(u, c, r["model"], r["start"], r["options"]); q, e, t, _ = M.model(np.array(r["z"])); v = np.linspace(-1.5, 1, 251); falls, rise = True, 0.
    for b in range(4): g = gain(q, e, b, v + numbers(u, c)[9 + b]); g = g if t is None else g + 20 * np.log10(np.interp(np.clip((v + numbers(u, c)[9 + b] - q[9 + b] + 2) * 64, 0, 510), np.arange(512), t[b])); falls &= bool((np.diff(g) <= 2e-3).all()); rise = max(rise, float((g - np.minimum.accumulate(g)).max()))
    # "late" holds NaN on purpose, for falls too small to time
    flat = lambda a: [w for v in ([x for k, x in a.items() if k != "late"] if isinstance(a, dict) else a) for w in flat(v)] if isinstance(a, (dict, list)) else [a]; known = [a for a in flat([F, r["z"], r["loss"], [[f["z"], f["loss"], f["score"]] for f in r["folds"]]]) if isinstance(a, (int, float))]
    whole = bool(np.isfinite(known).all() and np.isfinite(q).all() and np.isfinite(e).all()); parts = all(x > 0 for a, x in r["numbers"].items() if a not in ADD_ or a in ("couple", "drain", "size", "below")) and r["numbers"].get("alpha", 1) <= 1 and possible(r["numbers"]); complete = len(r["folds"]) == (len(n) if len(n) > 1 else 0) and {f["out"] for f in r["folds"]} == ({I[i] for i in n} if len(n) > 1 else set())
    L = [("1 recovery", share.mean() >= .4 and d("recovery").max() <= .01, f"{100 * share.mean():.0f}% ({100 * share.min():.0f} to {100 * share.max():.0f})"), ("2 bursts", max(ten, hundred) <= .01 and max(b[1] for b in B) <= .03, f"{ten:+.3f} {hundred:+.3f}, worst {max(B, key=lambda b: b[1])[0]} {max(b[1] for b in B):+.3f}"),
         ("3 steady", d("steady").mean() <= .01 and st <= .01 and max(s[1] for s in S) <= .02, f"noise {d('steady').mean():+.3f}, sines {st:+.3f}, worst {max(S, key=lambda s: s[1])[0]} {max(s[1] for s in S):+.3f}"), ("4 below 5 kHz", d("recovery_low").mean() <= .01 and d("steady_low").mean() <= .01, f"{d('recovery_low').mean():+.3f} {d('steady_low').mean():+.3f}"),
         ("5 attack", d("attack").mean() <= .02 and max(b[2] for b in B) <= .02, f"noise {d('attack').mean():+.3f}, worst burst {max(b[2] for b in B):+.3f}"), ("6 third", max(s[4] for s in S if s[4] is not None) <= .5, " ".join(f"{s[4]:+.2f}" for s in S if s[4] is not None)), ("7 falls steadily, parts", falls and whole and parts and complete, f"largest rise {rise:.4f} dB" + ("" if whole else ", NOT FINITE") + ("" if parts else ", a part isn't possible") + ("" if complete else ", folds missing"))]
    print(f"{u} ch{c} {r['model']} {r['start']}{''.join(f' {a}={b}' for a, b in r['options'].items() if a in ('fix', 'near', 'bands', 'third', 'add', 'rise'))} ({where}) lateness {100 * np.mean([1 - b['lateness'] / a['lateness'] for a, b in zip(R0, left)]):.0f}% | " + " | ".join(f"{a} {'met' if ok else 'MISSED'} {s}" for a, ok, s in L) + f" | {'PASSES' if all(x[1] for x in L) and r['folds'] else 'passes on fitted data only' if all(x[1] for x in L) else 'fails'}")
if __name__ == "__main__":
    for f in sorted(LAB.glob("fold_*.json")):
        r = json.loads(f.read_text())
        if r["old"] or {"leave", "fake", "tag"} & set(r["options"]) or (r["options"].get("fix", "swing").split(":")[0] != "swing" and not r["folds"]) or (len(sys.argv) > 1 and r["model"] not in sys.argv[1:]): continue
        judge(r, "left out" if r["folds"] else "FITTED")
