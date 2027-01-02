"""Original score of episode 001. One four-note clock motif (D A F E) runs through every chapter and comes home in major at midnight.
usage: score.py   -> audio/stems/{drums,bass,harmony,melody}.wav     run with .venv-nx"""
from bus import *; import time, functools, soundfile as sf
import acts as AC, ch1, ch2, ch3, ch4, ch5, ch6; from film import W, E, FREEZE, COUNT
DR, BS, HM, ML = Bus(), Bus(), Bus(), Bus(); T5, T9, T12, T17, T21, T26, T27, T28, T29 = ch1.T5, ch1.T9, ch3.T12, ch3.T17, ch4.T21, ch6.T26, ch6.T27, ch6.T28, ch6.T29
P = functools.lru_cache(512)(lambda n, d=2.5, v=.6, felt=.6: piano(H(n), d, v, felt)); K = functools.lru_cache(512)(lambda n, d=.9, v=.6, b=.5: pluck(H(n), d, v, b)); X = functools.lru_cache(256)(lambda n, d=1.6, v=.5: box(H(n), d, v)); S_ = functools.lru_cache(256)(lambda n, d, v=.6: bass(H(n), d, v))
class Grid:
    """bars and beats of one chapter; the tempo is chosen so that the chapter holds whole bars"""
    def __init__(s, a, b, bars, beats=4): s.a, s.bar, s.beat, s.bars = a, (b - a) / bars, (b - a) / bars / beats, bars
    def __call__(s, bar, beat=0.0): return s.a + bar * s.bar + beat * s.beat
MOT = ("D5", "A4", "F5", "E5"); MAJ = ("D5", "A4", "Fs5", "E5")
def motif(bus, f, at, step, g=1.0, notes=MOT, **k): [bus.add(f(n), at + i * step, g, **k) for i, n in enumerate(notes)]
def chord(*n): return [H(x) for x in n]
# ------------------------------------------------------------------ the interruption
for i, c in enumerate(COUNT): DR.add(taiko(.9, 55 + 4 * i), c, .8 + .1 * i, hall=.25); BS.add(sub(H("D1") * (1 + .0 * i), .5, .7), c, .6)
HM.add(strings(chord("D4", "A4", "D5"), FREEZE + .02, .5, .2, .02, (.15, 1)), 0, .30, hall=.3); HM.add(riser(2.3, 73, 1.6, v=.5), FREEZE - 2.3, .42, hall=.15); DR.rev(crash(.6, 1.1), FREEZE, .45)
for b in (DR, BS, HM, ML): b.cut(FREEZE + .01, FREEZE + .30, .015, .02)
HM.add(tonebed(H("D2"), T_["lines"][1]["t0"] - 3.1 + 2.2, .16), FREEZE + .35, .55, hall=.5); ML.add(P("D2", 4, .42), E("N01") + .05, .55, hall=.5); ML.add(P("A5", 2.5, .22), E("N01") + .30, .35, hall=.9)
# ------------------------------------------------------------------ into 2026: pulses, plucked figures, a swell
T3, T4 = AC.T3, AC.T4; g = Grid(T3, T4, 2); mind = W("N03", "completely")
for b in range(2):
    for q in range(8): BS.add(S_("D2", g.beat * .46, .55), g(b, q * .5), .34 + .03 * (b * 8 + q)); DR.add(tick(1 + .1 * (q % 2), q % 2 == 1), g(b, q * .5), .16, p=(-.3, .3)[q % 2], room=.3)
    for q in range(16): n = ("D4", "A4", "E5", "F5", "A4", "D5", "A4", "F4")[q % 8]; ML.add(K(n, .7, .5, .55), g(b, q * .25), .10 + .012 * (b * 16 + q), p=.55 * np.sin(q * 1.9), hall=.25) if q * .25 + b * 4 > .9 else None
