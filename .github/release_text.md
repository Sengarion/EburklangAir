**New: Vintage recovers from loud sounds more like the hardware.** A capacitor in the original circuit holds the lift down after a loud sound, and it empties into a transistor that can only take a small current. The model had let it empty freely. That is fixed, and Vintage's values were fitted again. For about a tenth of a second after a clear drop in level, the lift from 170 Hz to 2 kHz now comes back a little faster: usually 0.2 to 0.3 dB louder than in 0.0.7, now and then about 1 dB. Existing projects with Vintage can sound slightly different. Modern is unchanged. Controls, settings and saved projects stay the same.

**Checked:** Full was compared once with 24 hardware recordings that had never been opened. The limits were fixed before the recordings were downloaded, and all of them were met; the level error is 0.11 dB (Vintage) and 0.12 dB (Modern) RMS.
- **Vintage** after a drop in level: 0.31 dB off on average (RMS), against 0.43 dB in 0.0.7 on the same recordings. In level it is closer too, 0.11 instead of 0.14 dB.
- Still off in both models: the highs come out 0.3 to 0.7 dB too loud for a moment after some drops in level.

Eburklang Air is a free, open-source high-frequency enhancer (VST3 and CLAP), modelled on a classic four-band noise reduction encoder that engineers used without its decoder to add air to vocals.

**This is an early version.** It passes its tests and two plugin validators, but listening tests haven't been done yet and nobody has used it in real projects. Its sound and the ranges of its controls can still change between versions. The Windows and Linux versions have only been built and tested automatically. Please report how it goes under Issues.

**What it does**
- **Five modes:** Full is the whole encoder, as the hardware. Air uses only the two high bands. Air Smooth, Presence and Silk are not in any hardware.
- **Two models:** Vintage and Modern, each fitted to recordings of one unit.
- **Stereo, Dual Mono, Mono or Mid/Side**, with an amount of its own for the sides.
- **Auto Gain** to compare settings at the same loudness, and **Difference** to hear only what the plugin adds.

**Known limits:** only Full was compared with recordings of the hardware; Air is calculated from that model. More in [Accuracy and limits](https://github.com/Sengarion/EburklangAir/wiki/Accuracy-and-Limits). New here? Start with the [Quick start](https://github.com/Sengarion/EburklangAir/wiki/Quick-Start).

**Install:** download the file for your system below, unpack it, and follow `INSTALL.txt`.

| System | File |
|---|---|
| Mac (Apple Silicon or Intel), macOS 15 or later | `EburklangAir-VERSION-macOS-universal.zip` |
| Windows 10 or later, 64-bit | `EburklangAir-VERSION-Windows-x64.zip` |
| Linux, x86-64 with glibc 2.35 or later (such as Ubuntu 22.04) | `EburklangAir-VERSION-Linux-x86_64.tar.gz` |

**If macOS blocks it:** the plugins aren't notarized by Apple. Open System Settings > Privacy & Security, click Open Anyway next to Eburklang Air, and scan for plugins again in your host.
