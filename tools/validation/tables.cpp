// SPDX-FileCopyrightText: 2026 Holtackers
// SPDX-License-Identifier: AGPL-3.0-only
// Prints the calculated tables of docs/MEASUREMENTS.md and the guide: lift per mode, channels, Mid/Side, auto gain, turn of a 40 Hz sine. 362 model, 48 kHz, 5 s.
//   clang++ -std=c++20 -O2 -ISource tools/validation/tables.cpp -o build/tables && build/tables
#include "dsp/Engine.h"
#include <complex>
#include <cstdio>
#include <random>
#include <vector>
using namespace eburklangair::air;
using Sound = std::vector<float>;
static constexpr double fs = 48000, pi = 3.14159265358979323846;
static double db (double g) { return 20 * std::log10 (g); }
static Sound sine (double hz, double dbfs, int n = 96000) { Sound x (static_cast<size_t> (n)); for (int i = 0; i < n; ++i) x[size_t (i)] = float (std::pow (10, dbfs / 20) * std::sin (2 * pi * hz * i / fs)); return x; }
static double level (const Sound& x, double hz) // of the sine of that frequency, last half, dB peak
{
    const int a = int (x.size()) / 2, b = int (x.size()); double s = 0, c = 0;
    for (int i = a; i < b; ++i) { const double w = 0.5 - 0.5 * std::cos (2 * pi * (i - a + 0.5) / (b - a)), v = w * double (x[size_t (i)]); s += v * std::sin (2 * pi * hz * i / fs); c += v * std::cos (2 * pi * hz * i / fs); }
    return db (std::hypot (s, c) * 4 / (b - a));
}
static void play (const Engine::Controls& c, Sound& l, Sound* r = nullptr) { Engine e; e.set (c); e.prepare (fs); float* io[] { l.data(), r ? r->data() : nullptr }; e.process (io, r ? 2 : 1, int (l.size())); }
static constexpr const char* names[] { "Full", "Air", "Air Smooth", "Presence", "Silk" };
int main()
{
    for (const int model : { 0, 1 }) for (const double dbfs : { -50.0, -25.0 }) for (int m = 1; m < 5; ++m)
    {
        std::printf ("%s %3g %-10s", model ? "363" : "362", dbfs, names[m]); double lowest = 99;
        for (const double hz : { 600., 1300., 2000., 3000., 5000., 8000., 12000., 16000. }) { auto x = sine (hz, dbfs); play ({ .mode = Engine::Mode (m), .model = model }, x); std::printf (" %6.1f", level (x, hz) - dbfs); }
        for (double hz = 60; hz < 16001; hz *= 1.12) { auto x = sine (hz, dbfs, 48000); play ({ .mode = Engine::Mode (m), .model = model }, x); lowest = std::min (lowest, level (x, hz) - dbfs); }
        std::printf ("   lowest %.1f\n", lowest);
    }
    std::puts ("\nHow far apart two channels come out, 5 kHz, the louder at -20 dBFS, 6 / 12 / 20 dB apart");
    for (const auto& [mode, channels, name] : { std::tuple (0, 1, "Full, Dual Mono"), std::tuple (1, 1, "Air, Dual Mono"), std::tuple (0, 0, "Full, Stereo") })
    {
        std::printf ("%-16s", name); for (const double d : { 6., 12., 20. }) { auto l = sine (5000, -20), r = sine (5000, -20 - d); play ({ .mode = Engine::Mode (mode), .channels = Engine::Channels (channels) }, l, &r); std::printf (" %6.1f", level (l, 5000) - level (r, 5000)); } std::puts ("");
    }
    std::puts ("\nMid/Side, 8 kHz, middle -20 dBFS, side 12 dB lower: middle, then side at 100 / 50 / 25 / 0%");
    for (const int mode : { 0, 1, 4 }) { std::printf ("%-5s", names[mode]); for (const double side : { 1., .5, .25, 0. })
    {
        const auto m = sine (8000, -20), s = sine (8000, -32); auto l = m, r = m; for (size_t i = 0; i < m.size(); ++i) { l[i] = m[i] + s[i]; r[i] = m[i] - s[i]; }
        play ({ .mode = Engine::Mode (mode), .channels = Engine::Channels::midSide, .side = side }, l, &r); auto a = l, b = l; for (size_t i = 0; i < l.size(); ++i) { a[i] = (l[i] + r[i]) / 2; b[i] = (l[i] - r[i]) / 2; }
        if (side == 1.) std::printf (" %5.1f |", level (a, 8000) + 20); std::printf (" %5.1f", level (b, 8000) + 32);
    } std::puts (""); }
    std::puts ("\nPink noise, how much louder: weighted, plain");
    for (const double dbfs : { -40., -20. }) for (int m = 0; m < 5; ++m)
    {
        std::mt19937 random (1); std::normal_distribution<double> white; Sound x (480000); double b[3] {}, power = 0;
        for (auto& v : x) { const double w = white (random); b[0] = 0.99765 * b[0] + w * 0.0990460; b[1] = 0.96300 * b[1] + w * 0.2965164; b[2] = 0.57000 * b[2] + w * 1.0526913; v = float (b[0] + b[1] + b[2] + w * 0.1848); power += double (v) * double (v); }
        const double g = std::pow (10, dbfs / 20) / std::sqrt (power / double (x.size())); for (auto& v : x) v = float (g * double (v));
        auto y = x; play ({ .mode = Engine::Mode (m) }, y); Weighting p, q; p.prepare (fs); q.prepare (fs); double s[4] {};
        for (size_t i = 0; i < x.size(); ++i) { const double u = double (x[i]), v = double (y[i]), a = p.process (u), c = q.process (v); if (i > 48000) { s[0] += a * a; s[1] += c * c; s[2] += u * u; s[3] += v * v; } }
        std::printf ("%3g %-10s %5.1f %5.1f\n", dbfs, names[m], db (s[1] / s[0]) / 2, db (s[3] / s[2]) / 2);
    }
    std::puts ("\n40 Hz sine, degrees ahead at -53 / -40 / -27 / -15 dBFS RMS");
    for (const auto& [p, name] : { std::pair (fitted362, "362"), std::pair (fitted363, "363") })
    {
        std::printf ("%s", name); for (const double dbfs : { -53., -40., -27., -15. })
        { Encoder e; e.prepare (176400, p); double c = 0, s = 0; for (int i = 0; i < 176400 * 3; ++i) { const double w = 2 * pi * 40 * i / 176400, y = e.process (std::pow (10, dbfs / 20) * std::sqrt (2.0) * std::sin (w), { 1, 1, 1, 1 }); if (i >= 352800) { c += y * std::cos (w); s += y * std::sin (w); } } std::printf (" %5.1f", std::atan2 (c, s) * 180 / pi); }
        std::puts ("");
    }
}
