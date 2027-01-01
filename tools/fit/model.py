# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
import ctypes, os, pathlib, sys
import numpy as np
from scipy.fft import irfft, next_fast_len, rfft
from parameters import NAMES, RANGES, load, save, values
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/measurement"))
# The model as a library, from "cmake --build build --target air". Another build folder: set EBURKLANGAIR_BUILD.
BUILD = pathlib.Path(os.environ.get("EBURKLANGAIR_BUILD", ROOT / "build")).resolve(); FILE_NAME = {"darwin": "libair.dylib", "win32": "air.dll"}.get(sys.platform, "libair.so")
if not (BUILD / FILE_NAME).exists(): raise SystemExit(f"{BUILD / FILE_NAME} is missing. Build the target air, or set EBURKLANGAIR_BUILD to the build folder.")
lib = ctypes.CDLL(str(BUILD / FILE_NAME)); D = ctypes.POINTER(ctypes.c_double)
lib.air_run.argtypes = [D, D, ctypes.c_double, D, D, ctypes.c_long]; lib.air_run.restype = None

def run_up(q, xu, factor, use=(1, 1, 1, 1), fs=44100):
    xu = np.ascontiguousarray(xu, dtype=np.float64); y = np.empty_like(xu); q = np.asarray(q, dtype=np.float64); u = np.asarray(use, dtype=np.float64)
    c = lambda a: a.ctypes.data_as(D)
    lib.air_run(c(q), c(u), fs * factor, c(xu), c(y), len(xu)); return y

def _length(n):
    while n % 2 or next_fast_len(n, real=True) != n: n += 1
    return n

def up(x, factor):
    """Exact resampling by FFT. scipy's resample_poly loses 0.3 dB at 18 kHz and 2 dB at 20 kHz, up and down together."""
    n = _length(len(x) + 4096); return irfft(rfft(x, n), n * factor)[:len(x) * factor] * factor

def down(y, factor):
    n = _length(len(y) // factor + 4096); return irfft(rfft(y, n * factor)[:n // 2 + 1], n)[:len(y) // factor] / factor

def run(q, x, factor=4, use=(1, 1, 1, 1)):
    return down(run_up(q, up(x, factor), factor, use), factor)
