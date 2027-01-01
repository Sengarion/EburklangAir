// SPDX-FileCopyrightText: 2026 Holtackers
// SPDX-License-Identifier: AGPL-3.0-only
#pragma once
#include <algorithm>
#include <array>
#include <cmath>
#include <complex>

// Four-band dual-path encoder: an untouched main path plus four compressed band signals.
// Filters, band construction and the resistors and capacitors of the control circuit come from the CAT 22 schematic;
// everything in Params is fitted or measured. Part numbers in comments are band 4's.
// One mono channel, no framework, no allocation. Run it at 176.4 kHz or more: detector, clipper and FETs are nonlinear.
namespace eburklangair::air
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
    double feed = 1;                                       // scale of R436 + R437 while charging
    double up = 0.9, down = 1;                             // D406 + D407 with Q409, and D408: their voltage at 0.1 mA
    double upOhms = 100;                                   // resistance in series with D406 + D407
    double hold1 = 1;                                      // scale of R135, which sets how long band 1's first smoother holds
    double below = 0.6;                                    // how far below rest the first smoother aims while falling, volts
    double top = 30e3;                                     // first-order roll-off of the input, Hz
    double hears = 0.11;                                   // how much of band 2's input its detector hears, next to the output; the others follow from the summing resistors
    double roll = 50e3;                                    // first-order roll-off of the amplifiers of bands 2 to 4 (C403), Hz
    double coupling = 7, couplingQ = 0.75;                 // low end of the transformers and coupling capacitors, Hz
    double added = 9;                                      // coupling of the band signals only, after the compressors, Hz
    double idle = 1;                                       // at rest, how far Q409's emitter is above the voltage R438 and R439 pull it to, volts; large: no limit
    std::array<double, 4> downBy {};                       // how far each band's D408 is off down, volts. Only in the 363's second channel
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
        low.set (f1, q1, fs);    // R180 301k, R181 274k, C180 10n, C181 4n7
        high3.set (f3, q3, fs);     // R380 11k, R382 5k62, C380 = C381 = 6n8
        high4.set (f4, q4, fs);     // R480 12k, R482 4k75, C480 = C481 = 2n2
        // First-order low-pass. Its corner may lie close to half the sample rate, so it is made equal to the analogue one at 16 kHz instead of there.
        const auto onePole = [fs] (double hz) { const double exact = std::min (hz, 16e3), t = hz / exact * std::tan (3.141592653589793 * exact / fs); return t / (1 + t); };
        const auto part = [] (double rate) { return float (rate / (1 + rate)); }; // implicit step, stable at any rate
        topG = onePole (p.top); addedG = onePole (p.added); mainGain = p.mainGain;
        for (int b = 0; b < 4; ++b)
        {
            constexpr double sum[] { 11.3 / 11.0, 1, 11.3 / 8.87, 11.3 / 9.53 }; // R109, R209, R309, R409
            constexpr double r435s[] { 560e3, 560e3, 270e3, 270e3 }, r436[] { 20e3, 20e3, 10e3, 10e3 }, c406[] { 2.2e-6, 2.2e-6, 1e-6, 1e-6 };
            constexpr double c410 = 0.1e-6, r440 = 47e3;
            const double r435 = (b == 0 ? p.hold1 : 1) * r435s[b], ra = r436[b];
            weight[b] = float (p.weight[size_t (b)]); sense[b] = float (p.sense[size_t (b)]); start[b] = float (p.start[size_t (b)]);
            unclip[b] = float (1 / (p.clip * sum[b])); hears[b] = float (p.hears * sum[b]);
            tap[b] = float (1 - ra / (r435 + 2 * ra));
            fall1[b] = part (dt / (r435 + 2 * ra) / c410); rise1[b] = part (dt / (p.feed * ra) / c410);
            slow2[b] = part (dt / r440 / c406[b]); up2[b] = float (upSlope) * part (dt / p.upOhms / c406[b]);
            perC406[b] = float (dt / c406[b]);
            const double volts = p.down + p.downBy[size_t (b)]; down[b] = float (volts); downStart[b] = float (volts / slope + std::log (mostAmps / testAmps));
        }
        rollG = float (onePole (p.roll)); sumG = onePole (fSum);
        perSoft = float (1 / p.soft); fet = float (p.fet * p.soft / 13300); swing = float (p.swing * p.fet / 13300);
        below = float (p.below); idle = float (p.idle); upStart = float (std::log (testAmps * p.upOhms / upSlope) - p.up / upSlope);
        rest = quiet (p); settle(); reset();
    }
    void reset() noexcept
    {
        for (auto* f : { &coupling, &low, &high3, &high4 }) f->reset();
        topS = addedS = sumS = 0; v1 = quiet1; emitter = v2 = gate = quiet1 * tap; cell = rolled = last = all (0); ratio = all (1); for (int b = 0; b < 4; ++b) seen[b] = float (rest[size_t (b)]);
    }

    // use: how much of each band signal is added (1 = as the hardware). direct: how much of the main path stays; 0 leaves only what is added.
    // fill, for bands 3 and 4: not in the hardware. Below their corners bands 3 and 4 are turned by more than 90 degrees and take away from the main path,
    // which bands 1 and 2 normally cover. This adds some of the same filters' band-pass, times the gain of the band's compressor, which
    // doesn't hear it. Q times the band-pass is the least that keeps the level from falling below the main path at any gain.
    double process (double x, const std::array<double, 4>& use, const std::array<double, 2>& fill = {}, double direct = 1) noexcept
    {
        x = coupling.process (x).hp;
        const double h = (x - topS) * topG; x = topS + h; topS = x + h;
        const auto out3 = high3.process (x), out4 = high4.process (x); const double b1 = low.process (x).lp, b3 = out3.hp, b4 = out4.hp;
        const Vec y = compress (Vec { float (b1), float (x - share * (b1 + b3)), float (b3), float (b4) });
        const double sum = use[0] * double (y[0]) + use[1] * double (y[1]), v = (sum - addedS) * addedG, low1 = addedS + v; addedS = low1 + v;
        double bands = (sum - low1) + (use[2] * double (y[2]) + use[3] * double (y[3]));
        if (fill[0] + fill[1] > 0) bands += fill[0] * (q3 * double (cell[2]) * out3.bp) + fill[1] * (q4 * double (cell[3]) * out4.bp);
        const double w = (bands - sumS) * sumG, out = sumS + w; sumS = out + w; // C530
        return mainGain * (direct * x + out);
    }
    // Between two channels, after each sample: the gates of the lower channel move towards those of the higher one, band by band; at 1 they are equal.
    // Not in the hardware. The capacitors keep their own voltages, so the louder channel works as if there were no link.
    static void link (Encoder& a, Encoder& b, float amount) noexcept
    {
        const Vec high = a.gate > b.gate ? a.gate : b.gate; const float own = 1 - amount;
        a.gate = own * a.gate + amount * high; b.gate = own * b.gate + amount * high;
    }
    double control (int band) const noexcept { return double (v2[band]); }

    // For a display. follow(): smooths the gain that each band has now; call it at a steady rate. gains() gives the result, quiet() the gains without a signal.
    using Gains = std::array<double, 4>;
    void follow (float pace) noexcept { seen += pace * (cell - seen); }
    Gains gains() const noexcept { return { double (seen[0]), double (seen[1]), double (seen[2]), double (seen[3]) }; }
    static Gains quiet (const Params& p) noexcept
    {
        Gains g; for (size_t b = 0; b < 4; ++b) { const double w = p.fet * p.soft / 13300 * std::log1p (std::exp (-p.start[b] / p.soft)), z1 = 3300 * w + 1, z2 = (b == 1 ? 10e3 : 47e3) * w + 1; g[b] = p.weight[b] * z1 / (z1 * z2 + 10e3 * w * (z1 + z2)); }
        return g;
    }
    // What a tone of that frequency gets at these gains, dB over the main path. From the analogue filters, without the clipper.
    static double lift (const Params& p, const Gains& gain, const Gains& use, const std::array<double, 2>& fill, double hz) noexcept
    {
        using C = std::complex<double>; const C s (0, hz);
        const auto under = [s] (double f, double q) { return s * s + s * f / q + f * f; };
        const C b1 = f1 * f1 / under (f1, q1), d3 = under (f3, q3), d4 = under (f4, q4), b3 = s * s / d3, b4 = s * s / d4, roll = p.roll / (s + p.roll), joint = fSum / (s + fSum);
        return 20 * std::log10 (std::abs (1.0 + joint * (s / (s + p.added) * (use[0] * gain[0] * b1 + roll * use[1] * gain[1] * (1.0 - share * (b1 + b3))) + roll * (use[2] * gain[2] * b3 + use[3] * gain[3] * b4)
                                                         + fill[0] * q3 * gain[2] * f3 * s / d3 + fill[1] * q4 * gain[3] * f4 * s / d4)));
    }

