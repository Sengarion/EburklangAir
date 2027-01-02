# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""fold.py UNIT:CHANNEL MODEL START [old] [folds] [name=value ...]: fits one model of docs/GAIN_CELL_STUDY.md to one channel. Every fold is a fit of its own: own numbers, Jacobian, damping and stopping.
MODEL: control, curve, both (part 1); B to H (part 4). START: 010, schem, first1, first2 (which FET conducts first). old: data and weights of joint.py. folds: also leave each recording out.
Options: knots, shift (in knot distances), cubic=1, split=1 (a curve for bands 1 and 2, one for 3 and 4), burst (weight), fake (made-up hardware), leave (burst or ramp names), steps, tag, fix (name:value, an extra held there), near (start from another fit: the middle of its file name), add (further numbers, comma between), rise (weight of the noise's attack, 2 to 12 ms; 0: not fitted, as up to docs/GATE_NETWORK_STUDY.md). Writes fold_*.json."""
import re
from bound import *
from cell import EXTRA, cell_out, neutral
LOW = [butter(3, r, "band", fs=FS, output="sos") for r in ((170, 700), (700, 2000))]; ALL8 = LOW + SOS
def power8(y): return np.array([np.r_[0, np.cumsum(sosfilt(k, y) ** 2)] for k in ALL8])
def _lost(): r = next(r for r in probes() if r["probe_type"] == "mls_ramp"); a, b = (power8(read(r[k])[18 * FS:29 * FS]) for k in ("audio_in_path", "DA_AD_path")); return 10 * np.log10(a[:, -1] / b[:, -1])
LOST8 = _lost(); FLOOR = 10 * np.log10(2048) - 75
ADD_ = {"below", "down", "up", "idle", "start1", "start2", "start3", "start4", "sep", "sep1", "sep2", "sep3", "sep4", "couple", "drain", "steep"}; CONTROL = ["feed", "below", "down", "up", "upOhms", "hold1"]; STARTS = [f"start{b}" for b in "1234"]
MODELS = dict(control=CONTROL, curve=[], both=CONTROL); COMMON = CONTROL + ["sense", "weight"] + STARTS + ["fet", "swing"]
MODELS |= dict(B=COMMON + ["soft"], C=COMMON + ["soft", "sep"], D=COMMON + ["s1", "s2", "sep", "steep"], E=COMMON + ["soft", "couple", "drain"], F=COMMON + ["soft", "hears", "recSl", "leakA"], H=COMMON + ["soft"])
CURVED = {"curve", "both", "H", "H4"}; EACH = [f"{a}{b}" for a in ("sense", "weight") for b in "1234"]; each = lambda m: [a for a in MODELS[m] if a not in ("sense", "weight")] + EACH
MODELS |= {m + "4": each(m) for m in ("B", "C", "D", "E", "F", "H")}; MODELS |= dict(D5=MODELS["D4"] + ["centre", "width"], DS=MODELS["D4"] + ["sep1", "sep2", "sep4"], GE=MODELS["D4"] + ["couple", "drain"], GF=MODELS["D4"] + ["hears", "recSl", "leakA"])
BASE4 = MODELS["B4"]; MODELS |= dict(T4=BASE4 + ["alpha"], TO=BASE4 + ["alpha", "sep"], TS=BASE4 + ["alpha", "size"], TE=BASE4 + ["alpha", "couple", "drain"], CE=MODELS["C4"] + ["couple", "drain"]); ADD_ |= {"size", "belowL", "downL", "upL", "alpha2", "alpha4", "gate2", "gate4", "source"}; REST = 2.9 # V, docs/GATE_NETWORK_STUDY.md
MODELS |= dict(BR=BASE4 + ["series"], BG=BASE4 + [a + "L" for a in CONTROL if a != "hold1"]); LOW_ = [a + "L" for a in CONTROL if a != "hold1"]; MODELS |= dict(DG=MODELS["D4"] + LOW_, TG=MODELS["TS"] + LOW_); DRAIN, GATE = .9, .0534 * 10.5 * 2       # volts at a FET per unit, half of the drain's; what of that reaches the gate by C406
SCALE = dict(couple=5., drain=5., source=5e3)        # their natural size is a few volts per unit
class Setup:
    """What a vector of changes means: numbers of the model, extras, curve."""
    def __init__(s, u, c, model, start, o):
        s.u, s.q0 = u, numbers(u, c).copy(); s.names = list(MODELS[model]) + [a for a in o.get("add", "").split(",") if a] + (["idle"] if u == "362" and model != "curve" else []); fixed = dict(a.split(":") for a in o["fix"].split(",")) if "fix" in o else {}; s.names = [a for a in s.names if a not in fixed]; s.n = int(o.get("knots", 14)) if model in CURVED else 0; s.split = int(o.get("split", 0)); d = 2.5 / (s.n - 1) if s.n else 0
        s.k = np.linspace(-1.5, 1, s.n) + float(o.get("shift", 0)) * d if s.n else None; s.bands = o.get("bands"); s.before = float(model in ("TS", "TE", "CE", "TG")); s.fixed = {a: float(v) for a, v in fixed.items()}; s.cubic = bool(int(o.get("cubic", 0))); s.nc = s.n * (1 + s.split); s.size = len(s.names) + s.nc; s.e0 = neutral(s.q0); [s.e0.__setitem__(EXTRA.index(a), float(v)) for a, v in fixed.items() if a in EXTRA]; z = s.z0 = np.zeros(s.size)
        def to(name, v):
            if name in s.names: z[s.names.index(name)] = v - s.base(name) if name in ADD_ else np.log(v / s.base(name))
        if start != "010":
            for a, v in dict(below=.27, down=.6, feed=1., idle=.6).items(): a in s.names and to(a, v); a + "L" in s.names and to(a + "L", v)
        if start.startswith("first"):
            to("alpha", .88); to("sep", (0 if "alpha" in s.names else .55) if start == "first1" else -.55); [to(a, .05 / s.q0[NAMES.index("soft")]) for a in ("s1", "s2") if a in s.names]; "soft" in s.names and to("soft", .05)
            [to(a, s.base(a) + (-.02 if start == "first1" else .53)) for a in STARTS]
        stiff = .01 * (s.n / 20) ** 4 if s.n else 0; one = np.linalg.cholesky(stiff * .02 * (D2 := np.diff(np.eye(s.n), 2, axis=0)).T @ D2 + 1e-4 * np.eye(s.n)).T if s.n else np.zeros((0, 0)); s.pen = np.zeros((s.size, s.size)); m = len(s.names)
        for i in range(1 + s.split if s.n else 0): s.pen[m + i * s.n:m + (i + 1) * s.n, m + i * s.n:m + (i + 1) * s.n] = one
        s.pen[:m, :m] = 3e-3 * np.eye(m)      # keeps numbers the data say nothing about from running away
        s.h = np.array([.02] * m + [.05] * s.nc)
    def near(s, v):
        """Start from another model's numbers. Two knees become their mean, a distance becomes alpha."""
        k, v = s.names.index, dict(v); soft = s.q0[NAMES.index("soft")]; z = s.z0
        if "soft" in s.names and "s1" in v: v["soft"] = soft * np.sqrt(v["s1"] * v["s2"]); v["fet"] *= soft / v["soft"]; v["swing"] *= v["soft"] / soft
        if "alpha" in s.names and "sep" in v: v["alpha"] = 1 - v["sep"] / (REST + np.mean([v[n] for n in STARTS]))
        v = {a: v[a[:-1]] for a in s.names if a[:-1] in CONTROL and a[-1] == "L" and a[:-1] in v} | v      # band 2's own start where the common ones are
        for a, x in v.items():
            if a in s.names: z[k(a)] = (x - s.base(a)) / SCALE.get(a, 1) if a in ADD_ else np.log(x / s.base(a))
    def base(s, a): return s.q0[NAMES.index(a)] if a in NAMES else s.q0[NAMES.index(a[:-1])] if a[:-1] in CONTROL else 1e3 if a == "series" else 0 if a in ("size", "alpha2", "alpha4", "gate2", "gate4") else dict(zip(EXTRA, s.e0)).get(a, 0 if a == "steep" else 1)
    def model(s, z):
        q, e, v = s.q0.copy(), s.e0.copy(), {}
        for a, x in zip(s.names, z): v[a] = s.base(a) + x * SCALE.get(a, 1) if a in ADD_ else s.base(a) * np.exp(np.clip(x, -6, 6))
        v |= {a: x for a, x in s.fixed.items() if a not in EXTRA}; low = None
        for a, x in v.items():
            if a[:-1] in CONTROL: continue
            if a in ("sense", "weight"): q[[NAMES.index(a + b) for b in "1234"]] *= x
            elif a in ("alpha", "alpha2", "alpha4", "gate2", "gate4", "size"): pass
            elif a == "steep": e[EXTRA.index("k1")], e[EXTRA.index("k2")] = np.exp(x / 2), np.exp(-x / 2)
            elif a in NAMES: q[NAMES.index(a)] = x
            else: e[EXTRA.index(a)] = x
        X = EXTRA.index
        if "alpha" in v: # FET 2's gate gets that part of the voltage, both FETs start at the same one
            # alpha2, alpha4 move only the start, which was a mistake; gate2, gate4 move the steepness with it, as a divider does (docs/CHARGING_362_STUDY.md, after the reviews)
            a = v["alpha"]; e[X("s2")] /= a; e[X("drain2")] = 1 / a; own = [v.get("gate2", 0), v.get("gate4", 0)]; e[X("slant2")], e[X("slant4")] = a / (a + own[0]), a / (a + own[1]); e[X("sep1"):X("sep4") + 1] += (1 - a - np.array([0, v.get("alpha2", 0) + own[0], 0, v.get("alpha4", 0) + own[1]])) * (q[[NAMES.index(n) for n in STARTS]] + REST)
        if "size" in v: e[X("drain")] = DRAIN * v["size"]; e[X("couple")] = DRAIN * v["size"] * GATE / np.mean(q[1:5] * [11 / 11.3, 1, 8.87 / 11.3, 9.53 / 11.3])
        e[X("before")] = s.before
        return q, e, s.curve(z), v
    def curve(s, z):
        if not s.n: return None
        from scipy.interpolate import CubicSpline
        v = np.clip(np.arange(512) / 64 - 2, s.k[0], s.k[-1]); c = z[len(s.names):].reshape(-1, s.n); f = [CubicSpline(s.k, a, bc_type="natural")(v) if s.cubic else np.interp(v, s.k, a) for a in c]; return np.float32(10 ** (np.array([f[0], f[0], f[-1], f[-1]]) / 20))
    def out(s, z, x):
        q, e, t, v = s.model(z); low = {a[:-1]: b for a, b in v.items() if a[:-1] in CONTROL}
        if low: p = q.copy(); [p.__setitem__(NAMES.index(a), b) for a, b in low.items()]; return cell_out(q, e, x, t, (0, 0, 1, 1)) + cell_out(p, e, x, t, (1, 1, 0, 0), 0.)
        if s.bands: m = np.array([b in s.bands for b in "1234"], float); return cell_out(q, e, x, t, m) + cell_out(s.q0, neutral(s.q0), x, None, 1 - m, 0.)
        return cell_out(q, e, x, t)
class Rec:
    kind = "noise"
    def __init__(s, t): s.t, s.name, s.up = t, t.name, t.up; s.hear(t.hw); s.X = t.pieces(power8(t.x)); s.at = attack(t); s.released = None
    def hear(s, hw): s.Ph = power8(hw); s.target = s.t.pieces(s.Ph) + LOST8[:, None, None]; s.st = s.t.still(s.Ph) + LOST8[:, None]; s.mask()
    def mask(s): X = s.t.pieces(power8(s.t.x)); r = X - 10 * np.log10(4); s.ok = (np.maximum.accumulate(np.abs(r - r[:, :, :1]), axis=2) < 7) & (s.target > -65) & (X > -75); s.sok = s.st - LOST8[:, None] > FLOOR
    def errors(s, y): P = power8(y); return s.t.pieces(P) - s.target, s.t.still(P) - s.st, P
    rise = 0.
    def residual(s, y, old):
        E, S, P = s.errors(y); k = slice(2, 8) if old else slice(0, 8); a, b = S[k][s.sok[k]], E[k][s.ok[k]]; r = np.r_[a / np.sqrt(len(a)), b / np.sqrt(len(b))]
        if not s.rise: return r
        h = s.at(s.Ph); c = (s.at(P) - h - LOST8[:, None, None])[h > -62]; return np.r_[r, np.sqrt(s.rise / len(c)) * c]
    def score(s, y):
        E, S, P = s.errors(y); E, S = np.where(s.ok, E, np.nan), np.where(s.sok, S, np.nan); A = s.at(P) - s.at(s.Ph) - LOST8[:, None, None]; A = np.where(s.at(s.Ph) > -62, A, np.nan); G = (s.released if s.released is not None else s.t.pieces(P)) - s.X
        late = np.array([[lateness(G[r, k], E[r, k], s.ok[r, k]) for k in range(len(s.t.at))] for r in range(3, 8)]); return dict(recovery=rms(E[3:]), steady=rms(S[2:]), steady_low=rms(S[:3]), recovery_low=rms(E[:3]), attack=rms(A[3:]), attack_low=rms(A[:3]), lateness=rms(late), late=np.nanmean(late, 0).tolist())
class Burst:
    kind = "burst"
    def __init__(s, i, ms): s.i, s.name, s.up, s.ms = i, f"{i.f:.0f}Hz_{ms}ms", up(i.x, 4), ms
    def all(s, y): return db(phasor(y, s.i.f, s.i.win, s.i.hop)[1] / s.i.zx) - s.i.target
    def residual(s, y, old): e = s.all(y)[s.i.ok]; return e / np.sqrt(len(e))
    def score(s, y): e = s.all(y); return dict(recovery=rms(e[s.i.recovery]), attack=rms(e[s.i.attack]))
class Ramp:
    kind = "ramp"
    def __init__(s, r, ch, w=.02): s.w = w; s.i = Sine(r, ch, 30); s.third = Third(r, ch) if r["frequency"] < 6000 else None; s.name, s.up = f"{s.i.f:.0f}Hz_ramp", up(s.i.x, 4)
    def residual(s, y, old): e = s.i.error(y); r = e / np.sqrt(len(e)); return r if s.third is None else np.r_[r, s.w * s.third.error(y) / np.sqrt(s.third.ok.sum())]
    def score(s, y): return dict(steady=rms(s.i.error(y)), third=rms(s.third.error(y)) if s.third else None)
def load_items(u, c, old, third=.02):
    ch = f"{u}_ch{c}"; R = probes(); I = [Rec(t) for t in takes([(u, c, n) for n in TRAINING[u, c]])] + [Burst(i, ms) for ms in (10, 100) for i in timing(R, ms, ch)]
    return I if old else I + [Ramp(r, ch, third) for r in R if r["probe_type"] == "sine_ramp" and r["frequency"] >= 500]
def fit(S, items, weight, old, P, steps=30, z=None):
    """One fit from its start. Sees only the items it is given."""
    ev = lambda zs: (lambda r: [np.concatenate(r[i * len(items):(i + 1) * len(items)] + [S.pen @ a * np.sqrt(3)]) for i, a in enumerate(zs)])(list(P.map(lambda a: weight[a[1].kind] * a[1].residual(down(S.out(a[0], a[1].up), 4), old), [(a, i) for a in zs for i in items])))
    z = S.z0.copy() if z is None else z; r = ev([z])[0]; c = first = float(r @ r); lam, slow, it = 1e-3, 0, 0; path = [c]
    while it < steps and slow < 2:
        it += 1; V = ev([z + h * e for h, e in zip(S.h, np.eye(S.size))]); J = np.stack([(v - r) / h for v, h in zip(V, S.h)], 1); A, g = J.T @ J, J.T @ r; was = c
        T = [(l, z + np.clip(-np.linalg.solve(A + l * np.diag(np.diag(A) + 1e-6), g), -.5, .5)) for l in (lam / 10, lam, lam * 10, lam * 1000)]
        for (l, y), v in zip(T, ev([t[1] for t in T])):
            if np.isfinite(v).all() and (d := float(v @ v)) < c: c, z_, r_, l_ = d, y, v, l
        if c < was: z, r, lam = z_, r_, max(l_, 1e-9)
        else: lam *= 1e4
        slow = slow + 1 if was - c < .003 * was else 0; path.append(c)
    return z, dict(first=first, loss=c, steps=it, path=[float(f"{v:.4g}") for v in path])
WEIGHT = lambda old, b: dict(noise=1, burst=np.sqrt(1 / 3) if old else np.sqrt(b), ramp=1)
if __name__ == "__main__":
    import time; t0 = time.time(); (u, c), model, start = sys.argv[1].split(":"), sys.argv[2], sys.argv[3]; c = int(c); old = "old" in sys.argv; o = dict(a.split("=") for a in sys.argv[4:] if "=" in a); baseline(); Rec.rise = float(o.get("rise", 0)); I = load_items(u, c, old, float(o.get("third", .02))); P = cf.ThreadPoolExecutor(int(o.get("threads", 8)))
    S = Setup(u, c, model, start, o); W = WEIGHT(old, float(o.get("burst", 2))); out = lambda z, i: down(S.out(z, i.up), 4); zero = Setup(u, c, "control", "010", {}); rel = [down(zero.out(zero.z0, i.up), 4) for i in I]
    if "fake" in o: # hardware made by a model whose cause is known
        Z = zero; kind = o["fake"]
        for i in (i for i in I if i.kind != "ramp"):
            q, e = Z.q0.copy(), Z.e0.copy()
            if kind == "detector": q[NAMES.index("hears")] *= 1.3; e[EXTRA.index("recSl")] *= 1.3
            if kind == "twofets": e[EXTRA.index("sep")] = .55; e[[EXTRA.index("s1"), EXTRA.index("s2")]] = .3; 
            if kind == "signal": q[NAMES.index("swing")] *= 2
            y = down(cell_out(q, e, i.up), 4)
            if i.kind == "noise": i.hear(y * 10 ** (0 / 20)); i.target -= LOST8[:, None, None]; i.st -= LOST8[:, None]; i.Ph = i.Ph * 10 ** (-LOST8[:, None] / 10); i.mask()
            else: i.i.target = db(phasor(y, i.i.f, i.i.win, i.i.hop)[1] / i.i.zx)
    for i, y in zip(I, rel):
        if i.kind == "noise": i.released = i.t.pieces(power8(y))
    if "near" in o: other = json.loads((LAB / f"fold_{u}{c}_{o['near']}.json").read_text()); N = Setup(u, c, other["model"], other["start"], other["options"]); S.near(other["numbers"])
    R0 = [i.score(y) for i, y in zip(I, rel)]; train = [i for i in I if not any(i.kind != "noise" and (i.name.startswith(a) or i.name.endswith(a)) for a in o.get("leave", "-").split(","))]; steps = int(o.get("steps", 30)); z, info = fit(S, train, W, old, P, steps); v = S.model(z)[3]; F = [i.score(out(z, i)) for i in I]
    res = dict(unit=u, channel=c, model=model, start=start, options=o, old=old, **info, numbers={a: float(x) for a, x in v.items()}, z=z.tolist(), curve=z[len(S.names):].tolist(), knots=None if S.k is None else S.k.tolist(), names=[i.name for i in I], released=R0, fitted=F, folds=[])
    if "folds" in sys.argv:
        recs = [i for i in I if i.kind == "noise"]
        def fold(h):
            if "near" in o: S.near(N.model(np.array(next(f["z"] for f in other["folds"] if f["out"] == h.name)))[3]) # one that hasn't seen h either
            zf, inf = fit(S, [i for i in train if i is not h], W, old, P, steps); return dict(out=h.name, **inf, z=zf.tolist(), score=h.score(out(zf, h)), others={i.name: i.score(out(zf, i)) for i in I if i.kind != "noise"})
        res["folds"] = [fold(h) for h in recs] if len(recs) > 1 else []
    name = re.sub(r"[^\w.-]+", "_", "_".join(["fold", u + str(c), model, start] + (["old"] if old else []) + [f"{a}{b}" for a, b in o.items() if a != "threads"])); (LAB / f"{name}.json").write_text(json.dumps(res))
    n = [k for k, i in enumerate(I) if i.kind == "noise"]; gain = lambda m: " ".join(f"{100 * (1 - f['score'][m] / max(R0[k][m], 1e-9)):+.0f}" for k, f in zip(n, res["folds"])) if res["folds"] else " ".join(f"({100 * (1 - F[k][m] / max(R0[k][m], 1e-9)):+.0f})" for k in n)
    pair = lambda kind, m: " ".join(f"{i.name.replace('_ramp', '')} {a[m]:.3f}>{b[m]:.3f}" for i, a, b in zip(I, R0, F) if i.kind == kind and a.get(m) is not None)
    print(f"{u} ch{c} {model} {start} {' '.join(a for a in sys.argv[4:] if not a.startswith('threads'))} | loss {info['first']:.4f} > {info['loss']:.4f} in {info['steps']} steps | recovery {gain('recovery')} lateness {gain('lateness')} steady {gain('steady')} low {gain('recovery_low')} attack {gain('attack')} | bursts {pair('burst', 'recovery')} | ramps {pair('ramp', 'steady')} | third {pair('ramp', 'third')} | " + " ".join(f"{a} {x:.3g}" for a, x in v.items()) + f" | {time.time() - t0:.0f} s", flush=True)
