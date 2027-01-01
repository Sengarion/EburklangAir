// SPDX-FileCopyrightText: 2026 Holtackers
// SPDX-License-Identifier: AGPL-3.0-only
// Lets the Python fitting tools run the very same model as the plugin will. q is Params, field by field.
#include "../../Source/dsp/Encoder.h"
#include <cstring>
extern "C" void air_run (const double* q, const double* use, double fs, const double* x, double* y, long n)
{
    eburklangair::air::Params p; static_assert (sizeof (p) == 34 * sizeof (double)); std::memcpy (&p, q, sizeof (p));
    eburklangair::air::Encoder e; e.prepare (fs, p);
    for (long i = 0; i < n; ++i) y[i] = e.process (x[i], { use[0], use[1], use[2], use[3] });
}
