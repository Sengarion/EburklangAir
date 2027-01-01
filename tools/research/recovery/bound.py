# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""Amendment 1 of docs/RECOVERY_MECHANISM.md: a finer static correction, and how much any curve over the gate voltage could explain of the recovery. After loop.py."""
from loop import *
import loop, static
FINE = 20
def closed(T, P, k): # what each knot does inside the loop, in steady sound
    n = len(k); tb = lambda i, q: table(np.eye(n)[i] * 0.1, k, 4, q)
    def one(a): t, i = a; return t.still(power(t.run(mode=2, table=tb(i, t.q)))).T
    R = list(P.map(one, [(t, i) for t in T for i in range(n)])); B = list(P.map(lambda t: t.still(power(t.run())).T, T)); out = []
    for m, (t, b) in enumerate(zip(T, B)): e = np.where(t.still(t.Ph).T > 10 * np.log10(2048) - 75, b - t.still(t.Ph).T - LOST, np.nan); out.append((np.stack([(R[m * n + i] - b) / 0.1 for i in range(n)], -1).reshape(-1, n), e.ravel()))
    return out
def smooth(items, n, stiff):
    M, v = np.zeros((n, n)), np.zeros(n)
    for A, e in items: z = np.isfinite(e); M += A[z].T @ A[z] / z.sum(); v -= A[z].T @ e[z] / z.sum()
    D2 = np.diff(np.eye(n), 2, axis=0); return np.linalg.solve(M + stiff * 0.02 * len(items) * D2.T @ D2 + 1e-4 * len(items) * np.eye(n), v)
if __name__ == "__main__":
    N, Rm = pickle.load(open(LAB / "steady.pkl", "rb")); O = pickle.load(open(LAB / "loop.pkl", "rb")); T = takes(); P = cf.ThreadPoolExecutor(10); key = lambda t: f"{t.u} {t.c} {t.name}"; same = lambda t: [i for i, o in enumerate(T) if (o.u, o.c) == (t.u, t.c) and o is not t]
    k = np.linspace(-1.5, 1.0, FINE); stiff = 0.03; own = {key(s): estimate([o for o in N if (o.u, o.c) == (s.u, s.c) and o is not s] + Rm[s.u, s.c], 4, k, stiff) for s in N}; L = closed(T, P, k); c2 = {key(t): smooth([L[i] for i in same(t)], FINE, stiff) for t in T if same(t)}
    def run(t):
        G = O[key(t)]["R"]["G"]; out = {"R": O[key(t)]["R"], "F": measure(t, t.run(mode=1, table=table(own[key(t)], k, 4, t.q)), G), "C": measure(t, t.run(mode=2, table=table(own[key(t)], k, 4, t.q)), G)}
        if key(t) in c2: out["C2"] = measure(t, t.run(mode=2, table=table(c2[key(t)], k, 4, t.q)), G)
        return out
    Z = list(P.map(run, T)); print(f"Fine, {FINE} knots. Share removed, % (recordings better)")
    for m in ("steady", "recovery", "lateness", "attack"): print(f"  {m:9s}", "   ".join(f"{v} {100 * np.mean([1 - z[v][m] / z['R'][m] for z in Z if v in z]):+.0f}% ({sum(z[v][m] < z['R'][m] for z in Z if v in z)}/{sum(v in z for z in Z)})" for v in ("F", "C", "C2")), "  by unit:", "; ".join(f"{u} " + " ".join(f"{100 * np.mean([1 - z[v][m] / z['R'][m] for t, z in zip(T, Z) if t.u == u and v in z]):+.0f}%" for v in ("F", "C", "C2")) for u in ("362", "363")))
    # upper bound: frozen sensitivities during the recovery
    def rec(t):
        y, log = t.run(log=True); b = t.pieces(power(y)); S = np.stack([(t.pieces(power(t.run(mode=1, table=only(c, TENTH)))) - b) / 0.1 for c in range(4)], -1); e = np.where(t.ok, b - t.target, np.nan); r = t.row(t.at[:, None] + (TIME * 44.1).astype(int)); x = log["gate"][r] - t.q[9:13]
        H = hats(x, k); A = np.einsum("rkpb,kpbn->rkpbn", S, H); return A[1:], e[1:], x
    X = list(P.map(rec, T)); res = {}
    for name, per in (("one curve", False), ("a curve for each band", True)):
        d = [((a.reshape(-1, 4 * FINE) if per else a.sum(3).reshape(-1, FINE)), e.ravel()) for a, e, _ in X]; row = []
        for i, t in enumerate(T):
            if not same(t): continue
            items = [d[j] for j in same(t)]; n = d[0][0].shape[1]; M = np.zeros((n, n)); v = np.zeros(n)
            for A, e in items: z = np.isfinite(e); M += A[z].T @ A[z] / z.sum(); v -= A[z].T @ e[z] / z.sum()
            D2 = np.diff(np.eye(FINE), 2, axis=0); pen = stiff * 0.02 * len(items) * D2.T @ D2 + 1e-4 * len(items) * np.eye(FINE); c = np.linalg.solve(M + (np.kron(np.eye(4), pen) if per else pen), v); A, e = d[i]; f = (e + A @ c).reshape(X[i][1].shape); G = (O[key(t)]["R"]["G"] - t.X)[1:]
            la = np.array([[lateness(G[r, q], f[r, q], t.ok[r + 1, q]) for q in range(len(t.at))] for r in range(5)]); row.append((t, 1 - rms(f) / rms(e), 1 - rms(la) / O[key(t)]["R"]["lateness"], c))
        print(f"\nUpper bound, {name} over the gate voltage, learnt from the recovery of other recordings: recovery error {100 * np.mean([r[1] for r in row]):+.0f}% removed ({sum(r[1] > 0 for r in row)}/{len(row)}), lateness {100 * np.mean([r[2] for r in row]):+.0f}% ({sum(r[2] > 0 for r in row)}/{len(row)})")
        for u in ("362", "363"): print(f"   {u}: recovery", " ".join(f"{100 * r[1]:+.0f}" for r in row if r[0].u == u), "| lateness", " ".join(f"{100 * r[2]:+.0f}" for r in row if r[0].u == u))
        if not per:
            print("   gate - start ", " ".join(f"{a:+5.2f}" for a in k[4:17]))
            for g in GROUPS:
                r = [r[3] for r in row if (r[0].u, r[0].c) == g]
                if r: print("   recovery", *g, " ", " ".join(f"{a:+5.2f}" for a in np.mean(r, 0)[4:17])); print("   steady  ", *g, " ", " ".join(f"{a:+5.2f}" for a in np.mean([own[q] for q in own if q.startswith(f"{g[0]} {g[1]}")], 0)[4:17])); print("   in loop ", *g, " ", " ".join(f"{a:+5.2f}" for a in np.mean([c2[q] for q in c2 if q.startswith(f"{g[0]} {g[1]}")], 0)[4:17]))