private:
    // One float per band in a vector register (Clang and GCC). A comparison gives a mask; mask ? a : b picks per band.
    using Vec = float __attribute__ ((vector_size (16)));
    static Vec all (float x) noexcept { return Vec { x, x, x, x }; }
    static Vec root (Vec x) noexcept { for (int i = 0; i < 4; ++i) x[i] = std::sqrt (x[i]); return x; }

    // ln (1 + e^u), an exponential start that turns into a straight line. Without calls to exp and log: for u < 0 it is 1 / a^8, off by less than 0.0003.
    static Vec plus (Vec u) noexcept
    {
        const Vec t = u < 0.0f ? -u : u, t2 = t * t;
        const Vec a = 1.04687979f + 0.0943955179f * t + t2 * (0.0153331381f - 0.000428578099f * t + 3.66037954e-5f * t2), a2 = a * a, a4 = a2 * a2;
        return (u > 0.0f ? u : all (0)) + 1.0f / (a4 * a4);
    }
    // A diode and a resistor in series. z: the voltage across both, in units of the diode's slope, plus a constant for its size. The voltage across the
    // resistor in the same unit is w in w + ln w = z (Lambert's W). Takes l = plus (z); within 0.6% for z from -12 to 130.
    static Vec series (Vec l) noexcept { return l - l * l * (0.5f + 0.00040752f * l) / (1.0f + l * (1.16264688f + 0.113954825f * l)); }

    // The first smoother. It charges through the rectifier's diodes, R436 and R437; D404 + D405 lie across R436 and take over above
    // their voltage. Returns the voltage of Q409's emitter, which taps between R436 and R437. It discharges through R435 as well.
    Vec first (Vec rect) noexcept
    {
        const Vec both = float (slope) * series (plus ((rect - v1) * float (1 / slope) + leak)), half = 0.5f * both;
        const Vec more = half - float (bypass), push = half + (more > 0.0f ? more : all (0)), e = v1 * tap + push;
        v1 += rise1 * push - fall1 * (v1 + below); return e;
    }
    // The current out of C406 while it discharges, amperes. s: how far it is above Q409's emitter, volts. diode: what D408 would let through then.
    // It flows into R438 and R439, which draw little, and Q409 only gives up what it delivers itself: with i of its current i0 taken over, its emitter
    // rises by 26 mV * ln (i0 / (i0 - i)). That is half of D408's slope, so i^2 = diode^2 (1 - i / i0). Up to 0.0.7 there was no such limit.
    Vec release (Vec s, Vec diode) const noexcept
    {
        const Vec held = v2 - down, at = emitter > held ? emitter : held, r440 = (s < down ? s : down) * float (1 / 47e3);
        const Vec left = (at + idle) * float (1 / sinkOhms) - r440, i0 = left > 1e-7f ? left : all (1e-7f);
        return r440 + 2.0f * i0 * diode / (diode + root (diode * diode + 4.0f * i0 * i0));
    }
    void settle() noexcept // finds where the first smoother rests: a balance of the diodes' leakage and R435
    {
        const Vec r = rise1, f = fall1; rise1 = all (0.02f); fall1 = 0.02f * f / r; v1 = all (0);
        for (int i = 0; i < 4000; ++i) first (all (0));
        quiet1 = v1; rise1 = r; fall1 = f;
    }

    // All bands at once and without branches. The two smoothers and the gates act one sample after another (6 us each), so that a
    // sample needn't wait for the last one.
    Vec compress (Vec in) noexcept
    {
        // How far each FET conducts.
        const Vec u = (gate - start) * perSoft, flat = fet * plus (u); gate = v2;
        // A signal across the second FET makes it conduct more, most of all about 1 V above the start. The first one loses 0.14 times as much
        // at the same signal, written so that it stays above zero. The shape and that share come from the third harmonic at 500 Hz and 5 kHz.
        const Vec off = u - 5.9f, bend = swing * last * last / (4.0f + 0.8f * off * off);
        // Gain cell: 10k, shunt of 3k3 + FET, R408, shunt FET. w1 and w2 are the conductances of the FETs.
        const Vec w1 = flat * flat / (flat + 0.14f * bend * ratio), w2 = flat + bend, z1 = 3300.0f * w1 + 1.0f, z2 = Vec { 47e3f, 10e3f, 47e3f, 47e3f } * w2 + 1.0f;
        const Vec pass = z1 / (z1 * z2 + 10e3f * (w1 * z2 + w2 * z1)), out = pass * in, r21 = z2 / z1; cell = weight * pass;
        last = out; ratio = r21 * r21; // ratio: signal across the first FET over that across the second, squared

        // The roll-off. Band 1 has none.
        const Vec wide = weight * out, half = (wide - rolled) * rollG, lp = rolled + half; rolled = lp + half;
        const Vec raw { wide[0], lp[1], lp[2], lp[3] };
        const Vec r = raw * unclip, r2 = r * r, r4 = r2 * r2, big = 1.0f + r4 * r4;
        const Vec y = std::max (std::max (r4[0], r4[1]), std::max (r4[2], r4[3])) < 1e-4f ? raw : raw / root (root (root (big))); // below that it is 1 in float

        // The detector hears the band's output through R425 (4.3k) and its input, before the gain cell, through R426 (10k). So it
        // keeps turning down when the output hardly grows any more. Left out up to 0.0.5, which made loud highs up to 0.3 dB too loud.
        const Vec heard = y + hears * in;
        // Volts above rest. v1: C410, the first smoother. v2: C406, the FETs' gates, charged and discharged through R440 and diodes. The diodes start to conduct
        // gradually. Up to 0.0.6 they were switches with a fixed drop, which turned the bands down too fast after a jump to a medium level.
        const Vec drive = sense * heard, rect = drive < 0.0f ? (drive > -float (swing1) ? -drive : all (float (swing1))) : (drive < float (swing2) ? drive : all (float (swing2)));
        const Vec d = emitter - v2, l = plus (d > 0.0f ? d * float (1 / upSlope) + upStart : d * float (-1 / slope) - downStart);
        v2 += d > 0.0f ? slow2 * d + up2 * series (l) : -perC406 * release (-d, float (mostAmps) * l); emitter = first (rect);
        return y;
    }

    static constexpr double f1 = 80.8, q1 = 0.729, f3 = 2977, q3 = 0.700, f4 = 9582, q4 = 0.795, share = 1.0327, // share: R280 / R282 / 2
                            fSum = 44.4e3; // C530, 1500 pF, across the four summing resistors and R537
    // The control circuit's diodes, volts. slope: per factor e of current, for a 1N914. upSlope: the same for D406, D407 (germanium) and Q409 in series.
    // bypass: D404 + D405. swing1, swing2: as far as Q408 can drive the rectifier, one half of the wave and the other.
    static constexpr double slope = 0.049, upSlope = 0.1, bypass = 1.25, swing1 = 5.6, swing2 = 3.4, testAmps = 1e-4,
                            mostAmps = 1e-3, sinkOhms = 35.8e3; // where D408's curve turns into a straight line; R438 (47k) and R439 (150k) in parallel
    static constexpr float leak = -1.58923520511658f; // ln (0.01 V / slope): D402's and D403's current at rest, 0.5 uA, through R436 + R437
    Svf coupling, low, high3, high4;
    double mainGain = 1, topG = 1, topS = 0, addedG = 0, addedS = 0, sumG = 1, sumS = 0; Gains rest {};
    Vec v1 {}, v2 {}, gate {}, cell {}, rolled {}, last {}, ratio {}, seen {}, weight {}, sense {}, start {}, unclip {}, hears {}, tap {}, fall1 {}, rise1 {}, slow2 {}, up2 {}, perC406 {}, quiet1 {}, emitter {}, down {}, downStart {};
    float rollG = 0, below = 0, fet = 0, perSoft = 1, swing = 0, upStart = 0, idle = 1;
};
}
