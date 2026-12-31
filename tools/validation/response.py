# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""Model against hardware on the slow noise ramp: gain and phase per frequency at five levels. fit.py doesn't use this recording; low_end.py uses its low end."""
import json, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "fit"))
from fit import *
Q = {u: np.array([json.loads((ROOT / f"tools/fit/params/{u}.json").read_text())[n] for n in NAMES]) for u in ("362", "363")}
r = next(r for r in probes() if r["probe_type"] == "mls_ramp"); x, conv = read(r["audio_in_path"]), read(r["DA_AD_path"])
N = 8192; f = np.fft.rfftfreq(N, 1 / FS); w = np.hanning(N); centres = [38, 50, 70, 100, 140, 200, 500, 1200, 3000, 6500, 9000, 12000, 15000, 17500, 19500]
def transfer(y, a, b):
    X, Y = (np.stack([np.fft.rfft(s[i:i + N] * w) for i in range(a, b - N, N // 4)]) for s in (x, y)); return (Y * np.conj(X)).sum(0) / (np.abs(X) ** 2).sum(0)
if __name__ == "__main__":
    print("Model minus hardware, dB / degrees. Converters and a pure delay are taken out.\n" + " " * 20 + "".join(f"{c:>10}" for c in centres)); errors = {u: [] for u in Q}
    for u in Q:
        m = run(Q[u], heard(x))
        def against(c, a, b): return transfer(m, a, b) * transfer(conv, a, b) * 10 ** (-cut_at(f) / 40) / transfer(read(r[f"encode_path_{u}_ch{c}"]), a, b)
        # The delay comes from the loudest part, where the bands hardly add anything, and is the same for all levels.
        k = (f > 800) & (f < 12000); slope = {c: np.angle(np.sum((e := against(c, 26 * FS, 29 * FS))[k][1:] * np.conj(e[k][:-1]))) for c in "12"}
        for a, b in ((3, 6), (9, 12), (15, 18), (20, 23), (26, 29)):
            a, b = a * FS, b * FS
            for c in "12":
                e = against(c, a, b) * np.exp(-1j * slope[c] * np.arange(len(f))) # before averaging: turning phase would look like loss
                p = [e[(f > g / 1.06) & (f < g * 1.06)] for g in centres]; line = [(np.mean(db(s)), np.degrees(np.angle(s.sum()))) for s in p]; errors[u].append([v[0] for v in line])
                print(f"{u} ch{c} {20 * np.log10(np.std(x[a:b])):5.0f} dBFS  ", "".join(f"{g:+6.2f}/{h:+3.0f}" for g, h in line))
    for u in Q: print(f"{u}: {np.sqrt(np.mean(np.square(errors[u]))):.2f} dB RMS over all of these")
