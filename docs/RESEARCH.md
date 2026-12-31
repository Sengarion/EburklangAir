# Open questions

1. **Hold and recovery.** The hardware holds for 20 to 30 ms after a burst; the model starts to recover sooner. A smoother closer to the
   circuit's diodes and capacitors comes first.
2. **First milliseconds.** Peaks after a step are off by up to 1.9 dB. Clipper shape, attack, or the limiter on the summed bands, which isn't
   modelled.
3. **Loud signals at 18 kHz.** The model's gain is about 0.6 dB too high near -12 dBFS.
4. **Low end.** Near 50 Hz the model's phase is 20 to 30 degrees off. Coupling capacitors are the likely cause.
5. **What the fitted numbers mean.** Several can trade against each other (detector gain, steepness, start of the gain cell). They
   describe the behaviour, not the parts.
6. **The dip in the high-band configuration** ([Measurements](MEASUREMENTS.md)). Is it in modified hardware, and is it wanted? A
   recording of a modified card would settle the first.
7. **Two voicings?** Recovery differs, settled gain hardly does. One frame each isn't enough to call it a design difference.
8. **Distortion and intermodulation** haven't been measured.
9. **Oversampling.** Aliasing hasn't been measured, so neither the factor nor the latency is decided.
