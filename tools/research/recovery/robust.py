# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""Tries to break the curve estimated inside the loop from steady noise: other knots and penalties, the wrong channel's curve, and sine recordings it never saw. After bound.py. Writes curve.json."""
from bound import *
if __name__ == "__main__":
    O = pickle.load(open(LAB / "loop.pkl", "rb")); T = takes(); P = cf.ThreadPoolExecutor(12); key = lambda t: f"{t.u} {t.c} {t.name}"; same = lambda t: [i for i, o in enumerate(T) if (o.u, o.c) == (t.u, t.c) and o is not t]; G = {key(t): O[key(t)]["R"]["G"] for t in T}
    def score(curves, k, which): # share removed in steady sound, recovery, lateness
        Z = list(P.map(lambda t: measure(t, t.run(mode=2, table=table(curves[key(t)], k, 4, t.q)), G[key(t)]), which)); R = [O[key(t)]["R"] for t in which]
        return {u: [100 * np.mean([1 - z[m] / r[m] for t, z, r in zip(which, Z, R) if t.u == u]) for m in ("steady", "recovery", "lateness", "attack")] for u in ("362", "363")}
    show = lambda d: "   ".join(f"{u}: " + " ".join(f"{v:+4.0f}" for v in x) for u, x in d.items()); most = [t for t in T if same(t)]
    print("Share removed in recordings left out, %: steady, recovery, lateness, attack"); full = {}
    for n in (10, 14, 20, 28):
        k = np.linspace(-1.5, 1.0, n); L = closed(T, P, k)
        for stiff in (.003, .03, .3):
            s = stiff * (n / 20) ** 4; c = {key(t): smooth([L[i] for i in same(t)], n, s) for t in most}; print(f"  {n} knots, penalty {stiff:5.3f} |", show(score(c, k, most)))
            if (n, stiff) == (20, .03): full = {g: smooth([L[i] for i, o in enumerate(T) if (o.u, o.c) == g], n, s) for g in GROUPS}; keep = k
    print("Controls with the curve of 20 knots, 0.03:")
    for name, other in (("the unit's other channel", lambda u, c: (u, 3 - c)), ("the other unit, same channel", lambda u, c: ("363" if u == "362" else "362", c))): print(f"  {name:30s} |", show(score({key(t): full[other(t.u, t.c)] for t in T}, keep, T)))
    print(f"  {'its own curve upside down':30s} |", show(score({key(t): -full[t.u, t.c] for t in T}, keep, T)))
    (LAB / "curve.json").write_text(json.dumps({"knots": keep.tolist(), **{f"{u} {c}": v.tolist() for (u, c), v in full.items()}}, indent=1)); rows = probes()
    print("\nSines, never used for the curve: RMS error, dB, released > with the curve in the loop")
    for u, c in GROUPS:
        q, ch, tb = numbers(u, c), f"{u}_ch{c}", table(full[u, c], keep, 4, numbers(u, c)); out = []
        for name, items in (("ramps 500 Hz to 18 kHz", [Sine(r, ch, 30) for r in rows if r["probe_type"] == "sine_ramp" and r["frequency"] >= 500]), ("bursts 10 ms: recovery", timing(rows, 10, ch)), ("bursts 100 ms: recovery", timing(rows, 100, ch)), ("attack", timing(rows, 100, ch))):
            pick = (lambda i: i.ok) if name.startswith("ramps") else (lambda i: i.recovery) if "recovery" in name else (lambda i: i.attack); e = {m: [] for m in (0, 2)}
            for i in items:
                x = up(i.x, 4)
                for m in e: z = db(phasor(simulate_up(q, x, mode=m, table=tb)[::4], i.f, i.win, i.hop)[1] / i.zx) - i.target; e[m].append(z[pick(i)])
            out.append(f"{name} {rms(np.concatenate(e[0])):.3f} > {rms(np.concatenate(e[2])):.3f}" + ("" if name.startswith("ramps") else " (" + ", ".join(f"{i.f:.0f} Hz {rms(a):.2f} > {rms(b):.2f}" for i, a, b in zip(items, e[0], e[2])) + ")"))
        print(f"  {u} ch{c}: " + "\n            ".join(out))
