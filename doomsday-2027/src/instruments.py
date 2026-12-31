"""The instruments: every effect in the film is synthesised here from oscillators and noise (no samples). Bus = a dry signal with a hall and a plate room."""
import numpy as np, json, os, sys, soundfile as sf, pyloudnorm as pyln
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import timeline as TL
ROOT = TL.ROOT; SR = 48000; sec = TL.sec; D = sec(TL.BEATS); N = int(round(D * SR)); PAD = SR * 4; R = np.random.default_rng(2027); t_ = lambda d: np.arange(int(d * SR)) / SR
def bq(x, lo=None, hi=None, o=2):
    if lo and hi: return sosfilt(butter(o, [lo, min(hi, SR * .49)], "band", fs=SR, output="sos"), x)
    if lo: return sosfilt(butter(o, lo, "high", fs=SR, output="sos"), x)
    return sosfilt(butter(o, hi, "low", fs=SR, output="sos"), x)
nz = lambda d: R.normal(size=int(d * SR)); sat = lambda x, k=1.0: np.tanh(x * k) / np.tanh(k); nrm = lambda x, p=1.0: x / (np.abs(x).max() + 1e-9) * p
def env(d, a=.002, k=8.0): t = t_(d); return np.minimum(1, t / a) * np.exp(-k * t / d) * np.minimum(1, (d - t) / .01)
class Bus:
    def __init__(s): s.x = np.zeros((N + 2 * PAD, 2)); s.hall = np.zeros((N + 2 * PAD, 2)); s.plate = np.zeros((N + 2 * PAD, 2))
    def add(s, y, at, g=1.0, pan=0.0, hall=0.0, plate=0.0, center=False):
        if y.ndim == 1: a = (pan + 1) * np.pi / 4; y = np.stack([y * np.cos(a), y * np.sin(a)], 1) * 1.2
        i = PAD + int(round(at * SR)); j = 0
        if i < 0: j = -i; i = 0
        y = y[j:]; n = min(len(y), len(s.x) - i)
        if n <= 0: return
        s.x[i:i + n] += y[:n] * g; 
        if hall: s.hall[i:i + n] += y[:n] * g * hall
        if plate: s.plate[i:i + n] += y[:n] * g * plate
FX, TN, QT = Bus(), Bus(), Bus()  # effects, tones, and what little there is inside the silence
def modal(d, fs, ds, amps=None, bend=0.0):
    t = t_(d); y = np.zeros_like(t); amps = np.ones(len(fs)) if amps is None else amps
    for f, q, a in zip(fs, ds, amps): y += a * np.sin(2 * np.pi * f * (t + bend * np.exp(-t * 30) / 30) + R.uniform(0, 6.28)) * np.exp(-t / q)
    return y * np.minimum(1, t / .0008)
# ------------------------------------------------------------------ instruments
def tick(p=1.0, tock=False): f = np.array([2150, 3420, 5230, 7100]) * p * (.80 if tock else 1); y = modal(.09, f, [.012, .009, .006, .004], [1, .7, .5, .3]); y[:len(t_(.05))] += .8 * modal(.05, [190 * p, 420 * p], [.014, .010]); return nrm(y + bq(nz(.09), 3000) * np.exp(-t_(.09) * 700) * .3)
def clank(big=1.0, seed=0):
    r = np.random.default_rng(seed); f = np.sort(r.uniform(230, 5200, 16)) / big ** .5; y = modal(.9 * big, f, .05 + .34 * big * np.exp(-f / 2300), 1 / (1 + f / 1500)); y = nrm(y) * .7; n = len(y); y += np.pad(bq(nz(.05), 900) * np.exp(-t_(.05) * 130), (0, n - int(.05 * SR))) * .28; k = t_(.30); y[:len(k)] += np.sin(2 * np.pi * (58 * k + 60 * (1 - np.exp(-k * 38)) / 38)) * np.exp(-k * 15) * .9; return sat(y, 1.6)
