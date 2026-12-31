# Signal flow

```mermaid
flowchart LR
    IN[Input] --> UP[Oversampling] --> CAL[Calibration] --> SUM((+))
    CAL --> B1[Band 1: below 81 Hz] --> C1[Compressor] --> AM[Amount and Mode]
    CAL --> B2[Band 2: between] --> C2[Compressor] --> AM
    CAL --> B3[Band 3: above 3 kHz] --> C3[Compressor] --> AM
    CAL --> B4[Band 4: above 9.6 kHz] --> C4[Compressor] --> AM
    AM --> SUM --> CB[Calibration taken out] --> DOWN[Back to the host's rate] --> AG[Auto Gain] --> OUT[Output]
```

Mid/Side is made right before the encoder and undone right after it. Bypass plays the input with the same delay.

## The four bands

| Band | Range | Made by |
|---|---|---|
| 1 | below 81 Hz | low-pass, second order |
| 2 | between 1 and 3 | the input minus bands 1 and 3 |
| 3 | above 3.0 kHz | high-pass, second order |
| 4 | above 9.6 kHz | high-pass, second order |

Band 4 overlaps band 3, so the top gets both. That is why the lift is strongest there.

## Inside a compressor

```mermaid
flowchart LR
    I[Band] --> G[Gain cell] --> A[Amplifier and soft clipper] --> O[Out]
    O -.-> R[Rectifier] -.-> S1[First smoother: hold] -.-> S2[Second smoother] -. "gain" .-> G
```

The dotted path is the control path. It listens to the compressor's own output, so this is feedback compression. The soft clipper mainly catches the start of sudden loud sounds, before the gain has
come down.

The distortion of the gain cells is modelled too: a third harmonic. In the recordings it lies 56 dB or more below the signal at 500 Hz and 5 kHz, and 76 dB or more on loud signals.

The filters and resistor ratios come from published schematics, the rest is fitted to recordings: see [Circuit](../CIRCUIT.md) and [Architecture](../ARCHITECTURE.md) for every value and its source.
