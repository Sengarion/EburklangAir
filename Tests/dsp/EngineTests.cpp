// SPDX-FileCopyrightText: 2026 Holtackers
// SPDX-License-Identifier: AGPL-3.0-only
#include "dsp/Engine.h"
#include <catch2/catch_test_macros.hpp>
#include <catch2/generators/catch_generators.hpp>
#include <catch2/matchers/catch_matchers_floating_point.hpp>
#include <functional>
#include <limits>
#include <random>

using namespace eburklangair::air;
using Catch::Matchers::WithinAbs;
namespace
{
using Sound = std::vector<float>;
double gain (double decibels) { return std::pow (10.0, decibels / 20); }
Sound sine (double hz, double dbfs, double seconds, double fs = 48000)
{
    Sound x (size_t (seconds * fs)); for (size_t i = 0; i < x.size(); ++i) x[i] = float (gain (dbfs) * std::sin (2 * 3.141592653589793 * hz * double (i) / fs));
    return x;
}
Sound noise (double dbfs, size_t n, unsigned seed = 1)
{
    std::mt19937 random (seed); std::normal_distribution<float> d (0, float (gain (dbfs))); Sound x (n); for (auto& v : x) v = d (random); return x;
}
double level (const Sound& x, double last = 0.1) // dB RMS of the end
{
    const size_t n = size_t (last * double (x.size())); double s = 0; for (size_t i = x.size() - n; i < x.size(); ++i) s += double (x[i]) * double (x[i]);
    return 10 * std::log10 (s / double (n));
}
void run (Engine& e, Sound& l, Sound* r = nullptr, int block = 100)
{
    for (size_t i = 0; i < l.size(); i += size_t (block))
    {
        float* io[2] { &l[i], r ? &(*r)[i] : nullptr }; e.process (io, r ? 2 : 1, int (std::min (size_t (block), l.size() - i)));
    }
}
Engine make (const Engine::Controls& c, double fs = 48000) { Engine e; e.set (c); e.prepare (fs); return e; }
double click (const Sound& x) // the largest sixth difference after the first 24000 samples, dB; 64 is this filter's gain at half the sample rate
{
    double worst = 0; for (size_t i = 24000; i + 6 < x.size(); ++i)
        worst = std::max (worst, std::abs (double (x[i]) - 6 * double (x[i + 1]) + 15 * double (x[i + 2]) - 20 * double (x[i + 3]) + 15 * double (x[i + 4]) - 6 * double (x[i + 5]) + double (x[i + 6])));
    return 20 * std::log10 (worst / 64);
}
double gainDb (const Engine::Controls& c, double hz, double dbfs) { auto e = make (c); auto x = sine (hz, dbfs, 1); const double in = level (x); run (e, x); return level (x) - in; }
}

TEST_CASE ("Full at 100 % is exactly the tested model, whatever the block size")
{
    const int model = GENERATE (0, 1), block = GENERATE (1, 37, 256, 1000); const double fs = GENERATE (44100.0, 96000.0, 192000.0);
    const auto& p = model == 0 ? fitted362 : fitted363; const auto x = noise (-30, 6000);

    auto e = make ({ .model = model }, fs); auto y = x; run (e, y, nullptr, block);

    const int factor = Oversampler::factorFor (fs), n = int (x.size()); Oversampler o; o.prepare (factor, n); Encoder reference; reference.prepare (fs * factor, p);
    float* fast = o.up (x.data(), n); for (int i = 0; i < factor * n; ++i) fast[i] = float (reference.process (double (fast[i]), { 1, 1, 1, 1 }) / p.mainGain);
    Sound expected (x.size()); o.down (expected.data(), n);
    float worst = 0; for (size_t i = 0; i < x.size(); ++i) worst = std::max (worst, std::abs (y[i] - expected[i]));
    CAPTURE (model, block, fs); CHECK (worst < 1e-6f);
}

TEST_CASE ("Amount 0 returns the input at 0 dB")
{
    for (const int model : { 0, 1 }) for (const double hz : { 100.0, 1000.0, 5000.0 })
        for (const double dbfs : { -50.0, -6.0 }) CHECK_THAT (gainDb ({ .model = model, .amount = 0 }, hz, dbfs), WithinAbs (0, 0.2)); // the input's roll-off takes 0.14 dB at 5 kHz
}

TEST_CASE ("Air leaves the lows alone and lifts quiet highs more than loud ones")
{
    for (const int model : { 0, 1 })
    {
        const Engine::Controls air { .mode = Engine::Mode::air, .model = model };
        CHECK_THAT (gainDb (air, 100, -50), WithinAbs (0, 0.1));
        CHECK (gainDb (air, 12000, -50) > 10); CHECK (gainDb (air, 12000, -50) > gainDb (air, 12000, -15) + 6);
    }
}

