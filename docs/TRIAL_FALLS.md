# Trial: recovery after falls of every size

**Result: [no candidate meets the rule](#result-2027-01-01). Nothing was built in; the sound stays that of 0.1.0.** Everything above "Result" was written on 2027-01-01 before the candidates were compared, except for two points under "What was found first" that were corrected afterwards and say so. The search before it is in [What was found](#what-was-found-first).

## What was found first

Measured on the training and validation recordings, with the model of 0.1.0. For each fall of 8 dB or more: how many milliseconds too early or too late the model comes back, 10 to 18 kHz.

- **All sine bursts of the dataset make the same jump, from -12 to -42 dBFS.** They hold most of the weight in the fit, and the model matches them. Other falls it doesn't match.
- **The error depends on the control voltage at the moment of the fall, and in the 363 on the level after it too** (the second half added later). In channel 1 of the 362, falls from similar voltages agree within 0.3 to 0.5 ms. From low voltages the model comes back 2 to 3 ms too early (both units),
  from middle ones up to 2 ms too late (363, channel 1). Fitted together, 10 dB more before the fall makes the model 0.6 to 1.5 ms later, and 10 dB more after it 1.6 ms in both channels of the 363, 0.9 in channel 2 of the 362 and nothing in channel 1.
  These four straight lines explain 37 to 69% of the variance.
- **No sign of memory:** in the same fit, how long the level before had lasted and what came before that stay within two standard errors of zero.
- **It isn't measuring noise:** from 10 to 18 kHz the error is 0.29 to 0.52 dB RMS 4 to 80 ms after falls and 0.09 to 0.12 dB in steady noise, in pieces of the same length. (Corrected: first 0.5 to 0.7 dB, with the first 4 ms, where the loud passage still spills over. The fits never used those.)
- **The 363's channels are certain now.** The steady gain of recordings 4, 8 and 14 matches channel 1 of the named noise ramp, that of the other seven channel 2. The hum had said the same.

## Recordings

- **Fit:** as `tools/fit/fit.py`, but only noise of channel 1 (362: 2, 10, 12; 363: 4, 8, 14), plus the recovery after each fall in them, 4 to 80 ms, 170 Hz to 18 kHz. Then the second channel: its sines, its training noise (362: 5; 363: 1, 3, 11, 13, 15) and the same recovery.
- **Choice:** the validation recordings (362: 21, 22; 363: 7, 9) and, of both channels, the sine bursts of 1000 ms and the noise bursts of 100 and 1000 ms. None is fitted.
- **Never:** the recordings of the seven final tests.

Not unopened: these were looked at before, and early versions of two candidates were already tried on the 362's recording 22 and on the 1000 ms bursts. Known from that: the 362 gets better, and the 363's 1000 ms sine bursts of channel 1 get about 0.03 dB worse with full weight.

## Candidates, for each unit

| | Free numbers |
|---|---|
| Now | none, 0.1.0 |
| Own | the numbers the model already has |
| Own, light | the same, the falls count half as much |
| Parts | also C406 (the schematic allows 20%), and in the 363 Q409's limit, which the 362 already has |

The distortion setting `swing` moves against the FETs' steepness, so that their product stays. Second channel: the same few numbers as before.

## Rule, for each unit by itself

1. Recovery in noise (12 to 105 ms after falls), validation: on average at least 0.02 dB better than Now, and on neither recording more than 0.01 dB worse.
2. Recovery after the 1000 ms sine bursts: in neither channel more than 0.02 dB worse.
3. Recovery after the noise bursts: in neither channel more than 0.01 dB worse.
4. Validation: level and steady sound at most 0.01 dB worse, attack at most 0.02 dB.
5. Third harmonic on the sine ramps: at most 0.5 dB worse.

Of those that meet it, the smallest sum of 1 and 2 wins; within 0.01 dB the one with fewer free numbers. If none does, the unit stays as it is. No further candidates are made up to get past the rule.

## Result, 2027-01-01

Error, dB RMS. In bold what breaks the rule.

| 362 | Now | Own, light | Own | Parts |
|---|---|---|---|---|
| 1. Recovery in noise, 21 / 22 | 0.258 / 0.165 | 0.255 / 0.157 | 0.264 / 0.159 | **0.285 / 0.181** |
| mean | 0.211 | **0.206** | **0.211** | **0.233** |
| of it above 5 kHz, 21 / 22 (not in the rule) | 0.257 / 0.188 | 0.247 / 0.170 | 0.234 / 0.163 | 0.235 / 0.170 |
| 2. 1000 ms sine bursts, channel 1 / 2 | 0.103 / 0.230 | 0.102 / 0.237 | 0.106 / 0.245 | 0.087 / 0.228 |
| 3. Noise bursts, channel 1 / 2 | 0.147 / 0.228 | 0.118 / 0.228 | 0.111 / 0.236 | 0.093 / 0.233 |
| 4. Level / steady / attack | 0.102 / 0.073 / 0.361 | 0.103 / 0.076 / 0.365 | 0.107 / 0.080 / 0.360 | 0.107 / 0.075 / 0.363 |
| 5. Third harmonic, channel 1 / 2 | 5.99 / 4.49 | 5.75 / 4.10 | 5.56 / 3.88 | 5.97 / 4.45 |

| 363 | Now | Own, light | Own | Parts |
|---|---|---|---|---|
| 1. Recovery in noise, 7 / 9 | 0.298 / 0.271 | 0.265 / 0.253 | 0.232 / 0.230 | 0.243 / 0.238 |
| of it above 5 kHz, 7 / 9 (not in the rule) | 0.323 / 0.306 | 0.284 / 0.287 | 0.250 / 0.263 | 0.253 / 0.262 |
| 2. 1000 ms sine bursts, channel 1 / 2 | 0.110 / 0.191 | 0.102 / 0.166 | **0.132** / 0.202 | **0.137** / 0.200 |
| 3. Noise bursts, channel 1 / 2 | 0.159 / 0.202 | **0.173** / 0.201 | **0.181 / 0.217** | **0.190 / 0.236** |
| 4. Level / steady / attack | 0.104 / 0.074 / 0.291 | 0.108 / **0.085** / 0.266 | 0.111 / **0.094** / 0.239 | 0.112 / **0.094** / 0.260 |
| 5. Third harmonic, channel 1 / 2 | 5.00 / 3.94 | 5.28 / 3.87 | **6.81 / 5.59** | **6.90 / 5.62** |

- **362:** the highs get better (by 4 to 13%), the ranges below 5 kHz lose as much. C406 comes out 1.13 times as large, within its tolerance; it helps channel 1 after bursts and not the validation noise.
- **363:** the recovery gets 9 to 19% better on both recordings, the highs 6 to 23%. Steady sound pays for it. "Own, light" misses by 0.004 dB (noise bursts) and 0.001 dB (steady). It still misses.
- **The comparison was made twice.** In the first round the product of `swing` and the steepness was 1.16 (362) and 2.16 times (363) too large, against the definition above, and "Parts" also had another R435 in the 363. Seen only in the result. The fits were repeated as defined, the rule
  unchanged; both rounds reject every candidate.

What it says about the circuit:

- **R436 + R437 in the 363 depend on what is fitted:** 0.48 times as drawn in 0.1.0, 0.69 with channel 1's noise only (an earlier trial), 0.80 with the falls at half weight, 1.04 at full weight. The voltage below rest goes from 1.34 to 1.20, 1.13 and 0.74 V (the parts give 0.27).
  So 0.48 says little about the circuit. That 1.04 is the true value isn't shown: the versions that have it were rejected, and the FETs' steepness triples along with it. In the 362 it stays at 0.54 to 0.57 (0.64 in 0.1.0).
- **Tried in the 363 without much gain:** Q409's limit, how far Q408 can swing, C406, R435, R440, the diodes' slopes, two FETs with different starting voltages, and a curved FET. They take 0 to 4% off the fit's error. The fits search near their starting point, so this makes them unlikely as the cause and doesn't exclude them.
- **Left over:** the 363 still comes back about 2 ms too early from low voltages and 1 ms too late from middle ones. In steady highs both units share a wave: 0.1 dB too loud at -60 dBFS, up to 0.25 dB too quiet at -50, for sines and noise alike. A cause would have to explain both.
