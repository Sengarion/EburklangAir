# Where the recovery error comes from: gain cell or control path?

Research only. **Nothing here changes the plugin, and the [earlier rejection](TRIAL_FALLS.md) of Light, Own and Parts stands.** Everything above "Results" was written and committed on 2027-01-01 before the first result.

Labels: **M** measured, **D** derived from the model, **I** inferred, **U** unresolved.

**Added later the same day:** in the joint fits the folds shared one Jacobian, which had seen all recordings. Repeated with folds of their own, the numbers stay within a few points, and the curve turned out to be two FETs with different starts: [Gain cell study](GAIN_CELL_STUDY.md). The text below is unchanged.

# Protocol

## Question

After level falls the highs come back at the wrong time. A gain that is wrong by e dB looks like a shift of e / slope ms on a recovery that rises by slope dB/ms. In steady highs the model is off by about +0.1 dB at -60 dBFS and up to -0.25 dB at -50. So part of the timing error may be no timing error. How much comes from

- **A** the gain cell's static curve,
- **B** that curve's effect on the detector, through the feedback,
- **C** charge that still flows into the first smoother during the recovery,
- **D** the discharge through R440, D408 and Q409,
- **E** the overlap of bands 3 and 4?

## Baseline

The code and numbers of 0.1.0. SHA-256: `Encoder.h` c2ecf193be5e, `362.json` 489e17faa7fb, `363.json` 91de40030dfb, `second.json` 1422e5aca836. Light, Own and Parts of both rounds are references, never candidates.

## Recordings

Only the training split: 362: 2, 10, 12 (channel 1), 5 (channel 2); 363: 4, 8, 14 (channel 1), 1, 3, 11, 13, 15 (channel 2). And the named recordings that fits already use: the sine ramps, the noise ramp, the sine bursts of 10 and 100 ms.
**Not used:** the validation split, the 1000 ms sine bursts, the noise bursts, the recordings of the seven final tests, and the 144 that were never downloaded. The script refuses any other file.

Each recording is compared with the numbers of its own channel. Whatever is estimated is judged on a recording it wasn't estimated from (leave one out). The unit of counting is the recording, not the fall.
These twelve were used to fit the model and were looked at many times. Results explain them; they prove nothing about others.

## Definitions

- **Fall:** the level drops by 8 dB or more within 3 ms and stays above -60 dBFS. Used: 4 to 80 ms after it, while the input stays within 7 dB. The first 4 ms are left out: the loud passage still spills over.
- **Ranges:** 2-5, 5-8, 8-10, 10-12, 12-15 and 15-18 kHz. Hardware and model go through the same filters, so the noise itself cancels.
- **Lateness:** the shift, in ms, that best explains the error e(t) = model minus hardware, in dB: e = -late x dG/dt, least squares over the whole recovery, so nothing is divided by a slope near zero. Positive: the model is late. Needs a recovery of at least 2 dB.
- **Shift and offset together:** e = offset - late x dG/dt, where dG/dt varies enough to tell them apart (correlation of the two columns below 0.9).
- **Steady:** the level stays within 4 dB for 250 ms before, and no fall within 400 ms. Nothing within 400 ms after a fall reaches the static correction.

## Static correction

A gain in dB added to each band's gain cell, a smooth function of one quantity of the model's state, the same for all bands unless stated: linear between 8 knots, with a penalty on curvature. Estimated from steady frames only, by its exact effect on the coherent sum of all paths (each band is raised by 0.1 dB and the output measured).
Compared as the quantity it depends on: input level, detector level, gain, gate voltage, gate voltage above the FET's start. By error on the recording left out, and by how well the curve of one unit predicts the other.

- **R, reference.**
- **F, frozen:** the correction on the bands' way to the output. Detector and all voltages as in R, bit for bit.
- **C, closed loop:** the same correction inside the loop, so the detector hears it.
- **C2:** closed loop, estimated again inside the loop, so that its steady error is as small as F's. Without it, C would mix the loop's effect with a correction the loop has weakened.

## Hypotheses and what would decide them

