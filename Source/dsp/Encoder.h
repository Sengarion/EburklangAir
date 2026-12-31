// SPDX-FileCopyrightText: 2026 Holtackers
// SPDX-License-Identifier: AGPL-3.0-only
#pragma once
#include <algorithm>
#include <array>
#include <cmath>

// Four-band dual-path encoder: an untouched main path plus four compressed band signals.
// Filters and band construction come from the CAT 22 schematic; everything in Params is fitted.
// One mono channel, no framework, no allocation. Run it oversampled: the detector and clipper are nonlinear.
namespace lustre::air
{
struct Params
{
    double mainGain = 1.0;
    std::array<double, 4> weight { 2.2, 2.2, 2.8, 2.6 };   // low-level gain of each band signal
    std::array<double, 4> sense { 60, 60, 60, 60 };        // detector gain; its threshold is 1
    double fet = 1.0, pinch = 0.3;                         // gain cell: steepness, control level where it starts
    double clip = 0.12;                                    // level of the clipper in each band
    std::array<double, 2> release1 { 0.03, 0.03 };         // first smoother, bands 1-2 and 3-4, seconds
    std::array<double, 2> smooth2 { 0.10, 0.05 };          // second smoother
    double attack1 = 0.001;
    double upStart = 0.5, upGain = 20, downStart = 0.5, downGain = 5; // diodes across the second smoother
};

struct Svf // trapezoidal state-variable filter
{
    double g = 0, k = 1, a = 1, s1 = 0, s2 = 0;
    void set (double hz, double q, double fs) noexcept
    {
        g = std::tan (3.141592653589793 * std::min (hz, 0.45 * fs) / fs); k = 1 / q; a = 1 / (1 + g * (g + k));
    }
    struct Out { double lp, hp; };
    Out process (double x) noexcept
    {
        const double hp = (x - (g + k) * s1 - s2) * a, bp = g * hp + s1, lp = g * bp + s2;
        s1 = g * hp + bp; s2 = g * bp + lp;
        return { lp, hp };
    }
};

class Encoder
{
public:
    void prepare (double fs, const Params& params) noexcept
    {
        p = params; dt = 1 / fs;
        low.set (80.8, 0.729, fs);    // R180 301k, R181 274k, C180 10n, C181 4n7
        high3.set (2977, 0.700, fs);  // R380 11k, R382 5k62, C380 = C381 = 6n8
        high4.set (9582, 0.795, fs);  // R480 12k, R482 4k75, C480 = C481 = 2n2
        reset();
    }
    void reset() noexcept { low.s1 = low.s2 = high3.s1 = high3.s2 = high4.s1 = high4.s2 = 0; v1 = {}; v2 = {}; }

    // use: how much of each band signal is added (1 = as the hardware)
    double process (double x, const std::array<double, 4>& use) noexcept
    {
        const double b1 = low.process (x).lp, b3 = high3.process (x).hp, b4 = high4.process (x).hp;
        const std::array<double, 4> in { b1, x - 1.0327 * (b1 + b3), b3, b4 }; // R280 / R282 / 2
        double sum = x;
        for (size_t b = 0; b < 4; ++b) sum += use[b] * compress (b, in[b]);
        return p.mainGain * sum;
    }
    double control (size_t band) const noexcept { return v2[band]; }

private:
    static double part (double rate) noexcept { return rate / (1 + rate); } // implicit step, stable at any rate

    double compress (size_t b, double x) noexcept
    {
        const double over = v2[b] - p.pinch, w = p.fet * 0.5 * (over + std::sqrt (over * over + 0.0025));
        const double cell = (1 + 0.248 * w) / ((1 + w) * (1 + 3.53 * w)); // 10k into 3k3 + FET, 47k into FET
        const double raw = p.weight[b] * cell * x, r = raw / p.clip, r2 = r * r;
        const double y = raw / std::sqrt (std::sqrt (1 + r2 * r2));
        const double e = std::max (0.0, p.sense[b] * std::abs (y) - 1), d1 = e - v1[b];
        v1[b] += part (d1 > 0 ? dt * (1 + d1) / p.attack1 : dt / p.release1[b / 2]) * (d1 > 0 ? d1 : -v1[b]);
        const double d2 = v1[b] - v2[b];
        const double boost = 1 + p.upGain * std::max (0.0, d2 - p.upStart) + p.downGain * std::max (0.0, -d2 - p.downStart);
        v2[b] += part (dt * boost / p.smooth2[b / 2]) * d2;
        return y;
    }
    Params p; double dt = 0;
    Svf low, high3, high4;
    std::array<double, 4> v1 {}, v2 {};
};
}
