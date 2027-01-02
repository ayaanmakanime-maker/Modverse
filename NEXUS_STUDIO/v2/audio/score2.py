"""Score of version 2. The four-note clock motif of version 1 (D A F E) stays and every chapter keeps its own instruments;
new are the joints between the chapters, the silences before the important words, and an ending that runs back into the first beat.
usage: score2.py   -> v2/audio/stems/{drums,bass,harmony,melody}.wav     run with .venv-nx"""
import cue2; from cue2 import V2
from bus import *; import time, functools, soundfile as sf
from words import W, E; from cues import T0, T1; import mech as MK; from clockwork import COUNT, GRAB
T = T0; FLING, SNAP, LET = (__import__("cues").FLING, __import__("cues").SNAP, __import__("cues").LET)
DR, BS, HM, ML = Bus(), Bus(), Bus(), Bus(); ALL = (DR, BS, HM, ML)
P = functools.lru_cache(512)(lambda n, d=2.5, v=.6, felt=.6: piano(H(n), d, v, felt)); PK = functools.lru_cache(512)(lambda n, d=.9, v=.6, b=.5: pluck(H(n), d, v, b)); X = functools.lru_cache(256)(lambda n, d=1.6, v=.5: box(H(n), d, v)); S_ = functools.lru_cache(256)(lambda n, d, v=.6: bass(H(n), d, v))
class Grid:
    def __init__(s, a, b, bars, beats=4): s.a, s.bar, s.beat, s.bars = a, (b - a) / bars, (b - a) / bars / beats, bars
    def __call__(s, bar, beat=0.0): return s.a + bar * s.bar + beat * s.beat
MOT = ("D5", "A4", "F5", "E5"); MAJ = ("D5", "A4", "Fs5", "E5")
def motif(bus, f, at, step, g=1.0, notes=MOT, **k): [bus.add(f(n), at + i * step, g, **k) for i, n in enumerate(notes)]
def chord(*n): return [H(x) for x in n]
def hush(a, b, fin=.03, fout=.03, to=0.0, who=ALL): [q.cut(a, b, fin, fout, to) for q in who]
# ================================================================== the countdown, and the hand that stops it
for i, c in enumerate(COUNT): DR.add(taiko(.95, 55 + 4 * i), c, .85 + .1 * i, hall=.25); DR.add(boom(1.1, 40, .8, .7), c, .45, hall=.15); BS.add(sub(H("D1"), .5, .75), c, .6)
HM.add(strings(chord("D4", "A4", "D5"), GRAB + .02, .5, .2, .02, (.15, 1)), 0, .32, hall=.3); HM.add(riser(GRAB - .05, 73, 1.6, v=.5), .05, .45, hall=.15); DR.rev(crash(.6, 1.0), GRAB, .5)
hush(GRAB + .01, GRAB + .34, .012, .02)
HM.add(tonebed(H("D2"), FLING - GRAB - .2, .16), GRAB + .38, .55, hall=.5); ML.add(P("D2", 4, .42), E("N01") + .02, .50, hall=.5); ML.add(P("A5", 2.5, .22), E("N01") + .26, .34, hall=.9); ML.add(P("F5", 2.0, .20), W("N02", "slightly"), .30, hall=.9)
# he lets go: the whole year runs backwards under him
t4, t4b, t5 = T["S04"], T["S04b"], T["S05"]; PASS = (W("N03", "year") + .13, W("N03", "completely") + .15, W("N03", "lost") + .06)
DR.rev(crash(.7, 1.2), FLING + .05, .5); HM.rev(strings(chord("D3", "A3", "D4", "F4"), t4 - FLING + .15, .7, .05, .4), t4 + .15, .45, hall=.3); HM.add(riser(t4 - FLING + .1, 110, 2.0, v=.6), FLING, .42, hall=.2)
g = Grid(t4, PASS[0], 1, 4)
for q in range(16): DR.add(tick(1 + .1 * (q % 2), q % 2 == 1), g(0, q * .25), .16 + .01 * q, p=(-.3, .3)[q % 2], room=.3); ML.add(PK(("D4", "A4", "E5", "F5", "A4", "D5", "A4", "F4")[q % 8], .7, .5, .55), g(0, q * .25), .12 + .012 * q, p=.55 * np.sin(q * 1.9), hall=.25)
for q in range(8): BS.add(S_("D2", g.beat * .46, .55), g(0, q * .5), .36 + .03 * q)
HM.add(strings(chord("D3", "A3", "D4", "F4"), PASS[0] - t4, .6, .2, .05, (.25, 1)), t4, .42, hall=.35); HM.add(riser(min(.9, PASS[0] - t4), 146, 1.2), PASS[0] - min(.9, PASS[0] - t4), .4)
for i, (v, n) in enumerate(((.85, ("D2", "D3")), (.7, ("F2", "F3")), (1.0, ("D2", "A2", "D3", "A3")))): o = PASS[i]; DR.add(boom(1.6, 38, 1, v), o, .80, hall=.3); DR.add(taiko(v, 56), o, .6, hall=.3); HM.add(brass(chord(*n), .5 if i < 2 else 1.5, v * .8), o, .50, hall=.35); DR.add(crash(.5 * v, 2.2), o, .35) if i != 1 else None
HM.add(braam(1.7, H("D1"), 1, .8), PASS[2], .48, hall=.3)
# the walk: a deep tone under his steps; the lights of the year go out
fg = W("N04", "forgotten"); HM.add(tonebed(H("D2"), t5 - t4b + .6, .2), t4b, .6, hall=.3); BS.add(sub(H("D1"), 1.6, .5, .4, .8), t4b + .1, .5); ML.add(P("F4", 2, .30), fg, .45, hall=.8); ML.add(P("E4", 2.5, .28), W("N04", "half"), .42, hall=.8); HM.add(strings(chord("D4", "F4", "A4"), fg - t4b + .1, .35, .4, .5, (.5, 1)), t4b, .16, hall=.5)
# ================================================================== 1 THE WORLD IN MOTION: restrained drums, ticking, low strings
t7, t8, t9 = T["S07"], T["S08"], T["S09"]; g = Grid(t5, t7 - .30, 7); ROOT = ["D", "D", "Bb", "G", "D", "Bb", "A"]; TR = dict(D=("D3", "F3", "A3"), Bb=("D3", "F3", "Bb3"), G=("D3", "G3", "Bb3"), A=("Db3", "E3", "A3"), F=("C3", "F3", "A3"), C=("C3", "E3", "G3")); LOW = {"D": "D2", "Bb": "Bb1", "G": "G1", "A": "A1", "F": "F1", "C": "C2"}
DR.add(taiko(1, 50), t5, .5, hall=.4); BS.add(sub(H("D1"), 1.8, .8, .01, .8, 1.0), t5, .5)
def war(g, b, r, k=1.0, sh=False):
    HM.add(strings(chord(*TR[r]), g.bar * 1.06, .5, .25, .35, bright=.7), g(b), .18 * k, hall=.35)
    for q in range(8): t = g(b, q * .5); BS.add(S_(LOW[r], g.beat * .44, .6), t, (.40 if q in (0, 3, 6) else .26) * k); DR.add(tick(1.0 + .05 * (q % 4 == 0), q % 2 == 1), t, (.15 if q % 2 else .20) * k, p=(-.35, .35)[q % 2], room=.25)
    for q, v in ((0, 1.0), (1.5, .55), (2.75, .5), (3.5, .7)): DR.add(taiko(v, 58 if q == 0 else 72), g(b, q), .50 * k, p=.15 * (q % 2), hall=.22)
    if sh: [DR.add(shaker(.3), g(b, q * .25), .15 * k * (1.5 if q % 4 == 2 else 1), p=.4) for q in range(16)]