def boom(d=2.0, f0=36.0, k=1.0):
    t = t_(d); y = np.sin(2 * np.pi * (f0 * t + 120 * (1 - np.exp(-t * 24)) / 24)) * np.exp(-t * 3.4 / d) * np.minimum(1, t / .002); p = bq(nz(d), 60, 700) * np.exp(-t * 13) * .6; c = bq(nz(d), 1600, 9000) * np.exp(-t * 60) * .32; b = bq(nz(d), 30, 160) * np.exp(-t * 3.0 / d) * .45; return sat(y * 1.05 + p * k + c * k + b, 1.9)
def plate(d=2.8, f0=62.0, seed=1): r = np.random.default_rng(seed); f = f0 * np.sort(np.concatenate([[1, 1.52, 2.27, 2.9], r.uniform(3, 34, 22)])); return nrm(modal(d, f, d * .55 * np.exp(-f / 1500) + .04, 1 / (1 + (f / 420) ** .8), .004))
def whoosh(d=.45, lo=250, hi=5200, peak=.55, pan=(-.8, .8), air=1.0):
    n = int(d * SR); x = nz(d); t = np.arange(n) / n; e = np.where(t < peak, (t / peak) ** 2.4, ((1 - t) / (1 - peak)) ** 1.8); B = 14; ed = np.geomspace(lo, hi, B + 1); y = np.zeros(n); c = lo * (hi / lo) ** (np.sin(np.pi * np.clip(t / peak * .5, 0, 1)) * (1 - .55 * np.clip((t - peak) / (1 - peak), 0, 1)))
    for i in range(B): m = np.sqrt(ed[i] * ed[i + 1]); y += bq(x, ed[i], ed[i + 1], 1) * np.exp(-(np.log2(m / c) / .75) ** 2)
    y = nrm(y * e); s = bq(nz(d), 40, 170) * e; y = y * air + nrm(s) * .30; p = np.interp(t, [0, 1], pan); a = (p + 1) * np.pi / 4; return np.stack([y * np.cos(a), y * np.sin(a)], 1)
def riser(d=1.6, f0=110, up=2.0, hp=(300, 7000)):
    n = int(d * SR); t = np.arange(n) / n; x = nz(d); y = np.zeros(n); B = 12; ed = np.geomspace(hp[0], 12000, B + 1); c = hp[0] * (hp[1] / hp[0]) ** t
    for i in range(B): m = np.sqrt(ed[i] * ed[i + 1]); y += bq(x, ed[i], min(ed[i + 1], 20000), 1) * np.exp(-(np.log2(m / c) / .9) ** 2)
    ph = np.cumsum(f0 * 2 ** (up * t ** 1.5)) / SR; s = sum(np.sin(2 * np.pi * ph * k * (1 + dt)) / k for k in (1, 2, 3, 4) for dt in (-.004, .004)); tr = .6 + .4 * np.sign(np.sin(2 * np.pi * np.cumsum(5 + 17 * t ** 2) / SR)) * t; return (nrm(y) * .6 + nrm(s) * .38) * t ** 2.2 * tr
def rev(y): return y[::-1].copy()
def braam(d=1.8, f=36.71, k=1.0):
    t = t_(d); y = np.zeros_like(t)
    for h in (1, 2, 3):
        for dt in (-.007, -.002, .003, .008): ph = f * h * (1 + dt) * t + R.uniform(); y += (2 * (ph % 1) - 1) / h ** .8
    e = np.minimum(1, t / .035) * np.exp(-t * 2.3 / d); o = np.zeros_like(t); 
    for lo, hi, g, q in ((40, 260, 1, 0), (260, 800, .8, 4), (800, 2400, .42, 9)): o += bq(y, lo, hi) * g * np.exp(-t * q)
    return sat(nrm(o) * e, 2.6 * k)
def tear(d=.42):
    n = int(d * SR); g = np.zeros(n); 
    for p in np.cumsum(R.exponential(.0032, int(d / .0026))): 
        i = int(p * SR)
        if i < n - 400: m = int(R.integers(60, 380)); g[i:i + m] += R.uniform(.2, 1) * np.exp(-np.arange(m) / (m * .25))
    t = np.arange(n) / n; x = nz(d) * g; return nrm(bq(x, 900, 9500) + .5 * bq(x, 250, 900)) * np.minimum(1, t / .05) * (1 - t) ** .6
