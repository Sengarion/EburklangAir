# Measurements

Sixth model, 2027-01-01. The first channel is that of 0.0.8, and the figures are its, unless a section says otherwise. The [second channel](#the-second-channel-since-009) came in 0.0.9; the 363's was changed in 0.1.0. "Held out" wasn't used for fitting. The validation split was used to choose between versions, so its scores are
slightly flattering. Each model had a one-time test on unopened recordings: the [first](FINAL_TEST.md) gave 0.14 and 0.14 dB (362, 363), the [second](SECOND_TEST.md), of 0.0.5, 0.14 and 0.15 dB,
the [third](THIRD_TEST.md), of 0.0.6, 0.11 and 0.14 dB. The [fourth](FOURTH_TEST.md), of 0.0.7, gave 0.15 and 0.12 dB,
the [fifth](FIFTH_TEST.md), of the present first channel, 0.11 and 0.12 dB; 0.0.7 has 0.14 and 0.12 dB on those recordings.
The second channel has the [sixth](SIXTH_TEST.md), of 0.0.9, and the [seventh](SEVENTH_TEST.md), of 0.1.0.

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

| | 362, 0.0.6 | 0.0.7 | now | 363, 0.0.6 | 0.0.7 | now |
|---|---|---|---|---|---|---|
| Settled gain | 0.08 | 0.07 | **0.08** | 0.09 | 0.09 | **0.09** |
| Settled gain, channel 2, held out | 0.15 | 0.14 | **0.15** | 0.13 | 0.13 | **0.13** |
| **Noise, validation split, held out** | 0.13 | 0.13 | **0.10** | 0.12 | 0.11 | **0.11** |
| Attack, 1 to 10 ms, channel 2, held out | 0.10 | 0.13 | **0.07** | 0.11 | 0.08 | **0.08** |
| Recovery, long bursts | 0.06 | 0.20 | **0.10** | 0.09 | 0.11 | **0.10** |
| Recovery, long bursts, channel 2, held out | 0.60 | 0.58 | **0.60** | 0.34 | 0.34 | **0.34** |
| Recovery, 10 ms bursts, channel 2, held out | 0.66 | 0.73 | **0.67** | 0.39 | 0.37 | **0.37** |

The hardware's own two channels differ by 0.12 / 0.10 dB in settled gain and by 0.62 to 0.64 / 0.34 to 0.37 dB in recovery. A model fitted to
channel 1 can't do much better on channel 2. The validation figures rest on two recordings per unit.

## Model: harder checks

| | 362, 0.0.6 | 0.0.7 | now | 363, 0.0.6 | 0.0.7 | now |
|---|---|---|---|---|---|---|
| Waveform error on validation noise, dB | -30.7, -32.0 | -30.6, -31.6 | **-30.6, -31.8** | -34.7, -35.5 | -35.3, -36.1 | **-35.3, -36.1** |
| Gain error over frequency and level, slow noise ramp, dB RMS | 0.10 | 0.11 | **0.11** | 0.11 | 0.11 | **0.11** |
| First peak after a step up at 40 Hz, dB | -0.1 | -0.2 | -0.2 | 0.0 | 0.0 | 0.0 |
| at 500 Hz | -0.3 | +0.1 | +0.2 | -0.4 | 0.0 | 0.0 |
| at 5 kHz | +1.4 | +0.3 | +0.4 | +1.3 | +0.1 | +0.1 |
| at 18 kHz | -1.3 | -0.1 | -0.1 | -0.9 | +0.3 | +0.3 |

- The first peaks are measured differently than up to 0.0.6, for all versions: the converters are now in both sides of the comparison. Their steep filter alone makes the first 0.3 ms at 18 kHz quieter, which
  used to be counted as the model's error, and hid that 0.0.5 and 0.0.6 were up to 1.4 dB too high at 5 kHz.
- The unprocessed input scores -12.8 to -15.1 dB in the waveform check.
- The model's phase is within 3 degrees of the hardware's from 38 Hz to 19.5 kHz at every level.
- From 38 to 100 Hz noise of -33 dBFS and louder comes out up to 0.3 dB too high; only the loudest level of the 362's channel 2 is too low there, by up to 0.5 dB.
- From 12 to 15 kHz loud noise is within 0.1 dB. Up to 0.0.5 it was 0.1 to 0.3 dB too high ([Cause](#loud-highs-what-looked-like-a-dip)).
- Its third harmonic is within 2.5 dB of the hardware's at 500 Hz from -42 to -14 dBFS, except 4 to 5 dB too high at -18 dBFS, and at 5 kHz within 3 dB from -30 to -14 dBFS. At 5 kHz it is 6 to 8 dB too high from
  -42 to -36 dBFS (4 to 7 dB in 0.0.6) ([How it was found](#where-the-third-harmonic-comes-from)). It makes no second harmonic ([Why](#second-harmonic-what-was-tried)).

## After a sudden rise

Fixed in 0.0.7. The numbers of this section are the ones of that time; the [next one](#after-a-sudden-fall-the-362s-recovery) has those of 0.0.8.

Up to 0.0.6 the gain came down too fast after a jump to a medium level. The cause is the control circuit's diodes, which conduct gradually and were switches in the model ([Circuit](CIRCUIT.md#the-diodes-conduct-gradually-built-in-on-2027-01-01)).
Bursts of sines at -12 dBFS hid it: there the diodes are driven hard, and the first peak was compared in a way that hid the rest.

Validation recordings, two per unit, held out from the fit but used for choosing, with the method of the third test:

| | 362, 0.0.5 | 0.0.6 | 0.0.7 | 363, 0.0.5 | 0.0.6 | 0.0.7 |
|---|---|---|---|---|---|---|
| **First 12 ms after a jump up of 10 dB or more, dB RMS** | 0.55 | 0.78 | **0.35** | 0.50 | 0.68 | **0.34** |
| Recovery, 12 to 105 ms after a jump down, dB RMS | 0.42 | 0.32 | **0.35** | 0.37 | 0.32 | **0.31** |
| Level, dB RMS | 0.15 | 0.13 | **0.13** | 0.14 | 0.12 | **0.11** |
| Phase, degrees RMS | 0.8 | 0.4 | **0.6** | 0.8 | 0.5 | **0.5** |
| Waveform, worst recording, dB | -29.6 | -30.7 | **-30.6** | -30.6 | -34.7 | **-35.3** |

Jumps from below -48 dBFS to about -30 dBFS in the training recordings, 10 (362) and 16 (363) of them, gain in dB from 170 Hz to 18 kHz:

| After the jump | 362 hardware | 0.0.6 | 0.0.7 | 363 hardware | 0.0.6 | 0.0.7 |
|---|---|---|---|---|---|---|
| 1 to 4 ms | 9.0 | 8.0 | 9.0 | 8.3 | 7.0 | 8.2 |
| 4 to 8 ms | 7.3 | 6.9 | 7.0 | 7.0 | 6.3 | 6.6 |
| 20 to 40 ms | 5.5 | 5.7 | 5.6 | 5.5 | 5.4 | 5.4 |

- **What got worse:** the 362's recovery after bursts of sines (0.06 to 0.20 dB RMS) and its phase (0.4 to 0.6 degrees). The 363 loses next to nothing.
- From 4 to 8 ms the gain was still 0.3 to 0.4 dB too low.
- The [fourth test](FOURTH_TEST.md), on recordings that were never opened before, confirms both: the attack error is halved in both units (0.65 and 0.66 to 0.31 and 0.32 dB), and the 362's recovery is worse (0.33 to 0.45 dB).

## After a sudden fall: the 362's recovery

Fixed in 0.0.8: the 362's control circuit has the limit that Q409 sets ([Circuit](CIRCUIT.md#the-transistor-that-limits-the-discharge-built-in-on-2027-01-01)). The 363's fitted numbers are those of 0.0.7.

On the 12 recordings of the [fifth test](FIFTH_TEST.md), never opened before, the 362's recovery error is **0.31 dB** RMS, against 0.43 in 0.0.7 and 0.33 in 0.0.6; its level error is 0.11 dB against 0.14 and 0.13.
The training and validation recordings that the change was chosen on say:

| 362, error in dB | 0.0.6 | 0.0.7 | 0.0.8 |
|---|---|---|---|
| Validation noise: recovery after jumps down | 0.32 | 0.35 | **0.26** |
| attack | 0.78 | 0.35 | 0.36 |
| level | 0.130 | 0.127 | **0.103** |
| phase, degrees | 0.43 | 0.60 | 0.47 |
| Sine bursts, channel 1 (fitted): recovery after 100 ms | 0.06 | 0.20 | 0.10 |
| recovery after 10 ms | | 0.16 | 0.08 |
| Sine bursts, channel 2 (held out): recovery after 100 ms / 10 ms | | 0.58 / 0.73 | 0.60 / 0.67 |

Validation is only two recordings per unit, and the fifth test confirms it. The hardware's own two channels differ by 0.62 and 0.64 dB in recovery, so channel 2 can't show more.

Where it was off: 170 Hz to 2 kHz, 30 to 60 ms after a fall from about -24 dBFS, in the training noise. There 0.0.7 was 0.4 to 0.7 dB too quiet; now the mean is within 0.12 dB. After loud 500 Hz bursts it was 0.5 dB too loud instead, now 0.2 dB.
One set of numbers couldn't fit both, because the limit depends on how far the capacitor is charged.

Against 0.0.7, on the validation recordings: for 30 to 105 ms after falls of 10 dB or more, 170 Hz to 2 kHz comes out 0.1 to 0.3 dB louder on average, now and then about 1 dB.

Left over in both units: 5 to 18 kHz comes out 0.3 to 0.7 dB too loud 12 to 30 ms after falls from about -32 dBFS, and after some louder ones up to 1.1 dB too quiet; part of that is the next section. Third harmonic and waveforms are as in 0.0.7.

### The noise recordings come from two channels (found on 2027-01-01)

The dataset names the channel of the sine recordings but not that of the noise recordings. Up to 0.0.8 both were fitted together, sines of channel 1 with all the noise. `tools/research/channels.py` looks at the hum where the
input is silent. In each unit it has two levels and nothing in between (measured, no model; training and validation recordings only):

| | Hum at | Channel 1 / 2, silence recording | Noise recordings | Mean error of 0.0.8 after falls |
|---|---|---|---|---|
| 362 | 120 Hz | -101.4 / -98.6 dBFS | 2, 10, 12, 22: -101.1 to -101.6 | +0.16 to +0.19 dB |
| | | | 5, 21: -97.5, -97.6 | -0.40, -0.33 dB |
| 363 | 60 Hz | -94.5 / -100.1 dBFS | 4, 8, 14: -92.2, -92.3 | -0.19 to -0.10 dB |
| | | | 1, 3, 7, 9, 11, 13, 15: -95.8 to -96.0 | -0.04 to +0.13 dB |

The last column (2 to 18 kHz, 12 to 34 ms after the fall) splits the recordings into the same groups, in the direction in which channel 2 differs from channel 1 after sine bursts: clearly in the 362, by little in the 363, where the
groups overlap from 8 to 28 ms. So the hum's two groups are measured. Which of them is channel 1 is inferred from which hum is louder. That is firm for the 362. In the 363 the levels are 2 to 4 dB away from the silence recording, so the hum alone makes it only likely there. Its steady gain confirms it: recordings 4, 8 and 14 match channel 1 of the named noise ramp, the other seven channel 2 ([Trial](TRIAL_FALLS.md)).

In the 362 the highs that came back too late, by up to 1.1 dB on average, were all in the recordings of channel 2. That was no error of the model but the difference between two channels. What channel 1 leaves over:

| 10 to 18 kHz after falls, channel 1, dB RMS | 0.0.8 | Fitted to channel 1 only |
|---|---|---|
| 362, training | 0.30 | 0.27 |
| 363, training | 0.46 | 0.42 |

- 5 to 18 kHz, mean, with the fit to channel 1. 362: 0.1 to 0.6 dB too loud, 8 to 35 ms after falls from any level. 363: up to 0.5 dB too loud after falls from below -28 dBFS, up to 0.9 dB too quiet 8 to 20 ms after falls
  from -28 to -16 dBFS, up to 0.5 dB too quiet 20 to 34 ms after louder ones.
- After sine bursts of the same channel the error is only about 0.1 dB. That is not because they are sines: after the dataset's noise bursts, never used for a fit, the model is about 1 ms late on channel 1 (0.18 / 0.25 dB RMS).
  All bursts fall from -12 dBFS. What differs is the level before the fall. Scaling R435 for each recording and starting level, the long noise asks for 1.1 to 1.3 times as slow a first smoother after falls from below -28 dBFS and for
  0.85 to 1.05 times after louder ones, in both units and mostly in both groups. Nothing in the model makes the hold depend on the level like that. Not found yet.
- Each of 19 numbers changed alone, by factors: none lowers the error after falls without raising that after sine bursts.
- Tried on channel 1 alone, as free numbers: the rectifier's slope, leak and bypass; the values of C406, R435 and R440; the steepness of the diodes and extra loads on C410 (the loads again from a better start, because the first time they began too close to zero to move: they shrink, and nothing is gained). Each group lowers the error of the whole fit by 1 to 5%.
- A fit to channel 1 only lowers the error of steady noise from 0.145 to 0.108 dB (363, three recordings) and from 0.102 to 0.088 dB (362, three), and on the 362's validation recording of channel 1 from 0.096 to 0.089 dB. The 363 has no
  validation recording of channel 1. Recordings of channel 2 get up to 0.02 dB worse in the 363. Not built in: too little for a new sound on its own. The next fit should use it.

## Where the low end is lost

One high-pass for the whole signal can't match the phase at 40 Hz (channel 1, converters taken out; the old model had a single one of second order):

| 40 Hz sine, dBFS RMS | -53 | -40 | -27 | -15 |
|---|---|---|---|---|
| 362 hardware, degrees | 20.2 | 25.2 | 21.1 | 16.9 |
| old model | 18.1 | 23.8 | 22.7 | 21.5 |
| now | 20.8 | 24.7 | 21.2 | 17.3 |
| 363 hardware, degrees | 29.1 | 34.4 | 30.9 | 27.4 |
| old model | 27.4 | 33.6 | 32.8 | 31.7 |
| now | 29.4 | 34.0 | 31.0 | 27.3 |

The old one turned too little where the bands add most and too much where only the main path is left. So the bands' signals lose more low end than the main path does. Of the
places tried, a first-order high-pass on what the bands add, after the compressors, fits best: before them, or anywhere in the whole signal, fits worse in both units.
The error of the 40 Hz bursts falls from -21 / -22 dB to -29 / -31 dB (channel 1, 100 ms). The bursts of 10 and 1000 ms and channel 2 weren't used and improve too.
Since 0.0.6 these high-passes are fitted together with everything else. On its own the coupling had made up for errors of band 1's gain. The error of steady noise from 40 to 200 Hz on channel 2,
which isn't fitted, fell from 3.1 to 2.3% of the signal (362) and from 5.1 to 2.1% (363) against a fit with the coupling kept apart (now 2.4 and 2.1%) (`tools/fit/low_end.py`). Which parts these are hasn't been looked up in the schematic.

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
What causes that wasn't known then. The next section has the answer. All of this section describes the model up to 0.0.5.

## Loud highs: what looked like a dip

**The cause:** the detector hears the compressor's output and, through R426, also the band before its gain cell ([Circuit](CIRCUIT.md#the-detectors-second-input-s-found-on-2026-12-31)). Up to 0.0.5 the model
left the second one out, so its bands weren't turned down far enough by loud sound. What was left of band 4 was about 8% too strong, and band 4 and the main path partly cancel
near 13 kHz. It looked as if the hardware's main path had a dip there.

| Validation split, held out | 362, 0.0.5 | with a dip | **0.0.6** | 363, 0.0.5 | with a dip | **0.0.6** |
|---|---|---|---|---|---|---|
| Level in narrow ranges, dB RMS | 0.107, 0.071 | 0.088, 0.050 | 0.081, 0.051 | 0.087, 0.098 | 0.080, 0.091 | 0.070, 0.082 |
| the same above 8 kHz | 0.124, 0.082 | 0.084, 0.044 | 0.081, 0.064 | 0.093, 0.096 | 0.081, 0.083 | 0.078, 0.087 |
| Phase, degrees RMS | 0.92, 0.73 | 0.64, 0.32 | 0.51, 0.30 | 0.79, 0.75 | 0.69, 0.65 | 0.46, 0.49 |
| Waveform, dB | -29.6, -30.8 | -31.0, -32.6 | -30.7, -32.0 | -30.6, -30.9 | -31.7, -32.2 | -34.7, -35.5 |
| Loud ramp at 12 kHz, channel 1 / 2, dB | +0.22 / +0.26 | -0.03 / +0.01 | +0.05 / +0.09 | +0.12 / +0.20 | +0.02 / +0.10 | -0.01 / +0.07 |

- With the same method as below, the model's main path agrees with the hardware's within 0.13 dB from 3 to 15.5 kHz and 0.15 dB up to 18.5 kHz, in all four channels. The dip was 0.2 to 0.4 dB.
- On the 24 recordings of the [third test](THIRD_TEST.md) 0.0.6 is closer than 0.0.5 in level, phase, waveform and recovery, but further off in the first 12 ms after a sudden rise.
- It also explains something a dip couldn't: after a loud burst the gain stays down longer. At 18 and 22 ms after 100 ms of 5 or 18 kHz, 0.0.5 came back 0.2 to 0.5 dB too early in the 362. Now it is
  within 0.2 dB of the recording; a test checks it.
- The size fits too: the fitted share is 18 to 25% below the one from the part values.
- Not the cause, each tried: current that the band filters draw from the main path, a capacitive leak of band 4, an echo, a steepness of band 4's own FETs, the converters, the kind of noise.

### How it looked before

Kept as it was written for 0.0.5. The bands don't get faster in loud noise: the time they seem to arrive earlier, times their strength, stays at about 0.3 us, over 20 dB
in the 362 and over the loudest 10 dB in the 363. So a fixed part is missing that only shows once the bands are turned down. Separated by how each changes with level, the hardware's main path differs from the
model's like this, in dB:

| kHz | 5 | 8 | 9.5 | 11 | 12.5 | 14 | 15.5 | 17 | 18.5 |
|---|---|---|---|---|---|---|---|---|---|
| 362, channel 1 / 2 | +0.1 / +0.1 | 0.0 / 0.0 | -0.1 / -0.2 | -0.3 / -0.3 | -0.3 / -0.4 | -0.3 / -0.4 | -0.2 / -0.3 | 0.0 / -0.2 | +0.1 / 0.0 |
| 363, channel 1 / 2 | +0.1 / +0.1 | +0.1 / +0.1 | 0.0 / 0.0 | -0.1 / -0.1 | -0.2 / -0.2 | -0.2 / -0.2 | -0.2 / -0.2 | -0.1 / -0.1 | 0.0 / 0.0 |

- It is a shallow dip with the phase of a real filter: behind below the middle, ahead above it. The converters alone are flat within 0.04 dB there.
- It belongs to the main path. The same dip on the whole signal cures loud noise and spoils quiet noise by as much.
- With a dip in the main path, both units fitted again separately put it at 13.26 and 13.18 kHz, 0.6 and 0.3 dB deep.

Fitting again without the dip, for the same time, changed nothing. The scores with it are in the table above. `tools/research/main_path.py`, and `main_path.py fit` for the model with a dip.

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

The shape was chosen on these sine ramps, both channels. No other recordings of the harmonic exist to check it on. Whenever the gate voltages change, the shape has to be chosen again.
Now the hump lies about 1 V above the start, and the first FET's share is 0.14.

## Model: aliasing

Everything that folds back below 20 kHz, taken together, in dB against the signal. Worse unit.

| Signal | 1x | 2x | 4x | 8x |
|---|---|---|---|---|
| Steady sines, 2 to 18 kHz, 0 to -40 dBFS, worst case | -53 | -103 | -113 | -113 |
| Two tones, 15 and 17.5 kHz, -30 dBFS each | -58 | -97 | -109 | -111 |
| 4 ms bursts, 30 dB up, 5 kHz | -37 | -58 | -76 | -92 |
| the same, 10 kHz | -34 | -42 | -62 | -76 |
| the same, 15 kHz | -27 | -42 | -55 | -75 |

Diodes that conduct gradually make fewer sharp corners, so steady sounds fold back less than in 0.0.6 (-92 dB for sines at 4x). Short bursts fold back as much as before.
The figures below -90 dB may include what the model hasn't finished settling. The base rate is 44.1 kHz.
**The choice is 4x**, see [Architecture](ARCHITECTURE.md).

## Model: speed

Two channels on an Apple M5 Max, as a share of one core: 0.92% at 44.1 kHz, 1.02% at 96 kHz, 0.96% at 192 kHz (`build/EburklangAirBench`). Oversampling takes 0.05 to 0.07% of that. The plugin's whole engine takes
0.96% at 44.1 kHz. Measured on the same day, 0.0.7 takes 0.88, 0.98 and 0.92%, its engine 0.92%, and 0.0.6 0.69, 0.78 and 0.74%, its engine 0.76%. The gradual diodes cost most of the difference.

## One model or two?

Measured with the model of 0.0.5: with the other unit's model the recovery is 2.4 to 2.5 dB off. With only the second smoother's five numbers changed it is 0.7 to 0.8 dB; with
its own model, 0.12 to 0.15 dB (now 0.10 dB). The second difference is distortion: the 363's third harmonic is 6 to 8 dB higher at 500 Hz and 5 kHz. Settled gain hardly
differs. One frame of each was recorded, so this may be these two units and not the designs.

## High bands only: a prediction

![Prediction](figures/air_prediction.png)

With bands 1 and 2 off, the model predicts a dip of 4 to 5 dB near 1.2 to 1.3 kHz on sines: below its corner, band 3's filter turns the phase
so far that it subtracts from the main path. **Nobody recorded modified hardware, so this isn't a measurement.** The plugin's Air mode keeps the dip. There, relative to the main path, it is 4 dB for quiet
and 2 dB for loud sines, and the lift for quiet sines is 8 dB at 3 kHz, 11 dB at 5 kHz and 15 dB at 12 kHz.

## Air and Air Smooth, calculated with sines (362 model, dB relative to the input)

| Input, dBFS peak | Mode | 600 Hz | 1.3 kHz | 2 kHz | 3 kHz | 5 kHz | 8 kHz | 12 kHz | 16 kHz |
|---|---|---|---|---|---|---|---|---|---|
| -50 | Air | -1.1 | -3.8 | 1.4 | 7.6 | 10.9 | 12.9 | 15.0 | 15.4 |
| -50 | Air Smooth | 1.3 | 4.9 | 8.5 | 11.7 | 13.7 | 15.4 | 16.5 | 16.4 |
| -25 | Air | -1.1 | -3.2 | -1.6 | 0.6 | 2.5 | 4.2 | 5.4 | 5.6 |
| -25 | Air Smooth | 1.3 | 3.8 | 4.7 | 5.7 | 6.2 | 6.4 | 6.4 | 6.2 |

Air Smooth's lowest value from 60 Hz to 16 kHz is 0.0 dB. The 363 model gives the same within 0.6 dB. Against 0.0.6 the highs are lifted 0.1 to 0.2 dB less, and against 0.0.5 up to 1.2 dB less. Most of that is the main
path, which the lift is counted from: its fitted gain was -0.6 and -0.5 dB in 0.0.5 and is now +0.09 and +0.15 dB, close to the 0 dB of the schematic. `tools/validation/tables.cpp` prints this table and the next ones. Neither mode has been
compared with hardware or judged by ear.

## Presence and Silk, calculated the same way

| Input, dBFS peak | Mode | 600 Hz | 1.3 kHz | 2 kHz | 3 kHz | 5 kHz | 8 kHz | 12 kHz | 16 kHz |
|---|---|---|---|---|---|---|---|---|---|
| -50 | Presence | 0.8 | 3.8 | 7.2 | 10.4 | 12.0 | 12.0 | 11.8 | 11.4 |
| -50 | Silk | 0.1 | 0.4 | 1.0 | 2.2 | 5.6 | 9.9 | 12.0 | 11.9 |
| -25 | Presence | 0.8 | 2.7 | 3.2 | 3.6 | 3.9 | 3.9 | 3.7 | 3.5 |
| -25 | Silk | 0.1 | 0.4 | 1.0 | 2.1 | 3.3 | 3.8 | 3.9 | 3.7 |

The lowest value is 0.0 dB. Not compared with hardware or judged by ear either.

## Channels, calculated: how far apart two channels come out, dB

5 kHz sines, the louder at -20 dBFS peak, 362 model.

| Mode | in 6 | in 12 | in 20 |
|---|---|---|---|
| Full, Dual Mono | 4.5 | 8.1 | 12.3 |
| Air, Dual Mono | 4.1 | 7.2 | 11.4 |
| Full, Stereo | 6.1 | 12.1 | 20.1 |

## The second channel (since 0.0.9)

**In 0.1.0 the 363's second channel is another one:** a voltage of D408 for each band ([trial and choice](TRIAL_363_SECOND.md)). The 362's and both first channels are as in 0.0.9. This section describes 0.0.9 up to [the last part](#the-363s-new-second-channel-010).

Up to 0.0.8 both channels of the plugin were the same. The hardware's aren't. The second channel is now fitted to channel 2 of the same unit (`tools/fit/second_channel.py`): its sine recordings and the low end of its noise ramp.
Only the strength of the four bands, the voltage of D408, how far below rest the first smoother aims, and Q409's limit (362) may differ. What that changes against 0.0.8 is [below](#against-008-what-changed-and-what-didnt).
The first channel's numbers are the ones of the [fifth test](FIFTH_TEST.md). The second channel's had a [test of their own](SIXTH_TEST.md#result-2027-01-01-confirmed-for-the-362-missed-by-the-363): confirmed for the 362 (recovery 0.36 to 0.22 dB), **missed by the 363** (0.29 to 0.36 dB).

| Error against channel 2, dB RMS (362 / 363) | First channel's numbers | Second channel's numbers |
|---|---|---|
| Recovery after sine bursts, 100 ms (fitted) | 0.62 / 0.33 | 0.21 / 0.20 |
| Recovery after sine bursts, 10 ms (fitted) | 0.68 / 0.37 | 0.21 / 0.25 |
| Recovery after sine bursts, 1000 ms (not used, channel named by the dataset) | 0.60 / 0.34 | 0.23 / 0.16 |
| After noise bursts (not used, channel named) | 0.75 / 0.22 | 0.46 / 0.24 |
| Long noise of channel 2's group (not used, channel inferred from the hum): after falls | 0.44 / 0.39 | 0.27 / 0.43 |
| steady | 0.127 / 0.118 | 0.118 / 0.126 |

So the 362's second channel is supported by recordings it wasn't fitted to. The 363's is better after sine bursts and slightly worse in noise. The sixth test says the same on unopened recordings.

### Why the 363's second channel is worse in noise (2027-01-01)

`tools/validation/sixth_test.py rehearse` and `tools/research/second_channel_noise.py 363`, on training and validation recordings. Recovery is measured here 12 to 105 ms after falls, from 170 Hz to 18 kHz.

- **It is no chance:** in all 7 recordings the recovery is worse, by 0.05 dB on average (95% interval 0.04 to 0.06). Attack, steady sound and recovery above 5 kHz are unchanged within 0.01 dB.
- **It is the lows:** 0.34 to 0.46 dB from 170 to 700 Hz and 0.34 to 0.45 dB up to 2 kHz, but 0.29 to 0.30 and 0.30 to 0.29 dB above 5 kHz.
- **It is one number:** the voltage of D408, 5% higher. With only that changed the error is the same; with only the bands' strength or only the first smoother's rest changed it stays as it was.
- The cause: after sine bursts of channel 2 the first channel's numbers are 0.4 dB too loud at 5 and 18 kHz, but only 0.1 dB at 500 Hz. The hardware's channels differ by band. The model has one voltage for all four bands, so it corrects
  the highs and pulls the lows along, which were already 0.2 dB too quiet in noise. Most of the fitted sine bursts are in the highs.
- It isn't because the first channel's numbers had seen recordings 1 and 3 in their fit: in the five that neither had seen, the difference is the same or larger (0.05 to 0.08 dB).
- It isn't a mix-up of the channels either: on channel 1's recordings the second channel's numbers are worse by 0.12 dB, more than twice as much.

A voltage for each band could follow this. **Nothing was changed:** it would be a new fit chosen on recordings that have been looked at many times, for 0.05 dB. The [sixth test](SIXTH_TEST.md), made afterwards, found the same on four unopened recordings (+0.07 dB).

### Against 0.0.8: what changed and what didn't

Both versions on the same noise with jumps, at 44.1, 48, 96 and 192 kHz, in both models and all modes. `Tests/dsp/VersionTests.cpp` repeats this with every build, against the unchanged code of 0.0.8 in `Tests/reference`.

| | Left | Right |
|---|---|---|
| One channel; Mono | identical, bit for bit | identical |
| Dual Mono | identical | changed (the second channel) |
| **Stereo**, right 1 dB or more quieter | the same (error below -130 dB, or identical) | changed, error about -50 dB |
| **Stereo**, left quieter, or opposite polarity | **changed**, error about -45 to -54 dB, level up to 0.02 dB | changed, about -48 to -54 dB |
| Stereo, sound only on the left | identical | identical (silent) |
| Mid/Side | changed through the sides. The middle alone is the same; without sides identical | as left |

"The first channel is unchanged" is therefore about its numbers. In Stereo both encoders are linked, and where the right one leads, the left output follows it.

### The 363's new second channel (0.1.0)

| Error against channel 2, dB RMS | First channel's numbers | 0.0.9 | 0.1.0 |
|---|---|---|---|
| Recovery in noise, validation (2 recordings) | 0.31 | 0.37 | **0.29** |
| Recovery in noise, training (5, fitted in 0.1.0 only) | 0.29 | 0.34 | 0.26 |
| Recovery after sine bursts, 10 ms (fitted) | 0.37 | 0.22 | 0.14 |
| Recovery after sine bursts, 100 ms (fitted) | 0.34 | 0.17 | 0.17 |
| Recovery after sine bursts, 1000 ms (not used) | 0.34 | 0.16 | 0.19 |
| Attack / steady / level in noise, validation | 0.34 / 0.08 / 0.11 | 0.31 / 0.07 / 0.11 | 0.29 / 0.07 / 0.10 |

The [seventh test](SEVENTH_TEST.md#result-2027-01-01-confirmed) confirmed it on 14 unopened recordings of channel 2: recovery 0.28 dB, against 0.37 dB in 0.0.9 and 0.30 dB with the first channel's numbers, better in all 14. The sixth test's result belongs to 0.0.9.

- **Against 0.0.9** (`VersionTests.cpp`, every build): Vintage is identical bit for bit in every mode, and so are Modern's first channel in Dual Mono, one channel and Mono. In Stereo Modern's outputs change by up to 0.01 dB in level, error -50 dB or less.
- **Against 0.0.8** the table above still holds, with one exception: with sound only on the left, Modern's left output differs by rounding (-125 to -150 dB), because the silent encoder rests a trace higher.
- **Between the channels**, equal sound on both, in 5 ms: in Stereo up to 0.12 dB (0.0.9: 0.23). In Dual Mono up to 0.12 dB in steady sound (0.21), and up to 1.1 dB for a few milliseconds after a fall (0.8).

How different the two channels come out **in 0.0.9**, calculated with the same noise on both, Full, Air and Air Smooth. It wasn't repeated for 0.1.0, which changes the 363 only:

| | Steady, dB | 5 ms pieces of noise with jumps, RMS / most, dB |
|---|---|---|
| Stereo, both models | 0.04 to 0.06 | 0.05 / 0.1 |
| Dual Mono and Mid/Side, 362 | 0.1 | 0.16 to 0.18 / 1.5 |
| Dual Mono and Mid/Side, 363 | 0.01 | 0.07 / 0.7 |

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

REAPER 7.86 on macOS, VST3 and CLAP, 2026-12-31. Renders of noise with level jumps, compared with the engine run outside the host. Repeated on 2027-01-01 with the published package of 0.0.7 and
all ten controls: the same within these limits, -137 dB or lower at every sample rate with fixed settings, Difference -211. Bypassed, nothing is left. The delay is reported correctly (72 samples at 48 kHz, 64 at 96 kHz).

Repeated again on 2027-01-01 with the published package of 0.1.0. Every mode in both models and all four channel modes, 40 settings in VST3 and CLAP: identical to the engine, sample for sample. Against the sound code of 0.0.9 the same renders are identical in Vintage,
in Mono and on the left in Dual Mono; only Modern differs, through its second channel, as intended (in Stereo and Mid/Side on both outputs). Projects saved with 0.0.7 open with all settings in every channel mode. The rest is as in the table.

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
| Full | 2.0 | 6.6 | 3.8 | 2.1 | 0.0 |
| Air | 2.4 | 7.8 | 4.5 | 2.4 | 0.0 |
| Silk | 2.2 | 6.9 | 3.9 | 2.0 | 0.0 |

At equal amounts the highs get 4 to 5 dB wider here. At 0% nothing is left of it. Switching to Mid/Side adds an error 48 dB below the signal while it lasts (20 ms).

## Auto gain, calculated with pink noise: how much louder each mode is without it, dB

| Input, dBFS RMS | | Full | Air | Air Smooth | Presence | Silk |
|---|---|---|---|---|---|---|
| -40 | weighted | 10.5 | 10.1 | 12.1 | 8.9 | 7.0 |
| -40 | plain level | 9.0 | 7.0 | 8.9 | 6.0 | 4.3 |
| -20 | weighted | 2.4 | 2.0 | 3.0 | 1.7 | 1.4 |
| -20 | plain level | 1.5 | 0.6 | 1.3 | 0.5 | 0.3 |

With it, less than 0.1 dB is left. A plain level match would leave the high-band modes louder. The noise is made with a new recipe since 0.0.6; with it, 0.0.5 gives up to 0.2 dB more than the old table said. Speed for two
channels at 44.1 kHz, measured with 0.0.5: Dual Mono 0.66% of a core, Stereo 0.73%, with auto gain 0.95%.
