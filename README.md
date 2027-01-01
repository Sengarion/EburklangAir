# Eburklang Air

A free, open-source dynamic high-frequency enhancement processor in C++20, modelled on a classic four-band
noise reduction encoder that engineers used without its decoder to add air to vocals.

![The plugin's panel in Air mode, with the curve of the current lift in the window](docs/figures/panel.jpg)

**[Download](https://github.com/Sengarion/EburklangAir/releases)** for macOS, Windows and Linux (VST3 and CLAP).

**This is an early version.** It passes its tests and two plugin validators, but listening tests haven't been done yet and nobody has used it in
real projects. Its sound and the ranges of its controls can still change between versions. Reports are welcome under Issues.

| Control | What it does |
|---|---|
| Mode | Full: all four bands, as the hardware. Air: only the two high bands. Nobody recorded hardware modified that way, so Air is a prediction. Air Smooth: Air without its dip near 1.3 kHz, which also lifts more from 1 to 8 kHz. Presence: only the band from 3 kHz up. Silk: only the band from 9.6 kHz up. The last three are not in any hardware |
| Model | Vintage or Modern: fitted to one unit of each of two generations. They differ little |
| Amount | how much of the band signals is added. At 0% the sound passes unprocessed, apart from a slight roll-off at the very top and bottom |
| Calibration | level at which the compressors work, without changing the output level. Up: less lift. At 0 dB, +4 dBu is -12 dBFS RMS; for -18 dBFS set +6 |
| Channels | Stereo: in each band the quieter channel's compressors follow the louder one's, so the balance stays. Dual Mono: each channel alone, as the hardware. Mono: the middle of both on both outputs. Mid/Side: middle and sides each alone. A mono track needs none of these |
| Side Amount | only in Mid/Side: the amount for the sides. Amount then sets the middle |
| Auto Gain | keeps the output as loud as the input (weighted as in ITU-R BS.1770), to compare settings fairly. It listens for a second or two, so switch it off for the final render |
| Output | level at the end |
| Difference | only what the plugin adds, to hear what it does. Switch it off again for the render. Auto Gain pauses meanwhile |
| Bypass | On: the input, equally delayed |

As in the hardware, the second channel differs a little from the first (about 0.05 dB in Stereo). In Mono both outputs are equal. The first channel's numbers passed a [test on unopened recordings](docs/FIFTH_TEST.md);
the second channel's had [one of their own](docs/SIXTH_TEST.md), which confirmed Vintage's but not Modern's. Modern's was changed after that (0.1.0) and then confirmed in [another test](docs/SEVENTH_TEST.md).

The white line in the window is what the plugin adds right now at each frequency, calculated from the gains of the four bands. The dotted line is the most it
would add to very quiet sounds, so the gap shows how far each band is holding back. In Stereo and Dual Mono the line is the average of both channels; in
Mid/Side the sides have an orange line of their own.

- **Mouse:** drag a knob up or down, with Shift for small steps; double-click for the default. The red point in the window also sets Amount. The name above a knob shows its value while you
  point at it. Drag the bottom right corner to resize; the size is saved with the project.
- **Keyboard:** Tab moves between the controls, the arrow keys change them. The panel doesn't use the space bar, so the host can.

- **Structure and filters** from the original schematics: [Circuit](docs/CIRCUIT.md).
- **Gain and timing** fitted to recordings of two units: [Measurements](docs/MEASUREMENTS.md).
- **Not finished:** [open questions](docs/RESEARCH.md).

## Build and test

You need CMake 3.22 or later, Ninja and Clang. The first configure downloads JUCE, the CLAP wrapper and Catch2.
Every change to the code is built, tested, packed and validated on GitHub for macOS, Windows and Linux ([build.yml](.github/workflows/build.yml)); the
packages are under the run's Artifacts for 14 days, and those of a version under Releases. Only macOS has been tried in a host.

```bash
cmake -S . -B build -G Ninja
```
```bash
cmake --build build
```
```bash
ctest --test-dir build
```

The plugins end up in `build/Source/plugin/EburklangAir_artefacts`. `-DEBURKLANGAIR_INSTALL=ON` also copies them to `~/Library/Audio/Plug-Ins`;
`-DEBURKLANGAIR_BUILD_PLUGIN=OFF` builds only the model and its tests.

Measuring and fitting need Python 3.12 with NumPy, SciPy, SoundFile, PyArrow and Matplotlib: [Methods](docs/MEASUREMENT_METHODOLOGY.md).

## Documents

**[User guide](https://github.com/Sengarion/EburklangAir/wiki)**: quick start, controls, modes, how it works, limits.

[Code structure and model](docs/ARCHITECTURE.md), [circuit](docs/CIRCUIT.md), [recordings](docs/DATASET_SOURCE.md),
[methods](docs/MEASUREMENT_METHODOLOGY.md), [measurements](docs/MEASUREMENTS.md), [first](docs/FINAL_TEST.md), [second](docs/SECOND_TEST.md), [third](docs/THIRD_TEST.md), [fourth](docs/FOURTH_TEST.md), [fifth](docs/FIFTH_TEST.md), [sixth](docs/SIXTH_TEST.md) and [seventh final test](docs/SEVENTH_TEST.md), [the 363's second channel](docs/TRIAL_363_SECOND.md), [listening plan](docs/LISTENING.md), [open questions](docs/RESEARCH.md).

## The name

*Ebur* comes from the Eburones, the ancient people of the region around Tongeren in Belgium, where the developer has his roots. *Klang* is German for
sound: he now lives near Mount Rigi, in German-speaking Switzerland. **Belgian roots. Swiss precision.**

## Licence

[AGPLv3](LICENSE.md). [Credits](CREDITS.md). Dolby is a trademark of Dolby Laboratories, which has no part in this project and hasn't
endorsed it.