HM.add(strings(chord("D3", "A3", "D4", "F4"), g.bar * 2 + .05, .6, 1.2, .1, (.12, 1)), T3, .42, hall=.35); HM.add(riser(T4 - mind + .1, 110, 1.8), mind - .1, .45, hall=.2); DR.add(taiko(1, 58), mind, .55, hall=.3); DR.add(taiko(1, 62), mind + .32, .45, hall=.3); DR.rev(crash(.6, 1.6), T4 + .12, .55)
# the walk: only a deep tone under his steps, then the title
HM.add(tonebed(H("D2"), AC.HIT - T4 + .3, .2), T4, .6, hall=.3); BS.add(sub(H("D1"), 1.6, .5, .4, .8), T4 + .1, .5); ML.add(P("F4", 2, .30), W("N04", "forgotten"), .45, hall=.8); ML.add(P("E4", 2.5, .28), W("N04", "half"), .42, hall=.8)
HIT = AC.HIT; HM.add(riser(.85, 146, 1.2), HIT - .85, .4)
for i, (o, v, n) in enumerate(((0, .85, ("D2", "D3")), (.24, .7, ("F2", "F3")), (.48, 1.0, ("D2", "A2", "D3", "A3")))): DR.add(boom(1.5, 38, 1, v), HIT + o, .75, hall=.3); DR.add(taiko(v, 56), HIT + o, .6, hall=.3); HM.add(brass(chord(*n), .55 if i < 2 else 1.3, v * .8), HIT + o, .50, hall=.35); DR.add(crash(.5 * v, 2.2), HIT + o, .35) if i != 1 else None
HM.add(braam(1.6, H("D1"), 1, .8), HIT + .48, .45, hall=.3); s0 = (T5 - HIT - .76) / 4; motif(ML, lambda n: brass(H(n), s0 * .95, .55, .01, .05, 3800) + .6 * np.pad(X(n, .5, .5), (0, 99999))[:int(round(s0 * .95 * SR))], HIT + .76, s0, .42, p=.0, hall=.35)
# ------------------------------------------------------------------ 1 THE WORLD IN MOTION: restrained drums, ticking, low strings
g = Grid(T5, T9, 12); ROOT = ["D", "D", "Bb", "G", "D", "A", "D", "F", "C", "D", "Bb", "A"]; TR = dict(D=("D3", "F3", "A3"), Bb=("D3", "F3", "Bb3"), G=("D3", "G3", "Bb3"), A=("Db3", "E3", "A3"), F=("C3", "F3", "A3"), C=("C3", "E3", "G3")); drop = W("N07") + .55
for b in range(12):
    r = ROOT[b]; low = {"D": "D2", "Bb": "Bb1", "G": "G1", "A": "A1", "F": "F1", "C": "C2"}[r]; tense = b < 7
    HM.add(strings(chord(*TR[r]), g.bar * 1.06, .5, .25, .35, bright=.7 if tense else 1.0), g(b), .17 if tense else .15, hall=.35)
    for q in range(8):
        t = g(b, q * .5)
        if tense: BS.add(S_(low, g.beat * .44, .6), t, .40 if q in (0, 3, 6) else .26)
        elif q in (0, 3, 6): BS.add(S_(low, g.beat * .6, .5), t, .36)
        DR.add(tick(1.0 + .05 * (q % 4 == 0), q % 2 == 1), t, .15 if q % 2 else .20, p=(-.35, .35)[q % 2], room=.25)
    for q, v in ((0, 1.0), (1.5, .55), (2.75, .5), (3.5, .7)) if tense else ((0, .7), (2.5, .5)): DR.add(taiko(v, 58 if q == 0 else 72), g(b, q), .50, p=.15 * (q % 2), hall=.22)
    if b >= 2 and tense: [DR.add(shaker(.3), g(b, q * .25), .15 * (1.5 if q % 4 == 2 else 1), p=.4) for q in range(16)]
    if not tense:                                                                                # the map: light plucked figures
        up = {"D": ("D4", "A4", "F4", "D5"), "F": ("F4", "C5", "A4", "F5"), "C": ("E4", "C5", "G4", "E5"), "Bb": ("F4", "D5", "Bb4", "F5"), "A": ("E4", "Db5", "A4", "E5")}[r]
        for q in range(8): ML.add(K(up[q % 4] if q % 8 < 6 else up[2], .6, .6, .45), g(b, q * .5 + (.02 if q % 2 else 0)), .24, p=.5 * (-1) ** q, hall=.25)
