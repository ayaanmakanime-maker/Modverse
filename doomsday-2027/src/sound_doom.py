"""The effects of the Doom cut, laid on its own beats: output/stems/SFX.wav (hits, whooshes, thunder, metal), CLOCK.wav (tick and pulse), TONES.wav (drones). No samples; the song is not touched here."""
from instruments import *
from sound_lib import follow, ir
S = TL.SLOTS; CL = json.load(open(f"{ROOT}/data/clips.json")); CK = Bus(); SIL0, SIL1 = sec(TL.BLACK[0]), sec(TL.HERO)
def sub(f=48, d=.26, k=11, drop=40): q = t_(d); return np.sin(2 * np.pi * (f * q + drop * (1 - np.exp(-q * 45)) / 45)) * np.exp(-q * k)
def mixd(*p): n = max(len(y) for y, _ in p); o = np.zeros(n); [o.__setitem__(slice(0, len(y)), o[:len(y)] + y * g) for y, g in p]; return nrm(o)
def thunder(d=1.8): q = t_(d); e = np.exp(-q * 2.6) * (1 + .7 * np.sin(2 * np.pi * 7 * q + 3 * np.sin(2 * np.pi * 2.3 * q))); c = bq(nz(.35), 1400, 12000) * (R.random(int(.35 * SR)) ** 5) * np.exp(-t_(.35) * 14) * 4; return mixd((nrm(bq(nz(d), 32, 520) * e), 1.0), (nrm(c), .75), (sub(38, .7, 5, 70), .8))
def fire(d=.9): q = t_(d); return mixd((nrm(bq(nz(d), 110, 2400) * np.exp(-q * 4.2) * np.minimum(1, q / .03) * (.7 + .3 * np.sin(2 * np.pi * 19 * q))), 1.0), (sub(44, .5, 7), .9))
def beam(d=.55): q = t_(d); f = 96 + 30 * np.exp(-q * 9); p = np.cumsum(f) / SR; y = sat((2 * (p % 1) - 1) + .6 * (2 * ((p * 1.503) % 1) - 1), 2.2); return mixd((nrm(bq(y, 150, 5200) * np.exp(-q * 5)), 1.0), (nrm(bq(nz(d), 2200, 9000) * np.exp(-q * 8)), .45), (sub(46, .4, 8), .8))
def gold(d=2.2): return nrm(modal(d, [294, 587, 883, 1475, 2210, 3300], [1.0, .8, .6, .4, .3, .2], [1, .9, .7, .5, .4, .3]))
def med(s):
    if s["scene"] in ("god", "pages") or s["look"] == "comic": return "comic"
    if s["scene"] == "stack": return "live"
    return {"c_": "comic", "a_": "anim"}.get(s["a"]["n"][:2], "live") if s["scene"] in ("clip", "wide") else "orig"
def voice(s, short):
    m, i = med(s), s["i"]
    if m == "comic": q = t_(.12); return mixd((tear(.12), .85), (np.sin(2 * np.pi * (150 * q + 40 * (1 - np.exp(-q * 60)) / 60)) * np.exp(-q * 34), .9), (nrm(bq(nz(.05), 2500) * np.exp(-t_(.05) * 90)), .5)), .62
    if m == "anim": q = t_(.17); return mixd((np.sin(2 * np.pi * (240 * q + 420 * (1 - np.exp(-q * 30)) / 30)) * np.exp(-q * 22), .8), (nrm(bq(nz(.17), 1800, 9000) * np.exp(-q * 34)), .55), (sub(58, .2, 14), .9)), .60
    if m == "live": return mixd((clank(.55 if short else .8, i), .62), (sub(50, .24, 12), 1.0), (nrm(bq(nz(.08), 900, 7000) * np.exp(-t_(.08) * 60)), .5)), .66
    return boom(.9, 44, .6), .7
