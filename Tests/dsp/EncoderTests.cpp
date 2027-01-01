// SPDX-FileCopyrightText: 2026 Holtackers
// SPDX-License-Identifier: AGPL-3.0-only
// Expected values come from the hardware recordings, the schematic or theory, never from running the model.
#include "dsp/FittedConstants.h"
#include <catch2/catch_test_macros.hpp>
#include <catch2/generators/catch_generators.hpp>
#include <catch2/matchers/catch_matchers_floating_point.hpp>
#include <complex>
#include <random>

using namespace eburklangair::air;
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

TEST_CASE ("The gain holds and recovers after a burst as in the recordings", "[hardware]")
{
    // 5 kHz, 100 ms at -12 dBFS between -42 dBFS. Relative to the converters, 1 ms window. s362 and s363: channel 2.
    struct Row { double ms, g362, g363, s362, s363; };
    const auto r = GENERATE (Row { 5, 0.3, 0.2, 0.3, 0.3 }, Row { 15, 0.2, 0.2, 0.2, 0.2 }, Row { 20, 0.3, 2.8, 0.4, 1.8 }, Row { 30, 3.9, 6.8, 5.4, 6.2 }, Row { 50, 8.2, 8.6, 8.2, 8.2 });
    const double fs = 176400;
    const auto gain = [&] (const Params& p)
    {
        Encoder e; e.prepare (fs, p); double in = 0, out = 0; const int on = int (0.5 * fs), off = int (0.6 * fs), mid = off + int (r.ms * fs / 1000), half = int (0.0005 * fs);
        for (int i = 0; i < mid + half; ++i)
        {
            const double x = std::pow (10.0, (i >= on && i < off ? -12 : -42) / 20.0) * std::sin (2 * 3.141592653589793 * 5000 * i / fs), y = e.process (x, all);
            if (i >= mid - half) { in += x * x; out += y * y; }
        }
        return 10 * std::log10 (out / in);
    };
    CAPTURE (r.ms);
    CHECK_THAT (gain (fitted362), WithinAbs (r.g362, 0.6));
    CHECK_THAT (gain (fitted363), WithinAbs (r.g363, 0.6));
    CHECK_THAT (gain (second362), WithinAbs (r.s362, 0.6));
    CHECK_THAT (gain (second363), WithinAbs (r.s363, 0.6));
}

TEST_CASE ("The gain is held down just after a burst, as in the recordings", "[hardware]")
{
    // 362, channel 1, 100 ms at -12 dBFS between -42 dBFS. Before the detector heard the band's input (R426), the gain came back 0.3 to 0.5 dB too early here.
    struct Row { double hz, ms, gain; };
    const auto r = GENERATE (Row { 5000, 18, 0.22 }, Row { 5000, 22, 0.60 }, Row { 18000, 18, 1.75 }, Row { 18000, 22, 2.80 });
    const double fs = 176400; Encoder e; e.prepare (fs, fitted362); double in = 0, out = 0; const int on = int (0.5 * fs), off = int (0.6 * fs), mid = off + int (r.ms * fs / 1000), half = int (0.0005 * fs);
    for (int i = 0; i < mid + half; ++i)
    {
        const double x = std::pow (10.0, (i >= on && i < off ? -12 : -42) / 20.0) * std::sin (2 * 3.141592653589793 * r.hz * i / fs), y = e.process (x, all);
        if (i >= mid - half) { in += x * x; out += y * y; }
    }
    CAPTURE (r.hz, r.ms); CHECK_THAT (10 * std::log10 (out / in), WithinAbs (r.gain, 0.2));
}

TEST_CASE ("The low bands come back as slowly as in the recordings", "[hardware]")
{
    // 362, channel 1, 500 Hz, 100 ms at -12 dBFS between -42 dBFS, 4 ms window. Q409 limits how fast C406 discharges. Without that, up to 0.0.7, the gain was 0.5 dB
    // too high 60 ms after the burst. The same numbers made it up to 0.7 dB too low after falls in noise, where the capacitor is charged less.
    const double fs = 176400, turn = 2 * 3.141592653589793 * 500 / fs; Encoder e; e.prepare (fs, fitted362); std::complex<double> in, out; const int on = int (0.5 * fs), off = int (0.6 * fs), mid = off + int (0.060 * fs), half = int (0.002 * fs);
    for (int i = 0; i < mid + half; ++i)
    {
        const double x = std::pow (10.0, (i >= on && i < off ? -12 : -42) / 20.0) * std::sin (turn * i), y = e.process (x, all);
        if (i >= mid - half) { const auto w = std::polar (1 + std::cos (3.141592653589793 * (i - mid) / half), -turn * i); in += w * x; out += w * y; } // the 500 Hz alone
    }
    CHECK_THAT (20 * std::log10 (std::abs (out) / std::abs (in)), WithinAbs (1.31, 0.35));
}

TEST_CASE ("After a jump to a medium level the gain comes down as slowly as in the recordings", "[hardware]")
{
    // Noise from -54 to -30 dBFS, the gain 1 to 4 ms after the jump, 170 Hz to 18 kHz. The training recordings' noise has other spectra, so the hardware's
    // gain is carried over: what the model gets here, corrected by its error on 10 (362) and 16 (363) such jumps in them. Up to 0.0.6 the diodes of the
    // control circuit were switches, and the gain was 1.8 and 2.1 dB lower.
    const auto [p, expected] = GENERATE (std::pair (fitted362, 8.4), std::pair (fitted363, 7.9));
    const double fs = 176400; Encoder e; e.prepare (fs, p); std::mt19937 random (1); std::normal_distribution<double> normal; double in = 0, out = 0, held = 0;
    struct Band { double a = 0, b = 0; double operator() (double x) { a += 0.47 * (x - a); b += 0.006 * (a - b); return a - b; } } before, after; // 18 kHz and 170 Hz
    for (int jump = 0; jump < 40; ++jump)
        for (int i = 0; i < 17640; ++i)
        {
            if (i % 4 == 0) held = normal (random);
            const double x = std::pow (10.0, (i < 8820 ? -54 : -30) / 20.0) * held, a = before (x), b = after (e.process (x, all));
            if (jump > 0 && i >= 8820 + 176 && i < 8820 + 706) { in += a * a; out += b * b; }
        }
    CHECK_THAT (10 * std::log10 (out / in), WithinAbs (expected, 0.7));
}

