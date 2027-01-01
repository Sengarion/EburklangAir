# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""Where does the hardware's second harmonic come from? Adds one possible cause at a time to the model and compares level and phase with the slow sine
ramps. Prints how much is left over: 0 = all explained, 1 = nothing. Result: docs/MEASUREMENTS.md, "Second harmonic: what was tried". 30 s."""
import ctypes, itertools, shutil, trial
FOLDER = trial.copy("second_harmonic")
from distortion import *
X, Z = (ctypes.c_double * 16).in_dll(lib, "X"), (ctypes.c_double * 6).in_dll(lib, "Z"); G = np.arange(-50, -12, 2.0); BANDS = {40: (0, 1), 500: (1,), 5000: (2, 3)}
CAUSES = (("uneven rectifier", 0, 0.03), ("second FET", 4, 0.5), ("first FET", 8, 0.5), ("amplifier", 12, 0.1))

def second(y, x, f):
    """Second harmonic against the fundamental with its phase, whether it is clear of the noise, and the fundamental, at the levels of G."""
    a = lambda s, g: phasor(s, g, W, W // 2)[1]; F = a(y, f); z = a(y, 2 * f) / np.abs(F) * np.exp(-2j * np.angle(F)); lx = db(a(x, f)); at = lambda v: np.interp(G, lx, v)
    near = np.sqrt((np.abs(a(y, 2 * f - 9.1)) ** 2 + np.abs(a(y, 2 * f + 9.1)) ** 2) / 2) / np.abs(F); z = at(z.real) + 1j * at(z.imag); return z, np.abs(z) > 2 * at(near), at(np.abs(F))
def effect(u, x, f, where, i, amount):
    where[i] = amount; z = second(run(Q[u], x), x, f)[0] / amount; where[i] = 0; return z
def solve(parts, z, w):
    M = np.stack([p * w for p in parts], 1); t = z * w; return np.linalg.lstsq(np.r_[M.real, M.imag], np.r_[t.real, t.imag], rcond=1e-4)[0]
def left(parts, z, w, q): return np.sqrt(np.sum(np.abs((np.stack(parts, 1) @ q - z) * w) ** 2) / np.sum(np.abs(z * w) ** 2))

free, seen = {}, {}
for r in ramps():
    f = int(r["frequency"]); x = read(r["audio_in_path"])
    for u in Q:
        causes = {f"{n} {b + 1}": effect(u, x, f, X, o + b, d) for b in BANDS[f] for n, o, d in CAUSES}; shape = [effect(u, x, f, Z, k, 0.3) for k in range(6)]
        for c in "12":
            z, ok, Y = second(read(r[f"encode_path_{u}_ch{c}"]), x, f); w = ok / (np.abs(z) + 3e-4); parts = causes | {"output": Y / 2 + 0j, "input": 10 ** (G / 20) / 2 + 0j}
            free[f, u, c], seen[f, u, c] = shape + [Y / 2 + 0j], (z, w); print(f"{f:5d} Hz {u} ch{c}", end="")
            for k in (1, 2, 4):
                e, n = min((left(p := [parts[m] for m in names], z, w, solve(p, z, w)), names) for names in itertools.combinations(parts, k)); print(f"  | {k}: {e:.2f} {', '.join(n)}", end="")
            print()
print("\nThe second FET's curvature shaped freely at 500 Hz (7 numbers), then used elsewhere. Above 1 it makes things worse.")
for u in Q:
    for c, other in ("12", "21"):
        q = solve(free[500, u, c], *seen[500, u, c]); print(f"{u} ch{c}: itself {left(free[500, u, c], *seen[500, u, c], q):.2f}", *(f"| {n} {left(free[k], *seen[k], q):.2f}" for n, k in (("other channel", (500, u, other)), ("5 kHz", (5000, u, c)), ("40 Hz", (40, u, c)))))
shutil.rmtree(FOLDER)
