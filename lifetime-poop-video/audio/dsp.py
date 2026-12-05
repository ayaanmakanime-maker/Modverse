"""Small DSP toolkit for the procedural soundtrack (NumPy + SciPy only).

Everything here is synthesised from scratch: oscillators, noise colours, filters (including a
block-wise time-varying filter), envelopes, constant-power panning, convolution reverb and a
variable-delay Doppler renderer. All randomness comes from seeded generators so every build
produces the identical soundtrack.
"""
from __future__ import annotations

import numpy as np
from scipy import signal

SR = 48000
_rng = np.random.default_rng(20251204)


def rng() -> np.random.Generator:
    return _rng


def T(sec: float) -> np.ndarray:
    return np.arange(max(1, int(round(sec * SR)))) / SR


def norm(x: np.ndarray, peak: float = 1.0) -> np.ndarray:
    m = float(np.max(np.abs(x))) if x.size else 0.0
    return x * (peak / m) if m > 1e-9 else x


def phase(freq: np.ndarray | float, n: int | None = None) -> np.ndarray:
    f = np.full(n, float(freq)) if np.isscalar(freq) else np.asarray(freq, dtype=np.float64)
    return 2 * np.pi * np.cumsum(f) / SR


def sweep(f0: float, f1: float, dur: float, exp: bool = True) -> np.ndarray:
    t = T(dur)
    return f0 * (f1 / f0) ** (t / dur) if exp else f0 + (f1 - f0) * t / dur


# ---- noise -----------------------------------------------------------------------------
def white(sec: float) -> np.ndarray:
    return _rng.standard_normal(len(T(sec)))


def _shaped(sec: float, slope: float) -> np.ndarray:
    n = len(T(sec))
    spec = np.fft.rfft(_rng.standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / SR)
    f[0] = f[1] if n > 1 else 1
    spec *= f ** (-slope / 2)
    return norm(np.fft.irfft(spec, n))


def pink(sec: float) -> np.ndarray:
    return _shaped(sec, 1.0)


def brown(sec: float) -> np.ndarray:
    return _shaped(sec, 2.0)


# ---- filters ---------------------------------------------------------------------------
def _sos(kind: str, f, order: int = 2):
    nyq = SR / 2
    if kind == "bandpass":
        lo, hi = f
        lo, hi = max(10, lo), min(nyq * 0.98, hi)
        return signal.butter(order, [lo / nyq, hi / nyq], "bandpass", output="sos")
    return signal.butter(order, min(f, nyq * 0.98) / nyq, kind, output="sos")


def lp(x, f, order=2):
    return signal.sosfilt(_sos("lowpass", f, order), x)


def hp(x, f, order=2):
    return signal.sosfilt(_sos("highpass", f, order), x)


def bp(x, lo, hi, order=2):
    return signal.sosfilt(_sos("bandpass", (lo, hi), order), x)


def tv_filter(x: np.ndarray, fc: np.ndarray, kind: str = "bandpass", width: float = 1.6, block: int = 256, order: int = 2) -> np.ndarray:
    """Time-varying filter: piecewise-constant Butterworth per block, state carried over."""
    out = np.zeros_like(x)
    zi = None
    for s in range(0, len(x), block):
        c = float(fc[min(len(fc) - 1, s)])
        if kind == "bandpass":
            sos = _sos("bandpass", (c / width, c * width), order)
        else:
            sos = _sos(kind, c, order)
        if zi is None or zi.shape[0] != sos.shape[0]:
            zi = signal.sosfilt_zi(sos) * 0
        out[s:s + block], zi = signal.sosfilt(sos, x[s:s + block], zi=zi)
    return out


def formant(x: np.ndarray, vowel: str = "a") -> np.ndarray:
    table = {"a": [(750, 1.0), (1150, 0.6), (2800, 0.25)], "o": [(450, 1.0), (800, 0.6), (2830, 0.15)], "u": [(325, 1.0), (700, 0.4), (2530, 0.1)], "e": [(400, 1.0), (2000, 0.5), (2550, 0.3)]}
    return sum(g * bp(x, f / 1.12, f * 1.12) for f, g in table[vowel])


