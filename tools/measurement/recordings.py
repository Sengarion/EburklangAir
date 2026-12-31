# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""Shared reading and measuring helpers. Levels are dBFS peak for sines, RMS for noise."""
import os, pathlib
import numpy as np, pyarrow.parquet as pq, soundfile as sf
from numpy.lib.stride_tricks import sliding_window_view

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = pathlib.Path(os.environ.get("EBURKLANGAIR_DATA", ROOT.parent / "EburklangAir-data"))  # never inside the source tree
RAW = DATA / "raw"
FS = 44100
CHANNELS = ("362_ch1", "362_ch2", "363_ch1", "363_ch2")

def probes():
    return pq.read_table(RAW / "Metadata/metadata_analysis_probes.parquet").to_pylist()

def read(path):
    x, fs = sf.read(RAW / path, dtype="float64")
    if fs != FS or x.ndim != 1:
        raise ValueError(f"{path}: expected mono at {FS} Hz")
    return x

def db(x):
    return 20 * np.log10(np.maximum(np.abs(x), 1e-12))

def phasor(x, f, window, hop):
    """Complex amplitude of a sine at f, Hann-weighted, one value per hop. |value| is the peak level."""
    w = np.hanning(window + 1)[:window]; w /= w.sum()
    n = np.arange(len(x))
    z = x * np.exp(-2j * np.pi * f * n / FS)
    frames = sliding_window_view(z, window)[:len(x) - window][::hop]
    return np.arange(len(frames)) * hop + window / 2, 2 * (frames @ w)

def delay_and_gain(x, y):
    """Fractional delay (samples) and gain of y against x, from the cross-spectrum below 15 kHz."""
    n = 1 << int(np.ceil(np.log2(len(x) + len(y))))
    X, Y = np.fft.rfft(x, n), np.fft.rfft(y, n)
    c = np.fft.irfft(Y * np.conj(X), n); k = int(np.argmax(np.abs(c))); k = k - n if k > n // 2 else k
    w = 2 * np.pi * np.arange(len(X)) / n
    H = Y * np.conj(X) * np.exp(1j * w * k); use = (w > 2 * np.pi * 200 / FS) & (w < 2 * np.pi * 15000 / FS)
    W = np.abs(H[use]); ph = np.angle(H[use]); slope = np.sum(W * w[use] * ph) / np.sum(W * w[use] ** 2)
    return k - slope, np.sum(np.real(H[use] * np.exp(-1j * slope * w[use]))) / np.sum(np.abs(X[use]) ** 2)
