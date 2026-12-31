# Open questions

1. **Loud and quiet ends.** At 18 kHz the model's gain is about 0.6 dB too low on quiet sines and 0.4 dB too high near -12 dBFS. The bend where
   compression starts is a little too soft at all frequencies.
2. **Recovery on the 362** at 500 Hz is a few milliseconds early.
3. **First peaks** after a step are off by up to 0.8 dB. Clipper shape, or the limiter on the summed bands, which isn't modelled.
4. **Low end.** Near 50 Hz the first model's phase was 20 to 30 degrees off; not measured again. Coupling capacitors are the likely cause.
5. **What the fitted numbers mean.** Detector gain, starting voltage and steepness can still trade against each other, so the voltages are plausible
   but not measured.
6. **The dip in the high-band configuration** ([Measurements](MEASUREMENTS.md)). Is it in modified hardware, and is it wanted? A
   recording of a modified card would settle the first.
7. **Two voicings?** The units differ mainly in one hold time. One frame each isn't enough to call it a design difference.
8. **Distortion and intermodulation** haven't been measured. C406's return to the output stage puts some audio on the gates and isn't modelled.
9. **Oversampling.** Aliasing hasn't been measured, so neither the factor nor the latency is decided.