TEST_CASE ("Air Smooth never takes anything away, and ends up close to Air in the top octave")
{
    const int model = GENERATE (0, 1); const double dbfs = GENERATE (-60.0, -40.0, -30.0, -20.0, -10.0); CAPTURE (model, dbfs);
    const Engine::Controls air { .mode = Engine::Mode::air, .model = model }, smooth { .mode = Engine::Mode::airSmooth, .model = model };
    for (const double hz : { 100.0, 300.0, 600.0, 900.0, 1300.0, 1700.0, 2300.0, 4000.0, 6000.0 }) { CAPTURE (hz); CHECK (gainDb (smooth, hz, dbfs) > -0.2); } // the input's roll-offs take up to 0.2 dB
    CHECK (gainDb (air, 1300, -40) < -3); CHECK_THAT (gainDb (smooth, 100, dbfs), WithinAbs (gainDb (air, 100, dbfs), 0.1)); // the dip is still in Air
    CHECK_THAT (gainDb (smooth, 16000, dbfs), WithinAbs (gainDb (air, 16000, dbfs), 1.5)); // the filters' transfer functions give 1.2 dB more for quiet sounds
}

TEST_CASE ("Air Smooth keeps the level up when band 3 works and band 4 doesn't")
{
    // A loud tone at 3 kHz holds band 3 down. A quiet one at 6 kHz then lies where band 4 alone would take away.
    const auto quiet = [] (Engine::Mode mode)
    {
        auto e = make ({ .mode = mode }); auto x = sine (3000, -10, 1); const auto y = sine (6000, -70, 1), z = x; for (size_t i = 0; i < x.size(); ++i) x[i] += y[i];
        run (e, x); double c = 0, s = 0; const double w = 2 * 3.141592653589793 * 6000 / 48000; for (size_t i = 24000; i < 48000; ++i) { c += double (x[i]) * std::cos (w * double (i)); s += double (x[i]) * std::sin (w * double (i)); }
        return 20 * std::log10 (std::hypot (c, s) / 12000) + 70;
    };
    CHECK (quiet (Engine::Mode::airSmooth) > quiet (Engine::Mode::air) + 1); CHECK (quiet (Engine::Mode::airSmooth) > 0);
}

TEST_CASE ("Presence and Silk are the two halves of Air Smooth, and neither takes anything away")
{
    // The compressors work the same in every mode, so what the two add must sum to what Air Smooth adds, sample by sample.
    const int model = GENERATE (0, 1); const double amount = GENERATE (1.0, 0.4); const auto x = noise (-30, 20000);
    const auto play = [&] (Engine::Mode mode, double a) { auto e = make ({ .mode = mode, .model = model, .amount = a }); auto y = x; run (e, y); return y; };
    const auto both = play (Engine::Mode::airSmooth, amount), presence = play (Engine::Mode::presence, amount), silk = play (Engine::Mode::silk, amount), direct = play (Engine::Mode::full, 0);
    float worst = 0; for (size_t i = 0; i < x.size(); ++i) worst = std::max (worst, std::abs (presence[i] + silk[i] - direct[i] - both[i]));
    CHECK (worst < 1e-6f);

    for (const auto mode : { Engine::Mode::presence, Engine::Mode::silk }) for (const double dbfs : { -60.0, -30.0, -10.0 })
        for (const double hz : { 100.0, 600.0, 1300.0, 2300.0, 4000.0, 6000.0, 9000.0 }) { CAPTURE (hz, dbfs); CHECK (gainDb ({ .mode = mode, .model = model, .amount = amount }, hz, dbfs) > -0.3); } // the input's roll-off
    const Engine::Controls p { .mode = Engine::Mode::presence, .model = model }, s { .mode = Engine::Mode::silk, .model = model };
    CHECK (gainDb (p, 4000, -50) > gainDb (s, 4000, -50) + 5); // Presence starts at 3 kHz, Silk at 9.6 kHz
    CHECK (gainDb (s, 1000, -50) < 1); CHECK (gainDb (s, 14000, -50) > 8);
}

TEST_CASE ("Half the amount adds half of the band signals")
{
    // 40 Hz lies in band 1 almost in phase with the main path, so the amplitudes add up. Quiet, the gain cells stand still.
    const double full = gain (gainDb ({}, 40, -70)) - 1, half = gain (gainDb ({ .amount = 0.5 }, 40, -70)) - 1;
    CHECK_THAT (half / full, WithinAbs (0.5, 0.03));
}

TEST_CASE ("Calibration moves the level at which the model works, not the level that comes out")
{
    const double db = GENERATE (-12.0, 12.0);
    CHECK_THAT (gainDb ({ .calibration = gain (db) }, 5000, -30), WithinAbs (gainDb ({}, 5000, -30 + db), 0.01));
}

TEST_CASE ("Output changes the level by what it says")
{
    CHECK_THAT (gainDb ({ .output = gain (-9) }, 1000, -30) - gainDb ({}, 1000, -30), WithinAbs (-9, 0.001));
}

