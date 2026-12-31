# Parameters

In the order in which a host lists them.

| Name | Values | Default | |
|---|---|---|---|
| Mode | Full, Air, Air Smooth, Presence, Silk | Full | [Modes](Modes.md) |
| Model | Vintage, Modern | Vintage | [Timing and models](Timing-and-Models.md) |
| Amount | 0 to 100% | 100% | [Levels](Levels.md) |
| Calibration | -24 to +24 dB | 0 dB | [Levels](Levels.md) |
| Channels | Stereo, Dual Mono, Mono, Mid/Side | Stereo | [Channels](Channels.md) |
| Side Amount | 0 to 100% | 100% | only in Mid/Side |
| Auto Gain | off, on | off | [Levels](Levels.md) |
| Output | -24 to +24 dB | 0 dB | |
| Difference | off, on | off | only what is added; pauses Auto Gain |
| Bypass | off, on | off | the input, equally delayed |

## Automation

- Everything can be automated. Changes take 20 ms, so they don't click. Model takes 0.3 s: the new one settles unheard, then fades in.
- Steps land on the exact sample in CLAP. In VST3 they can come up to one block early, for example 10 ms at 512 samples and 48 kHz.

Mono in and out, and stereo in and out are supported.
