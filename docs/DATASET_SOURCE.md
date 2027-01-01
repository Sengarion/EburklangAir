# Recordings

[Dolby A Dataset](https://huggingface.co/datasets/bthomp23/Dolby_A_Dataset) by Thompson, Chitsakul and Heilemann, CC BY 4.0
(checked on the dataset card, 2026-12-30). Revision `46d650e85e9c07268791dd55794e53b2d17fc62e`.

| Used here | Files | For |
|---|---|---|
| Reference tones | 4 | level |
| Analysis probes: input, both units' two channels, converters only | 126 | measuring, fitting; 10 ms bursts and channel 2 held out |
| Training probes, training split, 12 inputs | 24 | fitting (4 for the 362, 8 for the 363) |
| Training probes, validation split, 4 inputs | 8 | choosing between models |
| Training probes, test split, 6 inputs | 12 | the one-time [final test](FINAL_TEST.md), 2026-12-31 |
| Training probes, test split, 24 more inputs | 48 | the one-time [second test](SECOND_TEST.md), 2026-12-31 |
| Training probes, test split, 24 more inputs | 48 | the one-time [third test](THIRD_TEST.md), for 0.0.6 |
| Training probes, test split, 24 more inputs | 48 | the one-time [fourth test](FOURTH_TEST.md), for 0.0.7 |
| Training probes, test split, 24 more inputs | 48 | the one-time [fifth test](FIFTH_TEST.md), for 0.0.8 |
| Training probes, test split, 36 more inputs | 72 | the one-time [sixth test](SIXTH_TEST.md), for the second channel of 0.0.9 |
| Training probes, test split, 24 more inputs | 48 | the one-time [seventh test](SEVENTH_TEST.md), for 0.1.0 |

The combined subset gives each input to one unit only. Its recordings don't say which channel was used.

- **No music is downloaded**: it comes from MoisesDB, which has terms of its own.
- The probes run from -60 to -12 dBFS. The authors exclude overload and deliberate saturation, so nothing here says how the units behave
  when driven hard.
- One frame of each model was recorded. Nobody recorded modified hardware.

```bash
.venv/bin/python tools/dataset/fetch.py metadata
```
```bash
.venv/bin/python tools/dataset/fetch.py calibration
```
```bash
.venv/bin/python tools/dataset/fetch.py analysis
```
```bash
.venv/bin/python tools/dataset/fetch.py training train 12
```

Then `training validation 4` and `training test 6`. `tools/dataset/manifest.json` holds the checksums.
