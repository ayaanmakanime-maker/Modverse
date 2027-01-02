"""Shots of the opening: the countdown, the hand that stops it, the push backwards, the flight through the year."""
from gfx2 import *
GR = CW.GRAB; SEC = lambda t: float(CW.second(t))
def wt(t):
    """time of the world: the red hand drives it. It stands when he holds the hand, jerks when the works jerk, and runs backwards when he pushes"""
    if t <= GR: return t
    if t < 60: f = min(t, FLING); w = GR + (SEC(f) + 6.0) / 6 + .004 * (f - GR); v = max(t - FLING, 0); return w - 7.5 * v - 16 * v * v
    return t
SKY0 = 2.2
@functools.lru_cache(400)
def _fl(i): a = city(i / 30, 1.0, 1.0, 110)[6:40]; return float(a.mean())
def flash(t): """light of the fireworks at this moment, 1 on average""" ; i = int(round(max(t, 0) * 30)); return min(max(_fl(i) / .060, .35), 2.2)
def clock_room(S, t, q, sky=None, fire=1.0, win=1.0, **k):
    x = wt(t) + SKY0 if sky is None else sky; g = dict(fx=(.55 + .45 * flash(x)) * fire); g.update(k.pop("gains", {})); return room(S, t, q, screens=dict(city=city(x, fire, win)), gains=g, **k)
def pieces(s, t, n=300, k=1.0, **kw): x = wt(t); sp_ = (wt(t + .01) - wt(t - .01)) / .02; return confetti2(s, x + 3, n, 3, ((-3.2, 3.2), (-3.4, 5.0), (0, 5.4)), dt=max(min(sp_, 5), -5) / 60, k=k, **kw)
def world_date(t):
    """date and time of the world at film time t"""
    import datetime as dt
    n = 86400 * 365 - 1 + (round(SEC(t) / 6) if t < 60 else 0) + 1
    if FLING < t < 60: n = int(86400 * 365 - 9 - 86400 * 365 * min(((t - FLING) / .44) ** 2.6, 1))
    return dt.datetime(2026, 1, 1) + dt.timedelta(seconds=max(int(n), 0))
def readout(s, t, a=1.0, y=300):
    d = world_date(t); jit = math.exp(-min([abs(t - z) for z in CW.TRY] + [abs(t - GR)]) * 14) * (t > GR); day, tx = f"{d.day} {d:%B} {d.year}".upper(), f"{d:%H:%M:%S}"
    def go(c):
        c.save(); c.translate(jit * 7 * math.sin(t * 140), 0); text(c, day, 74, y - 92, 31, "I", 700, track=.10, paint=pt((.86, .90, .98), a)); xx = 70
        for i, ch in enumerate(tx):
            w_ = 32 if ch == ":" else 66; text(c, ch, xx + w_ / 2, y - (9 if ch == ":" else 0), 104, "A", 900, 92, al="c", paint=pt(HOT if i > 5 else WHITE, a, 1.25 if i > 5 else 1.0)); xx += w_
        c.restore()
    return hud(s, go)
def sparks_at(t):
    """metal sparks from his glove; they stop in the air together with the time -> places, strength"""
    r = np.random.default_rng(7); n = 90; d = nrm(r.normal(size=(n, 3)) * [1, .8, 1] + [-.35, -.55, .1]); sp_ = 1.1 * (.25 + r.random(n)); x = min(max(wt(t) - GR, 0) + .085 * min((t - GR) / .09, 1), .5) if t > GR else 0; g = CW.grip(GR, .52)[0] + V(0, -.02, 0); return g + d * (sp_ * x)[:, None] + V(0, 0, -1) * 2.2 * x * x, (.35 + .65 * r.random(n)) * (t > GR), .0016 + .0016 * r.random(n)
