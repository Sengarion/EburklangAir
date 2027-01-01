# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""The static correction outside the loop (F), inside (C), and estimated again inside (C2), against the released model (R), on recordings it wasn't estimated from. After static.py."""
import pickle
from static import *
def attack(t): # pieces of 2 ms, 2 to 12 ms after the noise rises by 10 dB or more
    e = (np.arange(2, 13, 2) * 44.1).astype(int); a = jumps(t.x); return lambda P: 10 * np.log10(np.diff(P[:, a[:, None] + e], axis=2) + 1e-12)
def measure(t, y, G0=None):
    P = power(y); m = t.pieces(P); E = np.where(t.ok, m - t.target, np.nan); G = (m if G0 is None else G0) - t.X; at = attack(t); ea = at(P) - at(t.Ph) - LOST[:, None, None]; es = t.still(P) - t.still(t.Ph) - LOST[:, None]
    late = np.array([[lateness(G[r, k], E[r, k], t.ok[r, k]) for k in range(len(t.at))] for r in range(6)]); two = np.array([[lateness(G[r, k], E[r, k], t.ok[r, k], True) for k in range(len(t.at))] for r in range(6)])
    return {"E": E, "late": late, "shift": two[:, :, 0], "offset": two[:, :, 1], "recovery": rms(E[1:]), "lateness": rms(late[1:]), "attack": rms(np.where(at(t.Ph) > -62, ea, np.nan)[1:]), "steady": rms(es), "G": m}
def gate_at(t, log): i = t.row(t.at - 132); return np.array([log["gate"][max(a - 8, 0):a + 8].max(0) for a in i]) - t.q[9:13]
def slopes(rows): # ms per 0.1 V of starting gate voltage and per 10 dB of destination, with standard errors from leaving recordings out
    r = np.array(rows, float); r = r[np.isfinite(r).all(1)]; f = lambda r: np.linalg.lstsq(np.c_[np.ones(len(r)), r[:, 1] * 10, r[:, 2] / 10], r[:, 0], rcond=None)[0][1:]
    names = np.unique(r[:, 3]); j = np.array([f(r[r[:, 3] != n]) for n in names]); return f(r), np.sqrt((len(names) - 1) / len(names) * np.sum((j - j.mean(0)) ** 2, 0)) if len(names) > 1 else np.full(2, np.nan)
