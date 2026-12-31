// SPDX-FileCopyrightText: 2026 Holtackers
// SPDX-License-Identifier: AGPL-3.0-only
#pragma once
#include <cmath>
#include <cstddef>
#include <cstring>
#include <vector>

// Linear-phase oversampling to 176.4 kHz or more: 4x at 44.1 and 48 kHz, 2x at 88.2 and 96 kHz, nothing above.
// Why that rate: docs/ARCHITECTURE.md. Half-band filters (windowed sinc, Kaiser), flat to 20 kHz; what they let through
// of images and folded sound below 20 kHz is 90 dB down. One mono channel, no framework. Only prepare() allocates.
namespace eburklangair::air
{
class HalfBand // one direction of a 2x stage
{
public:
    // half: taps with work on them, a multiple of 8, and also the delay at the higher rate. most: samples per call at the lower rate.
    void prepare (int half, double beta, int most)
    {
        length = size_t (half); taps.resize (length); double sum = 0.5;
        const auto bessel = [] (double x) { double s = 1, t = 1; for (int k = 1; k < 40; ++k) s += t *= (0.5 * x / k) * (0.5 * x / k); return s; };
        std::vector<double> h (length);
        for (size_t k = 0; k < length; ++k)
        {
            const double i = 2 * double (k) + 1 - half, t = 0.5 * 3.141592653589793 * i, r = i / (half + 1);
            sum += h[k] = 0.5 * std::sin (t) / t * bessel (beta * std::sqrt (1 - r * r)) / bessel (beta);
        }
        for (size_t k = 0; k < length; ++k) taps[k] = float (h[k] / sum);
        middle = float (0.5 / sum);
        line.assign (length + size_t (most) + 16, 0); other.assign (length / 2 + size_t (most), 0);
    }
    void reset() noexcept { line.assign (line.size(), 0); other.assign (other.size(), 0); }

    void up (const float* in, float* out, int count) noexcept // count in, 2 count out
    {
        const size_t n = size_t (count);
        for (size_t i = 0; i < n; ++i) line[length - 1 + i] = 2 * in[i];
        filter (n, [&] (size_t i, float y) { out[2 * i] = middle * line[length / 2 - 1 + i]; out[2 * i + 1] = y; });
        keep (line, n, length - 1);
    }
    void down (const float* in, float* out, int count) noexcept // 2 count in, count out
    {
        const size_t n = size_t (count);
        for (size_t i = 0; i < n; ++i) { line[length + i] = in[2 * i + 1]; other[length / 2 + i] = in[2 * i]; }
        filter (n, [&] (size_t i, float y) { out[i] = y + middle * other[i]; });
        keep (line, n, length); keep (other, n, length / 2);
    }

private:
    using Vec = float __attribute__ ((vector_size (16)));
    static Vec load (const float* p) noexcept { Vec v; std::memcpy (&v, p, sizeof v); return v; }

    template <typename Store> void filter (size_t n, Store&& store) const noexcept
    {
        for (size_t i = 0; i < n; i += 16) // sixteen outputs at a time; the taps are symmetric
        {
            Vec y[4] {}; const float *first = &line[i], *last = first + length - 1;
            for (size_t k = 0; k < length / 2; ++k)
                for (size_t v = 0; v < 4; ++v) y[v] += taps[k] * (load (first + k + 4 * v) + load (last - k + 4 * v));
            for (size_t j = 0; j < 16 && i + j < n; ++j) store (i + j, y[j / 4][j % 4]); // a short block uses only some of them
        }
    }
    static void keep (std::vector<float>& v, size_t used, size_t past) noexcept { std::memmove (v.data(), v.data() + used, past * sizeof (float)); }

    size_t length = 0; float middle = 0;
    std::vector<float> taps, line, other;
};

class Oversampler
{
public:
    static int factorFor (double fs) noexcept { return fs < 70e3 ? 4 : fs < 140e3 ? 2 : 1; }

    void prepare (int newFactor, int most)
    {
        factor = newFactor;
        for (int s = 0; s < 2; ++s)
        {
            const int rate = 1 << s, half = s == 0 ? 64 : 16; const double beta = s == 0 ? 9 : 10;
            ups[s].prepare (half, beta, most * rate); downs[s].prepare (half, beta, most * rate); buffer[s].assign (size_t (2 * most * rate), 0);
        }
    }
    void reset() noexcept { for (int s = 0; s < 2; ++s) { ups[s].reset(); downs[s].reset(); } }

    // Whole samples at the input's rate from input to output
    int latency() const noexcept { return factor == 4 ? 64 + 8 : factor == 2 ? 64 : 0; }

    // Returns factor * count samples to work on in place. down() then writes count samples to out, which may be in.
    // Two steps, so that a caller can run both channels' encoders in one loop: 40 % faster than one after the other.
    float* up (const float* in, int count) noexcept
    {
        if (factor == 1) { std::memcpy (buffer[0].data(), in, size_t (count) * sizeof (float)); return buffer[0].data(); }
        ups[0].up (in, buffer[0].data(), count); if (factor == 2) return buffer[0].data();
        ups[1].up (buffer[0].data(), buffer[1].data(), 2 * count); return buffer[1].data();
    }
    void down (float* out, int count) noexcept
    {
        if (factor == 1) { std::memcpy (out, buffer[0].data(), size_t (count) * sizeof (float)); return; }
        if (factor == 4) downs[1].down (buffer[1].data(), buffer[0].data(), 2 * count);
        downs[0].down (buffer[0].data(), out, count);
    }

private:
    int factor = 1;
    HalfBand ups[2], downs[2];
    std::vector<float> buffer[2];
};
}
