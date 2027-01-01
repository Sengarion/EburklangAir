// SPDX-FileCopyrightText: 2026 Holtackers
// SPDX-License-Identifier: AGPL-3.0-only
#pragma once
#include <vector>

// Render with the sound code of 0.0.8 and 0.0.9, kept unchanged in Tests/reference (public commits e75df51 and 1ea401e). Each is compiled on its own and
// under another name, so that all versions can run in one test. The numbers are those of the enums in Engine.h. Without r: one channel.
struct Setting { int mode = 0, channels = 0, model = 0; double amount = 1, side = 1, calibration = 1; bool autoGain = false; };
void renderAsIn008 (const Setting&, double fs, std::vector<float>& l, std::vector<float>* r);
void renderAsIn009 (const Setting&, double fs, std::vector<float>& l, std::vector<float>* r);
