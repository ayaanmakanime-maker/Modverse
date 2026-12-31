"""Soundtrack for the "1 day to go" reel: a CC0 track placed so its drop lands on "sparc" and its own one-beat gap falls just
before the poster, plus synthesised sounds for what happens on screen. No voice. usage: music_v5.py <progress.m4a> <out.wav>
Track: "Progress" by josepharaoh99, CC0 1.0, https://opengameart.org/content/progress"""
import sys, subprocess, wave, numpy as np
from synth import *
SRC, OUT = sys.argv[1:3]; DUR = 28.0; START = 10.13                     # film 0 s = 10.13 s into the track
raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(START - .5), '-t', str(DUR + 1), '-i', SRC, '-vn', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
m = np.frombuffer(raw, np.float32).reshape(-1, 2)[int(.5 * SR):]; mx = Mixer(DUR); n = min(mx.n, len(m)); t = np.arange(n) / SR; put = mx.put
g = np.interp(t, [0, .05, 5.0, 5.70, 5.76, 5.985, 6.0, 14.0, 21.56, 21.62, 21.99, 22.0, DUR], [1.5, 2.1, 1.9, 1.9, .10, .10, 2.5, 2.5, 2.5, .9, .9, 2.6, 2.6]); mx.x[:n] = m[:n] * g[:, None]

