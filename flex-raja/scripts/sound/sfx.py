"""Every sound effect of FLEX RAJA, synthesised here from noise, sines and filters. No samples, no libraries of recordings.
from sfx import make;  make("chappal_hit") -> (n, 2) float array at 48 kHz.  Run directly to write audio/sfx/*.wav."""
import numpy as np, scipy.signal as ss, zlib
SR = 48000
def rng(n): return np.random.default_rng(zlib.crc32(str(n).encode()))
def T(d): return np.arange(int(d * SR)) / SR
def noise(d, s): return rng(s).standard_normal(int(d * SR))
def filt(x, lo=None, hi=None, o=2):
    if lo and hi: return ss.sosfilt(ss.butter(o, [lo, min(hi, 23000)], "bp", fs=SR, output="sos"), x)
    return ss.sosfilt(ss.butter(o, lo or hi, "hp" if lo else "lp", fs=SR, output="sos"), x)
def res(x, f, q): b, a = ss.iirpeak(f, q, fs=SR); return ss.lfilter(b, a, x)
def dec(d, tau, att=0.001): t = T(d); return np.minimum(t / att, 1) * np.exp(-t / tau)
def sweep(d, f0, f1, k=1.0): t = T(d); f = f0 * (f1 / f0) ** ((t / d) ** k); return np.sin(2 * np.pi * np.cumsum(f) / SR)
def hump(d, p=0.5, w=2): t = T(d) / d; return np.clip(np.where(t < p, t / p, (1 - t) / (1 - p)), 0, 1) ** w
def movebp(x, f0, f1, bw=0.6, n=24):
    out = np.zeros(len(x)); L = len(x) // n + 1; win = np.hanning(2 * L)
    for i in range(-1, n): # overlapping windows, each with its own band: a filter that travels
        a = i * L; s0, s1 = max(a, 0), min(a + 2 * L, len(x))
        if s1 <= s0: continue
        f = f0 * (f1 / f0) ** np.clip((i + 1) / n, 0, 1); y = filt(x[s0:s1], f * (1 - bw / 2), f * (1 + bw / 2)); out[s0:s1] += y * win[s0 - a:s1 - a]
    return out
def put(y, x, t, g=1.0):
    i = int(t * SR); n = min(len(x), len(y) - i)
    if n > 0 and i >= 0: y[i:i + n] += x[:n] * g
    return y
def mix(*xs): y = np.zeros(max(map(len, xs))); [put(y, x, 0) for x in xs]; return y
def modes(d, fs, taus, gs, s=0): t = T(d); r = rng(s); return sum(g * np.sin(2 * np.pi * f * t + r.uniform(0, 6)) * np.exp(-t / u) for f, u, g in zip(fs, taus, gs))
def click(d=0.02, f=2500, s=1): return filt(noise(d, s), f * 0.6, f * 1.6) * dec(d, d / 5, 0.0003)
def thud(d, f0, f1, tau, s=1, n=0.3): return sweep(d, f0, f1, 0.5) * dec(d, tau) + n * filt(noise(d, s), None, 900) * dec(d, tau * 0.4)
def st(x, pan=0.0, wide=0.0, s=5):
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4); y = np.stack([x * l, x * r], 1) * 1.2
    if wide: d = int(0.011 * SR); z = np.zeros(len(x)); z[d:] = filt(x, 300)[:-d]; y[:, 0] += z * wide * 0.5; y[:, 1] -= z * wide * 0.5
    return y
def room(x, d=0.6, wet=0.2, s=9, lo=250, hi=6000, pre=0.012):
    """Small synthetic room: decaying stereo noise."""
    x = x if x.ndim == 2 else st(x); n = int(d * SR); p = int(pre * SR); out = np.zeros((len(x) + n + p, 2)); out[:len(x)] = x
    for c in (0, 1): ir = filt(noise(d, s + c), lo, hi) * np.exp(-T(d) / (d / 5)); ir /= np.sqrt(np.sum(ir ** 2)); w = ss.fftconvolve(x[:, c], ir); out[p:p + len(w), c] += w * wet
    return out
