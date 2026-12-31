"""An original beat for the film: dusty drums, upright bass, vibraphone and low strings in D minor, all synthesised here. It quotes no song, samples nothing and has no voice.
It stands in until the real track is supplied. Writes assets/audio/original_beat.wav: 72 beats straight through at 100 BPM; src/remix.py then cuts it to the picture."""
from sound_lib import *
BPM = 100.0; Q = 60 / BPM; B = 72; n = int(B * Q * SR) + SR * 3; R = np.random.default_rng(1971)
D, S_, L_, V, X = [np.zeros((n, 2)) for _ in range(5)]
def put(bus, y, beat, g=1.0, pan=0.0):
    i = int(round(beat * Q * SR)); y = y[:max(0, n - i)]; a = (pan + 1) * np.pi / 4; bus[i:i + len(y), 0] += y * g * np.cos(a) * 1.3; bus[i:i + len(y), 1] += y * g * np.sin(a) * 1.3
hz = lambda m: 440 * 2 ** ((m - 69) / 12); sw = lambda s16: s16 // 2 * .5 + (s16 % 2) * .29   # the second sixteenth of each pair comes late
def crush(x, bits=11, hold=2): y = np.round(x * 2 ** bits) / 2 ** bits; return np.repeat(y[::hold], hold)[:len(x)]
def kick(v=1.0): t = t_(.30); y = np.sin(2 * np.pi * (47 * t + 105 * (1 - np.exp(-t * 58)) / 58)) * np.exp(-t * 10.5) + bq(nz(.30), 900, 5000) * np.exp(-t * 190) * .5; return crush(np.tanh(y * 1.9 * v) * .9)
def snare(v=1.0, d=.24): t = t_(d); y = bq(nz(d), 850, 8200) * np.exp(-t * 19) * .75 + (np.sin(2 * np.pi * (178 * t + 40 * (1 - np.exp(-t * 70)) / 70)) + .5 * np.sin(2 * np.pi * 331 * t)) * np.exp(-t * 24) * .85 + bq(nz(d), 180, 700) * np.exp(-t * 34) * .5; return crush(np.tanh(y * 1.8) * v)
def hat(v=1.0, d=.055): t = t_(d); return crush(bq(nz(d), 6800, 13500) * np.exp(-t * (75 if d < .1 else 17))) * v
def bass(m, d): t = t_(d); f = hz(m); y = sum(a * np.sin(2 * np.pi * f * k * t * (1 + .0006 * k)) * np.exp(-t * (2.4 + 2.2 * k)) for k, a in ((1, 1), (2, .55), (3, .28), (4, .13), (5, .07))); y += bq(nz(d), 400, 1800) * np.exp(-t * 120) * .35; return np.tanh(y * 1.5) * np.minimum(1, t / .004) * np.minimum(1, (d - t) / .02)
def vib(m, d): t = t_(d); f = hz(m); return (np.sin(2 * np.pi * f * t) * np.exp(-t * 2.4) + .30 * np.sin(2 * np.pi * f * 3.99 * t) * np.exp(-t * 9) + .10 * np.sin(2 * np.pi * f * 9.2 * t) * np.exp(-t * 26)) * (1 - .32 * (.5 + .5 * np.sin(2 * np.pi * 5.6 * t))) * np.minimum(1, (d - t) / .03)
def strings(ms, d, a=.015, k=3.0, cut=1700, det=.005):
    t = t_(d); y = np.zeros_like(t)
    for m in ms:
        for q in (-det, -.4 * det, .5 * det, det): ph = hz(m) * (1 + q) * t + R.uniform(); y += 2 * (ph % 1) - 1
    y = bq(bq(y, 70), None, cut) / (len(ms) * 2.6); return y * np.minimum(1, t / a) * np.exp(-k * t) * np.minimum(1, (d - t) / .02)
