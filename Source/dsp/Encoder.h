// SPDX-FileCopyrightText: 2026 Holtackers
// SPDX-License-Identifier: AGPL-3.0-only
#pragma once
#include <algorithm>
#include <array>
#include <cmath>

// Four-band dual-path encoder: an untouched main path plus four compressed band signals.
// Filters, band construction and the resistors and capacitors of the control circuit come from the CAT 22 schematic;
// everything in Params is fitted.
// One mono channel, no framework, no allocation. Run it oversampled: the detector and clipper are nonlinear.
namespace lustre::air
{
struct Params
{
    double mainGain = 0.9;
    std::array<double, 4> weight { 3.1, 2.8, 3.8, 2.9 };   // low-level gain of each band signal
    std::array<double, 4> sense { 45, 50, 35, 62 };        // rectifier output per unit of band output, volts
    double pinch = 1.2, fet = 4, soft = 0.17;              // FETs: control voltage where they start to conduct, steepness, bend
    double clip = 0.14;                                    // level of the clipper in each band
    double up = 0.5, down = 0.6;                           // drops of D406 + D407 and of D408, volts
    double upOhms = 900, downOhms = 3000;                  // resistance of those while they conduct
    double hold = 1;                                       // scale of R435, which sets how long the first smoother holds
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
        const double t = std::tan (3.141592653589793 * std::min (26500.0, 0.45 * fs) / fs); rollG = t / (1 + t);
        reset();
    }
    void reset() noexcept { low.s1 = low.s2 = high3.s1 = high3.s2 = high4.s1 = high4.s2 = 0; v1 = {}; v2 = {}; roll = {}; }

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

    // Band 4's part numbers; the other bands have the same circuit.
    double compress (size_t b, double x) noexcept
    {
        // Gain cell: 10k, shunt of 3k3 + FET, R408, shunt FET. w is the conductance of one FET.
        const double over = v2[b] - p.pinch, w = p.fet * 0.5 * (over + std::sqrt (over * over + p.soft * p.soft)) / 13300;
        const double z1 = 3300 * w + 1, z2 = r408[b] * w + 1, cell = z1 / (z1 * z2 + 10e3 * w * (z1 + z2));
        double raw = p.weight[b] * cell * x;
        if (b > 0) { const double h = (raw - roll[b]) * rollG; raw = roll[b] + h; roll[b] = raw + h; } // C403 330p across R415 18k2
        const double r = raw / p.clip, r2 = r * r;
        const double y = raw / std::sqrt (std::sqrt (1 + r2 * r2));

        // Volts above rest. v1: C410, charged through R436 + R437 and discharged through R435 as well. The follower
        // Q409 (e) taps between R436 and R437. v2: C406, the FETs' gates, charged and discharged through R440 and diodes.
        const double rect = p.sense[b] * std::abs (y), r435 = p.hold * r435s[b], ra = r436[b];
        double e, g, to;
        if (rect <= v1[b])                            { g = 1 / (r435 + 2 * ra); to = 0; e = v1[b] * (1 - ra * g); }
        else if (rect - v1[b] <= 2 * bypass)          { g = 0.5 / ra; to = rect; e = 0.5 * (v1[b] + rect); }
        else                                          { g = 1 / ra; to = rect - bypass; e = to; }
        v1[b] += part (dt * g / c410) * (to - v1[b]);

        const double d = e - v2[b]; g = 1 / r440; to = e;
        if (d > p.up)         { g += 1 / p.upOhms; to = e - p.up / (p.upOhms * g); }
        else if (d < -p.down) { g += 1 / p.downOhms; to = e + p.down / (p.downOhms * g); }
        v2[b] += part (dt * g / c406[b]) * (to - v2[b]);
        return y;
    }
    static constexpr std::array<double, 4> r408 { 47e3, 10e3, 47e3, 47e3 }, r435s { 560e3, 560e3, 270e3, 270e3 },
                                           r436 { 20e3, 20e3, 10e3, 10e3 }, c406 { 2.2e-6, 2.2e-6, 1e-6, 1e-6 };
    static constexpr double c410 = 0.1e-6, r440 = 47e3, bypass = 1.2; // bypass: drop of D404 + D405, assumed; the fit hardly depends on it
    Params p; double dt = 0;
    Svf low, high3, high4;
    std::array<double, 4> v1 {}, v2 {}, roll {}; double rollG = 0;
};
}
