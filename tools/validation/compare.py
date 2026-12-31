# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""Harder checks than score.py: waveforms, level steps, each unit's model on the other unit. Draws docs/figures."""
import json
from waveform import *
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
Q = {u: np.array(list(json.loads((ROOT / f"tools/fit/params/{u}.json").read_text()).values())) for u in ("362", "363")}
rows = probes()
print(f"Converter response applied to the converters' own recording leaves {LEFT:.1f} dB")
print("Waveform error, dB relative to the hardware: whole band | without a fitted gain | unprocessed input")
for u in Q:
    for pin, pout in split_files("validation", u):
        x = read(pin); h = read(pout); line = [waveform_error(y, h) for y in (after(run(Q[u], heard(x), 4)), converters(x))]
        print(f"  {u} {pin[-15:-10]}  {line[0][0]:6.1f} | {line[0][1]:6.1f} | {line[1][0]:6.1f}   delay {line[0][2]:.2f} samples, gain {line[0][3]:+.2f} dB")

print("\nEach model on each unit: level error, dB RMS (settled gain | validation noise)")
for m in Q:
    for u in Q:
        a = np.concatenate([i.error(run(Q[m], i.x, 4)) for i in (Sine(r, u + "_ch1", 30) for r in rows if r["probe_type"] == "sine_ramp")])
        b = np.concatenate([i.error(run(Q[m], i.x, 4)) for i in (Noise(p, q, 27) for p, q in split_files("validation", u))])
        print(f"  model {m} on unit {u}: {rms(a):.2f} | {rms(b):.2f}")

print("\nPeak level error in the first 3 ms after a step up, dB (model minus hardware, mean of steps)")
for r in (r for r in rows if r["probe_type"] == "sine_burst" and r["feature_length_ms"] == 100):
    x = read(r["audio_in_path"]); env = np.abs(x) > 10 ** (-27 / 20); idx = np.flatnonzero(env)
    st = idx[np.r_[True, np.diff(idx) > 0.1 * FS]]; st = st[st < len(x) - 1000]; w = int(max(0.003, 1 / r["frequency"]) * FS); out = []
    for u in Q:
        h, y = read(r[f"encode_path_{u}_ch1"]) * 10 ** (LOSS[0] / 20), run(Q[u], x, 4)
        out.append(np.mean([db(np.abs(y[s:s + w]).max() / np.abs(h[s:s + w]).max()) for s in st]))
    print(f"  {r['frequency']:6.0f} Hz   362 {out[0]:+.2f}   363 {out[1]:+.2f}")

fig, ax = plt.subplots(2, 4, figsize=(15, 7), layout="constrained")
for k, r in enumerate(r for r in rows if r["probe_type"] == "sine_ramp"):
    f = r["frequency"]
    for u, c in (("362", "#c2571a"), ("363", "#1f6fb2")):
        s = Sine(r, u + "_ch1", 30); y = db(phasor(run(Q[u], s.x, 4), f, s.win, s.hop)[1] / s.zx); lx = db(s.zx)
        ax[0, k].plot(lx[s.ok], s.target[s.ok], color=c, lw=4, alpha=.35, label=f"{u} hardware"); ax[0, k].plot(lx[s.ok], y[s.ok], color=c, lw=1.2, label=f"{u} model")
    ax[0, k].set(title=f"{f:g} Hz, settled", xlabel="input, dBFS peak", ylabel="gain, dB"); ax[0, k].grid(alpha=.3)
    b = next(b for b in rows if b["probe_type"] == "sine_burst" and b["frequency"] == f and b["feature_length_ms"] == 100)
    for u, c in (("362", "#c2571a"), ("363", "#1f6fb2")):
        s = Sine(b, u + "_ch1", 1.1); t = np.arange(len(s.zx)) * s.hop / FS + s.win / 2 / FS; y = db(phasor(run(Q[u], s.x, 4), f, s.win, s.hop)[1] / s.zx)
        m = (t > .15) & (t < .5); ax[1, k].plot(t[m] * 1e3, s.target[m], color=c, lw=4, alpha=.35); ax[1, k].plot(t[m] * 1e3, y[m], color=c, lw=1.2)
    ax[1, k].set(title=f"{f:g} Hz, 100 ms burst", xlabel="ms", ylabel="gain, dB", ylim=(-5, 17)); ax[1, k].grid(alpha=.3)
ax[0, 0].legend(fontsize=8); fig.savefig(ROOT / "docs/figures/hardware_and_model.png", dpi=110)
fig, ax = plt.subplots(figsize=(8, 4.6), layout="constrained")
fr = np.geomspace(30, 20000, 60); t = np.arange(int(.7 * FS)) / FS
for lev, a in ((-50, 1), (-35, .75), (-25, .5), (-15, .3)):
    for use, c, n in (((1, 1, 1, 1), "#555555", "all bands"), ((0, 0, 1, 1), "#1f6fb2", "bands 3 and 4 only")):
        g = [db(rms(run(Q["362"], 10 ** (lev / 20) * np.sin(2 * np.pi * f * t), 4, use)[-8820:-200]) * np.sqrt(2)) - lev for f in fr]
        ax.semilogx(fr, g, color=c, alpha=a, label=f"{n}, {lev} dBFS")
ax.set(xlabel="Hz", ylabel="gain, dB", title="Model prediction with sines (362), not a measurement"); ax.grid(alpha=.3, which="both"); ax.legend(fontsize=7, ncol=2)
fig.savefig(ROOT / "docs/figures/air_prediction.png", dpi=110)
