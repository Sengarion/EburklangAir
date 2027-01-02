# Charging study: why the 362's attack gets worse

Follow-up to [GATE_NETWORK_STUDY.md](GATE_NETWORK_STUDY.md), which left the 362 open: what helps its recovery makes its attack worse. Training recordings only. The sound of 0.1.0 doesn't change, no unopened
recording is used, and the 1000 ms bursts, the validation split and the recordings of the seven final tests stay closed. The limits stay those of the gain cell study.

## Protocol (written before any new fit)

### Seen before (calculated from fits that exist, `charge.py`)

- 59 rises in the three recordings of channel 1. In 0.1.0 and in every fit the largest error follows rises to a middle level (-35 to -22 dBFS). D4 and B4 turn down 0.8 to 0.9 dB too far there in the low ranges, 2 to 6 ms after the rise, and the error fades over 40 ms.
  DG moves it: 0.7 dB too far in the highs, 0.3 to 0.8 dB in the lows. After louder rises and in the sine bursts the errors are smaller.
- Band 1 does nothing in these noise recordings (50 mV at its gates: 0.00 dB in every range). What the last report calls "bands 1 and 2" is **band 2**.
- The fits of both earlier studies contain the recovery and the steady level of the noise and the attack of the sine bursts, **but not the attack in noise**. That was only judged. 0.1.0 was fitted to it.
- Two constants of the model are the same for all bands, but not in the circuit: the rectifier's current at rest (0.5 uA) is entered as a voltage across 20k, which is R436 + R437 of bands 3 and 4; in band 2 it is 40k. And D404 + D405
  take over at 1.25 V, at twice the current in bands 3 and 4. In band 2 the first shifts the rectifier by 34 mV, the second the bypass by 68 mV (C).

### Questions, in this order

**1. Is the attack worse because no fit was shown it?** `rise=1` adds the noise's attack (2 to 12 ms, all eight ranges) to what is fitted, with the same weight as the recovery. B4, T4, D4 and DG are fitted again with it, from their first start and from the end of their earlier fit. Of two
fits of a model the one with the smaller loss counts. Each noise recording is left out in turn, and the limits are read from the recordings left out, as before.

- **Yes**, if noise attack comes to +0.02 dB or less in T4, D4 or DG, and its recovery loses 5 points at most.
- **No**, if the attack stays above +0.02 dB or the recovery loses more: then the model can't do both, and its structure is wrong somewhere.
- If yes, the same is done for T4 in both channels of the 363, where T4 also missed its attack limit. Its miss in the gate network study stays a miss of that fit.

**2. Which part of the charging path is it?** On the smaller of T4 and D4 that does better in question 1 (within 3 points: T4), with `rise=1`, one change at a time:

| Name | Change | Free numbers | Possible if |
|---|---|---|---|
| P | rest current and bypass from each band's own resistors (`ohms`) | 0 | always, it is the schematic |
| A | R411 and R412 adjusted on test: an alpha of its own for bands 2 and 4 | 2 | 0.8 to 1 |
| K | C406 within its tolerance, one scale for bands 1 and 2, one for 3 and 4 | 2 | 0.8 to 1.2 |
| R | R408 of band 2, 10k on the scan | 1 | 0.9 to 1.1 |
| S | a resistance in front of R436: Q408's outputs | 1 | 0 to 5k |
| Y | the voltage of D404 + D405 | 1 | 1.0 to 1.4 V |
| GC | charging numbers of its own for band 2 (`feed`, `up`, `upOhms`) | 3 | diagnosis |
| GD | discharging numbers of its own for band 2 (`below`, `down`) | 2 | diagnosis |

- A change **helps** if the recovery gains 3 points, or a missed limit is met, and no other limit is newly missed.
- GC against GD says whether the band's difference lies in charging or discharging. They have no cause of their own, so they are never candidates.
- Changes that help are then put together once. That combination is the study's result, whatever it gives.

**3. Does it carry over?** The result is applied to channel 2 (one training recording). A diagnosis, no decision.

Nothing here decides on a release.

### Amendment 1 (after questions 1 and 2, before the fits it describes)

Seen: with the attack in the fit, noise attack meets its limit in all four models. None of P, A, K, R, S and Y helps by the rule; R and S get better only at impossible values (R408 2.1 times, -5.2k). GC brings T4 from 17 to 30%, GD takes it to 12%. So the
difference is in the charging, and it isn't one of the parts on the list. Added:

