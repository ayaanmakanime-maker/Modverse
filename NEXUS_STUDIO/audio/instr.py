"""Instruments and sound effects of the NEXUS channel. Everything here is computed from oscillators, resonances and noise; no samples and no presets.
Every function returns a mono or stereo array at 48 kHz. f: frequency in Hz, d: length in seconds."""
import numpy as np, functools; from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve, resample_poly; from numba import njit
SR = 48000; R = np.random.default_rng(2026); t_ = lambda d: np.arange(int(round(d * SR))) / SR; nz = lambda d: R.normal(size=int(round(d * SR))); nrm = lambda x, p=1.0: x / (np.abs(x).max() + 1e-9) * p; sat = lambda x, k=1.0: np.tanh(x * k) / np.tanh(k)
def bq(x, lo=None, hi=None, o=2):
    lo = lo and min(lo, SR * .45); hi = hi and min(hi, SR * .49); s = butter(o, [lo, hi], "band", fs=SR, output="sos") if lo and hi else butter(o, lo or hi, "high" if lo else "low", fs=SR, output="sos"); return sosfilt(s, x, axis=0)
def M(n): return 440.0 * 2 ** ((n - 69) / 12)                                                    # midi number -> Hz
NOTE = dict(C=0, Db=1, D=2, Eb=3, E=4, F=5, Gb=6, Fs=6, G=7, Ab=8, A=9, Bb=10, B=11)
def H(s): return M(NOTE[s[:-1]] + 12 * (int(s[-1]) + 1))                                           # "D3" -> Hz
def fade(y, a=.004, b=.02): n, m = int(a * SR), int(b * SR); y = y.copy(); e = np.ones(len(y)); e[:n] = np.linspace(0, 1, n) if n else 1; e[len(e) - m:] *= np.linspace(1, 0, m); return y * (e if y.ndim == 1 else e[:, None])
def pan(y, p): a = (p + 1) * np.pi / 4; return np.stack([y * np.cos(a), y * np.sin(a)], 1) * 1.2
def modal(d, fs, ds, amps=None, bend=0.0):
    t = t_(d); y = np.zeros_like(t); amps = np.ones(len(fs)) if amps is None else amps
    for f, q, a in zip(fs, ds, amps): y += a * np.sin(2 * np.pi * f * (t + bend * np.exp(-t * 30) / 30) + R.uniform(0, 6.28)) * np.exp(-t / q)
    return y * np.minimum(1, t / .0008)
# ------------------------------------------------------------------ oscillators from band-limited tables
@functools.lru_cache(256)
def table(kind, nh, p=1.0):
    x = np.arange(4096) / 4096 * 2 * np.pi; n = np.arange(1, max(nh, 1) + 1)
    if kind == "saw": a = 1 / n ** p
    elif kind == "sq": a = (n % 2) / n ** p
    elif kind == "tri": a = (n % 2) / n ** 2 * np.where(n % 4 == 1, 1, -1)
    y = np.zeros_like(x)
    for k, v in zip(n, a): y += v * np.sin(k * x)
    return y / np.abs(y).max()
def osc(kind, f, d=None, hi=15000, ph=0.0, p=1.0):
    """f: number or curve"""
    f = np.full(int(round(d * SR)), float(f)) if np.isscalar(f) else f; T = table(kind, int(hi / max(f.max(), 20)), p); q = ((np.cumsum(f) / SR + ph) % 1) * 4096; i = q.astype(np.int64); g = q - i; return T[i] * (1 - g) + T[(i + 1) % 4096] * g
def adsr(n, a, dd, s, r): t = np.arange(n) / SR; d = n / SR; e = np.minimum(1, t / max(a, 1e-4)); e = e * (s + (1 - s) * np.exp(-np.maximum(t - a, 0) / max(dd, 1e-4))); return e * np.clip((d - t) / max(r, 1e-4), 0, 1) ** 1.5
def sweep_lp(x, c0, c1, tau, k=6):
    """a low-pass whose corner falls from c0 to c1: blend of fixed filters"""
    t = np.arange(len(x)) / SR; c = c1 + (c0 - c1) * np.exp(-t / tau) if np.isscalar(tau) else tau; ed = np.geomspace(min(c.min(), c0, c1) * .9, max(c.max(), c0, c1) * 1.1, k); L = np.stack([bq(x, None, e) for e in ed]); q = np.interp(np.log(c), np.log(ed), np.arange(k)); i = np.minimum(q.astype(int), k - 2); g = q - i; j = np.arange(len(x)); return L[i, j] * (1 - g) + L[i + 1, j] * g