def paper(d, s, n=30, lo=1500, hi=9000):
    r = rng(s); y = np.zeros(int(d * SR))
    for _ in range(n): put(y, filt(r.standard_normal(int(r.uniform(0.004, 0.03) * SR)), lo, hi) * 1.0, r.uniform(0, d * 0.8), r.uniform(0.2, 1))
    return y
def splat(d, s, f=700): return movebp(noise(d, s), f * 2.4, f * 0.6, 1.0) * dec(d, d / 6) + 0.5 * sweep(d, f, f * 0.4, 0.4) * dec(d, d / 9)
def slap(s, f=1500, body=190): d = 0.22; return filt(noise(d, s), f * 0.5, f * 3) * dec(d, 0.014, 0.0004) * 1.4 + thud(d, body, body * 0.55, 0.05, s, 0.4) * 0.9
def flower(s): d = 0.09; r = rng(s); return filt(noise(d, s), 350, 1900) * dec(d, 0.013) + 0.35 * sweep(d, r.uniform(320, 520), 180, 0.5) * dec(d, 0.02)
def ring_key(f, d, s): return modes(d, [f, f * 2.76, f * 5.4, f * 8.9], [0.25, 0.14, 0.07, 0.03], [1, 0.5, 0.3, 0.2], s)
F = {}
def fx(f): F[f.__name__] = f; return f
@fx
def drop_fall(): d = 0.42; return st(sweep(d, 2100, 520, 1.3) * hump(d, 0.3, 1.5) * 0.28 * (1 + 0.15 * np.sin(2 * np.pi * 22 * T(d))))
@fx
def drop_splat(): d = 0.3; y = splat(d, 21, 620); put(y, sweep(0.09, 420, 1500, 1.6) * dec(0.09, 0.025), 0.035, 0.6); return room(st(y), 0.4, 0.18)
@fx
def glass_rub():
    d = 0.75; y = np.zeros(int(d * SR))
    for i in range(3): e = T(0.2); q = sweep(0.2, 1500 + 160 * i, 2300 + 200 * i, 0.8); q = np.tanh(q * 3 + 0.7 * np.sin(2 * np.pi * 95 * e)) * hump(0.2, 0.6, 1.5); put(y, filt(q, 1100, 5200) * 0.4 + filt(noise(0.2, i), 2600, 7000) * hump(0.2) * 0.12, 0.04 + 0.23 * i)
    return st(y, -0.2) * 0.45
@fx
def frame_creak():
    d = 0.4; r = rng(5); y = np.zeros(int(d * SR)); t = 0.0
    while t < d - 0.03: put(y, res(r.standard_normal(int(0.03 * SR)), 480 + 260 * t / d, 9) * dec(0.03, 0.006), t, 1.0); t += 0.007 + 0.012 * r.random() * (1 - t / d)
    return room(st(y * 2.0, 0.2), 0.4, 0.2)
@fx
def plates():
    d = 0.42; y = np.zeros(int(d * SR))
    for i in range(4): put(y, mix(ring_key([620, 760, 540, 880][i], 0.2, i) * 0.35, click(0.02, 3000, i)), 0.055 * i, 0.9)
    return room(st(y + filt(noise(d, 8), 60, 160) * hump(d, 0.8) * 0.8, 0, 0.6), 0.4, 0.18)
@fx
def reverse_click(): d = 0.09; x = (click(0.05, 1800, 3) + 0.0); y = np.zeros(int(d * SR)); put(y, x[::-1], 0.0, 1.2); put(y, click(0.03, 4200, 4), 0.05, 0.9); return st(y, 0, 0.5)
@fx
def frame_burst():
    d = 1.1; y = put(np.zeros(int(d * SR)), thud(0.5, 170, 42, 0.13, 3, 0.8), 0, 1.5); put(y, splat(0.5, 6, 900), 0.0, 1.1); r = rng(12)
    for i in range(16): f = r.uniform(280, 760); put(y, mix(modes(0.14, [f, f * 2.3], [0.03, 0.015], [1, 0.6], i), click(0.02, f * 3, i) * 0.8), r.uniform(0, 0.35), r.uniform(0.3, 0.8)) # wood splinters
    for i in range(18): f = r.uniform(3200, 8200); put(y, ring_key(f, 0.25, i + 40), r.uniform(0.0, 0.55), r.uniform(0.05, 0.2)) # glass
    put(y, paper(0.6, 15, 40), 0.02, 0.7); return room(st(y, 0, 0.8), 0.9, 0.25)
