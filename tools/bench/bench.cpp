// SPDX-FileCopyrightText: 2026 Holtackers
// SPDX-License-Identifier: AGPL-3.0-only
// Time for two channels of noise, as the share of one processor core that real time takes. Best of several runs.
#include "dsp/Engine.h"
#include <chrono>
#include <cstdio>
#include <random>

using namespace eburklangair::air;
int main()
{
    constexpr int length = 1 << 17, block = 256;
    std::vector<float> in[2], out[2]; std::mt19937 random (1); std::normal_distribution<float> noise (0, 0.1f);
    for (int c = 0; c < 2; ++c) { in[c].resize (length); out[c].resize (length); for (auto& x : in[c]) x = noise (random); }
    const auto time = [] (auto&& work)
    {
        double best = 1e9;
        for (int r = 0; r < 15; ++r) { const auto t = std::chrono::steady_clock::now(); work(); best = std::min (best, std::chrono::duration<double> (std::chrono::steady_clock::now() - t).count()); }
        return best;
    };
    double check = 0;
    for (const double fs : { 44100.0, 96000.0, 192000.0 })
    {
        const int factor = Oversampler::factorFor (fs); Oversampler over[2]; Encoder encoder[2];
        for (int c = 0; c < 2; ++c) { over[c].prepare (factor, block); encoder[c].prepare (fs * factor, fitted362); }
        const auto chain = [&] (bool encode)
        {
            for (int i = 0; i < length; i += block)
            {
                float *l = over[0].up (&in[0][size_t (i)], block), *r = over[1].up (&in[1][size_t (i)], block);
                if (encode) for (int k = 0; k < factor * block; ++k) { l[k] = float (encoder[0].process (double (l[k]), { 1, 1, 1, 1 })); r[k] = float (encoder[1].process (double (r[k]), { 1, 1, 1, 1 })); }
                for (int c = 0; c < 2; ++c) over[c].down (&out[c][size_t (i)], block);
            }
            check += double (out[0][100]);
        };
        const double seconds = length / fs, all = time ([&] { chain (true); }), alone = time ([&] { chain (false); });
        std::printf ("%6.1f kHz, %dx: %.2f%% of a core for stereo, of which oversampling %.2f%%\n", fs / 1000, factor, 100 * all / seconds, 100 * alone / seconds);
        Engine engine; engine.prepare (fs);
        const double whole = time ([&] { for (int i = 0; i < length; i += block) { for (int c = 0; c < 2; ++c) std::copy_n (&in[c][size_t (i)], block, &out[c][size_t (i)]); float* io[] { &out[0][size_t (i)], &out[1][size_t (i)] }; engine.process (io, 2, block); } });
        std::printf ("               the plugin's engine %.2f%%\n", 100 * whole / seconds);
    }
    return std::isfinite (check) ? 0 : 1;
}