# A: bulb flickers on, words slam in and spell out
for a, v in ((.07, .5), (.13, .25), (.19, .55), (.25, .3)): put(click(), a, v); put(pop(180, 90, .1), a, v * .5)
put(whoosh(.34, True, 300, 4200), .70, .42); put(boom(1.0, 46, 90, 4.2), 1.0, .60); put(whoosh(.5, False, 300, 5000), 1.0, .30)
for k in range(10): put(click(2600, 14000, 340), 1.52 + k * .05, .22 + .02 * k, (-1) ** k * .35)
# B: light opens, letters land like bricks
put(whoosh(.42, True, 260, 5200), 2.38, .55); put(pop(300, 620, .2), 2.40, .28)
for i in range(8): put(thud(104 + 15 * i), 3.02 + .058 * i, .62, -.4 + .11 * i)
put(ping(587.33, .5), 3.46, .08)
# C: card slides in, two strikes of the lighter
put(whoosh(.5, True, 300, 3600), 3.80, .42, .4); put(thud(82, .2), 4.34, .40, .2); put(clunk(), 4.28, .20, .2)
for a, v in ((4.5, .8), (5.0, 1.)): put(scrape(), a - .012, v, .25); put(click(900, 9000, 150), a, .30 * v, .25)
for k in range(5): put(click(2600, 14000, 340), 4.94 + k * .045, .2)
# D: dark, embers, drop, logo
put(clunk(), 5.5, .55); r = np.random.default_rng(3)
for k in range(46): put(click(2400, 15000, 500), 5.55 + r.random() * 2.4, .05 + .16 * r.random() ** 2, r.random() * 1.6 - .8)
put(riser(.30), 5.70, .22); put(boom(1.9), 6.0, .95); put(whoosh(1.1, False, 500, 9000), 6.0, .55); put(boom(1.2, 48, 70, 4), 7.0, .55); put(whoosh(.6, False, 600, 8000), 7.0, .30); put(ping(880, 1.), 7.0, .10)
# E: pawn, then king
put(whoosh(.4, True, 200, 3200), 7.62, .36); put(boom(1.2, 44, 70, 3.8), 8.0, .50)
for k in range(9): put(click(2600, 14000, 340), 8.16 + k * .05, .22, (-1) ** k * .3)
put(whoosh(.22, True, 500, 7000), 9.80, .45); put(thud(96, .2), 10.0, .55); put(boom(1.4, 46, 100, 3.6), 10.25, .62)
for f, a in ((1174.7, .13), (1760, .09), (2349.3, .05)): put(ping(f, 1.1), 10.25, a, .2)
# F: three photos on three beats; keys; windows going dark
for a in (11., 12., 13.): put(whoosh(.16, True, 500, 6000), a - .16, .36); put(boom(.8, 50, 90, 5), a, .55); put(click(700, 12000, 120), a, .55); put(click(1400, 15000, 220), a + .055, .32)
for k in range(17): put(click(1500, 9000, 330), 12.06 + k * .046 + r.random() * .012, .26 + .14 * r.random(), r.random() * .8 - .4); put(thud(230, .05), 12.06 + k * .046, .06)
for k in range(9): put(click(500, 4000, 200), 13.14 + k * .056, .20, r.random() * 1.4 - .7)
put(ping(1318.5, .8), 13.52, .09)
# G: plug clicks home, AI chip wakes, robot arm drops a parcel, then the whole workflow ticks over
put(whoosh(.22, False, 400, 6000), 14.0, .40); put(clunk(), 14.25, .85); put(scrape(.09), 14.25, .55); put(boom(.8, 50, 90, 5), 14.25, .50); put(ping(987.77, .5), 14.27, .10)
for k in range(3): put(click(2600, 14000, 340), 14.04 + .06 * k, .24)
for a, p in ((15., .4), (16., 0.)): put(whoosh(.34, True, 260, 4600), a - .30, .56, p); put(boom(.8, 50, 80, 5), a + .02, .48); put(thud(92, .2), a + .02, .50)
for k, f in enumerate((523.25, 659.25, 783.99, 1046.5, 1318.5, 1568.)): put(ping(f, .35), 15.06 + .0625 * k, .085, -.5 + .2 * k)
for k in range(14): put(pop(900 + 240 * (k * 5 % 7), 900 + 240 * (k * 5 % 7), .035), 15.10 + k * .032, .10, (-1) ** k * .5)
put(ping(1174.7, .5), 15.5, .10)
x = T(.30); sv = np.sin(2 * np.pi * np.cumsum(210 + 160 * np.sin(np.pi * x / .30)) / SR); put(filt(np.sign(sv) * .5 + sv, 200, 2600) * np.minimum(1, x / .03) * np.minimum(1, (.30 - x) / .04), 15.99, .085, -.2)
put(thud(120, .16), 16.30, .80); put(click(500, 6000, 150), 16.30, .30); x = T(.40); put(filt(noise(x), 120, 900) * (x / .4) * (1 - x / .4) * 3, 16.38, .22, .3); put(ping(1174.7, .5), 16.42, .10)
put(whoosh(.5, True, 220, 5200), 16.52, .50); put(boom(1.2, 46, 90, 3.6), 17.0, .72)
for k in range(9): put(pop(620 + 70 * k, 880 + 70 * k, .08), 17.12 + k * .055, .24, -.6 + .15 * k); put(click(), 17.12 + k * .055, .20, -.6 + .15 * k)
# H: the chair; JUST BUILD; 1 day to go; lights out
put(whoosh(.4, True, 200, 4000), 17.62, .50); put(boom(1.9, 40, 90, 2.4), 18.0, .80); put(whoosh(.9, False, 240, 5000), 18.0, .45); put(whoosh(.2, True, 500, 6000), 19.8, .32)
put(boom(1.0, 48, 90, 4), 20., .66); put(click(700, 12000, 120), 20., .5); put(boom(1.0, 48, 110, 4), 21., .72); put(click(700, 12000, 120), 21., .5); put(ping(783.99, .9), 21., .12)
put(clunk(), 21.5, .95); put(ping(1174.7, .5), 21.72, .10); put(riser(.34), 21.65, .30)
# poster and countdown, 9 to 1
put(boom(2.0), 22.0, .95); put(whoosh(.8, False, 400, 6000), 22.0, .40); E = 22.0 + .91 + .42
for k in range(9): put(click(), E + k * .0775, .42); put(pop(760 + 50 * k, 960 + 50 * k, .07), E + k * .0775, .17)
put(boom(1.4), 23.95, .55); put(ping(783.99, 1.2), 23.95, .15); put(ping(1174.7, 1.2), 23.95, .11)
mix = mx.x[:mx.n]; f = int(1.4 * SR); mix[-f:] *= (np.cos(np.linspace(0, np.pi, f)) * .5 + .5)[:, None]; pk = np.abs(mix).max(); print('peak', round(float(pk), 2)); mix = np.tanh(mix * .62) / np.tanh(pk * .62) * .97
w = wave.open(OUT, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32700).astype(np.int16).tobytes()); w.close()
print('rms/.5s', ' '.join('%.0f' % (20 * np.log10(np.sqrt(np.mean(mix[int(i * .5 * SR):int((i + 1) * .5 * SR)] ** 2)) + 1e-6)) for i in range(int(DUR * 2))))
