# Fourth test on unopened recordings

**Not run yet.** Method, limits and the list of recordings are fixed here before any of them is downloaded. The [third test](THIRD_TEST.md) belongs to the model of 0.0.6. In 0.0.7 the control circuit's
diodes [conduct gradually](CIRCUIT.md#the-diodes-conduct-gradually-built-in-on-2027-01-01), and every fitted number is new, so this model needs recordings of its own.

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
