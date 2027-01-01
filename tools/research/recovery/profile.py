# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""profile.py FEED START WEIGHT | profile.py jacobian: the factor on R436 + R437 held, everything else that Own may change fitted again; 363, channel 1 (docs/RECOVERY_MECHANISM.md, identifiability).
Runs in a copy of the project's tools with the trial's model and setup.py (results/trial_falls). FALLS is WEIGHT."""
import os, sys
if sys.argv[1] != "jacobian": os.environ["FALLS"] = sys.argv[3] if float(sys.argv[3]) else "1e-6"
sys.path.insert(0, os.environ["TRIAL"]); from setup import *; import time
U, H = "363", 2e-3; NEVER = {"swing", "downBy1", "downBy2", "downBy3", "downBy4", *EXTRA, "idle"}
def begin_at(start): return begin(U) if start == "released" else np.array([json.load(open(f"{os.environ['TRIAL']}/{start}_{U}.json")).get(n, 0 if n in ("apart", "curve") else 1) for n in ALL])
if __name__ == "__main__":
    t0 = time.time(); I = items_for(U, 1); P = cf.ThreadPoolExecutor(5); w = [i.weight for i in I]
    def res(qs): J = [[P.submit(simulate, x, i) for i in I] for x in qs]; return [[j.result() for j in js] for js in J]
    flat = lambda R: np.concatenate([r * k for r, k in zip(R, w)]); cost = lambda r: float(2 * np.sum(np.sqrt(1 + r ** 2) - 1))
    if sys.argv[1] == "jacobian":
        for start in ("released", "Own"):
            q = begin_at(start); N = [n for n in ALL if n not in NEVER]; R0 = flat(res([q])[0]); J = np.stack([(flat(x) - R0) / H for x in res([move(q, H * e, N) for e in np.eye(len(N))])], 1); s = np.linalg.norm(J, axis=0); U_, sv, V = np.linalg.svd(J / s, full_matrices=False); C = np.linalg.inv(J.T @ J); d = np.sqrt(np.diag(C)); K = C / d / d[:, None]; f = N.index("feed")
            print(f"{start}: {len(N)} numbers, singular values of the scaled Jacobian", " ".join(f"{v:.3f}" for v in sv[[0, 1, 2, len(sv) // 2, -4, -3, -2, -1]]), f"(condition {sv[0] / sv[-1]:.0f})"); print("   weakest directions:", " | ".join(" ".join(f"{N[i]} {V[-k, i]:+.2f}" for i in np.argsort(-np.abs(V[-k]))[:5]) for k in (1, 2, 3)))
            print("   feed correlates with:", " ".join(f"{N[i]} {K[f, i]:+.2f}" for i in np.argsort(-np.abs(K[f]))[1:8]), "| pairs beyond 0.9:", ", ".join(f"{N[i]}/{N[j]} {K[i, j]:+.2f}" for i in range(len(N)) for j in range(i) if abs(K[i, j]) > .9))
        sys.exit()
    feed, start = float(sys.argv[1]), sys.argv[2]; q = begin_at(start); q[ALL.index("feed")] = feed; N = [n for n in ALL if n not in NEVER | {"feed"}]; R0 = res([q])[0]; c0 = first = cost(flat(R0)); lam = .03
    for it in range(int(sys.argv[4]) if len(sys.argv) > 4 else 5):
        r0 = flat(R0); J = np.stack([(flat(x) - r0) / H for x in res([move(q, H * e, N) for e in np.eye(len(N))])], 1); g, A = J.T @ r0, J.T @ J; tries = []
        for l in (lam / 10, lam, lam * 10): z = np.clip(-np.linalg.solve(A + l * np.eye(len(N)), g), -.6, .6); tries += [(l, move(q, k * z, N)) for k in (1, .5)]
        R = res([t[1] for t in tries]); C = [cost(flat(x)) for x in R]; b = int(np.argmin(C))
        if C[b] >= c0 * .998: break
        c0, (lam, q), R0 = C[b], tries[b], R[b]
    val = lambda n: q[ALL.index(n)]; need_ = abs(val("swing") * val("fet") / (begin(U)[ALL.index("swing")] * begin(U)[ALL.index("fet")]) - 1) < 1e-6
    print(json.dumps(dict(feed=feed, start=start, falls=float(sys.argv[3]), seconds=round(time.time() - t0), steps=it + 1, first=first, loss=c0, parts=parts(I, R0), invariant=bool(need_), **{n: float(val(n)) for n in ("fet", "soft", "swing", "below", "down", "up", "hears", "sense4", "start4")})), flush=True)
