# Third test on unopened recordings

Method, limits and the list of recordings were fixed here before any of them was downloaded. The [second test](SECOND_TEST.md) belongs to the model of 0.0.5. In 0.0.6 the detector also hears the band before its
gain cell, as in the [circuit](CIRCUIT.md#the-detectors-second-input-s-found-on-2026-12-31), and every fitted number is new, so this model needs recordings of its own.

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
