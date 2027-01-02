# Which circuit makes the gain curve?

Research only, on training recordings; the plugin stays as it is. Follows [Recovery mechanism](RECOVERY_MECHANISM.md), after two independent reviews of it (called A and B here). The protocol, up to "Amendment 1", was written and committed on 2027-01-01 before the first result of this study. The two amendments came during it; each says what had been seen by then.

Labels as before: **M** measured, **D** derived, **I** inferred, **U** unresolved.

# Protocol

## What the reviews found, checked against the code

| Point | Checked | What follows |
|---|---|---|
| A: the folds shared one Jacobian, taken at the mean of all folds and the full fit | **Right** (`joint.py`, `mid`). The loss of each fold was clean, its path wasn't | Every fold on its own; a test that the left-out recording can't reach it |
| A: unequal numbers of steps | Right | One stopping rule and one ceiling for all models |
| A: the sine bursts are fitted, not predicted | Right | Said at every number; whole frequencies and durations left out for the best candidate |
| A: two knots lie at -0.346 and +0.231 V, where the dips are | Right | Other numbers of knots, shifted knots, a smooth curve |
| A: the correction isn't tied to the FETs' conductances | Right | Real circuits below |
| B: all four bands share one curve, though R408 is 10k in band 2 and 47k elsewhere | Right | The bursts' error by frequency and duration; circuits use each band's own resistors |
| B: FET 1 alone can't turn down by more than 3.3k / 13.3k = -12.1 dB. Starting about 0.55 V before FET 2, with a knee of 0.05 V, it gives both dips | Arithmetic right, the rest to be tested | Model D, started from there too |
| B: the third harmonic's term is centred in units of the knee | Right (`u - 5.9`) | Written in volts, so that it stays where it is |
| B: after a fall the rectifier doesn't conduct, so the dips aren't its doing | To be tested: in noise it does conduct on peaks | Conduction counted; detector-only controls |

One thing neither mentions: **0.1.0 itself was fitted on these recordings.** The reference has seen the recording left out, the new fits haven't. That works against the new models.

## Recordings

As before: training split, sine ramps, sine bursts of 10 and 100 ms. Not used: validation split, 1000 ms bursts, noise bursts, tests, unopened recordings.

## Part 1, the published fit again

Control path only, curve only, both; from 0.1.0 and from the schematic; same data as published. Each fold has its own numbers, Jacobian, damping and stopping. At most 30 steps; stops when two steps in a row gain less than 0.3%.
**Test of the isolation:** the left-out recording's hardware is replaced by noise; the fold's numbers have to stay the same bit for bit.
The published numbers stay as they are; the differences are listed.

## Part 2, are the dips real?

