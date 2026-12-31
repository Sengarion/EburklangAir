# Methods

Levels of sines are dBFS peak, levels of noise dBFS RMS. Hardware gain is relative to the converter-only recording.

## Calibration (`tools/measurement/characterise.py`)

| | 362 ch1 | 362 ch2 | 363 ch1 | 363 ch2 | converters |
|---|---|---|---|---|---|
| Reference tone (+4 dBu), dBFS peak | -9.22 | -9.32 | -9.10 | -9.17 | |
| Reference tone, dBFS RMS | -11.97 | -11.93 | -12.04 | -12.12 | |
| Delay, samples | 0.99 | 1.00 | 0.63 | 0.63 | 0.22 |

The converters lose 0.13 dB up to 10 kHz, and 0.46 dB in the range from 10 to 20 kHz. Their steep filter turns the phase by 90 degrees near 18 kHz.

## Scores

- **Settled gain:** the slow sine ramps, in windows of 0.25 s.
- **Attack:** gain from 1 to 10 ms after a step up, in steps of 0.5 ms (from 5 ms at 500 Hz). **Recovery:** from 5 to 60 ms after the burst (10 to
  100 ms at 500 Hz). Sines of 500 Hz, 5 kHz and 18 kHz.
- **Noise:** level in six bands from 30 Hz to 20 kHz, in frames of 12 ms (93 ms for the lowest band).
- **Waveform** (`tools/validation/compare.py`): model and input go through the measured converter response first. Without that, even the
  converters alone score -2.9 dB against their own input. A delay is fitted; gain is reported with and without fitting.
- **First 3 ms after a step:** peak level, because the attack score starts too late to see it.

## Mistakes found

- The lowest noise band first had a single frequency bin, whose random dips gave errors of 30 dB. It now uses longer frames.
- The first waveform comparison ignored the converters' phase.
- **Converter loss.** Noise was corrected by 0.29 dB at every frequency. That figure came from a method that phase shift upsets; measured per
  range it is 0.13 dB, and 0.46 dB at the top.
- **Burst score.** It covered whole recordings, in which the recovery is under 1% of the time. A score of 0.26 dB hid errors of more than 1 dB.
- **Parts of the low bands.** They were assumed equal to band 4's. They aren't: see [Circuit](CIRCUIT.md).
