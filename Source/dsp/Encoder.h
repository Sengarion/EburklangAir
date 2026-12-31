// SPDX-FileCopyrightText: 2026 Holtackers
// SPDX-License-Identifier: AGPL-3.0-only
#pragma once
#include <algorithm>
#include <array>
#include <cmath>

// Four-band dual-path encoder: an untouched main path plus four compressed band signals.
// Filters, band construction and the resistors and capacitors of the control circuit come from the CAT 22 schematic;
// everything in Params is fitted or measured. Part numbers in comments are band 4's.
// One mono channel, no framework, no allocation. Run it at 176.4 kHz or more: detector, clipper and FETs are nonlinear.
namespace lustre::air
{
struct Params
{
    double mainGain = 0.9;
    std::array<double, 4> weight { 2.7, 2.5, 3.4, 3.4 };   // low-level gain of each band signal
    std::array<double, 4> sense { 50, 60, 40, 53 };        // rectifier output per unit of band output, volts
    std::array<double, 4> start { 1.2, 1.2, 1.2, 1.2 };    // control voltage where each band's FETs start to conduct, trimmed on the card
    double fet = 4.3, soft = 0.14;                         // FETs: steepness, and width of their exponential start in volts
    double swing = 33;                                     // how much the signal across the second FET changes its resistance
    double clip = 0.086;                                   // clipper level of band 2; the others follow from the summing resistors
    double bypass = 1.2, feed = 1;                         // drop of D404 + D405, volts; scale of R436 + R437 while charging
    double up = 0.5, down = 0.6;                           // drops of D406 + D407 and of D408, volts
    double upOhms = 900, downOhms = 8000;                  // resistance of those while they conduct
    double hold = 1;                                       // scale of R435, which sets how long the first smoother holds
    double hold1 = 0.77;                                   // the same for band 1 alone, on top of hold
    double below = 0.2, linger = 0.62;                     // first smoother: how far below rest it aims while falling, volts; second: speed of small falls
    double top = 30e3;                                     // first-order roll-off of the input, Hz
    double roll = 38e3, rollQ = 0.75;                      // second-order roll-off of bands 2 to 4: C403 and whatever else delays them
    double coupling = 8, couplingQ = 0.6;                  // low end of the transformers and coupling capacitors, Hz
};

struct Svf // trapezoidal state-variable filter
{
    double g = 0, k = 1, a = 1, s1 = 0, s2 = 0;
    void set (double hz, double q, double fs) noexcept
    {
        g = std::tan (3.141592653589793 * std::min (hz, 0.45 * fs) / fs); k = 1 / q; a = 1 / (1 + g * (g + k)); reset();
    }
    void reset() noexcept { s1 = s2 = 0; }
    struct Out { double lp, bp, hp; };
    Out process (double x) noexcept
    {
        const double hp = (x - (g + k) * s1 - s2) * a, bp = g * hp + s1, lp = g * bp + s2;
        s1 = g * hp + bp; s2 = g * bp + lp;
        return { lp, bp, hp };
    }
};

class Encoder
{
public:
    void prepare (double fs, const Params& p) noexcept
    {
        const double dt = 1 / fs;
        coupling.set (p.coupling, p.couplingQ, fs);
        low.set (80.8, 0.729, fs);    // R180 301k, R181 274k, C180 10n, C181 4n7
        high3.set (2977, q3, fs);     // R380 11k, R382 5k62, C380 = C381 = 6n8
        high4.set (9582, q4, fs);     // R480 12k, R482 4k75, C480 = C481 = 2n2
        const auto onePole = [fs] (double hz) { const double t = std::tan (3.141592653589793 * std::min (hz, 0.45 * fs) / fs); return t / (1 + t); };
        const auto part = [] (double rate) { return float (rate / (1 + rate)); }; // implicit step, stable at any rate
        topG = onePole (p.top); mainGain = p.mainGain;
        for (int b = 0; b < 4; ++b)
        {
            constexpr double sum[] { 11.3 / 11.0, 1, 11.3 / 8.87, 11.3 / 9.53 }; // R109, R209, R309, R409
            constexpr double r435s[] { 560e3, 560e3, 270e3, 270e3 }, r436[] { 20e3, 20e3, 10e3, 10e3 }, c406[] { 2.2e-6, 2.2e-6, 1e-6, 1e-6 };
            constexpr double c410 = 0.1e-6, r440 = 47e3;
            const double r435 = p.hold * (b == 0 ? p.hold1 : 1) * r435s[b], ra = r436[b], charge = p.feed * ra;
            weight[b] = float (p.weight[size_t (b)]); sense[b] = float (p.sense[size_t (b)]); start[b] = float (p.start[size_t (b)]);
            unclip[b] = float (1 / (p.clip * sum[b]));
            tap[b] = float (1 - ra / (r435 + 2 * ra));
            fall1[b] = part (dt / (r435 + 2 * ra) / c410); rise1[b] = part (dt / (2 * charge) / c410); fast1[b] = part (dt / charge / c410);
            slow2[b] = part (dt / r440 / c406[b]); sink2[b] = part (dt * p.linger / r440 / c406[b]);
            up2[b] = part (dt * (1 / r440 + 1 / p.upOhms) / c406[b]); down2[b] = part (dt * (1 / r440 + 1 / p.downOhms) / c406[b]);
            upDrop = float (p.up / (p.upOhms / r440 + 1)); downDrop = float (p.down / (p.downOhms / r440 + 1));
        }
        rollG = float (std::tan (3.141592653589793 * std::min (p.roll, 0.45 * fs) / fs)); rollK = float (1 / p.rollQ); rollA = 1 / (1 + rollG * (rollG + rollK));
        perSoft = float (1 / p.soft); fet = float (p.fet * p.soft / 13300); swing = float (p.swing * p.fet / 13300);
        bypass = float (p.bypass); upStart = float (p.up); downStart = float (p.down); below = float (p.below);
        reset();
    }
    void reset() noexcept
    {
        for (auto* f : { &coupling, &low, &high3, &high4 }) f->reset();
        topS = 0; v1 = v2 = gate = cell = roll1 = roll2 = last = all (0); ratio = all (1);
    }

