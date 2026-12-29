"""v3 soundtrack: keeps the edited cut's own music, lengthened on the beat for the two podcast clips and the chat scene,
plus synthesised interface sounds. usage: music_v3.py <edited teaser.mp4> <out.wav>"""
import sys, subprocess, wave, numpy as np
SR = 48000; SRC, OUT = sys.argv[1:3]; DUR = 22.3; BAR = 2.036
raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', SRC, '-vn', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
m = np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
rng = np.random.default_rng(3)


def best(a, L, win=.25, srch=.02):  # nudge a loop length so the two sides line up in phase
    i, n = int(a * SR), int(win * SR); x = m[i - n:i + n].mean(1); c = []
    for d in range(-int(srch * SR), int(srch * SR), 4):
        j = i - int(L * SR) + d; y = m[j - n:j + n].mean(1); c.append((float(x @ y) / (np.linalg.norm(x) * np.linalg.norm(y) + 1e-9), d))
    return max(c)


def join(parts, xf=.012):  # equal-power crossfades between (start, end) pieces of the base track, in seconds
    out = np.zeros((0, 2), np.float32); n = int(xf * SR)
    for k, (a, b) in enumerate(parts):
        s = m[int(a * SR) - (n if k else 0):int(b * SR)].copy()
        if k: r = np.linspace(0, np.pi / 2, n)[:, None]; out[-n:] = out[-n:] * np.cos(r) + s[:n] * np.sin(r); s = s[n:]
        out = np.concatenate([out, s])
    return out


c, d = best(4.51, BAR); print('bar match', round(c, 2), 'nudge ms', round(d / SR * 1000, 1))
parts = [(0, 4.505), (4.505 - BAR, 8.17), (8.17 - BAR / 2, 8.17), (8.17 - BAR / 2, 8.17), (8.17, len(m) / SR)]
mus = join(parts); N = int(DUR * SR); mix = np.zeros((N + SR * 3, 2), np.float32); mix[:min(len(mus), N)] += mus[:N]
print('extended', round(len(mus) / SR - len(m) / SR, 3), 's')


def put(x, t, g=1., pan=0.):
    i = int(t * SR); x = np.asarray(x, np.float32); mix[i:i + len(x), 0] += x * g * np.sqrt((1 - pan) / 2) * 1.414; mix[i:i + len(x), 1] += x * g * np.sqrt((1 + pan) / 2) * 1.414


T = lambda d: np.arange(int(d * SR)) / SR
def lp(x, fc):  # brick-ish low-pass via FFT
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(X / (1 + (f / fc) ** 4), len(x))
def pop(f0, f1): t = T(.13); f = f1 + (f0 - f1) * np.exp(-t * 45); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 32) * np.minimum(1, t / .003)
def pluck(f): t = T(.45); return sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * (9 + 6 * k)) for k, a in ((1, 1), (2, .4), (3, .18))) * np.minimum(1, t / .002)
def click(): t = T(.03); x = rng.standard_normal(len(t)) * np.exp(-t * 260); return x - lp(x, 1800)
def whoosh(d, up=True): t = T(d); x = lp(rng.standard_normal(len(t)), 2600); x -= lp(x, 300); e = (t / d) ** 2.4 if up else (1 - t / d) ** 2; return x * e * 2
def boom(): t = T(1.6); f = 42 + 70 * np.exp(-t * 9); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.6) + .25 * lp(rng.standard_normal(len(t)) * np.exp(-t * 18), 1400)


# class chat (starts 9.3777 s in the film; same times as T6 in teaser3.html)
S = 9.3777
put(pop(420, 640), S + .02, .30, -.3); put(pop(520, 820), S + .42, .30, .1)
for k in range(5): put(click(), S + .76 + k * .072, .10, -.3)
put(pop(420, 700), S + 1.12, .36, -.3); put(whoosh(.24), S + 1.34, .30, -.2)
for t0, f, p in ((1.86, 587.3, 0), (2.12, 739.99, .05), (2.38, 880, .1)): put(pluck(f), S + t0, .24, p); put(whoosh(.2), S + t0 - .2, .12, p)
put(whoosh(.36), S + 2.50, .22, .3)
for f, a in ((587.3, .22), (880, .2), (1174.7, .2), (1480, .1)): put(pluck(f), S + 2.86, a, .3)
put(boom(), S + 2.86, .25)
# podcast clip change, so the second speaker lands with a hit
put(boom(), 4.51, .30); put(whoosh(.18), 4.33, .22)
# launch card: soft pad under the silence, 9→3 countdown ticks, landing hit
t = T(6.2); env = np.minimum(1, t / .35) * np.minimum(1, np.maximum(0, (6.0 - t) / 1.4)); pad = np.zeros(len(t))
for f in (73.42, 110, 146.83, 220, 293.66, 369.99): pad += np.sin(2 * np.pi * f * t + rng.random() * 6) * (1 + .3 * np.sin(2 * np.pi * (.2 + rng.random() * .3) * t)) * (90 / f) ** .5
put(pad * env, 15.86, .07); put(boom(), 15.86, .45)
E = 15.8548 + 1.24 + .42
for k in range(6): put(click(), E + k * .1033, .22); put(pop(700 + 60 * k, 900 + 60 * k), E + k * .1033, .10)
put(whoosh(.5), E + .12, .22); put(boom(), E + .62, .55)
for f, a in ((587.3, .12), (880, .1), (1174.7, .08)): put(pluck(f), E + .62, a)
put(pop(500, 760), 21.2, .16)
mix = mix[:N]; mix[-int(.35 * SR):] *= np.linspace(1, 0, int(.35 * SR))[:, None]
pk = np.abs(mix).max(); print('peak', round(float(pk), 2)); mix = np.tanh(mix / max(1, pk) * 1.02)
w = wave.open(OUT, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
r = [20 * np.log10(np.sqrt(np.mean(mix[int(i * .5 * SR):int((i + 1) * .5 * SR)] ** 2)) + 1e-6) for i in range(int(DUR * 2))]; print('rms/.5s', ' '.join(f'{v:.0f}' for v in r))
