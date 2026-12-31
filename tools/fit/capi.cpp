// SPDX-FileCopyrightText: 2026 Holtackers
// SPDX-License-Identifier: AGPL-3.0-only
// Lets the Python fitting tools run the very same model as the plugin will.
#include "../../Source/dsp/Encoder.h"
extern "C" void air_run (const double* q, const double* use, double fs, const double* x, double* y, long n)
{
    lustre::air::Params p;
    p.mainGain = q[0];
    for (size_t b = 0; b < 4; ++b) { p.weight[b] = q[1 + b]; p.sense[b] = q[5 + b]; }
    p.fet = q[9]; p.pinch = q[10]; p.clip = q[11];
    p.release1 = { q[12], q[13] }; p.smooth2 = { q[14], q[15] };
    p.attack1 = q[16]; p.upStart = q[17]; p.upGain = q[18]; p.downStart = q[19]; p.downGain = q[20];
    lustre::air::Encoder e; e.prepare (fs, p);
    for (long i = 0; i < n; ++i) y[i] = e.process (x[i], { use[0], use[1], use[2], use[3] });
}