Share removed = 1 - RMS after / RMS before, of the lateness and of the recovery error in dB, over recordings left out, 5 to 18 kHz.

| | If | Then |
|---|---|---|
| H1 | F removes 30% or more, and the error falls in at least 9 of 12 recordings | the static curve is a substantial part (A) |
| | F removes less than 10% | the static curve isn't the cause, whatever it does to steady sound |
| | between | a part, stated as such |
| H2 | C2 removes at least 15 points more than F | error through the feedback matters (B) |
| H3 | steady error falls by half or more and the lateness stays within 10% | the control path comes first (C, D) |
| H4 | the destination level's effect in the 363 stays above half of 1.6 ms per 10 dB at equal starting states, and the lateness goes with the residual charge | residual charging is a candidate (C) |
| H5 | the exact solution of the discharge differs from the approximation by more than 0.5 ms at falls, in the direction of the error | the approximation is a candidate (D) |
| H6 | the lateness differs between ranges where band 3 and band 4 dominate by more than twice its standard error | the bands matter separately (E) |

**Direct check of C and D:** in the model, and only after falls, the residual charge, R435, R440, D408's voltage and Q409's limit are each changed by a set amount. Each leaves its own pattern of lateness over starting voltage and destination level. The measured pattern is compared with these.

## Candidate checks before any measurement

`tools/research/recovery/check.py`: product of `swing` and steepness, only the allowed numbers changed, R435 unchanged, effective values after construction, recordings in the right split, checksums of code and numbers. It has to refuse the first round of the last trial.

## Identifiability

363, channel 1: the factor on R436 + R437 is held at 0.40, 0.48, 0.60, 0.70, 0.80, 0.90, 1.04 and 1.20; everything else that Own may change is fitted again from two starting points (0.1.0 and Own), with the falls at weight 0, 1.5 and 3. Losses are reported one by one. Then the singular values and correlations of the scaled Jacobian.
A fitted factor is not a measured resistance.

## What this can't show

No production change follows from it, however good the numbers. A correction that helps shows where the error acts, not which part causes it. No dependence on duration found isn't proof that there is no memory. The 363's part values are unknown; the 362's schematic serves as its structure.

## Amendment 1, after the frozen and closed-loop experiments, before the two tests below

By the limits above H1 is answered: F removes 2% of the lateness and 4% of the recovery error. But F also removed only 16% of the steady error, so it was a weak test. And at the same gate voltage the recovery error has the pattern of the steady one, two to four times as large and narrower than the distance
of the knots (0.35 V). Feedback makes a wrong gain cell look smaller in steady sound, by one plus the loop gain, and hardly during a recovery. So, **chosen after seeing that result and therefore exploratory**:

- **Fine:** the same experiment with 20 knots and a tenth of the penalty, again from steady sound only. Counts like H1 if it removes at least a third of the steady error in recordings left out.
- **Upper bound:** a frozen curve over the gate voltage estimated from the *recovery* of the other recordings of the channel. This is not a static correction and never will be one; it asks how much *any* curve over the gate voltage could explain in a recording it hasn't seen.
  Below 10%: no static curve of this form can be the main cause. 30% or more: the static curve stays a candidate in spite of F.

## Amendment 2, an outside review, before the matched falls, the discharge and the joint fit

An independent reviewer read the trial of the falls (not the results above) and proposed mechanisms. Written down with what would decide them, before any of these was measured. The frozen, closed-loop and upper-bound results were known.

