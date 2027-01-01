// SPDX-FileCopyrightText: 2026 Holtackers
// SPDX-License-Identifier: AGPL-3.0-only
// The plugin's engine for tools/listening/listening.py. The same code as in the plugin, without a host.
#include "dsp/Engine.h"
using E = eburklangair::air::Engine;
extern "C"
{
int engine_latency (double fs) { E e; e.prepare (fs); return e.latency(); }
// In place. channels: 1 or 2; link: Engine::Channels, for two channels
void engine_run (int mode, int link, int model, double amount, double side, double fs, int channels, float* l, float* r, int n)
{
    E e; e.set ({ .mode = E::Mode (mode), .channels = E::Channels (link), .model = model, .amount = amount, .side = side }); e.prepare (fs);
    float* io[] { l, r }; e.process (io, channels, n);
}
}