TEST_CASE ("Silence in gives exact silence out")
{
    Encoder e; e.prepare (96000, fitted362);
    for (int i = 0; i < 1000; ++i) REQUIRE (e.process (0.0, all) == 0.0);
}

TEST_CASE ("Third harmonic is close to the recordings")
{
    struct Row { double hz, dbfs, h362, h363; }; // mean of both channels
    const auto r = GENERATE (Row { 500, -30, -68, -61.5 }, Row { 500, -22, -75.5, -68.5 }, Row { 500, -14, -86.5, -80.5 },
                             Row { 5000, -30, -62.5, -55.5 }, Row { 5000, -22, -69.5, -61.5 }, Row { 5000, -14, -81.5, -75.5 });
    for (const auto& [p, expected] : { std::pair (fitted362, r.h362), std::pair (fitted363, r.h363) })
    {
        Encoder e; e.prepare (176400, p); double c[2] {}, s[2] {}; const double w = 2 * 3.141592653589793 * r.hz / 176400;
        for (int i = 0; i < 88200 + 35280; ++i) // the last 0.2 s: whole cycles
        {
            const double y = e.process (std::pow (10.0, r.dbfs / 20) * std::sin (w * i), all);
            if (i >= 88200) for (int k = 0; k < 2; ++k) { c[k] += y * std::cos ((2 * k + 1) * w * i); s[k] += y * std::sin ((2 * k + 1) * w * i); }
        }
        CAPTURE (r.hz, r.dbfs); CHECK_THAT (20 * std::log10 (std::hypot (c[1], s[1]) / std::hypot (c[0], s[0])), WithinAbs (expected, 3.5));
    }
}

TEST_CASE ("Phase at 40 Hz turns with the level as in the recordings", "[hardware]")
{
    struct Row { double dbfs, p362, p363; }; // dBFS RMS, degrees, mean of both channels, converters taken out
    const auto r = GENERATE (Row { -53, 20.3, 28.8 }, Row { -40, 25.0, 34.0 }, Row { -27, 20.1, 30.5 }, Row { -15, 16.4, 27.1 });
    for (const auto& [p, expected] : { std::pair (fitted362, r.p362), std::pair (fitted363, r.p363) })
    {
        Encoder e; e.prepare (176400, p); double c = 0, s = 0; const double w = 2 * 3.141592653589793 * 40 / 176400;
        for (int i = 0; i < 176400 * 3; ++i) { const double y = e.process (std::pow (10.0, r.dbfs / 20) * 1.41421356 * std::sin (w * i), all); if (i >= 176400 * 2) { c += y * std::cos (w * i); s += y * std::sin (w * i); } }
        CAPTURE (r.dbfs); CHECK_THAT (std::atan2 (c, s) * 180 / 3.141592653589793, WithinAbs (expected, 1.7)); // the model without a coupling of the band signals was up to 5 degrees off
    }
}

TEST_CASE ("Without band signals the main path stays linear")
{
    // Expected from the parts that are left: the gain and the input's first-order roll-off.
    const double hz = GENERATE (1000.0, 10000.0), roll = -10 * std::log10 (1 + std::pow (hz / fitted363.top, 2));
    const double quiet = gainDb (fitted363, hz, -60, none), loud = gainDb (fitted363, hz, 0, none);
    CHECK_THAT (loud, WithinAbs (quiet, 1e-6));
    CHECK_THAT (loud, WithinAbs (20 * std::log10 (fitted363.mainGain) + roll, 0.1)); // at 176.4 kHz the filter is up to 0.1 dB off the analogue one
}

TEST_CASE ("Air configuration leaves the low end alone and lifts quiet highs")
{
    const double main = 20 * std::log10 (fitted362.mainGain);
    CHECK_THAT (gainDb (fitted362, 100, -50, air), WithinAbs (main, 0.1));
    CHECK (gainDb (fitted362, 12000, -50, air) > 10);
    CHECK (gainDb (fitted362, 12000, -50, air) > gainDb (fitted362, 12000, -15, air) + 6);
}

TEST_CASE ("Gain doesn't depend on the sample rate, from 176.4 kHz up")
{
    const double fs = GENERATE (192000.0, 352800.0, 384000.0), hz = GENERATE (500.0, 5000.0);
    CHECK_THAT (gainDb (fitted362, hz, -30, all, fs), WithinAbs (gainDb (fitted362, hz, -30, all, 176400), 0.1));
}

TEST_CASE ("Extreme input stays finite and recovers")
{
    Encoder e; e.prepare (88200, fitted363);
    for (int i = 0; i < 20000; ++i) REQUIRE (std::isfinite (e.process (i % 7 < 3 ? 1000.0 : -1000.0, all)));
    for (int i = 0; i < 88200 * 3; ++i) e.process (0.0, all);
    for (int b = 0; b < 4; ++b) CHECK (e.control (b) < 0.05);
}