# ------------------------------------------------------------------ keys and strings
def piano(f, d=3.0, v=.6, felt=.6):
    """a soft upright piano: stretched partials, three strings per note, felt hammer, wooden thump"""
    t = t_(d); B = 2.2e-4 * (f / 220) ** 1.35; N = int(min(22, 9500 / f)); y = np.zeros_like(t); T1 = 5.2 * (110 / f) ** .48; hard = (1700 + 5200 * v ** 1.5) * (1 - .55 * felt)
    for n in range(1, N + 1):
        fn = f * n * np.sqrt(1 + B * n * n); a = np.exp(-fn / hard) / n ** .55 * (1 - .65 * np.cos(2 * np.pi * n * .125)) ; tau = T1 / (1 + .16 * n ** 1.25)
        for dt, g in ((0, 1), (.00022, .8), (-.00031, .8)): y += a * g * np.sin(2 * np.pi * fn * (1 + dt) * t + R.uniform(0, .6)) * (.72 * np.exp(-t / (tau * .22)) + .28 * np.exp(-t / tau))
    y = nrm(y) * np.minimum(1, t / .0035); th = bq(nz(.09), 70, 420) * np.exp(-t_(.09) * 60); y[:len(th)] += nrm(th) * .10; y = y * v; return fade(y, .0005, min(.25, d * .3))
@njit(fastmath=True)
def _ks(x, n, D, g, s):
    y = np.zeros(n); L = int(D); fr = D - L; lp = 0.0
    for i in range(n):
        v = x[i] if i < len(x) else 0.0
        if i > L: a = y[i - L] * (1 - fr) + y[i - L - 1] * fr; lp = a * (1 - s) + lp * s; v += g * lp
        y[i] = v
    return y
def pluck(f, d=1.2, v=.7, bright=.5, pick=.13):
    """a plucked string (pizzicato, harp, guitar)"""
    n = int(d * SR); D = SR / f; e = bq(nz(D / SR + .002), None, 1800 + 9000 * bright); m = int(pick * D); e[m:] -= e[:-m] * .9 if m and len(e) > m else 0; s = .5 - .32 * bright; y = _ks(e * np.hanning(len(e)) ** .2, n, D - s / (1 - s) - .1, .9965 - .0035 * (f / 880), s); return fade(nrm(y) * v, .0006, min(.08, d * .3))
def box(f, d=1.8, v=.6): t = t_(d); y = modal(d, [f, f * 2.01, f * 3.93, f * 6.1, f * 9.4], [d * .34, d * .20, d * .09, .05, .02], [1, .35, .30, .12, .06]); return fade(nrm(y) * v, .0006, .05)                    # music box
def bell(f, d=6.0, v=1.0): fs = f * np.array([.5, 1, 1.19, 1.506, 2, 2.51, 2.66, 3.01, 4.17, 5.43, 6.8]); return fade(nrm(modal(d, np.r_[fs, fs * 1.0016], np.r_[1.0, .75, .55, .42, .40, .26, .24, .18, .11, .07, .05].repeat(1).tolist() * 2 * np.ones(22) * d * .30, np.r_[.7, 1, .7, .45, .75, .30, .30, .25, .18, .10, .06].tolist() * 2)) * v, .001, .2)
def pad(fs, d, lo=300, hi=1500, v=.5, a=.6, r=.8, voices=5, kind="saw"):
    """warm chord: detuned saws, filter opens and closes slowly; stereo"""
    n = int(round(d * SR)); t = np.arange(n) / SR; L = np.zeros((n, 2))
    for f in fs:
        for k in range(voices): dt = 1 + .0042 * (k - (voices - 1) / 2) + .0010 * np.sin(2 * np.pi * (.11 + .07 * k) * t + R.uniform(0, 6.28)); L += pan(osc(kind, f * dt, hi=9000, ph=R.uniform()), (-1) ** k * (.25 + .5 * k / voices)) / voices
    c = lo + (hi - lo) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** .8; y = np.stack([sweep_lp(L[:, i], lo, hi, c) for i in (0, 1)], 1); return y / (np.abs(y).max() + 1e-9) * v * adsr(n, a, 9, 1, r)[:, None]
