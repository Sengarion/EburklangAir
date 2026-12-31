// SPDX-FileCopyrightText: 2026 Holtackers
// SPDX-License-Identifier: AGPL-3.0-only
// Expected values come from the hardware recordings, the schematic or theory, never from running the model.
#include "dsp/FittedConstants.h"
#include <catch2/catch_test_macros.hpp>
#include <catch2/generators/catch_generators.hpp>
#include <catch2/matchers/catch_matchers_floating_point.hpp>

using namespace lustre::air;
using Catch::Matchers::WithinAbs;
namespace
{
using Use = std::array<double, 4>;
constexpr Use all { 1, 1, 1, 1 }, air { 0, 0, 1, 1 }, none { 0, 0, 0, 0 };

// Settled gain in dB for a sine, from the RMS of the last 0.1 s of 0.6 s.
double gainDb (const Params& p, double hz, double dbfs, const Use& use, double fs = 176400)
{
    Encoder e; e.prepare (fs, p);
    const double a = std::pow (10.0, dbfs / 20); double in = 0, out = 0; const int n = int (0.6 * fs);
    for (int i = 0; i < n; ++i)
    {
        const double x = a * std::sin (2 * 3.141592653589793 * hz * i / fs), y = e.process (x, use);
        if (i >= n - int (0.1 * fs)) { in += x * x; out += y * y; }
    }
    return 10 * std::log10 (out / in);
}
}

TEST_CASE ("Settled gain matches the recordings", "[hardware]")
{
    struct Row { double hz, dbfs, g362, g363; }; // channel 1, relative to the converters
    const auto r = GENERATE (Row { 40, -53, 10.20, 10.22 }, Row { 40, -28, 4.29, 4.40 }, Row { 500, -53, 10.10, 9.97 }, Row { 500, -28, 3.07, 3.18 },
                             Row { 5000, -53, 10.16, 9.78 }, Row { 5000, -28, 3.33, 3.21 }, Row { 18000, -53, 15.13, 15.20 }, Row { 18000, -28, 6.69, 6.66 });
    CAPTURE (r.hz, r.dbfs);
    CHECK_THAT (gainDb (fitted362, r.hz, r.dbfs, all), WithinAbs (r.g362, 0.6));
    CHECK_THAT (gainDb (fitted363, r.hz, r.dbfs, all), WithinAbs (r.g363, 0.6));
}

TEST_CASE ("Silence in gives exact silence out")
{
    Encoder e; e.prepare (96000, fitted362);
    for (int i = 0; i < 1000; ++i) REQUIRE (e.process (0.0, all) == 0.0);
}

TEST_CASE ("Without band signals only the main path is left")
{
    Encoder e; e.prepare (96000, fitted363);
    for (int i = 0; i < 1000; ++i) { const double x = 0.3 * std::sin (0.1 * i); REQUIRE (e.process (x, none) == fitted363.mainGain * x); }
}

TEST_CASE ("Air configuration leaves the low end alone and lifts quiet highs")
{
    const double main = 20 * std::log10 (fitted362.mainGain);
    CHECK_THAT (gainDb (fitted362, 100, -50, air), WithinAbs (main, 0.1));
    CHECK (gainDb (fitted362, 12000, -50, air) > 10);
    CHECK (gainDb (fitted362, 12000, -50, air) > gainDb (fitted362, 12000, -15, air) + 6);
}

TEST_CASE ("Gain doesn't depend on the sample rate")
{
    const double fs = GENERATE (88200.0, 96000.0, 192000.0, 352800.0, 384000.0), hz = GENERATE (500.0, 5000.0);
    CHECK_THAT (gainDb (fitted362, hz, -30, all, fs), WithinAbs (gainDb (fitted362, hz, -30, all, 176400), 0.1));
}

TEST_CASE ("Extreme input stays finite and recovers")
{
    Encoder e; e.prepare (88200, fitted363);
    for (int i = 0; i < 20000; ++i) REQUIRE (std::isfinite (e.process (i % 7 < 3 ? 1000.0 : -1000.0, all)));
    for (int i = 0; i < 88200 * 3; ++i) e.process (0.0, all);
    for (size_t b = 0; b < 4; ++b) CHECK (e.control (b) < 0.05);
}