for b in range(7): war(g, b, ROOT[b], sh=b >= 2)
motif(ML, lambda n: P(n.replace("5", "3").replace("4", "2"), 2.2, .55, .7), g(0, 1), g.beat, .30, hall=.5); motif(ML, lambda n: P(n, 2, .30), g(3, 2), g.beat * .5, .26, hall=.7)
emp = W("N06a", "empties"); [b_.auto([(0, 1), (emp - .15, 1), (emp + .45, .42), (T["S06c"] - .1, .5), (T["S06c"] + .6, .9), (t7 - 1.0, 1), (999, 1)]) for b_ in (DR, HM, BS)]; HM.add(strings(chord("A4", "Bb4"), t7 - .34 - T["S06c"], .5, 1.8, .03, (.1, 1)), T["S06c"], .17, hall=.3)
hush(t7 - .34, W("N07", "largest") - .05, .05, .01)                                                # nothing at all before the largest disruption in history
lg = W("N07", "largest"); DR.add(boom(2.4, 36, 1, 1), lg - .02, .85, hall=.4); HM.add(braam(2.2, H("D1"), 1, .85), lg, .46, hall=.35); f_ = H("D3") * 2 ** (-2.2 * np.clip(t_(1.1) / .8, 0, 1) ** 1.5); BS.add(sat(osc("saw", f_, hi=2500) * np.exp(-t_(1.1) * 1.6), 1.5) * .5, lg + .30, .45, hall=.3); HM.add(strings(chord("D2", "A2", "Eb3"), t8 - lg + .2, .5, .6, .9), lg + .2, .22, hall=.5)
for i in range(6): DR.add(taiko(.5, 46), lg + .75 + i * (t8 - lg - .8) / 6, .28 * (1 - i / 9), hall=.5)
# the map: lighter, plucked, a little amused
g = Grid(t8, t9, 5); vote = W("N08b", "One"); MP = ["D", "F", "C", "Bb", "A"]; UP = {"D": ("D4", "A4", "F4", "D5"), "F": ("F4", "C5", "A4", "F5"), "C": ("E4", "C5", "G4", "E5"), "Bb": ("F4", "D5", "Bb4", "F5"), "A": ("E4", "Db5", "A4", "E5")}
for b in range(5):
    r = MP[b]; HM.add(strings(chord(*TR[r]), g.bar * 1.06, .5, .25, .35), g(b), .14, hall=.35)
    for q in range(8):
        t = g(b, q * .5); ML.add(PK(UP[r][q % 4] if q < 6 else UP[r][2], .6, .6, .45), g(b, q * .5 + (.02 if q % 2 else 0)), .25, p=.5 * (-1) ** q, hall=.25); DR.add(tick(1.0 + .05 * (q % 4 == 0), q % 2 == 1), t, .13 if q % 2 else .17, p=(-.35, .35)[q % 2], room=.25)
        if q in (0, 3, 6): BS.add(S_(LOW[r], g.beat * .6, .5), t, .36)
    for q, v in ((0, .7), (2.5, .5)): DR.add(taiko(v, 64 if q == 0 else 78), g(b, q), .42, p=.15, hall=.22)