TEST_CASE ("Sound comes out as late as latency() says, and bypass is the input that much later")
{
    const double fs = GENERATE (44100.0, 48000.0, 88200.0, 96000.0, 176400.0, 192000.0); CAPTURE (fs);
    auto e = make ({ .amount = 0 }, fs); const auto late = size_t (e.latency()); CHECK (late == (fs < 50e3 ? 72u : fs < 100e3 ? 64u : 0u));
    Sound x (1000); x[300] = 1; run (e, x); size_t peak = 0; for (size_t i = 0; i < x.size(); ++i) if (std::abs (x[i]) > std::abs (x[peak])) peak = i;
    CHECK (peak >= 300 + late); CHECK (double (peak - 300 - late) / fs < 6e-6); // the input's roll-off adds 1 / (2 pi 35 kHz) = 4.5 us, one sample at the highest rates

    auto b = make ({ .output = 2, .bypass = true }, fs); const auto in = noise (-20, 5000); auto out = in; run (b, out);
    bool same = true; for (size_t i = late; i < in.size(); ++i) same &= out[i] == in[i - late];
    CHECK (same);
}

TEST_CASE ("Dual Mono: channels don't touch each other, and mono is the same as the first of two")
{
    const auto a = noise (-20, 20000, 1), b = noise (-45, 20000, 2), c = noise (-30, 20000, 3); auto l = a, r = b, m = a, other = c, again = b;
    auto two = make ({ .channels = Engine::Channels::dualMono }), one = make ({}), third = make ({ .channels = Engine::Channels::dualMono }); run (two, l, &r); run (one, m); run (third, other, &again);
    CHECK (l == m); CHECK (r == again); CHECK (l != r);
}

TEST_CASE ("Stereo gives both channels the gain of the louder one")
{
    const int model = GENERATE (0, 1); const auto [mode, hz] = GENERATE (std::pair (Engine::Mode::full, 3500.0), std::pair (Engine::Mode::air, 3500.0), std::pair (Engine::Mode::air, 12000.0), std::pair (Engine::Mode::silk, 12000.0));
    const auto loud = sine (hz, -20, 1), quiet = sine (hz, -40, 1); struct Pair { double loud, quiet; }; const double tone = hz; const auto which = mode; CAPTURE (model, tone);
    const auto play = [&] (Engine::Channels channels, bool swapped) { auto e = make ({ .mode = which, .channels = channels, .model = model }); auto l = loud, q = quiet; swapped ? run (e, q, &l) : run (e, l, &q); return Pair { level (l) - level (loud), level (q) - level (quiet) }; };
    const auto off = play (Engine::Channels::dualMono, false), on = play (Engine::Channels::stereo, false), swapped = play (Engine::Channels::stereo, true);
    CHECK (off.quiet > off.loud + 4);
    CHECK_THAT (on.quiet, WithinAbs (on.loud, 0.4));       // what is left is the signal's own effect on the FETs and the small difference between the channels
    CHECK_THAT (on.loud, WithinAbs (off.loud, 1e-6));      // the louder one works as if alone
    CHECK_THAT (swapped.quiet, WithinAbs (on.quiet, 0.4)); CHECK_THAT (swapped.loud, WithinAbs (on.loud, 0.4));
}

TEST_CASE ("One channel sounds the same in every channel mode, and so do equal channels where only one encoder hears them")
{
    const int model = GENERATE (0, 1); const auto x = noise (-25, 20000); auto reference = x; auto one = make ({ .model = model }); run (one, reference);
    for (const auto channels : { Engine::Channels::stereo, Engine::Channels::dualMono, Engine::Channels::mono, Engine::Channels::midSide })
    {
        auto l = x, r = x, m = x; auto two = make ({ .channels = channels, .model = model }), single = make ({ .channels = channels, .model = model }); run (two, l, &r); run (single, m);
        const bool same = l == r, first = l == reference, alone = m == reference; CAPTURE (model, int (channels)); CHECK (alone); CHECK (same == (channels == Engine::Channels::mono || channels == Engine::Channels::midSide));
        if (channels != Engine::Channels::stereo) CHECK (first); // linked, the first follows the second now and then
    }
}

