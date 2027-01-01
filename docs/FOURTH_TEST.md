# Fourth test on unopened recordings

**Run once, on 2027-01-01: [all limits met](#result-2027-01-01-all-limits-met).** Method, limits and the list of recordings were fixed here before any of them was downloaded. The [third test](THIRD_TEST.md) belongs to the model of 0.0.6. In 0.0.7 the control circuit's
diodes [conduct gradually](CIRCUIT.md#the-diodes-conduct-gradually-built-in-on-2027-01-01), and every fitted number is new, so this model needs recordings of its own.

**The model has changed once more since:** 0.0.8 has a [fifth test](FIFTH_TEST.md) of its own, and the results here don't apply to it.

## What is tested

- The model of `Source/dsp/Encoder.h` with the numbers in `tools/fit/params/`, 4x oversampling: the plugin's Full mode at 100%.
- 24 of the 252 noise recordings in the dataset's test split that were never downloaded: 12 of each unit, 30 s each, about 190 MB. They are drawn at random with a fixed starting
  value from all that are left; the list is in [selection.json](fourth_test/selection.json). The script refuses inputs that were used before.
- As before, this is noise whose level jumps between -54 and -12 dBFS. It says nothing about music, sines, overload or other units, and the dataset doesn't say which channel was recorded.
- **Not** Air, Air Smooth, Presence or Silk. Nobody recorded hardware modified for Air, so it stays a calculation from the tested model. The other three are not in any hardware.

## Limits

The same as in the second and third test.

| | Limit | Validation recordings, 362 / 363 |
|---|---|---|
| Level error, all recordings of a unit, dB RMS | at most 0.20 | 0.13 / 0.11 |
| Waveform error, every single recording, dB relative to the hardware | at most -27 | worst -30.6 / -35.3 |
| Phase between loud and quiet passages, degrees RMS | at most 1.5 | 0.6 / 0.5 |
| Average level error in each of the six frequency ranges, dB | within ±0.20 | largest +0.11 / +0.08 |
| Each unit's own model beats the other unit's in level | yes | 0.32 / 0.31 for the other |

Reported without a limit: everything the third test reported, above all the first 12 ms after a sudden rise, which this model was changed for (0.35 / 0.34 dB RMS on the validation recordings).
Afterwards the model of 0.0.6 is measured on the same recordings (`fourth_test.py again`), to see whether the change helped.

## Rules

1. Everything is committed first, in a clone of the public repository, so that anyone can look up the commit in the result. The script refuses to run otherwise, and refuses to run twice.
   `EBURKLANGAIR_BUILD` names the build folder, if it is elsewhere.
2. Whatever comes out is reported. The model isn't tuned on these recordings afterwards. If a limit is missed, 0.0.7 isn't published with this model.
3. The result names the full commit, checksums of parameters, code and library, the dataset's revision, the compiler and the rates.

```bash
.venv/bin/python tools/validation/fourth_test.py rehearse
```
```bash
.venv/bin/python tools/validation/fourth_test.py download
```
```bash
.venv/bin/python tools/validation/fourth_test.py test
```

## Result, 2027-01-01: all limits met

| | Limit | 362 | 363 |
|---|---|---|---|
| Level error, dB RMS | at most 0.20 | **0.15** (0.12 to 0.17) | **0.12** (0.11 to 0.12) |
| Waveform error, worst recording, dB | at most -27 | **-30.2** | **-35.2** |
| Phase, degrees RMS | at most 1.5 | **0.7** (0.6 to 0.8) | **0.5** (0.5 to 0.6) |
| Largest average error in a frequency range, dB | within ±0.20 | **-0.08** | **+0.06** |
| Level error with the other unit's model, dB RMS | larger | 0.25 | 0.33 |

In brackets: 95% intervals. Without a model the level error is 7.3 and 7.1 dB, and the best waveform error -15.8 and -15.5 dB.

## Against 0.0.6, on the same recordings

| | 362, 0.0.6 | 362, 0.0.7 | 363, 0.0.6 | 363, 0.0.7 |
|---|---|---|---|---|
| **Attack, first 12 ms after a jump up, dB RMS** | 0.65 | **0.31** | 0.66 | **0.32** |
| Recovery, 12 to 105 ms after a jump down, dB RMS | **0.33** | 0.45 | 0.35 | **0.32** |
| Level error, dB RMS | **0.13** | 0.15 | 0.13 | **0.12** |
| Waveform error, worst recording, dB | **-30.4** | -30.2 | -34.8 | **-35.2** |
| Phase, degrees RMS | **0.6** | 0.7 | 0.5 | 0.5 |
| 95% of all values within, dB | **0.25** | 0.32 | 0.21 | **0.20** |
| Largest single error, dB | 3.8 | **3.2** | 4.2 | **2.4** |

| Range, RMS error, dB | 362, 0.0.6 | 362, 0.0.7 | 363, 0.0.6 | 363, 0.0.7 |
|---|---|---|---|---|
| 30 to 170 Hz | 0.19 | 0.19 | 0.18 | 0.16 |
| to 700 Hz | 0.14 | 0.18 | 0.14 | 0.12 |
| to 2 kHz | 0.15 | 0.19 | 0.12 | 0.10 |
| to 5 kHz | 0.10 | 0.11 | 0.11 | 0.09 |
| to 10 kHz | 0.11 | 0.11 | 0.13 | 0.13 |
| to 18 kHz | 0.13 | 0.13 | 0.14 | 0.14 |

- **The attack is what the change was for:** its error is halved in both units.
- **The 363 is better or equal in every line.**
- **The 362 pays for it:** its recovery after a jump down is further off, and with it the level, mostly from 170 Hz to 2 kHz, and the phase. Why isn't known yet; it is an [open question](RESEARCH.md). It isn't tuned on these recordings.
- These recordings are used up now: no tuning and no choosing on them.

All numbers, every recording alone, and what they were made with: [result.json](fourth_test/result.json). The commit named there, `f324a8bc743a4ff1ef3b8a18cca6f2d9886da402`, is public; it was published before the recordings were opened.
0.0.6 was measured with the code of `c733a78` and this script.
