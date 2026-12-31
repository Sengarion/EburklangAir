# Accuracy and limits

## Where things come from

| | |
|---|---|
| Structure, filters, resistor ratios | published schematics |
| Gain, timing, third harmonic, roll-offs | fitted to recordings of one unit of each generation, from a [published dataset](../DATASET_SOURCE.md) |
| Air | calculated from the fitted model |
| Air Smooth, Presence, Silk, Stereo, Mid/Side, Auto Gain, Difference | designed for this plugin |

No music was used, and nothing here describes how it sounds. Listening tests haven't been done yet.

## How close Full is

One [final test](../FINAL_TEST.md) was fixed in advance and run once, on six noise recordings that had never been opened. The model then in use, against the hardware:

| | Vintage | Modern |
|---|---|---|
| Level error in six frequency ranges, RMS | 0.14 dB | 0.14 dB |
| Waveform error, worst recording | -29.6 dB | -29.8 dB |

Two channels of the same hardware unit differ by about as much in level. The distortion below 1 kHz, the lowest octaves and the fit of the highs were improved after this test, so the numbers belong to the version before. On the
recordings used to choose between versions, the present one has slightly smaller level and waveform errors.

This says something about noise of changing level. It doesn't show how close the plugin is on music, with other units, or in the other modes.

## Known differences from the hardware

- Loud noise comes out 0.1 to 0.3 dB too high from 12 to 15 kHz, and 0.2 to 0.5 dB too high below 100 Hz.
- The first peak of a sudden 40 Hz tone is 0.3 dB too low in Vintage.
- The third harmonic at 500 Hz and 5 kHz is within about 4 dB from -36 to -14 dBFS. At 500 Hz and -42 dBFS it is 6 to 8 dB too low.
- There is no second harmonic. The hardware has some, different in every channel.
- Transformer distortion is left out, and no recordings exist to check two tones at once.

The [open questions](../RESEARCH.md) and all [measurements](../MEASUREMENTS.md) are in the project.
