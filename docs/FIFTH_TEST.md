# Fifth test on unopened recordings

Not run yet. Method, limits and the list of recordings are fixed here before any of them is downloaded. The [fourth test](FOURTH_TEST.md) belongs to the model of 0.0.7. In 0.0.8 the 362's control circuit discharges
[only as fast as one of its transistors allows](CIRCUIT.md#the-transistor-that-limits-the-discharge-built-in-on-2027-01-01-not-released-yet), and the 362's fitted numbers are new, so this model needs recordings of its own.
The 363's numbers are those of 0.0.7; it is tested all the same.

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
