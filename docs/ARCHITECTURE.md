# Architecture

```
Source/dsp/Encoder.h          the model: header-only C++20, no framework, no allocation
Source/dsp/FittedConstants.h  GENERATED from tools/fit/params
Tests/dsp/                    Catch2 tests
tools/dataset/                download script and checksums
tools/measurement/            calibration, settled gain, attack and recovery
tools/fit/                    fitting; runs the C++ model through capi.cpp
tools/validation/             scores and figures
../LustreAir-data/            recordings and results, outside the source tree (or set LUSTRE_AIR_DATA)
```

## Model

With input x, band signals b₁…b₄ ([Circuit](CIRCUIT.md)) and main gain M:

    y = M (x + Σ uₙ cₙ),    cₙ = clip(wₙ A(v₂) bₙ)
    A(v) = (1 + 0.248 q) / ((1 + q)(1 + 3.53 q)),    q = k · softplus(v − v₀)
    e = max(0, sₙ |cₙ| − 1)
    v₁ rises towards e, else falls towards 0;    v₂ follows v₁, faster for large differences

- uₙ is 1 in the hardware. The Air configuration sets u₁ = u₂ = 0. All else stays the same.
- Fitted per unit, 21 numbers: M, wₙ, sₙ, k, v₀, clip level, times and thresholds of the smoothers. Filters aren't fitted.

## Rules

- Every smoothing step moves part of the way to its target, so it can't overshoot at any rate.
- Silence in gives exact silence out.
- No `-ffast-math`.
- Rectifier and clipper make new frequencies, so run it oversampled. Scores use 4x. The plugin's factor isn't decided.
