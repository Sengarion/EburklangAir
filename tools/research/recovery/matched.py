# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""Matched falls: what the lateness goes with at equal starting states, and which part of the control path leaves the same pattern (H4, N1, N2, N4, N5). After loop.py."""
from loop import *
PARTS_ = {"residual charge -20%": dict(push=.8), "R435 current +10%": dict(r435=1.1), "R440 current +10%": dict(r440=1.1), "D408 -50 mV": dict(downAdd=-.05), "Q409 current -20%": dict(sink=.8)}
def window(t, ms=80): # the log's rows that count as "after a fall"
    f = np.zeros(len(t.up) // STEP + 2, np.uint8); r = t.row(t.at - 132)
    for a in r: f[a:a + int(ms / DT)] = 1
    return f
def states(t, log):
    a, z = t.row(t.at - 132), t.row(t.at + 30 * 44); s = lambda n: (log[n][z] - log[n][a])[:, 2:].mean(1); top = lambda n: np.array([log[n][max(i - 8, 0):i + 8, 2:].max(0).mean() for i in a])
    d408, r440 = s("d408"), s("r440"); X = t.still if False else None; hi = np.array([lev(sosfilt(SOS[4], t.x)[p + 176:p + 1764]) for p in t.at])
    return dict(v1=top("v1"), v2=top("v2"), emitter=top("emitter"), start=top("v2"), goal=t.goal, charge=s("charge"), leak=s("r435"), d408=d408, r440=r440, share=d408 / np.maximum(d408 + r440, 1e-9), conducts=s("conducts"), crest=t.crest, tilt=hi - t.goal, gap=np.array([(-log["d"][i:i + 40, 2:]).max(0).mean() for i in a]))
def fit_(rows, cols, y, w): # leave a recording out: coefficients, standard errors, share of the variance explained in recordings left out
    X = np.c_[np.ones(len(rows)), rows[:, cols]]; f = lambda m: np.linalg.lstsq(X[m], y[m], rcond=None)[0]; n = np.unique(w); J = np.array([f(w != k) for k in n]); p = np.concatenate([X[w == k] @ j for k, j in zip(n, J)]); q = np.concatenate([y[w == k] for k in n]); m0 = np.concatenate([np.full((w == k).sum(), y[w != k].mean()) for k in n])
    return f(w == w)[1:], np.sqrt((len(n) - 1) / len(n) * ((J - J.mean(0)) ** 2).sum(0))[1:], 1 - ((q - p) ** 2).sum() / ((q - m0) ** 2).sum()
if __name__ == "__main__":
    T = takes(); P = cf.ThreadPoolExecutor(6); O = pickle.load(open(LAB / "loop.pkl", "rb")); key = lambda t: f"{t.u} {t.c} {t.name}"; logs = list(P.map(lambda t: t.run(log=True)[1], T)); St = [states(t, l) for t, l in zip(T, logs)]
    N_ = ("start", "goal", "charge", "share", "conducts", "crest", "tilt"); unit10 = dict(start=.1, goal=10); Y = {}
    print("Lateness, ms, 5-18 kHz averaged per fall. Each column scaled to one standard deviation, except start (0.1 V) and destination (10 dB). R2: in recordings left out")
    for u in ("362", "363"):
        rows, y, w = [], [], []
        for i, (t, s) in enumerate(zip(T, St)):
            if t.u != u: continue
            l = np.nanmean(O[key(t)]["R"]["late"][1:], 0); ok = np.isfinite(l); rows.append(np.stack([s[n] for n in N_], 1)[ok]); y.append(l[ok]); w.append(np.full(ok.sum(), i))
        X, y, w = np.concatenate(rows), np.concatenate(y), np.concatenate(w); sc = np.array([unit10.get(n, X[:, j].std()) for j, n in enumerate(N_)]); X = X / sc; Y[u] = (X, y, w); print(f"  {u}: {len(y)} falls, RMS {rms(y):.2f} ms")
        print("    correlation of destination with charge, D408 share, conduction:", " ".join(f"{np.corrcoef(X[:, 1], X[:, j])[0, 1]:+.2f}" for j in (2, 3, 4)))
        for cols in ([0], [0, 1], [0, 2], [0, 3], [0, 1, 2], [0, 1, 3], [0, 1, 5, 6], [0, 1, 2, 3]):
            c, e, r2 = fit_(X, cols, y, w); print(f"    {' + '.join(N_[j] for j in cols):34s} R2 {r2:+.2f} |", " ".join(f"{N_[j]} {a:+.2f}±{b:.2f}" for j, a, b in zip(cols, c, e)))
        m = X[:, 0] * .1; q = np.quantile(m, (0, .33, .67, 1)); g = X[:, 1] * 10; print("    matched on the starting voltage: mean lateness (n), quieter half | louder half of the destinations")
        for a, b in zip(q[:-1], q[1:]): k = (m >= a) & (m <= b); h = np.median(g[k]); lo, hi = k & (g <= h), k & (g > h); print(f"      start {a:.2f}-{b:.2f} V: {y[lo].mean():+.2f} ({lo.sum()}) | {y[hi].mean():+.2f} ({hi.sum()});  D408 share {X[lo, 3].mean() * sc[3]:.2f} | {X[hi, 3].mean() * sc[3]:.2f};  destination {g[lo].mean():.0f} | {g[hi].mean():.0f} dBFS")
    # D408 itself
    print("\nN1, D408 in the 30 ms after the fall, bands 3 and 4: largest v2 - emitter, V, and D408's share of the discharge, by destination level")
    for u in ("362", "363"):
        gap, go, sh = (np.concatenate([s[n] for t, s in zip(T, St) if t.u == u]) for n in ("gap", "goal", "share")); print(f"  {u}:", " ".join(f"{a}..{a + 6}: {gap[m].mean():.2f} V {100 * sh[m].mean():.0f}% ({m.sum()})" for a in range(-60, -18, 6) if (m := (go >= a) & (go < a + 6)).sum() > 2))
    # which change has the pattern of the error?
    A = [window(t) for t in T]; jobs = [(i, n) for i in range(len(T)) for n in PARTS_]
    def change(a): i, n = a; t = T[i]; m = t.pieces(power(t.run(after=A[i], **PARTS_[n]))); b = O[key(t)]["R"]; return m - b["G"]
    C = dict(zip(jobs, P.map(change, jobs))); print("\nWhich change after falls has the pattern of the error? Size learnt on the other recordings of the unit, judged on the one left out: error removed, %, over 5-18 kHz, 4-80 ms")
    for u in ("362", "363"):
        I = [i for i, t in enumerate(T) if t.u == u]; E = {i: O[key(T[i])]["R"]["E"][1:] for i in I}; names = [n for n in PARTS_ if not (u == "363" and "Q409" in n)]
        def removed(ns):
            out, size = [], []
            for i in I:
                D_ = lambda j: np.stack([C[j, n][1:][np.isfinite(E[j])] for n in ns], 1); tr = [j for j in I if j != i]; c = np.linalg.lstsq(np.concatenate([D_(j) for j in tr]), -np.concatenate([E[j][np.isfinite(E[j])] for j in tr]), rcond=None)[0]; e = E[i][np.isfinite(E[i])]; out.append(1 - rms(e + D_(i) @ c) / rms(e)); size.append(c)
            return 100 * np.mean(out), sum(o > 0 for o in out), np.mean(size, 0)
        for ns in [[n] for n in names] + [names]: r, k, s = removed(ns); print(f"  {u} {ns[0] if len(ns) == 1 else 'all together':22s} {r:+5.1f}% ({k}/{len(I)})  size " + " ".join(f"{v:+.2f}" for v in s))
    # the same momentary gain
    print("\nN4, slope of the gain on its way back at the same momentary gain: hardware minus model, dB/ms, on starting voltage and destination level, with the gain itself in the regression")
    for u in ("362", "363"):
        for r in range(1, 6):
            rows = []
            for i, t in enumerate(T):
                if t.u != u: continue
                o = O[key(t)]["R"]; Gh, Gm = t.target[r] - t.X[r], o["G"][r] - t.X[r]
                for k in range(len(t.at)):
                    ok = t.ok[r, k]
                    if ok.sum() < 6 or np.ptp(Gm[k][ok]) < 3: continue
                    sh, sm = np.gradient(Gh[k], TIME), np.gradient(Gm[k], TIME); s = np.argsort(Gm[k][ok]); g, v = Gm[k][ok][s], sm[ok][s]
                    for x, a in zip(Gh[k][ok], sh[ok]):
                        if g[0] < x < g[-1]: rows.append((a - np.interp(x, g, v), St[i]["start"][k] * 10, t.goal[k] / 10, x, x * x, i))
            R = np.array(rows); c, e, _ = fit_(R[:, 1:5], [0, 1, 2, 3], R[:, 0], R[:, 5]); print(f"  {u} {RANGE[r][0] // 1000}-{RANGE[r][1] // 1000} kHz: per 0.1 V start {c[0]:+.4f}±{e[0]:.4f}, per 10 dB destination {c[1]:+.4f}±{e[1]:.4f} (n={len(R)}, typical slope {np.mean([np.nanmean(np.abs(np.gradient(O[key(t)]['R']['G'][r] - t.X[r], TIME, axis=1))) for t in T if t.u == u]):.3f})")