def strings(fs, d, v=.5, a=.35, r=.5, swell=None, bright=1.0, n_=7):
    """a string section: every player slightly out of tune, own vibrato, wooden body resonances; swell: (start, end) loudness"""
    n = int(round(d * SR)); t = np.arange(n) / SR; L = np.zeros((n, 2))
    for f in np.atleast_1d(fs):
        for k in range(n_): vb = .0035 * np.minimum(1, t / .5) * np.sin(2 * np.pi * (5.2 + R.uniform(-.6, .6)) * t + R.uniform(0, 6.28)); dr = .0022 * np.interp(t, np.linspace(0, d, 7), R.normal(size=7)); L += pan(osc("saw", f * (1 + R.normal() * .0028 + vb + dr), hi=12000, ph=R.uniform()), R.uniform(-.75, .75)) * R.uniform(.7, 1) / n_
    e = np.interp(t, [0, d], swell or (1, 1)); y = L; y = bq(y, 120 if np.min(fs) > 140 else 45) + .35 * bq(y, 420, 620) + .30 * bq(y, 1100, 1700); y = bq(y, None, 2600 * bright, 1) * .8 + bq(y, None, 5200 * bright, 2) * .35; y += .05 * np.stack([bq(nz(d), 2500, 7000)[:n]] * 2, 1) * e[:, None] * .05; return y / (np.abs(y).max() + 1e-9) * v * (adsr(n, a, 9, 1, r) * e)[:, None]
def choir(fs, d, v=.4, a=.5, r=.8, vowel=((700, 1.0), (1150, .55), (2700, .20))):
    n = int(round(d * SR)); t = np.arange(n) / SR; L = np.zeros((n, 2))
    for f in fs:
        for k in range(6): vb = .006 * np.minimum(1, t / .6) * np.sin(2 * np.pi * (4.9 + R.uniform(-.5, .5)) * t + R.uniform(0, 6.28)); L += pan(osc("saw", f * (1 + R.normal() * .004 + vb), hi=9000, ph=R.uniform()), R.uniform(-.8, .8))
    L += .25 * np.stack([nz(d)[:n], nz(d)[:n]], 1); y = sum(bq(L, c / 1.14, c * 1.14) * g for c, g in vowel) + .25 * bq(L, None, 420); return y / (np.abs(y).max() + 1e-9) * v * adsr(n, a, 9, 1, r)[:, None]
def brass(fs, d, v=.6, a=.05, r=.15, cut=2400):
    n = int(round(d * SR)); t = np.arange(n) / SR; y = np.zeros(n)
    for f in np.atleast_1d(fs):
        for k in range(4): y += osc("saw", f * (1 + R.normal() * .0025 + .0025 * np.sin(2 * np.pi * 5 * t + k) * np.minimum(1, t / .4)) * (1 - .02 * np.exp(-t * 40)), hi=12000, ph=R.uniform())
    y = sweep_lp(y, 300, cut, 300 + (cut - 300) * (1 - np.exp(-t / .05)) * (.55 + .45 * np.exp(-t / .35))); return sat(nrm(y) * adsr(n, a, .5, .75, r), 1.5) * v