HM.add(brass(chord("D3", "A3", "D4"), .5, .6), vote, .30, hall=.4); DR.add(taiko(1, 54), vote, .45, hall=.35); motif(ML, lambda n: X(n, 1.2, .5), W("N08c", "years", end=True) - .42, .12, .30, hall=.6)
# ================================================================== 2 THE FUTURE ARRIVED EARLY
t9c, t10, t11, t12 = T["S09c"], T["S10"], T["S11"], T["S12"]; CH = [("Bb2", "F3", "A3", "D4"), ("A2", "F3", "C4", "E4"), ("G2", "F3", "Bb3", "D4"), ("Bb2", "F3", "D4", "A4")]
g = Grid(t9, t9c, 3); HM.rev(strings(chord("Bb3", "F4", "A4"), 1.1, .6, .05, .7), t9 + .05, .35, hall=.4); DR.add(boom(2.0, 38, 1, .9), t9 + .02, .6, hall=.4)
lo1 = lambda n: n[:-1] + ("1" if n[:-1] in ("A", "Bb", "G", "B") else "2")
def fut(g, b, c, drums=True, arp=0, k=1.0, br=1900):
    HM.add(pad(chord(*c), g.bar * 1.12, 320, br, .6, .35, .5), g(b), .30 * k, hall=.45); lo = lo1(c[0])
    if drums: [BS.add(S_(lo, g.beat * .40, .5), g(b, q), (.34 if q in (0, 2.5) else .24) * k) for q in (0, .75, 1.5, 2.5, 3.25)]; [DR.add(kick(.8, 46, 120), g(b, q), .42 * k) for q in (0, 2)]; [DR.add(hat(.3, .03, 8500), g(b, q * .25), (.10 + .05 * (q % 4 == 2)) * k, p=.3 * (-1) ** q) for q in range(16) if q % 4]
    else: BS.add(sub(H(lo), g.bar * .9, .5, .05, .5), g(b), .36 * k)
    if arp == 1: [ML.add(fm(H(c[1 + (q * 2) % 3]) * (2 if q % 3 else 4), .5, .5, 2, 1.6), g(b, q * .5), .10 * k, p=.6 * np.sin(q * 2.1 + b), hall=.5) for q in range(8)]
    if arp == 2: a = [H(n) * 2 for n in c]; seq = (0, 2, 1, 3, 2); [ML.add(fm(a[seq[q % 5] % len(a)] * (2 if q % 7 == 0 else 1), .30, .5, 3.01, 1.2 + .15 * (q % 5), .05), g(b, q * .25), (.13 + .02 * (q % 5 == 0)) * k, p=.7 * np.sin(q * 1.3), hall=.3, room=.2) for q in range(16)]
