"""Sound effects and ambience of version 2. Every cue reads its time from the same constants that move the picture;
his footsteps and the rustle of his hoodie come from the measured performance (cue2.py).
usage: sfx2.py   -> v2/audio/stems/{fx,amb}.wav     run with .venv-nx"""
import cue2; from cue2 import V2, ROOT, move
import numpy as np, math, os, sys, time, functools, subprocess, soundfile as sf
import sh1, sh2, sh3, sh4, sh5, sh6, mech as MK, places as PL
from bus import *; from words import W, E; from cues import T0, T1, PUSH0, FLING, STEPB, LET, SNAP; from clockwork import COUNT, GRAB
FX, AM = Bus(), Bus(); A1 = ROOT + "/audio"; N1 = ROOT + "/narration/crowd"; r = np.random.default_rng(8); ss = lambda a, b, t: float(np.clip((t - a) / (b - a), 0, 1))
@functools.lru_cache(96)
def raw(i, a=0.0, d=None, hp=60):
    """one of the free recordings (audio/raw, see sfx_list.json), from second a, d seconds long, loudest sample = 1"""
    w = f"{A1}/work/{i}.wav"; os.makedirs(A1 + "/work", exist_ok=True)
    if not os.path.exists(w): subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{A1}/raw/{i}.mp3", "-ac", "2", "-ar", str(SR), w], check=True)
    y = sf.read(w, always_2d=True)[0]; on = np.argmax(np.abs(y).max(1) > .03 * np.abs(y).max()); y = y[max(on - 200, 0):] if a == 0 else y[int(a * SR):]; y = y[:int(d * SR)] if d else y; y = bq(y, hp); return y / (np.abs(y).max() + 1e-9)
def f_(y, a=.01, b=.1): return fade(y, a, b)
def voices(n, at, g, **k): y, q = sf.read(f"{N1}/{n}.wav"); y = y if y.ndim == 1 else y.mean(1); FX.add(bq(y / np.abs(y).max(), 160), at, g, **k)
def swish(at, d=.4, g=.34, p=(-.6, .6), peak=.55, **k): FX.add(whoosh(d, peak=peak, p=p, **k), at - d * peak, g, hall=.12)   # the loudest point falls on "at"
def hit(at, g=.5, f=60, h=.10): FX.add(thud(1, f), at, g, hall=h)
def panel(at, p=0, g=.20, k=0): FX.add(ping(1500 + 170 * k, .9, 1), at, g * .55, p=p, hall=.35); FX.add(servo(.18, 1), at - .03, g * .35, p=p)
def text_in(at, g=.16, n=1): [FX.add(ui(1, (i * 5) % 4), at + .045 * i, g, p=.3 * (-1) ** i, room=.3) for i in range(n)]
def title(at, g=.30, f=64): hit(at, g, f); text_in(at, .15, 4); swish(at - .03, .34, g * .7, (-.3, .3))   # a big headline arrives
def counter(a, b, g=.11, r0=16, r1=34):
    x, i = a, 0
    while x < b: z = (x - a) / (b - a); FX.add(blip(880 + 700 * z, .035, 1), x, g * (.6 + .4 * z), p=.25 * (-1) ** i, room=.25); x += 1 / (r0 + (r1 - r0) * z); i += 1
def boomer(at, g=.5, d=1.6): FX.add(boom(d, 40, 1, 1), at, g, hall=.2)
def line(a, b, f0=300, f1=900, g=.10, p=(-.4, .4)):
    """a red line draws itself: a thin glowing tone that climbs with it"""
    d = b - a; t = t_(d); f = f0 * (f1 / f0) ** (t / d); y = (np.sin(2 * np.pi * np.cumsum(f) / SR) + .35 * np.sin(2 * np.pi * np.cumsum(f * 2.01) / SR) + .25 * nrm(bq(nz(d), 2500, 8000))[:len(t)]) * (.75 + .25 * np.sin(2 * np.pi * 19 * t)); q = (np.interp(t, [0, d], p) + 1) * np.pi / 4; y = fade(y, .04, min(.15, d * .4)); FX.add(np.stack([y * np.cos(q), y * np.sin(q)], 1), a, g, hall=.25)
def bed(a, b, lo, hi, g, fin=.25, fout=.25, who=AM, am=None, **k):
    """steady air of a place between two moments; am = (speed, depth): slow movement"""
    d = b - a + fout; y = nrm(bq(np.stack([nz(d), nz(d)], 1), lo, hi)); t = np.arange(len(y)) / SR; y = y * (1 - am[1] + am[1] * (.5 + .5 * np.sin(2 * np.pi * am[0] * t + 1)))[:, None] if am else y; who.add(f_(y, fin, fout), a, g, **k)
def rotor(d, hz=12.5, far=.5):
    """a helicopter far away: blades cut the air"""
    t = t_(d); p = (np.sin(2 * np.pi * hz * t) * .5 + .5) ** 3; y = nrm(bq(nz(d), 70, 260 + 900 * (1 - far))) * (.25 + .9 * p) + .35 * np.sin(2 * np.pi * 27 * t) * (.4 + .6 * p); return nrm(y)
def murmur(d, n=16, seed=3):
    """many people talking quietly in a big hall, no words"""
    q = np.random.default_rng(seed); N = int(d * SR); o = np.zeros((N, 2)); tt = np.arange(N) / SR
    for i in range(n): k = int(d * 5.2) + 3; e = np.interp(tt, np.linspace(0, d, k), np.clip(q.normal(.35, .45, k), 0, 1) * (q.random(k) > .25)); f0 = q.uniform(95, 210) * (1 + .06 * np.sin(2 * np.pi * q.uniform(.3, 1) * tt + i)); s_ = np.sign(np.sin(2 * np.pi * np.cumsum(f0) / SR)) * .4 + .5 * q.normal(size=N); f1 = q.uniform(380, 700); y = bq(s_, f1 * .7, f1 * 1.5) + .4 * bq(s_, 1100, 2100); p = q.uniform(0, np.pi / 2); o += (y * e)[:, None] * np.array([np.cos(p), np.sin(p)])
    return nrm(bq(o, 140, 2400))
def servers(a, b, g=.10):
    """fans and transformers of the machine room"""
    d = b - a; t = t_(d); y = nrm(bq(np.stack([nz(d), nz(d)], 1), 120, 900)) * .8 + .22 * np.stack([np.sin(2 * np.pi * 100 * t) + .5 * np.sin(2 * np.pi * 200 * t), np.sin(2 * np.pi * 100 * t + .7) + .5 * np.sin(2 * np.pi * 300 * t)], 1)[:len(nz(d))]; AM.add(f_(y, .2, .2), a, g); [FX.add(blip(1800 + 900 * r.random(), .025, 1), a + .2 + r.random() * max(d - .4, .1), .022, p=r.uniform(-.8, .8), room=.5) for _ in range(int(d * 3))]
