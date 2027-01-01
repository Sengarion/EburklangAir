// SPDX-FileCopyrightText: 2026 Holtackers
// SPDX-License-Identifier: AGPL-3.0-only
// What changed against the released 0.0.8 (one set of numbers for both channels) and 0.0.9 (another second channel in Modern), and what must not have changed. A later change of the sound is allowed to break these tests:
// then take the newest release as the reference, and write down in the release text what differs.
#include "../reference/Render.h"
#include "dsp/Engine.h"
#include <catch2/catch_test_macros.hpp>
#include <catch2/generators/catch_generators.hpp>
#include <random>

using E = eburklangair::air::Engine; using Sound = std::vector<float>;
namespace
{
enum { stereo, dualMono, mono, midSide };
static_assert (int (E::Channels::stereo) == stereo && int (E::Channels::dualMono) == dualMono && int (E::Channels::mono) == mono && int (E::Channels::midSide) == midSide);

void renderNow (const Setting& s, double fs, Sound& l, Sound* r)
{
    E e; e.set ({ .mode = E::Mode (s.mode), .channels = E::Channels (s.channels), .model = s.model, .amount = s.amount, .side = s.side, .calibration = s.calibration, .autoGain = s.autoGain });
    e.prepare (fs); float* io[] { l.data(), r ? r->data() : nullptr }; e.process (io, r ? 2 : 1, int (l.size()));
}
Sound noise (double fs, unsigned seed, float gain = 1) // 0.6 s whose level jumps by up to 34 dB, so that the compressors rise and recover
{
    std::mt19937 random (seed); std::normal_distribution<float> d; Sound x (size_t (0.6 * fs)); const size_t part = size_t (0.1 * fs);
    for (size_t i = 0; i < x.size(); ++i) { const size_t k = i / part; x[i] = gain * d (random) * std::pow (10.0f, (k % 2 ? -46.0f : -12.0f - 4 * float (k % 5)) / 20); }
    return x;
}
Sound times (Sound x, float gain) { for (auto& v : x) v *= gain; return x; }
struct Pair { Sound l, r; };
struct Both { Pair now, before; };
Both render (const Setting& s, double fs, const Pair& in) { Both b { in, in }; renderNow (s, fs, b.now.l, &b.now.r); renderAsIn008 (s, fs, b.before.l, &b.before.r); return b; }
double apart (const Sound& a, const Sound& b) // the error signal in dB against b
{
    double e = 0, p = 1e-30; for (size_t i = 0; i < a.size(); ++i) { const double d = double (a[i]) - double (b[i]); e += d * d; p += double (b[i]) * double (b[i]); }
    return 10 * std::log10 (e / p + 1e-30);
}
double louder (const Sound& a, const Sound& b) { double p = 1e-30, q = 1e-30; for (size_t i = 0; i < a.size(); ++i) { p += double (a[i]) * double (a[i]); q += double (b[i]) * double (b[i]); } return 10 * std::log10 (p / q); }
}

TEST_CASE ("Against 0.0.8: one channel and Mono are the same, bit for bit", "[version]")
{
    const double fs = GENERATE (44100.0, 48000.0, 96000.0, 192000.0); const int model = GENERATE (0, 1), mode = GENERATE (0, 1, 2, 3, 4); const bool match = mode == 1; CAPTURE (fs, model, mode);
    const Pair in { noise (fs, 1), noise (fs, 2, 0.3f) };
    for (int channels : { int (stereo), int (dualMono), int (mono) }) { auto a = in.l, b = in.l; const Setting s { .mode = mode, .channels = channels, .model = model, .autoGain = match }; renderNow (s, fs, a, nullptr); renderAsIn008 (s, fs, b, nullptr); CHECK ((a == b)); CHECK ((a != in.l)); }
    const auto b = render ({ .mode = mode, .channels = mono, .model = model, .autoGain = match }, fs, in);
    CHECK ((b.now.l == b.before.l)); CHECK ((b.now.r == b.before.r)); CHECK ((b.now.l == b.now.r));
}

TEST_CASE ("Against 0.0.8: in Dual Mono the first channel is the same, bit for bit, and the second is a little different", "[version]")
{
    const double fs = GENERATE (44100.0, 48000.0, 96000.0, 192000.0); const int model = GENERATE (0, 1), mode = GENERATE (0, 1, 2, 3, 4); CAPTURE (fs, model, mode);
    for (const auto& in : { Pair { noise (fs, 1), noise (fs, 2, 0.3f) }, Pair { noise (fs, 1, 0.1f), noise (fs, 2) }, Pair { noise (fs, 1), times (noise (fs, 1), -1) } })
    {
        const auto b = render ({ .mode = mode, .channels = dualMono, .model = model }, fs, in);
        CHECK ((b.now.l == b.before.l)); CHECK ((b.now.r != b.before.r)); CHECK (apart (b.now.r, b.before.r) < -30); CHECK (std::abs (louder (b.now.r, b.before.r)) < 0.2);
    }
}