# ------------------------------------------------------------------ bass
def sub(f, d, v=.8, a=.008, r=.05, g=.0): t = t_(d); return sat(np.sin(2 * np.pi * (f * t + g * f * (1 - np.exp(-t * 30)) / 30)) * adsr(len(t), a, 9, 1, r), 1.35) * v
def bass(f, d, v=.7, c0=1600, c1=240, tau=.14, drive=1.6, kind="saw"): n = int(round(d * SR)); y = osc(kind, f, d, hi=9000) * .6 + osc("sq", f * 1.004, d, hi=7000) * .35; y = sweep_lp(y, c0, c1, tau) + .75 * np.sin(2 * np.pi * f * np.arange(n) / SR); return sat(nrm(y) * adsr(n, .003, 1.2, .7, min(.06, d * .25)), drive) * v
def fm(f, d=.5, v=.5, r_=2.0, i=3.0, tau=.10): t = t_(d); return fade(np.sin(2 * np.pi * f * t + i * np.exp(-t / tau) * np.sin(2 * np.pi * f * r_ * t)) * np.exp(-t / (d * .32)) * v, .001, .03)
# ------------------------------------------------------------------ drums
def kick(v=1.0, f0=47, punch=170, d=.42): t = t_(d); y = np.sin(2 * np.pi * (f0 * t + punch * (1 - np.exp(-t * 42)) / 42)) * np.exp(-t * 8.5); c = bq(nz(.012), 1800, 8000) * np.exp(-t_(.012) * 400); y[:len(c)] += c * .25; return fade(sat(y, 2.0), 0, .03) * v
def snare(v=.8, d=.24): t = t_(d); return fade(sat(nrm(bq(nz(d), 900, 9500) * np.exp(-t * 20)) * .75 + (np.sin(2 * np.pi * 188 * t) + .6 * np.sin(2 * np.pi * 332 * t)) * np.exp(-t * 32) * .6, 1.5), 0, .03) * v
def clap(v=.8):
    d = .32; t = t_(d); e = sum(np.where(t > o, np.exp(-(t - o) * k), 0) for o, k in ((0, 180), (.011, 180), (.023, 180), (.034, 15))); return fade(nrm(bq(nz(d), 780, 6500) * e) * v, 0, .04)
def hat(v=.4, d=.06, lo=7200): t = t_(d); return fade(nrm(bq(nz(d), lo, 17000, 3) * np.exp(-t * 5.5 / d)) * v, 0, .005)
def shaker(v=.3, d=.09): t = t_(d); return nrm(bq(nz(d), 4200, 12000) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2) * v
def rim(v=.5): return nrm(modal(.07, [1720, 2460, 430], [.008, .006, .012], [1, .6, .5])) * v
def taiko(v=1.0, f=62, d=1.5): t = t_(d); y = modal(d, [f, f * 1.59, f * 2.14, f * 2.65, f * 3.16], [d * .24, d * .13, .10, .07, .05], [1, .55, .35, .25, .18], .28); n = bq(nz(d), 120, 1500) * np.exp(-t * 32); return fade(sat(nrm(y) + nrm(n) * .30, 1.8), 0, .1) * v
def tom(v=.7, f=110): return taiko(v, f, .6)
def frame(v=.5, f=92): t = t_(.5); return fade(nrm(modal(.5, [f, f * 1.6, f * 2.3], [.12, .06, .04], [1, .5, .3], .2) + .5 * nrm(bq(nz(.5), 200, 2600)) * np.exp(-t * 45)), 0, .05) * v
def crash(v=.5, d=2.4): t = t_(d); r = np.random.default_rng(5); y = modal(d, r.uniform(2200, 13500, 60), d * .22 * r.uniform(.4, 1, 60), r.uniform(.3, 1, 60)) * .25 + bq(nz(d), 3200, 16000) * np.exp(-t * 2.6); return pan(fade(nrm(y) * v, .001, .3), .1)
def revc(v=.5, d=1.2): return fade(crash(v, d)[::-1], .02, .004)
# ------------------------------------------------------------------ Indian instruments
def na(v=.7, f=294): t = t_(.5); return fade(nrm(modal(.5, [f, f * 2.0, f * 3.01, f * 4.0, f * 5.02], [.06, .15, .11, .06, .03], [.25, 1, .75, .35, .2]) + .35 * nrm(bq(nz(.5), 2200, 9000)) * np.exp(-t * 220)), 0, .05) * v                       # tabla: ring stroke
def tin(v=.6, f=294): return fade(nrm(modal(.7, [f, f * 2.0, f * 3.01], [.26, .12, .05], [1, .35, .15])), .001, .05) * v
def te(v=.5): t = t_(.10); return nrm(bq(nz(.10), 420, 3800) * np.exp(-t * 75) + .4 * modal(.10, [330, 510], [.012, .01])) * v
def ge(v=.9, f=88, up=.5, d=.55): t = t_(d); fc = f * (1 + up * np.clip(t / .16, 0, 1) ** 1.2 * np.exp(-np.maximum(t - .16, 0) * 1.5)); return fade(sat(np.sin(2 * np.pi * np.cumsum(fc) / SR) * np.exp(-t * 6.2) + .2 * nrm(bq(nz(d), 100, 900)) * np.exp(-t * 60), 1.5), .001, .06) * v                                     # bass drum with the gliding palm
def dhol(v=1.0, hi=False): t = t_(.42); return fade(sat((nrm(modal(.42, [196, 402, 611], [.06, .05, .03], [1, .7, .4])) * .8 + nrm(bq(nz(.42), 900, 6000)) * np.exp(-t * 60) * .6) if hi else (np.sin(2 * np.pi * (70 * t + 75 * (1 - np.exp(-t * 30)) / 30)) * np.exp(-t * 9) + .35 * nrm(bq(nz(.42), 150, 1800)) * np.exp(-t * 42)), 1.7), 0, .05) * v
def tanpura(f, d=4.0, v=.4):
    """long buzzing string: the bridge lets a band of overtones travel slowly downwards"""
    t = t_(d); y = np.zeros_like(t)
    for n in range(1, int(min(34, 7000 / f))): c = 3.9 - 1.1 * t / 1.2; y += np.sin(2 * np.pi * f * n * (1 + 1e-5 * n * n) * t + n * 1.7) * (.5 / n ** .8 + .9 * np.exp(-((np.log2(n) - c) / .55) ** 2) / n ** .25) * np.exp(-t * (.55 + .025 * n))
    return fade(nrm(y) * np.minimum(1, t / .012) * v, .002, .5)