| | Claim | Test | Supported if |
|---|---|---|---|
| N1 | 363: with a louder destination `v2 - emitter` stays below D408's voltage, D408 stops and the slow R440 path is left; that makes the model late | D408's charge after each fall, from the log | at equal starting voltage D408's share falls with the destination level, **and** lateness follows that share better than the destination level itself |
| N2 | 363: charge on noise peaks after the fall holds the first smoother up, more with a louder destination | residual charge from the log; same as H4 | lateness follows the charge at equal starting voltage and destination level |
| N3 | 362: when Q409 is cut off, R440's own current should be limited too; `release()` doesn't do that | how often the limit is reached after real falls; the exact solution (H5) contains it | it happens, and the exact solution moves the lateness towards zero |
| N4 | At the same momentary gain the model's slope error depends on the destination level | slope of hardware and model at the same gain, per range | the destination coefficient is beyond twice its standard error |
| N5 | Steady error and recovery error have opposite signs, so one local static error can't cause both | both errors at the same gate voltage | opposite signs at the same voltage |
| N6 | A free curve for the FET, fitted together with the control path from several starts, separates the two causes | the joint fit below | see below |

**Joint fit.** Free: the curve inside the loop (14 knots), and of the control path `feed`, `below`, `down`, `hold1`, `tap`'s relatives as far as the released fit has them, and `idle` in the 362. Starts: 0.1.0, and the schematic's values (`below` 0.27 V, `down` 0.6 V, `feed` 1, `idle` 0.6 V). Trained on steady pieces and falls of the channel's other recordings, judged on the one left out.
Compared: curve only, control path only, both. The cause with the larger gain of its own, in recordings left out, is the larger part; what neither removes stays unresolved. If the two starts end more than 10% apart in the numbers at an equal loss, those numbers aren't identified and aren't interpreted.
Nothing of this is a candidate for the plugin.

# Results

Written 2027-01-01. Numbers are shares removed in recordings left out, 5 to 18 kHz, unless stated. Scripts: `tools/research/recovery`.

## In short

1. **Neither cause alone explains the timing error of the 363; both together explain more than half of it.** (M, I) A new gain curve alone leaves the destination level's effect as it was (1.44 of 1.51 ms per 10 dB), and so do new control values alone (1.45). Fitted together they remove three quarters of it (0.39).
2. **The gain cell's static curve is wrong in a way that steady sound hardly shows.** At the same gate voltage the error during a recovery has the same sign as in steady sound and is two to four times as large. Feedback hides it in steady sound.
3. **With a free curve the 363's control path moves towards the schematic:** the factor on R436 + R437 from 0.48 to about 0.95, D408 from 1.02 to about 0.7 V, `below` from 1.3 to about 0.6 V (schematic 0.27), separately in both channels. In channel 2 both starts end there; in channel 1 the one from 0.1.0 stopped on the way, at 0.71, with a 14% higher loss. The odd values of 0.1.0 probably make up for a wrong gain curve. (I; not measured parts)
4. **Nothing of this is ready for the plugin.** Sine bursts in the 363's first channel get worse (0.09 to 0.18 dB), the 362's attack too, the third harmonic wasn't looked at, and the curve is a shape without a circuit behind it yet.

## The model and the steady error

The probes change nothing: bit for bit the released code when both are built with the same rounding, -145 dB or less from the project's normal build. (M)
Steady error, RMS: 0.08 dB in the 362, 0.09 to 0.12 in the 363. Which quantity it follows best can't be told: input level, gate voltage and gate voltage above the FET's start leave 0.075 to 0.076 dB, detector level and gain 0.080 to 0.084. A curve of one unit doesn't help the other. The shared wave is real, but it isn't one shared curve. (M, D)

## Frozen and closed loop

| | steady | recovery | lateness |
|---|---|---|---|
| 8 knots: F / C / C2 | 16 / 9 / 9% | 4 / 3 / 2% | 2 / 2 / -1% |
| 20 knots: F / C / C2 | 38 / 22 / 36% | 12 / 11 / 19% | 7 / 7 / 15% |
| Upper bound: any frozen curve over the gate voltage, learnt from recoveries | | 35% | 46% |

