# Gate network study: why one FET starts before the other

Follow-up to [GAIN_CELL_STUDY.md](GAIN_CELL_STUDY.md), after two outside reviews of it (A and B). Training recordings only. The sound of 0.1.0 doesn't change, no unopened recording is used,
and the 1000 ms bursts, the validation split and the recordings of the seven final tests stay closed. The limits of the gain cell study stay as they are, its failures too.

## Protocol (written before any new fit)

### What the schematic shows

Traced on the scan that [CIRCUIT.md](CIRCUIT.md) links to, bands 2, 3 and 4 (band 1 has the same parts):

- The sources of both FETs (Q401, Q402) lie on the same node, the emitter of Q400. R401 and R402 (adjusted on test) set its voltage. There is no voltage between the two sources.
- Q401's gate goes through R404 (330k) straight to the control line, the top of C406.
- Q402's gate goes through R413 (330k) to a divider: R411 and R412 (adjusted on test) from the control line, R410 (2.7M) to ground. It gets alpha = 2.7M / (2.7M + R411 || R412) of the control voltage.
- So review B read it correctly, and review A's first idea (the sources at different voltages) is ruled out; its third (a divider at the second gate) is what is there.
- The foot of C406 is Q406's emitter, which follows 2.2 / 41.2 = 0.053 of the band amplifier's output. That amplifier makes at least 1 + (18.2k || 10k) / 681 = 10.5 times the signal
  across Q402 (more with R417, adjusted on test). The gates therefore get 0.56 times the signal across Q402, or a little more. A FET with half of its drain signal at its gate makes no even harmonics;
  the circuit looks made for that.

The schematic is of one board. Whether the recorded units hold the same board isn't known.

### Predictions

