# Trial: the 363's second channel with a voltage for each band

**Result: [four voltages, fitted to tones and training noise](#result-2027-01-01), built in for 0.1.0.** All above the result was written on 2027-01-01 before the first fit. The [sixth test](SIXTH_TEST.md) showed that the second channel of 0.0.9 recovers worse in noise than the first channel's numbers do.

## Recordings

- **Fit:** the named sine recordings of channel 2 (ramps, bursts of 10 and 100 ms), the low end of its noise ramp, and for one candidate the training recordings of channel 2's group: 00001, 00003, 00011, 00013, 00015.
- **Choice:** the validation recordings of channel 2's group, 00007 and 00009, and three named recordings no fit has used: sine bursts of 1000 ms, noise bursts of 100 and 1000 ms.
  They aren't unopened: the rehearsal looked at them. So the choice is a choice and no proof.
- **Never:** the recordings of the six final tests.

## Candidates

| | Free numbers |
|---|---|
| First | none, the first channel's numbers on both sides |
| 0.0.9 | as released: four strengths, `down`, `below` |
| Strengths | four strengths and `below`; the first channel's voltage |
| Bands | four strengths, `below`, and the voltage of D408 for each band |
| Bands, noise | the same, fitted to the training noise as well |

Everything starts from the first channel's numbers and may only move a little. The first channel, the 362 and everything in Mono stay bit for bit as they are.

## Rule

A candidate has to meet all of these:

1. Recovery in noise (12 to 105 ms after falls): on 00007 and on 00009 at most 0.01 dB worse than First.
2. Recovery after the 1000 ms sine bursts: at most 0.20 dB (First 0.34, 0.0.9 0.16).
3. Level and steady sound on 00007 and 00009 together: at most 0.01 dB worse than First; attack at most 0.02 dB.
4. Recovery after the noise bursts: at most 0.01 dB worse than First.
5. Balance between the channels in steady sound: in no range more than 0.02 dB worse than First.

Of those that do, the smallest sum of 1 (mean) and 2 wins. Within 0.01 dB the one with fewer free numbers wins. If only First is left, or nothing but Strengths, that is the result; no further candidates are made up to get past the rule.

## Result, 2027-01-01

Error against channel 2, dB RMS. In bold what breaks the rule.

| | First | 0.0.9 | Strengths | Bands | **Bands, noise** |
|---|---|---|---|---|---|
| 1. Recovery in noise, 00007 | 0.307 | **0.383** | **0.372** | **0.329** | 0.298 |
| 1. Recovery in noise, 00009 | 0.303 | **0.358** | **0.351** | 0.299 | 0.271 |
| 2. Recovery after 1000 ms sine bursts | **0.339** | 0.156 | 0.172 | 0.143 | 0.191 |
| 3. Level | 0.106 | 0.112 | **0.116** | 0.113 | 0.104 |
| 3. Steady | 0.075 | 0.071 | 0.079 | 0.082 | 0.074 |
| 3. Attack | 0.336 | 0.307 | 0.303 | 0.295 | 0.291 |
| 4. Recovery after noise bursts | 0.325 | 0.237 | 0.234 | 0.181 | 0.202 |
| 5. Balance, largest error in a range | 0.075 | 0.055 | 0.041 | 0.034 | 0.039 |
| Sum of 1 and 2 | 0.644 | 0.526 | 0.533 | 0.457 | 0.476 |

Only one candidate meets the rule: **a voltage for each band, fitted to the noise as well.** "Bands" has the smaller sum, but misses condition 1 on 00007 by 0.012 dB.

- **The voltages** against the first channel's 1.019 V: -0.030, -0.050, +0.038 and +0.013 V for bands 1 to 4. The lower two bands want less and the upper two more, which one shared voltage can't give. That fits the circuit, where every band has a card of its own with its own D408, but the single voltages are fitted, not measured.
- **How sure they are:** fitted with only two or three of the five training recordings, three ways, every band keeps its sign; single values move by up to 0.02 V.
- **What got worse against 0.0.9:** the 500 Hz burst of 1000 ms (0.15 to 0.23 dB; it comes back 0.2 dB too loud), and with it the sum of the 1000 ms bursts (0.156 to 0.191 dB). Recovery in noise above 5 kHz stays 0.01 dB behind First on the validation recordings (0.315 against 0.304 dB).
- **The channels stay two:** on channel 1's recordings the new numbers are worse than the first channel's (recovery 0.360 against 0.301 dB).
- **What this isn't:** a proof. Two validation recordings chose between five candidates, and they weren't unopened. Only a test on recordings that were never downloaded can confirm the 363's second channel. The [seventh test](SEVENTH_TEST.md#result-2027-01-01-confirmed) did, afterwards.
