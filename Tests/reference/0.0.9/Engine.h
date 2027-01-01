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
        for (int m = 0; m < 2; ++m) for (int c = 0; c < 2; ++c) encoders[m][c].prepare (fs * factor, c == 0 ? models[m] : seconds[m]);
        for (auto& o : over) o.prepare (factor, most);
        for (auto& d : dry) d.assign (size_t (latency() + most), 0);
        match.prepare (fs);
        ramp = std::max (1, int (0.02 * fs));
        settle = std::max (1, int (0.25 * fs));
        fade = std::max (1, int (0.05 * fs));
        pace = float (1 / (0.01 * fs));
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
        lows.go (b.lows, ramp);
        band3.go (b.three, ramp);
        band4.go (b.four, ramp);
        filled.go (b.fill, ramp);
        direct.go (c.difference ? 0 : 1, ramp);
        amounts[0].go (c.amount, ramp);
        amounts[1].go (ms ? c.side : c.amount, ramp);
        turn.go (ms ? 1 : 0, ramp);
        tie.go (c.channels == Channels::stereo ? 1 : 0, ramp); // in mono only the first is heard, and the second must not touch it
        sum.go (c.channels == Channels::mono ? 1 : 0, ramp);
        drive.go (c.calibration, ramp);
        output.go (c.output, ramp);
        bypass.go (c.bypass ? 1 : 0, ramp);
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
    static View quiet (int model) noexcept { return { model, { Encoder::quiet (models[model]), Encoder::quiet (seconds[model]) } }; }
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

    // The order of the work: clean input, mono sum, up to the model's rate, encoder, down again, mono copy, auto gain and output, bypass. Everything that starts
    // or ends does so at its own sample, never at the edge of a chunk: the same sound comes out whatever the host's block size.
    template <int channels> void run (float* const* io, int n) noexcept
    {
        for (int c = 0; c < channels; ++c) clean (io[c], dry[c].data() + latency(), n);
        const int joined = channels == 2 ? sumToMono (io, n) : n;
        float* fast[channels];
        for (int c = 0; c < channels; ++c) fast[c] = over[c].up (io[c], n);
        encode<channels> (fast, n);
        for (int c = 0; c < channels; ++c) over[c].down (io[c], n);
        if (channels == 2) copyMono (io, n, joined);
        finish<channels> (io, n);
        for (int c = 0; c < channels; ++c) std::memmove (dry[c].data(), dry[c].data() + n, size_t (latency()) * sizeof (float));
    }

    // Bad samples would stay in the filters forever. 60 dB over full scale is enough for anything else.
    static void clean (float* x, float* kept, int n) noexcept
    {
        for (int i = 0; i < n; ++i) x[i] = std::isfinite (x[i]) ? std::clamp (x[i], -1000.0f, 1000.0f) : 0.0f;
        std::memcpy (kept, x, size_t (n) * sizeof (float));
    }

    // Mono puts the middle on both channels. Returns the first sample at which both are the middle and nothing else, n if there is none.
    int sumToMono (float* const* io, int n) noexcept
    {
        if (sum.left == 0 && sum.value <= 0) return n;
        int joined = n;
        for (int i = 0; i < n; ++i)
        {
            const double mixed = sum.next(), l = double (io[0][i]), r = double (io[1][i]), middle = mixed * 0.5 * (l + r);
            io[0][i] = float ((1 - mixed) * l + middle);
            io[1][i] = float ((1 - mixed) * r + middle);
            if (mixed >= 1) joined = std::min (joined, i);
        }
        return joined; // within a chunk the sum only goes one way, so from here on it stays
    }

    // Once both encoders hear the middle, the second fades to the first: it remembers other sound for a while.
    void copyMono (float* const* io, int n, int joined) noexcept
    {
        if (joined == n && copy.left == 0 && copy.value <= 0) return;
        for (int i = 0; i < n; ++i)
        {
            copy.go (i >= joined ? 1 : 0, ramp);
            const double c = copy.next();
            io[1][i] = float ((1 - c) * double (io[1][i]) + c * double (io[0][i]));
        }
    }

    // Left and right turn into (L + R) / 2 and (R - L) / 2, and back after the encoder, at the same sample. On the way there
    // only the filters' memory of the old direction is off, 48 dB below the signal.
    struct Turn
    {
        explicit Turn (double done) noexcept : q (0.5 * done), p (1 - q), undo (1 / (p * p + q * q)) {} // 0: left and right, 1: middle and sides
        void there (double* x) const noexcept { if (q > 0) { const double l = x[0], r = x[1]; x[0] = p * l + q * r; x[1] = p * r - q * l; } }
        void back (double* y) const noexcept { if (q > 0) { const double a = y[0], b = y[1]; y[0] = undo * (p * a - q * b); y[1] = undo * (q * a + p * b); } }
        double q, p, undo;
    };

    // How much of each band the controls ask for at one sample, for both channels
    struct Use { std::array<double, 4> bands[2]; std::array<double, 2> fill[2]; double direct; };
    Use nextUse() noexcept
    {
        const double low = lows.next(), three = band3.next(), four = band4.next(), more = filled.next();
        Use u; u.direct = direct.next();
        for (size_t c = 0; c < 2; ++c)
        {
            const double a = amounts[c].next();
            u.bands[c] = { a * low, a * low, a * three, a * four };
            u.fill[c] = { a * more * three, a * more * four };
        }
        return u;
    }

    template <int channels> void encode (float* const* fast, int n) noexcept
    {
        for (int i = 0; i < n; ++i)
        {
            // A new model starts from silence, so it runs along unheard until its filters and gains have settled. Then it fades in.
            if (moving == 0 && wanted != model) { for (auto& e : encoders[1 - model]) e.reset(); moving = settle + fade; }
            const Use use = nextUse();
            const double in = drive.next();
            const float together = channels == 2 ? float (tie.next()) : 0;
            const Turn sides (channels == 2 ? turn.next() : 0);
            float* now[channels]; for (int c = 0; c < channels; ++c) now[c] = fast[c] + i * factor;
            if (moving == 0) encodeOne<channels> (now, use, sides, in, together);
            else
            {
                --moving;
                encodeBoth<channels> (now, use, sides, in, together, std::min (1.0, double (moving) / fade));
                for (int c = 0; c < channels; ++c) encoders[1 - model][c].follow (pace);
                if (moving == 0) model = 1 - model;
            }
            for (int c = 0; c < channels; ++c) encoders[model][c].follow (pace);
        }
    }

    // One sample of the host is factor samples here. The main path comes out at 0 dB with both models.
    template <int channels> void encodeOne (float* const* fast, const Use& use, const Turn& sides, double in, float together) noexcept
    {
        auto& now = encoders[model]; const double level = 1 / (in * models[model].mainGain);
        for (int k = 0; k < factor; ++k)
        {
            double x[2] {}, y[2] {};
            for (int c = 0; c < channels; ++c) x[c] = in * double (fast[c][k]);
            sides.there (x);
            for (int c = 0; c < channels; ++c) y[c] = level * now[c].process (x[c], use.bands[c], use.fill[c], use.direct);
            sides.back (y);
            for (int c = 0; c < channels; ++c) fast[c][k] = float (y[c]);
            if (together > 0) Encoder::link (now[0], now[1], together);
        }
    }

    // The same during a change of model: old is how much is still heard of the model that goes.
    template <int channels> void encodeBoth (float* const* fast, const Use& use, const Turn& sides, double in, float together, double old) noexcept
    {
        auto &goes = encoders[model], &comes = encoders[1 - model];
        const double levelGoes = 1 / (in * models[model].mainGain), levelComes = 1 / (in * models[1 - model].mainGain);
        for (int k = 0; k < factor; ++k)
        {
            double x[2] {}, y[2] {};
            for (int c = 0; c < channels; ++c) x[c] = in * double (fast[c][k]);
            sides.there (x);
            for (int c = 0; c < channels; ++c)
                y[c] = old * levelGoes * goes[c].process (x[c], use.bands[c], use.fill[c], use.direct)
                     + (1 - old) * levelComes * comes[c].process (x[c], use.bands[c], use.fill[c], use.direct);
            sides.back (y);
            for (int c = 0; c < channels; ++c) fast[c][k] = float (y[c]);
            if (together > 0) for (auto& pair : encoders) Encoder::link (pair[0], pair[1], together);
        }
    }

    template <int channels> void finish (float* const* io, int n) noexcept
    {
        if (matched && ! matching) { match.reset(); matching = true; }
        for (int i = 0; i < n; ++i)
        {
            double level = 1;
            if (matching)
            {
                level = match.process ({ double (dry[0][size_t (i)]), channels == 2 ? double (dry[1][size_t (i)]) : 0 }, { double (io[0][i]), channels == 2 ? double (io[1][i]) : 0 }, matched);
                matching = matched || ! match.idle(); // switched off, it works until it is back at 0 dB
            }
            const double gain = level * output.next(), b = bypass.next();
            for (int c = 0; c < channels; ++c) io[c][i] = float ((1 - b) * gain * double (io[c][i]) + b * double (dry[c][size_t (i)]));
        }
    }

    // As in the hardware, the second channel is a little different: in the strength of its bands and in how fast they come back. It is the right one, or the
    // sides in midSide. Mono and a single channel only use the first. What both share stays equal: the main path, and where
    // the gates start, because Stereo links them (tools/fit/parameters.py, SECOND).
    static constexpr Params models[2] { fitted362, fitted363 }, seconds[2] { second362, second363 };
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
