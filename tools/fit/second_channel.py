# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""second_channel.py UNIT: what sets the unit's second channel apart from the first. Starts from the first channel's numbers and changes only those in
parameters.SECOND, on the sine recordings of channel 2 and the low end of its noise ramp. The 363 has a voltage of D408 for each band instead of one, and the
training noise of channel 2's group as well, with extra weight on the recovery: docs/TRIAL_363_SECOND.md. Writes tools/fit/params/second.json. 30 s."""
import sys, time
from fit import *
from parameters import SECOND, save_second
GROUP = ("00001", "00003", "00011", "00013", "00015") # the 363's training recordings of channel 2, told by the hum (tools/research/channels.py)
FREE = {"362": [n for n in SECOND if not n.startswith("downBy")], "363": [n for n in SECOND if n not in ("down", "idle")]} # the 363 shows no limit of Q409; down and downBy would say the same twice
class Falls(Noise):
    """Only the frames 12 to 105 ms after falls of 10 dB or more, as tools/validation/paired.py measures the recovery."""
    def __init__(s, pin, pout, seconds):
        super().__init__(pin, pout, seconds); ranges = len(EDGES) - 2; m = (len(s.target) - s.low) // ranges; k = np.zeros(m, bool)
        for i in np.flatnonzero(np.r_[0, np.diff(10 * np.log10(np.mean(s.x[:m * 512].reshape(-1, 512) ** 2, 1) + 1e-12))] <= -10): k[i + 1:i + 9] = True
        s.ok &= np.r_[np.zeros(s.low, bool), np.repeat(k, ranges)]; s.weight = 2 / np.sqrt(s.ok.sum())
if __name__ == "__main__":
    unit = sys.argv[1]; ch = f"{unit}_ch2"; rows = probes(); began = time.time()
    items = prepare([Sine(r, ch, 30) for r in rows if r["probe_type"] == "sine_ramp"]
        + [Sine(r, ch, 1.1) for r in rows if r["probe_type"] == "sine_burst" and r["feature_length_ms"] == 100]
        + timing(rows, 10, ch) + timing(rows, 100, ch) + peaks(rows, ch)
        + [LowSteady(r, ch) for r in rows if r["probe_type"] == "mls_ramp"] + [LowBurst(r, ch) for r in rows if r["probe_type"] == "sine_burst" and r["frequency"] == 40 and r["feature_length_ms"] == 100]
        + ([k(*f, s) for k, s in ((Noise, 6), (Falls, 20)) for f in split_files("train", unit) if f[0][-15:-10] in GROUP] if unit == "363" else []))
    first = np.array(values(unit)); fitted = np.array([n in FREE[unit] for n in NAMES])
    q, why, costs, least = search(items, first, fitted, 45, began); save_second(unit, dict(zip(NAMES, q.tolist())))
    print(unit, "channel 2:", why, f"{time.time() - began:.0f} s, cost {costs[0]:.2f} to {least:.2f}", {n: f"{q[i]:.4g}" + (f" ({100 * (q[i] / first[i] - 1):+.1f}%)" if first[i] else "") for i, n in enumerate(NAMES) if fitted[i]})
