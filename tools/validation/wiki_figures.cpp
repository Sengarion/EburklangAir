// SPDX-FileCopyrightText: 2026 Holtackers
// SPDX-License-Identifier: AGPL-3.0-only
// Runs the plugin's engine for the figures of docs/wiki and prints what wiki_figures.py draws: lift with sines, and gain during a burst.
#include "../../Source/dsp/Engine.h"
#include <cstdio>
#include <vector>
using eburklangair::air::Engine;
static constexpr double fs = 48000, pi = 3.14159265358979323846;
static double db (double g) { return 20 * std::log10 (g); }
// The level of the sine of that frequency from sample a to b
static double level (const std::vector<float>& x, double hz, int a, int b)
{
    double s = 0, c = 0; for (int i = a; i < b; ++i) { const double w = 0.5 - 0.5 * std::cos (2 * pi * (i - a + 0.5) / (b - a)), p = 2 * pi * hz * i / fs; s += w * double (x[size_t (i)]) * std::sin (p); c += w * double (x[size_t (i)]) * std::cos (p); }
    return std::hypot (s, c) * 4 / (b - a);
}
static std::vector<float> play (const Engine::Controls& c, double hz, int n, auto&& peak)
{
    Engine e; e.prepare (fs); e.set (c); std::vector<float> x (size_t (n + e.latency())); for (int i = 0; i < int (x.size()); ++i) x[size_t (i)] = float (peak (i) * std::sin (2 * pi * hz * i / fs));
    float* io[] { x.data() }; e.process (io, 1, int (x.size())); x.erase (x.begin(), x.begin() + e.latency()); return x;
}
static double settled (Engine::Controls c, double hz, double dbfs)
{
    const double a = std::pow (10, dbfs / 20); const int n = int (0.8 * fs); return db (level (play (c, hz, n, [&] (int) { return a; }), hz, n / 2, n) / a);
}
int main()
{
    for (int mode = 0; mode < 5; ++mode) for (double dbfs : { -50.0, -35.0, -20.0 }) for (int i = 0; i <= 60; ++i)
        { const double hz = 40 * std::pow (18000.0 / 40, i / 60.0); std::printf ("mode %d %g %g %.3f\n", mode, dbfs, hz, settled ({ .mode = Engine::Mode (mode) }, hz, dbfs)); }
    for (double calibration : { -12.0, 0.0, 12.0 }) for (double dbfs = -60; dbfs <= 0; dbfs += 1.5)
        std::printf ("level %g %g %.3f\n", calibration, dbfs, settled ({ .calibration = std::pow (10, calibration / 20) }, 5000, dbfs));
    for (int model = 0; model < 2; ++model) // 100 ms at -20 dBFS between sounds at -50 dBFS
    {
        const int from = int (0.5 * fs), to = int (0.6 * fs), n = int (0.85 * fs), half = 48; const auto peak = [&] (int i) { return std::pow (10, (i >= from && i < to ? -20 : -50) / 20.0); };
        const auto y = play ({ .model = model }, 5000, n, peak);
        for (int i = from - 960; i < n - half; i += 24) if (std::abs (i - from) >= half && std::abs (i - to) >= half) std::printf ("burst %d %.2f %.3f\n", model, (i - from) / fs * 1000, db (level (y, 5000, i - half, i + half) / peak (i)));
    }
}
