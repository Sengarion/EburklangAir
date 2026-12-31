Eburklang Air is a free, open-source plugin (VST3 and CLAP) that adds high frequencies depending on how loud they already are: quiet detail is lifted a lot, loud
sounds hardly at all. It is modelled on the encoder of a classic four-band noise reduction unit, which engineers used without its decoder to add air to vocals.

![The panel in Air mode](../figures/panel.jpg)

## The idea in one minute

- **Your sound passes through uncompressed.** Up to four frequency bands are compressed in parallel and added to it.
- **Quiet sounds** leave the compressors at full strength, so at full Amount the highs come out 12 to 18 dB louder. **Loud sounds** are held down, so only a few dB or less are added.
- **Five modes** choose the bands. Full is the hardware. The others use only the high bands and are not in any hardware.
- **The window** shows what is being added right now.

## Pages

**Use**
1. [Quick start](Quick-Start.md): install, first settings, what to listen for
2. [The panel](The-Panel.md): the window, mouse and keyboard
3. [Modes](Modes.md): what each one adds
4. [Levels](Levels.md): Amount, Calibration, Output and Auto Gain
5. [Channels](Channels.md): Stereo, Dual Mono, Mono and Mid/Side

**How it works**

6. [Signal flow](Signal-Flow.md): from input to output
7. [Timing, Vintage and Modern](Timing-and-Models.md): how fast it reacts, and how the two models differ
8. [Oversampling and latency](Oversampling-and-Latency.md)

**Reference**

9. [Parameters](Parameters.md): every control, its range and default
10. [Accuracy and limits](Accuracy-and-Limits.md): what was measured, what is calculated, what is still off
11. [Problems and answers](Problems-and-Answers.md)

## The name

*Ebur* comes from the Eburones, the ancient people of the region around Tongeren in Belgium, where the developer has his roots. *Klang* is German for
sound: he now lives near Mount Rigi, in German-speaking Switzerland. **Belgian roots. Swiss precision.**

These pages describe version 0.0.3, an early version. Its sound and the ranges of its controls can still change.
