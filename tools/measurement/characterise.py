# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""First pass: reference level, converters, settled gain of the four hardware channels."""
import json
import numpy as np
from recordings import CHANNELS, FS, DATA, RAW, db, delay_and_gain, phasor, probes, read

out = {}
print("Reference tones: frequency, peak level of the fundamental, RMS, all dBFS")
for u in (362, 363):
    for c in (1, 2):
        p = f"Outputs/Calibration/Dolby_tone_{u}_ch_{c}.wav"
        if not (RAW / p).exists(): print("  missing", p); continue
        x = read(p); m = x[len(x) // 4: 3 * len(x) // 4]
        X = np.abs(np.fft.rfft(m * np.hanning(len(m)))); k = int(np.argmax(X[1:-1])) + 1
        a, b, d = np.log(X[k - 1:k + 2]); f = (k + 0.5 * (a - d) / (a - 2 * b + d)) * FS / len(m)
        lev = float(np.median(db(phasor(m, f, 8820, 8820)[1])))
        out[f"tone_{u}_{c}"] = dict(hz=f, peak_dbfs=lev, rms_dbfs=float(db(np.sqrt(np.mean(m ** 2)))), seconds=len(x) / FS)
        print(f"  {u} ch{c}: {f:8.2f} Hz  peak {lev:7.2f}  RMS {out[f'tone_{u}_{c}']['rms_dbfs']:7.2f}  {len(x)/FS:.1f} s")

rows = probes()
print("\nTiming (samples) and gain (dB) against the input, noise ramp")
r = next(r for r in rows if r["probe_type"] == "mls_ramp"); x = read(r["audio_in_path"])
for name, path in [("converters", r["DA_AD_path"])] + [(c, r[f"encode_path_{c}"]) for c in CHANNELS]:
    if (RAW / path).exists():
        d, g = delay_and_gain(x, read(path)); print(f"  {name:10s} delay {d:7.3f}  gain {db(g):6.2f}"); out[f"timing_{name}"] = [d, float(db(g))]

print("\nSettled gain (dB) relative to the converter-only capture, against input peak level")
grid = np.arange(-58, -12, 5.0)
print("  Hz     channel   " + "".join(f"{g:7.0f}" for g in grid))
for r in (r for r in rows if r["probe_type"] == "sine_ramp"):
    f = r["frequency"]; x = read(r["audio_in_path"]); win = 11025
    _, zx = phasor(x, f, win, 2205); lx = db(zx)
    if not (RAW / r["DA_AD_path"]).exists(): print("  no converter capture for", f); continue
    zc = phasor(read(r["DA_AD_path"]), f, win, 2205)[1]
    got = {}
    for c in CHANNELS:
        if not (RAW / r[f"encode_path_{c}"]).exists(): continue
        z = phasor(read(r[f"encode_path_{c}"]), f, win, 2205)[1]; h = z / zc
        g = np.interp(grid, lx, db(h)); got[c] = g
        out[f"static_{f:.0f}_{c}"] = dict(level=lx.tolist(), gain_db=db(h).tolist(), phase_deg=np.degrees(np.angle(h)).tolist())
        print(f"  {f:6.0f} {c:9s}" + "".join(f"{v:7.2f}" for v in g))
    for u in ("362", "363"):
        if f"{u}_ch1" in got and f"{u}_ch2" in got:
            print(f"         {u} channels differ by {np.sqrt(np.mean((got[u+'_ch1']-got[u+'_ch2'])**2)):.2f} dB RMS")
(DATA / "results").mkdir(parents=True, exist_ok=True)
(DATA / "results/characterise.json").write_text(json.dumps(out))

# Loss per frequency range, from levels only. The gain above comes from a cross-spectrum and also counts phase shift as loss.
ramp = next(r for r in probes() if r["probe_type"] == "mls_ramp"); edges = [30, 170, 700, 2000, 5000, 10000, 18000]
def levels(x, n=4096):
    m = len(x) // n; P = np.abs(np.fft.rfft(x[:m * n].reshape(m, n) * np.hanning(n), axis=1)) ** 2; f = np.fft.rfftfreq(n, 1 / FS)
    return 10 * np.log10(np.stack([P[:, (f >= a) & (f < b)].sum(1) for a, b in zip(edges[:-1], edges[1:])], 1) + 1e-20)
print("\nConverter loss per range, dB:", " ".join(f"{a}-{b} Hz {v:.2f}" for a, b, v in zip(edges[:-1], edges[1:], -np.median(levels(read(ramp["DA_AD_path"])) - levels(read(ramp["audio_in_path"])), 0))))