motif(ML, lambda n: P(n.replace("5", "3").replace("4", "2"), 2.2, .55, .7), g(0, 1), g.beat, .30, hall=.5); motif(ML, lambda n: P(n, 2, .30), g(2, 2), g.beat * .5, .26, hall=.7); motif(ML, lambda n: X(n, 1.2, .5), W("N08", "years", end=True) + .02, .14, .30, hall=.6)
DR.add(taiko(1, 50), W("N05", "Caracas"), .55, hall=.4); BS.add(sub(H("D1"), 1.8, .8, .01, .8, 1.0), W("N05", "Caracas"), .5); x0 = W("N06", "empties"); [b.auto([(0, 1), (x0 - .1, 1), (x0 + .5, .45), (ch1.T7 - .1, .55), (ch1.T7, 1), (999, 1)]) for b in (DR, HM)]
f_ = H("D3") * 2 ** (-2.2 * np.clip(t_(1.1) / .8, 0, 1) ** 1.5); BS.add(sat(osc("saw", f_, hi=2500) * np.exp(-t_(1.1) * 1.6), 1.5) * .5, drop, .5, hall=.3); [b.cut(drop + .02, g(7) - .02, .04, .02, .12) for b in (DR, HM)]                                                                          # the cliff takes the music with it
# ------------------------------------------------------------------ 2 THE FUTURE ARRIVED EARLY: electronic pulses, wide chords
g = Grid(T9, T12, 12); CH = [("Bb2", "F3", "A3", "D4"), ("A2", "F3", "C4", "E4"), ("G2", "F3", "Bb3", "D4"), ("C3", "G3", "D4", "E4"), ("Bb2", "F3", "D4", "A4"), ("D3", "A3", "E4", "F4"), ("Bb2", "F3", "A3", "E4"), ("G2", "D3", "Bb3", "E4"), ("A2", "E3", "Bb3", "Db4"), ("D3", "A3", "E4"), ("D3", "A3", "Eb4"), ("A2", "E3", "Bb3")]
con, mac = ch2.T9c, W("N11") - .1
for b in range(12):
    c = CH[b]; t = g(b); quiet = b == 4 or b >= 9; HM.add(pad(chord(*c), g.bar * 1.12, 320, 1900 if not quiet else 800, .6, .35, .5), t, .30 if not quiet else .20, hall=.45); lo = c[0][:-1] + "1" if c[0][:-1] in ("A", "Bb", "G", "B") else c[0][:-1] + "2"
    if not quiet: [BS.add(S_(lo, g.beat * .40, .5), g(b, q), .34 if q in (0, 2.5) else .24) for q in (0, .75, 1.5, 2.5, 3.25)]; [DR.add(kick(.8, 46, 120), g(b, q), .42) for q in (0, 2)]; [DR.add(hat(.3, .03, 8500), g(b, q * .25), .10 + .05 * (q % 4 == 2), p=.3 * (-1) ** q) for q in range(16) if q % 4]
    else: BS.add(sub(H(lo), g.bar * .9, .5, .05, .5), t, .36)
    if b < 4: [ML.add(fm(H(c[1 + (q * 2) % 3]) * (2 if q % 3 else 4), .5, .5, 2, 1.6), g(b, q * .5), .10, p=.6 * np.sin(q * 2.1 + b), hall=.5) for q in range(8)]
    if 5 <= b < 9:                                                                                # the proof: figures of five against four
        a = [H(n) * 2 for n in c]; seq = (0, 2, 1, 3, 2); [ML.add(fm(a[seq[q % 5] % len(a)] * (2 if q % 7 == 0 else 1), .30, .5, 3.01, 1.2 + .15 * (q % 5), .05), g(b, q * .25), .13 + .02 * (q % 5 == 0), p=.7 * np.sin(q * 1.3), hall=.3, room=.2) for q in range(16)]