def flute(seq, v=.5, breath=.10):
    """bamboo flute: one breath over many notes with slides. seq: (start, length, Hz, loudness)"""
    end = max(a + d for a, d, *_ in seq) + .25; n = int(end * SR); t = np.arange(n) / SR; k = sorted(seq); pt_, pf, at, ag = [], [], [0], [0]
    for i, (a, d, f, g) in enumerate(k): pt_ += [a + (.055 if i else 0), a + d - .02]; pf += [np.log(f)] * 2; gap = i + 1 < len(k) and k[i + 1][0] - (a + d) < .03; at += [a + .04, a + d * .5, a + d - (.01 if gap else .06), a + d + (.0 if gap else .05)]; ag += [g * .8, g, g * .8, g * .62 if gap else 0]
    f = np.exp(np.interp(t, pt_, pf)); e = np.interp(t, at, ag); e = np.convolve(e, np.hanning(1400) / np.hanning(1400).sum(), "same"); f = np.exp(np.convolve(np.pad(np.log(f), 900, "edge"), np.hanning(1801) / np.hanning(1801).sum(), "valid")); f = f * (1 + .0075 * np.sin(2 * np.pi * (4.9 * t + .15 * np.sin(1.3 * t))) * np.clip(e * 1.3, 0, 1)); ph = 2 * np.pi * np.cumsum(f) / SR; y = (np.sin(ph) + .34 * e * np.sin(2 * ph + .4) + .15 * e * np.sin(3 * ph + 1) + .05 * np.sin(4 * ph)) * e; b = bq(nz(end)[:n], 900, 5200) * e; return fade((y + breath * b / (np.abs(b).max() + 1e-9) * 3) * v, .01, .05)
# ------------------------------------------------------------------ clock and machines
def tick(p=1.0, tock=False, v=1.0): f = np.array([2150, 3420, 5230, 7100]) * p * (.80 if tock else 1); y = modal(.09, f, [.012, .009, .006, .004], [1, .7, .5, .3]); y[:len(t_(.05))] += .8 * modal(.05, [190 * p, 420 * p], [.014, .010]); return nrm(y + bq(nz(.09), 3000) * np.exp(-t_(.09) * 700) * .3) * v
def tock_big(v=1.0): y = modal(.6, [96, 171, 322, 640, 1210, 2050], [.10, .08, .05, .03, .018, .010], [1, .8, .5, .5, .5, .35], .2); return fade(sat(nrm(y) + nrm(bq(nz(.6), 1500, 7000)) * np.exp(-t_(.6) * 260) * .5, 1.6), 0, .1) * v
def clank(big=1.0, seed=0, v=1.0):
    r = np.random.default_rng(seed); f = np.sort(r.uniform(230, 5200, 16)) / big ** .5; y = modal(.9 * big, f, .05 + .34 * big * np.exp(-f / 2300), 1 / (1 + f / 1500)); y = nrm(y) * .7; c = bq(nz(.05), 900) * np.exp(-t_(.05) * 130); y[:len(c)] += c * .28; k = t_(.30); m = min(len(k), len(y)); y[:m] += (np.sin(2 * np.pi * (58 * k + 60 * (1 - np.exp(-k * 38)) / 38)) * np.exp(-k * 15) * .9)[:m]; return fade(sat(y, 1.6), 0, .05) * v