1. **Divider.** With the control line at V0 = 2.9 V at rest (calculated: 3.2 V, less Q409's 0.6 V, plus what D402 to D405 leak; 2.65 to 3.2 V is possible), FET 1 starts (1 - alpha) (V0 + start) before FET 2,
   and FET 2's steepness is alpha times FET 1's. Seen from the fits that exist: a distance of 0.34 to 0.43 V needs alpha 0.89 to 0.92, and D4 found steepness ratios of 0.87 and 0.84 on the 363, without knowing of the divider.
   That was calculated before this protocol, so it counts as a hint, not as a test.
2. **Coupling.** `couple` x `weight` / `drain` = 2 x 0.053 x 10.5 = 1.12 or a little more, whatever a unit is in volts. The size of both together follows from the volts per unit, which has to agree between the
   clipper (D400, D401), the detector's sensitivity and the drain.

### Models, smallest first

All have sensitivity and weight per band, a start per band, the control path's numbers and one FET steepness, as B4.

| Name | Added | Numbers more than B4 |
|---|---|---|
| C4 | T1: a plain distance between the starts | 1 |
| T4 | T2: the divider alpha, V0 held at 2.9 V, both FETs the same | 1 |
| TO | T3: divider and a distance left over | 2 |
| D4 | T4: distance, two knees, steepness ratio, all free | 3 (the common knee becomes two) |
| TS | T4 and the coupling with its ratio from the schematic, one free size | 2 |
| CE | C4 and `couple`, `drain` free | 3 |
| TE | T4 and `couple`, `drain` free | 3 |
| GE | D4 and `couple`, `drain` free | 5 |

Each is fitted to the 363's two channels and the 362's first, from the start "FET 1 first", with each noise recording left out in turn. Review B's example of alpha = 0.83 is not used.

- The divider is **supported** if T4 removes, in recordings left out, at least as much of the recovery error as D4 less 5 points in both channels of the 363. It is **contradicted** if it loses more than 10 points in either,
  or if TO puts more than half of the distance outside the divider.
- C4 and T4 differ only in a slope of about 0.9. If they come within 3 points of each other, the recordings can't tell a divider from different FETs, and only the schematic speaks for the divider.
- Among models within 3 points and with the same limits met, the smallest is preferred.

### Coupling, units and delay

- `couple` held at 0, 0.15, 0.3, 0.45, 0.6, 0.9, 1.2, 1.5 and 1.8 with all else free (TE), and the size of TS held at 0, 0.5, 1, 2, 3 and 5 times the calculated one. Both channels of the 363. A value is "allowed" if the loss stays within 5% of the best.
- The second harmonic that GE and TS make, against the measured one. It isn't fitted.
- The model uses the output of the sample before for the gates. Its effect: the same numbers at 352.8 and 705.6 kHz.

### GE's miss and sines left out

- GE's numbers are frozen as a research reference, with checksums. Its +0.024 dB attack in channel 1 stays a failure. Which burst, where, what sign.
- B4, D4, GE and the preferred model, each fitted without 500, 5000, 18000 Hz, the 10 ms and the 100 ms bursts, and scored on what was left out. Compared with B4 under the same exclusions, not only with 0.1.0, which has seen all of them.
- `screen.py` gets an explicit check: every number finite, parts positive, all folds present, the gain curve's largest rise stated. Something not finite fails.

### The 362

- The error below 5 kHz in three ranges: 170 to 700, 700 to 2000 Hz, 2 to 5 kHz.
- Hybrids: some bands from D4, the rest from 0.1.0 (the bands don't influence each other before the sum). First with the numbers as they are, then fitted again.
- One FET law with control path numbers of their own for bands 1 and 2 (their R435, R436 and C406 differ), and a FET 2 that flattens out (a resistance in series).
- Channel 2 has one training recording: only for transfer.

Nothing here decides on a release. A model that passes gets a protocol of its own before any unopened recording is touched.

### Amendment 1 (after GE's second harmonic, before any fit with coupling had finished)

GE was never shown the second harmonic. At 500 Hz it makes one where the hardware has it (largest at -36 to -30 dBFS, 1 to 8 dB off there); 0.1.0 makes none. At 5 kHz GE makes about 20 dB too much.
The delay of one sample isn't the reason: at 705.6 kHz the harmonic is the same. But `couple` was multiplied by `weight`, and `weight` holds each band's resistor to the sum (R109, R209, R309, R409: 11.0k, 11.3k, 8.87k, 9.53k),
while Q406 listens before that resistor. Bands 3 and 4 so got up to 27% too much at their gates, and the cancellation of even harmonics can't work in all bands at once. With that taken out the weights are 2.16, 2.12, 2.18 and 2.31,
as four equal amplifiers should have.

- TS, TE and CE use the signal before the resistor. GE stays as it was published.
- Added: TS and TE with `swing` held at 0. `swing` was put in to make the third harmonic, without a cause; if the coupling does that by itself, it can go.
- The second harmonic stays outside every fit, as the check.

### Amendment 2 (after the fits of T4, TO, C4, TS, TE, CE and D4, before the fits it describes)

In channel 1 of the 363 T4 stopped after 7 steps with `upOhms` at 508, D4 with it at 41 and a smaller error (0.157 against 0.194). `upOhms` shapes the attack, where T4 misses its limit. So the miss may come from where the fit
stopped, not from the model. T4 is fitted once more from D4's end (distance turned into alpha, the two knees into their mean), TE from GE's; each fit with a recording left out starts from the D4 or GE that hadn't seen that recording either.
Of two fits of one model the one with the smaller error on what it was fitted to counts, whatever it does to the limits. Both are reported.

Sines left out: B4 from the start "schem" (it has no distance to start from), T4 and GE from "FET 1 first". D4's exist.

### Amendment 3 (after the profiles of `couple` and `size`, before the fits it describes)

The fitted error hardly depends on the coupling: every value tried, 0 included, stays within 2% of the best, so the recordings don't determine it and "allowed" covers the whole range. Added therefore: TS with `size` held at 1, the value
calculated from the schematic and the volts per unit. It has one free number more than B4, as T4. Both channels of the 363, with recordings left out, from "FET 1 first" and from D4's end (as in amendment 2).
The difference from the hardware's second harmonic in dB (`network.py even`) was chosen after seeing the second harmonics, so it describes and doesn't decide.

## Result

1. **The divider explains the 363's two starts (S + M).** One number more than the old model, both FETs the same, and 62 and 58% of the recovery error is gone in recordings left out; D4 needed three numbers for 58 and 59%. By the rule above it is supported in both channels.
   The recordings alone can't tell it from two different FETs (C4: 62 and 60%). The schematic does.
2. **It isn't the whole gain cell.** T4 misses the limits for attack and third harmonic in both channels. No model smaller than GE meets the limits that GE meets, so GE stays the research reference, its miss in channel 1 included.
3. **The size of the coupling was never determined (correction).** Anything from 0 to 1.8 V per unit fits within 2%. "Four to five times too large" in the earlier report compared the parts with a number the recordings don't fix.
   The second harmonic, which no fit has seen, points to one to three times the calculated size.
4. **The 362 isn't solved.** What gets worse below 5 kHz comes from band 2 (see the correction under [The 362](#the-362-1)). A control path of their own takes most of that away and makes the attack worse. No version reaches 40%.
5. **Nothing is built in.** 0.1.0 stays as it is.

### Divider or distance

Noise from recordings left out. Loss: error on what the model was fitted to; only comparable with the same weight of the third harmonic.

| | Numbers more than B4 | 363 ch. 1 | 363 ch. 2 | 362 ch. 1 | Loss 363 ch. 1, ch. 2 |
|---|---|---|---|---|---|
| B4 | 0 | 9% | 12% | 13% | |
| C4 distance | 1 | 62% | 60% | 14% | 0.214, 0.238 |
| T4 divider | 1 | **62%** | **58%** | 21% | 0.183, 0.240 |
| TO divider and distance | 2 | 62% | 59% | not run | 0.197, 0.238 |
| D4 all free | 3 | 58% | 59% | 28% | 0.157, 0.219 |

- alpha: 0.91 in channel 1, 0.89 in channel 2, 0.90 in the 362. Predicted from D4's distances: 0.89 to 0.92. FET 1 so starts 0.36 and 0.45 V earlier.
- C4 and TO were only fitted from the first start. From the same start C4's error is 0.214 and T4's 0.194 in channel 1.
- TO puts -0.09 V (channel 1) and +0.09 V (channel 2) outside the divider, a fifth of the distance, with opposite signs.
- Amendment 2: started from D4's end, T4 gets to a smaller error in channel 1 (0.183 instead of 0.194), and its attack in noise goes from +0.068 to -0.006 dB. That miss came from where the fit had stopped. In channel 2 nothing changes (+0.041 dB, a miss).
- D4 is still better on what it was fitted to, and it meets the noise attack limit in channel 2. Its FET 2 is less steep (0.84 times FET 1, the divider gives 0.89). V0 is calculated, not measured; a lower one, or FETs that differ a little, would do it. Open.

Knee and end slope of one FET (`soft` x `s`; `fet` x `k` / `s` / 13.3k), FET 1 and FET 2:

| | 363 ch. 1 | 363 ch. 2 | 362 ch. 1 |
|---|---|---|---|
| T4, knee | 0.055, 0.062 V | 0.057, 0.064 V | 0.086, 0.095 V |
| T4, slope | 0.56, 0.50 mS/V | 0.56, 0.50 mS/V | 0.45, 0.41 mS/V |
| GE, knee | 0.047, 0.059 V | 0.063, 0.062 V | 0.062, 0.093 V |
| GE, slope | 0.63, 0.51 mS/V | 0.62, 0.49 mS/V | |

T4's are those of the first start. They are what a fit gives, not measured parts.

### Limits

Of two fits of a model the one with the smaller loss. Bold: missed.

| | 1 recovery | 2 bursts 10 / 100 ms | 3 steady noise / sines | 4 below 5 kHz (recovery) | 5 attack noise / worst burst | 6 third, 500 Hz, 5 kHz | 7 |
|---|---|---|---|---|---|---|---|
| ch. 1, C4 | 62% | -0.007 / -0.025 | -0.018 / -0.042 | -0.099 | **+0.109 / +0.148** | **+0.70, +0.96** | met |
| ch. 1, T4 | 62% | -0.014 / -0.030 | -0.036 / -0.045 | -0.082 | -0.006 / **+0.035** | **+1.44, +0.89** | met |
| ch. 1, TE | 61% | -0.009 / -0.022 | -0.035 / -0.045 | -0.084 | +0.013 / **+0.075** | +0.46, +0.31 | met |
| ch. 1, TS, size 1 | 61% | -0.006 / -0.020 | -0.037 / -0.040 | -0.098 | -0.013 / **+0.045** | **+0.84**, +0.41 | met |
| ch. 1, GE | 57% | -0.027 / -0.028 | -0.050 / -0.044 | -0.094 | -0.047 / **+0.024** | -0.05, +0.11 | met |
| ch. 2, C4 | 60% | -0.078 / -0.101 | -0.022 / -0.063 | -0.057 | **+0.066 / +0.065** | **+0.67**, +0.18 | met |
| ch. 2, T4 | 58% | -0.086 / -0.097 | -0.029 / -0.063 | -0.047 | **+0.041** / +0.014 | **+0.65**, -0.13 | met |
| ch. 2, TE | 58% | -0.084 / -0.094 | -0.031 / -0.061 | -0.042 | **+0.037** / +0.014 | **+0.59**, -0.51 | met |
| ch. 2, TS, size 1 | 58% | -0.084 / -0.094 | -0.031 / -0.061 | -0.047 | **+0.036** / +0.013 | **+0.72**, -0.50 | met |
| ch. 2, GE | 58% | -0.086 / -0.095 | -0.032 / -0.064 | -0.061 | -0.001 / +0.008 | +0.30, -0.66 | met |

With the coupling at its calculated size (amendment 3) nothing else changes: recovery and attack stay those of T4 and TE, in channel 1 again only from D4's end. It costs no free number and adds the second harmonic below.

Without `swing` the third harmonic is 5 to 8 dB further off and the steady sines get worse: the coupling doesn't replace it.

### From one channel to the other

Changes fitted in one channel of the 363, applied to the other: T4 removes 51% (1 to 2) and 61% (2 to 1) of the recovery error, D4 42 and 62%, GE 46 and 61%. Of T4's, those from channel 1 make the attack in channel 2 0.076 dB worse (from the first start).

### Coupling, units, delay

- **Volts per unit of output (C):** clippers 6.6 to 9.4, detector 5.5 to 8.9 (363). A FET sees about 0.9 V per unit. `couple` and `drain` fitted freely come out 3.8 to 4.5 times that in channel 1 and about three times in channel 2, but in the ratio of the schematic:
  `couple` x `weight` / `drain` = 1.12 to 1.17 (GE, TE), calculated 1.12 or a little more.
- **Profiles:** nine values of `couple`, six of `size`. From the first start. Largest difference in loss 1.9% in channel 1, 1.3% in channel 2, and the recovery changes by 2 points at most. Every value is "allowed", 0 and the calculated one too.
- **Second harmonic (M, in no fit).** RMS difference from the hardware over seven levels from -42 to -14 dBFS, mean difference in brackets, dB:

| | 500 Hz, ch. 1 | 500 Hz, ch. 2 | 5 kHz, ch. 1 | 5 kHz, ch. 2 |
|---|---|---|---|---|
| size 0.5 | 17 (-14) | 17 (-14) | 10 (-5) | 9 (-5) |
| **size 1, calculated** | 12 (-8) | 13 (-8) | **8 (+1)** | **8 (+1)** |
| size 2 | 9 (-2) | 10 (-2) | 11 (+7) | 10 (+7) |
| size 3 | 9 (+2) | 10 (+2) | 13 (+11) | 13 (+10) |
| size 5 | 11 (+6) | 12 (+6) | 17 (+15) | 17 (+15) |
| GE | 8 (0) | 10 (-3) | 19 (+17) | 15 (+14) |

  0.1.0 makes no second harmonic. The converters' own isn't the reason: theirs isn't clear of the noise from -42 dBFS up, or lies below -120 dB. But at 5 kHz the hardware also has one at -50 dBFS, where the model makes practically none, so at least a part has another source.
  The shape over level doesn't fit well at any size. So: the right order of magnitude from the parts, no proof.
- **Amendment 1's correction works as it should:** with the coupling taken before each band's resistor, TS makes 2 to 13 dB less of the harmonic at 5 kHz than GE, from -36 to -26 dBFS.
- **Delay of one sample:** same numbers at two and four times the rate. GE's attack at 5 kHz gets better (0.034 to 0.025 dB), its recovery there worse by 0.005, the 18 kHz ramp by 0.009. The harmonics don't change. Not a cause of anything above.

### GE's miss in channel 1

A failure, as before. It is the 5 kHz bursts, both lengths (+0.024 and +0.023 dB; RMS 0.010 to 0.034). The gain is too low, most at the first scored point, 1 ms after the start (-0.11 dB); without the first and last point +0.013 dB.
In channel 2 the same point is off by as much (-0.12 dB); it passes there because 0.1.0 is worse. So this isn't a fault of one channel: GE charges about a tenth of a dB too fast in the first millisecond.

### Sines left out

Mean over the five exclusions of the change against 0.1.0, which has seen all sines; worst one in brackets. dB.

| | ch. 1 recovery | ch. 1 attack | ch. 1 steady | ch. 2 recovery | ch. 2 attack | ch. 2 steady |
|---|---|---|---|---|---|---|
| B4 | +0.084 (+0.127) | +0.041 | +0.039 | +0.042 (+0.089) | +0.016 | 0.000 |
| D4 | +0.076 (+0.136) | +0.041 | 0.000 | +0.050 (+0.176) | +0.028 | -0.038 |
| T4 | +0.087 (+0.147) | +0.056 | -0.007 | **-0.001** (+0.072) | +0.008 | -0.037 |
| GE | +0.067 (+0.119) | +0.045 | -0.009 | +0.044 (+0.154) | +0.019 | -0.040 |

Against B4 under the same exclusions two FETs predict slow ramps better in both channels, bursts not in channel 1. In channel 2 the divider with its one number predicts unseen bursts best, 0.05 dB better than the free models. In channel 1 none of them predicts unseen bursts as well
as 0.1.0 fits them. `leftout.py` prints every exclusion.

### The 362

**Correction, later the same day:** wherever this report says "bands 1 and 2", read **band 2**. Band 1 does nothing in the noise recordings: 50 mV more at its gates change no range by as much as 0.01 dB, 2 to 12 ms after a rise. Also, none of these fits was shown the
attack in noise, it was only judged. So a worse attack in noise here doesn't yet show that the charging path is wrong. And it was judged from 5 to 18 kHz only: below 5 kHz the 362's B4, T4, D4 and DG are 0.25 to 0.34 dB worse than 0.1.0
([Charging study](CHARGING_362_STUDY.md#after-the-reviews)). The 363's T4 and GE aren't (+0.006 dB at most).

Error in noise against 0.1.0, D4's numbers as they are, only some bands changed, dB:

| | 170 to 700 Hz | 700 to 2000 Hz | 2 to 5 kHz | above 5 kHz |
|---|---|---|---|---|
| bands 1 and 2 | +0.166 | +0.109 | +0.011 | +0.005 |
| bands 3 and 4 | -0.001 | -0.008 | -0.039 | -0.090 |

Fitted again, channel 1, recordings left out:

| | Recovery | Below 5 kHz, recovery / steady | Attack noise / worst burst | Third |
|---|---|---|---|---|
| T4 | 21% | **+0.111 / +0.086** | +0.010 / +0.003 | **+0.87** |
| D4 | 28% | **+0.102 / +0.084** | +0.013 / +0.008 | **+0.87** |
| TS, bands 3 and 4 only | 29% | -0.011 / +0.004 | **+0.076** / +0.019 | met |
| TG: TS, own control path for bands 1 and 2 | 29% | **+0.021 / +0.021** | **+0.072 / +0.063** | met |
| DG: D4, the same | **35%** | **+0.024 / +0.026** | **+0.087 / +0.079** | **+0.72** |
| BG: one law, own control path | 16% | **+0.033 / +0.013** | **+0.133** / +0.008 | met |
| BR: one law, resistance in series | 18% | **+0.037 / +0.044** | **+0.137** / 0.000 | met |

- Every 362 version misses at least recovery; TS with bands 3 and 4 and TG also ask for a negative coupling, which no part can give.
- The gain in the highs and the loss in the lows can be separated. What they then share is a worse attack, so the charging path of the 362 is the next suspect.
- A FET that flattens out isn't the answer.
- **Carried to channel 2** (one training recording, a diagnosis only): T4 removes 28% of the recovery error, D4 30%, TG 7%, DG 15%; below 5 kHz D4 is 0.081 dB worse, DG 0.041. The control path of channel 1's low bands partly belongs to channel 1.
- The exact solution of the discharge (review A) was done before: 0.2 to 0.3 ms, better in one channel, worse in the other ([Recovery mechanism](RECOVERY_MECHANISM.md)). Not repeated.

### What the reviews got right

| | |
|---|---|
| B: FET 2's gate lies behind a divider | **Right**, traced in three bands |
| B: the starts are effective ones, not two kinds of FET | Right: two equal FETs do it |
| A: different voltages at the sources | No, both sources share a node |
| A: a divider or a drop at FET 2's gate | The divider, yes |
| A, B: check the coupling's units | **Right.** The units are fine, the recordings just don't fix the size. Found on the way: it was taken after the band's resistor |
| B: the delay of one sample | Checked, harmless |
| A: GE's second harmonic | The check was worth it: GE makes far too much at 5 kHz, about the right amount at 500 Hz |
| A, B: the 362's bands apart | Right about where, not yet why |

### GE, frozen

`../EburklangAir-data/results/gain_cell`, SHA-256:

- `fold_3621_GE_first1_third.05.json` d3f90662e4343f85c24ca07680f1f84d84922110e11092ce4421684619081b76
- `fold_3631_GE_first1_third.05.json` 8ec878cc5ccd030339d49d6c1c6126c0c59cc57fdae30c7ebf0a9cb3b1625220
- `fold_3632_GE_first1_third.05.json` ca3e2f2b15efb868ee9e9ea1732c297f5679cc2c278bd863a88efdc46c386bf6

### Not done

- V0, alpha and the FETs on real hardware: nobody measured them. Whether the recorded 363 holds the traced board isn't known.
- TO for the 362. T4 from D4's end for the 362. Sines left out for TS and TE.
- Nothing was scored on the validation split, the 1000 ms bursts or any test recording.

### Repeat

As in the gain cell study, plus `network.py attack|second|even|rate NAME`, `hybrid.py NAME`, `leftout.py`, and the options `fix=`, `near=`, `bands=` of `fold.py`. Results: `../EburklangAir-data/results/gate_network`.