    // use: how much of each band signal is added (1 = as the hardware)
    // fill, for bands 3 and 4: not in the hardware. Below their corners bands 3 and 4 are turned by more than 90 degrees and take away from the main path,
    // which bands 1 and 2 normally cover. This adds some of the same filters' band-pass, times the gain of the band's compressor, which
    // doesn't hear it. Q times the band-pass is the least that keeps the level from falling below the main path at any gain.
    double process (double x, const std::array<double, 4>& use, const std::array<double, 2>& fill = {}) noexcept
    {
        x = coupling.process (x).hp;
        const double h = (x - topS) * topG; x = topS + h; topS = x + h;
        const auto f3 = high3.process (x), f4 = high4.process (x); const double b1 = low.process (x).lp, b3 = f3.hp, b4 = f4.hp;
        const Vec y = compress (Vec { float (b1), float (x - 1.0327 * (b1 + b3)), float (b3), float (b4) }); // R280 / R282 / 2
        if (fill[0] + fill[1] > 0) x += fill[0] * (q3 * double (cell[2]) * f3.bp) + fill[1] * (q4 * double (cell[3]) * f4.bp);
        return mainGain * (x + (use[0] * double (y[0]) + use[1] * double (y[1])) + (use[2] * double (y[2]) + use[3] * double (y[3])));
    }
    // Between two channels, after each sample: the gates of the lower channel move towards those of the higher one, band by band; at 1 they are equal.
    // Not in the hardware. The capacitors keep their own voltages, so the louder channel works as if there were no link.
    static void link (Encoder& a, Encoder& b, float amount) noexcept
    {
        const Vec high = a.gate > b.gate ? a.gate : b.gate; const float own = 1 - amount;
        a.gate = own * a.gate + amount * high; b.gate = own * b.gate + amount * high;
    }
    double control (int band) const noexcept { return double (v2[band]); }

private:
    // One float per band in a vector register (Clang and GCC). A comparison gives a mask; mask ? a : b picks per band.
    using Vec = float __attribute__ ((vector_size (16)));
    static Vec all (float x) noexcept { return Vec { x, x, x, x }; }
    static Vec root (Vec x) noexcept { for (int i = 0; i < 4; ++i) x[i] = std::sqrt (x[i]); return x; }

