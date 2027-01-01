# Final test on unopened recordings

Method and limits were fixed on 2026-12-31, before the recordings were opened. The model and this page were committed first; the script refuses
to run otherwise, and refuses to run twice.

## What is tested

- The third model, fitted numbers in `tools/fit/params/`, 4x oversampling.
- The six noise recordings of the test split that were downloaded: two of the 362, four of the 363, 30 s each. They were never used for fitting or
  for choosing between versions, and share no input with the recordings that were.
- They are the same kind of signal as the fitting recordings: noise whose level jumps between -54 and -12 dBFS, or falls silent. So this tests
  new signals of a known kind. It says nothing about music, sines, overload, other units, or Air mode.

## Limits

| | Limit | Validation recordings, 362 / 363 |
|---|---|---|
| Level error, all recordings of a unit, dB RMS | at most 0.20 | 0.16 / 0.15 |
| Waveform error, every single recording, dB relative to the hardware | at most -27 | worst -28.5 / -29.6 |
| Phase between loud and quiet passages, degrees RMS | at most 1.5 | 0.8 / 0.7 |
| Each unit's own model beats the other unit's model in level | yes | 0.33 / 0.34 for the other |

The limits (assumed, not measured) leave a little room above the validation scores, which are slightly flattering because versions were chosen on them.
Level is compared in six frequency ranges and frames of 12 ms (93 ms below 170 Hz), from 2 s to 29 s.

Whatever comes out is reported. The model isn't tuned on these recordings afterwards; if it changes later, a new check needs other recordings.

```bash
.venv/bin/python tools/validation/final_test.py test
```

## Result, 2026-12-31: all limits met

| | Limit | 362 | 363 |
|---|---|---|---|
| Level error, dB RMS | at most 0.20 | **0.14** | **0.14** |
| Waveform error, worst recording, dB | at most -27 | **-29.6** | **-29.8** |
| Phase, degrees RMS | at most 1.5 | **0.6** | **0.7** |
| Level error with the other unit's model, dB RMS | larger | 0.31 | 0.34 |

Half of all level values are within 0.06 dB, 95% within 0.26 dB.

| Recording | Unit | Level error, dB | without a model | Phase, degrees | Waveform error, dB | without a model |
|---|---|---|---|---|---|---|
| 00000 | 362 | 0.13 | 6.2 | 0.6 | -29.7 | -14.6 |
| 00018 | 362 | 0.14 | 7.2 | 0.6 | -29.6 | -11.9 |
| 00006 | 363 | 0.13 | 6.8 | 0.6 | -30.5 | -12.9 |
| 00048 | 363 | 0.12 | 7.1 | 0.6 | -30.6 | -14.1 |
| 00058 | 363 | 0.14 | 8.4 | 0.7 | -30.5 | -14.3 |
| 00067 | 363 | 0.15 | 7.4 | 0.7 | -29.8 | -14.9 |

- No sign of overfitting: the scores are slightly better than on the validation recordings. With two to four recordings per unit that difference
  means nothing.
- From 10 to 18 kHz the model is 0.05 to 0.15 dB too loud on average in all six recordings, as on the validation recordings. Known, still open.
- Not covered here, and still open: recovery on channel 2, the first peak at 40 Hz and the third harmonic at 500 Hz (both improved after this test), the second harmonic
  ([Measurements](MEASUREMENTS.md)).
- The dataset's test split holds 300 more noise recordings that were never downloaded. A changed model can be checked on some of those.

All numbers: [final_test.json](final_test.json).

**Where to find what was tested.** The commit named there, 07ff096 (`07ff096d8dfd10f9a200b9725ef9d274edac5187`), is in the working repository, which isn't public. The same files are public in
`c21f1be0b828da8c1bb303268073497be5955573`: model, fitting, measuring, dataset and test scripts and both parameter files are identical, compared by Git's checksums on 2026-12-31. Model and
parameters are also those of `ea7d0904aff1ffa806a3345d2a48b944b5e37c93`, before the test script was added.
Full SHA-256 of the parameters: 362 `187af81ba4eed1ecb3809cb4c3217edcf7e81071d2f3e5e63782066de2a1de03`, 363 `a18aa5f77174a337cb2dab78faf116077457541f0acc8b7dbb149174a66e9bf6`.

The model has changed four times since. Later tests used other recordings: the [second](SECOND_TEST.md) for 0.0.5, the [third](THIRD_TEST.md) for 0.0.6, the [fourth](FOURTH_TEST.md) for 0.0.7, the [fifth](FIFTH_TEST.md) for 0.0.8. The second channel, new in 0.0.9, has the [sixth](SIXTH_TEST.md) and, for 0.1.0, the [seventh](SEVENTH_TEST.md).
