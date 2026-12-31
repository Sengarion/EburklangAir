// SPDX-FileCopyrightText: 2026 Holtackers
// SPDX-License-Identifier: AGPL-3.0-only
// Lets the Python fitting tools run the very same model as the plugin will.
#include "../../Source/dsp/Encoder.h"
extern "C" void air_run (const double* q, const double* use, double fs, const double* x, double* y, long n)
{
    lustre::air::Params p;
    p.mainGain = q[0];
    for (size_t b = 0; b < 4; ++b) { p.weight[b] = q[1 + b]; p.sense[b] = q[5 + b]; }
    p.pinch = q[9]; p.fet = q[10]; p.soft = q[11]; p.clip = q[12]; p.up = q[13]; p.down = q[14];
    p.upOhms = q[15]; p.downOhms = q[16]; p.hold = q[17];
    lustre::air::Encoder e; e.prepare (fs, p);
    for (long i = 0; i < n; ++i) y[i] = e.process (x[i], { use[0], use[1], use[2], use[3] });
}