def groan(d=.5, v=.6): t = t_(d); f = 74 * (1 + .5 * t / d) * (1 + .03 * np.sin(2 * np.pi * 23 * t)); y = osc("saw", f, hi=5000); return fade(nrm(bq(y * (1 + .6 * np.sign(np.sin(2 * np.pi * 31 * t))), 160, 2600)) * np.sin(np.pi * t / d) ** .7 * v, .01, .05)
def ratchet(d=1.0, r0=12, r1=60, v=.6):
    y = np.zeros(int((d + .1) * SR)); x = 0.0; i = 0
    while x < d: k = tick(.8 + .5 * x / d, i % 2 == 1); a = int(x * SR); y[a:a + len(k)] += k[:len(y) - a] * (.5 + .5 * x / d); x += 1 / (r0 + (r1 - r0) * (x / d) ** 1.5); i += 1
    return nrm(y) * v
def servo(d=.30, v=.5): t = t_(d); f = 180 + 520 * np.sin(np.pi * t / d) ** 2; return nrm(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * .3 + bq(nz(d), 1500, 5000) * .7) * np.sin(np.pi * t / d) * v
# ------------------------------------------------------------------ air, impacts, glass, paper
def whoosh(d=.45, lo=250, hi=5200, peak=.55, p=(-.7, .7), v=.7, air=1.0):
    n = int(d * SR); x = nz(d)[:n]; t = np.arange(n) / n; e = np.where(t < peak, (t / peak) ** 2.4, ((1 - t) / (1 - peak)) ** 1.8); B = 14; ed = np.geomspace(lo, hi, B + 1); y = np.zeros(n); c = lo * (hi / lo) ** (np.sin(np.pi * np.clip(t / peak * .5, 0, 1)) * (1 - .55 * np.clip((t - peak) / (1 - peak), 0, 1)))
    for i in range(B): m = np.sqrt(ed[i] * ed[i + 1]); y += bq(x, ed[i], ed[i + 1], 1) * np.exp(-(np.log2(m / c) / .75) ** 2)
    y = nrm(y * e); s = bq(nz(d)[:n], 40, 170) * e; y = y * air + nrm(s) * .30; a = (np.interp(t, [0, 1], p) + 1) * np.pi / 4; return np.stack([y * np.cos(a), y * np.sin(a)], 1) * v
def riser(d=1.6, f0=110, up=2.0, hp=(300, 7000), v=.6, tone=.38):
    n = int(d * SR); t = np.arange(n) / n; x = nz(d)[:n]; y = np.zeros(n); B = 12; ed = np.geomspace(hp[0], 12000, B + 1); c = hp[0] * (hp[1] / hp[0]) ** t
    for i in range(B): m = np.sqrt(ed[i] * ed[i + 1]); y += bq(x, ed[i], min(ed[i + 1], 20000), 1) * np.exp(-(np.log2(m / c) / .9) ** 2)
    f = f0 * 2 ** (up * t ** 1.5); s = sum(osc("saw", f * (1 + q), hi=6000) for q in (-.005, .005)); tr = .7 + .3 * np.sign(np.sin(2 * np.pi * np.cumsum(5 + 15 * t ** 2) / SR)) * t; return (nrm(y) * .6 + nrm(s) * tone) * t ** 2.2 * tr * v
