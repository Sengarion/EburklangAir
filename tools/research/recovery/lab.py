# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""Shared by the experiments of docs/RECOVERY_MECHANISM.md: recordings (training only), the instrumented model, falls, steady sound, lateness. lab.py: proves that the probes change nothing.
Set EBURKLANGAIR_LAB to the folder of instrument.py, EBURKLANGAIR_DATA to the recordings."""
import os, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parents[1] / "fit"), str(HERE.parents[1] / "measurement")]
from fit import *
from check import TRAINING, baseline, recording
from guards import need
from parameters import load_second
LAB = pathlib.Path(os.environ["EBURKLANGAIR_LAB"]); tool = ctypes.CDLL(str(LAB / "liblab.dylib")); STEP = 44; DT = STEP / (4 * FS) * 1000      # one row of the log: 0.2494 ms
NOW = ("v1", "v2", "gate", "emitter", "cell", "flat", "w2", "i0", "d"); SUM = ("charge", "r435", "conducts", "r440", "d408", "up", "drive2", "own2", "input2", "rect")
U8 = ctypes.POINTER(ctypes.c_ubyte); F32 = ctypes.POINTER(ctypes.c_float); ptr = lambda a, t=D: None if a is None else a.ctypes.data_as(t)
tool.lab_run.argtypes = [D, D, F32, D, ctypes.c_double, D, U8, D, D, ctypes.c_long, ctypes.c_long]; tool.lab_run.restype = None
tool.lab_give.argtypes = [D, ctypes.c_int, ctypes.c_double, D, D, ctypes.c_long]; tool.lab_give.restype = None
GROUPS = list(TRAINING); ALL = [(u, c, n) for (u, c), ns in TRAINING.items() for n in ns]
RANGE = ((2000, 5000), (5000, 8000), (8000, 10000), (10000, 12000), (12000, 15000), (15000, 18000)); SOS = [butter(3, r, "band", fs=FS, output="sos") for r in RANGE]
EDGE = np.arange(4, 81, 4); TIME = (EDGE[1:] + EDGE[:-1]) / 2          # pieces of 4 ms, 4 to 80 ms after a fall
lev = lambda s: 10 * np.log10(np.mean(s ** 2) + 1e-12); rms = lambda v: float(np.sqrt(np.nanmean(np.square(v))))
def numbers(u, c): return np.array(values(u) if c == 1 else list(load_second(u).values()))
def simulate_up(q, xu, mode=0, table=None, use=(1, 1, 1, 1, 1), after=None, solver=0, log=False, push=1, r435=1, r440=1, downAdd=0, sink=1):
    xu = np.ascontiguousarray(xu); y = np.empty_like(xu); rows = (len(xu) + STEP - 1) // STEP; s = np.zeros((rows, 76)) if log else None; q = np.ascontiguousarray(q, dtype=float)
    o = np.array([mode, solver, push, r435, r440, downAdd, sink], float); t = np.ascontiguousarray(np.ones((4, 512)) if table is None else table, dtype=np.float32); w = np.array(use, float)
    a = None if after is None else np.ascontiguousarray(after, dtype=np.uint8); need(a is None or len(a) >= rows, "after is too short")
    tool.lab_run(ptr(q), ptr(o), ptr(t, F32), ptr(w), FS * 4.0, ptr(xu), ptr(a, U8), ptr(y), ptr(s), len(xu), STEP)
    return (y, {n: s[:, 4 * i:4 * i + 4] for i, n in enumerate(NOW + SUM)}) if log else y
def power(y): # running energy of each range, so any piece of time is a difference
    return np.array([np.r_[0, np.cumsum(sosfilt(k, y) ** 2)] for k in SOS])
def _loss(): # what the converters take off in each range, from the noise recorded without the hardware
    r = next(r for r in probes() if r["probe_type"] == "mls_ramp"); a, b = (power(read(r[k])[18 * FS:29 * FS]) for k in ("audio_in_path", "DA_AD_path")); return 10 * np.log10(a[:, -1] / b[:, -1])
LOST = _loss()
class Take:
    """One training recording, its hardware and the numbers of its channel."""
    def __init__(s, u, c, name, seconds=27, start=2.0):
        f = next(f for f in split_files("train", u) if f[0][-15:-10] == name); recording(u, c, name, "train"); s.u, s.c, s.name, s.q = u, c, name, numbers(u, c); a, n = int(start * FS), int(seconds * FS)
        s.full = read(f[0])[a:a + n]; s.x = heard(read(f[0]))[a:a + n]; s.hw = read(f[1])[a:a + n]; s.up = up(s.x, 4); s.Px, s.Ph = power(s.x), power(s.hw)
        l = 10 * np.log10(np.convolve(s.x ** 2, np.ones(44) / 44, "valid")[::44] + 1e-12); s.ms = l; s.at = s._falls(l); s.steady = s._steady(l); s.target = s.pieces(s.Ph) + LOST[:, None, None]; s.X = s.pieces(s.Px)
        rate = s.X - 10 * np.log10(4); s.ok = (np.maximum.accumulate(np.abs(rate - rate[:, :, :1]), axis=2) < 7) & (s.target > -65) & (s.X > -75)
        s.before = np.array([lev(s.x[p - 572:p - 132]) for p in s.at]); s.goal = np.array([lev(s.x[p + 176:p + 1764]) for p in s.at]); s.crest = np.array([20 * np.log10(np.abs(s.x[p + 176:p + 1764]).max()) - g for p, g in zip(s.at, s.goal)])
    def _falls(s, l, least=8):
        out, last = [], -FS
        for p in np.flatnonzero(l[:-3] - l[3:] >= least - 1) * 44:
            if p - last < 20 * 44: continue
            last = p; z = p + 132; a, b = lev(s.x[max(p - 441, 0):p]), lev(s.x[z:z + 441])
            if a - b >= least and b > -60 and z > 4500 and z + 90 * 44 < len(s.x): out.append(z)
        return np.array(out, int)
    def _steady(s, l): # starts of pieces of 2048 samples (46 ms) in sound that has been steady for 250 ms and is at least 400 ms after a fall
        drop = np.flatnonzero(l[:-3] - l[3:] >= 5) + 3; out = []
        for p in range(450, len(l) - 48, 47):
            w = np.convolve(10 ** (l[p - 250:p + 47] / 10), np.ones(20) / 20, "valid"); near = drop[(drop > p - 400) & (drop < p + 47)]
            if 10 * np.log10(w.max() / w.min()) < 4 and not len(near) and lev(s.x[p * 44:p * 44 + 2048]) > -65: out.append(p * 44)
        return np.array(out, int)
    def pieces(s, P): i = s.at[:, None] + (EDGE * 44.1).astype(int); return 10 * np.log10(np.diff(P[:, i], axis=2) + 1e-12)
    def still(s, P): return 10 * np.log10(P[:, s.steady + 2048] - P[:, s.steady] + 1e-12)          # range, piece
    def run(s, q=None, **k): r = simulate_up(s.q if q is None else q, s.up, **k); return (down(r[0], 4), r[1]) if k.get("log") else down(r, 4)
    def row(s, p): return (np.asarray(p) * 4) // STEP
def lateness(G, E, ok, offset=False):
    """Best shift in ms for one curve, and with offset the shift and the offset together. NaN where the gain hardly recovers."""
    if ok.sum() < 6 or np.ptp(G[ok]) < 2: return (np.nan, np.nan) if offset else np.nan
    g = np.gradient(G, TIME)[ok]; e = E[ok]
    if not offset: return -np.sum(e * g) / np.sum(g * g)
    A = np.c_[-g, np.ones(len(g))]
    if np.std(g) < 1e-3 or abs(np.sum(g)) / np.sqrt(len(g) * np.sum(g * g)) > 0.9: return np.nan, np.nan
    return tuple(np.linalg.lstsq(A, e, rcond=None)[0])
def takes(which=None): return list(cf.ThreadPoolExecutor(8).map(lambda a: Take(*a), which or ALL))
if __name__ == "__main__":
    print(baseline()); T = takes(); fl = np.zeros(len(T[0].up) // STEP + 1, np.uint8); fl[::3] = 1; flat_ = np.ones((4, 512)); pool = cf.ThreadPoolExecutor(8)
    plain = ctypes.CDLL(str(LAB / "libplain.dylib")); plain.air_run.argtypes = lib.air_run.argtypes; plain.air_run.restype = None
    def same(t):
        y = np.empty_like(t.up); q, x, w = (np.ascontiguousarray(a, float) for a in (t.q, t.up, np.ones(4))); plain.air_run(ptr(q), ptr(w), FS * 4.0, ptr(x), ptr(y), len(x)); released = run_up(t.q, t.up, 4); z, _ = simulate_up(t.q, t.up, log=True); return [np.array_equal(y, v) for v in (simulate_up(t.q, t.up), z, simulate_up(t.q, t.up, mode=1), simulate_up(t.q, t.up, mode=2), simulate_up(t.q, t.up, after=fl))] + [db(np.std(y - released) / np.std(y) + 1e-20)]
    for t, r in zip(T, pool.map(same, T)): print(t.u, t.c, t.name, f"{len(t.at)} falls, {len(t.steady)} steady pieces | bit for bit: probes off {r[0]}, logging {r[1]}, frozen with 0 dB {r[2]}, loop with 0 dB {r[3]}, 'after' with neutral changes {r[4]} | against the project's own build {r[5]:.0f} dB")