for s in S:
    b, t = s["b"], sec(s["b"]); p = float(R.uniform(-.35, .35)); short = s["e"] - s["b"] < .4
    if b >= TL.BLACK[0] or s["a"].get("sig"): continue
    y, g = voice(s, short); FX.add(y, t, g * (.40 + .60 * s["imp"]) * (.85 if short else 1.1), p, .10, .22)
    if s["imp"] >= .8: FX.add(boom(1.4, 38, .9), t, .60 * min(1.25, s["imp"]), 0, .16, .10); FX.add(clank(1.2, s["i"] + 40), t, .28, -p, .16, .2)
    if s["imp"] >= 1.2: FX.add(plate(2.6, 55, s["i"]), t, .40, 0, .3); TN.add(braam(1.7, 36.71 if b < 30 else 32.7), t, .40, 0, .22)
    if s["scene"] == "stack": [FX.add(whoosh(.26, 400, 6500, .7, ((.9, -.1), (-.9, .1))[j % 2]), sec(b + q[5]) - .12, .55, 0, .06) for j, q in enumerate(s["a"]["p"])]
    if s["tr"]:
        nm, db, k = s["tr"]; d = sec(b + db) - t
        if nm == "whip": sg = -np.sign((k.get("d") or (1, 0))[0] or 1); FX.add(whoosh(.46, 300, 6200, .52, (-.9 * sg, .9 * sg)), t - .24, .95, 0, .08)
        if nm == "punch": FX.add(whoosh(.40, 180, 4200, .80, (-.2, .2)), t - .32, .85, 0, .1)
        if nm == "pull": FX.add(whoosh(.50, 200, 5200, .38, (.5, -.5)), t - .20, .85, 0, .1)
        if nm == "wave": FX.add(wavefx(1.0), t - .02, .90, 0, .25)
        if nm == "ink": FX.add(ink(.55), t - .04, .80, .2, .1, .1)
        if nm == "paper": FX.add(tear(.55), t - .03, .95, -.1, .06, .15)
        if nm == "portal": FX.add(wavefx(.8), t - .05, .6, 0, .2); FX.add(servo(.55), t - .02, .35, .2, .1, .2); FX.add(clank(1.0, 9), t + d, .45, 0, .2)
A = lambda y, b, g, pan=0.0, hall=0.0, pl=0.0: FX.add(y, sec(b), g, pan, hall, pl)
def rise(b0, b1, g, f=73.4, up=1.6, hp=(300, 7000)): d = sec(b1) - sec(b0); FX.add(riser(d, f, up, hp), sec(b0), g, 0, .1)
# typed words tick, big words land in metal
for s in S:
    for it in s["ty"]:
        if it["at"] < 0: continue
        t = sec(s["b"] + it["at"])
        if it["an"] == "type": [FX.add(tick(float(R.uniform(1.3, 2.1))), t + i * .038, .10 if s["b"] < 4 else .05, float(R.uniform(-.4, .4)), 0, .2) for i in range(len(TL.TXT[it["key"]]))]
        elif it["an"] == "slam" and it["lay"] != "print": FX.add(whoosh(.20, 400, 5200, .9, (0, 0)), t - .10, .32); FX.add(clank(1.0 + it["size"] / 700, 300 + len(it["key"])), t + .06, .50, 0, .2, .15)
        elif it["an"] in ("rise", "emerge", "track"): FX.add(whoosh(.55, 140, 2400, .55, (-.3, .3)), t - .12, .34, 0, .2)
