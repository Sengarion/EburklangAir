# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""low_end.py : how far off the low end is, on the recordings that fit.py uses and on those it doesn't. Fits nothing: since 0.0.6 fit.py fits the low end
together with everything else. On its own, the coupling made up for errors of band 1's gain."""
from fit import *
rows = probes(); sines = {int(r["feature_length_ms"]): r for r in rows if r["probe_type"] == "sine_burst" and r["frequency"] == 40}; noise = next(r for r in rows if r["probe_type"] == "mls_ramp")
rms = lambda e: np.sqrt(np.mean(e ** 2)) / 8.7
for u in ("362", "363"):
    q = np.array(values(u)); off = lambda i: rms(i.error(run(q, i.x)))
    steady = [100 * np.sqrt(2) * off(LowSteady(noise, f"{u}_ch{c}")) for c in "12"]; bursts = [f"{ms} ms, channel {c}: {db(off(LowBurst(sines[ms], f'{u}_ch{c}'))):.1f}" for ms, c in ((100, 1), (100, 2), (10, 1), (1000, 1))]
    print(f"{u}: steady noise, 40 to 200 Hz: {steady[0]:.1f}% of the signal (fitted), channel 2 {steady[1]:.1f}%. 40 Hz bursts, dB: {', '.join(bursts)}")