def boom(d=2.0, f0=36.0, k=1.0, v=1.0): t = t_(d); y = np.sin(2 * np.pi * (f0 * t + 120 * (1 - np.exp(-t * 24)) / 24)) * np.exp(-t * 3.4 / d) * np.minimum(1, t / .002); p = bq(nz(d), 60, 700) * np.exp(-t * 13) * .6; c = bq(nz(d), 1600, 9000) * np.exp(-t * 60) * .32; b = bq(nz(d), 30, 160) * np.exp(-t * 3.0 / d) * .45; return fade(sat(y * 1.05 + p * k + c * k + b, 1.9), 0, .1) * v
def thud(v=.8, f=70): t = t_(.5); return fade(sat(np.sin(2 * np.pi * (f * t + 60 * (1 - np.exp(-t * 40)) / 40)) * np.exp(-t * 13) + .5 * nrm(bq(nz(.5), 90, 900)) * np.exp(-t * 34), 1.6), 0, .05) * v
def braam(d=1.8, f=36.71, k=1.0, v=.8):
    t = t_(d); y = np.zeros_like(t)
    for h in (1, 2, 3):
        for dt in (-.007, -.002, .003, .008): y += osc("saw", f * h * (1 + dt), d, hi=7000, ph=R.uniform())[:len(t)] / h ** .8
    e = np.minimum(1, t / .035) * np.exp(-t * 2.3 / d); o = np.zeros_like(t)
    for lo, hi, g, q in ((40, 260, 1, 0), (260, 800, .8, 4), (800, 2400, .42, 9)): o += bq(y, lo, hi) * g * np.exp(-t * q)
    return fade(sat(nrm(o) * e, 2.6 * k), 0, .1) * v
def glassy(d=1.2, n=70, lo=2300, hi=11000, sp=.16, v=.6):
    y = np.zeros(int(d * SR))
    for _ in range(n): a = R.exponential(sp); f = R.uniform(lo, hi); k = modal(min(.35, d), [f, f * 1.47], [R.uniform(.012, .07)] * 2, [1, .4]); i = int(a * SR); m = min(len(k), len(y) - i); y[i:i + m] += k[:m] * R.uniform(.2, 1) * np.exp(-a * 3) if m > 0 else 0
    return fade(nrm(y), 0, .05) * v
def ping(f=1180, d=1.4, v=.5): return fade(nrm(modal(d, [f, f * 2.0, f * 2.98], [d * .25, d * .1, .05], [1, .25, .1])) * v, .002, .1)
def blip(f=880, d=.07, v=.4, up=1.0): t = t_(d); return fade(np.sin(2 * np.pi * np.cumsum(f * (1 + (up - 1) * t / d)) / SR) * np.exp(-t * 26) * v, .001, .01)
def ui(v=.35, k=0): return fade(nrm(modal(.05, [2300 + 260 * k, 3900, 620], [.006, .004, .010], [1, .5, .8])) * v, .0005, .008)
def pop(v=.5, f=520): t = t_(.09); return fade(np.sin(2 * np.pi * np.cumsum(f * (1 + 1.3 * np.exp(-t * 60))) / SR) * np.exp(-t * 42) * v, .001, .01)
def paper(d=.35, v=.5): t = t_(d); g = np.interp(t, np.linspace(0, d, 26), R.uniform(0, 1, 26) ** 2); return fade(nrm(bq(nz(d), 1400, 9500) * g * np.sin(np.pi * t / d) ** .6 + .6 * bq(nz(d), 250, 900) * g), .004, .05) * v
def cloth(d=.35, v=.35): t = t_(d); return fade(nrm(bq(nz(d), 320, 3600) * np.sin(np.pi * t / d) ** 1.6 * np.interp(t, np.linspace(0, d, 14), R.uniform(.4, 1, 14))), .01, .06) * v
def step(v=.6, side=0): t = t_(.22); y = sat(np.sin(2 * np.pi * (84 * t + 40 * (1 - np.exp(-t * 60)) / 60)) * np.exp(-t * 34) + .55 * nrm(bq(nz(.22), 380, 3200)) * np.exp(-t * 70), 1.4); s = bq(nz(.22), 1600, 6500) * np.exp(-np.abs(t - .07) * 60); return fade(nrm(y + .18 * nrm(s)), 0, .04) * v
def scribble(d=.5, v=.4): t = t_(d); return fade(nrm(bq(nz(d), 1800, 7500) * (.35 + .65 * np.abs(np.sin(2 * np.pi * 7.5 * t + 2 * np.sin(9 * t)))) ** 2), .01, .05) * v
def crackle(d=1.0, rate=60, lo=900, hi=9000, v=.5):
    y = np.zeros(int((d + .05) * SR))
    for a in np.sort(R.uniform(0, d, int(rate * d))): k = bq(nz(.018), lo, hi) * np.exp(-t_(.018) * 260) * R.uniform(.1, 1) ** 2; i = int(a * SR); y[i:i + len(k)] += k[:len(y) - i]
    return nrm(y) * v