if __name__ == "__main__":
    S = json.loads((LAB / "static.json").read_text()); j, k = S["coordinate"], np.array(S["knots"]); N, Rm = pickle.load(open(LAB / "steady.pkl", "rb")); T = takes(); P = cf.ThreadPoolExecutor(8); key = lambda t: f"{t.u} {t.c} {t.name}"
    # C2: what each knot does inside the loop
    def inside(a):
        x, q, still = a; base = still(simulate_up(q, x)); return base, np.stack([(still(simulate_up(q, x, mode=2, table=table(np.eye(KNOTS)[i] * 0.1, k, j, q))) - base) / 0.1 for i in range(KNOTS)], -1)
    def item(t): b, A = inside((t.up, t.q, lambda y: t.still(power(down(y, 4))).T)); e = b - t.still(t.Ph).T - LOST; e = np.where(t.still(t.Ph).T > 10 * np.log10(2048) - 75, e, np.nan); return A.reshape(-1, KNOTS), e.ravel()
    def ramp(a):
        u, c, f = a; r = next(r for r in probes() if r["probe_type"] == "sine_ramp" and r["frequency"] == f); i = Sine(r, f"{u}_ch{c}", 30); b, A = inside((up(i.x, 4), numbers(u, c), lambda y: db(phasor(y[::4], i.f, i.win, i.hop)[1] / i.zx))); return A, np.where(i.ok, b - i.target, np.nan)
    L = list(P.map(item, T)); Q = dict(zip([(u, c, f) for u, c in GROUPS for f in (500, 5000, 18000)], P.map(ramp, [(u, c, f) for u, c in GROUPS for f in (500, 5000, 18000)])))
    def solve(items, stiff=0.3):
        M, v = np.zeros((KNOTS,) * 2), np.zeros(KNOTS)
        for A, e in items: z = np.isfinite(e); M += A[z].T @ A[z] / z.sum(); v -= A[z].T @ e[z] / z.sum()
        D2 = np.diff(np.eye(KNOTS), 2, axis=0); return np.linalg.solve(M + stiff * D2.T @ D2 * 0.02 * len(items) + 1e-4 * len(items) * np.eye(KNOTS), v)
    c2 = {key(t): solve([L[i] for i, o in enumerate(T) if (o.u, o.c) == (t.u, t.c) and o is not t] + [Q[t.u, t.c, f] for f in (500, 5000, 18000)]) for t in T}
    def one(t):
        c = np.array(S["left_out"][key(t)]); y, log = t.run(log=True); out = {"R": measure(t, y)}; G = out["R"]["G"]
        tb = table(c, k, j, t.q); out["F"] = measure(t, t.run(mode=1, table=tb), G); out["C"] = measure(t, t.run(mode=2, table=tb), G); out["C2"] = measure(t, t.run(mode=2, table=table(c2[key(t)], k, j, t.q)), G); out["gate"] = gate_at(t, log); return out
    O = list(P.map(one, T)); pickle.dump({key(t): o for t, o in zip(T, O)}, open(LAB / "loop.pkl", "wb")); V = ("R", "F", "C", "C2"); M = ("steady", "recovery", "lateness", "attack")
    print("RMS, recordings left out, 5-18 kHz: steady and recovery in dB, lateness in ms, attack in dB. R released, F frozen, C in the loop, C2 in the loop, estimated there")
    for t, o in zip(T, O): print(f"  {key(t):12s}", " | ".join(f"{m} " + " ".join(f"{o[v][m]:.3f}" for v in V) for m in M))
    print("\nShare removed against R, % (mean over recordings; recordings that got better)")
    for m in M: print(f"  {m:9s}", "   ".join(f"{v} {100 * np.mean([1 - o[v][m] / o['R'][m] for o in O]):+.0f}% ({sum(o[v][m] < o['R'][m] for o in O)}/12)" for v in V[1:]), "  by unit: " + "; ".join(f"{u} " + " ".join(f"{100 * np.mean([1 - o[v][m] / o['R'][m] for t, o in zip(T, O) if t.u == u]):+.0f}%" for v in V[1:]) for u in ("362", "363")))
    print("\nWith an offset besides the shift: RMS of the shift, ms, and of the offset, dB, in R; and how well each explains the recovery error")
    for u in ("362", "363"):
        sh, of, la = (np.concatenate([o["R"][x][1:].ravel() for t, o in zip(T, O) if t.u == u]) for x in ("shift", "offset", "late")); z = np.isfinite(sh) & np.isfinite(la); print(f"  {u}: shift alone {rms(la[z]):.2f} ms; together: shift {rms(sh[z]):.2f} ms, offset {rms(of[z]):.2f} dB (mean {np.mean(of[z]):+.2f}); n={z.sum()}")
    print("\nWhat the lateness depends on: ms per 0.1 V of gate voltage at the fall (band 4) and per 10 dB of destination level, 5-18 kHz")
    for u in ("362", "363"):
        for v in V: (a, b), (sa, sb) = slopes([(x, o["gate"][i, 3], t.goal[i], ALL.index((t.u, t.c, t.name))) for t, o in zip(T, O) if t.u == u for r in range(1, 6) for i, x in enumerate(o[v]["late"][r])]); print(f"  {u} {v:3s} start {a:+.2f} ± {sa:.2f}, destination {b:+.2f} ± {sb:.2f}")
    # the same gate voltage, once in steady sound and once on the way back
    print("\nAt the same gate voltage of band 4, 10-18 kHz, model minus hardware, dB: steady | during the recovery"); B = np.arange(-1.3, 1.0, 0.2)
    for g in GROUPS:
        sx, se, rx, re_ = [], [], [], []
        for t, o in zip(T, O):
            if (t.u, t.c) != g: continue
            s = next(s for s in N if (s.u, s.c, s.name) == (t.u, t.c, t.name)); sx.append(s.x[4][:, 3]); se.append(np.nanmean(s.error[:, 3:], 1)); _, log = t.run(log=True)
            for i, p in enumerate(t.at): r = t.row(p + (TIME * 44.1).astype(int)); rx.append(log["gate"][r, 3] - t.q[12]); re_.append(np.nanmean(o["R"]["E"][3:, i], 0))
        sx, se, rx, re_ = map(np.concatenate, (sx, se, rx, re_)); f = lambda x, e: " ".join(f"{np.nanmean(e[m]):+.2f}" if (m := (x >= a) & (x < a + .2)).sum() > 7 else "  .  " for a in B); print("  gate - start, V   ", " ".join(f"{a + .1:+.1f} " for a in B)) if g == GROUPS[0] else None; print(" ", *g, "steady  ", f(sx, se)); print(" ", *g, "recovery", f(rx, re_))
