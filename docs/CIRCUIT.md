# Circuit

Labels: **S** read from a schematic, **C** calculated from S, **M** measured, **F** fitted, **A** assumed.
Sources, linked and never copied here: [CAT 22 schematic](https://richardhess.com/manuals/Dolby/Dolby%20CAT%2022%20Schematic%20scan%2001.pdf),
[363 manual](https://richardhess.com/manuals/Dolby/Dolby_363_8.Manual.pdf), figures 6.4 and 6.5.

## Signal flow (S)

```
input ─┬──────────────────────────── main path ───────────────────────────┐
       ├─ low-pass 81 Hz ─────── band 1 ─ compressor 1 ─┐                  │
       ├─ input − (1 + 3) ────── band 2 ─ compressor 2 ─┤                  │
       ├─ high-pass 3.0 kHz ──── band 3 ─ compressor 3 ─┼─ limiter ─ sum ──┴─ output
       └─ high-pass 9.6 kHz ──── band 4 ─ compressor 4 ─┘

compressor:  in ─┬─ FET attenuator ─ amplifier ─ diode clipper ─┬─ out
                 │       └── smoother 2 ── smoother 1 ── rectifier
                 └────────────── R426, 10k ──────────────────────┘
```

- The main path isn't compressed. Each band signal is added to it.
- Band 2 is made by subtraction, and band 4 overlaps band 3.
- The detector hears two things: the compressor's output, which makes this feedback compression, and through a second resistor the band before the gain cell.
  See [The detector's second input](#the-detectors-second-input-s-found-on-2026-12-31).
- Both units have this structure. The 363's drawing shows its A-type compressors only as a block.

## Band filters

| Band | Parts (S) | Frequency, Q (C) |
|---|---|---|
| 1 | R180 301k, R181 274k, C180 10n, C181 4n7 | 80.8 Hz, 0.73, second order |
| 3 | R380 11k, R382 5k62, C380 and C381 6n8 | 2.98 kHz, 0.70, second order |
| 4 | R480 12k, R482 4k75, C480 and C481 2n2 | 9.58 kHz, 0.79, second order |
| 2 | R287 and R288 10k, R280 2k21, R282 1k07 | input − 1.03 × (band 1 + band 3) |

## Summing resistors (S), as gain relative to band 2 (C)

| | Band 1 | Band 2 | Band 3 | Band 4 |
|---|---|---|---|---|
| CAT 22 | 11.0k: 1.03 | 11.3k: 1 | 8.87k: 1.27 | 9.53k: 1.19 |
| CAT 300 | 97.6k: 1.02 | 100k: 1 | 76.8k: 1.30 | 82.5k: 1.21 |

The scan is hard to read at R109, R209 and R309; the CAT 300's clear values support the reading.

## Control circuit (S), read again on 2026-12-31

| Part | Bands 1 and 2 | Bands 3 and 4 | What it does |
|---|---|---|---|
| R435 | 560k | 270k | discharges the first capacitor: the hold after a burst |
| D402, D403 | silicon | silicon | the rectifier, in series with R436 and R437 |
| R436, R437 | 20k | 10k | charge the first capacitor |
| C410 | 0.1 uF | 0.1 uF | first capacitor |
| R440, C406 | 47k, 2.2 uF | 47k, 1 uF | second smoother |
| R408 | 47k; **10k in band 2** | 47k | second half of the gain cell |

Part numbers are band 4's. The first capacitor therefore discharges in 60 ms in the low bands and 29 ms in the high ones (C).

- Q408 can drive the rectifier to 5.6 V on one half of the wave and to 3.4 V on the other (C). So loud sound charges the first capacitor no faster than that.
- D404 + D405 bypass R436 while charging; D406 + D407 and D408 bypass R440 on large rises and falls.
- C403 (330 pF) rolls bands 2 to 4 off at 74.7 kHz: it sees R415 (18.2k) and R416 (10k) in parallel, 6.45k (C). Band 1 doesn't have it. Until 2026-12-31 this page
  said 26.5 kHz, from R415 alone.
- C530 (1500 pF) lies across the point where the four summing resistors and R537 (47k) meet, which makes 44.4 kHz for all band signals (C). Together the two
  delay the bands by 5.7 us. The fit had found 5.5 us before either was understood.
- The input filter (R506, C503, R507, C504, then R510, R511, C505, C506) is of fourth order, flat within 0.05 dB to 20 kHz, and delays everything by 11.5 us (C).
- C406 doesn't go to ground but to the emitter of Q406, which carries about 5% of the band's output (C). So a little audio reaches the
  FETs' gates, probably to lower their distortion (A). Not modelled.

## The gates of the two FETs (S), traced on 2027-01-02, not built in

- Both sources lie on the emitter of Q400, whose voltage R401 and R402 (adjusted on test) set.
- Q401's gate gets the control voltage whole, through R404 (330k). Q402's gate gets it through R413 (330k) from a divider: R411 || R412 (adjusted on test) from the control line, R410 (2.7M) to ground.
  So FET 2 starts later and rises a little less steeply than FET 1, also if both FETs are the same. The model of 0.1.0 treats both gates alike.
- With R411 || R412 near 300k the divider takes about 1 uA from C406 (C), little beside R440 and D408.
- The foot of C406 carries 2.2k / 41.2k = 0.053 of the band amplifier's output, before the resistor to the sum. The amplifier makes at least 10.5 times the signal across Q402 (R415 || R416 = 6.45k over
  R418 = 681 ohms, more with R417), so the gates get about 0.56 times that signal (C). Half of it is what cancels a FET's even harmonics.
- Volts per unit (full scale = 1) at the amplifier's output, band 2 and band 4 of the 363 (C): 8.4 to 9.4 and 7.1 to 7.9 from the clipper's diodes, 8.5 and 6.3 from the detector's sensitivity.

What follows for the sound: [GATE_NETWORK_STUDY.md](GATE_NETWORK_STUDY.md).

## The detector's second input (S), found on 2026-12-31

In all four bands the rectifier's amplifier (Q407) adds two signals: the compressor's output through R425 (4.3k), and the band before the gain cell through R426 (10k). In bands 3, 2 and 1
they are R325 and R326, R225 and R226, R125 and R126. So while a band is turned down and its output hardly grows, the detector still hears the input grow and turns it down further.

| Share of the input, in the units of the added signal | Band 1 | Band 2 | Band 3 | Band 4 |
|---|---|---|---|---|
| from the part values (C) | 0.144 | 0.140 | 0.179 | 0.166 |
| 362 (F, one number for all bands) | 0.119 | 0.116 | 0.148 | 0.137 |
| 363 (F, the same) | 0.108 | 0.105 | 0.134 | 0.125 |

The fit didn't know the calculated values. Both units come out 17 and 25% lower. Without this path the model made loud highs up to 0.3 dB too loud, which had looked like a
[dip in the main path](MEASUREMENTS.md#loud-highs-what-looked-like-a-dip).

## The diodes conduct gradually (built in on 2027-01-01)

Up to 0.0.6 the model treated the control circuit's diodes as switches: nothing below a fixed voltage, everything above. A real diode's current grows by a factor e every 0.05 V or so. It matters after
a jump to a medium level, about -37 to -25 dBFS: there the rectifier has little voltage to spare, so its diodes hold the charging current back, and the gain comes down more slowly. The model turned the bands
down too fast, 1 to 1.5 dB too far in the first 4 ms ([Measurements](MEASUREMENTS.md#after-a-sudden-rise)).

| Diodes | In the model | From |
|---|---|---|
| D402, D403, the rectifier | exponential, with R436 and R437 in series; 0.049 V per factor e, 0.5 uA at rest | typical values for the type (A), resistors (S) |
| D404 + D405, across R436 | take over above 1.25 V | two typical drops (A) |
| D406 + D407 and Q409, charge the second smoother | exponential, 0.1 V per factor e, with a resistance | slope (A), voltage and resistance (F) |
| D408, discharges it | exponential, 0.049 V per factor e | slope (A), voltage (F); one for all bands, but one each in the 363's second channel |

With them R435, R436, R437 and R440 have the schematic's values in both units, and four fitted numbers fewer are needed.

## The transistor that limits the discharge (built in on 2027-01-01)

The second smoother's capacitor C406 discharges through D408 into the emitter of Q409. That transistor can only deliver current, not take any. What C406 gives off has to flow into R438 (47k to
ground) and R439 (150k to 9.1 V) (S), and Q409 delivers that much less. Together the two resistors pull to 2.17 V through 35.8k (C). Q409 idles at a few ten uA, and C406 would need about 30 uA to fall by 1 V in 30 ms, so the limit matters.

With a current i taken over from Q409's i0, its emitter rises by 26 mV * ln (i0 / (i0 - i)) (C, the transistor's law). That gives the current in closed form, since 26 mV is about half of D408's 49 mV.

| | Value | From |
|---|---|---|
| R438 and R439 together | 35.8k | C, from S |
| Q409's emitter at rest, above the 2.17 V | 1.05 V (362) | F; the parts give 0.4 to 0.8 V, depending on how the bias is read |

How it was found: with D408's slope left free, the 363 kept a normal diode's (0.043 V against 0.049 V), but the 362 wanted 0.13 to 0.17 V. So in the 362 something else holds the discharge back. Q409 explains it
better than the free slope did (error of the whole fit 1.32 against 1.43; 1.90 without either). The 363 pushes the limit out of reach and gains nothing, so it goes without. Its circuit is unknown there.

An earlier trial, before the diodes conducted gradually, cut the current off hard and found no gain.

## In the model but simplified

- Filters, resistors and capacitors have the schematic's values (S), except as listed here.
- C403's roll-off is 74.7 kHz in the 362 (C) and 167 kHz in the 363 (F), C530's 44.4 kHz in both (C).
- The input filter is a first-order roll-off at 1 MHz (362, so none) or 96 kHz (363) (F): nearly flat, as the schematic's is. Its delay is left out, since it affects everything equally.
- Transformers and coupling capacitors are one second-order high-pass for the whole signal, 7.6 Hz, Q 0.78 (362) and 13.1 Hz, Q 0.81 (363), and a first-order one for
  what the bands add, 7.1 Hz (362) and 5.4 Hz (363) (F, from phase and 40 Hz bursts).
- The signal across the second FET of a gain cell makes it conduct a little more; the first one conducts a little less (F, from the third harmonic).
- While falling, the first smoother aims 0.87 V (362) or 1.34 V (363) below rest (F). The parts give about 0.27 V (C), so this isn't explained, least of all in the 363.
- R436 + R437 act 0.64 times (362, 0.87 up to 0.0.7) or 0.48 times (363) as large while charging (F). With a divider at FET 2's gate the 363 comes out at 0.9 to 1.05, as drawn, and the 362's first channel at 0.42 in bands 3 and 4 and 0.79 in band 2 ([Charging study](CHARGING_362_STUDY.md), not built in). The 362's isn't explained and may make up for another error; the 363's own values are unknown. In the 363 it depends on what is fitted, 0.48 to 1.04 ([Trial](TRIAL_FALLS.md), not built in).
- The FETs have one fitted steepness and an exponential start, and a starting voltage per band, as the cards were trimmed (F).
- The clipper is a smooth curve (A) at a fitted level (F).
- The 363's own part values are unknown. It uses the 362's.
- Band 1's first smoother discharges as if its resistor were 1.06 (362) or 0.87 (363) of the 560k read from the scan (F).
- Tried without gain: a dead zone in the rectifier, softer curves for the clipper, a rectifier ahead of the roll-off, the clipper ahead of the roll-off, clip levels of their
  own for bands 3 and 4, a limiter on the summed bands (D531 and D532; tried twice), a capacitance across the second FETs, free values for the filters of bands 3 and 4.
- Not modelled: transformer distortion, the second harmonic.
