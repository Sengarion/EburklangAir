# Open questions

1. **The dip in the main path: answered.** There is none. The detector also hears the band before its gain cell ([Circuit](CIRCUIT.md#the-detectors-second-input-s-found-on-2026-12-31)), which
   the model left out up to 0.0.5. Still open: why the fitted share is 17 and 25% below the one from the part values.
2. **The first 12 ms after a sudden rise: answered.** The control circuit's diodes conduct gradually; the model had them as switches up to 0.0.6 ([Circuit](CIRCUIT.md#the-diodes-conduct-gradually-built-in-on-2027-01-01)).
   The error is now half of 0.0.6's ([Fourth test](FOURTH_TEST.md)).
   Still open: **below 100 Hz** noise from -33 dBFS up comes out 0.1 to 0.3 dB too high, and the first peaks are up to 0.4 dB off.
   **The 362's recovery: cause found, fix not released.** Transistor Q409 limits how fast the second smoother discharges ([Circuit](CIRCUIT.md#the-transistor-that-limits-the-discharge-built-in-on-2027-01-01-not-released-yet)). In 0.0.7 recovery is
   0.45 dB RMS off on the fourth test; on the validation recordings the fix takes it from 0.35 to 0.26 dB ([Measurements](MEASUREMENTS.md#not-released-yet-the-362s-recovery-version-008-2027-01-01)). It needs a test on unopened recordings.
   Still open there: 5 to 18 kHz is 0.3 to 0.7 dB too loud 12 to 30 ms after falls from about -32 dBFS, in both units; and the 362's R436 + R437 now act 0.64 times as large as drawn.
3. **What pulls the first smoother below rest** ([Circuit](CIRCUIT.md)), and why the 363 charges it twice as fast as the 362's parts would. What delays the bands is answered: C403 and C530.
4. **What the fitted numbers mean.** Detector gain, starting voltage and steepness can still trade against each other, so the voltages are
   plausible but not measured.
5. **Second harmonic.** The hardware has some, different in each channel. The model has none and stays that way: no cause that was tried explains it
   ([Measurements](MEASUREMENTS.md#second-harmonic-what-was-tried)). Recordings of more frequencies and levels would be needed. Not tried yet: C406 goes to the emitter of Q406 and not to
   ground, which puts about 5% of the band's sound on the gates.
6. **Why the two FETs of a gain cell distort differently.** The recordings need it ([Measurements](MEASUREMENTS.md#where-the-third-harmonic-comes-from)); the audio that reaches the
   gates through C406 may be the reason. At 5 kHz and -42 to -36 dBFS the third harmonic is 6 to 8 dB too high.
7. **Intermodulation.** There are no recordings of two tones through the hardware, so the model's can't be checked.
8. **The dip in the high-band configuration** ([Measurements](MEASUREMENTS.md)). Is it in modified hardware, and is it wanted? A
   recording of a modified card would settle the first.
9. **Two voicings?** The units differ mainly in the second smoother and in distortion. One frame each isn't enough to call it a design difference.
10. **How Air, Air Smooth, Presence and Silk sound.** All four were judged by calculation only. Does the dip matter on vocals, and does Air Smooth lift too much between 1 and
    5 kHz? Half the fill would leave a dip of 0.1 to 0.3 dB and lift less there.
