# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""Attack and recovery from the sine bursts: gain against time around the level steps."""
import json
import numpy as np
from recordings import CHANNELS, DATA, FS, db, phasor, probes, read

out = {}
for r in (r for r in probes() if r["probe_type"] == "sine_burst"):
    f, ms = r["frequency"], r["feature_length_ms"]
    if ms < 100: continue                       # too short to settle; kept for validation
    win = int(FS * max(2 / f, 0.001)); hop = max(1, int(FS * 0.0005))
    x = read(r["audio_in_path"]); t, zx = phasor(x, f, win, hop); lx = db(zx); t = t / FS
    zc = phasor(read(r["DA_AD_path"]), f, win, hop)[1]
    hi = lx > -27; up = t[1:][hi[1:] & ~hi[:-1]]; dn = t[1:][~hi[1:] & hi[:-1]]
    if len(up) == 0: print(f, ms, "no steps found"); continue
    if ms == 1000 and f == 500: print("steps up at", np.round(up[:4], 3), "down at", np.round(dn[:4], 3))
    for c in CHANNELS:
        g = db(phasor(read(r[f"encode_path_{c}"]), f, win, hop)[1] / zc)
        rec = {}
        for name, edges in (("attack", up), ("recovery", dn)):
            seg = [np.interp(np.arange(0, min(0.19, 1) if name == "recovery" else ms / 1000 * .95, 0.0005) + e, t, g) for e in edges if e + 0.2 < t[-1]]
            s = np.mean(seg, 0) if seg else np.array([]); rec[name] = s.tolist()
        before = np.mean([np.interp(e - 0.01, t, g) for e in up])
        out[f"{f:.0f}_{ms:.0f}_{c}"] = dict(before=float(before), **rec)
        a, q = np.array(rec["attack"]), np.array(rec["recovery"])
        pick = lambda s, times: " ".join(f"{s[int(m*2)]:6.2f}" if int(m * 2) < len(s) else "     -" for m in times)
        print(f"{f:6.0f} Hz {ms:5.0f} ms {c}  before {before:6.2f} | attack 1,2,5,10,20,50 ms {pick(a,(1,2,5,10,20,50))} | recovery 2,5,10,20,50,100,180 ms {pick(q,(2,5,10,20,50,100,180))}")
(DATA / "results/dynamics.json").write_text(json.dumps(out))
