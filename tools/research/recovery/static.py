# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""The steady error and a smooth correction of the gain cells that would remove it, from steady sound only (docs/RECOVERY_MECHANISM.md). Writes static.json into the folder EBURKLANGAIR_LAB."""
from lab import *
COORD = ("input level", "detector level", "gain", "gate voltage", "gate above start"); KNOTS = 8; TENTH = 10 ** (0.1 / 20); only = lambda b, f: np.tile(np.where(np.arange(4) == b, f, 1.0)[:, None], (1, 512))
class Steady:
    """error: model minus hardware, dB. S: what 0.1 dB in each band does to the coherent sum, per dB. x: the five quantities for each band, one row per piece."""
    def __init__(s, kind, u, c, name): s.kind, s.u, s.c, s.name = kind, u, c, name
    def state(s, q, log, starts, length, x):
        k = [(slice(a * 4 // STEP, (a + length) * 4 // STEP)) for a in starts]; m = lambda n: np.array([log[n][i].mean(0) for i in k]); start = q[9:13]
        det = np.array([10 * np.log10((log["drive2"][i.stop - 1] - log["drive2"][i.start]) / ((i.stop - i.start) * STEP) + 1e-12) for i in k]); inp = np.array([[lev(x[a:a + length])] * 4 for a in starts])
        gate = m("gate"); return np.stack([inp, det, 20 * np.log10(m("cell")), gate, gate - start])          # quantity, piece, band
def noise_item(t):
    s = Steady("noise", t.u, t.c, t.name); y, log = t.run(log=True); base = t.still(power(y)); s.error = (base - t.still(t.Ph) - LOST[:, None]).T
    s.S = np.stack([(t.still(power(t.run(mode=1, table=only(b, TENTH)))) - base).T / 0.1 for b in range(4)], 2); s.x = s.state(t.q, log, t.steady, 2048, t.x); ok = t.still(t.Ph).T > 10 * np.log10(2048) - 75; s.error = np.where(ok, s.error, np.nan); return s
def ramp_items(u, c):
    out, q, ch = [], numbers(u, c), f"{u}_ch{c}"
    for r in probes():
        if r["probe_type"] == "sine_ramp" and r["frequency"] >= 500:
            i = Sine(r, ch, 30); xu = up(i.x, 4); z = lambda y: db(phasor(y[::4], i.f, i.win, i.hop)[1] / i.zx); y, log = simulate_up(q, xu, log=True); base = z(y); a = np.arange(len(base)) * i.hop; k = i.ok[:len(base)]; s = Steady("sine ramp", u, c, f"{i.f:.0f} Hz")
            s.error = np.where(k, base - i.target, np.nan)[:, None]; s.S = np.stack([(z(simulate_up(q, xu, mode=1, table=only(b, TENTH))) - base)[:, None] / 0.1 for b in range(4)], 2); s.x = s.state(q, log, a, i.win, i.x); out.append(s)
    r = next(r for r in probes() if r["probe_type"] == "mls_ramp"); t = Take.__new__(Take); t.x = heard(read(r["audio_in_path"])); hw = read(r[f"encode_path_{ch}"]); t.q, t.u, t.c, t.name = q, u, c, "ramp"; t.up = up(t.x, 4); t.Ph = power(hw); t.steady = np.arange(FS, len(t.x) - 4096, 2048 * 3); s = noise_item(t); s.kind = "noise ramp"; return out + [s]
def hats(x, k): x = np.clip(x, k[0], k[-1]); return np.stack([np.interp(x, k, e) for e in np.eye(len(k))], -1)
def design(s, j, k, bands=None):
    """Rows: range and piece; columns: knots (times 4 when every band has a curve of its own)."""
    H = hats(s.x[j], k); A = np.einsum("prb,pbk->prbk", s.S, H); A = A.sum(2) if bands is None else A.reshape(*A.shape[:2], -1); return A.reshape(-1, A.shape[-1]), s.error.ravel()
def estimate(items, j, k, stiff=0.3, bands=None):
    n = len(k); M = np.zeros((n * (1 if bands is None else 4),) * 2); v = np.zeros(len(M))
    for s in items:
        A, e = design(s, j, k, bands); z = np.isfinite(e); w = 1 / z.sum(); M += w * A[z].T @ A[z]; v -= w * A[z].T @ e[z]
    D2 = np.diff(np.eye(n), 2, axis=0); P = stiff * D2.T @ D2 * 0.02 * len(items) + 1e-4 * len(items) * np.eye(n); return np.linalg.solve(M + (P if bands is None else np.kron(np.eye(4), P)), v)
def left(s, j, k, c, bands=None): A, e = design(s, j, k, bands); return e + A @ c
def table(curve, k, j, q):
    """A curve over one of the three quantities of the gate, as factors over gate - start for each band."""
    v = np.arange(512) / 64 - 2; out = []
    for b in range(4):
        gate = v + q[9 + b]; w = q[13] * q[14] / 13300 * np.log1p(np.exp(v / q[14])); z1, z2 = 3300 * w + 1, (10e3 if b == 1 else 47e3) * w + 1; gain = 20 * np.log10(q[1 + b] * z1 / (z1 * z2 + 10e3 * w * (z1 + z2)))
        c = curve if len(curve) == len(k) else curve[b * len(k):(b + 1) * len(k)]; out.append(10 ** (np.interp({2: gain, 3: gate, 4: v}[j], k, c) / 20))
    return np.array(out, np.float32)
if __name__ == "__main__":
    import pickle; need(NAMES[9:13] == ["start1", "start2", "start3", "start4"] and NAMES[13:15] == ["fet", "soft"] and NAMES[1] == "weight1", "the order of the numbers changed"); baseline(); T = takes()
    with cf.ThreadPoolExecutor(8) as P: N = list(P.map(noise_item, T)); R = dict(zip(GROUPS, P.map(lambda g: ramp_items(*g), GROUPS)))
    pickle.dump((N, R), open(LAB / "steady.pkl", "wb")); every = N + sum(R.values(), [])
    print("\nSteady error, HARDWARE MINUS MODEL, dB, mean by input level. Ranges 2-5, 5-8, 8-10, 10-12, 12-15, 15-18 kHz"); LV = (-62, -55, -48, -43, -38, -33, -28, -22, -12)
    for g in GROUPS:
        n = [s for s in N if (s.u, s.c) == g]; x = np.concatenate([s.x[0][:, 0] for s in n]); e = -np.concatenate([s.error for s in n]); print(" ", *g, "noise"); 
        for a, b in zip(LV[:-1], LV[1:]):
            m = (x >= a) & (x < b)
            if m.sum() > 5: print(f"    {a:4d}..{b:4d} n={m.sum():3d}", " ".join(f"{v:+.2f}" for v in np.nanmean(e[m], 0)))
        for s in R[g]:
            if s.kind == "sine ramp": print(f"    {s.name:8s} sine, same levels:", " ".join(f"{-np.nanmean(s.error[m]):+.2f}" if (m := (s.x[0][:, 0] >= a) & (s.x[0][:, 0] < b)).any() and np.isfinite(s.error[m]).any() else "  .  " for a, b in zip(LV[:-1], LV[1:])))
    print("\nWhich quantity? RMS of the steady error, dB, in recordings left out (noise, mean over recordings), and with the other unit's curve"); best = {}
    for j, name in enumerate(COORD):
        pool = np.concatenate([s.x[j][:, 1:].ravel() for s in every]); k = np.linspace(*np.quantile(pool, (.02, .98)), KNOTS); row = []
        for g in GROUPS:
            n = [s for s in N if (s.u, s.c) == g]; row.append((np.mean([rms(s.error) for s in n]), np.mean([rms(left(s, j, k, estimate([o for o in n if o is not s] + R[g], j, k))) for s in n])))
        cross = [np.mean([rms(left(s, j, k, estimate([o for o in N if o.u != s.u] + R[o_u, 1] + R[o_u, 2], j, k))) for s in N if s.u == u]) for u, o_u in (("362", "363"), ("363", "362"))]
        best[j] = (np.mean([b for _, b in row]), k.tolist()); print(f"  {name:17s}", " ".join(f"{g[0]} ch{g[1]} {a:.3f} > {b:.3f} |" for g, (a, b) in zip(GROUPS, row)), f"mean {best[j][0]:.4f} | other unit's curve: 362 {cross[0]:.3f}, 363 {cross[1]:.3f}")
    j = min((2, 3, 4), key=lambda i: best[i][0]); k = np.array(best[j][1]); own = {}; print(f"\nUsed from here on: {COORD[j]}")
    for s in N: own[f"{s.u} {s.c} {s.name}"] = estimate([o for o in N if (o.u, o.c) == (s.u, s.c) and o is not s] + R[s.u, s.c], j, k).tolist()
    whole = {f"{u} {c}": estimate([o for o in N if (o.u, o.c) == (u, c)] + R[u, c], j, k).tolist() for u, c in GROUPS}
    print("  knots  ", " ".join(f"{v:6.2f}" for v in k)); [print(f"  {g}  ", " ".join(f"{v:+6.2f}" for v in c)) for g, c in whole.items()]
    n_b = np.mean([rms(left(s, j, k, estimate([o for o in N if (o.u, o.c) == (s.u, s.c) and o is not s] + R[s.u, s.c], j, k, bands=1), bands=1)) for s in N]); print(f"  a curve of its own for each band, left out: {n_b:.4f} against {np.mean([rms(left(s, j, k, own[f'{s.u} {s.c} {s.name}'])) for s in N]):.4f} dB with one curve")
    (LAB / "static.json").write_text(json.dumps({"coordinate": j, "knots": k.tolist(), "left_out": own, "whole": whole}, indent=1))