    // All bands at once and without branches. The gates act one sample late (6 us), so that a sample needn't wait for the last one.
    Vec compress (Vec in) noexcept
    {
        // How far each FET conducts: ln (1 + e^u), an exponential start that turns into a straight line. Without calls to
        // exp and log: for u < 0 it is 1 / a^8, off by less than 0.0003.
        const Vec u = (gate - start) * perSoft, t = u < 0.0f ? -u : u, t2 = t * t; gate = v2;
        const Vec a = 1.04687979f + 0.0943955179f * t + t2 * (0.0153331381f - 0.000428578099f * t + 3.66037954e-5f * t2), a2 = a * a, a4 = a2 * a2;
        const Vec flat = fet * ((u > 0.0f ? u : all (0)) + 1.0f / (a4 * a4));
        // A signal across the second FET makes it conduct more, most of all a little above the start. The first one loses 0.134 times as much
        // at the same signal, written so that it stays above zero. The shape and that share come from the third harmonic at 500 Hz and 5 kHz.
        const Vec off = u - 2.85f, bend = swing * last * last / (4.0f + 0.529f * off * off);
        // Gain cell: 10k, shunt of 3k3 + FET, R408, shunt FET. w1 and w2 are the conductances of the FETs.
        const Vec w1 = flat * flat / (flat + 0.134f * bend * ratio), w2 = flat + bend, z1 = 3300.0f * w1 + 1.0f, z2 = Vec { 47e3f, 10e3f, 47e3f, 47e3f } * w2 + 1.0f;
        const Vec pass = z1 / (z1 * z2 + 10e3f * (w1 * z2 + w2 * z1)), out = pass * in, r21 = z2 / z1; cell = weight * pass;
        last = out; ratio = r21 * r21; // ratio: signal across the first FET over that across the second, squared

        // The roll-off, a filter like Svf. Band 1 has none.
        const Vec wide = weight * out, hp = (wide - (rollG + rollK) * roll1 - roll2) * rollA, bp = rollG * hp + roll1, lp = rollG * bp + roll2;
        roll1 = rollG * hp + bp; roll2 = rollG * bp + lp;
        const Vec raw { wide[0], lp[1], lp[2], lp[3] };
        const Vec r = raw * unclip, r2 = r * r, r4 = r2 * r2, big = 1.0f + r4 * r4;
        const Vec y = std::max (std::max (r4[0], r4[1]), std::max (r4[2], r4[3])) < 1e-4f ? raw : raw / root (root (root (big))); // below that it is 1 in float

        // Volts above rest. v1: C410, charged through R436 + R437 and discharged through R435 as well. The follower
        // Q409 (e) taps between R436 and R437. v2: C406, the FETs' gates, charged and discharged through R440 and diodes.
        const Vec rect = sense * (y < 0.0f ? -y : y), rise = rect - v1, past = rect - bypass;
        const auto falls = rise <= 0.0f, fast = rise > 2.0f * bypass;
        const Vec e = falls ? v1 * tap : fast ? past : 0.5f * (v1 + rect);
        v1 += (falls ? fall1 : fast ? fast1 : rise1) * ((falls ? all (-below) : fast ? past : rect) - v1); v1 = v1 > 0.0f ? v1 : all (0);
        const Vec d = e - v2;
        const auto up = d > upStart, down = d < -downStart;
        v2 += (up ? up2 : down ? down2 : d < 0.0f ? sink2 : slow2) * (d - (up ? all (upDrop) : down ? all (-downDrop) : all (0)));
        return y;
    }

    static constexpr double q3 = 0.700, q4 = 0.795;
    Svf coupling, low, high3, high4;
    double mainGain = 1, topG = 1, topS = 0;
    Vec v1 {}, v2 {}, gate {}, cell {}, roll1 {}, roll2 {}, last {}, ratio {}, weight {}, sense {}, start {}, unclip {}, tap {}, fall1 {}, rise1 {}, fast1 {}, slow2 {}, sink2 {}, up2 {}, down2 {};
    float rollG = 0, rollK = 0, rollA = 1, below = 0, fet = 0, perSoft = 1, swing = 0, bypass = 0, upStart = 0, downStart = 0, upDrop = 0, downDrop = 0;
};
}
