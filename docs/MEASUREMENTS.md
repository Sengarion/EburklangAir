# Measurements

Second model, 2026-12-31. "Held out" wasn't used for fitting. The validation split was used to choose between versions, so its scores are
slightly flattering. The test split hasn't been opened.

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
- At 500 Hz the recovery takes 2.1 to 2.7 times as long as at 5 kHz.
- After a 10 ms burst it comes 0.6 to 3.4 ms later than after 100 ms, and at 5 kHz it starts more gently. One smoother can't do that.

## Model: level error, dB RMS

| | 362 first model | 362 now | 363 first model | 363 now |
|---|---|---|---|---|
| Settled gain | 0.19 | 0.20 | 0.20 | 0.22 |
| Settled gain, channel 2, held out | 0.24 | 0.23 | 0.23 | 0.22 |
| **Noise, validation split, held out** | 0.34 | **0.30** | 0.28 | **0.26** |
| Attack, 1 to 10 ms, channel 2, held out | 0.62 | **0.25** | 0.65 | **0.30** |
| Recovery, long bursts, channel 2, held out | 0.93 | **0.66** | 0.86 | **0.46** |
| Recovery, 10 ms bursts, channel 2, held out | 1.88 | **0.91** | 0.85 | **0.47** |

In the recovery the hardware's own two channels differ by 0.62 to 0.64 dB (362) and 0.34 to 0.37 dB (363), so a model fitted to channel 1
can't do much better on channel 2. The validation figures rest on two recordings per unit.

## Model: harder checks

| | 362 | 363 |
|---|---|---|
| Waveform error on validation noise | -20.8 and -21.6 dB | -19.4 and -20.2 dB |
| The same for the unprocessed input | -12.9 and -15.1 dB | -13.6 and -12.8 dB |
| Peak in the first 3 ms after a step up: 40 Hz, 500 Hz, 5 kHz, 18 kHz | -0.8, -0.1, -0.4, -0.5 dB | -0.6, 0.0, -0.5, +0.3 dB |

## One model or two?

Most of the difference is one number: how long the first smoother holds. With the other unit's model the recovery is 2.4 to 2.5 dB off; with
only that number changed, 0.8 to 0.9 dB; with its own model, 0.3 to 0.4 dB. Settled gain hardly differs. One frame of each was recorded, so this
may be these two units and not the designs.

## High bands only: a prediction

![Prediction](figures/air_prediction.png)

With bands 1 and 2 off, the model predicts a dip of about 4 dB near 1.2 to 1.3 kHz on quiet sines: below its corner, band 3's filter turns the phase
so far that it subtracts from the main path. **Nobody recorded modified hardware, so this isn't a measurement.**
