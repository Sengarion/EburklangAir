// SPDX-FileCopyrightText: 2026 Holtackers
// SPDX-License-Identifier: AGPL-3.0-only
#pragma once
#include <algorithm>
#include <array>
#include <cmath>

// Holds the output at the input's loudness, so that settings can be compared without the louder one winning. No framework, no allocation.
namespace eburklangair::air
{
struct Biquad
{
    double b0 = 1, b1 = 0, b2 = 0, a1 = 0, a2 = 0, s1 = 0, s2 = 0;
    double process (double x) noexcept { const double y = b0 * x + s1; s1 = b1 * x - a1 * y + s2; s2 = b2 * x - a2 * y; return y; }
};

// The weighting of ITU-R BS.1770: a shelf of +4 dB above 2 kHz and a high-pass at 38 Hz. The standard gives numbers for 48 kHz only; these
// analogue values reproduce them and work at any rate.
struct Weighting
{
    Biquad shelf, high;
    void prepare (double fs) noexcept
    {
        const double pi = 3.141592653589793, gain = std::pow (10.0, 3.999843853973347 / 20), mid = std::pow (gain, 0.4996667741545416);
        const double k = std::tan (pi * 1681.974450955533 / fs), kq = k / 0.7071752369554196, a = 1 + kq + k * k;
        shelf = { (gain + mid * kq + k * k) / a, 2 * (k * k - gain) / a, (gain - mid * kq + k * k) / a, 2 * (k * k - 1) / a, (1 - kq + k * k) / a };
        const double h = std::tan (pi * 38.13547087602444 / fs), hq = h / 0.5003270373238773, d = 1 + hq + h * h;
        high = { 1, -2, 1, 2 * (h * h - 1) / d, (1 - hq + h * h) / d };
    }
    double process (double x) noexcept { return high.process (shelf.process (x)); }
};

class AutoGain
{
public:
    void prepare (double fs) noexcept
    {
        for (auto* side : { &before, &after }) for (auto& w : *side) w.prepare (fs);
        longest = 1.5 * fs; shortest = 0.2 * fs; quick = 0.05 * fs; reset();
    }
    void reset() noexcept
    {
        for (auto* side : { &before, &after }) for (auto& w : *side) for (auto* f : { &w.shelf, &w.high }) f->s1 = f->s2 = 0;
        in = out = heard = 0; gain = goal = 1;
    }
    void changed() noexcept { heard = std::min (heard, shortest); } // a control moved: what was heard so far counts for less

    // One sample of each channel, the input and the output at the same moment. Returns the gain for the output; while off, it goes back to 1.
    double process (const std::array<double, 2>& dry, const std::array<double, 2>& wet, bool on) noexcept
    {
        double a = 0, b = 0;
        for (size_t c = 0; c < 2; ++c) { const double x = before[c].process (dry[c]), y = after[c].process (wet[c]); a += x * x; b += y * y; }
        heard = std::min (heard + 1, longest); in += (a - in) / heard; out += (b - out) / heard;
        if (! on) goal = 1;
        else if (in > 1e-7 && out > 0) goal = std::clamp (std::sqrt (in / out), 1 / most, most); // below -70 dB it holds: silence says nothing
        // Quick after a change, slow (0.75 s) once settled: a loud passage after a quiet one mustn't pump.
        gain += (goal - gain) / (on ? std::max (quick, 0.5 * heard) : quick);
        return gain;
    }
    bool idle() const noexcept { return std::abs (gain - 1) < 1e-6; }

private:
    static constexpr double most = 15.848931924611133; // 24 dB
    std::array<Weighting, 2> before, after;
    double in = 0, out = 0, heard = 0, gain = 1, goal = 1, quick = 1, longest = 1, shortest = 1;
};
}