HM.add(strings(chord("F4", "A4", "C5"), T_["lines"][9]["t0"] - T9 + 3.2, .5, 2.5, 1.2, (.2, 1)), T9 + 1.2, .12, hall=.5); motif(ML, lambda n: P(n, 3, .42), W("N09", "human"), g.beat, .34, hall=.8); motif(ML, lambda n: fm(H(n) * .5, .9, .5, 1.5, 2.2, .2), g(9, 2), g.beat, .16, hall=.5); [DR.add(tick(.9, q % 2 == 1), g(9, q), .15, room=.3) for q in range(12)]
# ------------------------------------------------------------------ 3 THE INTERNET LOST ITS MIND: four on the floor
g = Grid(T12, T17, 15); dv = AC.DIVE; bd = [("D", "F", "C", "G")[i % 4] for i in range(15)]; TRI = dict(D=("D4", "F4", "A4"), F=("C4", "F4", "A4"), C=("C4", "E4", "G4"), G=("B3", "D4", "G4")); BL = dict(D="D2", F="F1", C="C2", G="G1"); stop = ch3.T15b; cash = W("N16", "one")
side = np.ones(TOT, np.float32)
def pump(t): i = PAD + int(t * SR); n = int(.26 * SR); side[i:i + n] = np.minimum(side[i:i + n], .32 + .68 * np.linspace(0, 1, n) ** 1.3)
for b in range(15):
    r = bd[b]; full = g(b) >= dv - .35 and g(b) < stop - .3; build = g(b) >= stop - .3
    for q in range(4):
        t = g(b, q)
        if full: DR.add(kick(1), t, .62); pump(t); DR.add(hat(.5, .07), g(b, q + .5), .30, p=.2); DR.add(clap(.8), t, .30, room=.35) if q % 2 else None; [DR.add(hat(.3, .03, 9000), g(b, q + o), .13, p=-.3) for o in (.25, .75)]
        elif not build: DR.add(kick(.6, 46, 90), t, .34) if q % 2 == 0 else DR.add(rim(.5), t, .20, room=.3)
    for q in range(8):
        t = g(b, q * .5)
        if full: BS.add(S_(BL[r], g.beat * .42, .8), t, .42 if q % 2 else .30)
        elif not build: BS.add(S_(BL[r], g.beat * .3, .5), t, .26) if q in (0, 3, 6) else None
    if full: [HM.add(pad(chord(*TRI[r]), g.beat * .42, 900, 4200, .6, .004, .06), g(b, q + .5), .26, hall=.12) for q in range(4)]; [ML.add(fm(H(TRI[r][(q * 2) % 3]) * (4 if q in (3, 6, 11) else 2), .22, .5, 2, 2.0, .05), g(b, q * .25), .15, p=.6 * np.sin(q * 1.7), hall=.18) for q in (0, 3, 6, 8, 11, 14)]
    elif not build: HM.add(pad(chord(*TRI[r]), g.bar * 1.02, 250, 300 + 260 * b, .5, .2, .2), g(b), .22, hall=.25)