- **H1** by its letter: no (2%). But that test was weak, because eight knots removed little of the steady error. The fine one gives 7 to 12%, the upper bound 46%: the static curve stays a candidate.
- **H2:** no. C2 gains 8 points over F in lateness, 7 in recovery; 15 were asked for.
- **H3:** not decided; no correction halved the steady error.
- An offset next to the shift doesn't shrink the shift (1.45 to 1.55 ms in the 362, 2.31 to 2.46 in the 363). A constant gain error isn't the cause.
- Controls: the same curve upside down makes everything worse by 14 to 62%; other numbers of knots and penalties give the same picture with sizes from 3 to 29%; the other unit's curve doesn't help.
- The curve alone makes the sine bursts of both first channels worse (363: 0.09 to 0.22 and 0.28 dB). The released control path was fitted on them *with the released curve*. Hence the joint fit.

![Error at the same gate voltage](figures/recovery_same_voltage.png)

## Matched falls

363, 92 falls. Lateness per 10 dB of destination at equal starting voltage: **+1.51 ± 0.13 ms**; per 0.1 V of start +0.17 ± 0.02; both explain 60% in recordings left out. 362, 38 falls: +0.36 ± 0.30, hardly anything explained.

- **H4:** the effect survives matching, but the residual charge doesn't carry it. It rises with the destination level (0.75) and adds nothing to it (+0.20 ± 0.52 per standard deviation).
- D408's share of the discharge does: in the 363 it drops with a louder destination, at a middle starting voltage from 24 to 7%, at a high one from 50 to 32%. With it in the regression the destination's own effect halves to +0.71 ± 0.23.
  This is the model's D408, not the hardware's: it shows where the model goes wrong, not what the hardware does.
- Changing one part only after falls (charge, R435, R440, D408, Q409) removes 6% at most. No single part has the error's pattern.

## The discharge

**H5:** no. The exact solution moves the 363 by 0.00 ms and the 362 by 0.2 to 0.3 ms (at most 0.6), better in channel 1 (1.50 to 1.35 ms), worse in channel 2 (1.36 to 1.56). `release()` is a good approximation where the falls go. Its slope differs most just below D408's voltage.

## The bands

**H6:** yes by the rule, but small: 5-8 kHz is later than 15-18 kHz by 0.31 ± 0.05 ms in the 362 and 0.21 ± 0.10 in the 363. One shift for both bands leaves 0.301 dB in the 363, one for each 0.298. Band 3 moves every range at least as much as band 4 up to 15 kHz.
In the 363 the destination's effect is larger in band 3 (+1.9 ± 0.2 ms per 10 dB) than in band 4 (+0.7 ± 0.1), but the two can only partly be told apart (0.66). The error is shared, not one band's.

## Curve and control path together

Fitted on steady sound, falls and the sine bursts. **That departs from amendment 2:** the bursts were added after the controls above had shown that the curve alone makes them worse. The fit as announced, without them, is given below the table.

| | recovery | lateness | sine bursts, recovery (dB) | lateness per 10 dB of destination (ms) |
|---|---|---|---|---|
| 363: control path only | 2 to 6% | 4 to 6% | 0.09 to 0.13, 0.16 to 0.20 | +1.45 ± 0.14 |
| 363: curve only | 27, 33% | 17, 18% | 0.09 to 0.17, 0.16 to 0.23 | +1.44 ± 0.14 |
| 363: both, from 0.1.0 | 42, 57% | 40, 66% | 0.09 to 0.17, 0.16 to 0.17 | +0.58 ± 0.09 |
| 363: both, from the schematic | 55, 59% | 59, 69% | 0.09 to 0.18, 0.16 to 0.18 | **+0.39 ± 0.09** |
| 362 ch. 1: control / curve / both | 19 / 22 / 40% | 37 / 22 / 51% | 0.10 to 0.10 / 0.12 / 0.10 | +0.20 / +0.14 / +0.16 ± 0.15 |

(363: channel 1, channel 2. "Both" ran until nothing improved, up to 24 steps. After the usual 6 steps the last value was +0.04 ± 0.12; that was an unfinished fit, not a better one. "Control path only" and "curve only" ran 6 steps; the first ended at the same loss from both starts, within 0.5%, the second had one start.)
Steady sines take part in none of these fits. With both they get better in the 363's second channel (0.12 to 0.05 to 0.10 dB), and at 500 Hz worse in the first (0.08 to 0.15 dB).
Without the bursts in the fit "both" reaches 53 to 64% of the recovery and 55 to 77% of the lateness, and the bursts get two to four times worse: **noise and sines still ask for different things.** (U)
One channel's control path and curve remove 57 and 54% of the other channel's recovery error in the 363, although that channel took no part. In the 362 they don't carry over; its second channel has a single recording, and its fit misses steady sines by 0.5 to 0.7 dB. It isn't interpreted.

