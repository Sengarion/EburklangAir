# Fifth test on unopened recordings

**Run once, on 2027-01-01: [all limits met](#result-2027-01-01-all-limits-met).** Method, limits and the list of recordings were fixed here before any of them was downloaded. The [fourth test](FOURTH_TEST.md) belongs to the model of 0.0.7. In 0.0.8 the 362's control circuit discharges
[only as fast as one of its transistors allows](CIRCUIT.md#the-transistor-that-limits-the-discharge-built-in-on-2027-01-01), and the 362's fitted numbers are new, so this model needs recordings of its own.
The 363's numbers are those of 0.0.7; it is tested all the same. The first channel of 0.0.9 has the numbers of this model; its [second channel](MEASUREMENTS.md#the-second-channel-since-009) has a [test of its own](SIXTH_TEST.md).

## What is tested

- The model of `Source/dsp/Encoder.h` with the numbers in `tools/fit/params/`, 4x oversampling: the plugin's Full mode at 100%.
- 24 of the 228 noise recordings in the dataset's test split that were never downloaded: 12 of each unit, 30 s each, about 190 MB. They are drawn at random with a fixed starting
  value from all that are left; the list is in [selection.json](fifth_test/selection.json). The script refuses inputs that were used before.
- As before, this is noise whose level jumps between -54 and -12 dBFS. It says nothing about music, sines, overload or other units, and the dataset doesn't say which channel was recorded.
- **Not** Air, Air Smooth, Presence or Silk. Nobody recorded hardware modified for Air, so it stays a calculation from the tested model. The other three are not in any hardware.

## Limits

The same as in the second, third and fourth test.

| | Limit | Validation recordings, 362 / 363 |
|---|---|---|
| Level error, all recordings of a unit, dB RMS | at most 0.20 | 0.10 / 0.11 |
| Waveform error, every single recording, dB relative to the hardware | at most -27 | worst -30.6 / -35.3 |
| Phase between loud and quiet passages, degrees RMS | at most 1.5 | 0.5 / 0.5 |
| Average level error in each of the six frequency ranges, dB | within ±0.20 | largest +0.10 / +0.08 |
| Each unit's own model beats the other unit's in level | yes | 0.32 / 0.27 for the other |

Reported without a limit: everything the fourth test reported, above all the 362's recovery, 12 to 105 ms after a sudden fall, which this model was changed for (0.26 dB RMS on the validation recordings, 0.35 in 0.0.7).
Afterwards the model of 0.0.7 is measured on the same recordings (`fifth_test.py again`), to see whether the change helped.

## Rules

1. Everything is committed first, in a clone of the public repository. The script refuses to run otherwise, and refuses to run twice. `EBURKLANGAIR_BUILD` names the build folder, if it is elsewhere.
   The commits are made public together with the result, and only if 0.0.8 is published. The earlier tests had them public before.
2. Whatever comes out is reported. The model isn't tuned on these recordings afterwards. If a limit is missed, 0.0.8 isn't published with this model.
3. The result names the full commit, checksums of parameters, code and library, the dataset's revision, the compiler and the rates.

```bash
.venv/bin/python tools/validation/fifth_test.py rehearse
```
```bash
.venv/bin/python tools/validation/fifth_test.py download
```
```bash
.venv/bin/python tools/validation/fifth_test.py test
```

## Result, 2027-01-01: all limits met

| | Limit | 362 | 363 |
|---|---|---|---|
| Level error, dB RMS | at most 0.20 | **0.11** (0.09 to 0.13) | **0.12** (0.11 to 0.13) |
| Waveform error, worst recording, dB | at most -27 | **-30.1** | **-34.5** |
| Phase, degrees RMS | at most 1.5 | **0.5** (0.5 to 0.6) | **0.5** (0.5 to 0.6) |
| Largest average error in a frequency range, dB | within ±0.20 | **+0.07** | **-0.06** |
| Level error with the other unit's model, dB RMS | larger | 0.28 | 0.32 |

In brackets: 95% intervals. Without a model the level error is 7.6 and 7.3 dB, and the best waveform error -14.9 and -15.8 dB.

## Against 0.0.6 and 0.0.7, on the same recordings

| | 362, 0.0.6 | 0.0.7 | 0.0.8 | 363, 0.0.6 | 0.0.7 | 0.0.8 |
|---|---|---|---|---|---|---|
| **Recovery, 12 to 105 ms after a jump down, dB RMS** | 0.33 | 0.43 | **0.31** | 0.34 | 0.32 | 0.32 |
| Attack, first 12 ms after a jump up, dB RMS | 0.65 | 0.33 | **0.33** | 0.70 | 0.39 | 0.39 |
| Level error, dB RMS | 0.13 | 0.14 | **0.11** | 0.13 | 0.12 | 0.12 |
| Waveform error, worst recording, dB | -30.1 | -30.0 | **-30.1** | -33.4 | -34.5 | -34.5 |
| Phase, degrees RMS | **0.5** | 0.6 | **0.5** | 0.5 | 0.5 | 0.5 |
| 95% of all values within, dB | 0.22 | 0.26 | **0.21** | 0.21 | 0.21 | 0.21 |
| Largest single error, dB | 2.6 | 2.4 | **2.3** | 3.9 | 3.9 | 3.9 |

| Range, RMS error, dB | 362, 0.0.6 | 0.0.7 | 0.0.8 | 363, 0.0.6 | 0.0.7 | 0.0.8 |
|---|---|---|---|---|---|---|
| 30 to 170 Hz | 0.18 | 0.18 | 0.17 | 0.18 | 0.16 | 0.16 |
| to 700 Hz | 0.14 | 0.16 | 0.12 | 0.14 | 0.13 | 0.13 |
| to 2 kHz | 0.14 | 0.17 | 0.12 | 0.13 | 0.10 | 0.10 |
| to 5 kHz | 0.09 | 0.10 | 0.08 | 0.11 | 0.10 | 0.10 |
| to 10 kHz | 0.11 | 0.11 | 0.10 | 0.13 | 0.13 | 0.13 |
| to 18 kHz | 0.13 | 0.13 | 0.12 | 0.15 | 0.14 | 0.14 |

- **The 362's recovery is what the change was for:** its error falls from 0.43 to 0.31 dB, a little below that of 0.0.6, and the better attack of 0.0.7 stays. Level and phase follow.
- **The 363 is unchanged**, as it should be: its numbers are the same.
- In single recordings of the 362 the recovery error lies between 0.15 and 0.41 dB. Twelve recordings of one unit don't say how another one would do.
- These recordings are used up now: no tuning and no choosing on them.

All numbers, every recording alone, and what they were made with: [result.json](fifth_test/result.json). The commit named there is `99229d0ee632f855479b2bbc86f7e5870a18048c`. Unlike in the earlier tests it wasn't public yet when the recordings were opened.
0.0.6 and 0.0.7 were measured with the code of `c733a78` and `f2bb557` and this script; the numbers are in [earlier_versions.json](fifth_test/earlier_versions.json).

The scripts of the second to fifth test stay exactly as they were, because the results name their checksums. Their safeguards are partly Python's `assert`, which `python -O` leaves out. From the sixth test on they are in `tools/validation/guards.py`, which doesn't depend on that.