TEST_CASE ("The two channels differ a little, as the hardware's do: never much, and not at all in Mono")
{
    // Steady noise, the same on both channels. In Mid/Side the sides get what the right channel gets in Dual Mono.
    const int model = GENERATE (0, 1); const double dbfs = GENERATE (-50.0, -35.0, -20.0); const auto mode = Engine::Mode (GENERATE (0, 1, 2, 3, 4)); const auto channels = GENERATE (Engine::Channels::stereo, Engine::Channels::dualMono);
    const auto x = noise (dbfs, 48000); auto l = x, r = x, m = x; auto e = make ({ .mode = mode, .channels = channels, .model = model }), mono = make ({ .mode = mode, .channels = Engine::Channels::mono, .model = model }); run (e, l, &r); auto m2 = x; run (mono, m, &m2);
    Sound apart (l.size()); for (size_t i = 0; i < l.size(); ++i) apart[i] = l[i] - r[i];
    CAPTURE (model, dbfs, int (mode), int (channels)); CHECK (m == m2);
    CHECK (std::abs (level (l, 0.5) - level (r, 0.5)) < 0.3);                                       // the balance stays
    CHECK (level (apart, 0.5) - level (l, 0.5) > -70); CHECK (level (apart, 0.5) - level (l, 0.5) < -25); // and something is there
}

TEST_CASE ("Mono puts the middle on both outputs, exactly, also after a switch")
{
    const auto a = noise (-25, 96000, 1), b = noise (-35, 96000, 2); auto middle = a; for (size_t i = 0; i < a.size(); ++i) middle[i] = float (0.5 * (double (a[i]) + double (b[i])));
    auto e = make ({ .channels = Engine::Channels::mono }), one = make ({}); auto l = a, r = b; run (e, l, &r); run (one, middle);
    CHECK (l == r); CHECK (l == middle);
    auto s = make ({}); l = a; r = b; float* io[] { l.data(), r.data() }; s.process (io, 2, 48000); s.set ({ .channels = Engine::Channels::mono }); float* rest[] { &l[48000], &r[48000] }; s.process (rest, 2, 48000);
    CHECK (std::equal (l.begin() + 48000 + 2100, l.end(), r.begin() + 48000 + 2100)); // 40 ms and some blocks later
    CHECK_FALSE (std::equal (l.begin(), l.begin() + 48000, r.begin()));
}

TEST_CASE ("Mid/Side is the model on the middle and on the difference, each with its own amount")
{
    // Calculated apart: the first channel gets (L + R) / 2, the second one (R - L) / 2, and (L - R) / 2. The last two aren't quite each other's opposite: the rectifier
    // can swing further on one half of the wave. So with left and right swapped, the sides change by a little, up to -55 dBFS here.
    const auto mode = Engine::Mode (GENERATE (0, 1, 3)); const auto [amount, side] = GENERATE (std::pair (1.0, 1.0), std::pair (0.0, 1.0), std::pair (0.7, 0.2)); const auto l = noise (-25, 30000, 1), r = noise (-32, 30000, 2);
    Sound mid (l.size()), difference (l.size()), reverse (l.size()); for (size_t i = 0; i < l.size(); ++i) { mid[i] = 0.5f * (l[i] + r[i]); difference[i] = 0.5f * (r[i] - l[i]); reverse[i] = -difference[i]; }
    auto a = l, b = r; auto e = make ({ .mode = mode, .channels = Engine::Channels::midSide, .amount = amount, .side = side }), m = make ({ .mode = mode, .amount = amount }), d = make ({ .mode = mode, .channels = Engine::Channels::dualMono, .amount = side });
    auto n = make ({ .mode = mode, .channels = Engine::Channels::dualMono, .amount = side }); Sound silent (l.size()), silent2 (l.size()); run (e, a, &b); run (m, mid); run (d, silent, &difference); run (n, silent2, &reverse);
    float worst = 0; for (size_t i = 0; i < l.size(); ++i) worst = std::max ({ worst, std::abs (a[i] - mid[i] + difference[i]), std::abs (b[i] - mid[i] - difference[i]) });
    CAPTURE (int (mode), amount, side); CHECK (worst < 1e-5f);

    auto x = r, y = l; auto swapped = make ({ .mode = mode, .channels = Engine::Channels::midSide, .amount = amount, .side = side }); run (swapped, x, &y);
    float other = 0; for (size_t i = 0; i < l.size(); ++i) other = std::max ({ other, std::abs (x[i] - mid[i] + reverse[i]), std::abs (y[i] - mid[i] - reverse[i]) });
    CHECK (other < 1e-5f);
}

TEST_CASE ("Side Amount only counts in Mid/Side")
{
    const auto channels = GENERATE (Engine::Channels::stereo, Engine::Channels::dualMono, Engine::Channels::mono); const auto l = noise (-25, 9000, 1), r = noise (-32, 9000, 2);
    auto a = l, b = r, c = l, d = r; auto with = make ({ .channels = channels, .side = 0.1 }), without = make ({ .channels = channels }); run (with, a, &b); run (without, c, &d); CHECK (a == c); CHECK (b == d);
}

