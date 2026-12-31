# Levels

## Amount

How much of the band signals is added, from 0 to 100%. It doesn't change how the compressors work, so it works like a mix control that acts inside the model, with no delay between the dry and
the processed sound. At 0% the sound passes unprocessed, apart from the slight roll-off of the hardware's input at the very top and bottom.

## Calibration

The compressors react to absolute level, so it matters how loud your track is. Calibration sets the level at which they work and is taken out again afterwards: it doesn't make the
output louder by itself.

![Lift at 5 kHz over input level for three settings of Calibration](images/calibration.png)

Mode Full, Vintage, 5 kHz sines. Turning Calibration by 12 dB moves the curve by exactly 12 dB.

- **Up:** the compressors hear a louder signal and hold back more, so less is added.
- **Down:** less compression, more lift, up to a steady boost.
- **At 0 dB** the hardware's +4 dBu is -12 dBFS RMS, as in the recordings the model was fitted to. If your +4 dBu is -18 dBFS, set +6 dB.

## Output

Gain at the very end, from -24 to +24 dB. Bypass ignores it.

## Auto Gain

Keeps the output as loud as the input, so that you judge the sound and not the loudness. It weighs frequencies as the loudness standard ITU-R BS.1770 does.

- It listens for a second or two after every change, holds below -70 dB, and corrects by at most 24 dB.
- It looks at both channels together, so the balance stays.
- Output comes after it.
- It depends on what was played before, so two renders can differ. **Switch it off for the final render.**
- It pauses while Difference is on.

How much louder the plugin would be without it, with pink noise at 100%:

| Input, dBFS RMS | Full | Air | Air Smooth | Presence | Silk |
|---|---|---|---|---|---|
| -40 | 11.3 dB | 10.9 dB | 13.2 dB | 9.9 dB | 7.6 dB |
| -20 | 2.9 dB | 2.3 dB | 3.7 dB | 2.1 dB | 1.6 dB |

## Clipping

The plugin works in floating point and has no limiter, and lifting raises peaks. Leave some headroom or turn Output down.