def firework(v=.8, far=.5, seed=None):
    """launch thump far away, burst, echo from the houses, crackling"""
    d = 2.6; t = t_(d); y = boom(1.2, 52, 1.0) * .9; o = np.zeros(len(t)); o[:len(y)] += y; c = crackle(1.6, R.uniform(30, 90), 1400, 9000, .35); i = int(.14 * SR); o[i:i + len(c)] += c[:len(o) - i] * np.exp(-np.arange(len(c[:len(o) - i])) / SR * 1.6); e = int(R.uniform(.16, .30) * SR); o[e:] += .35 * bq(o, None, 900)[:-e]; return fade(bq(o, None, 11000 * (1 - far) + 1300), 0, .2) * v
def tonebed(f=55, d=4.0, v=.25): t = t_(d); return fade((np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 1.498 * t + 1)) * (.8 + .2 * np.sin(2 * np.pi * .2 * t)) * v, .5, .8)
def heartbeat(v=.9): a, b = thud(1, 52), thud(.62, 46); y = np.zeros(int(.95 * SR)); y[:len(a)] += a; i = int(.27 * SR); y[i:i + len(b)] += b; return bq(y, None, 420) * v
def chirp(seed=0, d=.5, v=.25): r = np.random.default_rng(seed); t = t_(d); f = r.uniform(1400, 2600) * (1 + .5 * np.sin(2 * np.pi * r.uniform(2, 7) * t + r.uniform(0, 6))); return fade(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d) ** 2 * v, .01, .05)
def cheer(d=3.0, v=.6, a=.25, r=1.2, bright=1.0, dens=60):
    """a large crowd: hundreds of moving voices, drawn from vowels with their own pitch, and wide air"""
    n = int(d * SR); t = np.arange(n) / SR; y = np.zeros((n, 2))
    for i in range(dens):
        f = R.uniform(170, 520); s = R.uniform(0, d * .8); L = R.uniform(.5, 1.6); m = int(L * SR); k = int(s * SR); q = np.arange(m) / SR; g = osc("saw", f * (1 + .22 * np.sin(np.pi * q / L) + .012 * np.sin(2 * np.pi * 5.5 * q + i)), hi=7000, ph=R.uniform()) + .5 * R.normal(size=m); c = R.uniform(.8, 1.25); w = (bq(g, 560 * c, 820 * c) + .6 * bq(g, 980 * c, 1400 * c) + .25 * bq(g, 2300, 3200)) * np.sin(np.pi * q / L) ** .8; e = min(m, n - k); y[k:k + e] += pan(w[:e], R.uniform(-.95, .95)) * R.uniform(.3, 1)
    w = np.stack([bq(nz(d)[:n], 450, 2600 * bright), bq(nz(d)[:n], 450, 2600 * bright)], 1); y = y / (np.abs(y).max() + 1e-9) + .32 * w / (np.abs(w).max() + 1e-9); return y / (np.abs(y).max() + 1e-9) * v * adsr(n, a, 9, 1, r)[:, None]
def tape_stop(x, d=.5):
    """the sound slows down until it stands still"""
    n = int(d * SR); v = np.linspace(1, 0, n) ** 1.3; q = np.cumsum(v); i = np.minimum(q.astype(int), len(x) - 2); g = (q - i)[:, None] if x.ndim == 2 else q - i; y = x[i] * (1 - g) + x[i + 1] * g; e = np.linspace(1, 0, n) ** .5; return y * (e[:, None] if y.ndim == 2 else e)
def ir(d, damp, seed): r = np.random.default_rng(seed); t = t_(d); y = np.stack([bq(r.normal(size=len(t)), 160, damp) * np.exp(-6.2 * t / d) for _ in (0, 1)], 1); y[:int(.012 * SR)] *= np.linspace(0, 1, int(.012 * SR))[:, None]; return y / np.sqrt((y ** 2).sum(0))
