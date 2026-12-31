# Methods

Levels of sines are dBFS peak, levels of noise dBFS RMS. Hardware gain is relative to the converter-only recording.

## Calibration (`tools/measurement/characterise.py`)

| | 362 ch1 | 362 ch2 | 363 ch1 | 363 ch2 | converters |
|---|---|---|---|---|---|
| Reference tone (+4 dBu), dBFS peak | -9.22 | -9.32 | -9.10 | -9.17 | |
| Reference tone, dBFS RMS | -11.97 | -11.93 | -12.04 | -12.12 | |
| Delay, samples | 0.99 | 1.00 | 0.63 | 0.63 | 0.22 |
| Noise floor, dBFS RMS, 20 Hz to 20 kHz | -89 | -89 | -86 | -87 | -116 |

The converters lose 0.13 dB up to 10 kHz and 0.15 dB from 10 to 18 kHz. Above that they cut steeply: 2 dB at 19 kHz, 20 dB at 20 kHz. Their
filter turns the phase by 90 degrees near 18 kHz.

The noise recordings' inputs go up to 22 kHz, which the hardware never received. The model therefore gets them with half of the converters' cut (in dB) applied.
That half of it lies before the hardware is assumed. None or all of it fits slightly worse.

**Noise floor and uncertainty** (`tools/measurement/floor_and_response.py`). The floor was taken next to a tone at -60 dBFS, so it includes the 10 to 15 dB by which the
hardware lifts quiet sound. Settled gain scatters by 0.002 to 0.003 dB between windows of 0.25 s. What limits the figures is something else: two channels of one unit
differ by 0.06 to 0.21 dB, and the share of the converters' cut above 18 kHz is assumed. Every recording exists once, so how well a repeat would agree isn't known.

## Scores

- **Settled gain:** the slow sine ramps, in windows of 0.25 s.
- **Attack:** gain from 1 to 10 ms after a step up, in steps of 0.5 ms (from 5 ms at 500 Hz). **Recovery:** from 5 to 60 ms after the burst (10 to
  100 ms at 500 Hz). Sines of 500 Hz, 5 kHz and 18 kHz.
- **Noise:** level in six bands from 30 Hz to 18 kHz, in frames of 12 ms (93 ms for the lowest band).
- **Waveform** (`tools/validation/compare.py`): model and input go through the measured converter response first. Without that, even the
  converters alone score -2.9 dB against their own input. A delay is fitted; gain is reported with and without fitting.
- **Phase** (in the fit): how far the phase of the noise recordings turns between loud and quiet passages, from 2 to 17 kHz. In this difference the
  converters and the delay cancel out.
- **Response** (`tools/validation/response.py`): gain and phase per frequency at five levels of the slow noise ramp. The levels and the high-frequency phase
  of this recording aren't fitted. The low-frequency coupling was fitted to its gain and phase from 40 to
  200 Hz (channel 1).
- **Distortion** (`tools/validation/distortion.py`): harmonics on the slow sine ramps, and what the model folds back.
- **First 3 ms after a step:** peak level, because the attack score starts too late to see it.

## Mistakes found

- The lowest noise band first had a single frequency bin, whose random dips gave errors of 30 dB. It now uses longer frames.
- The first waveform comparison ignored the converters' phase.
- **Converter loss.** Noise was corrected by 0.29 dB at every frequency. That figure came from a method that phase shift upsets; measured per
  range it is 0.13 dB, and 0.46 dB at the top.
- **Burst score.** It covered whole recordings, in which the recovery is under 1% of the time. A score of 0.26 dB hid errors of more than 1 dB.
- **Parts of the low bands.** They were assumed equal to band 4's. They aren't: see [Circuit](CIRCUIT.md).
- **Resampling.** The usual resampler around the model lost 0.3 dB at 18 kHz and 2 dB at 20 kHz. The fit made up for it with wrong
  values. Resampling is now exact.
- **Top noise range.** It ran to 20 kHz, into the converters' steep edge. It now ends at 18 kHz.
- **Sound the hardware never got.** The model received noise up to 22 kHz, compressed more because of it, and seemed 0.3 dB too low above 10 kHz.
- **Fit and score at different rates.** The fit ran at 2x and the score at 4x. The filters differ by up to 0.5 dB at 18 kHz between the two. Both use 4x now.
- **Levels alone don't settle the filters.** Without phase, the fit chose a band roll-off of 60 kHz that was 15 degrees or more off in the top octave at quiet
  levels, and part tolerances of 5% to make up for it. With phase, neither was needed.
- **Delay per level.** The first phase comparison estimated the delay at each level separately, which hid that error.
- **Stuck fits.** Twice the optimiser stopped without moving, which looked like "no gain". New numbers are now also tried from shifted starting values.
