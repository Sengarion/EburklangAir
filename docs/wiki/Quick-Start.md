# Quick start

## Install

Download the file for your system from [Releases](https://github.com/Sengarion/EburklangAir/releases), unpack it, copy the plugin to the folder below and let your host scan
for new plugins. Or build it yourself, as the [README](../../README.md#build-and-test) says.

**If macOS blocks it:** the plugins aren't notarized by Apple. Open System Settings > Privacy & Security, click Open Anyway next to Eburklang Air, and scan again.

| | Needs | VST3 folder | CLAP folder |
|---|---|---|---|
| macOS | macOS 15 or later, Apple Silicon or Intel | `~/Library/Audio/Plug-Ins/VST3` | `~/Library/Audio/Plug-Ins/CLAP` |
| Windows | 64-bit Windows 10 or later | `C:\Program Files\Common Files\VST3` | `C:\Program Files\Common Files\CLAP` |
| Linux | x86-64, glibc 2.35 or later | `~/.vst3` | `~/.clap` |

Then let your host scan for new plugins. Only macOS has been tried in a host (REAPER).

## First steps

The plugin starts as the hardware works: Full at 100%. That lifts everything, including the lows, by 10 dB or more in quiet passages. For air on a vocal:

1. **Choose the mode Air or Air Smooth.** They leave the lows alone. [Modes](Modes.md) shows how they differ.
2. **Turn Amount down to 0, then up slowly** until you like it.
3. **Watch the window.** The white line should move with the voice. If it stays close to the dotted line, the compressors hardly work: turn Calibration up. If it stays
   near 0 dB, turn Calibration down. [Levels](Levels.md) explains why.
4. **Compare fairly.** Louder usually sounds better. Auto Gain keeps the output as loud as the input, so Bypass then compares the sound and not the level.
5. **Press Difference** to hear only what is added. Hiss, breaths and sharp S sounds are easy to spot there. Switch it off again.

Before the final render, switch Auto Gain and Difference off and set the level with Output.

## Good to know

- Quiet noise is lifted as much as quiet detail. Clean up hiss before this plugin, not after it.
- These steps follow from how the plugin works. The modes haven't been compared by ear yet, so there are no recommended settings per instrument.
