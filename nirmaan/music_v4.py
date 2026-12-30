"""Soundtrack for the "2 days to go" reel: a CC0 track cut so its two drops land on the tower and the poster, plus synthesised
sounds for the dot, the letters, the button and the countdown. usage: music_v4.py <cauliflower-day-27.m4a> <out.wav>
Track: "Cauliflower - Day 27" by Zane Little Music, CC0 1.0, https://opengameart.org/content/cauliflower-day-27"""
import sys, subprocess, wave, numpy as np
SR = 48000; SRC, OUT = sys.argv[1:3]; DUR = 25.9; START = 11.21; BEAT = .4876
raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(START - .5), '-t', str(DUR + 1), '-i', SRC, '-vn', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
m = np.frombuffer(raw, np.float32).reshape(-1, 2)[int(.5 * SR):]; N = int(DUR * SR); mix = np.zeros((N + 4 * SR, 2)); mix[:min(N, len(m))] = m[:N] * .62; rng = np.random.default_rng(4)
T = lambda d: np.arange(int(d * SR)) / SR


def put(x, t, g=1., pan=0.):
    i = int(t * SR); x = np.asarray(x); mix[i:i + len(x), 0] += x * g * np.sqrt((1 - pan) / 2) * 1.414; mix[i:i + len(x), 1] += x * g * np.sqrt((1 + pan) / 2) * 1.414


def filt(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X / (1 + (f / hi) ** 4) * (f ** 4 / (f ** 4 + lo ** 4 + 1e-9)), len(x))


def pop(f0, f1, d=.16): t = T(d); f = f1 + (f0 - f1) * np.exp(-t * 45); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 26) * np.minimum(1, t / .003)
def ping(f, d=.7): t = T(d); return sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * (6 + 5 * k)) for k, a in ((1, 1), (2, .35), (3.01, .15))) * np.minimum(1, t / .002)
def click(): t = T(.03); return filt(rng.standard_normal(len(t)) * np.exp(-t * 260), 1800, 16000)
def whoosh(d, up=True, lo=300, hi=3000): t = T(d); e = (t / d) ** 2.2 * np.minimum(1, (d - t) / .02) if up else np.minimum(1, t / .02) * (1 - t / d) ** 2; return filt(rng.standard_normal(len(t)), lo, hi) * e * 2
def boom(d=1.5): t = T(d); f = 44 + 80 * np.exp(-t * 10); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.8) * np.minimum(1, t / .002) + .25 * filt(rng.standard_normal(len(t)) * np.exp(-t * 16), 60, 1600)
def riser(d): t = T(d); f = 180 * 2 ** (2.2 * t / d); return (np.sin(2 * np.pi * np.cumsum(f) / SR) * .35 + filt(rng.standard_normal(len(t)), 700, 9000)) * (t / d) ** 2.5


# A: the dot jumps off the i, sweeps the line, lands as the full stop
put(pop(520, 980), .90, .34, .1); put(whoosh(.5, False, 500, 4000), 1.08, .16, -.3); put(whoosh(.36, True, 500, 5200), 1.93, .42, .1); put(pop(900, 520), 2.93, .36, .4); put(ping(1174.7), 2.93, .15, .3); put(ping(1174.7), 3.41, .11, .3)
# B: tower and SPARC presents
put(riser(.54), 3.86, .34); put(boom(), 4.40, .55)
for k in range(12): put(click(), 4.46 + .09 * k + .006 * k * k, .22 * (1 - k / 14), (-1) ** k * .5)
put(pop(460, 760), 6.37, .26, -.2); put(pop(560, 900), 6.51, .26, .2); put(ping(783.99), 6.65, .10); put(whoosh(.5, True, 300, 4200), 7.80, .50)
# C: bloom, one stamp per letter
put(boom(), 8.30, .50); put(whoosh(.9, False, 400, 5000), 8.30, .30); put(whoosh(.3, True), 9.90, .30)
for i in range(7): t0 = 10.25 + i * BEAT / 2; put(pop(300 + 34 * i, 170 + 18 * i, .2), t0, .46, -.5 + i / 6); put(click(), t0, .30, -.5 + i / 6); put(ping(587.33 * (1 if i % 2 == 0 else 1.5)), t0, .06, -.5 + i / 6)
# D: tunnel out and in, 3 is knocked to 2
put(whoosh(.75, True, 200, 2600), 11.72, .30); put(whoosh(1.0, False, 200, 2400), 12.36, .30); put(whoosh(1.05, True, 200, 4200), 13.40, .50); put(pop(420, 700), 14.56, .24)
put(pop(260, 110, .25), 15.12, .70, -.4); put(click(), 15.12, .60, -.4); put(whoosh(.35, False, 300, 2500), 15.14, .22, -.5); put(pop(500, 820), 15.24, .30, -.4); put(pop(900, 520), 15.61, .36, .4); put(ping(1174.7), 15.61, .13, .4)
# E: button, pointer, click in the gap
put(whoosh(.42, True, 500, 4200), 16.62, .26, .2); put(pop(240, 520, .24), 17.05, .60); put(ping(783.99), 17.07, .12); put(whoosh(.6, True, 600, 3600), 17.86, .10, .4); put(click(), 18.48, .22, .2)
put(click(), 19.02, .85, .1); put(pop(700, 380, .08), 19.02, .40, .1); put(click(), 19.10, .45, .1); put(whoosh(.4, False, 300, 3000), 19.14, .28); put(ping(587.33, 1.), 19.45, .16); put(riser(.36), 19.62, .30)
# F: poster and countdown
put(boom(1.9), 20.0, .60); put(whoosh(.8, False, 400, 6000), 20.0, .30)
E = 20.0 + .91 + .42
for k in range(8): put(click(), E + k * .0886, .40); put(pop(760 + 50 * k, 960 + 50 * k, .07), E + k * .0886, .16)
put(boom(), 21.95, .45); put(ping(783.99, 1.2), 21.95, .14); put(ping(1174.7, 1.2), 21.95, .10)
mix = mix[:N]; f = int(1.25 * SR); mix[-f:] *= (np.cos(np.linspace(0, np.pi, f)) * .5 + .5)[:, None]; pk = np.abs(mix).max(); print('peak', round(float(pk), 2)); mix = np.tanh(mix * .55) / np.tanh(pk * .55) * .97
w = wave.open(OUT, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32700).astype(np.int16).tobytes()); w.close()
print('rms/.5s', ' '.join('%.0f' % (20 * np.log10(np.sqrt(np.mean(mix[int(i * .5 * SR):int((i + 1) * .5 * SR)] ** 2)) + 1e-6)) for i in range(int(DUR * 2))))