TEST_CASE ("Against 0.0.8: in Stereo the left channel changes too, but only where the right one's encoder leads the link", "[version]")
{
    const double fs = GENERATE (44100.0, 48000.0, 96000.0, 192000.0); const int model = GENERATE (0, 1), mode = GENERATE (0, 1, 2, 3, 4); CAPTURE (fs, model, mode);
    const auto x = noise (fs, 1); const Setting s { .mode = mode, .channels = stereo, .model = model };
    const auto little = [] (const Both& b) { CHECK (apart (b.now.l, b.before.l) < -40); CHECK (apart (b.now.r, b.before.r) < -40); CHECK (std::abs (louder (b.now.l, b.before.l)) < 0.05); CHECK (std::abs (louder (b.now.r, b.before.r)) < 0.05); };
    SECTION ("right quieter: the left one leads and stays as it was") { const auto b = render (s, fs, { x, times (x, 0.5f) }); CHECK (apart (b.now.l, b.before.l) < -100); CHECK ((b.now.r != b.before.r)); little (b); }
    SECTION ("left quieter: both change a little") { const auto b = render (s, fs, { noise (fs, 2, 0.1f), x }); CHECK ((b.now.l != b.before.l)); CHECK ((b.now.r != b.before.r)); little (b); }
    SECTION ("opposite polarity: both may change a little") { const auto b = render (s, fs, { x, times (x, -1) }); CHECK ((b.now.r != b.before.r)); little (b); }
    // Modern: the silent encoder rests a trace higher than the busy one while that recovers. Rounding, -125 to -150 dB.
    SECTION ("sound only on the left: the same, in Vintage bit for bit") { const auto b = render (s, fs, { x, times (x, 0) }); if (model == 0) CHECK ((b.now.l == b.before.l)); CHECK (apart (b.now.l, b.before.l) < -115); CHECK ((b.now.r == b.before.r)); }
}

TEST_CASE ("Against 0.0.8: in Mid/Side the middle is the same and only the sides change", "[version]")
{
    const double fs = GENERATE (44100.0, 48000.0, 96000.0, 192000.0); const int model = GENERATE (0, 1), mode = GENERATE (0, 1, 2, 3, 4); CAPTURE (fs, model, mode);
    const auto x = noise (fs, 1); const Setting s { .mode = mode, .channels = midSide, .model = model, .side = 0.7 };
    SECTION ("without sides nothing changes, bit for bit") { const auto b = render (s, fs, { x, x }); CHECK ((b.now.l == b.before.l)); CHECK ((b.now.r == b.before.r)); CHECK ((b.now.l == b.now.r)); }
    SECTION ("with opposite polarity there are only sides") { const auto b = render (s, fs, { x, times (x, -1) }); CHECK ((b.now.l != b.before.l)); CHECK ((b.now.r == times (b.now.l, -1))); CHECK (apart (b.now.l, b.before.l) < -30); }
    SECTION ("any other sound: the middle keeps its value but for rounding")
    {
        const auto b = render (s, fs, { x, noise (fs, 2, 0.3f) }); const auto middle = [] (const Pair& p) { Sound m (p.l.size()); for (size_t i = 0; i < m.size(); ++i) m[i] = 0.5f * (p.l[i] + p.r[i]); return m; };
        CHECK (apart (middle (b.now), middle (b.before)) < -130); CHECK ((b.now.l != b.before.l)); CHECK ((b.now.r != b.before.r)); CHECK (apart (b.now.l, b.before.l) < -30);
    }
}

TEST_CASE ("Against 0.0.9: Vintage is the same in every mode, bit for bit", "[version]")
{
    const double fs = GENERATE (44100.0, 48000.0, 96000.0, 192000.0); const int mode = GENERATE (0, 1, 2, 3, 4), channels = GENERATE (int (stereo), int (dualMono), int (mono), int (midSide)); CAPTURE (fs, mode, channels);
    const Setting s { .mode = mode, .channels = channels, .side = 0.7 }; Pair now { noise (fs, 1), noise (fs, 2, 0.3f) }, before = now;
    renderNow (s, fs, now.l, &now.r); renderAsIn009 (s, fs, before.l, &before.r); CHECK ((now.l == before.l)); CHECK ((now.r == before.r));
}

TEST_CASE ("Against 0.0.9: in Modern only the second channel is different, and by little", "[version]")
{
    const double fs = GENERATE (44100.0, 48000.0, 96000.0, 192000.0); const int mode = GENERATE (0, 1, 2, 3, 4); CAPTURE (fs, mode);
    for (int channels : { int (stereo), int (dualMono), int (mono), int (midSide) })
    {
        CAPTURE (channels); const Setting s { .mode = mode, .channels = channels, .model = 1 }; const Pair in { noise (fs, 1), noise (fs, 2, 0.3f) };
        auto one = in.l, oneBefore = in.l; renderNow (s, fs, one, nullptr); renderAsIn009 (s, fs, oneBefore, nullptr); CHECK ((one == oneBefore));
        Pair now = in, before = in; renderNow (s, fs, now.l, &now.r); renderAsIn009 (s, fs, before.l, &before.r);
        if (channels == dualMono || channels == mono) CHECK ((now.l == before.l));
        if (channels == mono) CHECK ((now.r == before.r)); else { CHECK ((now.r != before.r)); CHECK (apart (now.r, before.r) < -30); CHECK (std::abs (louder (now.r, before.r)) < 0.2); }
    }
}
