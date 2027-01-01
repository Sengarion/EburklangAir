# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""The joint fit against recordings it never had: the unit's other channel (with that channel's own gains), and steady sines. After joint.py."""
from figures import *
from joint import ADDS, control, n, k
from parameters import SECOND
if __name__ == "__main__":
    O = pickle.load(open(LAB / "loop.pkl", "rb")); T = takes(); P = cf.ThreadPoolExecutor(5); key = lambda t: f"{t.u} {t.c} {t.name}"; rows = probes(); ramps = [r for r in rows if r["probe_type"] == "sine_ramp" and r["frequency"] >= 500]
    def model(v, u, c, source): # the control path's numbers and the curve of channel "source", everything else of channel c
        f = load_(v)[f"{u} {source}"]; q = numbers(u, c).copy(); s = numbers(u, source)
        for a, x in f["numbers"].items(): i = NAMES.index(a); q[i] = q[i] + x - s[i] if a in ADDS else q[i] * x / s[i]
        return q, table(np.array(f["curve"]), k, 4, q) if f["curve"] else None
    for v in ("curve_released_bursts", "control_schematic_bursts", "both_released_bursts", "both_schematic_bursts"):
        print(v)
        for u, c in GROUPS:
            m = [model(v, u, c, s) for s in (c, 3 - c)]; t_ = [t for t in T if (t.u, t.c) == (u, c)]; mode = lambda tb: 0 if tb is None else 2
            z = list(P.map(lambda t: measure(t, t.run(m[1][0], mode=mode(m[1][1]), table=m[1][1]), O[key(t)]["R"]["G"]), t_)); sh = [f"{s} {100 * np.mean([1 - a[s] / O[key(t)]['R'][s] for t, a in zip(t_, z)]):+.0f}%" for s in ("steady", "recovery", "lateness", "attack")]
            def e(r): i = Sine(r, f"{u}_ch{c}", 30); x = up(i.x, 4); return [(db(phasor(simulate_up(q, x, mode=mode(tb), table=tb)[::4], i.f, i.win, i.hop)[1] / i.zx) - i.target)[i.ok] for q, tb in ((numbers(u, c), None), m[0])]
            E = list(P.map(e, ramps)); print(f"  {u} ch{c}: with channel {3 - c}'s control path and curve, share removed: {', '.join(sh)} | steady sines, own fit: " + ", ".join(f"{r['frequency']:.0f} Hz {rms(a):.3f} > {rms(b):.3f}" for r, (a, b) in zip(ramps, E)))
