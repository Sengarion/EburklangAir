// SPDX-FileCopyrightText: 2026 Holtackers
// SPDX-License-Identifier: AGPL-3.0-only
#pragma once
#include "AutoGain.h"
#include "FittedConstants.h"
#include "Oversampler.h"

// Everything the plugin does to the sound, without a plugin framework: one or two channels, oversampling, the encoder,
// controls that move without clicks, and a bypass with the same delay. Only prepare() allocates.
namespace eburklangair::air
{
class Engine
{
public:
    // All bands; only 3 and 4; the same without the dip below them (Encoder::process, fill); only 3 and only 4, without a dip
    enum class Mode { full, air, airSmooth, presence, silk };
    // The compressors of both channels together; each alone, as the hardware; the middle of both on both outputs;
    // the middle and the difference instead of left and right, each alone. One channel ignores this.
    enum class Channels { stereo, dualMono, mono, midSide };
    struct Controls
    {
        Mode mode = Mode::full;
        Channels channels = Channels::stereo;
        int model = 0;           // 0: fitted362, 1: fitted363
        double amount = 1;       // 0 to 1, how much of the band signals is added; 1 as the hardware
        double side = 1;         // in midSide: the amount for the difference; amount is then for the middle
        double calibration = 1;  // gain into the model, taken out again after it
        double output = 1;       // gain at the end
        bool autoGain = false;   // the output as loud as the input, before output
        bool difference = false; // only what is added, without the input; pauses auto gain
        bool bypass = false;
    };
    static constexpr int most = 256; // samples worked on in one go

    void prepare (double fs)
    {
        factor = Oversampler::factorFor (fs);
        for (int m = 0; m < 2; ++m) for (auto& e : encoders[m]) e.prepare (fs * factor, models[m]);
        for (auto& o : over) o.prepare (factor, most);
        for (auto& d : dry) d.assign (size_t (latency() + most), 0);
        match.prepare (fs); ramp = std::max (1, int (0.02 * fs)); settle = std::max (1, int (0.25 * fs)); fade = std::max (1, int (0.05 * fs)); pace = float (1 / (0.01 * fs));
        reset();
    }
    // Forgets the sound so far. The controls jump to where they were going, and to any set() before the next sound: hosts send the settings
    // along with the first block.
    void reset() noexcept
    {
        for (auto& pair : encoders) for (auto& e : pair) e.reset();
        for (auto& o : over) o.reset();
        for (auto& d : dry) std::fill (d.begin(), d.end(), 0.0f);
        arrive(); fresh = true;
    }
    void set (const Controls& c) noexcept
    {
        const bool ms = c.channels == Channels::midSide; const auto b = bands (c.mode);
        lows.go (b.lows, ramp); band3.go (b.three, ramp); band4.go (b.four, ramp); filled.go (b.fill, ramp); direct.go (c.difference ? 0 : 1, ramp); amounts[0].go (c.amount, ramp); amounts[1].go (ms ? c.side : c.amount, ramp); turn.go (ms ? 1 : 0, ramp);
        drive.go (c.calibration, ramp); output.go (c.output, ramp); tie.go (c.channels == Channels::dualMono || ms ? 0 : 1, ramp); sum.go (c.channels == Channels::mono ? 1 : 0, ramp); bypass.go (c.bypass ? 1 : 0, ramp);
        wanted = c.model == 1 ? 1 : 0; matched = c.autoGain && ! c.difference;
        const std::array now { double (c.mode), double (c.channels), double (wanted), c.amount, ms ? c.side : 0, c.calibration };
        if (now != last) { last = now; match.changed(); }
        if (fresh) arrive();
    }
    int latency() const noexcept { return over[0].latency(); }