# ---- 1. hook
A(boom(1.8, 34, .8), 0, .70, 0, .25); A(rev(plate(.7, 80, 5)), 0, .22); A(zap(.5), 1.0, .6, .3, .12); A(boom(1.6, 36), 1.0, .6, 0, .2); A(zap(.5), 1.52, .55, -.3, .1); A(thunder(1.6), 2.0, .85, 0, .3); A(plate(3.0, 49, 8), 3.0, .5, 0, .3)
# ---- 2. arrival: three names, the last one is the heaviest thing so far
A(clank(2.0, 21), 4.0, .6, 0, .25, .1); A(plate(2.4, 73, 22), 6.0, .5, 0, .3); A(clank(2.2, 23), 6.0, .7, 0, .25, .1); rise(6.9, 8.0, .60, 73.4, 1.4); A(boom(3.0, 27.5, 1.2), 8.0, 1.1, 0, .4); A(glassy(1.4, 90, 1200, 8000, .14), 8.0, .45, 0, .25); A(rubble(1.8, 120), 8.0, .70, 0, .2, .1); A(clank(2.4, 24), 8.0, .7, 0, .3, .1)
# ---- 3. every reality
A(zap(.3), 10.1, .3, .4, .1); A(fire(1.0), 11.0, .85, 0, .2); A(zap(.45), 11.5, .55, -.4, .15); A(zap(.35), 11.75, .6, .4, .15); A(thunder(1.5), 12.0, .75, 0, .3); A(rubble(.8, 40, 60, 700), 12.5, .5, 0, .2); A(zap(.5), 13.0, .6, 0, .15); A(glassy(.7, 40, 1500, 9000, .06), 13.0, .4, .2, .2); A(beam(.6), 13.75, .8, .3, .15); A(fire(.7), 14.0, .6, -.2, .15); A(zap(.35), 14.5, .5, .2, .15); A(wavefx(.7), 14.75, .6, 0, .2)
for i, b in enumerate((15.05, 15.25, 15.5, 15.7, 15.95, 16.15, 16.35)): A(tear(.24), b, .42, (-.7, .7)[i % 2], .05, .12); A(whoosh(.34, 240, 5200, .5, ((-.9, .3), (.9, -.3))[i % 2]), b - .15, .45)
rise(17.0, 18.6, .55, 98, 1.5, (500, 9000)); A(boom(3.4, 26, 1.1), 18.6, 1.05, 0, .55); A(clank(2.6, 31), 18.6, .6, 0, .5); q = t_(sec(20) - sec(18.6)); FX.add(nrm(bq(R.normal(size=len(q)), 28, 88)) * np.sin(np.pi * q / q[-1]) ** .7, sec(18.6), .34); A(rev(plate(.8, 62, 12)), 20 - .8 / .685833, .45); A(whoosh(.45, 200, 5400, .97, (0, 0)), 20 - .45 / .685833, .5)
# ---- 4. incursion
n = int((sec(27) - sec(20)) * SR); x = bq(bq(np.cumsum(R.normal(size=n)), 24), None, 120); FX.add(nrm(x) * np.linspace(.25, 1, n) ** 1.3 * np.minimum(1, np.arange(n)[::-1] / (.06 * SR)), sec(20), .70, 0, .05)
for b in (20.12, 20.4, 20.7, 21.05, 23.15, 23.4, 24.1, 25.05, 25.8): A(zap(float(R.uniform(.2, .4))), b, .42, float(R.uniform(-.7, .7)), .2)
A(boom(2.4, 30, 1.1), 20.0, .9, 0, .3); rise(21.4, 23.0, .65, 55, 1.7); A(boom(2.8, 28, 1.2), 23.0, 1.1, 0, .35); A(rubble(2.2, 150, 45, 700), 23.0, .85, 0, .25); A(plate(3.0, 41, 44), 23.0, .5, 0, .3); A(fire(.8), 23.75, .5, .3, .2); A(thunder(1.3), 24.0, .7, 0, .3); A(glassy(.9, 60, 1500, 9000, .10), 24.5, .5, -.2, .2); A(zap(.4), 24.75, .55, .2, .2); A(fire(1.1), 22.0, .8, 0, .25); A(fire(.8), 41.5, .6, 0, .2); A(glassy(1.6, 140, 1500, 11000, .20), 20.0, .8, 0, .22, .15); A(wavefx(.8), 25.5, .55, 0, .2)
A(clank(2.2, 50), 26.0, .8, 0, .25, .1)
for b, g in ((26.16, .6), (26.34, .45), (26.5, .7), (26.62, .5), (26.74, .6), (26.84, .7), (26.93, .8)): A(glassy(.5, 18, 700, 5200, .04), b, g * .75, float(R.uniform(-.5, .5)), .2); A(rubble(.4, 14, 120, 1400), b, g * .75, float(R.uniform(-.4, .4)), .1)
A(boom(1.6, 29, .5), 27.0, .55, 0, .45); A(rev(plate(.66, 55, 13)), 28 - .66 / .685833, .55); A(whoosh(.5, 180, 6000, .97, (0, 0)), 28 - .5 / .685833, .55)
# ---- 5. mortal, king, god
A(boom(2.0, 32, 1.0), 28.0, .9, 0, .3); A(glassy(1.2, 80, 1800, 9000, .14), 28.0, .55, 0, .2); A(clank(2.0, 61), 30.0, .85, 0, .25, .1); A(gold(), 30.0, .30, 0, .3); A(boom(1.6, 40, .8), 30.0, .7, 0, .2); rise(30.9, 32.0, .62, 98, 1.3); A(boom(3.4, 26.5, 1.3), 32.0, 1.15, 0, .45); A(plate(3.6, 32.7, 66), 32.0, .7, 0, .45); A(clank(2.8, 62), 32.0, .7, 0, .35); rise(33.2, 34.0, .5, 130, 1.0, (500, 9000))
for i in range(12): # twelve faces, one pair of eyes: the metal gets smaller and brighter as the camera goes in
    b = 34 + .25 * i; A(clank(2.0 - .125 * i, 700 + i), b, .55 + .030 * i, (-.35, .35)[i % 2], .12, .22); A(sub(46 + 2.2 * i, .20, 13), b, .62); A(whoosh(.17, 500 + 90 * i, 6500, .8, ((-.8, .8), (.8, -.8))[i % 2]), b - .2, .30)
    s = next(z for z in S if z["a"].get("sig") == i + 1); y, g = voice(s, True); A(y, b, .30)