# ---- envelopes ---------------------------------------------------------------------------
def env_exp(n: int, decay: float, attack: float = 0.002) -> np.ndarray:
    t = np.arange(n) / SR
    a = np.clip(t / max(attack, 1e-4), 0, 1)
    return a * np.exp(-t * decay)


def env_adsr(n: int, a: float, d: float, s: float, r: float) -> np.ndarray:
    t = np.arange(n) / SR
    dur = n / SR
    e = np.where(t < a, t / max(a, 1e-4), s + (1 - s) * np.exp(-(t - a) / max(d, 1e-4)))
    rel = np.clip((dur - t) / max(r, 1e-4), 0, 1)
    return e * rel


def fade(x: np.ndarray, fin: float = 0.005, fout: float = 0.01) -> np.ndarray:
    n = len(x)
    a, b = min(n, int(fin * SR)), min(n, int(fout * SR))
    y = x.copy()
    if a > 0:
        y[:a] *= np.linspace(0, 1, a)
    if b > 0:
        y[n - b:] *= np.linspace(1, 0, b)
    return y


# ---- oscillators (band-limited additive) ---------------------------------------------------
def additive(freq, dur: float, weights, decays=None) -> np.ndarray:
    """Sum of harmonics k*f (k from 1) with optional per-harmonic exponential decays.
    `freq` may be a scalar or an array (glides / vibrato)."""
    t = T(dur)
    n = len(t)
    ph = phase(freq, n)
    f0 = float(np.max(freq)) if not np.isscalar(freq) else float(freq)
    out = np.zeros(n)
    for k, w in enumerate(weights, start=1):
        if w == 0 or k * f0 > SR * 0.45:
            continue
        h = w * np.sin(k * ph)
        if decays is not None:
            h *= np.exp(-t * decays[k - 1])
        out += h
    return out


def saw(freq, dur: float, nh: int = 24, bright: float = 1.0) -> np.ndarray:
    return additive(freq, dur, [(1 / k) * np.exp(-(k - 1) * 0.06 / bright) for k in range(1, nh + 1)])


def square(freq, dur: float, nh: int = 15) -> np.ndarray:
    return additive(freq, dur, [(1 / k if k % 2 else 0) for k in range(1, nh + 1)])


# ---- space ---------------------------------------------------------------------------------
def pan(x: np.ndarray, p: float | np.ndarray = 0.0) -> np.ndarray:
    a = (np.clip(p, -1, 1) + 1) * np.pi / 4
    return np.vstack([x * np.cos(a), x * np.sin(a)])


def reverb_ir(sec: float, bright: float = 6000, predelay: float = 0.012, seed: int = 7) -> np.ndarray:
    r = np.random.default_rng(seed)
    n = int(sec * SR)
    t = np.arange(n) / SR
    decay = np.exp(-t * (6.9 / sec))
    ir = np.zeros((2, n + int(predelay * SR)))
    for c in range(2):
        nz = r.standard_normal(n) * decay
        nz = lp(nz, bright)
        ir[c, int(predelay * SR):] = nz
    ir /= np.sqrt(np.sum(ir ** 2) / 2)
    return ir


def convolve_stereo(x: np.ndarray, ir: np.ndarray) -> np.ndarray:
    out = np.zeros((2, x.shape[1]))
    for c in range(2):
        out[c] = signal.fftconvolve(x[c], ir[c])[: x.shape[1]]
    return out


def doppler(src: np.ndarray, pos_fn, gain: float = 1.0, c: float = 343.0) -> np.ndarray:
    """Render a mono source moving along pos_fn(t)->(x,z) (metres, listener at origin, +x right)
    with propagation delay (pitch shift), 1/r gain and constant-power panning. Returns stereo."""
    n = len(src)
    t = np.arange(n) / SR
    x, z = pos_fn(t)
    r = np.sqrt(x ** 2 + z ** 2) + 1e-3
    emit = t - r / c  # time at which the sound now arriving was emitted
    y = np.interp(emit * SR, np.arange(n), src, left=0.0, right=0.0)
    y *= gain / np.maximum(r, 1.0)
    return pan(y, np.clip(x / np.maximum(r, 1.0), -1, 1))
