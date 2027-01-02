# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""Noise against sine bursts with the released model (docs/GAIN_CELL_STUDY.md, part 3, points 2 to 5)."""
from bound import *
from matched import states
LOADED = {500: 1, 5000: 2, 18000: 3}       # the band that carries each burst (0 to 3)
def late_(E, g): return -np.sum(E * g) / np.sum(g * g) if np.sum(g * g) > .005 else np.nan
if __name__ == "__main__":
    T = takes(); P = cf.ThreadPoolExecutor(4); O = pickle.load(open(LAB / "loop.pkl", "rb")); key = lambda t: f"{t.u} {t.c} {t.name}"; R = probes(); logs = list(P.map(lambda t: t.run(log=True)[1], T)); BU = {}
    print("2. The same bursts measured twice: recovery error, dB RMS 5 to 60 ms after the fall, as phasor | as energy in 4 ms pieces; correlation")
    for u, c in GROUPS:
        ch, q = f"{u}_ch{c}", numbers(u, c); row = []
        for ms in (10, 100):
            for r in [r for r in R if r["probe_type"] == "sine_burst" and r["feature_length_ms"] == ms and r["frequency"] >= 500]:
                i = Timing(r, ch); n = len(i.x); xu = up(i.x, 4); y, log = simulate_up(q, xu, log=True); y = down(y, 4); e = i.every(y); t_ = (np.arange(len(e)) * i.hop + i.win / 2) / FS; off = t_[i.recovery][0] - (.01 if i.f <= 500 else .005)
                hw, da = read(r[f"encode_path_{ch}"])[:n], read(r["DA_AD_path"])[:n]; a = (off + np.arange(.004, .062, .004)) * FS; en = lambda s: np.array([lev(s[int(p):int(p) + 176]) for p in a]); ee = (en(y) - en(i.x)) - (en(hw) - en(da)); ph = np.array([e[(t_ * FS >= p) & (t_ * FS < p + 176)].mean() for p in a]); G = en(y) - en(i.x); g = np.gradient(G, 4)
                row.append(f"{i.f:.0f}/{ms} {rms(ph[1:]):.3f}|{rms(ee[1:]):.3f} r {np.corrcoef(ph[1:], ee[1:])[0, 1]:+.2f}"); b = LOADED[int(i.f)]; z = int(off * 4 * FS) // STEP; w = lambda k, x0, x1: (log[k][x1] - log[k][x0])[b]; k0, k1 = z + int(5 / DT), z + int(45 / DT); p0 = z - int(6 / DT)
                BU[u, c, int(i.f), ms] = dict(v2=log["v2"][z - 30:z, b].max(), before=10 * np.log10(w("drive2", p0, z - 8) / (z - 8 - p0) / STEP + 1e-12), after=10 * np.log10(w("drive2", k0, k1) / (k1 - k0) / STEP + 1e-12), late=late_(ee[1:], g[1:]), rmsE=rms(ee[1:]), form=np.sqrt(w("drive2", k0, k1) / ((k1 - k0) * STEP)) / (w("rect", k0, k1) / ((k1 - k0) * STEP)), form0=np.sqrt(w("drive2", p0, z - 8) / ((z - 8 - p0) * STEP)) / (w("rect", p0, z - 8) / ((z - 8 - p0) * STEP)),
                    duty=w("conducts", k0, k1) / ((k1 - k0) * STEP), duty0=w("conducts", p0, z - 8) / ((z - 8 - p0) * STEP), per=w("charge", k0, k1) / max(w("conducts", k0, k1), 1))
        print(f"  {u} ch{c}:", "  ".join(row))
    F = {}
    for t, l in zip(T, logs):
        o = O[key(t)]["R"]
        for j, p in enumerate(t.at):
            z = t.row(p); k0, k1, p0 = z + int(5 / DT), z + int(45 / DT), t.row(p - 132) - int(6 / DT)
            for b in (2, 3):
                w = lambda k, x0, x1: (l[k][x1] - l[k][x0])[b]; n1, n0 = (k1 - k0) * STEP, (t.row(p - 132) - p0) * STEP; E = np.nanmean(o["E"][[1, 2] if b == 2 else [4, 5], j], 0)
                F.setdefault((t.u, t.c, b), []).append(dict(v2=l["v2"][t.row(p - 132) - 30:z, b].max(), before=10 * np.log10(w("drive2", p0, t.row(p - 132)) / n0 + 1e-12), after=10 * np.log10(w("drive2", k0, k1) / n1 + 1e-12), late=np.nanmean(o["late"][[1, 2] if b == 2 else [4, 5], j]), rmsE=rms(E), name=t.name,
                    form=np.sqrt(w("drive2", k0, k1) / n1) / (w("rect", k0, k1) / n1), form0=np.sqrt(w("drive2", p0, t.row(p - 132)) / n0) / (w("rect", p0, t.row(p - 132)) / n0), duty=w("conducts", k0, k1) / n1, duty0=w("conducts", p0, t.row(p - 132)) / n0, per=w("charge", k0, k1) / max(w("conducts", k0, k1), 1)))
    print("\n3. The noise falls nearest to each burst (distance: 0.1 V of the second smoother before, 3 dB of the detector after). Lateness, ms, and error, dB")
    for (u, c, f, ms), b in BU.items():
        if f == 500: continue
        L = sorted((((x["v2"] - b["v2"]) / .1) ** 2 + ((x["after"] - b["after"]) / 3) ** 2, i) for i, x in enumerate(F[u, c, LOADED[f]])); near = [F[u, c, LOADED[f]][i] for d, i in L if d < 1]; print(f"  {u} ch{c} {f:5d} Hz {ms:3d} ms: start {b['v2']:.2f} V, detector after {b['after']:+.0f} dB, late {b['late']:+.1f}, error {b['rmsE']:.2f} | {len(near)} near:", " ".join(f"{x['late']:+.1f}/{x['rmsE']:.2f}" for x in near[:6]) or f"none, nearest at {np.sqrt(L[0][0]):.1f}")
    print("\n4. Detector of the loaded band: RMS over mean before / after the fall, share of time the rectifier conducts before / after, charge per conducting step (mV)")
    for u, c in GROUPS:
        for f in (5000, 18000):
            b, x = BU[u, c, f, 100], F[u, c, LOADED[f]]; m = lambda k: np.median([a[k] for a in x]); print(f"  {u} ch{c} band {LOADED[f] + 1}: sine {b['form0']:.2f}/{b['form']:.2f}, {100 * b['duty0']:.0f}/{100 * b['duty']:.1f}%, {1000 * b['per']:.3f} | noise {m('form0'):.2f}/{m('form'):.2f}, {100 * m('duty0'):.0f}/{100 * m('duty'):.1f}%, {1000 * m('per'):.3f} | falls with no charge at all from 5 to 45 ms: {100 * np.mean([a['duty'] == 0 for a in x]):.0f}%")
    print("\n5. Ripple: mean gain over 4 ms minus the gain at the mean voltage, dB, bands 3 and 4, 4 to 80 ms after falls: mean, largest; and the voltage's own spread after taking out its slope, mV")
    for g in GROUPS:
        D_, V_ = [], []
        for t, l in zip(T, logs):
            if (t.u, t.c) != g: continue
            q = t.q
            for p in t.at:
                for a in range(4, 76, 4):
                    k = slice(t.row(p + int(a * 44.1)), t.row(p + int((a + 4) * 44.1)))
                    for b in (2, 3):
                        v = l["gate"][k, b]; w = lambda v: q[13] * q[14] / 13300 * np.logaddexp(0, (v - q[9 + b]) / q[14]); gain = lambda v: 20 * np.log10((3300 * w(v) + 1) / ((3300 * w(v) + 1) * (47e3 * w(v) + 1) + 10e3 * w(v) * (50300 * w(v) + 2))); D_.append(gain(v).mean() - gain(v.mean())); V_.append(np.std(v - np.polyval(np.polyfit(np.arange(len(v)), v, 1), np.arange(len(v)))))
        print(f"  {g[0]} ch{g[1]}: {np.mean(D_):+.4f}, {np.max(np.abs(D_)):.3f} dB; {1000 * np.mean(V_):.1f} mV")
