// SPDX-FileCopyrightText: 2026 Holtackers
// SPDX-License-Identifier: AGPL-3.0-only
#include "Render.h"
#include <algorithm>
#include <array>
#include <cmath>
#include <complex>
#include <cstddef>
#include <cstring>
#define air air009 // the namespace, so that the linker can't mix the versions up
#include "0.0.9/Engine.h"
#undef air

void renderAsIn009 (const Setting& s, double fs, std::vector<float>& l, std::vector<float>* r)
{
    using E = eburklangair::air009::Engine; E e;
    e.set ({ .mode = E::Mode (s.mode), .channels = E::Channels (s.channels), .model = s.model, .amount = s.amount, .side = s.side, .calibration = s.calibration, .autoGain = s.autoGain });
    e.prepare (fs); float* io[] { l.data(), r ? r->data() : nullptr }; e.process (io, r ? 2 : 1, int (l.size()));
}