def space(a, b, g=.085): AM.add(f_(tonebed(41, b - a + .5, 1), .4, .5), a, g, hall=.6); bed(a, b, None, 180, g * .5, .4, .5)
def chants(a, b, g, lo=200, hi=3000, src="438", at=1.0, fin=.25, fout=.3): AM.add(f_(bq(raw(src, at, b - a + fout), lo, hi), fin, fout), a, g)
def roar(d, lo=26, hi=420, cr=150): y = nrm(bq(nz(d), lo, hi)) * .8; c = nrm(crackle(d, cr, 260, 5800))[:len(y)]; y[:len(c)] += .5 * c; return sat(y, 1.6)
# ================================================================== the countdown, interrupted
cr = f_(raw("462", 1.0, 4.0), .004, .4); AM.add(cr[:int((GRAB + .05) * SR)], 0, .34); AM.add(f_(raw("2110", 2.0, 4.0), .004, .4)[:int((GRAB + .05) * SR)], 0, .22)
for w, off in zip(("c1", "c2", "c3", "c4", "c5", "c6"), (0, .02, .01, -.01, .03, 0)):
    y, q = sf.read(f"{N1}/{w}.wav"); y = y if y.ndim == 1 else y.mean(1); h = int(.02 * SR); e = np.sqrt(np.convolve(y * y, np.ones(h) / h, "same")); on = (e > e.max() * .12).astype(int); idx = np.where(np.diff(np.r_[0, on, 0]) != 0)[0].reshape(-1, 2); seg = []
    for a, b in idx:
        if seg and a - seg[-1][1] < .12 * SR: seg[-1][1] = b
        elif b - a > .05 * SR: seg.append([a, b])
    k = int(w[1])
    for (a, b), c in zip(seg[:3], COUNT): z = y[max(a - int(.03 * SR), 0):b + int(.06 * SR)]; z = bq(z / np.abs(y).max(), 170); FX.add(f_(z, .004, .04), c + off - .02, .33 if k < 4 else .24, p=(-.7, .6, .05, -.35, .8, .3)[k - 1], room=.35, hall=.30)
for i, (at, v) in enumerate(((.02, .5), (.42, .5), (.78, .6), (1.15, .6), (1.45, .7))): AM.add(f_(raw(("2989", "1689", "2994", "524", "2993")[i], 0, 1.8), .002, .3), at, .42 * v)
for c in COUNT: FX.add(tock_big(1), c, .56, hall=.25)
FX.add(cloth(.5), GRAB - .46, .5); swish(GRAB - .10, .46, .40, (-.8, .1)); [b.cut(GRAB + .015, GRAB + .22, .010, .02) for b in (FX, AM)]                                   # everything stops inside one sample of a second
FX.add(clank(1.0, 3, 1), GRAB - .012, .70, hall=.35); FX.add(boom(1.6, 42, .8, 1), GRAB, .55, hall=.25); FX.add(tape_stop(raw("462", 2.0, 2.0), .55), GRAB + .02, .34); FX.add(ping(2350, 3.4, 1), GRAB + .04, .09, hall=1.0)
bed(GRAB + .25, FLING, None, 210, .050, .5, .3); [FX.add(ping(r.choice([2093, 2489, 2794, 3136, 4186]), 1.0, 1), GRAB + .45 + i * .21 + .1 * r.random(), .014 + .012 * r.random(), p=r.uniform(-.9, .9), hall=1.0) for i in range(int((FLING - GRAB - .5) / .21))]     # the paper hangs still and turns a little
[FX.add(groan(.42, 1), GRAB + o, .050, p=-.2, hall=.4) for o in (.55, 1.25)]; [FX.add(ratchet(.10, 30, 34, 1), GRAB + o, .07, hall=.3) for o in (.60, .98, 1.62)]             # the hand of the clock pulls against his grip
FX.add(step(1, 1), STEPB + .20, .34, hall=.35); FX.add(cloth(.35), STEPB + .05, .28); FX.add(raw("1064", 0, 1.0), PUSH0 - .62, .13, hall=.15)
FX.add(clank(.7, 8, .8), PUSH0 - .02, .42, hall=.2); FX.add(groan(.5, 1), PUSH0 + .06, .34, hall=.15); FX.add(ratchet(FLING - PUSH0 + .25, 9, 66, 1), PUSH0, .36, hall=.15); FX.add(clank(.9, 11, 1), FLING, .44, hall=.25); swish(FLING + .16, .8, .44, (-.8, .8), .3)
t4, t4b, t5 = T0["S04"], T0["S04b"], T0["S05"]; FX.add(ratchet(t4 - FLING + .3, 30, 120, 1), FLING + .05, .24, hall=.2); FX.add(whoosh(1.5, 200, 7000, .80, (-.8, .8), 1), t4 - 1.18, .46, hall=.15); AM.rev(raw("462", 1.0, 1.5), t4 + .05, .34); [AM.rev(firework(1, .3), FLING + .35 + .26 * i, .20) for i in range(4)]
# through the twelve months, and the three lines of the title
tt = np.linspace(t4, sh1.PASS[0], 400); yy = np.array([sh1.y04(float(v)) for v in tt]); swish(t4 + .10, .9, .44, (.7, -.7), .35)
for i in range(12):
    y0 = 2.6 + 5.2 * i; k = np.where(np.diff(np.sign(yy - y0)) != 0)[0]
    if len(k): at = float(tt[k[0]]); swish(at, .26, .15 + .012 * (12 - i), (-.9, .9) if i % 2 else (.9, -.9)); FX.add(ping((1175, 1397, 1760, 2093, 2349)[i % 5], .6, 1), at, .045, p=(-.8, .8)[i % 2], hall=.4)