HM.x *= side[:, None]; BS.x *= (.35 + .65 * side)[:, None]; HM.add(riser(1.5, 146, 1.5), dv - 1.5, .5, hall=.15); DR.add(crash(.6), dv, .40); DR.add(boom(1.2, 44, 1, .8), dv, .5)
g2 = W("N14", "called") - .05; n_ = Grid(g2, g2 + 2.3, 1, 4); [ML.add(brass([H(a), H(b_)], .17, .6, .004, .03, 5200), n_(0, q * .5), .34, hall=.2, room=.2) for q, (a, b_) in enumerate((("A4", "D5"), ("A4", "D5"), ("C5", "F5"), ("A4", "D5"), ("G4", "C5"), ("A4", "D5"), ("F4", "A4"), ("G4", "C5")))]; ai = ch3.T15; [ML.add(blip(H(("D5", "A5", "D6", "F5", "E5")[(q * 3) % 5]), .06, .5, (1, 1.5, .7)[q % 3]), ai + q * g.beat * .25, .16, p=.8 * np.sin(q * 2.3), room=.4) for q in range(int((stop - ai) / (g.beat * .25)))]
for b_ in (DR, BS, HM, ML): b_.cut(stop, ch3.T16 - .05, .012, .03)                                # "No comment."
t16 = ch3.T16; nb = int((cash - t16) / (g.beat * .5)); [BS.add(S_("D2", g.beat * .22, .6), t16 + i * g.beat * .5, .16 + .22 * i / nb) for i in range(nb)]; [DR.add(snare(.5), cash - .9 * (1 - i / 14) ** .8, .10 + .25 * i / 14, room=.2) for i in range(14)]; HM.add(strings(chord("D3", "A3", "D4"), cash - t16, .5, .8, .05, (.15, 1)), t16, .30, hall=.3); HM.add(riser(cash - t16, 73, 2.0), t16, .34); [(DR.add(boom(1.6, 40, 1, v), cash + o, .7, hall=.25), DR.add(clap(.8), cash + o, .35, room=.4), HM.add(brass(chord("D3", "A3", "D4"), .25, v), cash + o, .4, hall=.3)) for o, v in ((0, .8), (W("N16", "day") - cash, 1.0))]
# ------------------------------------------------------------------ 4 INDIA'S YEAR: tanpura, tabla, dhol, bamboo flute
g = Grid(T17, T21, 12); won, joke = W("N18", "won"), W("N20", "still") - .15; [HM.add(tanpura(H(n), 3.6, .5), T17 + i * 1.118, .26, p=(-.3, .2, .3, 0)[i % 4], hall=.25) for i, n in enumerate(("A2", "D3", "D3", "D2") * 7) if T17 + i * 1.118 < T21 - 1]
TAL = [("dha", 1.0), ("ge", .5), ("na", .8), ("ti", .5), ("na", .8), ("ke", .4), ("dhi", .8), ("na", .9)]
def bol(k, v): return {"dha": lambda: np.pad(ge(.9), (0, 0))[:24000] + na(.7)[:24000], "ge": lambda: ge(.7, 92, .7), "na": lambda: na(.8), "ti": lambda: te(.6), "ke": lambda: te(.7), "dhi": lambda: ge(.8, 84, .3)[:24000] * .9 + tin(.6)[:24000]}[k]() * v
CI = [("D3", "A3", "D4", "Fs4")] * 2 + [("G2", "D3", "B3", "G4"), ("D3", "A3", "D4", "Fs4"), ("B2", "Fs3", "D4", "Fs4"), ("A2", "E3", "Db4", "E4"), ("G2", "D3", "B3", "G4"), ("A2", "E3", "Db4", "A4"), ("D3", "A3", "D4", "Fs4"), ("G2", "D3", "B3", "D4"), ("E3", "G3", "B3", "E4"), ("A2", "E3", "A3", "Db4")]
for b in range(12):
    if g(b) > joke - .4: break
    big = g(b) >= won - 1.2
    for q, (k, v) in enumerate(TAL):
        t = g(b, q * .5)
        if t < joke: DR.add(bol(k, v), t, .44, p=.12 if k in ("na", "ti", "ke") else -.08, room=.25); DR.add(te(.3), g(b, q * .5 + .25), .18, p=.2, room=.2) if q % 2 and b > 1 else None
    if big: [DR.add(dhol(v, h), g(b, q), .42, p=-.2 if h else .1, room=.25) for q, v, h in ((0, 1, False), (.75, .7, True), (1.5, .8, False), (2, .9, True), (2.75, .6, True), (3, .8, False), (3.5, .8, True)) if g(b, q) < joke]; DR.add(clap(.5), g(b, 1), .20, room=.4); DR.add(clap(.5), g(b, 3), .20, room=.4)
    HM.add(strings(chord(*CI[b][1:]), g.bar * 1.05, .5, .3, .4), g(b), .15 if not big else .19, hall=.35); BS.add(S_(CI[b][0][:-1] + ("1" if CI[b][0][:-1] in ("G", "A", "B") else "2"), g.beat * 1.6, .5), g(b), .36); BS.add(S_(CI[b][0][:-1] + ("1" if CI[b][0][:-1] in ("G", "A", "B") else "2"), g.beat * .8, .5), g(b, 2.5), .28)