A(boom(3.0, 27.5, 1.2), 37.0, 1.05, 0, .45); A(clank(2.6, 63), 37.0, .8, 0, .35, .1); A(plate(3.4, 36.7, 67), 37.0, .6, 0, .4); rise(38.4, 40.0, .70, 73.4, 2.0); A(zap(.4), 38.5, .5, .3, .15); A(fire(.6), 38.75, .5, -.3, .1); A(zap(.3), 39.2, .55, -.2, .15); A(thunder(.8), 39.42, .5, 0, .2)
# ---- 6. three, two, one
for k, (b, w) in enumerate(((40.0, 40.5), (42.0, 42.5), (44.0, 44.35))):
    A(boom(1.6, 34 - 2 * k, 1.0), b, .85 + .08 * k, 0, .25); A(clank(1.7, 90 + k), w, .8, 0, .25); A(boom(1.4, 38, .8), w, .75, 0, .2); TN.add(braam(1.5, [36.71, 34.65, 32.70][k], 1 + .1 * k), sec(b), .34 + .06 * k, 0, .3)
A(whoosh(.55, 300, 7000, .9, (-.9, .9)), 41.0, .6, 0, .1); A(rubble(1.0, 60), 42.6, .6, 0, .2); A(thunder(.8), 43.25, .5, 0, .2); rise(42.9, 44.86, .85, 98, 2.6, (300, 10000)); A(clank(2.4, 99), 44.72, .95, 0, .1, .1); A(rubble(.3, 24, 90, 2600), 44.70, .8, 0, .1)
# ---- 7. nothing at all; then, very far away, the machine turns over and the year begins to give
QT.add(bq(boom(1.3, 34), None, 260), sec(45.95), .34)   # midnight itself: one low thud under 00:00:00
for b in (47.2, 47.3, 47.4, 47.55, 47.68, 47.8): QT.add(bq(rubble(.25, 8, 90, 600), None, 900), sec(b), .10 + .13 * (b - 47), float(R.uniform(-.3, .3)))
QT.add(rev(plate(.62, 90, 12)) * .8, SIL1 - .62, .42); QT.add(whoosh(.40, 200, 5000, .97, (0, 0)), SIL1 - .395, .38)
# ---- 8. the last world: impact, orbit, every slab locking, water, air, light, and back into his eye
fin = S[-1]; LP = fin["a"].get("loop", .46); H0 = SIL1; W = json.load(open(f"{ROOT}/data/world_motion.json")); HK = (D - H0 - LP) / 7.2; L = np.array(W["locks"]) * HK
FX.add(boom(3.6, 26, 1.4), H0, 1.25, 0, .5); FX.add(glassy(2.4, 200, 700, 9000, .30), H0, .70, 0, .3); FX.add(rubble(2.6, 190, 40, 900), H0, .95, 0, .3); FX.add(plate(4.2, 29, 120), H0, .8, 0, .5); FX.add(clank(2.6, 121), H0, .8, 0, .3); TN.add(braam(3.0, 27.5, 1.2), H0, .55, 0, .4)
for i, l in enumerate(L):
    big = 1.0 if l < 2.15 * HK else .5; r = np.random.default_rng(500 + i); k = t_(.5); f = r.uniform(44, 78); y = np.sin(2 * np.pi * (f * k + 46 * (1 - np.exp(-k * 40)) / 40)) * np.exp(-k * 10) + nrm(bq(nz(.5), 150, 1600) * np.exp(-k * 26)) * .5; FX.add(nrm(y), H0 + l, .58 * big, r.uniform(-.7, .7), .22, .12); FX.add(clank(.8, 500 + i), H0 + l, .16 * big, r.uniform(-.7, .7), .3); FX.add(whoosh(.42, 160, 2600, .92, (r.uniform(-.9, .9), 0)), H0 + l - .40, .20 * big + .04, 0, .1)