TEST_CASE ("Changing to Mid/Side and back adds next to nothing on the way")
{
    // Without band signals the engine only delays, so whatever the switch does would show against an engine that never switches.
    const auto l = noise (-25, 30000, 1), r = noise (-32, 30000, 2); auto a = l, b = r, c = l, d = r; auto e = make ({ .amount = 0, .side = 0 }), never = make ({ .amount = 0 }); run (never, c, &d);
    for (size_t i = 0; i < a.size(); i += 100) { e.set ({ .channels = i / 700 % 2 == 1 ? Engine::Channels::midSide : Engine::Channels::dualMono, .amount = 0, .side = 0 }); float* io[] { &a[i], &b[i] }; e.process (io, 2, 100); }
    float worst = 0; for (size_t i = 0; i < a.size(); ++i) worst = std::max ({ worst, std::abs (a[i] - c[i]), std::abs (b[i] - d[i]) }); CHECK (worst < 2e-3f); // a switch without a ramp gives 8e-3
}

TEST_CASE ("Channel modes and auto gain change without a click, also during a change of model")
{
    auto e = make ({}); auto l = sine (200, -15, 2), r = sine (200, -40, 2);
    for (size_t i = 0; i < l.size(); i += 100)
    {
        using C = Engine::Channels; // 5000 samples are 104 ms
        if (i == 30000) e.set ({ .channels = C::dualMono });
        if (i == 35000) e.set ({ .channels = C::mono });
        if (i == 40000) e.set ({ .channels = C::stereo, .model = 1 });
        if (i == 45000) e.set ({ .channels = C::mono, .model = 1 });
        if (i == 50000) e.set ({ .channels = C::dualMono, .model = 1 });
        if (i == 55000) e.set ({ .channels = C::midSide, .model = 1, .side = 0.3 });
        if (i == 60000) e.set ({ .channels = C::dualMono, .model = 1, .autoGain = true });
        if (i == 80000) e.set ({ .channels = C::midSide, .model = 1 });
        if (i == 88000) e.set ({ .channels = C::mono });
        float* io[] { &l[i], &r[i] }; e.process (io, 2, 100);
    }
    CHECK (click (r) < -80); CHECK (click (l) < -80);
}

TEST_CASE ("Moving a control doesn't click")
{
    // A 200 Hz sine has nothing above 6 kHz, so what a steep difference filter lets through is the click.
    struct Move { const char* name; Engine::Controls from, to; };
    const auto m = GENERATE (Move { "mode", {}, { .mode = Engine::Mode::air } }, Move { "smooth", { .mode = Engine::Mode::air }, { .mode = Engine::Mode::airSmooth } }, Move { "presence to silk", { .mode = Engine::Mode::presence }, { .mode = Engine::Mode::silk } }, Move { "model", {}, { .model = 1 } }, Move { "amount", {}, { .amount = 0 } },
                             Move { "calibration", {}, { .calibration = 8 } }, Move { "output", {}, { .output = 0.1 } }, Move { "bypass", {}, { .bypass = true } });
    auto e = make (m.from); auto x = sine (200, -30, 2); Sound first (x.begin(), x.begin() + 48000), second (x.begin() + 48000, x.end());
    run (e, first); e.set (m.to); run (e, second); x = first; x.insert (x.end(), second.begin(), second.end());
    CAPTURE (m.name); CHECK (click (x) < -80); // Without smoothing these changes measure -44 to -75

    auto settled = make (m.to); auto y = sine (200, -30, 2); run (settled, y); // and it ends where that setting belongs
    CHECK_THAT (level (x), WithinAbs (level (y), 0.02));
}

TEST_CASE ("The controls can change in the middle of a change of model")
{
    auto e = make ({}); auto x = noise (-30, 48000);
    for (size_t i = 0; i + 100 <= x.size(); i += 100) { float* io[] { &x[i] }; e.set ({ .mode = Engine::Mode (i / 700 % 5), .model = int (i / 3000) % 2, .amount = double (i % 1100) / 1100 }); e.process (io, 1, 100); }
    for (const float v : x) REQUIRE (std::abs (v) < 1);
}

TEST_CASE ("Bad samples don't stay")
{
    auto e = make ({ .calibration = 16 }); Sound x (4800); const float bad[] { std::numeric_limits<float>::quiet_NaN(), std::numeric_limits<float>::infinity(), 1e30f, -1e30f };
    for (size_t i = 0; i < x.size(); ++i) x[i] = bad[i % 4];
    run (e, x); for (const float v : x) REQUIRE (std::isfinite (v));
    auto after = sine (1000, -30, 4); run (e, after);
    CHECK_THAT (level (after, 0.02), WithinAbs (-33.01 + gainDb ({ .calibration = 16 }, 1000, -30), 0.05));
}

TEST_CASE ("reset() forgets the sound and keeps the controls")
{
    const Engine::Controls c { .mode = Engine::Mode::air, .model = 1, .amount = 0.7 }; auto used = make ({}), fresh = make (c);
    auto x = noise (-10, 9000); run (used, x); used.set (c); used.reset();
    auto a = noise (-30, 9000, 3), b = a; run (used, a); run (fresh, b); CHECK (a == b);
}

