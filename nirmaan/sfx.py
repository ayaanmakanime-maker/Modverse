"""Synthesise the teaser's sound effects (hits, whooshes, typewriter ticks, glitch) in sync with the cuts.
Everything here is generated from sine waves and noise, so there is nothing to license."""
import wave
import numpy as np

SR = 44100
DUR = 19.5
out = np.zeros(int(SR * DUR) + SR, np.float32)
rng = np.random.default_rng(3)


def add(sig, t, gain=1.0):
    i = int(t * SR)
    n = min(len(sig), len(out) - i)
    out[i:i + n] += gain * sig[:n]


def lowpass(x, a):  # one-pole
    y = np.empty_like(x); acc = 0.0
    for i, v in enumerate(x):
        acc += a * (v - acc); y[i] = acc
    return y


def impact(dur=1.2, f0=90, f1=38):
    t = np.arange(int(SR * dur)) / SR
    f = f1 + (f0 - f1) * np.exp(-t * 6)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 3.2)
    click = rng.standard_normal(len(t)) * np.exp(-t * 60) * .6
    return (body + lowpass(click.astype(np.float32), .3)).astype(np.float32)


def whoosh(dur=.45, rev=True):
    n = int(SR * dur); t = np.linspace(0, 1, n)
    env = t ** 2.2 if rev else (1 - t) ** 2
    x = lowpass(rng.standard_normal(n).astype(np.float32), .08) * 3
    return (x * env).astype(np.float32)


def tick():
    n = int(SR * .018); t = np.arange(n) / SR
    x = rng.standard_normal(n) * np.exp(-t * 400)
    x = x - lowpass(x.astype(np.float32), .2)  # high-passed click
    return (x * .9).astype(np.float32)


def riser(dur=.9):
    n = int(SR * dur); t = np.linspace(0, 1, n)
    noise = rng.standard_normal(n).astype(np.float32)
    x = np.zeros(n, np.float32); acc = 0.0
    for i in range(n):  # sweeping low-pass: dull -> bright
        a = .01 + .25 * t[i] ** 2; acc += a * (noise[i] - acc); x[i] = acc
    tone = np.sin(2 * np.pi * np.cumsum(200 + 900 * t ** 2) / SR) * .15
    return ((x * 2 + tone) * t ** 1.5).astype(np.float32)


def glitch(dur=.35):
    n = int(SR * dur); x = np.zeros(n, np.float32); i = 0
    while i < n:
        seg = int(SR * rng.uniform(.01, .04)); f = rng.choice([110, 220, 440, 880, 1760])
        tt = np.arange(seg) / SR
        s = np.sign(np.sin(2 * np.pi * f * tt)) * .35 if rng.random() < .6 else rng.standard_normal(seg) * .4
        x[i:i + seg] = s[:n - i]; i += seg
    return np.round(x * 6) / 6  # crushed


# typed lines: "Every big build" (15 chars, 15 cps from 0.12 s) and "Make it real.." (14 chars, 22 cps)
for k in range(1, 16):
    if "Every big build"[k - 1] != ' ': add(tick(), .12 + k / 15, .5)
for k in range(1, 15):
    if "Make it real.."[k - 1] != ' ': add(tick(), 10.90 + k / 22, .45)

add(whoosh(.5), 2.30 - .5, .35); add(impact(1.4), 2.30, .9)           # TINY IDEA
for tc in (3.40, 4.23, 4.37, 4.50):                                      # photo cuts
    add(impact(.5, 140, 70), tc, .35)
add(whoosh(.3), 4.60 - .3, .25)                                         # paper
add(riser(.95), 5.50 - .95, .5); add(impact(1.6, 110, 34), 5.50, 1.0)    # BUILD
add(glitch(.35), 6.53, .45)
add(whoosh(1.2, rev=False), 7.35, .3); add(impact(2.0, 70, 30), 7.35, .55)  # ink
add(impact(.6, 160, 80), 9.65, .45)                                     # red
add(whoosh(.3), 10.85 - .3, .2)
add(impact(.9, 120, 50), 11.80, .35)                                    # SPARC x NMIMS
add(riser(.7), 13.10 - .7, .3); add(impact(1.8, 90, 32), 13.10, .9)      # 3 DAYS TO GO
add(impact(.8, 120, 60), 15.00, .4)                                     # info card

out /= max(1e-6, np.abs(out).max()) / .9
with wave.open('assets/sfx.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out[:int(SR * DUR)] * 32767).astype(np.int16).tobytes())
print('assets/sfx.wav written')
