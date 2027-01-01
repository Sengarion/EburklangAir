# Second test on unopened recordings

**Run once, on 2026-12-31: [all limits met](#result-2026-12-31-all-limits-met).** The first [final test](FINAL_TEST.md) belongs to the model of that day. The low end, the third harmonic and the highs were changed afterwards, so the
model of 0.0.5 needed recordings of its own. That of 0.0.6 has a [third test](THIRD_TEST.md). Method, limits and the list of recordings were fixed here before any of them was downloaded.

## What is tested

- The model of `Source/dsp/Encoder.h` with the numbers in `tools/fit/params/`, 4x oversampling: the plugin's Full mode at 100%.
- 24 of the 300 noise recordings in the dataset's test split that were never downloaded: 12 of each unit, 30 s each, about 190 MB. They are drawn at random with a fixed starting
  value from all that are left; the list is in [selection.json](second_test/selection.json). Every recording in the dataset has an input of its own, and the script refuses inputs that were used before.
- As before, this is noise whose level jumps between -54 and -12 dBFS. It says nothing about music, sines, overload or other units, and the dataset doesn't say which channel was recorded.
- **Not** Air, Air Smooth, Presence or Silk. Nobody recorded hardware modified for Air, so it stays a calculation from the tested model. The other three are not in any hardware.

## Limits

The first three are those of the first test. The fourth is new; it would show a wrong tone even if the errors average out.

| | Limit | Validation recordings, 362 / 363 |
|---|---|---|
| Level error, all recordings of a unit, dB RMS | at most 0.20 | 0.15 / 0.14 |
| Waveform error, every single recording, dB relative to the hardware | at most -27 | worst -29.6 / -30.6 |
| Phase between loud and quiet passages, degrees RMS | at most 1.5 | 0.8 / 0.8 |
| Average level error in each of the six frequency ranges, dB | within ±0.20 | largest +0.17 / +0.14 |
| Each unit's own model beats the other unit's in level | yes | 0.34 / 0.33 for the other |

Reported without a limit: error in each range, median, 95th percentile and largest error, attack (the first 12 ms after a jump up of 10 dB or more), recovery (12 to 105 ms after a jump down),
every recording alone, and 95% intervals from drawing the recordings again with replacement.

## Rules

1. Everything is committed first, in a clone of the public repository, so that anyone can look up the commit in the result. The script refuses to run otherwise, and refuses to run twice.
   `EBURKLANGAIR_BUILD` names the build folder, if it is elsewhere.
2. Whatever comes out is reported. The model isn't tuned on these recordings afterwards.
3. The result names the full commit, checksums of parameters, code and library, the dataset's revision, the compiler and the rates.

```bash
.venv/bin/python tools/validation/second_test.py rehearse
```
```bash
.venv/bin/python tools/validation/second_test.py download
```
```bash
.venv/bin/python tools/validation/second_test.py test
```

## Result, 2026-12-31: all limits met

| | Limit | 362 | 363 |
|---|---|---|---|
| Level error, dB RMS | at most 0.20 | **0.14** (0.13 to 0.15) | **0.15** (0.14 to 0.15) |
| Waveform error, worst recording, dB | at most -27 | **-29.7** | **-30.5** |
| Phase, degrees RMS | at most 1.5 | **0.8** (0.7 to 0.9) | **0.7** (0.7 to 0.7) |
| Largest average error in a frequency range, dB | within ±0.20 | **+0.12** | **+0.10** |
| Level error with the other unit's model, dB RMS | larger | 0.27 | 0.34 |

In brackets: 95% intervals. Without a model the level error is 7.8 and 7.4 dB, and the best waveform error -16.2 and -15.4 dB.

| Without a limit, dB | 362 | 363 |
|---|---|---|
| Average error | +0.01 | -0.01 |
| Half of all values within | 0.06 | 0.06 |
| 95% of all values within | 0.24 | 0.25 |
| Largest single error | 3.3 | 2.4 |
| Attack, RMS | 0.46 (0.38 to 0.53) | 0.55 (0.51 to 0.59) |
| Recovery, RMS | 0.44 (0.37 to 0.50) | 0.38 (0.36 to 0.40) |

| Range | 362: RMS, average | 363: RMS, average |
|---|---|---|
| 30 to 170 Hz | 0.21, +0.12 | 0.24, +0.10 |
| to 700 Hz | 0.15, -0.03 | 0.16, -0.07 |
| to 2 kHz | 0.15, -0.05 | 0.14, -0.04 |
| to 5 kHz | 0.10, -0.00 | 0.13, +0.03 |
| to 10 kHz | 0.12, +0.02 | 0.14, -0.05 |
| to 18 kHz | 0.16, +0.07 | 0.16, +0.03 |

- **Large errors are rare and short.** 0.24% (362) and 0.29% (363) of all values are off by more than 1 dB. About three quarters of those lie within 50 ms of a level jump of 10 dB or more, as does the largest,
  3.3 dB between 170 and 700 Hz in recording 00906. Counted after the test, for this description only.
- **The lowest range is the weakest**, about 0.1 dB too loud on average. That was known. From 10 to 18 kHz the average is now +0.07 and +0.03 dB, in the first test it was 0.05 to 0.15 dB.
- **Against the first test** the scores are about the same: 0.14 dB for both units there. The recordings differ, so small differences between the two mean nothing.
- **Phase of the 362 comes from 11 recordings.** 00554 has no passage loud enough to compare with; its value is empty (`null`, the script wrote NaN).
- These recordings are used up now: no tuning and no choosing on them.

All numbers, every recording alone, and what they were made with: [result.json](second_test/result.json). The commit named there, `147ba0ce4791f0794a68e1e7032d10c3e735a4ab`, is public; it was published before the recordings were opened.