for u, p in ((.75, -.8), (1.15, .8), (1.6, -.6), (2.2, .6)): FX.add(whoosh(.8, 90, 1500, .5, (p, -p)), H0 + u, .40, 0, .2)
yr = sec(fin["b"] + next(i["at"] for i in fin["ty"] if i["key"] == "year")); wd = sec(fin["b"] + next(i["at"] for i in fin["ty"] if i["key"] == "end_2")); FX.add(boom(2.2, 32, .5), yr, .75, 0, .35); FX.add(plate(3.4, 36.7, 130), yr, .50, 0, .5); FX.add(boom(2.4, 30, .7), wd, .85, 0, .4); FX.add(plate(3.2, 43.65, 131), wd, .45, 0, .45)
FX.add(whoosh(LP + .30, 160, 7200, LP / (LP + .30), (.3, -.3)), D - LP, .95, 0, .1); FX.add(riser(LP + .25, 110, 2.0, (400, 9000)), D - LP - .25, .55)
# ---- the clock that never stops, and a low pulse on the song's own kicks
for h in range(0, int(2 * TL.BLACK[0])):
    b = h / 2; q = 1.0 if b < 4 or b >= 40 else .5; CK.add(tick(1.0, h % 2 == 1), sec(b), .34 * q * (1 if h % 2 == 0 else .7), -.25 if h % 2 else .25, .10, .30)
    if (10 <= b < 18.5) or (34 <= b < 40): CK.add(tick(1.5), sec(b + .25), .12, .5, 0, .3)
for b in range(4, 45):
    if 18.6 < b < 20 or b == 27: continue
    y = sub(43, .34, 11, 38); CK.add(y, sec(b), .40 if b < 10 else .72 if b < 18.6 else .60)
    if b % 2 and b + .75 < 44.7 and not 18 <= b < 20 and b != 27: CK.add(y, sec(b + .75), .42); CK.add(clank(.45, b % 3 + 200), sec(b + .5), .20, -.3, .08, .25)