| Name | Change | Free numbers | For |
|---|---|---|---|
| GF | `feed` of its own for band 2 | 1 | diagnosis: first capacitor, C410 |
| GU | `up` and `upOhms` of their own for band 2 | 2 | diagnosis: second capacitor, C406 |
| Q | C410 within its tolerance, one scale for bands 1 and 2, one for 3 and 4 (0.8 to 1.2) | 2 | candidate; left off the list by mistake |
| GC, 363 | the same three numbers in both channels of the 363 | 3 | diagnosis |

The 363 decides how to read GC. If its band 2 wants the same difference (`feedL` / `feed` within 25% of the 362's 1.77 in both channels), something is missing in the model for every unit. If it stays within 25% of 1, the difference belongs to this 362. Anything else stays open.

### Amendment 2 (after amendment 1's fits, before the fits it describes; the last one)

Seen: `feedL` / `feed` is 1.77 and 1.86 in the 362 and 1.08 and 1.04 in the 363, so by the rule the difference belongs to this 362. Two diagnoses, no candidates:

- GF with a `feed` of its own for band 4 as well (`quick4`, channel 1): do bands 3 and 4 agree? They do if `feed4` lies between 0.8 and 1.25.
- GF in the 362's channel 2, whose cards are others. It has one recording, so nothing is left out and only the ratio is read: above 1.4 it is the unit's (or its kind of card), below 1.25 channel 1's.

### Mistakes on the way

- The first fit with a number of its own for band 4 didn't separate it: the option's name (`feed4`) looked to the code like one of band 2's own numbers. It repeated GF and came to the same error (0.4496 and 0.4498). Renamed `quick4` and fitted again; only that one counts.
- After the last amendment one check was added: the 363's `feed` held at 0.48, 0.7 and 1.4. Every fit had started at 1, so an end near 1 needed it. It describes and decides nothing.

## Result

1. **The worse attack in noise was mostly a gap in the fits (M).** No fit had been shown it. With it, all four models meet that limit. It costs recovery: T4 goes from 21 to 17%, DG from 35 to 30%, D4 from 28 to 17%.
2. **What stays is band 2's charging, in the first capacitor (M).** One number more, a `feed` of its own for band 2, and T4 goes from 17 to 30%. Numbers of its own for the discharge or for the second capacitor don't do that (12 and 14%).
3. **No part on the list explains it.** Seven candidates, none helps by the rule.
4. **It belongs to this 362, most likely to its first channel.** In both channels of the 363 band 2 and the high bands charge alike. The 362's second channel shows less than half of the difference, and channel 1's numbers don't help there.
5. **By the way: the 363 charges as the schematic says.** With the divider its R436 + R437 come out at 0.9 to 1.05 times the drawn value, where 0.1.0 has 0.48, never explained.
6. **The 362 still isn't solved.** 30% is short of 40%, and the range below 5 kHz stays worse in every version. Nothing is built in.

### 1. The attack in the fit

362, channel 1, recordings left out. Of two starts the one with the smaller loss. Bold: missed.

| | Recovery before, now | Below 5 kHz, recovery / steady | Attack noise / worst burst | Worst burst's recovery | Third |
|---|---|---|---|---|---|
| B4 | 13, **7%** | **+0.027 / +0.014** | -0.001 / -0.003 | +0.010 | met |
| T4 | 21, **17%** | **+0.088 / +0.041** | +0.004 / +0.011 | **+0.055** | **+0.94** |
| D4 | 28, **17%** | **+0.068 / +0.041** | -0.004 / +0.004 | **+0.033** | met |
| DG | 35, **30%** | **+0.030 / +0.027** | +0.004 / **+0.025** | -0.005 | **+0.58** |

By the rule the answer is yes: T4 meets the limit and loses 4.1 points. The whole attack limit, bursts included, is met by B4, T4 and D4.

T4 on the 363, the same way:

| | Recovery | Attack noise / worst burst | Still missed |
|---|---|---|---|
| Channel 1 | 63% | -0.037 / **+0.062** | bursts (+0.033, limit 0.03), attack of the 18 kHz burst, third |
| Channel 2 | 57% | -0.037 / +0.010 | below 5 kHz, steady (+0.014, limit 0.01) |

In channel 2 T4 now misses one limit by 0.004 dB. In the gate network study it missed attack and third harmonic there. Channel 1's miss lies in the sine bursts, not in noise: at 5 and 18 kHz the gain falls too fast in the first millisecond, as with GE.

### 2. One change at a time

T4 with the attack in the fit, 362, channel 1, recordings left out. T4 itself: 17%, loss 0.493.

| | Recovery | Loss | What it came to | Helps? |
|---|---|---|---|---|
| P, each band's own resistors | 16% | 0.508 | no free number | no |
| A, alpha per band | 17% | 0.412 | band 2: 0.93, the others 0.89 | no: meets the bursts, misses a sine (+0.037) |
| K, C406 | 19% | 0.467 | 1.10 and 1.11 | no: meets the bursts, misses a sine (+0.024) |
| Q, C410 | 17% | 0.418 | 1.10 and 0.91 | no: meets the bursts, misses a sine (+0.056) |
| R, R408 of band 2 | 8% | 0.421 | **2.1 times** | no, impossible |
| S, resistance before R436 | 14% | 0.452 | **-5.2k** | no, impossible |
| Y, D404 + D405 | 17% | 0.492 | 1.16 V | no |
| GD, discharge (diagnosis) | 12% | 0.465 | | |
| GU, second capacitor (diagnosis) | 14% | 0.409 | | |
| GF, first capacitor (diagnosis) | **30%** | 0.450 | `feed` 0.42, band 2 0.79 | |
| GC, both capacitors (diagnosis) | **30%** | 0.371 | `feed` 0.43, band 2 0.76 | |

- GF gains the recovery back and with it a worse attack (+0.042 in noise, +0.028 in the worst burst). GC keeps the noise attack (+0.010) and misses the 5 kHz bursts (+0.031).
- GU has a smaller error than GF on what it was fitted to, and predicts recordings it hasn't seen worse. Read from the recordings left out, it is the first capacitor.
- Below 5 kHz stays +0.07 / +0.03 to +0.05 dB with GF and GC. So band 2's charging isn't all that is wrong there; its steady level is off too.
- P is what the schematic says and changes little. The model can take it over when it is next fitted for another reason.

### 3. Whose difference is it?

`feed`: R436 + R437 while charging, as a factor on the drawn value.

| | Bands 3 and 4 | Band 2 | Ratio |
|---|---|---|---|
| 362 ch. 1, GC / GF | 0.43 / 0.42 | 0.76 / 0.79 | **1.8 / 1.9** |
| 362 ch. 1, DG, two starts | 0.46, 0.47 | 0.86, 0.90 | 1.9, 1.9 |
| 362 ch. 2, GF, one recording | 0.64 | 0.80 | 1.3 |
| 363 ch. 1, GC | 1.01 | 1.09 | 1.1 |
| 363 ch. 2, GC | 1.05 | 1.09 | 1.0 |

- Without the attack in the fit the 362's ratio was anything from 1.2 to 2.5.
- Bands 3 and 4 agree: 1.02 (`quick4`). So it isn't one band alone, but both high ones against band 2.
- Channel 2 lies between the two limits of amendment 2, so the rule leaves it **open**. Applied to it, the model that question 1 leaves (T4) removes 24% of the recovery error, with +0.115 / +0.024 dB below 5 kHz. It gains next to nothing from the ratio (loss 0.240 to 0.235), and channel 1's GF, carried over, removes 15% there, plain T4 24%.
- The 363, `feed` held, loss of the whole fit:

| | 0.48 | 0.7 | free | 1.4 |
|---|---|---|---|---|
| Channel 1 | 0.479 | 0.377 | 0.324 at 0.96 | 0.464 |
| Channel 2 | 0.714 | 0.509 | 0.433 at 0.98 | 0.576 |

What makes the high bands of this channel charge twice as fast isn't known. Other resistors than on the scan would do it, 4.3k instead of 10k; nobody has looked. The fits don't show that it is the resistors.

### Not done

- The 362's loss below 5 kHz, which lies in band 2's steady level as well.
- R436 and R437 on the cards of the recorded 362: nobody has seen them.
- DG, D4 and GE on the 363 with the attack in the fit. GE stays frozen as it is.
- Nothing was scored on the validation split, the 1000 ms bursts or any test recording.

### Repeat

As in the gate network study, plus `charge.py 362:1 -v NAME`, `carried.py NAME`, and the options `rise=` and `add=` of `fold.py`. Results: `../EburklangAir-data/results/charging_362`.
