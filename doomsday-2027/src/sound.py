"""Every sound in the film, synthesised here (no samples, no song). Events are read from the timeline, so they follow the cut when it is re-timed.
Writes output/stems/{SFX,TONES,MUSIC_empty}.wav and renders/mix.wav (about -14 LUFS, true peak under -1 dBTP)."""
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
S = TL.SLOTS; T = [sec(s["b"]) for s in S]; Q = sec(1) - sec(0)
SIL0, SIL1 = sec(50), sec(52)
for s, t in zip(S, T):
    b = s["b"]; p = float(R.uniform(-.35, .35))
    if b >= 50: continue
    y, g = voice(s); mo = 1.75 if 12 <= b < 22 or 36 <= b < 44 else 1.0; FX.add(y, t, g * (.42 + .62 * s["imp"]) * mo, p, .10, .25)
    if s["imp"] >= .9: FX.add(boom(1.5, 38, .9), t, .62 * min(1.25, s["imp"]), 0, .16, .10); FX.add(clank(1.2, s["i"] + 40), t, .30, -p, .16, .2)
    if s["imp"] >= 1.2: FX.add(plate(2.6, 55, s["i"]), t, .42, 0, .3); TN.add(braam(1.7, 36.71 if b < 30 else 32.7), t, .40, 0, .22)
    if s["tr"]:
        nm, db, k = s["tr"]; d = sec(b + db) - t
        if nm == "whip": sg = -np.sign((k.get("d") or (1, 0))[0] or 1); FX.add(whoosh(.46, 300, 6200, .52, (-.9 * sg, .9 * sg)), t - .24, .85, 0, .08)
        if nm == "punch": FX.add(whoosh(.40, 180, 4200, .80, (-.2, .2)), t - .32, .8, 0, .1); 
        if nm == "spin": FX.add(whoosh(.50, 220, 5000, .5, (.9, -.9)), t - .25, .8, 0, .1)
        if nm == "wave": FX.add(wavefx(1.0), t - .02, .85, 0, .25)
        if nm == "ink": FX.add(ink(.55), t - .04, .75, .2, .1, .1)
        if nm == "paper": FX.add(tear(.62), t - .03, .95, -.1, .06, .15)
        if nm == "portal": FX.add(wavefx(.8), t - .05, .5, 0, .2); FX.add(servo(.55), t - .02, .35, .2, .1, .2); FX.add(clank(1.0, 9), t + d, .5, 0, .2)
        if nm == "shatter": FX.add(glassy(1.7, 150, 1500, 11000, .20), t, .95, 0, .22, .15); FX.add(glassy(1.3, 70, 900, 5000, .12), t + .03, .5, .4, .2); FX.add(boom(1.6, 40), t, .75, 0, .2)
# ---- the clock that never stops: tick and tock on the beat grid, louder when the picture shows it
for h in range(0, 100):
    b = h / 2; t = sec(b); q = 1.0 if b < 4 or 44 <= b < 50 else .55 if (12 <= b < 24 or 36 <= b < 41) else .72; FX.add(tick(1.0, h % 2 == 1), t, .30 * q * (1 if h % 2 == 0 else .7), -.25 if h % 2 else .25, .10, .30)
    if (12 <= b < 22) or (36 <= b < 40): FX.add(tick(1.5), sec(b + .25), .13, .5, 0, .3); FX.add(tick(1.5, True), sec(b + .375), .08, -.5, 0, .3)
for b in np.arange(4, 50, 1.0): # a low pulse under the machine
    q = t_(.34); y = np.sin(2 * np.pi * (43 * q + 38 * (1 - np.exp(-q * 45)) / 45)) * np.exp(-q * 11); FX.add(y, sec(b), .34 if b < 12 else .72 if b < 22 else .40 if b < 36 else .75 if b < 44 else .5); 
    if b % 4 == 3: FX.add(y, sec(b + .75), .28)
    if 12 <= b < 22 or 36 <= b < 40: FX.add(y, sec(b + (.75 if b % 2 else .5)), .42); c = bq(nz(.09), 5200) * np.exp(-t_(.09) * 60); FX.add(nrm(c), sec(b + .5), .13, .3, .05, .2); FX.add(clank(.45, int(b) % 3 + 200), sec(b + .5), .24, -.3, .08, .25)