# four bars, D minor with a flat fifth leaning in: written for this film
MEL = [[(0, 74), (3, 69), (6, 68), (10, 65)], [(0, 64), (3, 70), (7, 69), (11, 61)], [(0, 62), (2, 65), (6, 74), (9, 72), (12, 68)], [(0, 67), (4, 65), (8, 64), (11, 61), (14, 57)]]
BAS = [[(0, 38, 1.4), (7, 38, .4), (10, 44, .9)], [(0, 40, 1.4), (6, 33, .8), (11, 37, .7)], [(0, 38, 1.4), (5, 41, .5), (10, 36, .9)], [(0, 43, 1.0), (4, 41, .8), (8, 33, 1.3), (14, 37, .4)]]
CHD = [(50, 57, 65, 69), (52, 58, 61, 67), (50, 57, 60, 65), (45, 55, 61, 64)]; KIK = [[0, 7, 10], [0, 3, 10, 11], [0, 7, 9, 10], [0, 2, 10, 13]]
for bar in range(B // 4):
    b0 = bar * 4; k = bar % 4; hero = bar >= 13; full = not hero and bar not in (0,)
    for s, m in MEL[k]:
        if not hero: put(V, vib(m, 1.5), b0 + sw(s), .34, -.25 + .5 * ((s // 3) % 2)); 
        if not hero and bar >= 9: put(V, vib(m + 12, .8), b0 + sw(s), .10, .5)
    if not hero:
        put(S_, strings(CHD[k], 1.7, .02, 1.9), b0, .30, .1); put(S_, strings([q - 12 for q in CHD[k][:2]], .34, .008, 7, 900), b0 + sw(6), .34, -.2); put(S_, strings([q - 12 for q in CHD[k][:2]], .34, .008, 7, 900), b0 + sw(10), .30, .2)
        if k == 3: put(S_, strings([69, 73, 76, 82], .5, .006, 6, 3200), b0 + sw(12), .34, 0)
    if full:
        for s, m, d in BAS[k]: put(L_, bass(m, d * Q + .1), b0 + sw(s), .62)
        for s in KIK[k]: put(D, kick(1 if s % 4 == 0 else .85), b0 + sw(s), .92)
        for s in (4, 12): put(D, snare(1.0), b0 + sw(s) + .012, .72, .05)
        for s, v in ((9, .16), (15, .20)): put(D, snare(v, .12), b0 + sw(s), .6, .1)
        for s in range(16):
            if s % 2 == 0 or R.random() < .28: put(D, hat((.9 if s % 4 == 2 else .55) * R.uniform(.8, 1.1)), b0 + sw(s) + R.normal(0, .004), .42, .32)
        if k in (1, 3): put(D, hat(.8, .26), b0 + sw(14), .34, .32)
    if hero: # after the silence: open fifths, no third, slow
        r = [(50, 57, 64, 69), (45, 52, 59, 64), (43, 50, 57, 62), (50, 57, 62, 69), (50, 57, 64, 74)][min(bar - 13, 4)]; put(S_, strings(r, 4 * Q + .9, .55, .22, 2400, .007), b0, .62, -.1); put(S_, strings([q + 12 for q in r], 4 * Q + .9, .9, .25, 3600, .007), b0, .24, .2); put(L_, bass(r[0] - 12, 3.4 * Q), b0, .60)
        for i, m in enumerate((r[1] + 12, r[2] + 12, r[3] + 12, r[2] + 12)): put(V, vib(m, 1.9), b0 + i, .30, (-1) ** i * .35)
c = np.zeros(n); i = (R.random(int(n / SR * 26)) * n).astype(int); c[i] = R.uniform(-1, 1, len(i)) * R.random(len(i)) ** 3; c = bq(c, 1200, 7000) * .40 + bq(R.normal(size=n), 60, 5000) * .0045 + .004 * np.sin(2 * np.pi * 100 * np.arange(n) / SR)
smp = S_ + V; smp = np.stack([bq(bq(smp[:, q], 110), None, 5200) for q in (0, 1)], 1); w = np.arange(n) + 26 * np.sin(2 * np.pi * .55 * np.arange(n) / SR) + 5 * np.sin(2 * np.pi * 6.1 * np.arange(n) / SR); smp = np.stack([np.interp(w, np.arange(n), smp[:, q]) for q in (0, 1)], 1); smp = np.tanh(smp * 1.7) / 1.4   # a worn record: wow, flutter, dust, a little too loud
e = follow(np.abs(D).max(1), np.exp(-1 / (.10 * SR))); smp *= (1 - .42 * np.clip(e, 0, 1))[:, None]; rm = np.stack([fftconvolve(D[:, q] * .5 + smp[:, q] * .5, ir(.5, 4200, 5)[:, q])[:n] for q in (0, 1)], 1); y = D + L_ * (1 - .35 * np.clip(e, 0, 1))[:, None] + smp + rm * .30 + c[:, None]; y = np.tanh(y * 1.15) / 1.05; y = y / np.abs(y).max() * .92; os.makedirs(f"{ROOT}/assets/audio", exist_ok=True); sf.write(f"{ROOT}/assets/audio/original_beat.wav", y, SR, subtype="PCM_16"); os.makedirs(f"{ROOT}/data/songs", exist_ok=True); json.dump(dict(source="original, made for this film", bpm=BPM, meter=4, section_start=0.0, beats=[round(i * Q, 5) for i in range(65)]), open(f"{ROOT}/data/songs/original_beat.json", "w")); print("beat", round(len(y) / SR, 1), "s, rms", round(20 * np.log10(np.sqrt((y[:int(B * Q * SR)] ** 2).mean())), 1))
