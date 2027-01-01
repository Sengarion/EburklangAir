# Second test on unopened recordings

**Prepared, not run.** The first [final test](FINAL_TEST.md) belongs to the model of that day. The low end, the third harmonic and the highs were changed afterwards, so the present
model needs recordings of its own. Method, limits and the list of recordings are fixed here before any of them is downloaded.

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
