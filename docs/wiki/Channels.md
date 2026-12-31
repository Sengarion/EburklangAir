# Channels

| Setting | What happens | Use it for |
|---|---|---|
| **Stereo** (default) | in each band the quieter channel's compressor follows the louder one's | stereo tracks whose balance should stay |
| **Dual Mono** | each channel alone, as two units of the hardware | two separate sounds on one track, or the hardware's behaviour |
| **Mono** | the middle of both, on both outputs | mono recordings on a stereo track |
| **Mid/Side** | middle and sides are processed separately, each with its own amount | more or less air on the sides |

A mono track needs none of these.

## Why Stereo is linked

Alone, the quieter channel gets more lift and the image narrows. For 5 kHz sines of which one is 12 dB quieter, 8.3 dB of difference is left with Dual Mono in Full, and all 12 dB
with Stereo.

## Mid/Side

**Amount** sets the middle and **Side Amount** the sides. The sides are usually quieter, so at equal amounts they get more lift and the highs get wider. An example: 8 kHz sines in Air, the
middle at -20 dBFS peak, the sides 12 dB lower:

| Side Amount | Middle | Sides |
|---|---|---|
| 100% | +3.1 dB | +8.4 dB |
| 50% | +3.1 dB | +4.8 dB |
| 25% | +3.1 dB | +2.5 dB |
| 0% | +3.1 dB | -0.2 dB |

- Amount at 0 with Side Amount at 100% puts air on the sides only.
- More lift on the sides is lost when the mix is played in mono. Check it there.
- Side Amount is dimmed in the other settings, because it does nothing there.