for b in range(3): fut(g, b, CH[b], True, 1)
far = W("N09a", "farther"); HM.add(strings(chord("F4", "A4", "C5"), t9c - far + 1.2, .5, 1.6, 1.0, (.2, 1)), far, .16, hall=.5); motif(ML, lambda n: P(n, 3, .42), W("N09a", "human"), g.beat, .34, hall=.8)
# a dry line alone on the Moon: one held chord, then nothing
HM.add(pad(chord("C3", "G3", "D4", "E4"), W("N09b", "impulse") - t9c - .1, 300, 700, .5, .1, .5), t9c, .20, hall=.6); BS.add(sub(H("C2"), 1.6, .4, .05, .8), t9c, .34); [ML.add(PK(n, .8, .5, .4), W("N09b", "impulse", end=True) + .06 + .11 * i, .24, hall=.5) for i, n in enumerate(("E5", "C5"))]
g = Grid(t10, T["S10b"], 3); yr = W("N10a", "hundred"); C2 = [("D3", "A3", "E4", "F4"), ("Bb2", "F3", "A3", "E4"), ("G2", "D3", "Bb3", "E4")]
for b in range(3): fut(g, b, C2[b], b > 0, 2, .9 + .1 * b)
HM.add(riser(T["S10b"] - yr + .1, 110, 1.6, v=.5), yr - .1, .32, hall=.3); hush(T["S10b"] - .10, T["S10b"] + .02, .04, .01); DR.add(boom(2.2, 38, 1, .9), T["S10b"] + .03, .65, hall=.45)
g = Grid(T["S10b"], t11, 2); fut(g, 0, ("A2", "E3", "Bb3", "Db4"), True, 2, .85, 1300); fut(g, 1, ("A2", "E3", "Bb3", "Db4"), False, 2, .55, 800); un = W("N10b", "understands"); hush(un - .08, t11 + .02, .12, .05, .25, (DR, ML))
g = Grid(t11, t12, 2); HM.add(pad(chord("D3", "A3", "Eb4"), t12 - t11, 260, 700, .5, .5, .5), t11, .22, hall=.5); BS.add(sub(H("D2"), t12 - t11 - .3, .45, .3, .6), t11, .32); motif(ML, lambda n: fm(H(n) * .5, .9, .5, 1.5, 2.2, .2), g(0, 2), g.beat, .16, hall=.5); [DR.add(tick(.9, q % 2 == 1), g(0, q), .15, room=.3) for q in range(8)]
# ================================================================== 3 THE INTERNET LOST ITS MIND
t12b, t13, t14, t14b, t15, t15b, t16, t16b, t17 = [T[k] for k in ("S12b", "S13", "S14", "S14b", "S15", "S15b", "S16", "S16b", "S17")]
g = Grid(t12, t12b, 2); les = W("N12a", "lesson")                                                  # a hopeful little hymn, interrupted by the truth
for b, c in enumerate((("D3", "A3", "D4", "Fs4"), ("G2", "D3", "B3", "D4"))): HM.add(strings(chord(*c), g.bar * 1.05, .5, .4, .2, (.4, 1)), g(b), .24, hall=.45); HM.add(choir(chord(*c[1:]), g.bar, .4, .4, .2), g(b), .12, hall=.6)
[ML.add(P(n, 2.5, .4), g(0, 1 + i * .75), .30, hall=.5) for i, n in enumerate(("Fs4", "A4", "B4", "A4", "D5", "Fs5"))]; hush(t12b - .06, t12b + .30, .02, .02); HM.add(tape_stop(strings(chord("G2", "D3", "B3", "D4"), .7, .5, .01, .05), .55), t12b - .05, .0)
net = W("N12b", "internet"); HM.add(riser(t13 - net + .35, 146, 1.6), net - .35, .46, hall=.15); [BS.add(S_("D2", .09, .7), net + i * (t13 - net) / 12, .18 + .02 * i) for i in range(12)]; [DR.add(snare(.5), t13 - (t13 - net) * (1 - i / 14) ** .8, .10 + .22 * i / 14, room=.2) for i in range(14)]
side = np.ones(TOT, np.float32)
def pump(t): i = PAD + int(t * SR); n = int(.24 * SR); side[i:i + n] = np.minimum(side[i:i + n], .32 + .68 * np.linspace(0, 1, n) ** 1.3)
TRI = dict(D=("D4", "F4", "A4"), F=("C4", "F4", "A4"), C=("C4", "E4", "G4"), G=("B3", "D4", "G4")); BL = dict(D="D2", F="F1", C="C2", G="G1")
def club(g, b, r, k=1.0, lead=True):
    for q in range(4): t = g(b, q); DR.add(kick(1), t, .62 * k); pump(t); DR.add(hat(.5, .07), g(b, q + .5), .30 * k, p=.2); DR.add(clap(.8), t, .30 * k, room=.35) if q % 2 else None; [DR.add(hat(.3, .03, 9000), g(b, q + o), .13 * k, p=-.3) for o in (.25, .75)]; HM.add(pad(chord(*TRI[r]), g.beat * .42, 900, 4200, .6, .004, .06), g(b, q + .5), .26 * k, hall=.12)
    for q in range(8): BS.add(S_(BL[r], g.beat * .42, .8), g(b, q * .5), (.42 if q % 2 else .30) * k)
    if lead: [ML.add(fm(H(TRI[r][(q * 2) % 3]) * (4 if q in (3, 6, 11) else 2), .22, .5, 2, 2.0, .05), g(b, q * .25), .15 * k, p=.6 * np.sin(q * 1.7), hall=.18) for q in (0, 3, 6, 8, 11, 14)]
GO = MK.GOAL; g = Grid(t13, GO - .34, 2)                                                           # the stadium: drums of the stands, the chord climbs to the shot
DR.add(crash(.6), t13, .40); DR.add(boom(1.3, 44, 1, .8), t13, .55)
for b in range(2):
    for q, v in ((0, 1), (.75, .6), (1.5, .8), (2, 1), (2.5, .6), (3, .9), (3.5, .7)): DR.add(taiko(v, 66), g(b, q), .46, p=.2 * np.sin(q * 5), hall=.25)
    [DR.add(clap(.7), g(b, q), .26, room=.5) for q in (1, 2, 2.5, 3.5)]; [BS.add(S_(("D2", "F1")[b], g.beat * .42, .7), g(b, q * .5), .34) for q in range(8)]; HM.add(brass(chord(*(("D3", "A3", "D4"), ("F3", "A3", "C4"))[b]), g.bar * .9, .5, .05, .2, 1800), g(b), .24, hall=.35)
