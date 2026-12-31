# Modes

![Lift over frequency in the five modes, at three input levels](images/modes.png)

Calculated with steady sines through the plugin's engine: Vintage, Amount 100%, Calibration 0 dB. Music has many tones at once, so the lift differs there.

| Mode | Bands | In short |
|---|---|---|
| **Full** | all four | the hardware as it is. Lifts everything, the top most |
| **Air** | 3 and 4 | only the high bands, with the dip that the circuit gives near 1.3 kHz |
| **Air Smooth** | 3 and 4 | Air without the dip; also lifts more from 1 to 8 kHz |
| **Presence** | 3 | from about 3 kHz up |
| **Silk** | 4 | from about 9.6 kHz up |

## Where the dip comes from

A filter doesn't only change the level of a tone but also shifts it in time. Just below band 3's corner that shift is so large that adding the band partly cancels the main sound. In
Full, band 2 fills the gap. Without it a dip of up to 4 dB remains. It ends near 2 kHz for quiet and near 3 kHz for loud sounds.

Air Smooth, Presence and Silk add a little more of the filter's own signal, just enough that nothing is ever cancelled.

## What is certain

- **Full** is fitted to recordings of real units ([Accuracy](Accuracy-and-Limits.md)).
- **Air** is a prediction. Some engineers are said to have modified the hardware that way, but nobody recorded a modified unit for this project.
- **Air Smooth, Presence and Silk** are inventions of this plugin.

The compressors run the same in every mode, so switching doesn't click and Presence and Silk together add exactly what Air Smooth adds.
