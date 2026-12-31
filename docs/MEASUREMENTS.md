# Measurements

First fit, 2026-12-30. "Held out" wasn't used for fitting. The test split hasn't been opened.

![Hardware and model](figures/hardware_and_model.png)

## Hardware: settled gain, dB, channel 1 (362 / 363)

| Input, dBFS peak | 40 Hz | 500 Hz | 5 kHz | 18 kHz |
|---|---|---|---|---|
| -53 | 10.2 / 10.2 | 10.1 / 10.0 | 10.2 / 9.8 | 15.1 / 15.2 |
| -38 | 8.4 / 8.5 | 7.5 / 7.5 | 7.9 / 7.6 | 12.4 / 12.3 |
| -28 | 4.3 / 4.4 | 3.1 / 3.2 | 3.3 / 3.2 | 6.7 / 6.7 |
| -18 | 1.4 / 1.6 | 0.4 / 0.5 | 0.8 / 0.8 | 2.3 / 2.2 |

Two channels of one unit differ by 0.06 to 0.21 dB RMS.

## Hardware: timing

- After a step up, the gain falls within 1 to 2 ms at 5 kHz.
- After a 100 ms burst it holds, then recovers. At 5 kHz, 20 ms after the burst, the 362 is still at 0.3 to 0.4 dB and the 363 at 2.0 to
  2.9 dB. Both channels of each unit agree on this.

## Model: level error, dB RMS

| | 362 | 363 |
|---|---|---|
| Settled gain, fitted channel | 0.19 | 0.20 |
| Settled gain, channel 2, held out | 0.24 | 0.23 |
| 100 and 1000 ms bursts | 0.22 | 0.19 |
| 10 ms bursts, held out | 0.26 | 0.25 |
| Noise, training split | 0.34 | 0.31 |
| **Noise, validation split, held out** | **0.35** | **0.28** |

The validation figures rest on two recordings per unit.

## Model: harder checks

| | 362 | 363 |
|---|---|---|
| Waveform error on validation noise | -19.4 and -20.3 dB | -19.1 and -19.7 dB |
| The same for the unprocessed input | -12.9 and -15.1 dB | -13.6 and -12.8 dB |
| Peak in the first 3 ms after a step up: 40 Hz, 500 Hz, 5 kHz, 18 kHz | -1.2, +0.8, -0.8, +0.7 dB | -0.6, +0.4, -1.9, +0.3 dB |

## One model or two?

The 362 model scores 0.32 dB on the 363's validation noise, against 0.28 dB for the 363's own model; the other way round it is 0.44 against
0.35 dB. Settled gain hardly differs. The recovery does, but one frame of each was recorded, so this may be these two units and not the designs.

## High bands only: a prediction

![Prediction](figures/air_prediction.png)

With bands 1 and 2 off, the model predicts a dip of about 4 dB near 1.3 kHz on quiet sines: below its corner, band 3's filter turns the phase
so far that it subtracts from the main path. **Nobody recorded modified hardware, so this isn't a measurement.**
