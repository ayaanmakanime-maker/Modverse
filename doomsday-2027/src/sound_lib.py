"""Shared audio helpers."""
import numpy as np, os, json, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly
from numba import njit
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SR = 48000; _R = np.random.default_rng(7); t_ = lambda d: np.arange(int(d * SR)) / SR; nz = lambda d: _R.normal(size=int(d * SR))
def bq(x, lo=None, hi=None, o=2):
    if lo and hi: return sosfilt(butter(o, [lo, min(hi, SR * .49)], "band", fs=SR, output="sos"), x)
    if lo: return sosfilt(butter(o, lo, "high", fs=SR, output="sos"), x)
    return sosfilt(butter(o, hi, "low", fs=SR, output="sos"), x)
def ir(d, damp, seed): r = np.random.default_rng(seed); t = t_(d); y = np.stack([bq(r.normal(size=len(t)), 160, damp) * np.exp(-6.2 * t / d) for _ in (0, 1)], 1); y[:int(.012 * SR)] *= np.linspace(0, 1, int(.012 * SR))[:, None]; return y / np.sqrt((y ** 2).sum(0))
@njit
def follow(x, k):
    e = 0.0; o = np.empty_like(x)
    for i in range(len(x)): e = max(x[i], e * k); o[i] = e
    return o
@njit
def limit(x, c, look, rel):
    n = len(x); g = np.ones(n); cur = 1.0; o = np.empty(n); lo = np.ones(n); dq = np.empty(n, np.int64); h = 0; t = 0
    for i in range(n): m = max(abs(x[i, 0]), abs(x[i, 1])); g[i] = min(1.0, c / m) if m > 0 else 1.0
    for i in range(n):
        while t > h and g[dq[t - 1]] >= g[i]: t -= 1
        dq[t] = i; t += 1
        while dq[h] <= i - look: h += 1
        lo[i] = g[dq[h]]
    for i in range(n): cur = min(lo[i], cur + (1 - cur) * rel); o[i] = cur
    return o
def master(x, target=-14.0, ceil=-1.25, phone=True):
    import pyloudnorm as pyln
    if phone: x = np.stack([bq(x[:, c], 24) - .42 * bq(x[:, c], None, 62, 1) + .55 * bq(x[:, c], 1300, None, 1) for c in (0, 1)], 1)   # less sub, more edge: most people hear this on a phone
    m = pyln.Meter(SR); g = 10 ** ((target - m.integrated_loudness(x)) / 20)
    for _ in range(5):
        u = resample_poly(np.tanh(x * g * .9) / .9, 4, 1, axis=0); look = int(.0015 * SR * 4); q = limit(np.ascontiguousarray(u), 10 ** (ceil / 20), look, 1 / (.09 * SR * 4)); v = np.convolve(q, np.hanning(look) / np.hanning(look).sum(), "same"); z = resample_poly(u * np.minimum(v, q)[:, None], 1, 4, axis=0)[:len(x)]; l = m.integrated_loudness(z)
        if abs(l - target) < .15: break
        g *= 10 ** ((target - l) / 20)
    return z, l