def splat(d=.4): t = t_(d); y = bq(nz(d), 80, 900) * np.exp(-t * 16); 
def ink(d=.5):
    t = t_(d); y = nrm(bq(nz(d), 90, 1100) * np.exp(-t * 11)) * .8
    for _ in range(14): a = R.uniform(0, d * .6); q = t_(.07); f = R.uniform(260, 900); i = int(a * SR); y[i:i + len(q)] += np.sin(2 * np.pi * (f * q + f * 5 * q ** 2)) * np.exp(-q * 60) * R.uniform(.1, .4)
    return nrm(y)
def glassy(d=1.2, n=70, lo=2300, hi=11000, sp=.16):
    y = np.zeros(int(d * SR)); 
    for _ in range(n):
        a = R.exponential(sp); q = R.uniform(.05, .34); i = int(a * SR); k = t_(q)
        if i + len(k) < len(y): f = np.exp(R.uniform(np.log(lo), np.log(hi))); y[i:i + len(k)] += (np.sin(2 * np.pi * f * k) + .5 * np.sin(2 * np.pi * f * 1.51 * k)) * np.exp(-k * 7 / q) * R.uniform(.15, 1) * np.exp(-a * 1.5)
    c = t_(.12); y[:len(c)] += bq(nz(.12), 1400) * np.exp(-c * 45) * 1.6; return nrm(y)
def zap(d=.35): n = int(d * SR); g = np.zeros(n); [g.__setitem__(slice(i, i + 160), g[i:i + 160] + R.uniform(.3, 1) * np.exp(-np.arange(160) / 30)[:len(g[i:i + 160])]) for i in (R.random(int(d * 230)) ** 1.4 * n).astype(int)]; t = t_(d); return nrm(bq(nz(d) * g, 900, 10000) + .35 * bq(np.sign(np.sin(2 * np.pi * 118 * t)) * g, 200, 3000)) * np.exp(-t * 2.4 / d)
def wavefx(d=.9): t = t_(d); f = 420 * np.exp(-t * 4.2) + 46; y = np.sin(2 * np.pi * np.cumsum(f) / SR + 2.4 * np.sin(2 * np.pi * np.cumsum(f * .5) / SR)) * np.exp(-t * 3.4) * np.minimum(1, t / .02); x = bq(nz(d), 500, 6500) * np.exp(-t * 5.5) * (.6 + .4 * np.sin(2 * np.pi * 27 * t)); return nrm(y + .45 * nrm(x))
def rubble(d=1.4, n=60, lo=55, hi=900):
    y = np.zeros(int(d * SR))
    for _ in range(n): a = R.uniform(0, d * .85) ** 1.2; q = R.uniform(.03, .20); k = t_(q); i = int(a * SR); f = np.exp(R.uniform(np.log(lo), np.log(hi))); g = (np.sin(2 * np.pi * f * k * (1 + .4 * np.exp(-k * 40))) + bq(nz(q), f, f * 5 + 200) * 1.2) * np.exp(-k * 6 / q) * R.uniform(.1, 1) ** 1.6; m = min(len(g), len(y) - i); y[i:i + m] += g[:m]
    return nrm(y)
