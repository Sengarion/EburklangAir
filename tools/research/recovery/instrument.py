# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""instrument.py FOLDER: builds the released encoder with probes as FOLDER/liblab.dylib. The probes are put into a copy of Source/dsp/Encoder.h by exact replacements, so the released
code stays as it is and the order of every step too. With everything off the output has to be the same bit for bit (lab.py checks that)."""
import pathlib, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parents[3]
MEMBERS = '''
    // ---- probes, research only ----
    struct Lab
    {
        int mode = 0;                     // static correction: 0 none, 1 frozen (only on the way out), 2 in the loop
        const float* table = nullptr;     // per band 512 factors over gate - start, from -2 V in steps of 1/64 V
        int solver = 0;                   // discharge: 0 released, 1 the same circuit solved exactly, 2 also with Q409's own voltage changing with its current
        float push = 1, r435 = 1, r440 = 1, downAdd = 0, sink = 1; // only where "after" is set: the residual charge, 1 / R435, 1 / R440, D408's voltage, Q409's current
        bool after = false;
        double sum[10][4] {}; double now[9][4] {};
    } lab;
    Vec rolledF {};
    Vec factor (Vec g) const noexcept
    {
        Vec f = all (1);
        for (int b = 0; b < 4; ++b) { const float p = std::min (std::max ((g[b] - start[b] + 2) * 64, 0.0f), 510.0f); const int i = int (p); const float* t = lab.table + 512 * b; f[b] = t[i] + (p - float (i)) * (t[i + 1] - t[i]); }
        return f;
    }
    // KCL at Q409's emitter, e volts above rest when nothing flows back. C406 gives off (v - ve) / R440 + D408's current; R438 and R439 take (ve + idle) / 35.8k; Q409 delivers the difference,
    // and its emitter follows with 26 mV per factor e of that current. Bisection: the two sides run against each other.
    double solve (int b, double e, double v) const noexcept
    {
        const double rs = sinkOhms, dn = double (down[b]) + (lab.after ? lab.downAdd : 0), k = lab.after ? lab.r440 : 1, s = lab.after ? lab.sink : 1, rest0 = lab.solver == 2 ? double (idle) / rs * s : std::max (e + double (idle), 1e-3) / rs * s;
        const auto back = [&] (double ve) { const double u = (v - ve - dn) / slope - std::log (mostAmps / testAmps); return (v - ve) / 47e3 * k + mostAmps * (u > 30 ? u : std::log1p (std::exp (u))); };
        double lo = e - 0.3, hi = std::max (v, e) + 0.3;
        for (int i = 0; i < 34; ++i) { const double m = 0.5 * (lo + hi), q = (m + double (idle)) / rs * s - back (m); if (q <= 0 || m < e + 0.026 * std::log (rest0 / q)) lo = m; else hi = m; }
        return back (0.5 * (lo + hi));
    }
'''
EDITS = (
    ("    using Vec = float __attribute__ ((vector_size (16)));\n", "public:\n    using Vec = float __attribute__ ((vector_size (16)));\n" + MEMBERS),
    ("flat = fet * plus (u); gate = v2;", "flat = fet * plus (u), used = gate; gate = v2;"),
    ("pass = z1 / (z1 * z2 + 10e3f * (w1 * z2 + w2 * z1)), out = pass * in, r21 = z2 / z1; cell = weight * pass;",
     "pass0 = z1 / (z1 * z2 + 10e3f * (w1 * z2 + w2 * z1)), pass = lab.mode == 2 ? pass0 * factor (used) : pass0, out = pass * in, r21 = z2 / z1; cell = weight * pass;"),
    ("const Vec held = v2 - down, at = emitter > held ? emitter : held, r440 = (s < down ? s : down) * float (1 / 47e3);",
     "const Vec dn = lab.after ? down + lab.downAdd : down, held = v2 - dn, at = emitter > held ? emitter : held, r440 = (s < dn ? s : dn) * float (1 / 47e3) * (lab.after ? lab.r440 : 1.0f);"),
    ("const Vec left = (at + idle) * float (1 / sinkOhms) - r440,", "const Vec left = (at + idle) * float (1 / sinkOhms) * (lab.after ? lab.sink : 1.0f) - r440,"),
    ("v1 += rise1 * push - fall1 * (v1 + below); return e;",
     "const Vec in1 = rise1 * push * (lab.after ? lab.push : 1.0f), off1 = fall1 * (v1 + below) * (lab.after ? lab.r435 : 1.0f); v1 += in1 - off1;\n"
     "        for (int b = 0; b < 4; ++b) { lab.sum[0][b] += in1[b]; lab.sum[1][b] += off1[b]; lab.sum[2][b] += both[b] > float (slope) ? 1 : 0; } return e;"),
    ("l = plus (d > 0.0f ? d * float (1 / upSlope) + upStart : d * float (-1 / slope) - downStart);",
     "l = plus (d > 0.0f ? d * float (1 / upSlope) + upStart : d * float (-1 / slope) - (lab.after ? downStart + lab.downAdd * float (1 / slope) : downStart));"),
    ("v2 += d > 0.0f ? slow2 * d + up2 * series (l) : -perC406 * release (-d, float (mostAmps) * l); emitter = first (rect);",
     """const Vec dio = float (mostAmps) * l; Vec give = release (-d, dio); if (lab.solver) for (int b = 0; b < 4; ++b) if (! (d[b] > 0)) give[b] = float (solve (b, emitter[b], v2[b]));
        const Vec change = d > 0.0f ? slow2 * d * (lab.after ? lab.r440 : 1.0f) + up2 * series (l) : -perC406 * give;
        for (int b = 0; b < 4; ++b)
        {
            const double via = -d[b] / 47e3 * double (perC406[b]) * (lab.after ? double (lab.r440) : 1.0);
            lab.sum[3][b] += d[b] > 0 ? 0 : std::min (via, double (-change[b])); lab.sum[4][b] += d[b] > 0 ? 0 : std::max (0.0, double (-change[b]) - via); lab.sum[5][b] += d[b] > 0 ? double (change[b]) : 0;
            lab.sum[6][b] += double (drive[b]) * double (drive[b]); lab.sum[7][b] += double (sense[b] * y[b]) * double (sense[b] * y[b]); lab.sum[8][b] += double (sense[b] * hears[b] * in[b]) * double (sense[b] * hears[b] * in[b]); lab.sum[9][b] += double (rect[b]);
            lab.now[0][b] = v1[b]; lab.now[1][b] = v2[b]; lab.now[2][b] = used[b]; lab.now[3][b] = emitter[b]; lab.now[4][b] = cell[b]; lab.now[5][b] = flat[b]; lab.now[6][b] = w2[b];
            lab.now[7][b] = (std::max (double (emitter[b]), double (v2[b] - down[b])) + double (idle)) / sinkOhms; lab.now[8][b] = d[b];
        }
        v2 += change; emitter = first (rect);
        if (lab.mode == 1) // the same way out a second time, with its own memory; nothing above has seen it
        {
            const Vec wideF = weight * out * factor (used), halfF = (wideF - rolledF) * rollG, lpF = rolledF + halfF; rolledF = lpF + halfF;
            const Vec rawF { wideF[0], lpF[1], lpF[2], lpF[3] }, rF = rawF * unclip, r2F = rF * rF, r4F = r2F * r2F, bigF = 1.0f + r4F * r4F; return rawF / root (root (root (bigF)));
        }"""),
)
CAPI = '''// SPDX-FileCopyrightText: 2026 Holtackers
// SPDX-License-Identifier: AGPL-3.0-only
#include "Encoder.h"
#include <cstring>
using eburklangair::air::Params; using eburklangair::air::Encoder;
static Params params (const double* q) { Params p; static_assert (sizeof (p) == 34 * sizeof (double)); std::memcpy (&p, q, sizeof (p)); return p; }
// o: mode, solver, push, r435, r440, downAdd, sink. use: 4 bands and the main path. after: one byte per step samples, or null. log: 76 numbers every step samples, or null.
extern "C" void lab_run (const double* q, const double* o, const float* table, const double* use, double fs, const double* x, const unsigned char* after, double* y, double* log, long n, long step)
{
    Encoder e; e.prepare (fs, params (q)); auto& l = e.lab; l = {}; l.mode = int (o[0]); l.solver = int (o[1]); l.push = float (o[2]); l.r435 = float (o[3]); l.r440 = float (o[4]); l.downAdd = float (o[5]); l.sink = float (o[6]); l.table = table;
    for (long i = 0; i < n; ++i)
    {
        if (i % step == 0) { l.after = after && after[i / step]; if (log) { std::memcpy (log, l.now, sizeof (l.now)); std::memcpy (log + 36, l.sum, sizeof (l.sum)); log += 76; } }
        y[i] = e.process (x[i], { use[0], use[1], use[2], use[3] }, {}, use[4]);
    }
}
// Current out of C406, amperes, over a grid of v (its voltage) at emitter voltage e: released, exact, exact with Q409's voltage.
extern "C" void lab_give (const double* q, int band, double e, const double* v, double* out, long n)
{
    Encoder c; c.prepare (176400, params (q)); using V = Encoder::Vec;
    for (long i = 0; i < n; ++i)
    {
        c.v2 = V { float (v[i]), float (v[i]), float (v[i]), float (v[i]) }; c.emitter = V { float (e), float (e), float (e), float (e) }; const V s = c.v2 - c.emitter; c.lab = {};
        out[3 * i] = double (c.release (s, 1e-3f * Encoder::plus (s * float (1 / 0.049) - c.downStart))[band]); c.lab.solver = 1; out[3 * i + 1] = c.solve (band, e, v[i]); c.lab.solver = 2; out[3 * i + 2] = c.solve (band, e, v[i]);
    }
}
'''
def build(folder):
    folder = pathlib.Path(folder); folder.mkdir(parents=True, exist_ok=True); t = (ROOT / "Source/dsp/Encoder.h").read_text()
    for a, b in EDITS:
        if t.count(a) != 1: raise SystemExit(f"{t.count(a)} places instead of one: {a[:70]}")
        t = t.replace(a, b)
    (folder / "Encoder.h").write_text(t); (folder / "lab.cpp").write_text(CAPI)
    # Without merging products and sums into one rounding step: the compiler does that differently once probes are added. libplain is the released code, unchanged, built the same way.
    for source, name in ((folder / "lab.cpp", "liblab.dylib"), (ROOT / "tools/fit/capi.cpp", "libplain.dylib")):
        subprocess.run(["c++", "-std=c++20", "-O3", "-ffp-contract=off", "-shared", "-fPIC", str(source), "-o", str(folder / name)], check=True)
if __name__ == "__main__": build(sys.argv[1]); print("built")
