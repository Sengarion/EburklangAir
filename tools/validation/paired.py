# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""Two sets of numbers on the same recordings, one recording at a time: the first channel's (up to 0.0.8 both channels had them) against the second channel's.
What is measured and when a difference counts: docs/SIXTH_TEST.md."""
import sys, pathlib, concurrent.futures as cf
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "research"))
from waveform import *
from channels import hum
from parameters import load_second
from scipy.stats import t as student
SHORT = len(EDGES) - 2; PARTS = ("level", "steady", "attack", "recovery", "recovery_highs"); nan = float("nan")

def measure(pin, pout, sets, factor=4, seconds=27):
    """Errors against one recording for each set of numbers, dB. Frames of 11.6 ms. Attack: the first after the input rose by 10 dB or more. Recovery: 12 to 105 ms after it fell by 10 dB or more.
    Steady: the level has stayed within 3 dB for a quarter of a second."""
    n = Noise(pin, pout, seconds); x, h = read(pin), read(pout); hx = heard(x); m = (len(n.target) - n.low) // SHORT
    l = 10 * np.log10(np.mean(n.x[:m * 512].reshape(-1, 512) ** 2, 1) + 1e-12); step = np.r_[0, np.diff(l)]; at = np.arange(m)
    def frames(starts, first, last): k = np.zeros(m, bool); k[[i + j for i in starts for j in range(first, last) if i + j < m]] = True; return k
    up_, down_ = np.flatnonzero(step >= 10), np.flatnonzero(step <= -10); still = np.array([i >= 20 and np.ptp(l[i - 20:i + 1]) < 3 for i in at])
    where = {"steady": still, "attack": frames(up_, 0, 1), "recovery": frames(down_, 1, 9)}; out = {}
    for name, q in sets.items():
        e = bands(run(q, n.x, factor)) - n.target; e[~n.ok] = np.nan; s = e[n.low:].reshape(-1, SHORT); r = lambda v: float(np.sqrt(np.nanmean(v ** 2))) if np.isfinite(v).any() else nan
        out[name] = {"level": r(e), **{k: r(s[w]) for k, w in where.items()}, "recovery_highs": r(s[where["recovery"]][:, 3:]), "steady_offset_by_range": [float(np.nanmean(v)) if np.isfinite(v).any() else nan for v in s[still].T],
                     "offset_by_range": [float(np.nanmean(e[:n.low]))] + [float(np.nanmean(v)) for v in s.T], "waveform": float(waveform_error(after(run(q, hx, factor)), h)[0])}
    return {"frames": {k: int(w.sum()) for k, w in where.items()}, **out}

def interval(d):
    """Mean of the differences and its 95% interval over recordings (Student's t: they are few, and frames of one recording aren't independent)."""
    d = np.asarray(d, float); d = d[np.isfinite(d)]; n = len(d); half = float(student.ppf(0.975, n - 1) * d.std(ddof=1) / np.sqrt(n)) if n > 1 else nan
    return {"mean": float(d.mean()) if n else nan, "low": float(d.mean() - half) if n > 1 else nan, "high": float(d.mean() + half) if n > 1 else nan, "recordings": n, "better_in": int((d < 0).sum())}
def verdict(i, margin): return "better" if i["high"] < 0 else "worse" if i["low"] > 0 else "no worse" if i["high"] < margin else "not decided"

def unit(u, files, hz, channel, limits, least, factor=4):
    sets = {"first": np.array(values(u)), "second": np.array(list(load_second(u).values()))}
    def one(f): level, silent = hum(f[0], f[1], hz); return {"input": f[0][-15:-10], "split": f[2], "hum_dbfs": level, "silent_tenths": silent, "channel": channel(level), **measure(f[0], f[1], sets, factor)}
    with cf.ThreadPoolExecutor(6) as pool: rows = list(pool.map(one, files))
    group = {c: [r for r in rows if r["channel"] == c] for c in (1, 2)}; both = group[2]; mean = lambda rs, s, k: np.nanmean([r[s][k] for r in rs], 0)
    out = {"recordings": rows, "assigned": {"channel 1": len(group[1]), "channel 2": len(both), "neither": len(rows) - len(group[1]) - len(both)}, "enough": len(both) >= least}
    for c, rs in group.items():
        if rs: out[f"channel {c}"] = {"error": {s: {k: float(np.sqrt(np.nanmean([r[s][k] ** 2 for r in rs]))) for k in PARTS} | {"offset_by_range": mean(rs, s, "offset_by_range").tolist(), "waveform_worst": max(r[s]["waveform"] for r in rs)} for s in sets},
                                      "second_minus_first": {k: interval([r["second"][k] - r["first"][k] for r in rs]) for k in PARTS}}
    if group[1] and both: # how far the balance between the channels is off in steady sound: each channel's own error, second minus first
        own = mean(group[1], "first", "steady_offset_by_range"); out["balance_error_by_range"] = {"as_in_0.0.8": (mean(both, "first", "steady_offset_by_range") - own).tolist(), "with_second": (mean(both, "second", "steady_offset_by_range") - own).tolist()}
    if both:
        d, e = out["channel 2"]["second_minus_first"], out["channel 2"]["error"]["second"]
        out["verdict"] = {k: verdict(d[k], limits["margin"]) if out["enough"] else "too few recordings" for k in PARTS}
        out["met"] = {"level": e["level"] <= limits["level"], "offset": max(map(abs, e["offset_by_range"])) <= limits["offset"], "waveform": e["waveform_worst"] <= limits["waveform"]}
    return out

def show(u, o):
    print(f"{u}: {o['assigned']}")
    for r in o["recordings"]: print(f"  {r['input']} {r['split']:10s} hum {r['hum_dbfs'] if r['hum_dbfs'] is not None else nan:7.1f} channel {r['channel']}  first > second:", "  ".join(f"{k} {r['first'][k]:.3f} > {r['second'][k]:.3f}" for k in PARTS), r["frames"])
    for c in ("channel 1", "channel 2"):
        if c in o: print(f"  {c}:", "  ".join(f"{k} {o[c]['error']['first'][k]:.3f} > {o[c]['error']['second'][k]:.3f} ({d['mean']:+.3f}, {d['low']:+.3f} to {d['high']:+.3f}, better in {d['better_in']}/{d['recordings']})" for k, d in o[c]["second_minus_first"].items()))
    for k in ("balance_error_by_range", "verdict", "met"):
        if k in o: print(f"  {k}:", {a: [round(x, 3) for x in b] if isinstance(b, list) else b for a, b in o[k].items()})