TEST_CASE ("Controls that arrive after a restart, but before any sound, count from the first sample")
{
    // Hosts clear the plugin when playback or a render starts, and send the settings along with the first block.
    const Engine::Controls old { .mode = Engine::Mode::silk, .channels = Engine::Channels::mono, .model = 1, .amount = 0.2, .calibration = 4, .output = 0.5, .bypass = true };
    const Engine::Controls now { .mode = Engine::Mode::airSmooth, .channels = Engine::Channels::midSide, .amount = 0.9, .side = 0.3, .calibration = 0.5, .output = 2, .autoGain = true };
    const auto l = noise (-20, 24000), r = noise (-26, 24000, 2); auto a = l, b = r, c = l, d = r, f = l, g = r;
    auto expected = make (now); run (expected, a, &b);
    auto first = make (old); first.set (now); run (first, c, &d); CHECK (a == c); CHECK (b == d);
    auto again = make (old); Sound x = l, y = r; run (again, x, &y); again.reset(); again.set (now); run (again, f, &g); CHECK (a == f); CHECK (b == g);
}

TEST_CASE ("The loudness weighting is the one in ITU-R BS.1770")
{
    Weighting w; w.prepare (48000); // the standard's own numbers, for 48 kHz
    CHECK_THAT (w.shelf.b0, WithinAbs (1.53512485958697, 1e-9)); CHECK_THAT (w.shelf.b1, WithinAbs (-2.69169618940638, 1e-9)); CHECK_THAT (w.shelf.b2, WithinAbs (1.19839281085285, 1e-9));
    CHECK_THAT (w.shelf.a1, WithinAbs (-1.69065929318241, 1e-9)); CHECK_THAT (w.shelf.a2, WithinAbs (0.73248077421585, 1e-9));
    CHECK_THAT (w.high.a1, WithinAbs (-1.99004745483398, 1e-9)); CHECK_THAT (w.high.a2, WithinAbs (0.99007225036621, 1e-9));
}

namespace
{
double loudness (const Sound& x, size_t from) // weighted level, dB
{
    Weighting w; w.prepare (48000); double s = 0; for (size_t i = 0; i < x.size(); ++i) { const double y = w.process (double (x[i])); if (i >= from) s += y * y; } return 10 * std::log10 (s / double (x.size() - from));
}
}

TEST_CASE ("Auto gain makes the output as loud as the input in every mode, and leaves the balance alone")
{
    const auto mode = Engine::Mode (GENERATE (0, 1, 2, 3, 4)); const double dbfs = GENERATE (-50.0, -25.0); const size_t n = 6 * 48000, from = 4 * 48000; CAPTURE (int (mode), dbfs);
    const auto a = noise (dbfs, n, 1), b = noise (dbfs - 10, n, 2); auto l = a, r = b, pl = a, pr = b;
    auto on = make ({ .mode = mode, .autoGain = true }), off = make ({ .mode = mode }); run (on, l, &r); run (off, pl, &pr);
    const auto both = [&] (const Sound& x, const Sound& y) { return 10 * std::log10 (std::pow (10, loudness (x, from) / 10) + std::pow (10, loudness (y, from) / 10)); };
    CHECK (both (pl, pr) > both (a, b) + 0.5); // there is something to correct
    CHECK_THAT (both (l, r), WithinAbs (both (a, b), 0.2));
    CHECK_THAT (loudness (l, from) - loudness (r, from), WithinAbs (loudness (pl, from) - loudness (pr, from), 0.05));
}

TEST_CASE ("Auto gain holds in silence and follows a change of setting quickly")
{
    AutoGain g; g.prepare (48000); const auto x = noise (-30, 5 * 48000); double now = 1;
    const auto feed = [&] (size_t samples, double lift) { for (size_t i = 0; i < samples; ++i) { const double v = double (x[i]); now = g.process ({ v, 0 }, { lift * v, 0 }, true); } };
    feed (5 * 48000, 4); CHECK_THAT (now, WithinAbs (0.25, 1e-3));
    for (int i = 0; i < 20 * 48000; ++i) now = g.process ({}, {}, true);
    CHECK_THAT (now, WithinAbs (0.25, 1e-3));
    g.changed(); feed (72000, 1); CHECK_THAT (20 * std::log10 (now), WithinAbs (0, 1.5)); // 1.5 s after a setting took the lift away
}

TEST_CASE ("Auto gain doesn't pump: a loud burst after a quiet passage hardly moves it")
{
    // 100 ms, 20 dB louder, after 5 s. The lift differs by several dB between the two levels; the gain must not follow at once.
    const auto quiet = noise (-40, 5 * 48000, 4), burst = noise (-20, 4800, 5); auto on = make ({ .autoGain = true }), off = make ({}); auto a = quiet, b = quiet; run (on, a); run (off, b);
    auto c = burst, d = burst; run (on, c); run (off, d);
    const auto gainAt = [&] (long i) { return level (Sound (c.begin() + i, c.begin() + i + 1000), 1) - level (Sound (d.begin() + i, d.begin() + i + 1000), 1); };
    CHECK (std::abs (gainAt (3800) - gainAt (100)) < 1);
}