Both fitted together, 363, both channels: 6, 8, 10, 14, 20 and 28 knots; 14 knots shifted by -1/4, +1/4 and +1/2 of their distance; a cubic spline. The penalty is scaled so that the same curve costs the same. Dips count as real if, among the fits with 10 knots or more, each position stays within 0.1 V, the sign stays, and they are there in every fold.
**Controls:** the same fit on made-up hardware, whose cause is known: 0.1.0 itself; another detector only (share of the input +30%, rectifier's slope +30%); two FETs 0.55 V apart; a signal-dependent FET (swing x 2). If a detector alone makes two dips, they say nothing about the FETs.

## Part 3, noise against sines

1. Error of the sine bursts by frequency and duration, released and with the free curve.
2. The same sine bursts measured both ways, as phasor and as energy in 4 ms pieces.
3. Noise falls nearest to the bursts' state (voltage of band 3 or 4 before, level of its detector after): is their error like the bursts'? Without near ones: unresolved.
4. Form factor of the detector's signal (RMS over mean), share of time the rectifier conducts, charge per conduction.
5. Ripple of the gate voltage: gain at the mean voltage against mean gain.

## Part 4, circuits

All on the same data: steady noise and falls from 170 Hz to 18 kHz, sine bursts, sine ramps from 500 Hz, third harmonic at 500 Hz and 5 kHz. All may change the same numbers of the control path, one common detector gain, one common band gain and each band's start (trimmed on the cards).

| | Gain cell | Detector |
|---|---|---|
| B | as released, its numbers free | as released |
| C | FET 1 starts earlier or later by one voltage for all bands | as released |
| D | C, and each FET with its own steepness and knee | as released |
| E | as B, and the FETs' voltage follows the signal: a share of the band's output through C406, and the FET's own drain voltage | as released |
| F | as B | share of the input, rectifier's slope and current at rest free |
| G | D with E or F, whichever helped more | |
| H | free curve (reference, never a candidate) | as released |

Starts: 0.1.0; the schematic's control path; for C, D and G also FET 1 first by 0.55 V and FET 2 first by 0.55 V, with a knee of 0.05 V. The 362 and the 363 are judged separately.

## Limits for a research candidate

Each channel for itself. Noise: in recordings left out. Against the exact numbers of 0.1.0, not rounded ones.

1. Recovery, 5 to 18 kHz, 4 to 80 ms: the mean of the recordings' own improvements is 40% or more; no recording gets worse by more than 0.01 dB.
2. Sine bursts, recovery: 10 ms and 100 ms each at most 0.01 dB worse, no frequency by more than 0.03.
3. Steady noise at most 0.01 dB worse; steady sines together 0.01, each frequency 0.02.
4. Below 5 kHz (170 Hz to 5 kHz): recovery and steady at most 0.01 dB worse.
5. Attack at most 0.02 dB worse, in noise and in bursts.
6. Third harmonic at most 0.5 dB worse.
7. The attenuation falls steadily with the voltage; all parts positive.

Reported, not decisive: lateness, its dependence on the destination level (aim: below 0.6 ms per 10 dB in the 363), one channel's gain cell and control path in the other channel, whole frequencies or durations of sines left out.
**A model that passes is a research candidate, nothing more.** It would need a new protocol and recordings nobody has looked at. The validation recordings of the 363 are both second channel, so they can't confirm the first.

## Amendment 1, after the full fits of B, C, D and H of the 363, before any fold of them

Seen so far: in both channels D from "FET 1 first" removes 54 to 63% of the recovery error and improves the bursts at 5 and 18 kHz, fitted, not predicted. From equal starts the same model stays where B is: two valleys. In channel 1 500 Hz gets worse (bursts 0.068 to 0.117 dB, ramp 0.079 to 0.131).

- **The released fit gave each band its own detector gain and band gain; the protocol shared one change between the bands.** So B4, D4 and H4 get both back for every band, as in the fit of 0.1.0. They replace B, D and H for the limits; the shared ones are reported as well.
- **DS:** D4 with a distance between the starts for each band. Bands that agree speak for a design, bands that scatter for parts that differ.
- **Folds** for B4, D4, DS and H4 in every channel with more than one recording. For D4 and DS from "FET 1 first" only, since equal starts end in the other valley; for the 362 from both orders.
- **Left-out sines** for D4: fitted without one frequency (500, 5000, 18000 Hz; bursts and ramp) and without one duration (10, 100 ms).
- The limits stay as written.

## Amendment 2, after the folds of D4 in the 363, before its results

Seen: D4 meets the limits for recovery, bursts, steady level and below 5 kHz in both channels, in recordings left out. It misses the third harmonic in both (+1.2 and +0.7 dB at 500 Hz, +0.7 at 5 kHz in channel 1) and the bursts' attack in channel 1 (+0.031 dB, limit 0.02).

- **D5** = D4 with the third harmonic's position and width free, and the harmonic weighted 2.5 times as much. In D4 both were held where the released knee puts them, though the knees are three times as sharp now. This choice was made after seeing D4's folds, so D5's numbers from left-out recordings are a little less independent than D4's. The limits stay as written.
- Not run: the models with gains shared by the bands from further starts, and those of the 362's first channel except D. B4 to H4 replace them. Instead B4 and D4 start from 0.1.0 as well.

# Results

**In short, for the 363:** the two FETs of a gain cell don't start at the same voltage. The one in the shunt branch (with 3.3k) conducts 0.34 to 0.43 V before the other. With that, and the control path fitted along with it, 57 to 59% of the recovery error is gone in recordings left out, in both channels; the sine bursts, steady sounds and everything below 5 kHz get better too. One FET law with every number free reaches 9 and 12%.
**One model passes every limit in one channel:** two FETs that the signal moves as well (GE), 363, channel 2. In channel 1 the same model misses one of seven, the attack of a single sine burst (+0.024 dB, limit 0.02). The 362 doesn't pass.
**The plugin is unchanged.** These are training recordings, and a hand-made choice (amendment 2) came after the first folds.

## Part 1: the published fit with folds of their own (M)

The test of the isolation passes: with the left-out hardware replaced by noise the fold's numbers stay the same bit for bit.

| Recovery error removed, left out, mean | Published | Own folds | Lateness, own folds |
|---|---|---|---|
| 363 ch. 1, 2: control path only | 2 to 6% | 5, 2% | 5, 5% |
| 363 ch. 1, 2: curve only | 27, 33% | 27, 33% | 17, 18% |
| 363 ch. 1, 2: both, from 0.1.0 | 42, 57% | 40, 58% | 35, 66% |
| 363 ch. 1, 2: both, from the schematic | 55, 59% | **54, 60%** | 55, 69% |
| 362 ch. 1: control / curve / both | 19 / 22 / 40% | 20 / 22 / 40% | 38 / 22 / 52% |

The shared Jacobian was a fault of method, and it changed nothing that matters. The published conclusion stands.

## Part 2: the two dips are real, in the 363 (M)

Positions of the lows in both channels, 8 to 28 knots, shifted knots, cubic spline, both starts, all folds:

| | First dip | Second dip |
|---|---|---|
| Ch. 1 | -0.30 to -0.44 V, always there | +0.14 to +0.28 V; once +0.42 (one fold, started from 0.1.0) |
| Ch. 2 | -0.30 to -0.44 V, always there | +0.09 to +0.28 V, always there |

With 6 knots, 0.5 V apart, the two become one. The first dip keeps to the limit of 0.1 V, the second misses it narrowly; sign and order never change. They aren't an effect of where the knots lie. In the 362 there are no two clear dips.

Made-up hardware, same fit:

| Cause built in | Curve found |
|---|---|
| none (0.1.0 itself), from the schematic's start | none; the fit finds its way back |
| signal-dependent FET (swing x 2) | none |
| another detector | **one** broad dip, +0.42 V |
| two FETs, 0.55 V apart, sharp knees | **two** dips, -0.34 and +0.22 V |

![Curves with other knots, and from made-up hardware](figures/cell_dips.png)

## Part 3: noise against sines

- **Mostly one frequency (M).** With the shared curve the bursts get worse at 500 Hz (channel 1: 0.07 to 0.22 and 0.24 dB) and hardly at 5 and 18 kHz (0.09 to 0.12 before, 0.11 to 0.13 after). 500 Hz is band 2, the one with R408 = 10k: one curve in dB can't be right for two different dividers. With real parts in the model the contradiction goes away: GE and D4 improve noise and bursts together.
- **Not the way of measuring (M).** The same bursts, measured as energy in 4 ms pieces like the noise, give the same error at 5 and 18 kHz (correlation 0.79 to 1.00). At 500 Hz 4 ms hold only two periods, and the second method doesn't work.
- **No common state to compare (U).** For 10 of 16 bursts no noise fall comes near in voltage before and detector level after; for the other six there are one or two.
- After falls the rectifier still conducts 21 to 29% of the time, in noise and in sines, and only 6 to 17% of the falls see no charge at all from 5 to 45 ms. So the claim that the detector is out of it after a fall doesn't hold in general. Form factors are alike (1.26 to 1.38).
- Ripple of the gate voltage is no explanation: on average under 0.004 dB (0.02 in the 362's second channel).

## Part 4: circuits

Recovery error removed, 5 to 18 kHz. Bold: recordings left out; in brackets: fitted.

| | 363 ch. 1 | 363 ch. 2 | 362 ch. 1 |
|---|---|---|---|
| B4 one FET law, all free | **9%** | **12%** | **13%** |
| E4 the same, moved by the signal | (11%) | (14%) | (16%) |
| F4 the same, detector free | (14%) | (14%) | (15%) |
| C two starts, one steepness and knee, gains shared by the bands | (63%) | (62%) | |
| D4 two FETs | **58%** | **59%** | **28%** |
| DS the same, distance free for each band | **59%** | **62%** | **32%** |
| GE two FETs, moved by the signal | **57%** | **58%** | **27%** |
| GF two FETs, detector free | (64%) | (65%) | (34%) |
| H4 free curve (reference) | **56%** | **60%** | **29%** |

![Improvement in recordings left out](figures/cell_improvement.png)

What the two FETs look like (F), D4:

| | 363 ch. 1 | 363 ch. 2 | 362 ch. 1 |
|---|---|---|---|
| FET 1 before FET 2 | 0.34 V | 0.43 V | 0.43 V |
| Knees, FET 1 / 2 | 0.04 / 0.05 V | 0.06 / 0.06 V | 0.08 / 0.10 V |
| Steepness, against 0.1.0 | 0.43 | 0.51 | 0.51 |
| feed, below, down | 0.91, 0.57 V, 0.57 V | 1.00, 0.65 V, 0.70 V | 0.50, 0.67 V, 0.86 V |

![Gain of the cell with one and two starts](figures/cell_law.png)

- **The order matters.** Started with FET 2 first, channel 1 ends where one FET law is (10%); channel 2 finds its way back to FET 1 first. Started from equal FETs, channel 1 stays with one law too. Started from 0.1.0, both channels stop halfway (22%). So a fit doesn't find this by itself, which is why the earlier trial with two starts gained only 0 to 4%.
- **The distance is well determined (M):** see the profile below.
- **The bands agree.** Given a distance each, bands 2, 3 and 4 differ by less than 0.05 V in both channels of the 363. Band 1 is undetermined by these recordings. That speaks for the design and against scattered parts (I). What in the circuit makes the difference isn't known (U).
- **Two FETs do as well as the free curve** with its 14 points (56, 60, 29%), in every channel (M).
- **Steepness and knee hardly differ between the two FETs** (ratio 0.7 to 1.2): one more number does nearly all of it.
- **The control path moves towards the schematic** as in the joint fit: feed 0.9 to 1.0 instead of 0.48.
- **From channel to channel:** channel 2's changes remove 58 to 63% in channel 1; channel 1's remove 43 to 48% in channel 2 (GE).

Loss with the distance held, D4:

| Distance, V | 0 | 0.15 | 0.25 | free | 0.45 | 0.6 | 0.8 |
|---|---|---|---|---|---|---|---|
| ch. 1 | 0.455 | 0.281 | 0.172 | **0.157** (0.34) | 0.177 | 0.275 | 0.390 |
| ch. 2 | 0.589 | 0.365 | 0.305 | **0.219** (0.43) | 0.225 | 0.311 | 0.520 |

### Lateness

Recordings left out, 363, both channels:

| | Per 10 dB of destination | RMS | Mean |
|---|---|---|---|
| 0.1.0 | +1.51 ± 0.13 ms | 2.35 ms | +0.91 ms |
| B4 | +1.21 ± 0.12 | 1.93 | +0.38 |
| D4 | **+0.67 ± 0.08** | 0.94 | +0.27 |
| GE | +0.71 ± 0.08 | 0.98 | +0.28 |

The aim of 0.6 ms isn't reached; a part of the destination's effect is still unexplained.

### Third harmonic

D4 makes it too weak at 500 Hz (about 3 dB) and too strong at 5 kHz (3 to 5 dB), in both channels: one number can't serve both bands. Where the harmonic sits (D5) helps little. In GE the gates follow the band's output and each FET its own signal, and both channels are within the limit (-0.05 and +0.11; +0.30 and -0.66 dB). The two effects nearly cancel at FET 2, as feedback from drain to gate is meant to do in such circuits. But the share of the output at the gates comes out four to five times as large as C406 and Q406 should give (1.2 to 1.6 V instead of about 0.3 V per unit). So that the signal moves the FETs is supported; that C406 does it isn't (U).

**Corrected on 2027-01-02** ([Gate network study](GATE_NETWORK_STUDY.md)): the recordings don't fix that size; any value from 0 to 1.8 V per unit fits within 2%. The ratio of the two effects is the schematic's. And GE took the gates' signal after each band's resistor to the sum instead of before it, which gave bands 3 and 4 up to 27% too much.

## Against the limits

| | 1 recovery | 2 bursts 10 / 100 ms | 3 steady noise / sines | 4 below 5 kHz | 5 attack noise / worst burst | 6 third | 7 | |
|---|---|---|---|---|---|---|---|---|
| 363 ch. 1, B4 | **9%** | 0.000 / +0.002 | -0.004 / +0.007, **worst +0.022** | -0.049 | -0.039 / +0.020 | -0.60, +0.14 | met | fails |
| 363 ch. 1, D4 | 58% | -0.029 / -0.035 | -0.051 / -0.047 | -0.102 | -0.042 / **+0.031** | **+1.22, +0.65** | met | fails |
| 363 ch. 1, GE | 57% | -0.027 / -0.028 | -0.050 / -0.044 | -0.094 | -0.047 / **+0.024** | -0.05, +0.11 | met | **misses one** |
| 363 ch. 2, B4 | **12%** | -0.026 / -0.026 | -0.002 / -0.014 | -0.030 | -0.015 / **+0.031** | -0.31, +0.15 | met | fails |
| 363 ch. 2, D4 | 59% | -0.086 / -0.098 | -0.031 / -0.067 | -0.065 | +0.012 / +0.014 | **+0.67**, -0.20 | met | misses one |
| 363 ch. 2, GE | 58% | -0.086 / -0.095 | -0.032 / -0.064 | -0.061 | -0.001 / +0.008 | +0.30, -0.66 | met | **passes** |
| 362 ch. 1, D4 | **28%** | -0.024 / -0.019 | -0.007 / -0.028 | **+0.102** | +0.013 / +0.008 | **+0.87**, -0.02 | met | fails |

dB against 0.1.0; bold: limit missed. Noise from recordings left out, sines fitted.

**Sines left out are not predicted as well (M).** D4 without one frequency or duration, error there in dB, 0.1.0 > predicted (10 ms, 100 ms):

| Left out | 363 ch. 1 | 363 ch. 2 |
|---|---|---|
| 500 Hz | 0.07 > 0.18, 0.07 > 0.19 | 0.13 > 0.39, 0.19 > 0.20 |
| 5 kHz | 0.09 > 0.12, 0.12 > 0.12 | 0.14 > 0.14, 0.14 > 0.10 |
| 18 kHz | 0.10 > 0.20, 0.11 > 0.21 | 0.16 > 0.19, 0.15 > 0.13 |
| 10 ms (500 Hz, 5, 18 kHz) | 0.07, 0.09, 0.10 > 0.16, 0.21, 0.28 | 0.13, 0.14, 0.16 > 0.51, 0.13, 0.18 |
| 100 ms (500 Hz, 5, 18 kHz) | 0.07, 0.12, 0.11 > 0.10, 0.14, 0.11 | 0.19, 0.14, 0.15 > 0.11, 0.09, 0.11 |

0.1.0 had seen all of them, so the comparison isn't fair, but the point stays: the short bursts are needed to settle the charging, and the good burst figures above are fits. Noise doesn't determine how fast the 10 ms bursts charge.

## What the reviews got right

| | |
|---|---|
| Shared Jacobian | Right as a fault; without effect on the result |
| The dips may come from the knots or from the detector | Tested, no: they stay with other knots, and another detector makes one dip, not two |
| FET 1 starts first, sharper knees | **Right.** 0.34 to 0.43 V rather than 0.55 to 0.6; knees of 0.04 to 0.06 V as calculated |
| A shelf at -10 dB | Partly: a bend at -6 to -8 dB, no shelf |
| 500 Hz and R408 explain the bursts getting worse | Right for the most part |
| Third harmonic's centre in volts | Right and needed, not enough |
| C406 and Q406 | The form helps, the size doesn't fit the parts |
| Rectifier at low currents, detector's mixing | Alone no: 14% |

## What doesn't follow

- **No change to the plugin.** One channel of one unit passes on training data. The form of the model was chosen on the same recordings that the folds leave out one at a time.
- Channel 1 can't be confirmed by the validation recordings; all of the 363's are second channel.
- The 362 needs its own answer. Two FETs explain part of it (28 against 13%), at the price of a worse recovery below 5 kHz. In its second channel, a single recording, D4 fits 54% where one law fits none.
- Not run: amendment 2 lists them; GF, E4 and F4 with recordings left out, and profiles of numbers other than the distance.

## Repeat

`tools/research/recovery`, after `instrument.py`, `static.py` and `loop.py`: `cell.py FOLDER` builds the model (and alone checks that it equals the released one), `isolated.py` the test of the isolation, `fold.py 363:2 GE first1 third=.05 folds` one fit, `screen.py` the limits, `dips.py`, `cross.py`, `destination.py`, `waves.py`, `cellfigures.py`. A fit with folds takes 2 to 25 minutes.