# ---- 1. hook
FX.add(rev(plate(1.3, 80, 5)), sec(1.0) - 1.3 - .28 + .30, .30, 0, .2); FX.add(whoosh(.66, 120, 7000, .62, (0, 0)), .02, .90, 0, .15); FX.add(clank(1.5, 3), sec(1.0) - .035, .55, 0, .2); FX.add(servo(.16), sec(1.0) + .02, .4, 0, 0, .2); FX.add(clank(1.7, 4), sec(1.17), .95, 0, .2, .2); FX.add(boom(1.8, 36), sec(1.17), .85, 0, .2); FX.add(tick(.7), sec(1.75), .9, .3, .15, .4)
FX.add(plate(3.0, 49, 8), sec(3.25), .55, 0, .3); FX.add(clank(1.2, 14), sec(3.43), .6, 0, .2, .2)
# ---- 2. arrival: the street, footsteps of something very large, then the ground lets go
for b, g in ((4.0, .5), (4.75, .55), (5.5, .5), (6.25, .6), (7.0, .6)): FX.add(boom(1.0, 30, .25), sec(b), g, 0, .25)
FX.add(clank(1.6, 21), sec(4.25), .5, 0, .25, .1); FX.add(plate(2.2, 73, 22), sec(6.06), .5, 0, .3); FX.add(riser(1.1, 73.4, 1.4), sec(8) - 1.1, .55, 0, .1); FX.add(rubble(2.2, 130), sec(8.0), .85, 0, .2, .1); FX.add(rubble(1.8, 90), sec(10.0), .75, .1, .2); FX.add(zap(.5), sec(8.05), .4, -.3, .1); FX.add(zap(.4), sec(10.1), .4, .4, .1)
FX.add(rev(boom(1.1, 40, .4)), sec(12) - 1.1, .5, 0, .1)
# ---- 3. every reality
FX.add(clank(1.3, 31), sec(16.2), .55, 0, .2, .1); FX.add(riser(.9, 146.8, 1.0, (600, 9000)), sec(22) - .9, .5, 0, .1); FX.add(plate(3.4, 36.7, 33), sec(22.0), .62, 0, .4); TN.add(braam(2.0, 36.71, .8), sec(22), .30, 0, .3)
# ---- 4. incursion
n = int((sec(30) - sec(24)) * SR); x = np.cumsum(R.normal(size=n)); x = bq(bq(x, 24), None, 120); e = np.linspace(.15, 1, n) ** 1.5; FX.add(nrm(x) * e * np.minimum(1, np.arange(n)[::-1] / (.2 * SR)), sec(24), .85, 0, .05)
for b in (25.1, 25.55, 25.8, 26.9, 27.1, 27.3, 28.2, 28.6): FX.add(zap(R.uniform(.2, .45)), sec(b), .42, R.uniform(-.7, .7), .2)
FX.add(riser(sec(28) - sec(25.75), 55, 1.7), sec(25.75), .72, 0, .15); FX.add(boom(2.6, 29, 1.2), sec(28), 1.05, 0, .35); FX.add(rubble(2.4, 150, 45, 700), sec(28), .9, 0, .25); FX.add(plate(3.0, 41, 44), sec(28), .5, 0, .3); FX.add(clank(1.4, 50), sec(29.0), .5, .2, .1)
for b, g in ((30.1, .7), (30.45, .4), (30.75, .5), (31.0, .45), (31.25, .6), (31.5, .7)): FX.add(glassy(.5, 18, 700, 5200, .04), sec(b), g * .7, R.uniform(-.5, .5), .2); FX.add(rubble(.4, 14, 120, 1400), sec(b), g * .7, R.uniform(-.4, .4), .1)
FX.add(riser(sec(31.75) - sec(30.1), 65, 2.0), sec(30.1), .55, 0, .1)
# ---- 5. mortal, king, god
FX.add(glassy(1.3, 90, 1800, 9000, .14), sec(32.5), .8, 0, .2); FX.add(boom(1.4, 44, .8), sec(32.5), .8, 0, .2); FX.add(clank(1.1, 60), sec(32.27), .45, 0, .2); q = t_(.8); FX.add(nrm(bq(nz(.8), 3000, 9000) * np.exp(-q * 4)), sec(32.52), .25, .2, .1)
FX.add(clank(1.8, 61), sec(34.0), .8, 0, .25, .1); FX.add(nrm(modal(2.0, [294, 587, 883, 1475, 2210, 3300], [1.0, .8, .6, .4, .3, .2], [1, .9, .7, .5, .4, .3])), sec(34.0), .32, 0, .3); FX.add(boom(1.4, 42, .8), sec(34.0), .8, 0, .2); FX.add(riser(.7, 98, 1.2), sec(34.5) - .7, .5, 0, .1)
FX.add(boom(3.0, 27.5, 1.2), sec(34.5), 1.1, 0, .4); FX.add(plate(3.6, 32.7, 66), sec(34.5), .7, 0, .45); TN.add(braam(2.6, 32.70, 1.1), sec(34.5), .55, 0, .35)
FX.add(riser(1.0, 130, 1.0, (500, 9000)), sec(40) - 1.0, .55, 0, .1); FX.add(plate(3.0, 36.7, 67), sec(40), .6, 0, .4); FX.add(riser(sec(44) - sec(41.75), 73.4, 2.2), sec(41.75), .75, 0, .12)
# ---- 6. three, two, one
for k, b in enumerate((44, 46, 48)): FX.add(servo(.16), sec(b), .45, 0, 0, .2); FX.add(clank(1.9 + .2 * k, 80 + k), sec(b + .17), 1.0, 0, .3, .2); FX.add(boom(2.0, 34 - 2 * k, 1.0), sec(b + .17), .95 + .08 * k, 0, .3); FX.add(clank(1.5, 90 + k), sec(b + .75), .75, 0, .25); FX.add(boom(1.3, 40, .8), sec(b + .75), .6, 0, .2); TN.add(braam(1.5, [36.71, 34.65, 32.70][k], 1 + .1 * k), sec(b + .17), .34 + .06 * k, 0, .3)
FX.add(whoosh(.55, 300, 7000, .9, (-.9, .9)), sec(45.95) - .55, .7, 0, .1); FX.add(boom(1.8, 30, 1.2), sec(47.55), .95, 0, .3); FX.add(rubble(1.0, 70), sec(47.55), .7, 0, .2); FX.add(riser(sec(50) - sec(48.4), 98, 2.6, (300, 10000)), sec(48.4), .8, 0, .05); FX.add(clank(2.2, 99), sec(49.75), .9, 0, .1, .1); 
# ---- 7. nothing: air leaves the room, then only the machine turning over, far away
d = SIL1 - SIL0; q = t_(d); QT.add(bq(np.sin(2 * np.pi * 5230 * q), None, 9000) * np.minimum(1, q / .3) * np.minimum(1, (d - q) / .2), SIL0, .0045); z = clank(1.6, 101); QT.add(bq(z, None, 420), sec(50.5), .20, 0, .0); QT.add(bq(servo(.4), None, 600), sec(50.42), .05); 
for b in (51.45, 51.62, 51.78, 51.9): QT.add(bq(rubble(.25, 8, 90, 600), None, 900), sec(b), .10 + .10 * (b - 51.4), R.uniform(-.3, .3))
QT.add(rev(plate(.62, 90, 12)) * .8, SIL1 - .62, .42); QT.add(whoosh(.35, 200, 5000, .97, (0, 0)), SIL1 - .345, .35)
# ---- 8. the last world: impact, orbit, every slab locking, water, air, light
H0 = sec(52); W = json.load(open(f"{ROOT}/data/world_motion.json")); FX.add(boom(3.6, 26, 1.4), H0, 1.25, 0, .5); FX.add(glassy(2.4, 200, 700, 9000, .30), H0, .75, 0, .3); FX.add(rubble(2.6, 190, 40, 900), H0, .95, 0, .3); FX.add(plate(4.2, 29, 120), H0, .8, 0, .5); FX.add(clank(2.6, 121), H0, .8, 0, .3); TN.add(braam(3.0, 27.5, 1.2), H0, .55, 0, .4)
HK = (sec(64) - sec(52)) / 7.2; L = np.array(W["locks"]) * HK; 
for i, l in enumerate(L):
    big = 1.0 if l < 2.15 * HK else .5; r = np.random.default_rng(500 + i); k = t_(.5); f = r.uniform(44, 78); y = np.sin(2 * np.pi * (f * k + 46 * (1 - np.exp(-k * 40)) / 40)) * np.exp(-k * 10) + nrm(bq(nz(.5), 150, 1600) * np.exp(-k * 26)) * .5; FX.add(nrm(y), H0 + l, .62 * big, r.uniform(-.7, .7), .22, .12); FX.add(clank(.8, 500 + i), H0 + l, .16 * big, r.uniform(-.7, .7), .3); FX.add(whoosh(.42, 160, 2600, .92, (r.uniform(-.9, .9), 0)), H0 + l - .40, .20 * big + .04, 0, .1)