@fx
def marigold_patter():
    d = 1.0; y = np.zeros((int(d * SR), 2)); r = rng(77); t = 0.0
    for i in range(22): q = st(flower(i), r.uniform(-0.8, 0.8)) * r.uniform(0.35, 1); j = int(t * SR); y[j:j + len(q)] += q[:max(0, len(y) - j)]; t += r.uniform(0.012, 0.06)
    return room(y, 0.5, 0.18)
@fx
def head_thud(): y = thud(0.3, 230, 70, 0.07, 4, 0.7); put(y, modes(0.12, [410, 690], [0.03, 0.02], [1, 0.5]), 0, 0.7); return room(st(y * 1.1, -0.1), 0.6, 0.22)
@fx
def paper_snap(): d = 0.4; y = put(np.zeros(int(d * SR)), filt(noise(0.05, 7), 900, 9500) * dec(0.05, 0.009, 0.0003), 0, 2.2); put(y, thud(0.2, 300, 90, 0.03), 0, 0.8); put(y, paper(0.3, 8, 14), 0.03, 0.4); return room(st(y, 0, 0.6), 0.5, 0.2)
@fx
def land(): y = put(np.zeros(int(0.5 * SR)), thud(0.3, 150, 48, 0.08, 2, 0.6), 0, 1.3); put(y, thud(0.3, 170, 55, 0.06, 5, 0.7), 0.05, 0.9); put(y, filt(noise(0.2, 6), 1200, 5000) * hump(0.2, 0.2), 0.06, 0.12); return room(st(y), 0.6, 0.18)
@fx
def chappal_lift(): d = 0.34; y = movebp(noise(d, 31), 380, 1500, 0.9) * hump(d, 0.7, 2) * 1.3; put(y, click(0.03, 900, 6), 0.27, 0.5); return st(y, 0.25)
@fx
def chappal_hit(): y = np.zeros(int(0.5 * SR)); put(y, slap(41, 1350, 170), 0, 1.6); put(y, filt(noise(0.12, 5), 300, 900) * dec(0.12, 0.03), 0.012, 0.9); return room(st(y, -0.1, 0.4), 0.8, 0.32)
@fx
def nudge(): y = thud(0.16, 190, 90, 0.03, 9, 0.9); put(y, filt(noise(0.12, 4), 700, 3200) * hump(0.12, 0.3), 0, 0.35); return st(y * 0.8, 0.2)
@fx
def ticket_punch():
    y = np.zeros(int(0.34 * SR)); put(y, mix(modes(0.12, [1450, 2320, 3900], [0.02, 0.014, 0.01], [1, 0.8, 0.5], 1), click(0.02, 2600, 2) * 1.5), 0); put(y, mix(click(0.03, 1200, 3), thud(0.1, 260, 120, 0.02) * 0.9), 0.045, 1.4); put(y, modes(0.2, [5200, 6900], [0.05, 0.04], [0.3, 0.2], 4), 0.047, 0.6); return room(st(y), 0.3, 0.14)
@fx
def camera_flash():
    d = 1.5; y = np.zeros(int(d * SR)); put(y, click(0.02, 3800, 8), 0, 1.6); put(y, filt(noise(0.09, 9), 1500, 12000) * dec(0.09, 0.02), 0.012, 1.1); put(y, sweep(1.3, 3100, 9200, 0.7) * hump(1.3, 0.2, 1) * 0.05, 0.12); put(y, click(0.03, 1100, 12), 0.09, 0.7); return room(st(y), 0.5, 0.15)
@fx
def rod_whoosh(): d = 0.2; return st(movebp(noise(d, 51), 260, 1500, 0.8) * hump(d, 0.75, 2) * 1.8, 0.5)
@fx
def rod_hit():
    d = 1.3; y = np.zeros(int(d * SR)); put(y, thud(0.3, 210, 60, 0.06, 7, 0.9), 0, 1.7); put(y, modes(1.2, [386, 1062, 2085, 3440, 5140], [0.45, 0.3, 0.2, 0.1, 0.06], [1, 0.8, 0.6, 0.4, 0.25], 3), 0, 0.42); put(y, click(0.02, 2000, 3), 0, 1.2); return room(st(y, 0, 0.5), 0.9, 0.22)
