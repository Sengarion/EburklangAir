# Open questions

1. **Loud noise above 10 kHz.** The model is 0.1 to 0.3 dB too high near -18 dBFS, most from 12 to 15 kHz, and about right at 18 kHz. Sines at that level fit, and
   quiet noise is within 0.1 dB. Three changes were tried and none removes it ([Measurements](MEASUREMENTS.md#loud-highs-what-was-tried)). Why do the bands arrive earlier in loud noise?
2. **Below 100 Hz** loud noise comes out 0.2 to 0.5 dB too high, and the first 40 Hz peak after a step up is 0.3 dB too low in the 362.
3. **What delays the bands** besides C403, what pulls the first smoother below rest, and whether band 1's
   discharge resistor is 560k as read ([Circuit](CIRCUIT.md)).
4. **What the fitted numbers mean.** Detector gain, starting voltage, steepness and the scale of R435 can still trade against each other, so the voltages are
   plausible but not measured.
5. **Second harmonic.** The hardware has some, different in each channel. The model has none. Is it worth adding as a variation between channels?
6. **Why the two FETs of a gain cell distort differently.** The recordings need it ([Measurements](MEASUREMENTS.md#where-the-third-harmonic-comes-from)); the audio that reaches the
   gates through C406 may be the reason. At 500 Hz and -42 dBFS the third harmonic is still about 6 dB too low.
7. **Intermodulation.** There are no recordings of two tones through the hardware, so the model's can't be checked.
8. **The dip in the high-band configuration** ([Measurements](MEASUREMENTS.md)). Is it in modified hardware, and is it wanted? A
   recording of a modified card would settle the first.
9. **Two voicings?** The units differ mainly in the second smoother and in distortion. One frame each isn't enough to call it a design difference.
10. **How Air, Air Smooth, Presence and Silk sound.** All four were judged by calculation only. Does the dip matter on vocals, and does Air Smooth lift too much between 1 and
    5 kHz? Half the fill would leave a dip of 0.1 to 0.3 dB and lift less there.
