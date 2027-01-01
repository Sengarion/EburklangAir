# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""second_channel.py UNIT: what sets the unit's second channel apart from the first. Starts from the first channel's numbers and changes only those in
parameters.SECOND, on the sine recordings of channel 2 and the low end of its noise ramp. Writes tools/fit/params/second.json. 30 s."""
import sys, time
from fit import *
from parameters import SECOND, save_second
if __name__ == "__main__":
    unit = sys.argv[1]; ch = f"{unit}_ch2"; rows = probes(); began = time.time()
    items = prepare([Sine(r, ch, 30) for r in rows if r["probe_type"] == "sine_ramp"]
        + [Sine(r, ch, 1.1) for r in rows if r["probe_type"] == "sine_burst" and r["feature_length_ms"] == 100]
        + timing(rows, 10, ch) + timing(rows, 100, ch) + peaks(rows, ch)
        + [LowSteady(r, ch) for r in rows if r["probe_type"] == "mls_ramp"] + [LowBurst(r, ch) for r in rows if r["probe_type"] == "sine_burst" and r["frequency"] == 40 and r["feature_length_ms"] == 100])
    first = np.array(values(unit)); fitted = np.array([n in SECOND and not (unit == "363" and n == "idle") for n in NAMES]) # the 363 shows no limit
    q, why, costs, least = search(items, first, fitted, 45, began); save_second(unit, dict(zip(NAMES, q.tolist())))
    print(unit, "channel 2:", why, f"{time.time() - began:.0f} s, cost {costs[0]:.2f} to {least:.2f}", {n: f"{q[i]:.4g} ({100 * (q[i] / first[i] - 1):+.1f}%)" for i, n in enumerate(NAMES) if fitted[i]})
