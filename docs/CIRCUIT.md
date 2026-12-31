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

compressor:  in ─ FET attenuator ─ amplifier ─ diode clipper ─┬─ out
                       └── smoother 2 ── smoother 1 ── rectifier
```

- The main path isn't compressed. Each band signal is added to it.
- Band 2 is made by subtraction, and band 4 overlaps band 3.
- The detector listens to the compressor's own output, so this is feedback compression.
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
| R436, R437 | 20k | 10k | charge the first capacitor |
| C410 | 0.1 uF | 0.1 uF | first capacitor |
| R440, C406 | 47k, 2.2 uF | 47k, 1 uF | second smoother |
| R408 | 47k; **10k in band 2** | 47k | second half of the gain cell |

Part numbers are band 4's. The first capacitor therefore discharges in 60 ms in the low bands and 29 ms in the high ones (C).

- D404 + D405 bypass R436 while charging; D406 + D407 and D408 bypass R440 on large rises and falls.
- C403 (330 pF) across R415 (18.2k) rolls bands 2 to 4 off at 26.5 kHz (C). Band 1 doesn't have it.
- C406 doesn't go to ground but to the emitter of Q406, which carries about 5% of the band's output (C). So a little audio reaches the
  FETs' gates, probably to lower their distortion (A). Not modelled.

## In the model but simplified

- Filters, resistors and capacitors have the schematic's values (S), except as listed here. Diodes are a fixed drop with a resistance (F).
- C403's roll-off is second order at 38 kHz, Q 0.79 (362) and 36 kHz, Q 1.09 (363) (F). The hardware's bands arrive as late as 26.5 kHz
  first order would make them, but lose less level. Something besides C403 must delay them; what, isn't known.
- The input rolls off at 34 kHz (362) and 27 kHz (363), first order (F).
- Transformers and coupling capacitors are one second-order high-pass for the whole signal, 6.7 Hz, Q 0.73 (362) and 12.0 Hz, Q 0.73 (363), and a first-order one for
  what the bands add, 8.7 Hz (362) and 7.2 Hz (363) (F, from phase and 40 Hz bursts).
- The signal across the second FET of a gain cell makes it conduct a little more; the first one conducts a little less (F, from the third harmonic).
- While falling, the first smoother aims 0.3 V (362) or 1.1 V (363) below rest, and small falls of the second smoother are 0.70 or 0.95 times
  as fast as its parts give (F). The recordings show both; no part has been found that explains them.
- R436 + R437 act 1.4 times (362) or 0.9 times (363) as large while charging (F). In the 363's fit, D404 + D405 never conduct.
- The FETs have one fitted steepness and an exponential start, and a starting voltage per band, as the cards were trimmed (F).
- The clipper is a smooth curve (A) at a fitted level (F).
- The 363's own part values are unknown. It uses the 362's, with R435 scaled by a fitted 1.44.
- Band 1's first smoother discharges as if its resistor were 0.86 (362) or 0.84 (363, on top of its 1.44) of the 560k read from the scan (F). Both
  units agree. The scan should be read again there.
- Left out because it made no difference to the fit: Q409 can't pull its output down.
- Tried without gain: a dead zone and a soft diode in the rectifier, a rectifier ahead of the roll-off, the clipper ahead of the roll-off, clip levels of their
  own for bands 3 and 4, a limiter on the summed bands, a capacitance across the second FETs, free values for the filters of bands 3 and 4.
- Not modelled: transformer distortion, the second harmonic.
