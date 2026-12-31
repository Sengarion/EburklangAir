# Lustre Air

Working title. A free, open-source dynamic high-frequency enhancement processor in C++20, modelled on a classic four-band
noise reduction encoder that engineers used without its decoder to add air to vocals.

**There is no plugin yet.** This is a first offline model with its tests, measuring and fitting tools. A VST3 and CLAP plugin is planned.

- **Structure and filters** from the original schematics: [Circuit](docs/CIRCUIT.md).
- **Gain and timing** fitted to recordings of two units: [Measurements](docs/MEASUREMENTS.md).
- **Not finished:** [open questions](docs/RESEARCH.md).

## Build and test

You need CMake 3.22 or later, Ninja and Clang. The first configure downloads Catch2.

```bash
cmake -S . -B build -G Ninja
```
```bash
cmake --build build
```
```bash
ctest --test-dir build
```

Measuring and fitting need Python 3.12 with NumPy, SciPy, SoundFile, PyArrow and Matplotlib: [Methods](docs/MEASUREMENT_METHODOLOGY.md).

## Documents

[Code structure and model](docs/ARCHITECTURE.md), [circuit](docs/CIRCUIT.md), [recordings](docs/DATASET_SOURCE.md),
[methods](docs/MEASUREMENT_METHODOLOGY.md), [measurements](docs/MEASUREMENTS.md), [final test](docs/FINAL_TEST.md), [open questions](docs/RESEARCH.md).

## Licence

[AGPLv3](LICENSE.md). [Credits](CREDITS.md). Dolby is a trademark of Dolby Laboratories, which has no part in this project and hasn't
endorsed it.