    // For a display: what a tone of that frequency gets at this moment, dB over the main path, with controls c. view() isn't safe during process(). Channel 1 is
    // the right one, or the sides in midSide. quietLift(): what very quiet sounds get. Without Output, Auto Gain and Bypass.
    struct View { int model = 0; std::array<Encoder::Gains, 2> gains {}; }; // the gain that each band of each channel has
    View view() const noexcept { return { model, { encoders[model][0].gains(), encoders[model][1].gains() } }; }
    static View quiet (int model) noexcept { const auto g = Encoder::quiet (models[model]); return { model, { g, g } }; }
    static double lift (const Controls& c, const View& v, double hz, int channel = 0) noexcept
    {
        const auto b = bands (c.mode); const double a = channel == 1 && c.channels == Channels::midSide ? c.side : c.amount;
        return Encoder::lift (models[v.model], v.gains[size_t (channel)], { a * b.lows, a * b.lows, a * b.three, a * b.four }, { a * b.fill * b.three, a * b.fill * b.four }, hz);
    }
    double lift (const Controls& c, double hz, int channel = 0) const noexcept { return lift (c, view(), hz, channel); }
    static double quietLift (const Controls& c, double hz, int channel = 0) noexcept { return lift (c, quiet (c.model == 1 ? 1 : 0), hz, channel); }

    void process (float* const* io, int channels, int count) noexcept // in place; one or two channels
    {
        if (count > 0) fresh = false;
        for (int done = 0; done < count; done += most)
        {
            float* part[2] { io[0] + done, channels > 1 ? io[1] + done : nullptr }; const int n = std::min (most, count - done);
            channels > 1 ? run<2> (part, n) : run<1> (part, n);
        }
    }

private:
    struct Bands { double lows, three, four, fill; };
    static Bands bands (Mode m) noexcept { return { m == Mode::full ? 1.0 : 0.0, m == Mode::silk ? 0.0 : 1.0, m == Mode::presence ? 0.0 : 1.0, m == Mode::full || m == Mode::air ? 0.0 : 1.0 }; }
    void arrive() noexcept
    {
        for (auto* r : { &lows, &band3, &band4, &filled, &direct, &amounts[0], &amounts[1], &drive, &output, &tie, &sum, &turn, &bypass }) { r->value = r->goal; r->left = 0; }
        model = wanted; moving = 0; copy.value = copy.goal = sum.goal; copy.left = 0; match.reset(); matching = matched;
    }
    struct Ramp
    {
        double value = 0, goal = 0, step = 0; int left = 0;
        void go (double to, int samples) noexcept { if (to < goal || to > goal) { goal = to; left = samples; step = (to - value) / samples; } }
        double next() noexcept { if (left > 0) value = --left == 0 ? goal : value + step; return value; }
    };

