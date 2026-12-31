"""Synthesised sound effects shared by the Nirmaan reels: numpy arrays at 48 kHz."""
import numpy as np
SR = 48000
rng = np.random.default_rng(5)


def T(d): return np.arange(int(d * SR)) / SR


def filt(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X / (1 + (f / hi) ** 4) * (f ** 4 / (f ** 4 + lo ** 4 + 1e-9)), len(x))


def noise(t): return rng.standard_normal(len(t))
def pop(f0, f1, d=.16): t = T(d); f = f1 + (f0 - f1) * np.exp(-t * 45); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 26) * np.minimum(1, t / .003)
def ping(f, d=.7): t = T(d); return sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * (6 + 5 * k)) for k, a in ((1, 1), (2, .35), (3.01, .15))) * np.minimum(1, t / .002)
def click(lo=1800, hi=16000, dec=260): t = T(.04); return filt(noise(t) * np.exp(-t * dec), lo, hi)
def whoosh(d, up=True, lo=300, hi=3000): t = T(d); e = (t / d) ** 2.2 * np.minimum(1, (d - t) / .02) if up else np.minimum(1, t / .02) * (1 - t / d) ** 2; return filt(noise(t), lo, hi) * e * 2
def boom(d=1.5, f0=44, sw=80, dec=2.8): t = T(d); f = f0 + sw * np.exp(-t * 10); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * dec) * np.minimum(1, t / .002) + .25 * filt(noise(t) * np.exp(-t * 16), 60, 1600)
def riser(d): t = T(d); f = 180 * 2 ** (2.2 * t / d); return (np.sin(2 * np.pi * np.cumsum(f) / SR) * .35 + filt(noise(t), 700, 9000)) * (t / d) ** 2.5
def thud(f=120, d=.14): t = T(d); return np.sin(2 * np.pi * np.cumsum(f * (1 + .8 * np.exp(-t * 60))) / SR) * np.exp(-t * 30) * np.minimum(1, t / .002) + .5 * filt(noise(t) * np.exp(-t * 90), 300, 5000)
def scrape(d=.13): t = T(d); return filt(noise(t) * (.35 + .65 * (np.sin(2 * np.pi * 95 * t) > 0)) * np.exp(-t * 17) * np.minimum(1, t / .003), 2200, 12000) * 1.6
def clunk(): t = T(.35); return (np.sin(2 * np.pi * 92 * t) * np.exp(-t * 20) + .6 * np.sin(2 * np.pi * 410 * t) * np.exp(-t * 45) + .8 * filt(noise(t) * np.exp(-t * 60), 200, 6000)) * np.minimum(1, t / .001)


class Mixer:
    def __init__(self, dur): self.n = int(dur * SR); self.x = np.zeros((self.n + 4 * SR, 2))
    def put(self, s, t, g=1., pan=0.): i = int(t * SR); s = np.asarray(s); self.x[i:i + len(s), 0] += s * g * np.sqrt((1 - pan) / 2) * 1.414; self.x[i:i + len(s), 1] += s * g * np.sqrt((1 + pan) / 2) * 1.414
