# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""main_path.py       : separates the hardware's main path from bands 3 and 4 by how each changes with level, on the slow noise ramp. Uses the model as it is.
                     Up to 0.0.5 this showed a dip near 13 kHz; since the detector hears the band's input it is gone.
main_path.py fit   : fits the model of 0.0.5 again with a dip in the main path, in a temporary copy, and scores the validation split. Nothing here is changed. 3 min.
Result: docs/MEASUREMENTS.md, "Loud highs: what looked like a dip"."""
import shutil, subprocess, sys, json, trial
ROOT = trial.ROOT
if sys.argv[1:] == ["fit"]:
    to = trial.copy("main_path_dip")
    for u in ("362", "363"):
        p = to / f"tools/fit/params/{u}.json"; p.write_text(json.dumps(json.loads(p.read_text()) | {"dip": 13400, "dipQ": 2.5, "dipDepth": 0.33}))
    if any([job.wait() for job in [subprocess.Popen([sys.executable, "tools/fit/fit.py", u, "75"], cwd=to) for u in ("362", "363")]]): sys.exit("a fit failed")
else: sys.path[:0] = [str(ROOT / "tools" / d) for d in ("validation", "fit", "measurement")]
from waveform import *
import response as rp
Q = {u: np.array(values(u)) for u in ("362", "363")}

def separate():
    x, f = heard(rp.x), rp.f; centres = [3000, 5000, 6500, 8000, 9500, 11000, 12500, 14000, 15500, 17000, 18500]; k = (f > 800) & (f < 12000); parts = [(t * FS, (t + 2) * FS) for t in range(3, 28)]
    pick = lambda v: [np.mean(v[(f > g / 1.05) & (f < g * 1.05)]) for g in centres]; conv = lambda a, b: rp.transfer(rp.conv, a, b) * 10 ** (-cut_at(f) / 40)
    print("Main path, hardware against model, dB / degrees\nkHz     ", "".join(f"{c / 1000:>10g}" for c in centres))
    for u in Q:
        main = run(Q[u], x, use=(0, 0, 0, 0)); band = [run(Q[u], x, use=tuple(int(i == b) for i in range(4))) - main for b in range(4)]; whole = main + sum(band)
        for c in "12":
            hw = read(rp.r[f"encode_path_{u}_ch{c}"]); a, b = 26 * FS, 29 * FS; e = rp.transfer(whole, a, b) * conv(a, b) / rp.transfer(hw, a, b)
            turn = np.exp(1j * np.angle(np.sum(e[k][1:] * np.conj(e[k][:-1]))) * np.arange(len(f))); rows = []
            for a, b in parts:
                M = rp.transfer(main, a, b); rows.append([pick(v / M) for v in (rp.transfer(hw, a, b) * turn / conv(a, b) - rp.transfer(band[0] + band[1], a, b), rp.transfer(band[2], a, b), rp.transfer(band[3], a, b))])
            H, B3, B4 = np.moveaxis(np.array(rows), 1, 0); path = [np.linalg.lstsq(np.stack([np.ones(len(H)), B3[:, i], B4[:, i]], 1) / np.abs(H[:, i:i + 1]), H[:, i] / np.abs(H[:, i]), rcond=None)[0][0] for i in range(len(centres))]
            print(f"{u} ch{c}", "".join(f"{db(z):+6.2f}/{np.degrees(np.angle(z)):+3.0f}" for z in path))

def validate():
    for u in Q:
        for a, b in split_files("validation", u):
            i = Phase(a, b, 30); level, phase = i.parts(run(Q[u], i.x)); high = np.tile(i.CENTRES >= 8000, len(i.groups))[i.all]; rms = lambda v: np.sqrt(np.mean(v ** 2))
            print(f"{u} {a[-15:-10]}: level in narrow ranges {rms(level):.3f} dB RMS, above 8 kHz {rms(level[high]):.3f}, phase {rms(phase * 6.6):.2f} degrees, waveform {waveform_error(after(run(Q[u], heard(read(a)), 4)), read(b))[0]:.1f} dB")

if sys.argv[1:] == ["fit"]:
    print({u: {n: round(v, 3) for n, v in load(u).items() if n.startswith("dip")} for u in Q}); validate(); shutil.rmtree(to)
else: separate(); validate()