def servo(d=.30): t = t_(d); f = 180 + 520 * np.sin(np.pi * t / d) ** 2; return nrm(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * .3 + bq(nz(d), 1500, 5000) * .7 * (.5 + .5 * np.sign(np.sin(2 * np.pi * 46 * t)))) * np.sin(np.pi * t / d) ** .7
# each medium has a voice of its own
def voice(sl):
    m, l, s = sl["a"].get("mat"), sl["look"], sl["scene"]
    if l == "comic": y = tear(.10) * .8; q = t_(.10); return nrm(y + .9 * np.sin(2 * np.pi * (150 * q + 40 * np.exp(-q * 60))) * np.exp(-q * 38)), .75
    if l == "cel": q = t_(.13); return nrm(np.sin(2 * np.pi * (330 * q + 260 * (1 - np.exp(-q * 40)) / 40)) * np.exp(-q * 30) + bq(nz(.13), 2500) * np.exp(-q * 55) * .8), .62
    if l == "engrave": return nrm(tear(.12) * np.linspace(1, .2, int(.12 * SR))), .55
    if l == "holo": q = t_(.16); return nrm(np.sin(2 * np.pi * (900 * q + 6 * np.sin(2 * np.pi * 70 * q))) * np.exp(-q * 22) + zap(.16) * .6), .5
    if l == "glass": return glassy(.7, 26, 1700, 7000, .05), .62
    if l == "plan": q = t_(.12); z = np.zeros(int(.2 * SR)); k = tick(1.3); [z.__setitem__(slice(int(a * SR), int(a * SR) + len(k)), z[int(a * SR):int(a * SR) + len(k)] + k) for a in (0, .035, .07)]; return nrm(z), .55
    if l == "digits": y = np.zeros(int(.18 * SR)); [y.__setitem__(slice(int(a * SR), int(a * SR) + 700), y[int(a * SR):int(a * SR) + 700] + np.sin(2 * np.pi * f * np.arange(700) / SR) * np.hanning(700)) for a, f in zip(np.arange(8) * .017, R.choice([880, 1174, 1568, 2093, 2637], 8))]; return nrm(y), .42
    if l == "poster": return nrm(tear(.14)), .6
    if m == "gold": return nrm(modal(1.6, [392, 784.6, 1181, 1862, 2790], [.9, .6, .45, .3, .2], [1, .8, .6, .4, .2])), .5
    if m == "ice": return nrm(modal(1.0, [1480, 2217, 3322, 4980], [.4, .3, .22, .15]) + glassy(1.0, 16, 3000, 9000, .06) * .5), .42
    if m == "lava": q = t_(.6); return nrm(bq(nz(.6), 50, 900) * np.exp(-q * 7) + np.sin(2 * np.pi * 52 * q) * np.exp(-q * 6)), .8
    if m == "marble": return rubble(.35, 12, 90, 500), .7
    if s == "iris": q = t_(.22); return nrm(bq(nz(.22), 200, 1500) * np.sin(np.pi * q / .22) ** 3 + np.sin(2 * np.pi * 70 * q) * np.exp(-q * 14)), .6
    if s == "eclipse": return boom(1.1, 41, .3), .75
    if s == "real" and sl["a"].get("disc"): q = t_(.8); return nrm(bq(nz(.8), 40, 700) * np.exp(-q * 5) + .5 * bq(nz(.8), 900, 5200) * np.exp(-q * 9) + .8 * np.sin(2 * np.pi * (46 * q + 60 * (1 - np.exp(-q * 30)) / 30)) * np.exp(-q * 6)), .85
    if s == "real" and sl["a"]["file"].startswith("sun"): q = t_(1.2); f = bq(nz(1.2), 38, 620) * np.exp(-q * 3.2) * (1 - np.exp(-q * 60)); c = bq(nz(1.2), 1200, 7000) * (R.random(len(q)) ** 9) * np.exp(-q * 4) * 3; return nrm(f + .5 * c + .9 * boom(1.2, 34, .6)), 1.0
    if s == "real": q = t_(1.1); return nrm(.9 * boom(1.1, 40, .9) + .75 * bq(nz(1.1), 160, 3400) * np.exp(-q * 5.5) * (1 - np.exp(-q * 90)) + .7 * rubble(1.1, 60, 140, 2600)), 1.0
    if s == "one": q = t_(.7); return nrm(np.sin(2 * np.pi * (48 * q + 70 * (1 - np.exp(-q * 30)) / 30)) * np.exp(-q * 6) + .5 * bq(nz(.7), 120, 1300) * np.exp(-q * 16)), .85
    if s in ("dial", "shot"): return clank(.6, sl["i"]), .55
    if s == "panels": return tear(.22), .5
    return boom(.9, 44, .6), .7
