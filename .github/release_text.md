**New:** changes of the controls are exact. In CLAP, automation is heard at its own sample; before, a change could come up to one block early. Switching to Mono, changing Model twice in a row and switching off Auto Gain no longer depend on the host's block size. Damaged saved settings are refused and reported to the host (CLAP). The sound of settled controls and the settings are those of 0.0.4.

**Checked:** Full was compared once with 24 hardware recordings that had never been opened, after the limits had been published. All limits were met; the level error is 0.14 dB (Vintage) and 0.15 dB (Modern) RMS.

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
