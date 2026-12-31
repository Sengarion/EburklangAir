# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""Waveform error of a model against a noise recording, with the converters' own response taken into account."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "fit"))
from fit import *
from recordings import delay_and_gain
from scipy.signal import fftconvolve
rms = lambda e: float(np.sqrt(np.mean(np.asarray(e) ** 2)))
def shift(x, d):
    n = len(x) + 4096; return np.fft.irfft(np.fft.rfft(x, n) * np.exp(-2j * np.pi * np.fft.rfftfreq(n) * d), n)[:len(x)]

# The converters' steep filter turns the phase by 90 degrees near 18 kHz, so a comparison with the bare input or
# model output fails even for a perfect model. Both go through the measured converter response first.
def _response():
    ramp = next(r for r in probes() if r["probe_type"] == "mls_ramp"); a, b = read(ramp["audio_in_path"]), read(ramp["DA_AD_path"])
    A, B = np.fft.rfft(a, 1 << 21), np.fft.rfft(b, 1 << 21); ir = np.fft.irfft(B * np.conj(A) / (np.abs(A) ** 2 + 1e-4 * np.mean(np.abs(A) ** 2)))
    ir = np.r_[ir[-1024:], ir[:1024]] * np.hanning(2048); return ir, db(rms(b - fftconvolve(a, ir)[1024:1024 + len(a)]) / rms(b))
IR, LEFT = _response()
def converters(x): return fftconvolve(x, IR)[1024:1024 + len(x)]
def after(y): # the part of the converters' response that comes after the hardware
    n = next_fast_len(len(y) + 4096, real=True); c = cut_at(np.fft.rfftfreq(n, 1 / FS)); return irfft(rfft(converters(y), n) * np.where(c > -40, 10 ** (-c / 40), 1), n)[:len(y)]
def waveform_error(y, h):
    """dB relative to the hardware's level, with and without a fitted gain, then the delay in samples and the gain in dB."""
    d, _ = delay_and_gain(y, h); s = shift(y, d); g = np.dot(s, h) / np.dot(s, s)
    return db(rms(h - g * s) / rms(h)), db(rms(h - s) / rms(h)), d, db(g)
