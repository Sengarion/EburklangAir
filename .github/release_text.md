**New: the two channels are no longer exact copies.** The hardware's two channels differ a little, and now the plugin's do too. The second channel (the right one, or the sides in Mid/Side) is modelled on the second channel of the same hardware unit, not on random values. In Stereo that makes about 0.05 dB, and the balance stays. In Dual Mono and Mid/Side it is up to 0.1 dB in steady sounds, and for a few milliseconds after a sudden drop in level up to 1.5 dB in Vintage and 0.7 dB in Modern. Existing projects in Stereo, Dual Mono or Mid/Side can sound very slightly different. Mono tracks and Mono mode sound exactly as in 0.0.8. Controls, settings and saved projects stay the same.

**Checked:** there was no new final test for this version. The first channel is the model of 0.0.8, which met all limits in its test on 24 hardware recordings that had never been opened. The second channel was checked on noise recordings that weren't used to fit it: Vintage's is clearly closer to the hardware's second channel than before, Modern's about the same (slightly further off).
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