for i, o in enumerate(sh1.PASS): swish(o, .40, (.34, .28, .46)[i], (-.15, .15), .5, lo=130, hi=5200); hit(o, (.46, .36, .60)[i], 54); FX.add(clank(1.3, 20 + i, 1), o + .02, (.20, .16, .30)[i], hall=.3)
bed(t4, t4b + .2, 60, 420, .055, .5, .6)
fo = W("N04", "forgotten") + .12
for i in range(12):
    if i % 2 == (i // 4) % 2: at = fo + .05 + .035 * i; FX.add(ui(1, i % 4), at, .20, p=(-.8, .8)[i % 2], hall=.25); FX.add(thud(1, 74 - 2 * i), at, .13, p=(-.5, .5)[i % 2], hall=.4); FX.add(f_(nrm(bq(nz(.09), 900, 9000)) * np.sign(np.sin(2 * np.pi * 120 * t_(.09))), .001, .01), at - .06, .05, p=(-.8, .8)[i % 2])
bed(t4b, t5, 40, 170, .06, .3, .2)
# ================================================================== 1 the world in motion
t5b, t6, t6b, t6c, t7, t8, t8b, t8c, t9 = [T0[k] for k in ("S05b", "S06", "S06b", "S06c", "S07", "S08", "S08b", "S08c", "S09")]
bed(t5, t6b, 90, 620, .040, .3, .5); bed(t6c, t7 + .1, 90, 560, .032, .3, .3); hum = lambda a, b, g: AM.add(f_(np.sin(2 * np.pi * 50 * t_(b - a)) + .4 * np.sin(2 * np.pi * 150 * t_(b - a)), .3, .3), a, g); hum(t5, t8, .018); [FX.add(ping(720, 1.0, 1), t5 + .5 + 1.9 * i, .05, p=(-.5, .5)[i % 2], hall=.6) for i in range(int((t6b - t5 - .6) / 1.9))]
d5 = t5b - t5; y = rotor(d5 + .5, 12.5, .55); AM.add(f_(np.stack([y * np.linspace(.9, .35, len(y)), y * np.linspace(.35, .9, len(y))], 1), .7, .4), t5, .15, room=.3); title(W("N05") + .03, .32, 58); swish(t5 + .03, .5, .30, (.5, -.3), .4); cc = sh2.CCST; hit(cc - .04, .55, 50); text_in(cc, .15, 3); swish(cc + .1, .6, .16)
fl = sh2.FLY; y = rotor(1.7, 13.2, .35); AM.add(f_(np.stack([y * np.linspace(1, .3, len(y)), y * np.linspace(.4, .8, len(y))], 1), .25, .9), fl - .10, .17, room=.3); line(fl + .9, fl + 2.0, 260, 820, .10, (.5, -.3)); FX.add(ping(988, 1.4, 1), fl + 1.95, .15, p=-.3, hall=.5); title(fl + .36, .26, 66)
title(W("N06a", "US"), .32, 56); sk = sh2.STRK; boomer(sk, .58, 2.0); hit(sk, .40, 44, .5); [FX.add(ping(392 - 40 * j, 1.6, 1), sk - .1 + .3 * j, .07, hall=.9) for j in range(3)]; swish(t6 + .02, .45, .28, (.7, -.5))
# at sea: wind, water, and the lights of the ships go out
em = sh2.EMP; swish(t6b + .02, .8, .30, (-.5, .5), .4); bed(t6b - .1, t6c + .3, 180, 1500, .060, .5, .5, am=(.37, .6)); bed(t6b, t6c, None, 130, .05, .5, .4); text_in(sh2.NARR, .14, 3); FX.add(ping(620, 1.2, 1), sh2.NARR, .13, hall=.6)
[FX.add(blip(1250 - 52 * i, .11, 1, .55), em - .60 + .066 * i, .13 * (1 - .03 * i), p=-.5 + i * .06, hall=.35) for i in range(16)]; FX.add(bq(brass([73.4, 110.0], 1.9, 1, .25, .9, 420), None, 700), em + .12, .20, p=.35, hall=.9)
swish(t6c, .40, .26); f0, f5 = t6c + .55, sh2.FIF; [(FX.add(clank(.8, 40 + i, 1), f0 + .07 * i + .16, .20, p=-.5 + .25 * i, room=.35), FX.add(thud(1, 92), f0 + .07 * i + .16, .22, p=-.4 + .2 * i)) for i in range(5)]; hit(f5, .46, 54); FX.add(clank(1.0, 47, 1), f5, .22, hall=.35); text_in(f5 - .08, .15, 3)
# the largest disruption: we stand in the film of the blockade (wind, water, the helicopter it was filmed from), the camera leaves it backwards, then the barrels fall
lg = t7 + .98; bed(t7 - .06, t7 + .95, 200, 2400, .085, .08, .8, am=(.5, .5)); y = rotor(1.9, 13.0, .25); AM.add(f_(np.stack([y, np.roll(y, 400)], 1), .08, 1.0), t7 - .05, .15, room=.2); swish(t7 + .74, 1.2, .50, (-.25, .25), .55, lo=110, hi=5200); FX.add(ping(294, 1.6, 1), t7 + .80, .10, hall=.8)
boomer(lg, .66, 2.2); hit(lg, .46, 42, .4); counter(t7 + .95, t7 + 1.95, .085, 20, 46); text_in(lg, .15, 4)
for i in range(16): at = t7 + 1.02 + .088 * ((i * 5) % 16) + math.sqrt(2 * (2.13 - PL.TOP - .05) / 5.2); an = 2 * math.pi * i / 16; at < t8 - .1 and (FX.add(clank(.6 + .3 * (i % 3), 60 + i, 1), at, .16, p=.7 * math.cos(an), hall=.3), FX.add(thud(1, 70 + 5 * (i % 4)), at, .21, p=.5 * math.cos(an), hall=.2))
# the United Nations: a hall full of quiet voices; 164 lights; one single no
AM.add(f_(murmur(t9 - t8 + .3), .5, .5), t8 - .05, .15, hall=.5); bed(t8, t9, 50, 300, .028, .4, .4); title(W("N08a", "September") - .08, .28, 62); mp = sh2.MAPW; swish(mp, .6, .24, (-.4, .4)); FX.add(ping(784, 1.6, 1), mp, .14, hall=.7)
on = sh2.ONE; n = 164; [FX.add(ui(1, i % 4), t8b + .05 + (on - t8b - .15) * (i / n) ** .9, .035 + .045 * i / n, p=r.uniform(-.95, .95), room=.35) for i in range(n)]; FX.add(riser(on - t8b - .1, 180, 1.2, v=1), t8b, .15); hit(on - .03, .62, 46, .4); FX.add(fm(98, .9, 1, 1.003, 2.5, .4), on - .02, .22, hall=.5)
swish(sh2.SHW - .16, .5, .30, (-.5, .5)); sz = sh2.SIZ; FX.add(groan(.9, 1), sz - .75, .12, hall=.5); swish(sz - .15, .9, .34, (-.2, .2), .6, lo=120, hi=2600); hit(sz + .02, .46, 48); text_in(sz - .3, .15, 4)
y0_, y1_ = sh2.Y0_, sh2.Y1_; swish(t8c, .36, .24); FX.add(ratchet(y1_ - y0_ + .15, 14, 46, 1), y0_ - .05, .24, room=.25); [FX.add(ui(1, i % 4), y0_ + (y1_ - y0_) * i / 30, .05, p=.3 * (-1) ** i) for i in range(30)]; FX.add(ping(1320, 1.4, 1), y1_ + .12, .20, hall=.5); hit(y1_ + .12, .34, 58); text_in(y1_ + .1, .14, 2)
# ================================================================== 2 the future arrived early
t9b, t9c, t10, t10b, t11, t12 = [T0[k] for k in ("S09b", "S09c", "S10", "S10b", "S11", "S12")]; fw = sh3.FLEW
d_ = fw - t9 + .35; AM.add(f_(roar(d_), .01, .30), t9 - .02, .50); boomer(t9, .62, 1.8); [FX.add(clank(1.2, 80 + i, 1), t9 + .05 + .30 * i, .16, hall=.3) for i in range(2)]; title(sh3.APR, .22, 70)
swish(fw, .5, .44, (.7, -.7), .55, lo=150, hi=8000); FX.add(boom(1.5, 46, .25, 1), fw + .02, .42, hall=.5); space(fw, t10 - .1, .10); [FX.add(chirp(1 + i, .16), fw + .45 + .5 * i, .34, p=.3 * (-1) ** i, room=.5) for i in range(2)]; line(fw + .2, t9b, 260, 620, .05, (-.5, .5))
fa, hm = sh3.FAR, sh3.HOMEW; swish(t9b, .6, .24, (-.4, .4)); counter(fa - .1, hm + .15, .075, 18, 40); line(t9b + .1, hm + .2, 220, 1300, .06, (.3, -.3)); FX.add(ping(1175, 1.8, 1), hm + .22, .24, hall=.8); hit(hm + .22, .34, 52, .4)
swish(t9c, .5, .14, lo=120, hi=1800); [FX.add(chirp(7 + i, .2), t9c + .5 + 1.6 * i, .12, p=.5, hall=.6) for i in range(2)]
# the cathedral of numbers: a note for every zero the camera passes, a gate for every date
swish(t10, .6, .32, (-.7, .7)); tt = np.linspace(t10, T1["S10"], 700); yy = np.array([float(sh3.y10(float(v))) for v in tt]); bed(t10, t11, 60, 420, .034, .5, .4); SC = (587.3, 698.5, 880, 1046.5, 1174.7, 1396.9, 1760)
for i, z in enumerate(PL.ZEROS):
    k = np.where(np.diff(np.sign(yy + 2.5 - (z * .5 if PL.ZEROS[-1] > 40 and yy[-1] < 40 else z))) != 0)[0]; at = float(tt[k[0]]) if len(k) else t10 + .3 + (T1["S10"] - t10 - .6) * i / len(PL.ZEROS); FX.add(ping(SC[i % 7] * (1 if i < 9 else 2) , 1.6, 1), at, .085, p=.6 * (-1) ** i, hall=.7)
for yr, gy, nm in sh3.GATE10:
    k = np.where(np.diff(np.sign(yy - gy)) != 0)[0]
    if len(k): at = float(tt[k[0]]); swish(at, .7, .32, (-.5, .5) if yr % 2 else (.5, -.5), .5, lo=110, hi=3600); hit(at, .30, 50, .5)
line(t10 + .1, T1["S10"], 180, 760, .05, (-.5, .5)); title(sh3.PRF - .12, .22, 66); counter(sh3.BEAT, sh3.YRS + .05, .055, 18, 36)
[FX.add(ui(1, i % 4), t10b + .04 + (sh3.LNS - t10b + .2) * (i / 150) ** .8, .035 + .05 * r.random(), p=r.uniform(-.95, .95)) for i in range(150)]; hit(t10b + .02, .42, 50); swish(t10b + .3, 1.2, .24, (0, 0), .5, lo=200, hi=3000); nh = sh3.NOH; FX.add(tape_stop(raw("462", 1.0, 1.0), .25), nh - .28, .05); hit(nh - .03, .60, 40, .5); text_in(nh, .14, 3)
servers(t11, t12 + .1, .11); co = sh3.CON + .05; [FX.add(f_(nrm(bq(nz(.05), 800, 9000)) * np.sign(np.sin(2 * np.pi * 180 * t_(.05))), .001, .004), co + o, .12, p=.3, room=.3) for o in (.02, .10, .16, .28, .33)]; FX.add(fm(146.8, 1.6, 1, 1.007, 1.1, .8), sh3.INS - .2, .08, hall=.5); text_in(W("N11", "lives") - .1, .12, 3); FX.add(groan(.3, 1), co + .1, .06, hall=.3)
# ================================================================== 3 the internet lost its mind
t12b, t13, t13b, t14, t14b, t15, t15b, t16, t16b, t17 = [T0[k] for k in ("S12b", "S13", "S13b", "S14", "S14b", "S15", "S15b", "S16", "S16b", "S17")]
servers(t12, t13, .07); hu, le = sh3.HUM, sh3.LES; panel(hu - .30, .0, .22, 1); swish(hu - .22, .5, .22, (.2, 0)); k15 = 15; [FX.add(ui(1, i % 4), hu + .05 + (le - hu - .15) * i / k15, .13, p=-.2 + .03 * i, room=.3) for i in range(k15)]; un = sh3.UNF
FX.add(f_(fm(196, .22, 1, 1.0, 2.2, .3), .004, .05), un - .30, .20, hall=.2); FX.add(f_(fm(146.8, .34, 1, 1.0, 2.2, .3), .004, .08), un - .12, .22, hall=.3); hit(un - .30, .22, 80)                                                                                             # nothing found
ac, ne = sh3.ACC, sh3.NET
for i in range(15): at = ac - .25 + .085 * i; swish(at + .12, .34, .17, (.9, -.5) if i % 2 else (-.9, .5)); FX.add(pop(1, 460 + 70 * (i % 6)), at + .22, .14, p=(-1) ** i * .6, room=.3); FX.add(blip(1046.5 * 2 ** ((0, 4, 7, 12)[i % 4] / 12), .07, 1), at + .28, .05, p=(-1) ** i * .7, room=.4)
FX.add(glassy(.6, 40), t13 - .05, .18, hall=.2); swish(t13 - .02, .9, .48, (-.2, .2), .58, lo=150, hi=8000)
chants(t13 - .05, t13b, .17, 200, 4200); AM.add(f_(raw("3022", 1.0, 1.6), .2, .3), t13b - .2, .18); title(sh4.D39 - .02, .30, 66); fb = sh4.FB_; swish(fb - .2, .5, .26, (.2, 0)); FX.add(pop(1, 190), fb, .30, room=.3); hit(fb, .34, 92); go = MK.GOAL
FX.add(thud(1, 128), go - .42, .95, room=.4, hall=.15); FX.add(pop(1, 150), go - .42, .30); FX.add(whoosh(.5, 400, 7000, .7, (-.5, .4), 1), go - .44, .44); FX.add(nrm(bq(nz(.34), 1500, 9000) * np.exp(-t_(.34) * 11)), go + .01, .22, p=.3, room=.3); AM.add(f_(raw("3022", 1.0, 3.6), .02, 1.2), go, .62); AM.add(f_(raw("462", 3.0, 3.2), .05, 1.2), go + .05, .48)
wh_ = lambda d: nrm(np.sin(2 * np.pi * (2850 * t_(d) + 6 * np.sin(2 * np.pi * 31 * t_(d)))) + .2 * bq(nz(d), 2000, 6000)) * np.minimum(1, t_(d) / .02); [FX.add(f_(wh_(d), .01, .05), go + o, .10, p=-.3, hall=.4) for o, d in ((.62, .22), (.90, .55))]; text_in(go + .1, .14, 4)
# the contest: the crowd of the hall, flames on the word
AM.add(f_(bq(raw("2110", 1.0, 4.0), 200, 6000), .1, .5), t14, .24); AM.add(f_(raw("462", 9.0, 3.0), .05, .6), t14, .22); title(sh4.BUL + .08, .34, 62); ba = sh4.BAN; [hit(ba + .042 * i, .18 + .02 * i, 84 - 3 * i) for i in range(10)]; FX.add(f_(nrm(bq(nz(1.0), 300, 7000)) * np.exp(-t_(1.0) * 4), .004, .2), ba, .30, hall=.3); boomer(ba, .58); AM.add(f_(raw("3022", 2.0, 2.0), .01, .9), ba, .50); [swish(ba + .03 + .06 * i, .42, .18, (-.9, .9) if i % 2 else (.9, -.9)) for i in range(3)]
chants(t14b, t15, .14, 120, 620, "2110", 3.0, .2, .3); sr = sh4.STR; swish(t14b + .05, .5, .20); [(FX.add(ui(1, i), sr - .12 + .07 * i, .24, room=.3), FX.add(thud(1, 92 + 10 * i), sr - .10 + .07 * i, .20)) for i in range(4)]; FX.add(ping(1568, .9, 1), sr + .2, .14, hall=.4)
# a network of machines
servers(t15, t16, .10)
for m in sh4.MSG: a = t15 - .25 + m[0]; (t15 - .05 < a < t15b) and (FX.add(pop(1, 520 + 60 * (m[1] if isinstance(m[1], int) else 1)), a + .02, .22, p=.2, room=.3), [FX.add(ui(1, k % 4), a + .30 + .03 * k, .07, p=.2, room=.25) for k in range(12)], FX.add(ping(1318, .6, 1), a + .9, .05, hall=.3))
swish(sh4.HUS - .05, .5, .20, (-.2, .1)); panel(sh4.HUS, -.2, .20, 2); FX.add(thud(1, 74), t15b + .10, .34); FX.add(clank(.5, 31, 1), t15b + .12, .14, room=.3); nc = sh4.NOC; [FX.add(ui(1, 3), nc + .05 + .09 * i, .12, room=.3) for i in range(3)]
cr_ = nrm(sum(np.sin(2 * np.pi * f * t_(.05)) * (np.sin(2 * np.pi * 62 * t_(.05)) > 0) for f in (4300, 4550)) * np.hanning(len(t_(.05)))); [FX.add(cr_, t15b + .42 + o + b_, .042, p=.55, hall=.6) for b_ in (0, .70) for o in (0, .075, .15) if t15b + .42 + o + b_ < t16 - .1]
# thirteen years as stone slabs, then four billion
bed(t16, t17, 40, 260, .05, .3, .4); FX.add(cloth(.3), MK.DP - .25, .22)
for i, d in enumerate(MK.DS): v = .25 + .055 * i; FX.add(groan(.22, 1), d, .05 * v * 2, hall=.3); at = (MK.DS[i + 1] if i + 1 < len(MK.DS) else d + .30) + .02; FX.add(thud(1, 96 - 4 * i), at, v, p=.1 * (-1) ** i, hall=.28); FX.add(nrm(bq(nz(.22), 300, 5200) * np.exp(-t_(.22) * 20)), at, .10 + .018 * i, p=.15 * (-1) ** i, hall=.25)
boomer(MK.DS[-1] + .34, .60, 1.8)
for i, d in enumerate(MK.DROP): FX.add(thud(1, 60 - 2 * i), d, .66, p=-.5 + .25 * i, hall=.25); FX.add(clank(1.4, 90 + i, 1), d, .30, p=-.5 + .25 * i, hall=.3); [FX.add(ping(2637 + 300 * ((i + k) % 4), .4, 1), d + .03 + .03 * k, .06, p=-.5 + .25 * i, hall=.3) for k in range(3)]
text_in(W("N16", "GTA") - .05, .15, 3); boomer(MK.RISE, .62, 2.0); FX.add(groan(.5, 1), MK.RISE, .16, hall=.4); FX.add(paper(.9), MK.RISE + .1, .30, hall=.2); FX.add(paper(1.1), MK.RISE + .5, .22, p=-.4, hall=.2); dy = MK.DAY; FX.add(clank(.5, 31, 1), dy, .34, room=.3); [FX.add(ping(f, 1.0, 1), dy + .02 + .05 * i, .16, p=.3 * (-1) ** i, hall=.4) for i, f in enumerate((2093, 2637, 3136))]; hit(dy, .52, 52); text_in(dy, .15, 3)
# ================================================================== 4 India's year
t18, t18b, t18c, t19, t19b, t20, t20b, t20c, t21 = [T0[k] for k in ("S18", "S18b", "S18c", "S19", "S19b", "S20", "S20b", "S20c", "S21")]
swish(t17 + .05, .8, .30, (-.7, .7)); bed(t17, t18, 120, 800, .03, .4, .4, am=(.3, .5)); i_ = sh5.IND; hit(i_, .40, 54); [FX.add(ping(1175 * 2 ** ((0, 4, 7, 12, 16)[i % 5] / 12), .9, 1), i_ + .05 + .07 * i, .055, p=r.uniform(-.9, .9), hall=.5) for i in range(12)]; o6 = sh5.ONE6; [FX.add(pop(1, 380 + 50 * i), o6 - .12 + .05 * i, .24, p=-.5 + .2 * i, room=.3) for i in range(6)]; FX.add(ping(1568, 1, 1), W("N17", "six") - .05, .18, p=-.1, hall=.4)
chants(t18 - .05, t18c + 1.2, .15, 200, 3000, "438", 6.0); hi = MK.HIT; title(sh5.MAR - .03, .28, 64); [FX.add(bq(step(1, i % 2), 140, 2600), hi - 1.0 + .12 * i, .10 + .02 * i, p=.4, room=.3) for i in range(4)]; swish(hi - .30, .5, .22, (.5, 0)); FX.add(thud(1, 140), hi - .20, .20, room=.3)
bat = nrm(modal(.16, [410, 830, 1480, 2450], [.020, .014, .008, .005], [1, .8, .6, .4]) + bq(nz(.16), 1200, 9000) * np.exp(-t_(.16) * 190) * .6); FX.add(sat(bat, 2.0), hi, 1.0, room=.5, hall=.3); hit(hi, .40, 70); FX.add(whoosh(1.5, 500, 5200, .25, (-.3, .5), 1), hi + .03, .36, hall=.2); AM.add(f_(raw("3022", .6, 6.0), .15, 2.2), hi + .10, .50); AM.add(f_(raw("462", 4.0, 5.0), .3, 2.0), hi + .15, .28)
ca = MK.CATCH; FX.add(whoosh(.5, 500, 6000, .9, (.5, 0), 1), ca - .46, .30); FX.add(nrm(modal(.14, [230, 520, 1150], [.03, .016, .008], [1, .7, .4]) + .7 * bq(nz(.14), 500, 5200) * np.exp(-t_(.14) * 60)), ca, .80, room=.35); FX.add(thud(1, 110), ca, .34); FX.add(cloth(.35), ca - .05, .40); AM.add(f_(raw("3022", 3.0, 2.6), .03, 1.2), ca + .08, .44); title(W("N18", "host") - .05, .22, 66)
for i in range(3): at = (t18c + .25 + .32 * i) if i < 2 else sh5.THR - .05; FX.add(ping((1175, 1480, 1760)[i], 1.4, 1), at, .22, p=-.4 + .4 * i, hall=.45); hit(at, .26 if i < 2 else .5, 78 if i < 2 else 56)
FX.add(f_(raw("2990", 0, 2.0), .005, .6), sh5.THR, .34); FX.add(paper(.8), sh5.THR + .05, .18, hall=.2); AM.add(f_(raw("462", 8.0, 2.6), .05, .9), sh5.THR, .36)
ig = MK.IGN; bed(t19, ig, 60, 600, .035, .3, .1); title(sh5.JUL - .03, .24, 66); [FX.add(blip(990, .05, 1), ig - .54 + .18 * i, .10, room=.4) for i in range(3)]; AM.add(f_(roar(t19b - ig + .25, 30, 420, 170), .03, .20), ig, .58); FX.add(boom(2.0, 40, 1, 1), ig, .66, hall=.3); FX.add(f_(nrm(bq(nz(1.4), 1500, 9000)) * np.exp(-t_(1.4) * 2), .01, .3), ig, .16); swish(t19b, .5, .40, (-.3, .3), .8, lo=140, hi=7000)
space(t19b, t20, .09); ob = sh5.ORB; [FX.add(chirp(3 + i, .16), t19b + .35 + .8 * i, .26, p=.3, room=.5) for i in range(2)]; FX.add(servo(1.0, 1), t19b + .5, .030, hall=.5); counter(ob - .25, ob + .5, .06, 20, 40); FX.add(ping(1480, 1.8, 1), ob + .5, .20, hall=.7); [FX.add(ping((1175, 1760)[i], 1.2, 1), a_, .12, p=.3, hall=.6) for i, a_ in enumerate((sh5.VER, W("N19", "try")))]
sg, bi, ni, bg = sh5.SGN, sh5.BILL, sh5.NIN, sh5.BEG; swish(t20 + .15, .9, .30, (-.5, .5), .5, lo=160, hi=3600); title(sh5.DEC, .26, 64); FX.add(ping(988, 1.2, 1), W("N20a", "India"), .17, p=.3, hall=.5); FX.add(ping(1319, 1.2, 1), sg + .45, .17, p=-.4, hall=.5); FX.add(scribble(.45), sg - .12, .30, p=.05, room=.3); line(sg, sg + .62, 260, 820, .11, (.4, -.4)); hit(sg + .60, .40, 56)
[FX.add(ping(r.choice([1760, 2093, 2349, 2794]), .5, 1), bi - .5 + .7 * r.random(), .018, p=r.uniform(-.9, .9), hall=.5) for _ in range(50)]; title(bi - .12, .30, 60); bed(t20, t20c, 100, 700, .026, .4, .3)
D_ = max(bg - ni + .10, .5); swish(t20b, .36, .22); [(FX.add(paper(.15), ni - .12 + D_ * (i / 19) ** .86, .34 + .01 * i, p=.25 * (-1) ** i, room=.25), FX.add(ui(1, i % 4), ni - .12 + D_ * (i / 19) ** .86 + .10, .08)) for i in range(19)]; FX.add(thud(1, 66), ni - .12 + D_ + .1, .40); FX.add(ping(1320, 1.2, 1), ni - .12 + D_ + .1, .14, hall=.4)
servers_g = bed(t20c, t21, 120, 700, .022, .3, .3); panel(sh5.CHAT2[0][0] - .2, -.4, .22, 2); swish(sh5.CHAT2[0][0] - .15, .4, .22, (-.8, -.3)); [(FX.add(pop(1, 420 if m[1] == "sys" else (640, 720, 760, 820)[i % 4]), m[0] + .01, .28, p=-.35, room=.3), m[1] != "sys" and FX.add(ping(1568, .5, 1), m[0] + .03, .08, p=-.35, room=.3)) for i, m in enumerate(sh5.CHAT2)]; FX.add(ping(784, .9, 1), sh5.CHAT2[-1][0] + .02, .10, p=-.35, hall=.4)
# ================================================================== 5 the stories we almost forgot
t22, t23, t23b, t24, t24b, t25, t25b, t26, t27, t28, t29, t30 = [T0[k] for k in ("S22", "S23", "S23b", "S24", "S24b", "S25", "S25b", "S26", "S27", "S28", "S29", "S30")]
bed(t21, t22 + .3, 50, 320, .034, .6, .5); un_ = sh6.UNDER + .28
at, i = t22 + .10, 0
while at < t23 - .05: FX.add(bq(step(1, i % 2), 110, 2600), at, .34, p=.15 * (-1) ** i, room=.35, hall=.1); i % 2 == 0 and FX.add(f_(nrm(bq(nz(.20), 700, 3800)), .05, .09), at + .10, .05, p=.1); at += .325; i += 1
bed(t22, t23, 150, 900, .030, .5, .4, am=(.2, .5)); AM.add(f_(bq(raw("462", 4.0, 3.4), 200, 1200), .9, .6), t22, .07); counter(t22 + .1, un_, .045, 14, 30); FX.add(ping(880, 2.2, 1), un_, .26, hall=.7); hit(un_, .46, 54); AM.add(f_(raw("502", 0, 2.4), .15, 1.0), un_ + .05, .22, hall=.15)
AM.add(f_(tonebed(65.4, t24 - t23 + .4, 1), .4, .5), t23, .075, hall=.5); FX.add(glassy(.6, 20, 3000, 9000), t23 + .05, .08, hall=.5); FX.add(pop(1, 300), t23 + .30, .20, room=.3); swish(t23b - .02, .5, .40, (0, 0), .8, lo=160, hi=6000)
bed(t23b, t24, 70, 420, .055, .3, .3, am=(.5, .6)); [FX.add(pop(1, 180 + 240 * r.random()), t23b + .1 + (t24 - t23b - .3) * r.random(), .05, p=r.uniform(-.8, .8), hall=.5) for _ in range(16)]; db_ = sh6.DBL; FX.add(boom(1.2, 48, .6, 1), db_ + .36, .44, hall=.3); FX.add(ping(660, 1.6, 1), db_ + .36, .16, hall=.6); title(db_ - .10, .18, 70)
SC_ = (0, 2, 4, 7, 9, 12, 14, 16, 19, 21, 24, 26, 28, 31); [FX.add(pop(1, 340 + 16 * i), db_ + .02 + .050 * i, .16, p=-.6 + .1 * i, room=.25) for i in range(7)]; [(FX.add(box(H("F4") * 2 ** (SC_[i] / 12), 1.3, 1), db_ + .34 + .068 * i, .15, p=-.6 + .09 * i, hall=.5), FX.add(pop(1, 420 + 24 * i), db_ + .34 + .068 * i, .14, p=-.6 + .09 * i)) for i in range(14)]
we, re_ = sh6.WENT - .05, sh6.TB24; d_ = we - t24 + .25; AM.add(f_(bq(roar(d_, 30, 260, 70), None, 1700), .06, .25), t24, .34); FX.add(boom(1.3, 44, .5, 1), t24 + .03, .40, hall=.3); title(W("N24", "1977") - .05, .24, 62); swish(we, .6, .36, (0, 0), .62, lo=130, hi=7000); space(we, t25, .075); FX.add(ping(1760, 2.4, 1), we + .35, .07, hall=1.0)
ta = sh6.TA24; [FX.add(tick(1.15, i % 2 == 1), ta + (re_ - ta) * i / 24, .075, p=.35 * (-1) ** i, hall=.5) for i in range(1, 24)]; line(ta, re_, 300, 1200, .07, (-.2, .3)); FX.add(whoosh(.9, 200, 5000, .85, (0, 0), 1), re_ - .80, .22, hall=.3); FX.add(ping(1480, 3, 1), re_, .28, hall=1.0); FX.add(ping(740, 3, 1), re_, .18, hall=1.0); hit(re_, .44, 46, .5)
# the works of the clock, the extra second, his fingers
tk = MK.TAKE; x_, i = t25 - .02, 0; bed(t25, t25b, 60, 420, .034, .3, .3)
while x_ < tk - .25: FX.add(tick(.85, i % 2 == 1), x_, .34, hall=.45); FX.add(tock_big(.5), x_, .15, hall=.3); [FX.add(ui(1, k % 4), x_ + .125 * k, .035, p=.5 * (-1) ** k, room=.3) for k in range(1, 4)]; x_ += .5; i += 1
title(sh6.OCT - .05, .24, 60); vo = sh6.VOT; [FX.add(nrm(modal(.18, [310, 690, 1240], [.05, .025, .012], [1, .6, .35]) + .5 * bq(nz(.18), 400, 3000) * np.exp(-t_(.18) * 70)), vo + .02 + .19 * i, .46, room=.4, hall=.35) for i in range(2)]
FX.add(modal(1.4, [2093, 3520, 5274], [.25, .16, .08], [1, .6, .3]) * .5, tk - .62, .14, p=.3, hall=.5); FX.add(fade(blip(1500, .6, 1, .35), .002, .1), tk - .60, .12, p=.3, hall=.5); FX.add(cloth(.30), tk - .25, .34); FX.add(clank(.6, 70, 1), tk, .40, hall=.3); FX.add(modal(1.8, [1568, 2349, 4186], [.4, .25, .12], [1, .5, .3]) * .5, tk, .30, p=.2, hall=.8); hit(tk, .40, 60); FX.add(groan(.5, 1), tk + .02, .22, hall=.4); FX.add(clank(1.2, 71, 1), tk + .10, .26, hall=.4)
no_ = sh6.NOM; title(no_ - .02, .24, 54); [FX.add(tick(1 + .01 * i, i % 2 == 1), no_ + .30 + .05 * i ** 1.3, .12 * (1 - i / 12), p=-.7 + 1.4 * i / 11, hall=.4) for i in range(11)]
bed(t25b, t26, None, 210, .045, .4, .4); te_ = sh6.TECH; FX.add(modal(1.6, [1568, 2349, 4186], [.4, .25, .12], [1, .5, .3]) * .5, te_ - .1, .07, p=.1, hall=.9); text_in(te_, .11, 2); FX.add(tick(.8), W("N25b", "one") + .35, .15, hall=.9)
# ================================================================== 6 twelve months, the last second, midnight
tw = sh6.TWE; swish(t26 + .1, .8, .20, (.4, -.4), .5, lo=120, hi=2400); bed(t26, t27, 50, 300, .030, .4, .4)
for i in range(12): at = tw - .05 + .115 * i; FX.add(tock_big(.55 + .035 * i), at, .32, p=-.6 + 1.2 * i / 11, hall=.35); panel(at, -.8 + 1.6 * i / 11, .14, i % 6)
bl = sh6.BILS; FX.add(glassy(1.9, 240, 2100, 12000, .55), bl - .1, .34, hall=.45); FX.add(whoosh(sh6.SOM - bl + .3, 200, 6000, .7, (-.9, .9), 1), bl - .1, .30, hall=.2); [FX.add(ping(r.choice([1760, 2093, 2349, 2794, 3520]), .6, 1), bl + (sh6.SOM - bl) * r.random(), .02, p=r.uniform(-.95, .95), hall=.7) for _ in range(44)]; hit(sh6.HERE, .40, 48, .4)
bed(t27, SNAP, None, 210, .05, .3, .05); k_ = t27 + .12; i = 0
while k_ < MK.FLICK - .2: FX.add(tick(.8, i % 2 == 1), k_, .18, hall=.9); k_ += .5; i += 1
fl_, le_ = MK.FLICK, LET; FX.add(cloth(.25), fl_ - .18, .26); FX.add(modal(1.2, [2793, 4186, 6270], [.3, .2, .1], [1, .6, .35]) * .6, fl_, .44, hall=.5); d_ = le_ - fl_; t = t_(d_); sp_ = np.abs(np.sin(np.pi * (9 * t + 12 * t ** 2))) ** 6; FX.add(f_(nrm(np.sin(2 * np.pi * 3520 * t) + .6 * np.sin(2 * np.pi * 5274 * t)) * (.1 + sp_), .01, .01), fl_ + .03, .13, p=-.1, hall=.5); swish(le_ - .12, .5, .28, (0, .1), .8)
FX.add(clank(.9, 70, 1), le_, .56, hall=.3); FX.add(tock_big(1), le_ + .01, .60, hall=.3); [b.cut(le_ + .07, SNAP - .002, .02, .002, .1) for b in (FX,)]
FX.add(tock_big(1), SNAP, .70, hall=.4); FX.add(clank(1.6, 74, 1), SNAP, .34, hall=.4); FX.add(clank(.7, 75, 1), SNAP + .22, .26, p=.3, hall=.3); FX.add(f_(whoosh(1.1, 200, 9000, .2, (-.9, .9), 1), .002, .2), SNAP, .50, hall=.2); [FX.add(paper(.9), SNAP + .05 + .35 * i, .20, p=(-.5, .5)[i % 2], hall=.25) for i in range(4)]
AM.add(f_(raw("462", .8, 9.0), .02, 2.4), SNAP + .02, .50); AM.add(f_(raw("3022", .5, 7.0), .05, 2.5), SNAP + .10, .34)
for n, at, g, p in (("h1", SNAP + .35, .34, -.4), ("h2", SNAP + .41, .34, .45), ("h3", SNAP + .45, .26, .0), ("h4", SNAP + .53, .20, .7)): voices(n, at, g, p=p, room=.35, hall=.35)
FW = [f for f in ("2989", "1689", "2994", "524", "2993", "3104", "2991", "2990") if os.path.exists(f"{A1}/raw/{f}.mp3")]
for i, (o, v, p) in enumerate(((.02, 1, -.5), (.40, .8, .6), (.78, .9, -.1), (1.2, .7, .8), (1.6, .9, -.7), (2.05, .8, .3), (2.5, .8, -.4), (3.0, .6, .6), (3.6, .5, -.2), (4.3, .42, .5), (5.1, .34, -.5))): SNAP + o < t30 and (AM.add(f_(raw(FW[i % len(FW)], 0, 2.4), .002, .6), SNAP + o, .40 * v), AM.add(firework(1, .45 + .3 * (i % 2)), SNAP + o + .05, .42 * v, p=p, hall=.2))
title(W("N28", "2027") - .02, .36, 50); en = E("N29"); FX.add(modal(1.4, [2349, 3520, 5274], [.3, .2, .1], [1, .6, .35]) * .5, en + .30, .12, p=.2, hall=.8); swish(t30, .5, .40, (0, 0), .8, lo=150, hi=7000)
# everything runs backwards into the first beat of the countdown
L_ = END - t30; AM.rev(f_(raw("462", 1.0, L_ + .05), .05, .02), END, .0); y = f_(raw("462", 1.0 + .05, 3.0), .004, .01)[:int(L_ * SR)][::-1].copy(); q = np.linspace(.25, 1, len(y))[:, None] ** 1.3; AM.add(y * q, END - len(y) / SR, .34); y = f_(raw("2110", 2.0 + .05, 3.0), .004, .01)[:int(L_ * SR)][::-1].copy(); AM.add(y * np.linspace(.2, 1, len(y))[:, None], END - len(y) / SR, .22)
FX.add(ratchet(L_ - .05, 110, 14, 1), t30, .30, hall=.2); FX.add(whoosh(L_, 200, 7000, .9, (.7, -.2), 1), t30, .40, hall=.15); [AM.rev(firework(1, .3), t30 + .35 + .28 * i, .22) for i in range(3)]; FX.rev(tock_big(1), END, .22)
# ================================================================== his feet and his clothes, from the measured performance
SOFT = {"S18b": 900, "S18c": 900, "S13": 900, "S07": 4000}; HALL = {"S04b": .35, "S26": .40, "S02": .35, "S16": .35, "S16b": .35, "S12": .12, "S14": .10}; n_s = n_c = 0
for a, m in move().items():
    if a not in T0: continue
    A_, B_ = T0[a], T1[a]
    for t, sd, v, d in m["steps"]:
        if A_ - .02 < t < B_ - .04: y = step(1, sd > 0); FX.add(bq(y, None, SOFT[a]) if a in SOFT else y, t, float(np.clip(.62 * (.45 + .55 * v) * (2.0 / max(d, 1.2)) ** .6, .12, .62)), p=.10 * sd, hall=HALL.get(a, .18), room=.12); FX.add(thud(.7, 76), t, .12 * v); n_s += 1
    for t, L, v in m["cloth"]:
        t0, t1 = max(t, A_ - .05), min(t + L, B_ + .02); k = max(1, int(round((t1 - t0) / .42)))
        for j in range(k):
            w = (t1 - t0) / k
            if w > .08: FX.add(cloth(min(w * 1.25, .7)), t0 + j * w, .10 + .17 * v * (1 - .3 * (j % 2)), p=.12 * (-1) ** j, room=.15); n_c += 1
if __name__ == "__main__":
    c_0 = time.time(); os.makedirs(V2 + "/audio/stems", exist_ok=True); print("steps", n_s, "cloth", n_c)
    for n, b in (("fx", FX), ("amb", AM)): y = b.out()[PAD:PAD + int(round(END * SR))]; sf.write(f"{V2}/audio/stems/{n}.wav", y.astype(np.float32), SR, subtype="FLOAT"); print(n, "peak", round(float(np.abs(y).max()), 2), "rms dB", round(20 * np.log10(np.sqrt((y ** 2).mean()) + 1e-9), 1))
    print("written", round(time.time() - c_0, 1), "s")
