# Sixth test: the second channel, on unopened recordings

**Run once, on 2027-01-01: [the 362's second channel is confirmed, the 363's is not](#result-2027-01-01-confirmed-for-the-362-missed-by-the-363).** Method, limits, channel assignment and the list of recordings were fixed and public here before any of them was downloaded. The [fifth test](FIFTH_TEST.md) belongs to the model of 0.0.8, which is still the first channel; the
[second channel](MEASUREMENTS.md#the-second-channel-since-009) of 0.0.9 had only been checked on recordings that were used before.

## What is tested

- Two sets of numbers on the same recordings, in Full at 100%, 4x oversampling: the **first channel's** (`tools/fit/params/362.json`, `363.json`; up to 0.0.8 both channels had them) and the **second channel's** (with `second.json`).
- 36 of the 204 noise recordings in the dataset's test split that were never downloaded, about 290 MB: 24 of the 362 and 12 of the 363, drawn at random with a fixed starting value ([selection.json](sixth_test/selection.json)). The numbers differ
  because, of the recordings at hand, only 2 of 6 of the 362 come from channel 2, but 7 of 10 of the 363. So about 8 each are expected.
- Not tested: music, other units, the other modes, Stereo's link.

## Which channel made a recording

The dataset doesn't say. It is read from the hum where the input is silent (`tools/research/channels.py`), **before** and without any model:

| | Hum at | Channel 1 | Not assigned | Channel 2 | How sure |
|---|---|---|---|---|---|
| 362 | 120 Hz | below -100.0 dBFS | between | above -98.5 dBFS | inferred, firm: the recordings at hand lie at -101.1 to -101.6 and -97.5 to -97.6, the named channels at -101.4 and -98.6, and the 240 Hz line divides them the same way |
| 363 | 60 Hz | above -93.3 dBFS | between | below -94.8 dBFS | inferred, likely: the recordings lie at -92.2 to -92.3 and -95.8 to -96.0, the named channels at -94.5 and -100.1. The two groups are certain, their names are not: no other hum line divides them, and the named recording of channel 1 would itself fall in between |

What can't be assigned is listed and left out of both groups. Each recording's hum goes into the result. **No unopened recording has a known channel.** Only the dataset's sine and noise bursts and ramps name it; for those see [Measurements](MEASUREMENTS.md#the-second-channel-since-009).

## What is measured

For each recording, each set of numbers and five ranges from 170 Hz to 18 kHz, in frames of 11.6 ms, RMS error of the gain in dB:

- **Recovery**: 12 to 105 ms after the input fell by 10 dB or more. Also alone above 5 kHz.
- **Attack**: the first frame after a rise of 10 dB or more.
- **Steady**: the level has stayed within 3 dB for a quarter of a second.
- **Level** (everything, also below 170 Hz), its average in each range, and the waveform error, as in the earlier tests.
- **Channel balance**: in steady sound, the average error of channel 2's recordings minus that of channel 1's, by range. 0 would be the hardware's own balance.

The **paired difference** is second minus first on the same recording. Its mean gets a 95% interval over the recordings (Student's t), because frames of one recording aren't independent.

## When it counts

With fewer than 4 recordings of channel 2 in a unit, that unit isn't decided. Otherwise, for channel 2's recordings:

| | |
|---|---|
| Better | the whole interval is below 0 |
| No worse | the whole interval is below +0.05 dB |
| Worse | the whole interval is above 0 |
| Not decided | anything else |

- **Main question: recovery.** The second channel counts as confirmed for a unit if recovery is *better* and attack, steady sound and level are *better* or *no worse*.
- Limits as before for the second channel's numbers: level at most 0.20 dB RMS, average within ±0.20 dB in every range, waveform error at most -27 dB in every recording.
- The same on channel 1's recordings is reported. There the first channel's numbers should win. If they don't, the names of the channels are in doubt.

## Rehearsal, 2027-01-01

The same script on all training and validation recordings ([rehearsal.json](sixth_test/rehearsal.json)). These were used before, and the first channel's numbers were even fitted to some of them, so this is no proof:

| Channel 2's recordings, second minus first, dB | 362 (2 recordings) | 363 (7 recordings) |
|---|---|---|
| Recovery | 0.35 to 0.27, too few | 0.30 to 0.35: **worse**, +0.05 (+0.04 to +0.06), in all 7 |
| Recovery above 5 kHz | 0.44 to 0.28, too few | 0.31 to 0.30: no worse, -0.01 (-0.03 to +0.02) |
| Attack | 0.43 to 0.43, too few | 0.31 to 0.30: no worse |
| Steady | 0.07 to 0.08, too few | 0.08 to 0.08: no worse |
| Level | 0.11 to 0.11, too few | 0.11 to 0.12: worse, +0.01 |

So the 363's second channel is **expected to miss** the main question. That is said here beforehand, and the limits were not moved because of it.
On channel 1's recordings the second channel's numbers are clearly worse in both units (recovery +0.26 and +0.12 dB), which speaks for the names of the channels.

## Rules

1. The script refuses to open anything until the commit with method, numbers and limits is on the public repository's main branch. It asks there. In the fifth test the commit became public only with the result.
2. It refuses inputs or groups that were used before, files that are already there, a second run after a result, and another commit after a run that broke off. `tools/validation/test_guards.py` tries all of that with every build, also under `python -O`.
3. Whatever comes out is reported, every recording alone. Nothing is tuned or chosen on these recordings afterwards.
4. If a unit's second channel comes out *worse* in recovery, that is written into the guide, and the next version changes it on the training recordings only, or gives that unit the first channel's numbers on both sides.

```bash
.venv/bin/python tools/validation/sixth_test.py rehearse
```
```bash
.venv/bin/python tools/validation/sixth_test.py download
```
```bash
.venv/bin/python tools/validation/sixth_test.py test
```

## Result, 2027-01-01: confirmed for the 362, missed by the 363

This is about 0.0.9. The 363's second channel of 0.1.0 is another one and was confirmed by the [seventh test](SEVENTH_TEST.md).

Channel 2's recordings, error in dB RMS with the first and with the second channel's numbers. In brackets the mean difference and its 95% interval.

| | 362, 12 recordings | | 363, 4 recordings | |
|---|---|---|---|---|
| **Recovery** | 0.36 to **0.22** (-0.14, -0.17 to -0.10), better in 12 of 12 | **better** | 0.29 to **0.36** (+0.07, +0.03 to +0.10), better in 0 of 4 | **worse** |
| Recovery above 5 kHz | 0.42 to 0.22 (-0.20, -0.24 to -0.15) | better | 0.31 to 0.34 (+0.03, -0.01 to +0.07) | not decided |
| Attack | 0.36 to 0.34 (-0.02, -0.05 to +0.00) | no worse | 0.34 to 0.33 (-0.01, -0.02 to +0.01) | no worse |
| Steady | 0.10 to 0.10 (+0.00, -0.01 to +0.01) | no worse | 0.09 to 0.09 (-0.01, -0.02 to +0.01) | no worse |
| Level | 0.13 to 0.12 (-0.01, -0.01 to -0.00) | better | 0.12 to 0.12 (+0.00, -0.01 to +0.02) | no worse |
| Level, average by range and waveform limits | | met | | met |
| **Main question** | | **confirmed** | | **missed** |

- **362:** the second channel does what it was made for, on recordings nobody had seen.
- **363:** as expected after the rehearsal. Only 4 recordings came from channel 2, the least that counts, but all four say the same, and so did the seven of the rehearsal. The cause is [known](MEASUREMENTS.md#why-the-363s-second-channel-is-worse-in-noise-2027-01-01):
  one voltage for all bands where the hardware's channels differ by band.
- **The channels' names hold:** on channel 1's recordings the second channel's numbers are worse in every one, by 0.24 dB (362, 11 recordings) and 0.12 dB (363, 8).
- Assignment: the hum again forms two narrow groups in each unit, -100.7 to -101.1 and -97.2 to -97.7 dBFS (362), -91.9 to -92.2 and -95.5 to -95.9 dBFS (363). One recording of the 362 (00386) has too little silence to read it, and was left out of both groups.
- Channel balance in steady sound, largest error in a range: 362 0.07 dB before and after; 363 0.11 to 0.07 dB.
- What follows is what rule 4 says: the 363's second channel is called unconfirmed in the guide. The next version changes it on the training recordings only, or gives the 363 the first channel's numbers on both sides.
- These 36 recordings are used up now: no tuning and no choosing on them. 168 are left.

All numbers and every recording alone: [result.json](sixth_test/result.json). The commit named there, `d09abf086c8b6de54fa3cfeba0ee6f387ff1a8ac`, was public before the recordings were opened.