for u, p in ((.75, -.8), (1.15, .8), (1.6, -.6), (2.2, .6), (2.8, -.4)): FX.add(whoosh(.8, 90, 1500, .5, (p, -p)), H0 + u, .42, 0, .2)
q = t_(2.6); FX.add(nrm(bq(nz(2.6), 120, 2600) * np.sin(np.pi * q / 2.6) ** 1.6), H0 + 2.7, .30, 0, .25); FX.add(plate(3.4, 36.7, 130), H0 + 3.74, .50, 0, .5); FX.add(boom(2.2, 32, .5), H0 + 3.74, .70, 0, .35)
FX.add(boom(2.4, 30, .7), sec(60.25), .85, 0, .4); FX.add(plate(3.2, 43.65, 131), sec(60.25), .45, 0, .45); 
for i in range(24): FX.add(tick(float(R.uniform(1.3, 2.1))), sec(61.6) + i * .038, .035, float(R.uniform(-.4, .4)), 0, .2)
# ---- tones: a drone that opens the film exactly as it closes, and a chord that comes up with the new world
def pad(fs, d, a, r, bright=900): 
    t = t_(d); y = np.zeros((len(t), 2))
    for f in fs:
        for ch in (0, 1):
            for dt in (-.0025, .0011, .003): y[:, ch] += np.sin(2 * np.pi * f * (1 + dt * (1 if ch else -1)) * t + R.uniform(0, 6.28) + .6 * np.sin(2 * np.pi * f * t)) / (f / 60) ** .45
    y = np.stack([bq(y[:, c], 30, bright) for c in (0, 1)], 1); e = np.clip(t / a, 0, 1) ** 1.5 * np.clip((d - t) / r, 0, 1) ** 1.2; return y / np.abs(y).max() * e[:, None]