be = g.beat; FL = [(2.0, 1, "A4"), (3, .5, "B4"), (3.5, .5, "D5"), (4, 1.5, "E5"), (5.5, .5, "Fs5"), (6, 1, "E5"), (7, 1, "D5"), (8, 1.5, "B4"), (9.5, .5, "A4"), (10, 2, "D5"), (13, .5, "Fs5"), (13.5, .5, "G5"), (14, 1, "A5"), (15, 1, "Fs5"), (16, 1, "G5"), (17, .5, "Fs5"), (17.5, .5, "E5"), (18, 2.5, "D5"), (22, .5, "E5"), (22.5, .5, "Fs5"), (23, 1, "A5"), (24, .5, "B5"), (24.5, 1.5, "A5"), (26, 1, "Fs5"), (27, .5, "E5"), (27.5, 2.2, "D5"), (31, .5, "B4"), (31.5, .5, "D5"), (32, 1, "E5"), (33, 1, "Fs5"), (34, 1, "E5"), (35, 2, "D5"), (38, 1, "B4"), (39, 1.6, "A4")]; FL = [(a * be, d * be, H(n), .8) for a, d, n in FL if T17 + (a + d) * be < joke]; ML.add(flute(FL, .6), T17, .30, p=-.12, hall=.55)
[ML.add(K(n, 1.1, .6, .75), g(8 + b, q * .5), .16, p=.5 * (-1) ** q, hall=.35) for b in range(3) for q, n in enumerate(("D5", "A4", "Fs4", "A4", "D5", "Fs5", "D5", "A4")) if g(8 + b, q * .5) < joke]; DR.add(taiko(1, 60), won, .6, hall=.35); DR.add(crash(.5), won, .28); rk = ch4.T19; HM.add(strings(chord("D4", "A4", "D5", "Fs5"), ch4.T20 - rk, .6, 1.5, .5, (.2, 1)), rk, .26, hall=.45)
[b_.cut(joke, T21 - .1, .03, .1, .0) for b_ in (DR, BS, ML)]; goa = W("N20", "goa"); [ML.add(K(n, 1.0, .6, .6), goa + .06 + i * .13, .30, p=.2, room=.4) for i, n in enumerate(("A4", "D5", "Fs5", "A5"))]
# ------------------------------------------------------------------ 5 THE STORIES WE ALMOST FORGOT: piano, heartbeat, far strings
t22, t23, t24, t25 = ch5.T22, ch5.T23, ch5.T24, ch5.T25; day = W("N24", "day"); abo = W("N25", "no") - .05
SEQ = [(T21 + .05, ("D2", "A2", "E3", "F3", "A3")), (t22 - .1, ("Bb1", "F2", "D3", "A3", "C4")), (t23 - .1, ("F2", "C3", "A3", "E4")), (t23 + 2.1, ("C2", "G2", "E3", "D4")), (t24 - .05, ("G1", "D2", "Bb2", "F3", "A3")), (ch5.WENT, ("Bb1", "F2", "D3", "F4")), (day - .15, ("D2", "A2", "Fs3", "A3", "E4")), (t25, ("B1", "Fs2", "D3", "A3")), (t25 + 2.5, ("E2", "B2", "G3", "D4"))]
for i, (t, n) in enumerate(SEQ):
    for j, k in enumerate(n): ML.add(P(k, 5.0, .46 - .03 * j, .75), t + j * (.16 if i % 2 else .11), .40, p=-.3 + .15 * j, hall=.65)
