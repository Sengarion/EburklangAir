# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""network.py attack|second|even|rate NAME ...: checks on fits of fold.py (docs/GATE_NETWORK_STUDY.md). NAME: the middle of fold_*.json, such as 3631_GE_first1_third.05.
attack: each burst's attack error over time, released and fitted. second: second and third harmonic on the slow ramps, hardware, released, fitted at 4 and 16 times 44.1 kHz. rate: the same numbers at 2 and 4 times the rate."""
from fold import *
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "validation")); from distortion import harmonic, show, GRID
def load(name): r = json.loads((LAB / f"fold_{name}.json").read_text()); S = Setup(r["unit"], r["channel"], r["model"], r["start"], r["options"]); S.c_ = r["channel"]; return r, S, np.array(r["z"])
RATES = (4, 16)
def attack_(name):
    r, S, z = load(name); rows = probes(); ch = f"{S.u}_ch{S.c_}"; zero = Setup(S.u, S.c_, "control", "010", {}); print(name)
    for ms in (10, 100):
        for i in timing(rows, ms, ch):
            b = Burst(i, ms); a, f = (b.all(down(s.out(y, b.up), 4)) for s, y in ((zero, zero.z0), (S, z))); k = np.flatnonzero(i.attack); t = (np.arange(len(a)) * i.hop + i.win / 2) / FS; t0 = t[k[0]] - (.005 if i.f <= 500 else .001); w = k[np.argmax(np.abs(f[k]))]
            print(f"  {i.f:5.0f} Hz {ms:3d} ms: RMS {rms(a[k]):.3f} > {rms(f[k]):.3f} ({rms(f[k]) - rms(a[k]):+.3f}), mean {a[k].mean():+.3f} > {f[k].mean():+.3f}, {len(k)} points, largest {f[w]:+.3f} at {1000 * (t[w] - t0):.1f} ms (released there {a[w]:+.3f}); without the first and last point {rms(f[k[1:-1]]) - rms(a[k[1:-1]]):+.3f}")
def second(names):
    for r in (r for r in probes() if r["probe_type"] == "sine_ramp" and 500 <= r["frequency"] < 6000):
        x = read(r["audio_in_path"]); f = r["frequency"]; xu = up(x, 4); print(f"{f:.0f} Hz, dB below the fundamental at", " ".join(f"{g:5d}" for g in GRID), "dBFS; '.': not clear of the noise")
        for g in sorted({n[:4] for n in names}):
            hw = read(r[f"encode_path_{g[:3]}_ch{g[3]}"]); q = numbers(g[:3], int(g[3])); ys = {"hardware": hw, "0.1.0": down(cell_out(q, neutral(q), xu), 4)} | {f"{n[5:]} {m}x": down(cell_out(*(l := load(n))[1].model(l[2])[:2], up(x, m), rate=m * 44100.), m) for n in names if n.startswith(g) for m in RATES}
            for k in (2, 3):
                for n, y in ys.items(): print(f"  {g[:3]} ch{g[3]} H{k} {n:24s}", show(harmonic(y, x, f, k)))
def even(names):
    """RMS difference from the hardware's second harmonic in dB, where it is clear of the noise and the input is at -42 dBFS or more."""
    for n in names:
        r, S, z = load(n); g = f"{S.u}_ch{S.c_}"; row = []
        for p in (p for p in probes() if p["probe_type"] == "sine_ramp" and 500 <= p["frequency"] < 6000):
            x = read(p["audio_in_path"]); f = p["frequency"]; a, b = (np.array(harmonic(y, x, f, 2), float) for y in (read(p[f"encode_path_{g}"]), down(S.out(z, up(x, 4)), 4))); ok = np.isfinite(a) & np.isfinite(b) & (np.array(GRID) >= -42); d = (b - a)[ok]; row.append(f"{f:.0f} Hz {rms(d):5.1f} dB, mean {d.mean():+5.1f} ({ok.sum()} levels)")
        print(f"{n:42s}", " | ".join(row), flush=True)
def rate(name):
    r, S, z = load(name); q, e, t, _ = S.model(z); ch = f"{S.u}_ch{S.c_}"; R = probes(); print(name, "| one sample of delay at 176.4, 352.8 and 705.6 kHz")
    for i in [Burst(i, ms) for ms in (10, 100) for i in timing(R, ms, ch)] + [Ramp(x, ch) for x in R if x["probe_type"] == "sine_ramp" and x["frequency"] >= 500]:
        s = [i.score(down(cell_out(q, e, up(i.i.x, m), t, rate=m * 44100.), m)) for m in (4, 8, 16)]; print(f"  {i.name:14s}", " | ".join(f"{k} " + " ".join(f"{a[k]:.3f}" for a in s) for k in s[0] if s[0][k] is not None))
if __name__ == "__main__":
    baseline(); how, names = sys.argv[1], sys.argv[2:]
    if how in ("second", "even"): dict(second=second, even=even)[how](names)
    else: [dict(attack=attack_, rate=rate)[how](n) for n in names]