def _thunder(d, s, close):
    e = np.zeros(int(d * SR)); r = rng(s)
    for i in range(9 if close else 6): q = r.uniform(0, d * 0.5) if i else 0.0; put(e, dec(d, r.uniform(0.12, 0.5), 0.01 if close else 0.08), q, r.uniform(0.3, 1))
    y = filt(noise(d, s), None, 190 if not close else 420, 3) * e * 2.4
    if close: y += filt(noise(d, s + 1), 500, 6000) * dec(d, 0.07, 0.001) * 1.4 + filt(noise(d, s + 2), 900, 4000) * np.repeat(r.random(int(d * 90) + 1), SR // 90)[:len(y)] ** 4 * dec(d, 0.18) * 1.2
    y *= np.minimum(1, (d - T(d)) / 0.4); return st(y * 0.9, 0, 0.9)
@fx
def thunder(): return _thunder(1.7, 61, False)
@fx
def thunder_close(): return _thunder(1.5, 71, True)
@fx
def palm_slap(): y = np.zeros(int(0.35 * SR)); put(y, slap(81, 1900, 240), 0, 1.0); put(y, slap(82, 1700, 210), 0.024, 0.7); put(y, splat(0.2, 83, 500), 0.01, 0.4); return room(st(y), 0.4, 0.15)
@fx
def ink_sink():
    d = 0.85; y = sweep(d, 420, 70, 0.8) * hump(d, 0.2, 1) * 0.5 + movebp(noise(d, 91), 1500, 180, 0.8) * hump(d, 0.3, 1.2) * 0.9; r = rng(4)
    for i in range(9): f = r.uniform(180, 520); put(y, sweep(0.07, f, f * 2.3, 1.4) * hump(0.07, 0.5, 1), r.uniform(0.08, 0.7), 0.5)
    return room(st(y, 0, 0.6), 0.5, 0.15)
@fx
def garland_iris(): d = 0.6; y = filt(noise(d, 95), 500, 3400) * hump(d, 0.4, 1.4) * 0.5; [put(y, flower(200 + i), 0.03 + i * 0.045, 0.6) for i in range(11)]; return st(y, 0, 0.8)
@fx
def squeeze(): d = 0.3; t = T(d); y = np.tanh(sweep(d, 560, 960, 1.2) * 2.2 * (1 + 0.4 * np.sin(2 * np.pi * 130 * t))) * hump(d, 0.55, 2); y = filt(y, 500, 3800) * 0.5 + movebp(noise(d, 97), 900, 2600, 0.6) * hump(d, 0.6) * 0.4; put(y, sweep(0.05, 700, 1700, 1.4) * dec(0.05, 0.015), 0.23, 0.8); return st(y, -0.25)
@fx
def samosa_pocket(): y = np.zeros(int(0.5 * SR)); put(y, paper(0.18, 99, 22, 1100, 5200), 0, 0.8); put(y, filt(noise(0.24, 98), 300, 1900) * hump(0.24, 0.3), 0.13, 0.5); put(y, thud(0.1, 160, 90, 0.02), 0.33, 0.6); return st(y, 0.15)
@fx
def dabba_snap(): y = np.zeros(int(0.7 * SR)); put(y, modes(0.6, [820, 1370, 2210, 3650], [0.12, 0.1, 0.07, 0.04], [0.8, 1, 0.7, 0.5], 5), 0, 0.55); put(y, click(0.02, 3000, 4), 0, 1.6); put(y, click(0.02, 1900, 5), 0.028, 0.9); return room(st(y, 0.35), 0.5, 0.18)
@fx
def ring_flick(): y = np.zeros(int(0.6 * SR)); put(y, ring_key(2350, 0.5, 6), 0, 0.35); put(y, ring_key(2810, 0.45, 7), 0.07, 0.28); return room(st(y, -0.3), 0.6, 0.2)
@fx
def phone_tap(): y = np.zeros(int(0.4 * SR)); put(y, thud(0.06, 420, 210, 0.012), 0, 0.8); [put(y, np.sin(2 * np.pi * f * T(0.12)) * dec(0.12, 0.04, 0.004), q, 0.35) for f, q in ((880, 0.04), (1318, 0.12))]; return st(y)
@fx
def shoe_tap(): y = np.zeros(int(0.25 * SR)); put(y, thud(0.12, 250, 110, 0.025, 8, 0.9), 0, 1.2); put(y, click(0.03, 1300, 9), 0, 0.9); return room(st(y, -0.3), 0.4, 0.2)
@fx
def knife_draw():
    d = 0.8; y = np.zeros(int(d * SR)); e = T(0.32); put(y, filt(noise(0.32, 101), 3000, 11000) * (0.3 + 0.7 * e / 0.32) * hump(0.32, 0.85, 1), 0, 0.55); put(y, modes(0.6, [2980, 4460, 6730, 8900], [0.3, 0.22, 0.14, 0.09], [0.7, 1, 0.6, 0.4], 2), 0.27, 0.2); return room(st(y, -0.35, 0.4), 0.6, 0.2)
@fx
def leap(): d = 0.62; y = movebp(noise(d, 111), 240, 1700, 0.9) * hump(d, 0.8, 2.2) * 1.6 + sweep(d, 180, 520, 1.5) * hump(d, 0.8, 2) * 0.2; put(y, thud(0.12, 160, 80, 0.03), 0, 0.8); return st(y, 0.1, 0.5)
@fx
def screen_thunk():
    d = 1.0; y = np.zeros(int(d * SR)); put(y, thud(0.4, 260, 62, 0.09, 13, 0.6), 0, 1.7); put(y, modes(0.3, [540, 1290, 2270], [0.05, 0.03, 0.02], [1, 0.7, 0.4], 8), 0, 0.8); r = rng(17)
    for i in range(14): put(y, mix(ring_key(r.uniform(4200, 9000), 0.16, 60 + i), click(0.01, 6000, i) * 0.8), 0.006 + r.uniform(0, 0.16) ** 1.3, r.uniform(0.08, 0.25))
    return room(st(y), 0.35, 0.1)
@fx
def skin_squeak(): d = 0.55; t = T(d); y = np.tanh(3 * np.sin(2 * np.pi * np.cumsum(620 + 330 * np.sin(2 * np.pi * 2.4 * t) + 40 * np.sin(2 * np.pi * 31 * t)) / SR)); return st(filt(y, 700, 4200) * hump(d, 0.4, 1.3) * 0.32)
@fx
def suck_in(): d = 1.0; y = movebp(noise(d, 121), 300, 3800, 0.7) * np.minimum(1, (T(d) / 0.85) ** 2) * (T(d) < 0.97) * 1.5 + sweep(d, 150, 1150, 2.2) * (T(d) / d) ** 2 * 0.35; [put(y, flower(300 + i), 0.1 + 0.08 * i, 0.5) for i in range(10)]; return st(y, 0, 0.7)
@fx
def knife_through(): y = np.zeros(int(0.9 * SR)); put(y, thud(0.25, 240, 80, 0.045, 14, 0.9), 0, 1.5); put(y, paper(0.12, 131, 26, 900, 8000), 0, 1.0); e = T(0.7); put(y, np.sin(2 * np.pi * 190 * e) * np.exp(-e / 0.16) * (0.5 + 0.5 * np.sin(2 * np.pi * 27 * e)), 0.02, 0.6); put(y, modes(0.6, [2980, 4460], [0.16, 0.12], [0.5, 0.5], 3), 0.01, 0.16); return room(st(y), 0.5, 0.2)
@fx
def badge_buzz(): d = 0.32; t = T(d); return st(filt(np.sign(np.sin(2 * np.pi * 118 * t)) * (0.6 + 0.4 * np.sin(2 * np.pi * 23 * t)), 200, 2600) * hump(d, 0.7, 1) * 0.35)
@fx
def paper_pop(): y = np.zeros(int(0.5 * SR)); put(y, sweep(0.11, 260, 900, 1.2) * dec(0.11, 0.035), 0, 1.3); put(y, filt(noise(0.05, 141), 900, 7000) * dec(0.05, 0.01), 0.005, 1.4); put(y, splat(0.25, 142, 800), 0.02, 0.6); return room(st(y), 0.4, 0.15)
@fx
def tie_grab(): d = 0.8; y = np.zeros(int(d * SR)); put(y, filt(noise(0.1, 151), 600, 3000) * dec(0.1, 0.025), 0, 1.0); put(y, sweep(0.6, 1500, 420, 0.8) * hump(0.6, 0.15, 1) * (1 + 0.3 * np.sin(2 * np.pi * 9 * T(0.6))), 0.06, 0.2); return st(y)
@fx
def cloth_rip():
    d = 0.62; r = rng(161); y = np.zeros(int(d * SR)); t = 0.0
    while t < 0.42: put(y, filt(r.standard_normal(int(0.012 * SR)), 900, 7800) * dec(0.012, 0.004), t, r.uniform(0.6, 1.3) * (0.6 + t)); t += 0.0026 + 0.004 * (1 - t / 0.42)
    y += filt(noise(d, 162), 700, 5200) * hump(d, 0.55, 1.5) * 0.45; return room(st(y * 1.35, 0, 0.6), 0.6, 0.2)
@fx
def crowd_gasp():
    d = 0.95; y = np.zeros((int(d * SR), 2)); r = rng(171)
    for i in range(16): # sixteen breaths pulled in at slightly different moments
        q = 0.55; k = r.uniform(0.85, 1.25); n = r.standard_normal(int(q * SR)); v = sum(res(n, f * k, 7) * g for f, g in ((720, 1.0), (1250, 0.8), (2650, 0.5))) * hump(q, 0.6, 1.3); f0 = r.uniform(170, 330); e = T(q); h = sum(np.sin(2 * np.pi * np.cumsum(f0 * (1 + 0.5 * e / q) * m * np.ones(len(e))) / SR) / m for m in range(1, 7)); v += res(h, 800 * k, 4) * hump(q, 0.55, 2) * 0.25
        j = int(r.uniform(0, 0.16) * SR); s = st(v, r.uniform(-0.8, 0.8)); y[j:j + len(s)] += s[:len(y) - j] * 0.55
    return room(y, 0.9, 0.35)
@fx
def phones_up(): y = np.zeros((int(1.5 * SR), 2)); r = rng(181); [y.__setitem__(slice(j, j + len(q)), y[j:j + len(q)] + q[:len(y) - j]) for i in range(11) for j, q in [(int(r.uniform(0.02, 1.2) * SR), st(np.concatenate([click(0.014, r.uniform(2600, 4600), i), np.zeros(int(0.03 * SR)), click(0.02, 1700, i + 20)]) * r.uniform(0.35, 0.9), r.uniform(-0.9, 0.9)))]]; return room(y, 0.5, 0.15)
@fx
def mic_grab():
    y = np.zeros(int(0.95 * SR)); put(y, thud(0.12, 210, 90, 0.03, 19, 0.7), 0, 1.3); put(y, filt(noise(0.16, 191), 250, 1500) * hump(0.16, 0.3), 0.03, 0.8); e = T(0.7); put(y, np.sin(2 * np.pi * (2140 + 26 * e) * e) * hump(0.7, 0.45, 2), 0.12, 0.14); return room(st(y, 0, 0.4), 0.9, 0.3)
@fx
def ringtone():
    """An original eight-note figure on a toy reed: rising, stopping short, rising again. Buzzes against the palm."""
    d = 1.58; y = np.zeros(int(d * SR)); N = [(0, 659), (0.11, 784), (0.22, 988), (0.33, 880), (0.5, 988), (0.61, 1175), (0.72, 988), (0.83, 784)]
    for t, f in N: e = T(0.2); q = np.tanh(2.2 * (np.sin(2 * np.pi * f * e) + 0.5 * np.sin(4 * np.pi * f * e + 1) + 0.25 * np.sin(6 * np.pi * f * e))) * dec(0.2, 0.09, 0.004); put(y, filt(q, 600, 6500), t, 0.34)
    for t, f in N[:5]: e = T(0.2); q = np.tanh(2.2 * (np.sin(2 * np.pi * f * e) + 0.5 * np.sin(4 * np.pi * f * e + 1))) * dec(0.2, 0.09, 0.004); put(y, filt(q, 600, 6500), t + 1.1, 0.34)
    e = T(d); y += filt(np.sign(np.sin(2 * np.pi * 154 * e)), 120, 900) * ((e % 1.1) < 0.6) * 0.16; return st(y)
@fx
def call_pick(): y = np.zeros(int(0.3 * SR)); put(y, thud(0.05, 500, 240, 0.01), 0, 0.7); put(y, click(0.02, 2200, 77), 0.05, 0.8); return st(y)
@fx
def paan_spit():
    """On the other end of the line: lips part, a wet 'pthoo', and a splash on tin."""
    d = 0.5; y = np.zeros(int(d * SR)); put(y, click(0.02, 900, 201), 0.0, 1.0); put(y, sweep(0.03, 220, 120) * dec(0.03, 0.01), 0.0, 1.0); n = noise(0.13, 202); put(y, (res(n, 1150, 2.2) + 0.7 * res(n, 2900, 3)) * hump(0.13, 0.25, 1.4), 0.012, 2.6); put(y, splat(0.2, 203, 900), 0.2, 2.0); r = rng(9)
    for i in range(7): put(y, sweep(0.03, r.uniform(700, 1700), r.uniform(1800, 3000)) * dec(0.03, 0.008), 0.21 + r.uniform(0, 0.13), 0.7)
    put(y, modes(0.22, [610, 1420, 2350], [0.06, 0.05, 0.03], [1, 0.8, 0.5], 21), 0.2, 0.5); y = np.tanh(filt(filt(y, 320), None, 3500, 4) * 1.5); return st(y)
@fx
def chew():
    """Paan in one cheek: two soft wet presses and a tongue click."""
    d = 0.7; y = np.zeros(int(d * SR)); [put(y, filt(res(noise(0.11, 230 + i), 640 + 90 * i, 1.6), 260, 2600) * hump(0.11, 0.35, 1.6), t, g) for i, (t, g) in enumerate([(0.0, 1.0), (0.07, 0.5), (0.36, 0.9), (0.44, 0.45)])]; put(y, click(0.015, 1500, 236), 0.2, 0.5); return st(y, 0.12)
@fx
def crunch(): y = np.zeros(int(0.4 * SR)); r = rng(240); [put(y, filt(noise(0.03, 241 + i), 900, 5200) * dec(0.03, 0.007, 0.0004), r.uniform(0, 0.16), r.uniform(0.4, 1.0)) for i in range(14)]; return st(y, 0.05)
@fx
def marker():
    """A felt marker dragged once round on glossy paper."""
    d = 0.5; t = T(d); return st(filt(np.tanh(2 * np.sin(2 * np.pi * np.cumsum(1500 + 260 * np.sin(2 * np.pi * 2 * t) + 90 * np.sin(2 * np.pi * 37 * t)) / SR)), 900, 5000) * hump(d, 0.4, 0.8) * 0.18 + filt(noise(d, 245), 2200, 8000) * hump(d, 0.4, 0.8) * 0.3)
@fx
def bare_step(): y = thud(0.16, 130, 62, 0.03, 250, 1.1); put(y, slap(251, 700, 120)[: int(0.1 * SR)] * 0.25, 0.012); return st(y)
@fx
def cloth_swish(): d = 0.3; return st(movebp(noise(d, 255), 500, 2200, 1.0) * hump(d, 0.45, 2))
def make(name):
    y = F[name](); y = y if y.ndim == 2 else st(y); n = int(0.004 * SR); y[-n:] *= np.linspace(1, 0, n)[:, None]; return y / (np.abs(y).max() + 1e-9) * 0.9
if __name__ == "__main__":
    import os, soundfile as sf
    out = os.path.join(os.path.dirname(__file__), "../../audio/sfx"); os.makedirs(out, exist_ok=True)
    for k in F: y = make(k); assert np.isfinite(y).all(), k; sf.write(f"{out}/{k}.wav", y, SR, subtype="PCM_16")
    print(len(F), "effects written")
