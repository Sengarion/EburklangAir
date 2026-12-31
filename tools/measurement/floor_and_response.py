# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""Noise floor, scatter of the gain figures, and the hardware's gain over frequency at five levels of the slow noise ramp."""
import numpy as np
from recordings import CHANNELS, FS, db, phasor, probes, read
rows = probes(); rms = lambda e: float(np.sqrt(np.mean(np.square(e))))

print("Noise floor, dBFS RMS, 20 Hz to 20 kHz: first second of the slow 500 Hz and 5 kHz ramps (-60 dBFS), without the tone")
for r in (r for r in rows if r["probe_type"] == "sine_ramp" and r["frequency"] in (500, 5000)):
    line = []
    for path in [r["DA_AD_path"]] + [r[f"encode_path_{c}"] for c in CHANNELS]:
        x = read(path)[:FS]; w = np.hanning(FS); P = np.abs(np.fft.rfft(x * w)) ** 2; f = np.fft.rfftfreq(FS, 1 / FS)
        use = (f >= 20) & (f <= 20000) & (np.abs(f - r["frequency"]) > 10); line.append(10 * np.log10(2 * P[use].sum() / (FS * np.sum(w ** 2))))
    print(f"  {r['frequency']:5.0f} Hz ramp: converters {line[0]:.1f} |", *(f"{c} {v:.1f}" for c, v in zip(CHANNELS, line[1:])))

print("Scatter of the settled gain between windows of 0.25 s, dB RMS around a smooth curve")
for r in (r for r in rows if r["probe_type"] == "sine_ramp"):
    f = r["frequency"]; conv = phasor(read(r["DA_AD_path"]), f, 11025, 11025)[1]; out = []
    for c in CHANNELS:
        g = db(phasor(read(r[f"encode_path_{c}"]), f, 11025, 11025)[1] / conv); t = np.arange(len(g)); g = g[2:-2]; t = t[2:-2]
        out.append(rms((g[1:-1] - (g[:-2] + g[2:]) / 2) / np.sqrt(1.5)))
    print(f"  {f:6.0f} Hz", *(f"{v:.4f}" for v in out))

r = next(r for r in rows if r["probe_type"] == "mls_ramp"); x, conv = read(r["audio_in_path"]), read(r["DA_AD_path"]); N = 8192; f = np.fft.rfftfreq(N, 1 / FS); w = np.hanning(N)
centres = [50, 100, 200, 500, 1200, 3000, 6500, 9000, 12000, 15000, 17500]
def power(y, a, b): return sum(np.abs(np.fft.rfft(y[i:i + N] * w)) ** 2 for i in range(a, b - N, N // 4))
print("\nHardware gain over the converters on slow noise, dB, by input level\n" + " " * 22 + "".join(f"{c:>7}" for c in centres)); G = {}
hw = {c: read(r[f"encode_path_{c}"]) for c in CHANNELS}
for a, b in ((3, 6), (9, 12), (15, 18), (20, 23), (26, 29)):
    a, b = a * FS, b * FS; base = power(conv, a, b); level = db(np.std(x[a:b]))
    for c in CHANNELS:
        q = power(hw[c], a, b); g = [10 * np.log10(q[(f > k / 1.06) & (f < k * 1.06)].sum() / base[(f > k / 1.06) & (f < k * 1.06)].sum()) for k in centres]
        G.setdefault(c, []).append(g); print(f"  {level:5.0f} dBFS  {c}", "".join(f"{v:7.2f}" for v in g))
G = {c: np.array(v) for c, v in G.items()}; mean = {u: (G[u + "_ch1"] + G[u + "_ch2"]) / 2 for u in ("362", "363")}
print(f"  between channels: 362 {rms(G['362_ch1'] - G['362_ch2']):.2f}, 363 {rms(G['363_ch1'] - G['363_ch2']):.2f} dB RMS; between the units' means {rms(mean['362'] - mean['363']):.2f}")
