# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""joint.py CHANNELS WHAT START [bursts]: a free curve of the gain cell and the control path, fitted together (amendment 2). CHANNELS: 362:1,363:1,...; WHAT: curve, control, both; START: released or schematic.
Learnt on steady sound and falls of a channel's other recordings, judged on the one left out. bursts: the sine bursts of 10 and 100 ms take part too (added after robust.py). After loop.py."""
from bound import *
STEPS = int(os.environ.get("STEPS", "6")); n = 14; k = np.linspace(-1.5, 1.0, n); STIFF = .01 * (n / 20) ** 4; D2 = np.diff(np.eye(n), 2, axis=0); PEN = np.linalg.cholesky(STIFF * .02 * D2.T @ D2 + 1e-4 * np.eye(n)).T
ADDS = {"below", "down", "up", "idle"}; SCHEMATIC = dict(below=.27, down=.6, feed=1., idle=.6)
def control(u): return ["feed", "below", "down", "up", "upOhms", "hold1"] + (["idle"] if u == "362" else [])
def put(q, names, z): q = q.copy(); [q.__setitem__(NAMES.index(a), q[NAMES.index(a)] + v if a in ADDS else q[NAMES.index(a)] * np.exp(v)) for a, v in zip(names, z)]; return q
if __name__ == "__main__":
    chans, what, start = [(a[:3], int(a[4])) for a in sys.argv[1].split(",")], sys.argv[2], sys.argv[3]; bursts = "bursts" in sys.argv; P = cf.ThreadPoolExecutor(7); O = pickle.load(open(LAB / "loop.pkl", "rb")); key = lambda t: f"{t.u} {t.c} {t.name}"; rows = probes(); result = {}
    for u, c in chans:
        T = takes([(u, c, m) for m in TRAINING[u, c]]); q0 = numbers(u, c); names = [] if what == "curve" else control(u); nc = 0 if what == "control" else n; ch = f"{u}_ch{c}"; B = timing(rows, 10, ch) + timing(rows, 100, ch); X = [up(i.x, 4) for i in B]; cols = names + [f"knot{i}" for i in range(nc)]
        x0 = np.zeros(len(cols))
        if start == "schematic":
            for i, a in enumerate(names):
                if a in SCHEMATIC: v = q0[NAMES.index(a)]; x0[i] = SCHEMATIC[a] - v if a in ADDS else np.log(SCHEMATIC[a] / v)
        both = lambda x: (put(q0, names, x[:len(names)]), table(x[len(names):], k, 4, q0) if nc else None)
        def rec(t, x): q, tb = both(x); P_ = power(t.run(q, mode=2 if nc else 0, table=tb)); s = t.still(P_) - t.still(t.Ph) - LOST[:, None]; s = s[np.isfinite(s) & (t.still(t.Ph) > 10 * np.log10(2048) - 75)]; e = (t.pieces(P_) - t.target)[t.ok]; return np.r_[s / np.sqrt(len(s)), e / np.sqrt(len(e))]
        def burst(i, x): q, tb = both(x); z = db(phasor(simulate_up(q, X[i], mode=2 if nc else 0, table=tb)[::4], B[i].f, B[i].win, B[i].hop)[1] / B[i].zx) - B[i].target; m = B[i].recovery | B[i].attack; return z[m] / np.sqrt(m.sum())
        items = [(lambda x, t=t: rec(t, x)) for t in T] + ([(lambda x, i=i: burst(i, x)) for i in range(len(B))] if bursts else []); w = np.array([1.] * len(T) + [1 / np.sqrt(3)] * (len(items) - len(T)))
        folds = [[j for j in range(len(items)) if j != f] for f in range(len(T))] + [list(range(len(items)))]; folds = folds if len(T) > 1 else folds[-1:]; pen = lambda x: np.r_[PEN @ x[len(names):] * np.sqrt(len(T))] if nc else np.zeros(0)
        h = np.array([2e-2] * len(names) + [5e-2] * nc); evaluate = lambda xs: [list(r) for r in zip(*[iter(P.map(lambda a: items[a[1]](a[0]), [(x, j) for x in xs for j in range(len(items))]))] * len(items))]
        x = [x0.copy() for _ in folds]; r = [evaluate([x0])[0]] * len(folds); cost = lambda R, x, f: sum((w[j] ** 2) * float(R[j] @ R[j]) for j in f) + float(pen(x) @ pen(x)); best = [cost(R, a, f) for R, a, f in zip(r, x, folds)]; first = best[-1]; lam = [1e-3] * len(folds); live = [True] * len(folds)
        for it in range(STEPS):
            if not any(live): break
            if it in (0, 1, 2, 4) or it > 5: mid = np.mean(x, 0); V = evaluate([mid] + [mid + h[i] * np.eye(len(cols))[i] for i in range(len(cols))]); J = [np.stack([(V[i + 1][j] - V[0][j]) / h[i] for i in range(len(cols))], 1) for j in range(len(items))]
            tries = []
            for a, f in enumerate(folds):
                A = sum(w[j] ** 2 * J[j].T @ J[j] for j in f); g = sum(w[j] ** 2 * J[j].T @ r[a][j] for j in f)
                if nc: A[len(names):, len(names):] += len(T) * PEN.T @ PEN; g[len(names):] += len(T) * PEN.T @ PEN @ x[a][len(names):]
                for l in (lam[a] / 10, lam[a] * 3, lam[a] * 100):
                    if live[a]: tries.append((a, l, x[a] + np.clip(-np.linalg.solve(A + l * np.diag(np.diag(A) + 1e-6), g), -.5, .5)))
            for (a, l, y), R in zip(tries, evaluate([t[2] for t in tries])):
                v = cost(R, y, folds[a])
                if v < best[a]: best[a], x[a], r[a], lam[a] = v, y, R, l
            # a fold that no longer gains stays where it is
            new = best[:]; live = [it < 2 or (prev[a] - new[a]) > .003 * new[a] for a in range(len(folds))]; prev = new
        full = x[-1]; q, tb = both(full); out = {"fit": [first, best[-1]], "numbers": {a: float(q[NAMES.index(a)]) for a in names}, "curve": full[len(names):].tolist(), "rows": []}
        for a, t in enumerate(T if len(T) > 1 else []): qa, ta = both(x[a]); z = measure(t, t.run(qa, mode=2 if nc else 0, table=ta), O[key(t)]["R"]["G"]); out["rows"].append({m: 100 * (1 - z[m] / O[key(t)]["R"][m]) for m in ("steady", "recovery", "lateness", "attack")} | {"late": z["late"][1:].tolist()})
        e = lambda x, pick: rms(np.concatenate([(db(phasor(simulate_up(both(x)[0], X[i], mode=2 if nc else 0, table=both(x)[1])[::4], b.f, b.win, b.hop)[1] / b.zx) - b.target)[getattr(b, pick)] for i, b in enumerate(B)])); out["bursts"] = {p: [e(np.zeros(len(cols)), p), e(full, p)] for p in ("recovery", "attack")}
        m = lambda s: f"{np.mean([a[s] for a in out['rows']]):+.0f}% ({sum(a[s] > 0 for a in out['rows'])}/{len(out['rows'])})" if out["rows"] else "-"; result[f"{u} {c}"] = out
        print(f"{u} ch{c} {what:7s} from {start:9s}{' with bursts' if bursts else ''} | loss {first:.4f} > {best[-1]:.4f} | left out: " + ", ".join(f"{s} {m(s)}" for s in ("steady", "recovery", "lateness", "attack")) + f" | sine bursts: recovery {out['bursts']['recovery'][0]:.3f} > {out['bursts']['recovery'][1]:.3f}, attack {out['bursts']['attack'][0]:.3f} > {out['bursts']['attack'][1]:.3f} | " + " ".join(f"{a} {q0[NAMES.index(a)]:.3g}>{v:.3g}" for a, v in out["numbers"].items()), flush=True)
    (LAB / f"joint_{what}_{start}{'_bursts' if bursts else ''}{'_long' if STEPS > 6 else ''}_{sys.argv[1].replace(':', '').replace(',', '_')}.json").write_text(json.dumps(result))
