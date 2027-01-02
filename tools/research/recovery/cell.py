# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""cell.py FOLDER: builds FOLDER/libcell3.dylib, the released encoder with other gain cells and detectors to choose from (docs/GAIN_CELL_STUDY.md), without the probes of instrument.py.
As a module: cell_out(q, extra, x). Neutral extras give the released model (cell.py checks that)."""
import ctypes, os, pathlib, subprocess, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[3]; sys.path[:0] = [str(ROOT / "tools/fit"), str(pathlib.Path(__file__).resolve().parent)]
# sep: volts by which FET 1 starts before FET 2. k1, k2, s1, s2: each FET's steepness and knee as a factor on the common ones. centre: of the third harmonic's term, volts above FET 2's start; width: its knee.
# drain2: drain of FET 2 as a factor on FET 1's. series: a resistance in series with FET 2, ohms (docs/GATE_NETWORK_STUDY.md).
# before: 1 takes what couple multiplies before each band's resistor to the sum, where Q406 listens; 0 after it, as in docs/GAIN_CELL_STUDY.md.
# r408: band 2's R408 as a factor; cap2, cap34: C406 of bands 1 and 2, of 3 and 4, as a factor; film2, film34: the same for C410; quick4: `feed` of band 4 as a factor on band 3's; source: a resistance before R436, ohms; bypass: D404 + D405, V; ohms: 1 gives the rectifier's rest current and the bypass the band's own R436 and R437, 0 the 10k of bands 3 and 4 for all, as released (docs/CHARGING_362_STUDY.md).
# slant2, slant4: a factor on s2 and drain2 in band 2 and 4, for a divider of their own (gate2, gate4 of fold.py).
# sep1 to sep4: added to sep for one band. couple: volts at the gates per unit of the band's output (C406, Q406). drain: volts per unit of the signal across a FET, which lowers its voltage. recSl, leakA: the rectifier's slope, V, and current at rest, uA.
EXTRA = ("sep", "k1", "k2", "s1", "s2", "centre", "width", "couple", "drain", "recSl", "leakA", "sep1", "sep2", "sep3", "sep4", "drain2", "series", "before", "r408", "cap2", "cap34", "source", "bypass", "ohms", "film2", "film34", "quick4", "slant2", "slant4")
EDITS = (
    ("    using Vec = float __attribute__ ((vector_size (16)));\n", """public:
    using Vec = float __attribute__ ((vector_size (16)));
    struct Cell { float sep = 0, k1 = 1, k2 = 1, s1 = 1, s2 = 1, centre = 0, width = 1, couple = 0, drain = 0, drain2 = 1, series = 0, rs = 0.049f, leak = 0, r408 = 1, cap2 = 1, cap34 = 1, film2 = 1, film34 = 1, quick4 = 1, source = 0; Vec by {}, per { 1, 1, 1, 1 }, slant { 1, 1, 1, 1 }, more {}, limit { 1.25f, 1.25f, 1.25f, 1.25f }; const float* table = nullptr; } x;
    Vec factor (Vec g) const noexcept
    {
        Vec f = all (1);
        for (int b = 0; b < 4; ++b) { const float p = std::min (std::max ((g[b] - start[b] + 2) * 64, 0.0f), 510.0f); const int i = int (p); const float* t = x.table + 512 * b; f[b] = t[i] + (p - float (i)) * (t[i + 1] - t[i]); }
        return f;
    }
