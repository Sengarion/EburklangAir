# Seventh test: the 363's new second channel, on unopened recordings

**Run once, on 2027-01-01: [the 363's new second channel is confirmed, all limits met](#result-2027-01-01-confirmed).** Method, limits and the list of recordings were fixed and public here before any of them was downloaded. They decided whether 0.1.0 was published.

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

## Result, 2027-01-01: confirmed

14 of the 24 recordings came from channel 2, 7 from channel 1. Three (00796, 01850, 02987) have too little silence to read the hum and are in neither group. Channel 2's recordings, error in dB RMS; in brackets the mean difference and its 95% interval:

| 14 recordings | First | 0.0.9 | 0.1.0 | 0.1.0 minus first | 0.1.0 minus 0.0.9 |
|---|---|---|---|---|---|
| **Recovery** | 0.30 | 0.37 | **0.28** | -0.02 (-0.03 to -0.01), **better**, in 14 of 14 | -0.09 (-0.10 to -0.08), **better**, in 14 of 14 |
| Recovery above 5 kHz | 0.30 | 0.31 | 0.31 | +0.01 (-0.01 to +0.03), no worse, better in 6 of 14 | -0.00 (-0.01 to +0.00), no worse |
| Attack | 0.32 | 0.32 | 0.32 | -0.00 (-0.01 to -0.00), better | -0.00 (-0.01 to +0.00), no worse |
| Steady | 0.09 | 0.08 | 0.08 | -0.01 (-0.02 to -0.01), better | -0.00 (-0.01 to +0.00), no worse |
| Level | 0.12 | 0.12 | 0.11 | -0.01 (-0.01 to -0.01), better | -0.01 (-0.01 to -0.01), better |

- **All conditions are met.** Level 0.11 dB RMS (limit 0.20), its average at most 0.05 dB off in a range (0.20), waveform error at most -34.3 dB (-27).
- **How large it is:** the gain over 0.0.9 is clear. Over the first channel's numbers it is small, 0.02 dB, but the same in every recording. It comes from below 5 kHz; above, nothing is gained.
- **The sixth test's finding holds:** on these recordings too, 0.0.9's second channel recovers worse than the first channel's numbers (0.37 against 0.30 dB).
- **The channels' names hold:** on channel 1's 7 recordings the new numbers are worse than the first channel's in every one (recovery 0.36 against 0.32 dB).
- Channel balance in steady sound, largest error in a range: 0.12 dB with the first channel's numbers on both sides, 0.07 dB in 0.0.9, 0.08 dB in 0.1.0.
- These 24 recordings are used up now: no tuning and no choosing on them. 144 are left, 65 of the 363 and 79 of the 362.

All numbers and every recording alone: [result.json](seventh_test/result.json). The commit named there, `21a16dfecd700da969a80637cf74c765e82d2255`, was public before the recordings were opened.
