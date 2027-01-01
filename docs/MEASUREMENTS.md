# Measurements

Third model, 2026-12-31. "Held out" wasn't used for fitting. The validation split was used to choose between versions, so its scores are
slightly flattering. The one-time [final test](FINAL_TEST.md) on six unopened noise recordings gave 0.14 dB (362) and 0.14 dB (363),
the [second one](SECOND_TEST.md) of the present model on 24 others 0.14 and 0.15 dB.

![Hardware and model](figures/hardware_and_model.png)

## Hardware: settled gain, dB, channel 1 (362 / 363)

| Input, dBFS peak | 40 Hz | 500 Hz | 5 kHz | 18 kHz |
|---|---|---|---|---|
| -53 | 10.2 / 10.2 | 10.1 / 10.0 | 10.2 / 9.8 | 15.1 / 15.2 |
| -38 | 8.4 / 8.5 | 7.5 / 7.5 | 7.9 / 7.6 | 12.4 / 12.3 |
| -28 | 4.3 / 4.4 | 3.1 / 3.2 | 3.3 / 3.2 | 6.7 / 6.7 |
| -18 | 1.4 / 1.6 | 0.4 / 0.5 | 0.8 / 0.8 | 2.3 / 2.2 |

Two channels of one unit differ by 0.06 to 0.21 dB RMS.

## Hardware: gain over frequency on slow noise, dB, mean of both channels (362 / 363)

| Input, dBFS RMS | 50 Hz | 200 Hz | 1.2 kHz | 3 kHz | 6.5 kHz | 12 kHz | 17.5 kHz |
|---|---|---|---|---|---|---|---|
| -53 | 10.2 / 10.2 | 10.1 / 10.0 | 9.8 / 9.7 | 9.7 / 9.3 | 10.7 / 10.3 | 14.3 / 14.3 | 15.1 / 15.2 |
| -33 | 9.2 / 9.2 | 5.4 / 5.5 | 5.9 / 6.0 | 5.6 / 5.5 | 5.4 / 5.2 | 8.4 / 8.3 | 9.1 / 9.0 |
| -16 | 6.5 / 6.1 | -0.1 / 0.1 | 1.2 / 1.2 | 1.1 / 1.1 | 0.7 / 0.7 | 1.3 / 1.2 | 1.5 / 1.3 |

Two channels of one unit differ by 0.11 dB (362) and 0.09 dB (363) RMS over five levels and eleven frequencies, the two units by 0.14 dB. In settled gain the units are
therefore hardly more different than two channels. They do differ in recovery and distortion.

## Hardware: timing

- After a step up, the gain falls within 1 to 2 ms at 5 kHz.
- After a 100 ms burst it holds, then recovers. At 5 kHz, 20 ms after the burst, the 362 is still at 0.3 to 0.4 dB and the 363 at 2.0 to
  2.9 dB. Both channels of each unit agree on this.
- At 500 Hz the recovery takes 2.1 to 2.7 times as long as at 5 kHz.
- After a 10 ms burst it comes 0.6 to 3.4 ms later than after 100 ms, and at 5 kHz it starts more gently. One smoother can't do that.

## Hardware: distortion

Third harmonic on slow sine ramps, dB below the fundamental, mean of both channels (362 / 363). The converters alone stay below -96 dB.

| Input, dBFS peak | 40 Hz | 500 Hz | 5 kHz |
|---|---|---|---|
| -36 | -54 / -53 | -68 / -62 | -65 / -58 |
| -30 | -50 / -48 | -68 / -62 | -63 / -56 |
| -22 | -53 / -49 | -76 / -69 | -70 / -62 |
| -14 | -65 / -63 | -87 / -81 | -82 / -76 |

The second harmonic lies between -48 and -93 dB and differs by up to 16 dB between the two channels of one unit.

## Model: level error, dB RMS

The second model was scored again with today's method, because corrections to the method change the scores by themselves.

| | 362 second model | 362 now | 363 second model | 363 now |
|---|---|---|---|---|
| Settled gain | 0.21 | **0.07** | 0.23 | **0.09** |
| Settled gain, channel 2, held out | 0.23 | **0.14** | 0.23 | **0.12** |
| **Noise, validation split, held out** | 0.26 | **0.15** | 0.22 | **0.14** |
| Attack, 1 to 10 ms, channel 2, held out | 0.23 | **0.20** | 0.28 | **0.09** |
| Recovery, long bursts | 0.41 | **0.15** | 0.34 | **0.12** |
| Recovery, long bursts, channel 2, held out | 0.67 | **0.60** | 0.45 | **0.37** |
| Recovery, 10 ms bursts, channel 2, held out | 0.92 | **0.68** | 0.46 | **0.37** |