TEST_CASE ("Auto gain leaves Output alone, and is gone when switched off")
{
    auto e = make ({ .autoGain = true }), o = make ({ .output = 0.5, .autoGain = true }), never = make ({}); const auto x = noise (-30, 3 * 48000); auto a = x, b = x, c = x; run (e, a); run (o, b); run (never, c);
    CHECK_THAT (level (b) - level (a), WithinAbs (20 * std::log10 (0.5), 1e-3));
    e.set ({}); a = x; c = x; run (e, a); run (never, c); CHECK (std::equal (a.begin() + 72000, a.end(), c.begin() + 72000)); // 1.5 s later, to the last bit
}

TEST_CASE ("The calculated curve is what steady tones get, in every mode")
{
    const auto mode = GENERATE (Engine::Mode::full, Engine::Mode::air, Engine::Mode::airSmooth, Engine::Mode::presence, Engine::Mode::silk);
    const int model = GENERATE (0, 1); const double hz = GENERATE (60.0, 300.0, 1300.0, 3000.0, 6000.0, 12000.0), dbfs = GENERATE (-55.0, -35.0, -20.0), amount = GENERATE (1.0, 0.4);
    const Engine::Controls c { .mode = mode, .model = model, .amount = amount }; auto e = make (c), main = make ({ .mode = mode, .model = model, .amount = 0 });
    auto x = sine (hz, dbfs, 1), y = x; run (e, x); run (main, y);
    CAPTURE (int (mode), model, hz, dbfs, amount); CHECK_THAT (e.lift (c, hz), WithinAbs (level (x) - level (y), 0.35));
}

TEST_CASE ("In Mid/Side the curve is the middle's, and there is one for the sides")
{
    const Engine::Controls c { .channels = Engine::Channels::midSide, .amount = 1, .side = 0.3 }; auto e = make (c);
    auto l = sine (12000, -30, 1), r = l; for (auto& v : r) v *= 0.2f; run (e, l, &r); // middle -34.4 dBFS, sides -38
    const auto middle = make ({}), sides = make ({ .channels = Engine::Channels::dualMono, .amount = 0.3 }); auto m = middle, d = sides; auto a = sine (12000, -30 + 20 * std::log10 (0.6), 1), b = sine (12000, -30 + 20 * std::log10 (0.4), 1); Sound silent (b.size()); run (m, a); run (d, silent, &b);
    CHECK_THAT (e.lift (c, 12000, 0), WithinAbs (m.lift ({}, 12000), 0.02)); CHECK_THAT (e.lift (c, 12000, 1), WithinAbs (d.lift ({ .amount = 0.3 }, 12000, 1), 0.02));
}

TEST_CASE ("The curve for quiet sounds is the most a tone can get")
{
    const Engine::Controls c { .mode = GENERATE (Engine::Mode::full, Engine::Mode::airSmooth) }; auto e = make (c); const double hz = GENERATE (100.0, 1000.0, 12000.0), quiet = e.quietLift (c, hz);
    auto main = c; main.amount = 0; const double tone = gainDb (c, hz, -80) - gainDb (main, hz, -80);
    CHECK_THAT (tone, WithinAbs (quiet, 0.1)); CHECK_THAT (e.lift (c, hz), WithinAbs (quiet, 1e-4)); // before any sound
    if (c.mode == Engine::Mode::full || hz > 5000) CHECK (gainDb (c, hz, -30) - gainDb (main, hz, -30) < quiet - 1);
}

TEST_CASE ("Difference is what the bands add: with the input at Amount 0 it makes the whole")
{
    const auto mode = GENERATE (Engine::Mode::full, Engine::Mode::air, Engine::Mode::airSmooth, Engine::Mode::silk); const auto channels = GENERATE (Engine::Channels::stereo, Engine::Channels::midSide);
    const auto a = noise (-30, 24000), b = noise (-36, 24000, 2);
    const auto play = [&] (Engine::Controls c) { c.mode = mode; c.channels = channels; c.output = 0.7; auto e = make (c); auto l = a, r = b; run (e, l, &r); return std::pair (l, r); };
    const auto whole = play ({}), added = play ({ .difference = true }), main = play ({ .amount = 0, .side = 0 });
    float worst = 0; for (size_t i = 0; i < a.size(); ++i) worst = std::max ({ worst, std::abs (added.first[i] + main.first[i] - whole.first[i]), std::abs (added.second[i] + main.second[i] - whole.second[i]) });
    CHECK (worst < 1e-6f); CHECK (level (added.first) > -60);
}