hush(GO - .34, GO + .01, .06, .005); DR.add(boom(2.0, 42, 1, 1), GO + .02, .8, hall=.35); DR.add(crash(.7, 2.6), GO + .02, .42); HM.add(brass(chord("G3", "B3", "D4", "G4"), t14 - GO + .05, .8, .01, .15, 3200), GO + .02, .40, hall=.35); HM.add(strings(chord("G2", "D3", "B3", "D5"), t14 - GO + .1, .8, .03, .2), GO + .02, .34, hall=.35)
g = Grid(t14, t14 + 7.5, 4)                                                                        # an original dance beat at 128 (not the song of the contest)
for b, r in enumerate("DFCG"):
    if g(b) < t15: club(g, b, r)
ban = W("N14a", "Bangaranga"); [ML.add(brass([H(a), H(c)], .15, .6, .004, .03, 5200), ban + q * .46875 / 2, .36, hall=.2, room=.2) for q, (a, c) in enumerate((("A4", "D5"), ("C5", "F5"), ("A4", "D5"), ("G4", "C5")))]
sx = (DR, BS, HM, ML)
def muffle(a, b, hz=420, g0=.75):
    """the party goes on next door: only its low part comes through"""
    i, j = PAD + int(a * SR), PAD + int(b * SR); n = int(.06 * SR); e = np.ones(j - i, np.float32); e[:n] = np.linspace(0, 1, n); e[-n:] = np.linspace(1, 0, n)
    for q in sx:
        for z in (q.x, q.hall, q.room): w = z[i - SR // 2:j].copy(); l = np.stack([bq(w[:, c], None, hz) for c in (0, 1)], 1)[SR // 2:] * g0; z[i:j] = z[i:j] * (1 - e[:, None]) + l * e[:, None]
HM.x *= side[:, None]; BS.x *= (.35 + .65 * side)[:, None]; muffle(t14b - .02, t15)
# a network of machines: dry little signals, and a bass that watches
g = Grid(t15, t15b, 2); nc = W("N15", "No")
for b in range(2):
    for q in range(16): ML.add(blip(H(("D5", "A5", "D6", "F5", "E5")[(q * 3) % 5]), .06, .5, (1, 1.5, .7)[q % 3]), g(b, q * .25), .15, p=.8 * np.sin(q * 2.3), room=.4)
    [BS.add(S_(("D2", "Bb1")[b], g.beat * .3, .5), g(b, q * .5), .30) for q in (0, 3, 6)]; [DR.add(rim(.5), g(b, q), .18, room=.3) for q in (1, 3)]; [DR.add(kick(.6, 46, 90), g(b, q), .32) for q in (0, 2)]; HM.add(pad(chord(*((("D3", "A3", "E4")), ("Bb2", "F3", "D4"))[b]), g.bar * 1.02, 250, 700, .5, .2, .2), g(b), .2, hall=.25)
hush(min(t15b - .02, nc - .30), t16 - .04, .012, .03)                                              # "No comment."
# thirteen years fall over, faster and heavier, then the number
cash = MK.DAY; rs = MK.RISE; [BS.add(S_("D2", .16, .6), t, .18 + .03 * i) for i, t in enumerate(MK.DS)]; HM.add(strings(chord("D3", "A3", "D4"), t16b - t16, .5, .8, .05, (.15, 1)), t16, .30, hall=.3); HM.add(riser(t16b - t16, 73, 2.0), t16, .36); [DR.add(snare(.5), t16b - .8 * (1 - i / 12) ** .8, .08 + .2 * i / 12, room=.2) for i in range(12)]
for i, d in enumerate(MK.DROP): DR.add(kick(1), d, .5); BS.add(S_(("D2", "D2", "F2", "G2", "A2")[i], .3, .7), d, .4)
DR.add(boom(1.8, 40, 1, .9), rs, .8, hall=.3); HM.add(brass(chord("D3", "A3", "D4"), cash - rs - .25, .8), rs, .44, hall=.3); hush(cash - .26, cash - .01, .06, .004)
for o, v in ((0, .9), (W("N16", "day") - cash, 1.0)): DR.add(boom(1.7, 40, 1, v), cash + o, .75, hall=.3); DR.add(clap(.8), cash + o, .35, room=.4); HM.add(brass(chord("D3", "A3", "D4"), .28, v), cash + o, .42, hall=.3)
# ================================================================== 4 INDIA'S YEAR: tanpura, tabla, dhol, bamboo flute
t18, t18b, t18c, t19, t19b, t20, t20c, t21 = [T[k] for k in ("S18", "S18b", "S18c", "S19", "S19b", "S20", "S20c", "S21")]; g = Grid(t17, t21, 13); joke = W("N20b") - .10; won = W("N18", "won"); be = g.beat
ML.add(flute([(0, be * 2.2, H("A4"), .8), (be * 2.2, be * 1.2, H("D5"), .8)], .6), t17 + .05, .30, p=-.12, hall=.6)
[HM.add(tanpura(H(n), 3.6, .5), t17 + i * 1.118, .26, p=(-.3, .2, .3, 0)[i % 4], hall=.25) for i, n in enumerate(("A2", "D3", "D3", "D2") * 7) if t17 + i * 1.118 < joke - .6]
TAL = [("dha", 1.0), ("ge", .5), ("na", .8), ("ti", .5), ("na", .8), ("ke", .4), ("dhi", .8), ("na", .9)]
def bol(k, v): return {"dha": lambda: ge(.9)[:24000] + na(.7)[:24000], "ge": lambda: ge(.7, 92, .7), "na": lambda: na(.8), "ti": lambda: te(.6), "ke": lambda: te(.7), "dhi": lambda: ge(.8, 84, .3)[:24000] * .9 + tin(.6)[:24000]}[k]() * v
CI = [("D3", "A3", "D4", "Fs4"), ("D3", "A3", "D4", "Fs4"), ("G2", "D3", "B3", "G4"), ("D3", "A3", "D4", "Fs4"), ("B2", "Fs3", "D4", "Fs4"), ("A2", "E3", "Db4", "E4"), ("G2", "D3", "B3", "G4"), ("A2", "E3", "Db4", "A4"), ("D3", "A3", "D4", "Fs4"), ("G2", "D3", "B3", "D4"), ("E3", "G3", "B3", "E4"), ("A2", "E3", "A3", "Db4"), ("D3", "A3", "D4", "Fs4")]
orb = lambda t: t19b - .05 < t < t20 - .03                                                         # in orbit there is no drum
for b in range(13):
    if g(b) > joke - .4: break
    big = won - 1.2 <= g(b) < t19 - .2 or g(b) >= t20
    for q, (k, v) in enumerate(TAL):
        t = g(b, q * .5)
        if t < joke and not orb(t): DR.add(bol(k, v), t, .44, p=.12 if k in ("na", "ti", "ke") else -.08, room=.25); DR.add(te(.3), g(b, q * .5 + .25), .18, p=.2, room=.2) if q % 2 and b > 0 else None
    if big: [DR.add(dhol(v, h), g(b, q), .42, p=-.2 if h else .1, room=.25) for q, v, h in ((0, 1, False), (.75, .7, True), (1.5, .8, False), (2, .9, True), (2.75, .6, True), (3, .8, False), (3.5, .8, True)) if g(b, q) < joke and not orb(g(b, q))]; [DR.add(clap(.5), g(b, q), .20, room=.4) for q in (1, 3) if g(b, q) < joke and not orb(g(b, q))]
    HM.add(strings(chord(*CI[b][1:]), g.bar * 1.05, .5, .3, .4), g(b), .15 if not big else .19, hall=.35); lw = lo1(CI[b][0]); [BS.add(S_(lw, be * d, .5), g(b, q), a) for q, d, a in ((0, 1.6, .36), (2.5, .8, .28)) if g(b, q) < joke and not orb(g(b, q))]
FL = [(8, 1.5, "B4"), (9.5, .5, "A4"), (10, 2, "D5"), (13, .5, "Fs5"), (13.5, .5, "G5"), (14, 1, "A5"), (15, 1, "Fs5"), (16, 1, "G5"), (17, .5, "Fs5"), (17.5, .5, "E5"), (18, 2.5, "D5"), (22, .5, "E5"), (22.5, .5, "Fs5"), (23, 1, "A5"), (24, .5, "B5"), (24.5, 2.6, "A5"), (31, .5, "B4"), (31.5, .5, "D5"), (32, 1, "E5"), (33, 1, "Fs5"), (34, 1, "E5"), (35, 2, "D5"), (38, 1, "B4"), (39, 1, "D5"), (40, 1, "E5"), (41, 1, "Fs5"), (42, 2, "A5")]; FL = [(a * be, d * be, H(n), .8) for a, d, n in FL if t17 + (a + d) * be < joke]; ML.add(flute(FL, .6), t17, .30, p=-.12, hall=.55)
CT = MK.CATCH; DR.add(taiko(1, 60), won, .6, hall=.35); DR.add(crash(.5), won, .28); DR.add(dhol(1, False), CT, .6, hall=.3); HM.add(brass(chord("D3", "A3", "D4", "Fs4"), .8, .7), t18c + .02, .30, hall=.35)
ign = MK.IGN; HM.add(riser(t19b - ign, 73, 1.8, v=.5), ign, .34, hall=.3); HM.add(strings(chord("D4", "A4", "D5", "Fs5"), t20 - t19b + .6, .6, .9, .7, (.3, 1)), t19b, .30, hall=.8); HM.add(choir(chord("A4", "D5"), t20 - t19b + .4, .35, .6, .8), t19b, .16, hall=.9); DR.rev(crash(.5, 1.0), t20, .35)
hush(joke, t21 - .02, .03, .05, 0, (DR, BS, ML)); hush(joke + .05, t21 - .02, .25, .05, .12, (HM,)); goa = W("N20b", "Goa"); [ML.add(PK(n, 1.0, .6, .6), goa + .30 + i * .12, .30, p=.2, room=.4) for i, n in enumerate(("A4", "D5", "Fs5", "A5"))]
# ================================================================== 5 THE STORIES WE ALMOST FORGOT: silence first, then piano, heartbeat, far strings
t22, t23, t23b, t24, t24b, t25, t25b, t26, t27 = [T[k] for k in ("S22", "S23", "S23b", "S24", "S24b", "S25", "S25b", "S26", "S27")]; q0 = W("N21", "quiet"); reach = W("N24", "reach"); went = W("N24", "went"); TAKE = MK.TAKE
hush(t21 - .05, t21 + .50, .05, .05)
SEQ = [(q0 - .05, ("D2", "A2", "E3", "F3", "A3")), (t22 + .1, ("Bb1", "F2", "D3", "A3", "C4")), (t23 - .05, ("F2", "C3", "A3", "E4")), (W("N23", "survival"), ("C2", "G2", "E3", "D4")), (t24 + .02, ("G1", "D2", "Bb2", "F3", "A3")), (went, ("Bb1", "F2", "D3", "F4")), (reach + .18, ("D2", "A2", "Fs3", "A3", "E4")), (t25 + .1, ("B1", "Fs2", "D3", "A3")), (W("N25a", "voted"), ("E2", "B2", "G3", "D4"))]
for i, (t, n) in enumerate(SEQ):
    for j, k in enumerate(n): ML.add(P(k, 5.0, .46 - .03 * j, .75), t + j * (.14 if i % 2 else .10), .40, p=-.3 + .15 * j, hall=.65)
for t, n, v in ((q0 + .8, "A4", .34), (t22 + 1.1, "C5", .32), (t22 + 1.7, "A4", .3), (W("N22", "hours"), "D5", .36), (t23b + .6, "C5", .34), (t23b + 1.3, "E5", .32), (t23b + 2.5, "D5", .34), (t24 + 1.0, "D5", .32), (t24 + 1.5, "F5", .32), (went + .5, "A5", .3), (went + 1.0, "F5", .28)): ML.add(P(n, 3.5, v, .7), t, .42, p=.25, hall=.9)
[DR.add(heartbeat(.8), t22 + .15 + i * .78, .34, hall=.1) for i in range(int((t23 - t22 - .2) / .78))]; HM.add(strings(chord("D3", "A3", "D4"), t24 - t22 + .6, .4, 2, 1.2, (.3, 1), .6), t22, .10, hall=.6); HM.add(strings(chord("Bb2", "F3", "D4", "A4"), reach - t24b + .5, .5, 1.5, .25, (.25, 1)), t24b - .3, .19, hall=.6)
HM.add(strings(chord("D3", "A3", "Fs4", "D5"), t25 - reach + 1.2, .6, .2, 1.6, (1, .5)), reach + .18, .26, hall=.7); HM.add(choir(chord("D4", "A4", "Fs5"), t25 - reach + 1.0, .4, .3, 1.4), reach + .18, .15, hall=.9); BS.add(sub(H("D1"), 2.2, .7, .02, 1.5), reach + .18, .46); ML.add(bell(H("D4"), 5, .7), reach + .18, .20, hall=.7)
HM.add(strings(chord("E3", "B3", "G4"), TAKE - W("N25a", "world's"), .4, 1.5, .05, (.2, 1), .8), W("N25a", "world's"), .18, hall=.3); HM.add(strings(chord("B4", "C5"), TAKE - W("N25a", "voted"), .3, .8, .02, (.1, 1)), W("N25a", "voted"), .12, hall=.3); hush(TAKE - .02, W("N25a", "No") - .06, .015, .2); ML.add(P("E2", 4, .44, .8), W("N25a", "No"), .36, hall=.8); ML.add(P("B3", 4, .30, .8), W("N25a", "extra"), .34, hall=.9)
hush(t25b - .10, t25b + .05, .2, .1); HM.add(tonebed(H("D2"), t26 - t25b + .4, .14), t25b, .5, hall=.5); ML.add(P("D4", 4, .32, .8), W("N25b", "technically"), .34, hall=.9); ML.add(P("A3", 5, .36, .8), W("N25b", "one") + .08, .40, hall=.9); ML.add(P("F4", 5, .30, .8), W("N25b", "one") + .40, .34, hall=.9)
# ================================================================== 6 TWELVE MONTHS, THE LAST SECOND, MIDNIGHT
tw = W("N26"); bi = W("N26", "Billions"); sm_ = W("N26", "somehow"); st = W("N26", "still"); hr = W("N26", "here")
for i, n in enumerate(("D3", "E3", "Fs3", "G3", "A3", "B3", "Db4", "D4", "E4", "Fs4", "A4", "D5")): t = tw + .115 * i; ML.add(X(n.replace("3", "5").replace("4", "6") if int(n[-1]) < 5 else "D7", 1.4, .6), t, .28, p=-.6 + 1.2 * i / 11, hall=.6); ML.add(P(n, 2.5, .40 + .03 * i, .4), t, .28, p=-.3 + .6 * i / 11, hall=.4)
HM.add(strings(chord("B2", "Fs3", "D4", "Fs4"), sm_ - bi + .3, .6, .7, .4, (.5, .9)), bi - .1, .28, hall=.5); hush(sm_ - .30, sm_ - .02, .12, .05, .2, (HM, ML)); HM.add(strings(chord("G2", "D3", "B3", "G4", "D5"), hr - sm_ + 1.0, .8, .5, .8, (.45, 1)), sm_, .36, hall=.5); HM.add(choir(chord("D4", "G4", "B4", "D5"), hr - sm_ + 1.0, .6, .8, .8), sm_, .20, hall=.6); [DR.add(taiko(.5 + .5 * i / 6, 60), sm_ + (hr - sm_) * (i / 6) ** .9, .20 + .05 * i, hall=.3) for i in range(7)]; BS.add(sub(H("G1"), hr - sm_ + .6, .7, .1, .6), sm_, .42)
fl = MK.FLICK; HM.add(strings(chord("A2", "E3", "Db4"), fl - t27 + .3, .4, .5, .4, (.5, 1)), t27, .14, hall=.6); ML.add(P("A2", 4, .34, .8), W("N27", "You"), .34, hall=.9); HM.add(riser(SNAP - fl - .04, 146, 1.8, v=.5), fl, .50); HM.rev(strings(chord("D3", "A3", "D4", "Fs4", "A4"), SNAP - fl, .8, .05, .3), SNAP - .08, .50, hall=.3); hush(SNAP - .10, SNAP - .005, .03, .003)
g = Grid(SNAP, T["S30"], 3); [ML.add(bell(H(n), 7, v), SNAP, a, p=p, hall=.5) for n, v, a, p in (("D3", 1, .55, 0), ("D4", .8, .24, .2), ("A3", .8, .20, -.2))]; DR.add(boom(2.8, 36, 1, 1), SNAP, .95, hall=.4); DR.add(crash(.8, 3.2), SNAP, .5, hall=.2); DR.add(taiko(1, 52), SNAP, .7, hall=.4)
t29 = T["S29"]; PR = ((0, ("D3", "A3", "D4", "Fs4", "A4"), "D2"), (.5, ("G2", "D3", "B3", "G4", "B4"), "G1"), (1, ("B2", "Fs3", "D4", "Fs4", "D5"), "B1"), (1.5, ("A2", "E3", "Db4", "E4", "A4"), "A1"), (2, ("G2", "D3", "B3", "D4", "G4"), "G1"), (2.5, ("A2", "E3", "A3", "Db4", "E4"), "A1"))
full = lambda t: t < t29 + .1
for b, c, lo in PR:
    k = 1.0 if full(g(b)) else .55; HM.add(strings(chord(*c), g.bar * .53, .9, .05, .2, bright=1.3 if k == 1 else .8), g(b), .44 * k, hall=.45); HM.add(brass(chord(*c[1:4]), g.bar * .46, .7, .03, .15, 2600), g(b), .24, hall=.35) if k == 1 else None; [BS.add(S_(lo, g.beat * .42, .7), g(b, q * .5), .38 * k) for q in range(4)]
HM.add(choir(chord("D4", "A4", "D5", "Fs5"), t29 - SNAP + .3, .7, .1, .8), SNAP, .24, hall=.6); motif(ML, lambda n: brass(H(n), g.beat * .95, .6, .01, .05, 3800), g(0, 1), g.beat, .30, notes=MAJ, hall=.35); motif(ML, lambda n: P(n, 2.5, .42), t29 + .30, g.beat, .32, notes=MAJ, hall=.8)
for b in range(3):
    for q in range(4):
        t = g(b, q); k = 1 if full(t) else 0
        if k: DR.add(kick(1), t, .60); DR.add(taiko(.9, 60), t, .34, hall=.25) if q % 2 == 0 else DR.add(clap(.8), t, .32, room=.4); [DR.add(dhol(.8, j > 0), g(b, q + .5 * j), .22, p=.2) for j in (0, 1)]
        elif t < E("N29") - .1: DR.add(rim(.4), t, .14, room=.4)
en = E("N29"); hush(en + .10, T["S30"] + .01, .10, .02, .12)
# the time is turned back once more; the last sound pulls into the first beat of the countdown
t30, end = T["S30"], END; L_ = end - t30; n = int(L_ * SR); y = (strings(chord("D3", "A3", "D4", "Fs4"), L_, .8, .05, .05) + .6 * np.r_[bell(H("D4"), L_ + .1, .8)][:n + 9999][:len(strings(chord("D3"), L_, .1, .05, .05))]); HM.rev(y, end - .01, .50, hall=.2); DR.rev(crash(.7, L_), end, .5); HM.add(riser(L_, 73, 2.2, v=.55), t30, .40)
if __name__ == "__main__":
    t_0 = time.time(); os.makedirs(V2 + "/audio/stems", exist_ok=True); N = int(round(END * SR))
    for n_, b_ in dict(drums=DR, bass=BS, harmony=HM, melody=ML).items(): y = b_.out()[PAD:PAD + N]; sf.write(f"{V2}/audio/stems/{n_}.wav", y.astype(np.float32), SR, subtype="FLOAT"); print(n_, "peak", round(float(np.abs(y).max()), 2), "rms dB", round(float(20 * np.log10(np.sqrt((y ** 2).mean()) + 1e-9)), 1))
    print(round(time.time() - t_0, 1), "s")