The hardware's own two channels differ by 0.12 / 0.10 dB in settled gain and by 0.62 to 0.64 / 0.34 to 0.37 dB in recovery. A model fitted to
channel 1 can't do much better on channel 2. The validation figures rest on two recordings per unit.

## Model: harder checks

| | 362 second model | 362 now | 363 second model | 363 now |
|---|---|---|---|---|
| Waveform error on validation noise, dB | -21.0, -21.6 | **-29.6, -30.8** | -19.4, -20.2 | **-30.6, -30.9** |
| Gain error over frequency and level, slow noise ramp, dB RMS | 0.30 | **0.14** | 0.25 | **0.16** |
| Peak in the first 3 ms after a step up at 40 Hz, dB | -0.8 | -0.3 | -0.6 | 0.0 |
| at 500 Hz | -0.1 | +0.1 | 0.0 | -0.1 |
| at 5 kHz | -0.6 | 0.0 | -0.7 | -0.3 |
| at 18 kHz | +0.3 | -0.1 | +1.1 | +0.3 |

- The unprocessed input scores -12.8 to -15.1 dB in the waveform check.
- The model's phase is within 4 degrees of the hardware's from 500 Hz to 19.5 kHz at every level, and within about 3 degrees down to 38 Hz.
- In loud noise it is 0.2 to 0.5 dB too high from 40 to 100 Hz. Before the band signals got their own coupling (next section) that was 0.1 to 0.4 dB.
- From 12 to 15 kHz it is 0.1 to 0.3 dB too high in loud noise ([Cause](#loud-highs-a-dip-in-the-main-path)).
- Its third harmonic is within 2.5 dB of the hardware's at 500 Hz and 5 kHz from -26 to -14 dBFS, and within about 4 dB from -36 to -30. At -42 dBFS and 500 Hz it is 6 to
  8 dB too low, near -75 dB. Until 2026-12-31 it was up to 15 dB too low at 500 Hz ([How it was found](#where-the-third-harmonic-comes-from)). It makes no second harmonic ([Why](#second-harmonic-what-was-tried)).

## Where the low end is lost

One high-pass for the whole signal can't match the phase at 40 Hz (channel 1, converters taken out; the old model had a single one of second order):

| 40 Hz sine, dBFS RMS | -53 | -40 | -27 | -15 |
|---|---|---|---|---|
| 362 hardware, degrees | 20.2 | 25.2 | 21.1 | 16.9 |
| old model | 18.1 | 23.8 | 22.7 | 21.5 |
| now | 20.8 | 24.8 | 20.6 | 17.0 |
| 363 hardware, degrees | 29.1 | 34.4 | 30.9 | 27.4 |
| old model | 27.4 | 33.6 | 32.8 | 31.7 |
| now | 29.7 | 34.4 | 30.9 | 27.6 |

The old one turned too little where the bands add most and too much where only the main path is left. So the bands' signals lose more low end than the main path does. Of the
places tried, a first-order high-pass on what the bands add, after the compressors, fits best: before them, or anywhere in the whole signal, fits worse in both units.
The error of the 40 Hz bursts falls from -21 / -22 dB to -29 / -31 dB (channel 1, 100 ms). The bursts of 10 and 1000 ms and channel 2 weren't used and improve too.
The values come from `tools/fit/low_end.py`; the levels were fitted again afterwards. Which parts these are hasn't been looked up in the schematic.

## Loud highs: what was tried

In loud noise (-16 dBFS RMS) the model was 0.13 to 0.30 dB too high at 12 kHz. Sines of 5 and 18 kHz fit within about 0.1 dB at that level, and the converters are flat within
0.04 dB up to 17.5 kHz at every level, so neither explains it. No recorded sine lies between 5 and 18 kHz.

The fit couldn't see the error: it compared noise in one range from 10 to 18 kHz, where too much at 12 kHz and too little at 18 kHz cancel out. It now also compares the gain at eight
frequencies and five levels. Error on the slow noise ramp, which isn't used for this fit, in dB, mean of both channels (362 / 363), and on the validation split:

| | 12 kHz, loud | 12 kHz, -43 dBFS | Validation, narrow ranges, RMS |
|---|---|---|---|
| Before | +0.28 / +0.16 | +0.20 / +0.12 | 0.108 / 0.108 |
| **Narrow ranges in the fit** | +0.24 / +0.16 | +0.14 / +0.05 | 0.092 / 0.092 |
| and free values for the filters of bands 3 (363 only) and 4 | +0.23 / +0.15 | +0.16 / +0.01 | 0.088 / 0.086 |
| and a capacitance across the second FET, 17 / 6 pF | +0.18 / +0.14 | +0.14 / +0.02 | 0.089 / 0.090 |

The second row is in use. The other two add parts to the model, gain little more, and don't remove the error either. Taken apart with free gains, the recordings say that the
bands arrive about 1.5 to 2 us earlier in loud noise than in quiet noise, in all four channels, and that the model's band 4 is up to a fifth too strong there.
What causes that wasn't known then. The next section has an answer.

## Loud highs: a dip in the main path

Not in the plugin. The bands don't get faster in loud noise: the time they seem to arrive earlier, times their strength, stays at about 0.3 us, over 20 dB
in the 362 and over the loudest 10 dB in the 363. So a fixed part is missing that only shows once the bands are turned down. Separated by how each changes with level, the hardware's main path differs from the
model's like this, in dB:

| kHz | 5 | 8 | 9.5 | 11 | 12.5 | 14 | 15.5 | 17 | 18.5 |
|---|---|---|---|---|---|---|---|---|---|
| 362, channel 1 / 2 | +0.1 / +0.1 | 0.0 / 0.0 | -0.1 / -0.2 | -0.3 / -0.3 | -0.3 / -0.4 | -0.3 / -0.4 | -0.2 / -0.3 | 0.0 / -0.2 | +0.1 / 0.0 |
| 363, channel 1 / 2 | +0.1 / +0.1 | +0.1 / +0.1 | 0.0 / 0.0 | -0.1 / -0.1 | -0.2 / -0.2 | -0.2 / -0.2 | -0.2 / -0.2 | -0.1 / -0.1 | 0.0 / 0.0 |

- It is a shallow dip with the phase of a real filter: behind below the middle, ahead above it. The converters alone are flat within 0.04 dB there.
- It belongs to the main path. The same dip on the whole signal cures loud noise and spoils quiet noise by as much.
- With a dip in the main path, both units fitted again separately put it at 13.26 and 13.18 kHz, 0.6 and 0.3 dB deep.

| Validation split, held out | 362 now | 362 with dip | 363 now | 363 with dip |
|---|---|---|---|---|
| Level in narrow ranges, dB RMS | 0.107, 0.071 | 0.088, 0.050 | 0.087, 0.098 | 0.080, 0.091 |
| the same above 8 kHz | 0.124, 0.082 | 0.084, 0.044 | 0.093, 0.096 | 0.081, 0.083 |
| Phase, degrees RMS | 0.92, 0.73 | 0.64, 0.32 | 0.79, 0.75 | 0.69, 0.65 |
| Waveform, dB | -29.6, -30.8 | -31.0, -32.6 | -30.6, -30.9 | -31.7, -32.2 |
| Loud ramp at 12 kHz, channel 1 / 2, dB | +0.22 / +0.26 | -0.03 / +0.01 | +0.12 / +0.20 | +0.02 / +0.10 |

Fitting again without the dip, for the same time, changes nothing. The other scores change by 0.03 dB at most. Which parts make the dip hasn't been found in the schematic. A model with it would
need a new final test. `tools/research/main_path.py`, and `main_path.py fit` for the second table.

## Second harmonic: what was tried

The model stays without one. Compared with its phase, on the slow sine ramps, as the share left over (0 = all explained, 1 = nothing):

- At 500 Hz the phase is 0 or 180 degrees, so the signal itself is bent there. Ripple on the control voltage would turn it.
- One cause alone, such as an uneven rectifier, a curved FET or a curved amplifier, leaves 0.5 to 0.9. Four together still leave 0.2 to 0.6, and differ from channel to channel.
- With the second FET's curvature shaped freely at 500 Hz, 0.2 to 0.4 is left there. The same shape leaves 0.5 to 1.3 in the other channel, 2.2 to 3.1 at 5 kHz and 0.7 to 2.5 at 40 Hz:
  mostly worse than no second harmonic.

So it could only be copied as a separate curve for each channel and frequency, with nothing known in between. It lies between -48 and -93 dB. `tools/research/second_harmonic.py`.

## Where the third harmonic comes from

The model's ripple on the control voltage makes one part, the signal across the FETs the other. With the ripple's part taken from the recordings, phase included, the
rest shows how strongly the signal must bend the FETs at each level:

- At 500 Hz the rest has the phase that bending gives, within a few degrees. So the mechanism was right and only its curve was wrong.
- As a function of the gate voltage it is a hump, highest a little above the start of conduction. It is about twice as high and several times as wide as the curvature of
  the fitted start alone. Both channels and both units show the same shape.
- One hump describes 500 Hz and 5 kHz together only if it acts on the second FET. The first one's share comes out small and opposite, 0.13 times. Why the two differ
  isn't known.
- The 363 needs twice the 362's strength.

The shape was chosen on these sine ramps, both channels. No other recordings of the harmonic exist to check it on. The levels weren't fitted again for it: their scores changed
by 0.01 dB at most.

## Model: aliasing

Everything that folds back below 20 kHz, taken together, in dB against the signal. Worse unit.

| Signal | 1x | 2x | 4x | 8x |
|---|---|---|---|---|
| Steady sines, 2 to 18 kHz, 0 to -40 dBFS, worst case | -62 | -85 | -92 | -96 |
| Two tones, 15 and 17.5 kHz, -30 dBFS each | -61 | -78 | -81 | -84 |
| 4 ms bursts, 30 dB up, 5 kHz | -46 | -62 | -77 | -87 |
| the same, 10 kHz | -34 | -48 | -68 | -81 |
| the same, 15 kHz | -31 | -47 | -60 | -78 |

The figures near -90 dB include what the model hasn't finished settling. The base rate is 44.1 kHz. **The choice is 4x**, see [Architecture](ARCHITECTURE.md).

## Model: speed

Two channels on an Apple M5 Max, as a share of one core: 0.57% at 44.1 kHz, 0.64% at 96 kHz, 0.58% at 192 kHz (`build/EburklangAirBench`). Oversampling
takes 0.05 to 0.07% of that. The plugin's whole engine takes 0.63% at 44.1 kHz. The second model took 1.11% without oversampling. The new curve for
the third harmonic then added about 8% to these times.

## One model or two?

With the other unit's model the recovery is 2.4 to 2.5 dB off. With only the second smoother's five numbers changed it is 0.7 to 0.8 dB; with
its own model, 0.12 to 0.15 dB. The second difference is distortion: the 363's third harmonic is 6 to 8 dB higher at 500 Hz and 5 kHz. Settled gain hardly
differs. One frame of each was recorded, so this may be these two units and not the designs.

## High bands only: a prediction

![Prediction](figures/air_prediction.png)

With bands 1 and 2 off, the model predicts a dip of 4 to 5 dB near 1.2 to 1.3 kHz on sines: below its corner, band 3's filter turns the phase
so far that it subtracts from the main path. **Nobody recorded modified hardware, so this isn't a measurement.** The plugin's Air mode keeps the dip. There, relative to the main path, it is 4 dB for quiet
and 2 dB for loud sines, and the lift for quiet sines is 8 dB at 3 kHz, 12 dB at 5 kHz and 16 dB at 12 kHz.

## Air and Air Smooth, calculated with sines (362 model, dB relative to the input)

| Input, dBFS peak | Mode | 600 Hz | 1.3 kHz | 2 kHz | 3 kHz | 5 kHz | 8 kHz | 12 kHz | 16 kHz |
|---|---|---|---|---|---|---|---|---|---|
| -50 | Air | -1.3 | -4.1 | 2.1 | 8.4 | 11.7 | 13.6 | 15.7 | 16.2 |
| -50 | Air Smooth | 1.5 | 5.4 | 9.2 | 12.5 | 14.5 | 16.3 | 17.6 | 17.5 |
| -25 | Air | -1.3 | -3.6 | -1.5 | 1.0 | 3.2 | 4.9 | 6.2 | 6.4 |
| -25 | Air Smooth | 1.5 | 4.4 | 5.3 | 6.4 | 6.8 | 7.1 | 7.4 | 7.2 |

Air Smooth's lowest value from 60 Hz to 16 kHz is -0.1 dB, from the input's roll-offs. The 363 model gives the same within 0.5 dB. Neither mode has been
compared with hardware or judged by ear.

## Presence and Silk, calculated the same way

| Input, dBFS peak | Mode | 600 Hz | 1.3 kHz | 2 kHz | 3 kHz | 5 kHz | 8 kHz | 12 kHz | 16 kHz |
|---|---|---|---|---|---|---|---|---|---|
| -50 | Presence | 1.0 | 4.2 | 7.9 | 11.2 | 12.9 | 13.0 | 12.7 | 12.4 |
| -50 | Silk | 0.1 | 0.4 | 1.0 | 2.3 | 5.8 | 10.6 | 12.8 | 12.8 |
| -25 | Presence | 1.0 | 3.1 | 3.6 | 4.3 | 4.7 | 4.7 | 4.5 | 4.1 |
| -25 | Silk | 0.1 | 0.4 | 1.0 | 2.2 | 3.1 | 3.9 | 4.3 | 4.2 |

The lowest value is -0.1 dB. Not compared with hardware or judged by ear either.

## Channels, calculated: how far apart two channels come out, dB

5 kHz sines, the louder at -20 dBFS peak, 362 model.

| Mode | in 6 | in 12 | in 20 |
|---|---|---|---|
| Full, Dual Mono | 4.6 | 8.3 | 12.2 |
| Air, Dual Mono | 4.2 | 7.3 | 11.2 |
| Any, Stereo | 6.0 | 12.0 | 20.0 |

## Changes of the controls, before and after 0.0.5

| | 0.0.4 | 0.0.5 |
|---|---|---|
| Dual Mono to Mono, blocks of 32 against 256 samples, peak difference | -38.7 dBFS | none |
| Vintage to Modern and back before the first change is done, same | -88.9 dBFS | none |
| CLAP, Output changed at sample 385 of a block of 512 | heard at sample 0 | heard at sample 385 |
| CLAP, one core of an M5 Max at 48 kHz, no automation | 1.02% | 1.02% |
| a change every 16 samples | 1.07% | 1.05% |
| a change at every sample | 1.3% | 2.6% |

With blocks of one sample 0.0.4 and 0.0.5 give the same output, bit for bit, in 40 runs with random settings and changes: the sound of the model and of settled controls is unchanged.

## In REAPER

REAPER 7.86 on macOS, VST3 and CLAP, 2026-12-31. Renders of noise with level jumps, compared with the engine run outside the host.

| Render | Difference, dB against the signal |
|---|---|
| Seven settings, saved and reopened, mono recording, 44.1 and 96 kHz | -139 or lower |
| 192 kHz | -128 |
| Bypassed, against the same recording upside down on a second track | nothing left |
| Glides of Amount, Calibration and Output by automation | -45 to -57: the host sends steps |
| Steps of Mode, Model and Bypass by automation, CLAP | -217 or lower |
| The same, VST3 | -38 to -66: up to one block early |

Rendering twice gives the same file, also after reopening the project (without auto gain). With the sound device running: changes survive saving, undo, redo, copying and
taking the plugin offline; the controls follow automation, and moves are written as automation. Before the fix of the restart, the first 20 to 300 ms
of a render still used the old settings.

## Mid/Side, calculated: lift of middle and side, dB

8 kHz sines, the middle at -20 dBFS peak, the side 12 dB lower, 362 model, Amount 100%.

| Mode | Middle | Side, Side Amount 100% | 50% | 25% | 0% |
|---|---|---|---|---|---|
| Full | 2.7 | 7.1 | 4.2 | 2.2 | -0.2 |
| Air | 3.1 | 8.4 | 4.8 | 2.5 | -0.2 |
| Silk | 2.4 | 7.0 | 3.8 | 1.8 | -0.2 |

At equal amounts the highs get 4 to 5 dB wider here. At 0% the input's roll-off remains. Switching to Mid/Side adds an error 48 dB below the signal while it lasts (20 ms).

## Auto gain, calculated with pink noise: how much louder each mode is without it, dB

| Input, dBFS RMS | | Full | Air | Air Smooth | Presence | Silk |
|---|---|---|---|---|---|---|
| -40 | weighted | 11.3 | 10.9 | 13.2 | 9.9 | 7.6 |
| -40 | plain level | 9.7 | 7.7 | 9.9 | 6.9 | 4.7 |
| -20 | weighted | 2.9 | 2.3 | 3.7 | 2.1 | 1.6 |
| -20 | plain level | 2.0 | 0.7 | 1.6 | 0.6 | 0.2 |

With it, less than 0.1 dB is left. A plain level match would leave the high-band modes louder. Speed for two channels at 44.1 kHz: Dual Mono 0.66% of a core, Stereo
0.73%, with auto gain 0.95%.
