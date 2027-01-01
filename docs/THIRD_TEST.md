# Third test on unopened recordings

**Run once, on 2026-12-31: [all limits met](#result-2026-12-31-all-limits-met).** Method, limits and the list of recordings were fixed here before any of them was downloaded. The [second test](SECOND_TEST.md) belongs to the model of 0.0.5. In 0.0.6 the detector also hears the band before its
gain cell, as in the [circuit](CIRCUIT.md#the-detectors-second-input-s-found-on-2026-12-31), and every fitted number is new, so this model needs recordings of its own.

**The model has changed twice more since:** 0.0.7 has a [fourth test](FOURTH_TEST.md) and 0.0.8 a [fifth](FIFTH_TEST.md) of its own, and the results here don't apply to them.

## What is tested

- The model of `Source/dsp/Encoder.h` with the numbers in `tools/fit/params/`, 4x oversampling: the plugin's Full mode at 100%.
- 24 of the 276 noise recordings in the dataset's test split that were never downloaded: 12 of each unit, 30 s each, about 190 MB. They are drawn at random with a fixed starting
  value from all that are left; the list is in [selection.json](third_test/selection.json). The script refuses inputs that were used before.
- As before, this is noise whose level jumps between -54 and -12 dBFS. It says nothing about music, sines, overload or other units, and the dataset doesn't say which channel was recorded.
- **Not** Air, Air Smooth, Presence or Silk. Nobody recorded hardware modified for Air, so it stays a calculation from the tested model. The other three are not in any hardware.

## Limits

The same as in the second test.

| | Limit | Validation recordings, 362 / 363 |
|---|---|---|
| Level error, all recordings of a unit, dB RMS | at most 0.20 | 0.13 / 0.12 |
| Waveform error, every single recording, dB relative to the hardware | at most -27 | worst -30.7 / -34.7 |
| Phase between loud and quiet passages, degrees RMS | at most 1.5 | 0.4 / 0.5 |
| Average level error in each of the six frequency ranges, dB | within ±0.20 | largest +0.11 / +0.07 |
| Each unit's own model beats the other unit's in level | yes | 0.34 / 0.27 for the other |

Reported without a limit: everything the second test reported. Afterwards the model of 0.0.5 is measured on the same recordings (`third_test.py again`), to see whether the change helped.

## Rules

1. Everything is committed first, in a clone of the public repository, so that anyone can look up the commit in the result. The script refuses to run otherwise, and refuses to run twice.
   `EBURKLANGAIR_BUILD` names the build folder, if it is elsewhere.
2. Whatever comes out is reported. The model isn't tuned on these recordings afterwards. If a limit is missed, 0.0.6 isn't published with this model.
3. The result names the full commit, checksums of parameters, code and library, the dataset's revision, the compiler and the rates.

```bash
.venv/bin/python tools/validation/third_test.py rehearse
```
```bash
.venv/bin/python tools/validation/third_test.py download
```
```bash
.venv/bin/python tools/validation/third_test.py test
```

## Result, 2026-12-31: all limits met

| | Limit | 362 | 363 |
|---|---|---|---|
| Level error, dB RMS | at most 0.20 | **0.11** (0.10 to 0.12) | **0.14** (0.13 to 0.14) |
| Waveform error, worst recording, dB | at most -27 | **-30.5** | **-34.4** |
| Phase, degrees RMS | at most 1.5 | **0.4** (0.4 to 0.5) | **0.5** (0.5 to 0.6) |
| Largest average error in a frequency range, dB | within ±0.20 | **+0.10** | **-0.07** |
| Level error with the other unit's model, dB RMS | larger | 0.29 | 0.30 |

In brackets: 95% intervals. Without a model the level error is 7.4 dB, and the best waveform error -15.1 and -14.2 dB.

## Against 0.0.5, on the same recordings

| | 362, 0.0.5 | 362, 0.0.6 | 363, 0.0.5 | 363, 0.0.6 |
|---|---|---|---|---|
| Level error, dB RMS | 0.14 | **0.11** | 0.15 | **0.14** |
| Waveform error, worst recording, dB | -29.9 | **-30.5** | -30.5 | **-34.4** |
| Phase, degrees RMS | 0.8 | **0.4** | 0.7 | **0.5** |
| Recovery, 12 to 105 ms after a jump down, dB RMS | 0.40 | **0.28** | 0.39 | **0.34** |
| Attack, first 12 ms after a jump up, dB RMS | **0.49** | 0.64 | **0.58** | 0.69 |
| 95% of all values within, dB | 0.23 | **0.17** | 0.24 | **0.22** |
| Largest single error, dB | 2.7 | 2.7 | 2.8 | 2.7 |

| Range, RMS error, dB | 362, 0.0.5 | 362, 0.0.6 | 363, 0.0.5 | 363, 0.0.6 |
|---|---|---|---|---|
| 30 to 170 Hz | 0.23 | 0.17 | 0.23 | 0.16 |
| to 700 Hz | 0.14 | 0.11 | 0.15 | 0.14 |
| to 2 kHz | 0.14 | 0.11 | 0.13 | 0.12 |
| to 5 kHz | 0.10 | 0.08 | 0.12 | 0.11 |
| to 10 kHz | 0.11 | 0.10 | 0.14 | 0.14 |
| to 18 kHz | 0.16 | 0.13 | 0.15 | 0.15 |

- **Better or equal in both tables, but for one line:** the first 12 ms after a sudden rise of 10 dB or more are further off than in 0.0.5. Why isn't known yet; it is an [open question](RESEARCH.md). It isn't tuned on these recordings.
- The gain is clear for the 362. In level it is small for the 363 (its average error went from -0.02 to -0.03 dB, its median error stayed at 0.06 dB), where phase and waveform improve most.
- **Phase** comes from 11 recordings per unit. 01573 (362) and 00832 (363) have no passage loud enough to compare with; their value is empty (`null`, the script wrote NaN).
- These recordings are used up now: no tuning and no choosing on them.

All numbers, every recording alone, and what they were made with: [result.json](third_test/result.json). The commit named there, `8af9b042f523235c2ba828d13a061f88fb3e3b89`, is public; it was published before the recordings were opened. 0.0.5 was
measured with the code of `5d8abc6` and this script.
