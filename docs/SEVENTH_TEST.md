# Seventh test: the 363's new second channel, on unopened recordings

**Prepared, not run.** Nothing has been downloaded. Method, limits and the list of recordings are fixed and public here first. They decide whether 0.1.0 is published.

## What is tested

The [sixth test](SIXTH_TEST.md) confirmed the second channel of the 362 and not that of the 363. In 0.1.0 the 363 has [another one](TRIAL_363_SECOND.md), with a voltage of D408 for each band. The 362 and both first channels are bit for bit those of 0.0.9, so only the 363 is tested.

- Three sets of numbers on the same recordings, in Full at 100%, 4x oversampling: the **first channel's**, the second channel's of **0.0.9** ([second_0.0.9.json](seventh_test/second_0.0.9.json)) and the second channel's of **0.1.0** (`tools/fit/params/second.json`).
- 24 of the 89 noise recordings of the 363 in the dataset's test split that were never downloaded, about 190 MB, drawn at random with a fixed starting value ([selection.json](seventh_test/selection.json)). So far 11 of 22 of the 363's recordings came from channel 2, so about 12 are expected.
- Not tested: music, other units, the other modes, Stereo's link, and whether anybody prefers the sound.

Which channel made a recording, what recovery, attack, steady, level and balance are, the paired differences with their 95% intervals, and the words *better*, *no worse*, *worse* and *not decided*: all exactly as in the [sixth test](SIXTH_TEST.md#which-channel-made-a-recording), with the same code (`paired.py`) and the same 0.05 dB margin.
The channel is inferred from the hum, not named by the dataset.

## When 0.1.0 is published

Only if all of this holds on channel 2's recordings:

1. There are at least 6 of them.
2. Recovery is *better* than with the first channel's numbers. This is the main question the 0.0.9 version missed.
3. Recovery is *better* than in 0.0.9.
4. Attack, steady sound and level are *better* or *no worse* than with the first channel's numbers.
5. Level at most 0.20 dB RMS, its average within 0.20 dB in every range, and the waveform error at most -27 dB in every recording.

If one is missed, 0.1.0 isn't published, and the result is written here all the same. Recovery above 5 kHz, channel balance and channel 1's recordings are reported and decide nothing.

## Rehearsal, 2027-01-01

The same script on the 7 training and validation recordings of channel 2 ([rehearsal.json](seventh_test/rehearsal.json)). Five of them were used for the fit and two for the choice, so this only says that the script works and what to expect:

| Channel 2's recordings, dB RMS | First | 0.0.9 | 0.1.0 | 0.1.0 minus first | 0.1.0 minus 0.0.9 |
|---|---|---|---|---|---|
| Recovery | 0.30 | 0.35 | 0.27 | -0.03 (-0.04 to -0.02) | -0.08 (-0.09 to -0.08) |
| Recovery above 5 kHz | 0.31 | 0.30 | 0.29 | -0.01 (-0.04 to +0.01) | -0.01 (-0.01 to -0.00) |
| Attack | 0.31 | 0.30 | 0.29 | -0.02 (-0.05 to +0.01) | -0.01 (-0.03 to +0.01) |
| Steady | 0.08 | 0.08 | 0.08 | -0.00 (-0.01 to +0.00) | -0.00 (-0.01 to +0.00) |
| Level | 0.11 | 0.12 | 0.11 | -0.00 (-0.01 to +0.00) | -0.01 (-0.01 to -0.01) |

The gain over the first channel's numbers is small, 0.03 dB. Condition 2 can be missed.

## Rules

Those of the [sixth test](SIXTH_TEST.md#rules): the commit with method, numbers and limits has to be public before the script downloads or opens anything; it opens the recordings once; whatever comes out is reported, every recording alone; nothing is tuned or chosen on them afterwards.

```bash
.venv/bin/python tools/validation/seventh_test.py rehearse
```
```bash
.venv/bin/python tools/validation/seventh_test.py download
```
```bash
.venv/bin/python tools/validation/seventh_test.py test
```
