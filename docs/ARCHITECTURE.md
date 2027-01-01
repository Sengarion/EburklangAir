# Architecture

```
Source/dsp/Encoder.h          the model: header-only C++20, no framework, no allocation
Source/dsp/Oversampler.h      2x and 4x, linear phase
Source/dsp/FittedConstants.h  GENERATED from tools/fit/params
Source/dsp/AutoGain.h         loudness weighting and automatic gain
Source/dsp/Engine.h           all the plugin does to the sound, without a plugin framework
Source/plugin/                VST3 and CLAP shell: Processor (parameters, saved state) and Editor (the panel)
Tests/dsp/, Tests/plugin/     Catch2 tests; the first without JUCE
Tests/clap/                   a small CLAP host around the finished plugin
Tests/reference/              released versions of the sound code, to compare with
tools/dataset/                download script and checksums
tools/measurement/            calibration, settled gain, attack and recovery
tools/fit/                    fitting; runs the C++ model through capi.cpp. parameters.py: names, order and ranges of the fitted numbers
tools/release/                packing and validating, used by .github/workflows/build.yml
tools/validation/             scores, figures, distortion and aliasing
tools/research/               trials that are not in the plugin, as patches on a temporary copy
tools/listening/              blind listening tests
tools/bench/                  speed
../EburklangAir-data/            recordings and results, outside the source tree (or set EBURKLANGAIR_DATA)
```

## Model

With input x after the coupling high-pass and the input roll-off, band signals b₁…b₄ ([Circuit](CIRCUIT.md)) and main gain M:

    y = M (x + s(h(u₁c₁ + u₂c₂) + u₃c₃ + u₄c₄)),    h: high-pass near 6 Hz; bands 3 and 4 don't need it. s: C530, 44.4 kHz
    cₙ = clip(roll-off(wₙ A(v₂) bₙ))
    A(v): 10k into 3.3k + FET, then R408 into FET;    FET conductance = k · softplus(v₂ − v₀ₙ) ± a part for the signal across it
    v₁: charges towards sₙ |cₙ + eₙbₙ|, at most 5.6 or 3.4 V, through two diodes and R436 + R437, discharges through R435 to a little below rest
    v₂: follows v₁ through R440, and through diodes for large differences

- eₙ is what the detector hears of the band before its gain cell. One number per unit is fitted; the four follow from the summing resistors.
- uₙ is 1 in the hardware. The Air configuration sets u₁ = u₂ = 0. All else stays the same.
- Air Smooth, a creative extension, also adds Q times the band-pass of band 3's and band 4's filters, times the gain of that band's gain cell. The
  compressors don't hear it. For a filter N/D with N = s² + α(w₀/Q)s, α = Q² is the least that keeps |1 + c N/D| from falling below 1 for every gain c.
  Both bands need it: with band 3 held down, band 4 alone would take away near 5 kHz.
- Presence is band 3 with its fill, Silk band 4 with its fill. The compressors run the same in every mode, so the two add up to Air Smooth exactly; a
  test checks it.
- Diodes are exponential. A diode in series with a resistor needs Lambert's W function; the model uses a fraction that is within 0.6% of it, without calls to `exp` or `log`.
- Fitted per unit to levels and phase: M, wₙ, sₙ, v₀ₙ, k and the softness of the FETs' start, clip level, the scale of R436 + R437, voltages of both diode paths of the second smoother and the resistance of one, the rest
  the first smoother falls to, the discharge of band 1, input roll-off, e, and both coupling high-passes. That is 27 numbers, plus C403's roll-off for the 363 and Q409's idle voltage for the 362.
- Set separately: the FETs' signal term, from the third harmonic.
- The band filters and the capacitors aren't fitted.
- Both smoothers and the gates act one sample after another (6 us each), so that the processor can work on several samples at once.

## Rules

- Every smoothing step moves part of the way to its target, so it can't overshoot at any rate.
- Silence in gives exact silence out.
- No `-ffast-math`.

## Plugin

`Engine` runs input → oversampling → calibration gain → encoder → the same gain taken out → downsampling → output gain → bypass.

- **Level:** the main path's fitted gain (+0.09 dB in the 362, +0.15 dB in the 363) is taken out, so Amount 0 is 0 dB and both models agree. Otherwise
  Full at 100% is exactly the tested model; a test compares them.
- **Amount** scales u₁…u₄ and Mode sets u₁ = u₂ = 0 or adds the fill. The compressors keep working in all bands, so neither needs a separate dry path or clicks.
- **Calibration** acts at the oversampled rate, sample by sample, so it cancels while it moves.
- **Changing Model** runs both for 0.3 s: the new one settles unheard for 0.25 s and fades in over 0.05 s. Other controls take 20 ms.
- **Channels:** Dual Mono leaves both alone, as the hardware. Stereo moves the lower gate voltage of the two channels to the higher one, per band and
  sample. The capacitors keep their own voltages, so the louder channel works as if alone and equal channels don't change. Mono feeds (L + R) / 2 to both.
