# Oversampling and latency

The compressors and the clipper create new frequencies. At the host's own rate some of those would fold back as tones that don't belong to the music, so the model always runs at 176.4 kHz or
more. There is nothing to set.

| Host rate | Oversampling | Latency |
|---|---|---|
| 44.1 kHz | 4x | 72 samples, 1.6 ms |
| 48 kHz | 4x | 72 samples, 1.5 ms |
| 88.2 and 96 kHz | 2x | 64 samples, 0.7 ms |
| 176.4 and 192 kHz | none | none |

- The plugin reports its latency, so hosts line it up with other tracks. Bypass has the same delay.
- What folds back stays 93 dB or more below steady sines, and 59 dB or more below sudden 4 ms bursts, the hardest case ([Measurements](../MEASUREMENTS.md#model-aliasing)).
- The gain is the same at every rate from 44.1 to 192 kHz, within 0.07 dB.
- Two channels take about 0.7% of one core of an Apple M5 Max at 44.1 kHz, 0.95% with Auto Gain. The open panel comes on top, at about 2.5%.
