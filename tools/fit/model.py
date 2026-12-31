# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
import ctypes, pathlib, sys
import numpy as np
from scipy.signal import resample_poly
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/measurement"))
lib = ctypes.CDLL(str(ROOT / "build/libair.dylib")); D = ctypes.POINTER(ctypes.c_double)
lib.air_run.argtypes = [D, D, ctypes.c_double, D, D, ctypes.c_long]; lib.air_run.restype = None
NAMES = ["main"] + [f"weight{b}" for b in "1234"] + [f"sense{b}" for b in "1234"] + ["fet", "pinch", "clip",
         "release12", "release34", "smooth12", "smooth34", "attack", "upStart", "upGain", "downStart", "downGain"]
START = np.array([0.94, 2.3, 2.2, 2.85, 2.65, 60, 60, 60, 60, 1, 0.3, 0.12, 0.03, 0.03, 0.1, 0.05, 0.001, 0.5, 20, 0.5, 5.0])

def run_up(q, xu, factor, use=(1, 1, 1, 1), fs=44100):
    xu = np.ascontiguousarray(xu, dtype=np.float64); y = np.empty_like(xu); q = np.asarray(q, dtype=np.float64); u = np.asarray(use, dtype=np.float64)
    c = lambda a: a.ctypes.data_as(D)
    lib.air_run(c(q), c(u), fs * factor, c(xu), c(y), len(xu)); return y

def run(q, x, factor=4, use=(1, 1, 1, 1)):
    return resample_poly(run_up(q, resample_poly(x, factor, 1), factor, use), 1, factor)[:len(x)]