- **The second channel** (the right one, or the sides in Mid/Side) has some numbers of its own: the strength of the bands, the voltage of D408, how far below rest the first smoother aims, and Q409's limit in the
  362. In the 363 D408's voltage differs from band to band (`downBy`). Mono and a single channel use the first channel's numbers only. They are in `tools/fit/params/second.json` ([Measurements](MEASUREMENTS.md#the-second-channel-since-009)).
- **Mid/Side** turns L and R into (L + R) / 2 and (R - L) / 2 right before the encoder and back right after it, at the oversampled rate, so both use the same
  matrix also while it moves. Each has its own amount and its compressors work alone. The side is usually quieter, so it gets more lift.
  The rectifier reaches further on one half of the wave, so turning a loud sound upside down, or swapping left and right here, changes the result slightly (-55 dBFS at most for noise of -25 dBFS).
- **Auto gain** compares the weighted power of input and output over up to 1.5 s, both channels together, and moves its gain with 0.75 s once settled. After a change of
  setting it starts from the last 0.2 s. Below -70 dB it holds, within ±24 dB it corrects. It depends on what was played before, so two renders can differ.
- **Difference** leaves out the main path inside the model, so only what Amount adds comes out. With the same sound at Amount 0 it adds up to the whole; a test checks it.
- **For a display** the engine keeps each band's gain, smoothed over 10 ms, and `lift()` turns the four into the gain a tone would get at any frequency, from the analogue filters.
  For steady tones it is within 0.35 dB of what comes out, in every mode (tested from 60 Hz to 12 kHz). The clipper isn't in it. `quietLift()` gives the same for very quiet sounds.
- **The panel** draws everything itself on 1000 x 400 points and scales as a whole. After each block the audio side writes the eight smoothed gains and a block count to
  atomics, without locks; the window reads them about 30 times a second and eases towards the curve they give. Without new blocks for 0.25 s it moves to the curve for
  silence. Gains of two neighbouring blocks can mix for one picture. What doesn't change is kept as an image: a window picture at double size takes about 0.8 ms, near 2.5% of
  one core of an M5 Max (drawn in software, without the host's own work).
- **The lettering** is Barlow SemiBold, which is part of the plugin, so it is the same on every system. A test checks the font and the width of a line. Until 0.0.3 it was a font of the system.
- **Input** that isn't a number becomes silence, and is limited to 60 dB over full scale. Processing never allocates memory; a test counts.
- **After a restart** the controls jump to the settings that arrive before the first sound. Hosts clear the plugin when playback or a render starts and send the
  settings along with the first block; gliding to them would start every render with the old ones.
- **The block size doesn't matter:** everything that starts or ends does so at its own sample. Tests compare blocks of 1 to 2048 samples bit for bit, for every change of channel mode, interrupted
  changes, changes of model and auto gain. Until 0.0.4 the last step of a change to Mono began at the edge of a block (up to -39 dBFS of difference), as did a change of model that had to wait and the end of auto gain.
- **Steps in automation** land on the exact sample in CLAP; a test with a CLAP host of its own checks it on the finished plugin. Until 0.0.4 only steps at multiples of 16 samples did, others could come up to a
  block early. JUCE's VST3 layer applies them once per block, so up to one block early (10 ms at 512 samples).
- **With the host's sound device closed**, a change made from the host reaches the plugin only with the next audio. Saving before that keeps the old value. This comes
  from the VST3 and CLAP layers.
- **Damaged or foreign states** are refused as a whole and the settings stay as they were. In CLAP the host is told; the wrapper alone would report success, so the build changes that one place in a
  copy of it (`cmake/EburklangClapState.cmake`).

## Sample rate

The model runs at 176.4 kHz or more: 4x at 44.1 and 48 kHz, 2x at 88.2 and 96 kHz, 1x above.

- **Why:** rectifier and clipper make new frequencies ([aliasing](MEASUREMENTS.md)), and the filters keep their shape. At 88.2 kHz the gain at 18 kHz
  would be up to 0.4 dB off on loud signals. The model was fitted at 176.4 kHz.
- **Same at every rate:** 48, 88.2, 96, 176.4 and 192 kHz give the gain of 44.1 kHz within 0.07 dB, for all modes and both models, from 40 Hz to 18 kHz and -50 to -15 dBFS.
- **Why not 8x:** twice the work. Only short, 30 dB jumps above 10 kHz gain from it.
- **Filters:** half-band, linear phase, flat within 0.01 dB to 20 kHz, 90 dB rejection below 20 kHz.
- **Latency:** 72 samples at 44.1 and 48 kHz (1.6 and 1.5 ms), 64 samples at 88.2 and 96 kHz (0.7 ms), none above. The dry sound needs no separate path: the
  amount of each band is set inside the model.
