// SPDX-FileCopyrightText: 2026 Holtackers
// SPDX-License-Identifier: AGPL-3.0-only
#include "dsp/FittedConstants.h"
#include "dsp/Oversampler.h"
#include <catch2/catch_test_macros.hpp>
#include <catch2/generators/catch_generators.hpp>
#include <catch2/matchers/catch_matchers_floating_point.hpp>
#include <algorithm>
#include <complex>

using namespace eburklangair::air;
using Catch::Matchers::WithinAbs;
namespace
{
template <typename Work> void through (Oversampler& o, const float* in, float* out, int count, int factor, Work&& work)
{
    float* s = o.up (in, count); work (s, factor * count); o.down (out, count);
}
constexpr double pi = 3.141592653589793;
double level (const std::vector<float>& x, size_t from, double cycles) // amplitude of a sine, cycles per sample, Hann window
{
    std::complex<double> sum = 0; double total = 0; const size_t n = x.size() - from;
    for (size_t i = 0; i < n; ++i) { const double w = 1 - std::cos (2 * pi * double (i) / double (n)); sum += w * double (x[from + i]) * std::polar (1.0, -2 * pi * cycles * double (i)); total += w; }
    return 20 * std::log10 (2 * std::abs (sum) / total + 1e-12);
}
}

TEST_CASE ("Oversampling alone is flat to 20 kHz and delays by the latency it reports")
{
    const double fs = GENERATE (44100.0, 48000.0, 88200.0, 96000.0, 192000.0), hz = GENERATE (100.0, 10000.0, 20000.0);
    Oversampler o; o.prepare (Oversampler::factorFor (fs), 512); CHECK (fs * Oversampler::factorFor (fs) >= 176400);
    std::vector<float> x (8192), y (8192);
    for (size_t i = 0; i < x.size(); ++i) x[i] = float (0.5 * std::sin (2 * pi * hz * double (i) / fs));
    for (size_t i = 0; i < x.size(); i += 512) { o.up (&x[i], 512); o.down (&y[i], 512); }
    double worst = 0; const size_t d = size_t (o.latency());
    for (size_t i = 1024; i < x.size(); ++i) worst = std::max (worst, double (std::abs (y[i] - x[i - d])));
    CAPTURE (fs, hz); CHECK (worst < 0.5 * 0.0012); // 0.01 dB
}

TEST_CASE ("Sound above half the sample rate is kept out")
{
    // A sine is put straight into the oversampled signal. It would fold to 44100 - 24500 = 19600 Hz, or from the second stage to 15 kHz.
    struct Row { double hz, folded; }; const auto r = GENERATE (Row { 24500, 19600 }, Row { 30000, 14100 }, Row { 73200, 15000 });
    Oversampler o; o.prepare (4, 512); std::vector<float> x (8192), y (8192); size_t at = 0;
    for (size_t i = 0; i < x.size(); i += 512)
        through (o, &x[i], &y[i], 512, 4, [&] (float* s, int n) { for (int k = 0; k < n; ++k) s[k] = float (std::sin (2 * pi * r.hz * double (at++) / 176400)); });
    CAPTURE (r.hz); CHECK (level (y, 1024, r.folded / 44100) < -85);
}

TEST_CASE ("Block size doesn't change a single bit")
{
    const int block = GENERATE (1, 7, 64, 333);
    std::vector<float> x (3000), a (3000), b (3000); for (size_t i = 0; i < x.size(); ++i) x[i] = float (0.3 * std::sin (0.7 * double (i)) + 0.2 * std::sin (1.9 * double (i)));
    const auto run = [&] (std::vector<float>& y, int size)
    {
        Oversampler o; o.prepare (4, 3000); Encoder e; e.prepare (176400, fitted362);
        for (int i = 0; i < 3000; i += size)
            through (o, &x[size_t (i)], &y[size_t (i)], std::min (size, 3000 - i), 4, [&] (float* s, int n) { for (int k = 0; k < n; ++k) s[k] = float (e.process (double (s[k]), { 1, 1, 1, 1 })); });
    };
    run (a, 3000); run (b, block); CAPTURE (block); CHECK (std::equal (a.begin(), a.end(), b.begin()));
}

TEST_CASE ("Little of what the encoder adds folds back")
{
    // 10 010 Hz: 3719 cycles in 16384 samples, so everything true below 20 kHz lies on that line. Limit: 80 dB below it.
    const double dbfs = GENERATE (-30.0, -12.0); const size_t n = 16384; const double f = 3719.0 / double (n);
    Oversampler o; o.prepare (4, 1024); Encoder e; e.prepare (176400, fitted363); std::vector<float> x (4 * n), y (4 * n);
    for (size_t i = 0; i < x.size(); ++i) x[i] = float (std::pow (10.0, dbfs / 20) * std::sin (2 * pi * f * double (i)));
    for (size_t i = 0; i < x.size(); i += 1024) through (o, &x[i], &y[i], 1024, 4, [&] (float* s, int m) { for (int k = 0; k < m; ++k) s[k] = float (e.process (double (s[k]), { 1, 1, 1, 1 })); });
    const double own = level (y, 3 * n, f);
    for (const int harmonic : { 3, 5, 7 }) { double folded = harmonic * f; folded -= std::floor (folded); folded = std::min (folded, 1 - folded); CAPTURE (dbfs, harmonic, folded); CHECK (level (y, 3 * n, folded) - own < -80); }
}