def hang(s, t, a=1.0): P, k, z = sparks_at(t); return light_at(s, P, z, (1, .58, .24), k * 9 * (.75 + .25 * np.sin(t * 9 + np.arange(len(k)))), a) if t > GR else s
# ------------------------------------------------------------------ the countdown
def cam01(t): u_ = np.clip(t / 1.3, -.2, 1); e = .6 * u_ + .4 * u_ * u_; return V(-1.05 + .62 * e, -4.55 + 1.15 * e, .62 + .30 * e), V(.0, 1.3, 2.06 - .22 * e), 23.5, 3.2 - 2.6 * e
L2.camera("S01")(cam01)
def pulse(t): return max((math.exp(-(t - c) * 6.5) if t >= c else 0) for c in CW.COUNT)
@shot2("S01", T0["S01"], T1["S01"], set="clockhall", mv=CW.moves, plates=2, room=dict(haze=.22))
def _(S, t, q):
    h = pulse(t); s = clock_room(S, t, q, focus=5.4, fstop=.30, gains=dict(key=1 + .25 * h, prac=1 + .9 * h)); s.see(); numbers(s, t); pieces(s, t, 360); readout(s, t); return motes(s, s.render(), 240, k=.5)
def numbers(s, t):
    """three, two, one: light that fills the dial, behind the hands and in front of the wheels"""
    r_, up = turn(0); O = CW.CC + V(0, -.06, .02)
    for i, c0 in enumerate(CW.COUNT):
        x = t - c0; e_ = (CW.COUNT + (GR + 9,))[i + 1] - c0
        if not 0 <= x < e_: continue
        e = sp(x + .012, 3.6, .50); f = float(1 - ss(e_ - .10, e_, x)) * (.34 + .66 * math.exp(-x * 2.4)); f = f if t < GR else .30; ch = str(3 - i); z = 3.05 * (.62 + .38 * e) * (1 + .05 * x)
        for j, (sc, al, kk) in enumerate(((1.0, 1.0, 1.0),)):
            s.on(O, r_, up, lambda c, z=z, f=f, x=x: (text(c, ch, 0, z * .36, z, "A", 900, 112, al="c", paint=pt((1, .16, .14), .50 * f, 1.6, blur=.11, add=True)), text(c, ch, 0, z * .36, z, "A", 900, 112, al="c", paint=pt((1, .93, .90) if i < 2 else (1, .10, .09), .92 * f, 1.25 + 2.2 * math.exp(-x * 9)))), blur=0)
        g = min(x / .55, 1); s.on(O, r_, up, lambda c, g=g: c.drawCircle(0, 0, .5 + 1.65 * g ** .5, pt(HOT, .7 * (1 - g) ** 1.5, 3, stroke=.02 + .05 * (1 - g))), blur=0, mir=False)
# ------------------------------------------------------------------ the hand arrives, time stops
def stopping(s, A, t, q, keep=.30):
    x = t - GR; P = s.xy(CW.grip(GR, .55)[0]); return ripple(drain(A, x, P[0], P[1], q, keep), x, P[0], P[1], q) * (1 + .55 * math.exp(-max(x, 0) * 10) * (x > 0))
@shot2("S01b", T0["S01b"], T1["S01b"], set="clockhall", mv=CW.moves, plates=2, acts=["S01b"], room=dict(haze=.25))
def _(S, t, q): h = pulse(t); s = clock_room(S, t, q, focus=1.10, fstop=.55, gains=dict(key=1 + .25 * h, prac=1 + .9 * h)); s.see(); numbers(s, t); s.him(); pieces(s, t, 360, near=.22); hang(s, t); readout(s, t); A = motes(s, s.render(), 200, t=min(t, GR), k=.6); return stopping(s, A, t, q)
@shot2("S02", T0["S02"], T1["S02"], set="clockhall", mv=CW.moves, plates=2, acts=["S02"], room=dict(haze=.26))
def _(S, t, q): s = clock_room(S, t, q, focus=2.6, fstop=.5); s.see(); s.him(); pieces(s, t, 420, near=.26, avoid=[(V(.40, .72, 1.72), .22)]); hang(s, t); readout(s, t); A = motes(s, s.render(), 300, t=GR + (t - GR) * .05, k=.75); return drain(A, 9, 0, 0, q, .44)
@shot2("S03", T0["S03"], T1["S03"], set="clockhall", mv=CW.moves, plates=3, acts=["S03"], room=dict(haze=.26))
def _(S, t, q):
    b = float(ss(PUSH0, FLING + .15, t)); s = clock_room(S, t, q, focus=2.5, fstop=.42, gains=dict(prac=1 + 1.2 * b)); s.see(); s.him(); pieces(s, t, 420, near=.26, avoid=[(V(.45, .72, 1.72), .22)]); x = t - FLING; readout(s, t); A = s.render()
    if 0 < x < .6: A = bust(s, A, CW.grip(FLING, .45)[0], x, n=170, sp=3.0, life=.55, col=(1, .60, .26), k=8)
    A = motes(s, A, 260, t=wt(t), k=.7); A = drain(A, 9, 0, 0, q, .44 + .56 * b); d = float(ss(T1["S03"] - .30, T1["S03"] + .02, t)) ** 1.6
    if d > 0: X, Y, _z = s.xy(CW.CC); A = zoomblur(A, .55 * d, X / s.W, Y / s.H, 11, 1 + 1.5 * d) * (1 + .8 * d)
    return A