TEST_CASE ("Difference is silent at Amount 0, pauses auto gain, and gives way to bypass")
{
    auto e = make ({ .amount = 0, .difference = true }); auto x = noise (-20, 24000); run (e, x); CHECK (level (x) < -200);
    auto plain = make ({ .difference = true }), matched = make ({ .autoGain = true, .difference = true }); auto y = noise (-40, 48000), z = y; run (plain, y); run (matched, z); CHECK (y == z);
    auto off = make ({ .difference = true, .bypass = true }), dry = make ({ .bypass = true }); y = z = noise (-20, 4800); run (off, y); run (dry, z); CHECK (y == z);
}

TEST_CASE ("Switching Difference doesn't click")
{
    const bool on = GENERATE (true, false); auto e = make ({ .difference = ! on }); auto x = sine (100, -20, 1); Sound first (x.begin(), x.begin() + 30000), rest (x.begin() + 30000, x.end());
    run (e, first); e.set ({ .difference = on }); run (e, rest); std::copy (first.begin(), first.end(), x.begin()); std::copy (rest.begin(), rest.end(), x.begin() + 30000); CHECK (click (x) < -90);
}

// Changes of the controls at exact samples, with the sound cut into blocks of any size in between, as a host does it.
namespace
{
struct Change { int at; std::function<void (Engine::Controls&)> make; };
std::array<Sound, 2> automated (Engine::Controls c, const std::vector<Change>& changes, int block, int length)
{
    std::array<Sound, 2> io { sine (1000, -4.4, double (length) / 48000), sine (3500, -34, double (length) / 48000) };
    auto e = make (c); size_t next = 0;
    for (int n = 0; n < length;)
    {
        while (next < changes.size() && changes[next].at <= n) changes[next++].make (c);
        int count = std::min (block, length - n);
        if (next < changes.size()) count = std::min (count, changes[next].at - n);
        e.set (c); float* part[2] { &io[0][size_t (n)], &io[1][size_t (n)] }; e.process (part, 2, count); n += count;
    }
    return io;
}
Change to (int at, Engine::Channels x) { return { at, [x] (Engine::Controls& c) { c.channels = x; } }; }
Change to (int at, int model) { return { at, [model] (Engine::Controls& c) { c.model = model; } }; }
const int blocks[] { 7, 16, 31, 32, 64, 127, 128, 255, 256, 257, 512, 1024, 2048 }; // against 1
void sameForEveryBlock (const Engine::Controls& c, const std::vector<Change>& changes, int length)
{
    const auto expected = automated (c, changes, 1, length);
    for (const int block : blocks) { CAPTURE (block); CHECK (automated (c, changes, block, length) == expected); }
}
}

TEST_CASE ("Every change of channel mode sounds the same in every block size, bit for bit")
{
    using C = Engine::Channels; const auto from = GENERATE (C::stereo, C::dualMono, C::mono, C::midSide), into = GENERATE (C::stereo, C::dualMono, C::mono, C::midSide);
    if (from == into) return;
    CAPTURE (int (from), int (into));
    sameForEveryBlock ({ .channels = from, .side = 0.5 }, { to (1500, into) }, 5000);
    sameForEveryBlock ({ .channels = from, .side = 0.5 }, { to (1500, into), to (1900, from), to (3511, into) }, 6500); // the first is interrupted, the second too
}

TEST_CASE ("Changes at the edges of blocks, and many in a row, sound the same in every block size")
{
    using C = Engine::Channels; const int at = GENERATE (255, 256, 257, 511, 513);
    sameForEveryBlock ({ .channels = C::dualMono }, { to (at, C::mono), to (at + 960, C::dualMono), to (at + 961, C::mono), to (at + 2879, C::midSide) }, 5000);
    std::vector<Change> many; for (int i = 0; i < 40; ++i) { many.push_back (to (at + 97 * i, i % 2 ? C::dualMono : C::mono)); many.push_back ({ at + 97 * i + 13, [i] (Engine::Controls& c) { c.amount = 0.025 * i; c.output = 1 - 0.01 * i; } }); }
    sameForEveryBlock ({ .channels = C::dualMono }, many, 6000);
}

TEST_CASE ("A change of model that waits for the one before starts at the same sample in every block size")
{
    sameForEveryBlock ({}, { to (1000, 1), to (3400, 0) }, 32000);
    sameForEveryBlock ({ .channels = Engine::Channels::dualMono, .model = 1 }, { to (1000, 0), to (3400, 1), to (9000, Engine::Channels::mono) }, 32000);
}

TEST_CASE ("Auto gain that is switched off, and on again, sounds the same in every block size")
{
    const auto automatic = [] (int at, bool on) { return Change { at, [on] (Engine::Controls& c) { c.autoGain = on; } }; };
    sameForEveryBlock ({ .autoGain = true }, { automatic (6000, false), automatic (45000, true) }, 52000); // off long enough to come to rest
}