    template <int channels> void run (float* const* io, int n) noexcept
    {
        float* fast[channels]; const size_t delay = size_t (latency()), count = size_t (n);
        for (int c = 0; c < channels; ++c)
        {
            // Bad samples would stay in the filters forever. 60 dB over full scale is enough for anything else.
            for (int i = 0; i < n; ++i) { const float x = io[c][i]; io[c][i] = std::isfinite (x) ? std::clamp (x, -1000.0f, 1000.0f) : 0.0f; }
            std::memcpy (dry[c].data() + delay, io[c], count * sizeof (float));
        }
        if (channels == 2 && (sum.left > 0 || sum.value > 0))
            for (int i = 0; i < n; ++i)
            {
                const double mixed = sum.next(), l = double (io[0][i]), r = double (io[1][i]), m = mixed * 0.5 * (l + r);
                io[0][i] = float ((1 - mixed) * l + m); io[1][i] = float ((1 - mixed) * r + m);
            }
        for (int c = 0; c < channels; ++c) fast[c] = over[c].up (io[c], n);
        // A new model starts from silence, so it runs along unheard until its filters and gains have settled. Then it fades in.
        if (moving == 0 && wanted != model) { for (auto& e : encoders[1 - model]) e.reset(); moving = settle + fade; }
        for (int i = 0, j = 0; i < n; ++i)
        {
            const double lo = lows.next(), three = band3.next(), four = band4.next(), more = filled.next(), whole = direct.next(), in = drive.next();
            std::array<double, 4> use[2]; std::array<double, 2> fill[2];
            for (size_t c = 0; c < 2; ++c) { const double a = amounts[c].next(); use[c] = { a * lo, a * lo, a * three, a * four }; fill[c] = { a * more * three, a * more * four }; }
            const float together = channels == 2 ? float (tie.next()) : 0;
            const double back = 1 / (in * models[model].mainGain); // the main path comes out at 0 dB with both models
            // Left and right turn into (L + R) / 2 and (R - L) / 2, and back after the encoder, at the same sample. On the way there
            // only the filters' memory of the old direction is off, 48 dB below the signal.
            const double q = channels == 2 ? 0.5 * turn.next() : 0, p = 1 - q, undo = 1 / (p * p + q * q);
            const auto there = [&] (double* x) { if (q > 0) { const double l = x[0], r = x[1]; x[0] = p * l + q * r; x[1] = p * r - q * l; } };
            const auto home = [&] (double* y) { if (q > 0) { const double a = y[0], b = y[1]; y[0] = undo * (p * a - q * b); y[1] = undo * (q * a + p * b); } };
            double x[2] {}, y[2] {};
            if (moving == 0)
                for (int k = 0; k < factor; ++k, ++j)
                {
                    for (int c = 0; c < channels; ++c) x[c] = in * double (fast[c][j]);
                    there (x);
                    for (int c = 0; c < channels; ++c) y[c] = back * encoders[model][c].process (x[c], use[c], fill[c], whole);
                    home (y);
                    for (int c = 0; c < channels; ++c) fast[c][j] = float (y[c]);
                    if (together > 0) Encoder::link (encoders[model][0], encoders[model][1], together);
                }
            else
            {
                const double w = std::min (1.0, double (--moving) / fade), next = 1 / (in * models[1 - model].mainGain);
                for (int k = 0; k < factor; ++k, ++j)
                {
                    for (int c = 0; c < channels; ++c) x[c] = in * double (fast[c][j]);
                    there (x);
                    for (int c = 0; c < channels; ++c) y[c] = w * back * encoders[model][c].process (x[c], use[c], fill[c], whole) + (1 - w) * next * encoders[1 - model][c].process (x[c], use[c], fill[c], whole);
                    home (y);
                    for (int c = 0; c < channels; ++c) fast[c][j] = float (y[c]);
                    if (together > 0) for (auto& pair : encoders) Encoder::link (pair[0], pair[1], together);
                }
                for (int c = 0; c < channels; ++c) encoders[1 - model][c].follow (pace);
                if (moving == 0) model = 1 - model;
            }
            for (int c = 0; c < channels; ++c) encoders[model][c].follow (pace);
        }
        for (int c = 0; c < channels; ++c) over[c].down (io[c], n);
        // Once both encoders hear the middle, the second fades to the first: it remembers other sound for a while.
        copy.go (sum.value >= 1 ? 1 : 0, ramp);
        if (channels == 2 && (copy.left > 0 || copy.value > 0))
            for (int i = 0; i < n; ++i) { const double c = copy.next(); io[1][i] = float ((1 - c) * double (io[1][i]) + c * double (io[0][i])); }
        if (matched && ! matching) match.reset();
        matching = matched || ! match.idle();
        for (int i = 0; i < n; ++i)
        {
            const size_t k = size_t (i); double level = 1;
            if (matching) level = match.process ({ double (dry[0][k]), channels == 2 ? double (dry[1][k]) : 0 }, { double (io[0][i]), channels == 2 ? double (io[1][i]) : 0 }, matched);
            const double gain = level * output.next(), b = bypass.next();
            for (int c = 0; c < channels; ++c) io[c][i] = float ((1 - b) * gain * double (io[c][i]) + b * double (dry[c][k]));
        }
        for (int c = 0; c < channels; ++c) std::memmove (dry[c].data(), dry[c].data() + count, delay * sizeof (float));
    }

    static constexpr Params models[2] { fitted362, fitted363 };
    Encoder encoders[2][2]; // model, channel
    Oversampler over[2];
    std::vector<float> dry[2];
    Ramp lows { 1, 1 }, band3 { 1, 1 }, band4 { 1, 1 }, direct { 1, 1 }, filled, amounts[2] { { 1, 1 }, { 1, 1 } }, drive { 1, 1 }, output { 1, 1 }, tie { 1, 1 }, sum, copy, turn, bypass;
    AutoGain match; bool matched = false, matching = false; // wanted; at work
    bool fresh = true; // no sound since the last reset()
    std::array<double, 6> last {};
    float pace = 1;
    int factor = 1, ramp = 1, settle = 1, fade = 1, model = 0, wanted = 0, moving = 0;
};
}