def pad(fs, d, a, r, bright=900):
    t = t_(d); y = np.zeros((len(t), 2))
    for f in fs:
        for ch in (0, 1):
            for dt in (-.0025, .0011, .003): y[:, ch] += np.sin(2 * np.pi * f * (1 + dt * (1 if ch else -1)) * t + R.uniform(0, 6.28) + .6 * np.sin(2 * np.pi * f * t)) / (f / 60) ** .45
    y = np.stack([bq(y[:, c], 30, bright) for c in (0, 1)], 1); e = np.clip(t / a, 0, 1) ** 1.5 * np.clip((d - t) / r, 0, 1) ** 1.2; return y / np.abs(y).max() * e[:, None]
TN.add(pad([36.71, 73.42, 110.0, 146.8], sec(10) + .2, .01, .8, 500), 0, .20, hall=.1); TN.add(pad([36.71, 73.42, 87.31, 110.0], sec(10.2), .6, .6, 700), sec(10), .17, hall=.1); TN.add(pad([34.65, 69.3, 103.8, 138.6], sec(8.2), .5, .4, 900), sec(20), .24, hall=.1); TN.add(pad([32.7, 65.41, 98.0, 130.8, 155.6], sec(44.9) - sec(28), .3, .1, 1300), sec(28), .22, hall=.1)
TN.add(pad([36.71, 73.42, 110, 146.83, 220, 293.66, 369.99], D - H0 - .9, 3.0, .9, 2600), H0 + .9, .40, hall=.35); TN.add(pad([146.83, 220, 293.66, 440, 587.33, 739.99], D - H0 - 3.4, 1.8, 1.0, 5000), H0 + 3.4, .20, hall=.4)
# ------------------------------------------------------------------ rooms and stems
def wet(s): return s.x + np.stack([fftconvolve(s.hall[:, c], ir(2.9, 5200, 1)[:, c])[:len(s.x)] * .9 + fftconvolve(s.plate[:, c], ir(.75, 9000, 2)[:, c])[:len(s.x)] * .8 for c in (0, 1)], 1)
fx, tn, ck = wet(FX), wet(TN), wet(CK); i0, i1 = PAD + int(SIL0 * SR), PAD + int(SIL1 * SR); g = np.ones(len(fx)); r = int(.018 * SR); g[i0 - r:i0] = np.linspace(1, 0, r) ** 2; g[i0:i1] = 0; qt = wet(QT); qt[:PAD + int(sec(45.95) * SR)] = 0; fx = fx * g[:, None] + qt; tn *= g[:, None]; ck *= g[:, None]   # nothing rings into the silence, and its first second is digital zero
def wrap(x): y = x[PAD:PAD + N].copy(); e = x[PAD + N:PAD + N + int(1.0 * SR)]; y[:len(e)] += e * np.linspace(1, 0, len(e))[:, None] * .8; h = x[:PAD][-int(.3 * SR):]; y[-len(h):] += h; return y   # what rings over the end comes back at the start
fx, tn, ck = wrap(fx), wrap(tn), wrap(ck); tn *= (1 - .55 * np.clip(follow(np.abs(fx).max(1), np.exp(-1 / (.16 * SR))), 0, 1))[:, None]; os.makedirs(f"{ROOT}/output/stems", exist_ok=True); k = .92 / max(np.abs(z).max() for z in (fx, tn, ck))
for n, z in (("SFX", fx), ("CLOCK", ck), ("TONES", tn)): sf.write(f"{ROOT}/output/stems/{n}.wav", z * k, SR, subtype="PCM_24"); print(n, f"peak {20 * np.log10(np.abs(z * k).max() + 1e-9):.1f} dB, rms {20 * np.log10(np.sqrt((z * k) ** 2).mean() + 1e-9):.1f} dB")