"""),
    ("const Vec u = (gate - start) * perSoft, flat = fet * plus (u); gate = v2;",
     """const Vec used = gate; gate = v2; const Vec ride = x.couple * weight * x.per * last, over = used - start + ride;
        const Vec flat = fet * x.k2 * plus ((over - x.drain * (x.drain2 * x.slant) * last) * (perSoft / (x.s2 * x.slant))), flat1 = fet * x.k1 * plus ((over + x.sep + x.by - x.drain * last * root (ratio)) * (perSoft / x.s1));"""),
    ("const Vec off = u - 5.9f,", "const Vec off = (used - start - x.centre) / x.width,"),
    ("const Vec w1 = flat * flat / (flat + 0.14f * bend * ratio),", "const Vec w1 = flat1 * flat1 / (flat1 + 0.14f * bend * ratio),"),
    ("w2 = flat + bend, z1", "w20 = flat + bend, w2 = w20 / (1.0f + x.series * w20), z1"),
    ("pass = z1 / (z1 * z2 + 10e3f * (w1 * z2 + w2 * z1)), out", "pass0 = z1 / (z1 * z2 + 10e3f * (w1 * z2 + w2 * z1)), pass = x.table ? pass0 * factor (used) : pass0, out"),
    ("const Vec both = float (slope) * series (plus ((rect - v1) * float (1 / slope) + leak)), half = 0.5f * both;", "const Vec both = x.rs * series (plus ((rect - v1) * (1 / x.rs) + x.leak + x.more)), r436v { 20e3f, 20e3f, 10e3f, 10e3f }, half = both * (r436v / (2.0f * r436v + x.source));"),
    ("const Vec more = half - float (bypass), push = half + (more > 0.0f ? more : all (0)), e = v1 * tap + push;", "const Vec over = (both - x.limit) * (r436v / (r436v + x.source)), push = half > x.limit ? over : half, e = v1 * tap + push;"),
    ("constexpr double c410 = 0.1e-6, r440 = 47e3;", "constexpr double r440 = 47e3; const double c410 = 0.1e-6 * (b < 2 ? x.film2 : x.film34);"),
    ("part (dt / (p.feed * ra) / c410)", "part (dt / (p.feed * (b == 3 ? x.quick4 : 1) * ra) / c410)"),
    ("c406[] { 2.2e-6, 2.2e-6, 1e-6, 1e-6 };", "drawn[] { 2.2e-6, 2.2e-6, 1e-6, 1e-6 }; const double c406[] { drawn[0] * x.cap2, drawn[1] * x.cap2, drawn[2] * x.cap34, drawn[3] * x.cap34 };"),
    ("Vec { 47e3f, 10e3f, 47e3f, 47e3f } * w2", "Vec { 47e3f, 10e3f * x.r408, 47e3f, 47e3f } * w2"),
)
CAPI = '''// SPDX-FileCopyrightText: 2026 Holtackers
// SPDX-License-Identifier: AGPL-3.0-only
#include "Encoder.h"
#include <cstring>
using eburklangair::air::Params; using eburklangair::air::Encoder;
extern "C" void cell_run (const double* q, const double* x, const float* table, double fs, const double* in, double* out, long n, const double* use, double direct)
{
    Params p; std::memcpy (&p, q, sizeof (p)); Encoder e; auto& c = e.x; // the rest position depends on the rectifier, so it comes before prepare()
    c.sep = float (x[0]); for (int b = 0; b < 4; ++b) c.by[b] = float (x[11 + b]); c.k1 = float (x[1]); c.k2 = float (x[2]); c.s1 = float (x[3]); c.s2 = float (x[4]); c.centre = float (x[5]); c.width = float (x[6]); c.couple = float (x[7]); c.drain = float (x[8]); c.drain2 = float (x[15]); c.series = float (x[16]); if (x[17] > 0) c.per = { 11.0f / 11.3f, 1, 8.87f / 11.3f, 9.53f / 11.3f }; c.rs = float (x[9]);
    c.r408 = float (x[18]); c.cap2 = float (x[19]); c.cap34 = float (x[20]); c.source = float (x[21]); c.film2 = float (x[24]); c.film34 = float (x[25]); c.quick4 = float (x[26]); c.slant = { 1, float (x[27]), 1, float (x[28]) }; for (int b = 0; b < 4; ++b) { c.limit[b] = float (x[22] - (x[23] > 0 && b < 2 ? 2 * 0.049 * std::log (2.0) : 0)); c.more[b] = x[23] > 0 && b < 2 ? float (std::log (2.0)) : 0.0f; }
    c.leak = float (std::log (x[10] * 1e-6 * 20e3 / x[9])); c.table = table; e.prepare (fs, p);
    for (long i = 0; i < n; ++i) out[i] = e.process (in[i], { use[0], use[1], use[2], use[3] }, {}, direct);
}
'''
def build(folder):
    folder = pathlib.Path(folder) / "cell"; folder.mkdir(parents=True, exist_ok=True); t = (ROOT / "Source/dsp/Encoder.h").read_text()
    for a, b in EDITS:
        if t.count(a) != 1: raise SystemExit(f"{t.count(a)} places instead of one: {a[:70]}")
        t = t.replace(a, b)
    (folder / "Encoder.h").write_text(t); (folder / "cell.cpp").write_text(CAPI); subprocess.run(["c++", "-std=c++20", "-O3", "-shared", "-fPIC", str(folder / "cell.cpp"), "-o", str(folder.parent / "libcell3.dylib")], check=True)
if __name__ == "__main__" and len(sys.argv) > 1: build(sys.argv[1])
D, F32 = ctypes.POINTER(ctypes.c_double), ctypes.POINTER(ctypes.c_float); _lib = ctypes.CDLL(str(pathlib.Path(os.environ["EBURKLANGAIR_LAB"]) / "libcell3.dylib")); _lib.cell_run.restype = None
_lib.cell_run.argtypes = [D, D, F32, ctypes.c_double, D, D, ctypes.c_long, D, ctypes.c_double]
def neutral(q): return np.array([0, 1, 1, 1, 1, 5.9 * q[14], q[14], 0, 0, .049, .5, 0, 0, 0, 0, 1, 0, 0, 1, 1, 1, 0, 1.25, 0, 1, 1, 1, 1, 1])
def cell_out(q, extra, x, table=None, use=(1, 1, 1, 1), direct=1., rate=176400.):
    x = np.ascontiguousarray(x); y = np.empty_like(x); q, e = (np.ascontiguousarray(a, float) for a in (q, extra)); t = None if table is None else np.ascontiguousarray(table, np.float32); p = lambda a, k=D: None if a is None else a.ctypes.data_as(k)
    _lib.cell_run(p(q), p(e), p(t, F32), rate, p(x), p(y), len(x), p(np.array(use, float)), direct); return y
if __name__ == "__main__":
    from lab import *
    import time
    for g in GROUPS:
        t = Take(*g, TRAINING[g][0]); a = time.time(); y = cell_out(t.q, neutral(t.q), t.up); a = time.time() - a; r = run_up(t.q, t.up, 4); h = simulate_up(t.q, t.up, mode=2, table=(w := np.full((4, 512), 1.02))); print(*g, f"neutral: {db(np.std(y - r) / np.std(r)):.0f} dB from the released model, with a table {db(np.std(cell_out(t.q, neutral(t.q), t.up, w) - h) / np.std(h)):.0f} dB from lab.py's; {1000 * a:.0f} ms")