# ------------------------------------------------------------------ the whole year, backwards
TX = [("2026", 9.6, 6.25, 2.55, WHITE, W("N03", "year")), ("WAS ACTUALLY", 4.6, 4.26, .66, WHITE, W("N03", "completely")), ("INSANE", 1.5, 2.66, 1.02, HOT, W("N03", "lost"))]
def y04(t):
    """the camera flies backwards: from December, past January; it passes every word when it is spoken"""
    a, b = T0["S04"], T1["S04"]; K_ = [(a - .1, 62.0), (a + .02, 57.5), (TX[0][5] + .05, TX[0][1] - .4), (TX[1][5] + .02, TX[1][1] - .4), (TX[2][5], TX[2][1] - .4), (b - .35, -5.3), (b + .2, -5.9)]; return float(flow(t, K_)[0, 0])
@L2.camera("S04")
def _(t): y = y04(t); u_ = (t - T0["S04"]) / (T1["S04"] - T0["S04"]); return V(.35 * math.sin(u_ * 4.5 + .4), y, 1.55 + .30 * math.sin(u_ * 3.0)), V(.10 * math.sin(u_ * 3), y + 8, 2.55 + .35 * u_), 23.0, 5 * math.sin(u_ * 5.2) * (1 - u_)
@shot2("S04", T0["S04"], T1["S04"], set="corridor", plates=[0, .12, .25, .4, .56, .76, 1.0], room=dict(haze=.55, fog=.016))
def _(S, t, q):
    a = T0["S04"]; s = room(S, t, q, focus=7.5, fstop=.25, screens=months(40 - t * 1.2, h=420, glowk=1.15)); s.see()
    for i, (w, y, z, sz, c, tw) in enumerate(TX):
        x = t - tw
        if x > 0: extrude(s, w, (0, y, z), sz, 0, 0, .24 if i != 1 else .10, c, (1.15 if i < 2 else 1.0) * (1 + 1.4 * math.exp(-x * 7)), (.13, .10, .12) if i < 2 else (.20, .004, .010), wdth=114, n=12)
    sp_ = -(y04(t + .01) - y04(t - .01)) / .02; confetti2(s, 20 - wt(t) * .2 - t, 260, 5, ((-3.4, 3.4), (y04(t) - 1, y04(t) + 9), (0, 5)), dt=.02, near=.5); A = motes(s, s.render(), 240, k=.6); d = math.exp(-(t - a) * 9); return zoomblur(A, .50 * d + .0035 * max(sp_ - 6, 0), .5, .46, 9, 1 + .25 * d) * (1 + 1.1 * d)
# ------------------------------------------------------------------ he comes out of the year
@shot2("S04b", T0["S04b"], T1["S04b"], set="corridor", plates=3, acts=["S04b"], room=dict(haze=.5, fog=.014))
def _(S, t, q):
    f = W("N04", "forgotten") + .12; dim = [1 - .97 * float(ss(f + .035 * i, f + .10 + .035 * i, t)) * (i % 2 == (i // 4) % 2) * (1 - .45 * (math.sin(t * 90 + i * 7) > .5) * (t < f + .16 + .035 * i)) for i in range(12)]; g = np.mean(dim); s = room(S, t, q, focus=2.15, fstop=.5, screens=months(t, dim), gains=dict(fx=.35 + .65 * g)); s.see(); s.him(); return motes(s, s.render(), 260, k=.65)
