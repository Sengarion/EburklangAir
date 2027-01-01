# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""Which channel of the hardware made which noise recording? The dataset doesn't say. Where the input is silent the hum is left, and it differs between
the channels. No model is used and the test recordings are never read. Result: docs/MEASUREMENTS.md, "The noise recordings come from two channels". 2 s."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "fit"))
from fit import *
HUM = {"362": 120, "363": 60}; W = 4410

def hum(pin, pout, f):
    """Level of the hum at f Hz in dBFS, peak, over all silent tenths of a second that follow another silent one; and how many there are."""
    x, h = read(pin), read(pout); m = min(len(x), len(h)) // W; x, h = (s[:m * W].reshape(m, W) for s in (x, h))
    quiet = 10 * np.log10(np.mean(x ** 2, 1) + 1e-14) < -95; h = h[quiet & np.r_[False, quiet[:-1]]]
    if len(h) < 3: return None, len(h)
    a = (h - h.mean(1, keepdims=True)) * np.hanning(W) @ np.exp(-2j * np.pi * f * np.arange(W) / FS)
    return 20 * np.log10(np.sqrt(np.mean(np.abs(a) ** 2)) * 4 / W + 1e-12), len(h)

if __name__ == "__main__":
    for u, f in HUM.items():
        for c in "12":
            v = [l for l, n in (hum(r["audio_in_path"], r[f"encode_path_{u}_ch{c}"], f) for r in probes()) if l is not None]
            print(f"{u} channel {c}: hum at {f} Hz {np.median(v):6.1f} dBFS, {len(v)} recording(s) with silence")
        for split in ("train", "validation"):
            for a, b in split_files(split, u):
                l, n = hum(a, b, f); print(f"{u} {split:10s} {a[-15:-10]}: {l:6.1f} dBFS, {n} silent tenths of a second")
