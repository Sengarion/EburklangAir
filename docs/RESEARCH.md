# Open questions

1. **The dip in the main path: answered.** There is none. The detector also hears the band before its gain cell ([Circuit](CIRCUIT.md#the-detectors-second-input-s-found-on-2026-12-31)), which
   the model left out up to 0.0.5. Still open: why the fitted share is 17 and 25% below the one from the part values.
2. **The first 12 ms after a sudden rise: answered.** The control circuit's diodes conduct gradually; the model had them as switches up to 0.0.6 ([Circuit](CIRCUIT.md#the-diodes-conduct-gradually-built-in-on-2027-01-01)).
   The error is now half of 0.0.6's ([Fourth test](FOURTH_TEST.md)).
   Still open: **below 100 Hz** noise from -33 dBFS up comes out 0.1 to 0.3 dB too high, and the first peaks are up to 0.4 dB off.
   **The 362's recovery: answered.** Transistor Q409 limits how fast the second smoother discharges ([Circuit](CIRCUIT.md#the-transistor-that-limits-the-discharge-built-in-on-2027-01-01)); built in since 0.0.8.
   On the [fifth test](FIFTH_TEST.md) the error is 0.31 dB RMS, against 0.43 in 0.0.7 and 0.33 in 0.0.6.
   Still open there: the 362's R436 + R437 now act 0.64 times as large as drawn.
   **The highs after falls: partly answered.** The noise recordings come from two channels that recover differently, and the fit mixed them
   ([Measurements](MEASUREMENTS.md#the-noise-recordings-come-from-two-channels-found-on-2027-01-01)). That explains what came back too late in the 362. Still open on channel 1 alone: 0.1 to 0.6 dB too loud
   8 to 35 ms after falls in the 362, both signs in the 363. It depends on the level before the fall: after quiet passages both units
   hold 10 to 30% longer than the model. Bursts from -12 dBFS fit, sines and noise alike. No single number and no part that was tried explains it.
   Narrowed down since ([Trial](TRIAL_FALLS.md)): all sine bursts fall from -12 to -42 dBFS, so they only fix that one fall. For the others the error follows the control voltage at the moment of the fall, in the 363 also the level after it, and not how long the sound had lasted. Fitting falls of
   every size makes the 363's recovery 9 to 19% better and its steady sound worse; no version met the rule, so nothing was built in.
   **The channels differ by band:** up to 0.0.9 the model had one diode voltage for all bands, and the 363's second channel needed another one in the highs ([Measurements](MEASUREMENTS.md#why-the-363s-second-channel-is-worse-in-noise-2027-01-01)).
   The [sixth test](SIXTH_TEST.md) confirmed the 362's second channel and not the 363's. Since then a [voltage for each band](TRIAL_363_SECOND.md) has brought the 363's from 0.37 to 0.28 dB, confirmed by the [seventh test](SEVENTH_TEST.md). Above 5 kHz it gained nothing in noise.
   Looked at again ([Recovery mechanism](RECOVERY_MECHANISM.md)): gain cell and control path are wrong together. With a free gain curve the 363's control path moves towards the schematic, and about half of the
   recovery error goes, in recordings left out of the fit. Sine bursts get worse in its first channel, and no circuit for the curve is known yet, so nothing was built in.
   And once more ([Gain cell study](GAIN_CELL_STUDY.md)): in the 363 the first FET of each gain cell starts 0.34 to 0.43 V before the second. With that and the control path fitted along, 57 to 59% of the recovery error is gone in training
   recordings left out of the fit, and one model passes every limit in the second channel; the first misses one narrowly, the 362 doesn't pass. Not built in.
   What makes the difference is found since ([Gate network study](GATE_NETWORK_STUDY.md)): a divider in front of the second FET's gate. With that one number more, 58 to 62% of the recovery error is gone in the 363. Attack and third harmonic still miss their limits, so it isn't built in.
   Open: the rest of the destination's effect, the first millisecond of the attack, and the 362: its band 2 gets worse below 5 kHz, and with a control path of their own the attack does.
   Since then ([Charging study](CHARGING_362_STUDY.md)): the fits had traded away the attack below 5 kHz, where no limit looked; it has to be in the fit. In the 362 the two FETs help in bands 3 and 4 (37% of the recovery error, every other limit met) and make band 2 worse. Its high bands want a smaller charging resistance than drawn, for recovery and steady level, not for the attack, so it may make up for something else. With the divider the 363 agrees with the drawn value.
3. **What pulls the first smoother below rest** ([Circuit](CIRCUIT.md)), and why the 363 charges it twice as fast as the 362's parts would. What delays the bands is answered: C403 and C530.
4. **What the fitted numbers mean.** Detector gain, starting voltage and steepness can still trade against each other, so the voltages are
   plausible but not measured.
5. **Second harmonic.** The hardware has some, different in each channel. The model has none and stays that way: no cause that was tried explains it
   ([Measurements](MEASUREMENTS.md#second-harmonic-what-was-tried)). Recordings of more frequencies and levels would be needed. Tried since, outside the plugin: C406 goes to the emitter of Q406 and not to
   ground. With the size calculated from the parts that makes a second harmonic of the right order, 8 dB off at 5 kHz and 12 to 13 dB at 500 Hz ([Gate network study](GATE_NETWORK_STUDY.md#coupling-units-delay)). A part has another source.
6. **Why the two FETs of a gain cell distort differently.** The recordings need it ([Measurements](MEASUREMENTS.md#where-the-third-harmonic-comes-from)); the audio that reaches the
   gates through C406 may be the reason. At 5 kHz and -42 to -36 dBFS the third harmonic is 6 to 8 dB too high.
7. **Intermodulation.** There are no recordings of two tones through the hardware, so the model's can't be checked.
8. **The dip in the high-band configuration** ([Measurements](MEASUREMENTS.md)). Is it in modified hardware, and is it wanted? A
   recording of a modified card would settle the first.
9. **Two voicings?** The units differ mainly in the second smoother and in distortion. One frame each isn't enough to call it a design difference.
10. **How Air, Air Smooth, Presence and Silk sound.** All four were judged by calculation only. Does the dip matter on vocals, and does Air Smooth lift too much between 1 and
    5 kHz? Half the fill would leave a dip of 0.1 to 0.3 dB and lift less there.
