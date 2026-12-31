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

## In the model but simplified

- Two FET shunts driven by one control signal, with the schematic's resistors (S) and one fitted steepness (F).
- The clipper is a smooth curve (A) at a fitted level (F).
- Both smoothers are single time constants with faster paths for large changes. Times are fitted (F).
- Not modelled: the limiter on the summed band signals, transformers, coupling capacitors, input filter.