TN.add(pad([36.71, 73.42, 110.0, 146.8], sec(12) + .2, .01, .8, 500), 0, .20, hall=.1); TN.add(pad([36.71, 73.42, 87.31, 110.0], sec(12.3), .6, .6, 700), sec(12), .17, hall=.1); TN.add(pad([34.65, 69.3, 103.8, 138.6], sec(8.2), .5, .4, 900), sec(24), .24, hall=.1); TN.add(pad([32.7, 65.41, 98.0, 130.8, 155.6], sec(18), .3, .1, 1300), sec(32), .22, hall=.1)
TN.add(pad([36.71, 73.42, 110, 146.83, 220, 293.66, 369.99], D - H0 - .9, 3.2, .001 + .9, 2600), H0 + .9, .40, hall=.35); TN.add(pad([146.83, 220, 293.66, 440, 587.33, 739.99], D - H0 - 4.0, 2.0, 1.2, 5000), H0 + 4.0, .20, hall=.4); TN.add(pad([36.71, 73.42, 110.0, 146.8], 2.2, 1.6, .01, 500), D - 2.2, .20, hall=.0)
# ------------------------------------------------------------------ rooms, mix, master
def ir(d, damp, seed): r = np.random.default_rng(seed); t = t_(d); y = np.stack([bq(r.normal(size=len(t)), 160, damp) * np.exp(-6.2 * t / d) for _ in (0, 1)], 1); y[:int(.012 * SR)] *= np.linspace(0, 1, int(.012 * SR))[:, None]; return y / np.sqrt((y ** 2).sum(0))
def wet(s): return s.x + np.stack([fftconvolve(s.hall[:, c], ir(2.9, 5200, 1)[:, c])[:len(s.x)] * .9 + fftconvolve(s.plate[:, c], ir(.75, 9000, 2)[:, c])[:len(s.x)] * .8 for c in (0, 1)], 1)
fx, tn = wet(FX), wet(TN)
i0, i1 = PAD + int(SIL0 * SR), PAD + int(SIL1 * SR); g = np.ones(len(fx)); r = int(.018 * SR); g[i0 - r:i0] = np.linspace(1, 0, r) ** 2
g[i0:i1] = 0; fx = fx * g[:, None] + wet(QT); tn = tn * g[:, None]  # nothing from before the cut may ring inside the silence
def wrap(x): y = x[PAD:PAD + N].copy(); e = x[PAD + N:PAD + N + int(1.0 * SR)]; y[:len(e)] += e * np.linspace(1, 0, len(e))[:, None] * .8; h = x[:PAD][-int(.3 * SR):]; y[-len(h):] += h; return y   # what rings over the end comes back at the start: the loop has no seam
fx, tn = wrap(fx), wrap(tn); lv = np.abs(fx).max(1); k = np.exp(-1 / (.16 * SR)); 
from numba import njit
@njit
def follow(x, k): 
    e = 0.0; o = np.empty_like(x)
    for i in range(len(x)): e = max(x[i], e * k); o[i] = e
    return o