![Lateness by destination level](figures/recovery_destination.png)
![The curves](figures/recovery_curves.png)

The curve has two dips, at -0.35 and +0.25 V, in both channels of the 363 and from both starts. In the 362 it is smaller and looks different. No single FET does that. Two FETs that start at different voltages might, or the rectifier. (U)

## The outside review

| | Outcome |
|---|---|
| N1, D408 stops with a louder destination | **Supported**, in the model: the share drops as described and explains a little more than the destination level (63 against 60%). |
| N2, charge on noise peaks | Not supported as a cause of its own. |
| N3, Q409 cut off in the 362 | **Refuted** for these falls: it never happens, and there are always more than 5 uA to spare. |
| N4, slope at the same gain | Not decided. The test's error (0.012 to 0.026 dB/ms) is larger than the effect to be expected (about 0.005). |
| N5, opposite signs | **Refuted:** at the same gate voltage the signs agree. They seemed opposite because steady sound at -50 dBFS was compared with recoveries at other voltages. |
| N6, free curve, control path, start from the schematic | **Supported.** The best fit of the 363 was found from the schematic's values, and the control path moved towards them. |

The review's other points: rejecting Light was right; both validation recordings of the 363 are second channel, so the first was never confirmed on noise; a later rule should have a limit for the target range and a separate guard below 5 kHz.

## Identifiability

363, channel 1, with the released form of the gain curve, its numbers free; 48 fits, `swing` times steepness constant in all of them.

| Weight of the falls | Best factor | Within 2% of the best loss | Recovery at 0.48 / best / 1.20 (dB) | Steepness at the best |
|---|---|---|---|---|
| 0 | 0.60 | 0.48 to 0.70 | 0.352 / 0.332 / 0.290 | 5.6 |
| 1.5 | 0.80 | 0.60 to 0.90 | 0.328 / 0.294 / 0.274 | 7.7 |
| 3 | 1.04 | 0.90 to 1.20 | 0.297 / 0.254 / 0.251 | 15.7 |

- **The factor follows the weight, so it isn't a property of the hardware that this model can read.** Each weight has a clear best value, and those of weight 0 and 3 exclude each other. That is the sign of a wrong model, not of too little data. (I)
- At every weight a higher factor helps the recovery and costs sine bursts (0.10 up to 0.18 dB). Steady sines and noise hardly care.
- The two starts end within 4% of each other, but for one fit (12%). At weight 3 there are two valleys, with a steepness of 9 and of 13 to 18.
- Scaled Jacobian, 28 numbers: condition 82 at 0.1.0, 215 at Own. The weakest directions mix the FETs' starts, their softness, `below` and D408's voltage; the starts of bands 2 to 4 correlate at 0.91 to 0.99. The factor itself correlates with the charging diodes (-0.62), `below` (-0.48) and D408 (-0.40).

![Profile](figures/recovery_profile.png)

## What stays open

- Why noise and sine bursts pull the 363's first channel apart. The detector's crest factor and the FET's own signal dependence are untested.
- Which part makes the curve. Until that is known it is a correction, not a model.
- All twelve recordings are well known. A fit with 20 numbers that holds in recordings left out of the fit is still a fit to this hardware session.
- No dependence on duration was found earlier. That doesn't rule out a memory.

## Next experiment

Replace the free curve by a circuit that could make it: two FETs with their own starts and steepness, started from the schematic's control values, with steady sines, bursts, falls and the third harmonic in the fit, on training recordings. Only if it holds the sine bursts at today's 0.09 dB and removes at least 40% of the recovery error does it become a candidate, with a rule written before the validation recordings are looked at.
