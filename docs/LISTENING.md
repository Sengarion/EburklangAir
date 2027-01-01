# Listening tests

**Tools ready, no session yet.** The measurements say how close Full is to the hardware on noise. Only listening can say which mode is useful, and whether anything is unpleasant.

## Material

Own recordings or ones whose licence allows it, never music from the measurement dataset. 10 to 20 s each, 48 kHz or the original rate, peaks near -6 dBFS:
a low and a high voice, a breathy one, one with sharp S sounds, acoustic guitar, piano, cymbals or overheads, synthesizer, a reverb return, a full mix, and something with audible hiss.

## How

`tools/listening/listening.py` does steps 1 to 3 with the plugin's own engine, and the evaluation.

1. Put the pieces into a folder with a `sources.csv` (`file,source,licence`). A file without a source and a licence is refused, and so is anything from the measurement dataset.
2. `prepare` renders each piece as Full, Air, Air Smooth, Presence and Silk in Stereo with Auto Gain **off**, and adds the unprocessed input as a sixth version. One session has one Amount and one model; start with 100%, Vintage, then 50%.
   All versions of a piece get the same loudness (ITU-R BS.1770) within 0.1 dB, and no peak goes above -1 dBFS. Louder almost always seems better, so without this the result means nothing.
3. The files get neutral names (`01A.wav` to `01F.wav`) in random order, all starting at the same sample. The same starting words (`--seed`) give the same order and the same files. Whoever listens doesn't open the key until all ratings are written.
4. Judge each from -3 (much worse than the input) to +3: overall, openness, clarity of words or attacks, harshness, sharpness of S sounds, background noise, stereo balance. Write them into `ratings.csv`, and what is tiring after some minutes into its notes. `evaluate` opens the key only when no line is empty, and counts each
   version against the hidden input of the same piece. Each mode is judged on its own.
5. Two voices, once more on another day with another `--seed`; `compare` says how often both days agree. What can't be repeated doesn't count.

Auto Gain is a separate question: play a piece while switching modes with it on, and note whether the loudness seems to stay and how long it takes.

Judgements are kept apart from the measurements, with date, listener, headphones or speakers, and version.

## Commands

```bash
.venv/bin/python tools/listening/listening.py prepare ~/Music/pieces ~/Music/session-1 --seed "first day"
```
```bash
.venv/bin/python tools/listening/listening.py evaluate ~/Music/session-1
```

`listening.py check` tries all of it out with noise. That says that the tools work and nothing about the sound. How close Full is to the hardware says nothing about how good a mode sounds, and the other way round.