@njit
def limit(x, c, look, rel):
    n = len(x); g = np.ones(n); cur = 1.0; o = np.empty(n)
    for i in range(n): m = max(abs(x[i, 0]), abs(x[i, 1])); g[i] = min(1.0, c / m) if m > 0 else 1.0
    lo = np.ones(n); dq = np.empty(n, np.int64); h = 0; t = 0
    for i in range(n):
        while t > h and g[dq[t - 1]] >= g[i]: t -= 1
        dq[t] = i; t += 1
        while dq[h] <= i - look: h += 1
        lo[i] = g[dq[h]]
    for i in range(n): cur = min(lo[i], cur + (1 - cur) * rel); o[i] = cur
    return o
duck = 1 - .55 * np.clip(follow(lv, k), 0, 1); tn = tn * duck[:, None]
def master(x, target=-14.0, ceil=-1.25):
    x = np.stack([bq(x[:, c], 24) - .42 * bq(x[:, c], None, 62, 1) + .55 * bq(x[:, c], 1300, None, 1) for c in (0, 1)], 1); m = \
        pyln.Meter(SR); g = 10 ** ((target - m.integrated_loudness(x)) / 20)
    for _ in range(5):
        y = np.tanh(x * g * .9) / .9 * 1.0; u = resample_poly(y, 4, 1, axis=0); look = int(.0015 * SR * 4); q = limit(np.ascontiguousarray(u), 10 ** (ceil / 20), look, 1 / (.09 * SR * 4)); sm_ = np.convolve(q, np.hanning(look) / np.hanning(look).sum(), "same"); v = np.minimum(sm_, q) if False else sm_; pad_ = look // 2; v = np.concatenate([v[pad_:], np.repeat(v[-1:], pad_)]) if False else v; z = resample_poly(u * np.minimum(v, q)[:, None], 1, 4, axis=0)[:len(x)]; l = m.integrated_loudness(z); 
        if abs(l - target) < .15: break
        g *= 10 ** ((target - l) / 20)
    return z, l, g
if __name__ == "__main__":
    os.makedirs(f"{ROOT}/output/stems", exist_ok=True); mix, l, g = master(fx + tn); tp = 20 * np.log10(np.abs(resample_poly(mix, 8, 1, axis=0)).max()); print(f"mix {len(mix) / SR:.3f} s  {l:.2f} LUFS  true peak {tp:.2f} dBTP  gain {20 * np.log10(g):.1f} dB"); sf.write(f"{ROOT}/renders/mix.wav", mix, SR, subtype="PCM_24"); s0, s1 = int(SIL0 * SR), int(SIL1 * SR); db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); print("section levels (dB RMS):", " ".join(f"b{b}:{db(mix[int(sec(b) * SR):int(sec(b + 2) * SR)]):.0f}" for b in range(0, 64, 2))); print("black", round(db(mix[s0:s0 + int(.18 * SR)]), 1))
    p = max(np.abs(fx * g).max(), np.abs(tn * g).max(), 1); sf.write(f"{ROOT}/output/stems/SFX.wav", fx * g / p * .89, SR, subtype="PCM_24"); sf.write(f"{ROOT}/output/stems/TONES.wav", tn * g / p * .89, SR, subtype="PCM_24"); sf.write(f"{ROOT}/output/stems/MUSIC_empty.wav", np.zeros((N, 2)), SR, subtype="PCM_24")