for t, n, v in ((T21 + 1.3, "A4", .34), (T21 + 2.0, "D5", .3), (t22 + 1.1, "C5", .32), (t22 + 1.7, "A4", .3), (t23 + 1.0, "C5", .34), (t23 + 1.6, "E5", .32), (t23 + 2.9, "D5", .34), (t24 + 1.0, "D5", .32), (t24 + 1.7, "F5", .32), (ch5.WENT + .9, "A5", .3), (ch5.WENT + 1.7, "F5", .28)): ML.add(P(n, 3.5, v, .7), t, .42, p=.25, hall=.9)
HM.add(strings(chord("D3", "A3", "D4"), t24 - T21 + 1, .4, 3, 2, (.3, 1), .6), T21, .09, hall=.6); HM.add(strings(chord("Bb2", "F3", "D4", "A4"), day - t24 + .2, .5, 1.5, .5, (.25, 1)), t24, .17, hall=.6); HM.add(strings(chord("D3", "A3", "Fs4", "D5"), t25 - day + 1.6, .6, .25, 1.6, (1, .5)), day - .1, .24, hall=.7); HM.add(choir(chord("D4", "A4", "Fs5"), t25 - day + 1.2, .4, .4, 1.4), day, .13, hall=.9); BS.add(sub(H("D1"), 2.2, .7, .02, 1.5), day, .42)
HM.add(strings(chord("E3", "B3", "G4"), abo - t25 - .3, .4, 1.5, .05, (.2, 1), .8), t25 + .6, .15, hall=.3); [b_.cut(abo, W("N25", "so") - .2, .02, .3) for b_ in (DR, BS, HM, ML)]; ML.add(P("B3", 4, .34, .8), W("N25", "so") + .1, .36, hall=.9); ML.add(P("D4", 4, .32, .8), W("N25", "shouldn't"), .36, hall=.9); ML.add(P("A3", 5, .36, .8), W("N25", "one") + .10, .40, hall=.9)
# ------------------------------------------------------------------ 6 THE FINAL COUNTDOWN: twelve strokes, a swell, silence, midnight
for i, n in enumerate(("D3", "E3", "Fs3", "G3", "A3", "B3", "Db4", "D4", "E4", "Fs4", "A4", "D5")): t = ch6.lit_at(i); ML.add(X(n.replace("3", "5").replace("4", "6") if int(n[-1]) < 5 else "D7", 1.4, .6), t, .30, p=-.6 + 1.2 * i / 11, hall=.6); ML.add(P(n, 2.5, .40 + .03 * i, .4), t, .30, p=-.3 + .6 * i / 11, hall=.4)
b0, d0 = ch6.BRK, ch6.DONE; x1 = W("N26", "billions"); HM.add(strings(chord("B2", "Fs3", "D4", "Fs4"), b0 - x1 + .3, .6, .7, .4, (.5, .9)), x1 - .1, .26, hall=.5); HM.add(strings(chord("G2", "D3", "B3", "G4", "D5"), d0 - b0 + .1, .8, .4, .1, (.55, 1)), b0, .36, hall=.5); HM.add(choir(chord("D4", "G4", "B4", "D5"), d0 - b0 + .1, .6, .8, .1), b0, .20, hall=.6); HM.add(riser(d0 - b0, 146, 1.0, v=.5), b0, .30); [DR.add(taiko(.5 + .5 * i / 8, 60), b0 + (d0 - b0) * (i / 8) ** .85, .22 + .04 * i, hall=.3) for i in range(8)]
HM.add(strings(chord("A2", "E3", "Db4", "A4", "E5"), T27 - d0 + .5, .7, .05, .9, (1, .35)), d0, .34, hall=.7); DR.add(boom(2, 40, .7, .8), d0, .5, hall=.4); BS.add(sub(H("A1"), 1.2, .8, .01, .8), d0, .4); [b_.cut(T27 + .25, AC.LETGO - .1, .35, .05) for b_ in (DR, BS, HM)]; ML.add(P("A2", 4, .34, .8), W("N27", "you"), .36, hall=.9); HM.add(riser(.9, 146, 1.3), ch6.MID - .9, .5)
mid = ch6.MID; g = Grid(mid, T29, 2); [ML.add(bell(H(n), 7, v), mid, a, p=p, hall=.5) for n, v, a, p in (("D3", 1, .50, 0), ("D4", .8, .22, .2), ("A3", .8, .18, -.2))]; DR.add(boom(2.6, 37, 1, 1), mid, .85, hall=.35); DR.add(crash(.7, 3.0), mid, .5, hall=.2)
for b, c, lo in ((0, ("D3", "A3", "D4", "Fs4", "A4"), "D2"), (.5, ("G2", "D3", "B3", "G4", "B4"), "G1"), (1, ("B2", "Fs3", "D4", "Fs4", "D5"), "B1"), (1.5, ("A2", "E3", "Db4", "E4", "A4"), "A1")): HM.add(strings(chord(*c), g.bar * .53, .9, .05, .2, bright=1.3), g(b), .44, hall=.45); HM.add(brass(chord(*c[1:4]), g.bar * .46, .7, .03, .15, 2600), g(b), .24, hall=.35); [BS.add(S_(lo, g.beat * .42, .7), g(b, q * .5), .38) for q in range(4)]
HM.add(choir(chord("D4", "A4", "D5", "Fs5"), g.bar * 2, .7, .1, .5), mid, .22, hall=.6)
for b in range(2): [DR.add(kick(1), g(b, q), .60) for q in range(4)]; [DR.add(taiko(.9, 60), g(b, q), .40, hall=.25) for q in (0, 1.5, 2.5, 3.5)]; [DR.add(clap(.8), g(b, q), .32, room=.4) for q in (1, 3)]; [DR.add(dhol(.8, q % 2 > 0), g(b, q * .5), .22, p=.2) for q in range(8)]
motif(ML, lambda n: np.pad(brass([H(n), H(n) / 2], g.beat * .98, .8, .01, .08, 4200), (0, 0)), g(0, 0), g.beat, .36, MAJ, hall=.4); motif(ML, lambda n: X(n.replace("5", "6").replace("4", "5"), 1.4, .6), g(0, 0), g.beat, .22, MAJ, hall=.5); motif(ML, lambda n: brass([H(n), H(n) / 2], g.beat * .98, .8, .01, .08, 4200), g(1, 0), g.beat, .36, ("Fs5", "D5", "E5", "Db5"), hall=.4)
HM.add(strings(chord("D3", "A3", "D4", "Fs4"), ch6.END - T29 + .1, .6, .1, .35, (1, .35)), T29 - .03, .28, hall=.6); HM.add(pad(chord("D3", "A3", "E4", "Fs4"), ch6.END - T29 + .1, 300, 1100, .5, .3, .3), T29, .20, hall=.5); BS.add(sub(H("D1"), 2.5, .7, .01, 1.8), T29, .40); motif(ML, lambda n: X(n, 1.8, .55), W("N29", end=True) + .06, .19, .34, MAJ, hall=.7); DR.rev(crash(.6, 1.0), ch6.END + .02, .5)
if __name__ == "__main__":
    c0 = time.time(); os.makedirs(A_ + "/stems", exist_ok=True)
    for n, b in (("drums", DR), ("bass", BS), ("harmony", HM), ("melody", ML)): y = b.out()[PAD:PAD + int(round(END * SR))]; sf.write(f"{A_}/stems/{n}.wav", y.astype(np.float32), SR, subtype="FLOAT"); print(n, "peak", round(float(np.abs(y).max()), 2), "rms dB", round(20 * np.log10(np.sqrt((y ** 2).mean()) + 1e-9), 1))
    print("written", round(time.time() - c0, 1), "s")
