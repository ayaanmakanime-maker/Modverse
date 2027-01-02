"""Shots of the opening: the countdown, the hand that stops it, the push backwards, the flight through the year."""
from gfx2 import *
GR = CW.GRAB; SEC = lambda t: float(CW.second(t))
def wt(t):
    """time of the world: the red hand drives it. It stands when he holds the hand, jerks when the works jerk, and runs backwards when he pushes"""
    if t <= GR: return t
    if t >= 60: a = max(t - SNAP, 0) + GR + .01; return a * (1 - float(CW.back(t)))                 # the ending: it stands until midnight, runs, and is turned back to the very first moment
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
    n = 86400 * 365 - 1 + (round(SEC(t) / 6) if t < 60 or t > T0["S30"] - .01 else 0) + 1
    if FLING < t < 60: n = int(86400 * 365 - 9 - 86400 * 365 * min(((t - FLING) / .44) ** 2.6, 1))
    return dt.datetime(2026, 1, 1) + dt.timedelta(seconds=max(int(n), 0))
def readout(s, t, a=1.0, y=300):
    d = world_date(t); jit = math.exp(-min([abs(t - z) for z in CW.TRY] + [abs(t - GR)]) * 14) * (t > GR); day, tx = f"{d.day} {d:%B} {d.year}".upper(), f"{d:%H:%M:%S}"
    def go(c):
        c.save(); c.translate(270, y - 52); c.scale(1, .36); c.drawCircle(0, 0, 560, pt(a=a, shader=rgrad((0, 0), 560, [(0, (.004, .004, .008), .58, 1), (.45, (.004, .004, .008), .42, 1), (.75, (.004, .004, .008), .13, 1), (1, (.004, .004, .008), 0, 1)]))); c.restore()      # a soft shade behind the time, without an edge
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
def lightnum(c, ch, z, f, x, col=HOT, lay=0):
    """a number made of light: glowing edge, glass inside with fine scan lines, several layers deep"""
    p = skia.Path(); L_, w = glyphs(ch, "A", 900, 112, 0); k = z / 100
    for q in L_: pp = skia.Path(q[0]); mm = skia.Matrix(); mm.setScale(k, k); mm.postTranslate(-w * k / 2, z * .36); mm.preTranslate(q[1], 0); pp.transform(mm); p.addPath(pp)
    hit = math.exp(-x * 8)
    if lay: c.drawPath(p, pt(col, (.30 - .045 * lay) * f, 1.2, stroke=z * .008)); return
    c.drawPath(p, pt(col, .34 * f, 1.5 + 2 * hit, blur=z * .035, add=True)); c.drawPath(p, pt(a=f, shader=grad((0, -z * .40), (0, z * .40), [(0, (1, .30, .26), .80, 1.3 + 2.5 * hit), (.55, (.95, .05, .07), .62, 1.0 + 2.5 * hit), (1, (.60, .01, .03), .40, .9 + 2 * hit)])))
    c.save(); c.clipPath(p, skia.ClipOp.kIntersect, True); n = 26; [c.drawRect(skia.Rect.MakeXYWH(-z, -z * .4 + z * .8 * (i + (x * 1.5) % 1) / n, 2 * z, z * .010), pt((0, 0, 0), .34 * f)) for i in range(-1, n)]; c.restore()
    c.drawPath(p, pt((1, .80, .76), .95 * f, 1.9 + 3 * hit, stroke=z * .007))
def numbers(s, t):
    """three, two, one: light that fills the dial, behind the hands and in front of the wheels"""
    r_, up = turn(0); O = CW.CC + V(0, -.05, .02)
    for i, c0 in enumerate(CW.COUNT[:2]):
        x = t - c0; e_ = CW.COUNT[i + 1] - c0
        if not 0 <= x < e_ or t > T0["S01b"]: continue
        e = sp(x + .012, 3.6, .50); f = float(1 - ss(e_ - .09, e_, x)) * (.60 + .40 * math.exp(-x * 2.2)); ch = str(3 - i); z = 3.05 * (.62 + .38 * e) * (1 + .05 * x)
        for j in range(5, -1, -1): s.on(O + V(0, .055 * j, 0), r_, up, lambda c, z=z, f=f, x=x, j=j: lightnum(c, ch, z * (1 - .012 * j), f, x, lay=j), blur=0, bias=.0)
        g = min(x / .55, 1); s.on(O, r_, up, lambda c, g=g: c.drawCircle(0, 0, .5 + 1.65 * g ** .5, pt(HOT, .7 * (1 - g) ** 1.5, 3, stroke=.02 + .05 * (1 - g))), blur=0, mir=False)
def last_one(s, t):
    """the one stands far behind the dial, out of focus: the eye stays on the hand"""
    x = t - CW.COUNT[2]
    if x < 0: return s
    r_, up = s.face_cam(); q = s.W / 1080; O = s.c.place(735 * q, 800 * q, 5.2, 0); z = 1.75 * (.7 + .3 * sp(x + .01, 3.6, .5)); f = .9 * (1 if t < GR else math.exp(-(t - GR) * 14)); return s.on(O, r_, up, lambda c: lightnum(c, "1", z, f, x), blur=15 * q, mir=False)
# ------------------------------------------------------------------ the hand arrives, time stops
def stopping(s, A, t, q, keep=.30):
    x = t - GR; P = s.xy(CW.grip(GR, .55)[0]); return ripple(drain(A, x, P[0], P[1], q, keep), x, P[0], P[1], q) * (1 + .55 * math.exp(-max(x, 0) * 10) * (x > 0))
@shot2("S01b", T0["S01b"], T1["S01b"], set="clockhall", mv=CW.moves, plates=2, acts=["S01b"], room=dict(haze=.25))
def _(S, t, q): h = pulse(t); s = clock_room(S, t, q, focus=1.10, fstop=.55, gains=dict(key=1 + .25 * h, prac=1 + .9 * h)); s.see(); last_one(s, t); s.him(); pieces(s, t, 360, near=.22); hang(s, t); readout(s, t); A = motes(s, s.render(), 200, t=min(t, GR), k=.6); return stopping(s, A, t, q)
@shot2("S02", T0["S02"], T1["S02"], set="clockhall", mv=CW.moves, plates=2, acts=["S02"], room=dict(haze=.26))
def _(S, t, q): s = clock_room(S, t, q, focus=2.6, fstop=.5); s.see(); s.him(); pieces(s, t, 420, near=.26, avoid=[(V(.40, .72, 1.72), .24), (V(.42, .72, 1.28), .36)]); hang(s, t); readout(s, t); A = motes(s, s.render(), 300, t=GR + (t - GR) * .05, k=.75); return drain(A, 9, 0, 0, q, .44)
@shot2("S03", T0["S03"], T1["S03"], set="clockhall", mv=CW.moves, plates=3, acts=["S03"], room=dict(haze=.26))
def _(S, t, q):
    b = float(ss(PUSH0, FLING + .15, t)); s = clock_room(S, t, q, focus=2.5, fstop=.42, gains=dict(prac=1 + 1.2 * b), dims=dict(month11=.08)); s.see(); s.him(); pieces(s, t, 420, near=.26, avoid=[(V(.45, .72, 1.72), .24), (V(.47, .72, 1.28), .36)]); x = t - FLING; readout(s, t); A = s.render()
    if 0 < x < .6: A = bust(s, A, CW.grip(FLING, .45)[0], x, n=170, sp=3.0, life=.55, col=(1, .60, .26), k=8)
    A = motes(s, A, 260, t=wt(t), k=.7); A = drain(A, 9, 0, 0, q, .44 + .56 * b); d = float(ss(T1["S03"] - .30, T1["S03"] + .02, t)) ** 1.6
    if d > 0: X, Y, _z = s.xy(CW.CC); A = zoomblur(A, .55 * d, X / s.W, Y / s.H, 11, 1 + 1.5 * d) * (1 + .8 * d)
    return A
# ------------------------------------------------------------------ the whole year, backwards
PASS = (W("N03", "year") + .13, W("N03", "completely") + .15, W("N03", "lost") + .06)             # the camera passes the three lines of the title at these words
TX = [("2026", -1.0, 800, 640, WHITE), ("WAS ACTUALLY", -2.3, 740, 748, WHITE), ("INSANE", -3.7, 900, 948, HOT)]   # text, place in the corridor, width and baseline in the last picture
def y04(t):
    """the camera flies backwards: twelve months in one second, then slowly out of the corridor, so the title builds itself"""
    a, b = T0["S04"], T1["S04"]; x = (t - a) / (PASS[0] - a)
    if x < 1: return 59.5 + (TX[0][1] + .5 - 59.5) * (1 - (1 - max(x, -.1)) ** 1.55) if x > 0 else 59.5 - x * 2
    K_ = [(PASS[0], TX[0][1] + .5), (PASS[1], TX[1][1] + .45), (PASS[2], TX[2][1] + .4), (PASS[2] + .36, -6.9), (b + .1, -7.6)]; return float(flow(t, K_)[0, 0])
@L2.camera("S04")
def _(t): y = y04(t); u_ = float(np.clip((t - T0["S04"]) / (PASS[0] - T0["S04"]), 0, 1)); w = (1 - u_); return V(.55 * math.sin(u_ * 5.5) * w, y, 1.55 + .25 * math.sin(u_ * 4.0) * w), V(.25 * math.sin(u_ * 4.2) * w, y + 8, 2.35), 23.0, 9 * math.sin(u_ * 6.0) * w
@functools.lru_cache(1)
def words04():
    """size and height of every line, so that they stand in good order in the last picture"""
    loc, lk, lens, _r = CAMS_["S04"](T1["S04"]); c = Cam(np.array([loc]), np.array([lk]), np.array([lens]), np.array([0.0]), 1080, 1920); o = []
    for w, y, px, by, col in TX: p = c.place(540, by, 1.0, 0); r = p - loc; P = loc + r * (y - loc[1]) / r[1]; d = float(c.project(P[None], 0)[1][0] if False else np.dot(P - loc, nrm(lk - loc))); f = lens / 36 * 1920; o.append((w, V(0, y, P[2]), px * d / f / text_w(w, 1, "A", 900, 114), col))
    return o
CAMS_ = L2.CAMS
@shot2("S04", T0["S04"], T1["S04"], set="corridor", plates=[0, .05, .10, .15, .20, .25, .30, .36, .50, 1.0], scale=.52, spp=14, room=dict(haze=.55, fog=.016))
def _(S, t, q):
    a = T0["S04"]; s = room(S, t, q, focus=6.0, fstop=.20, screens=months(40 - t * 1.2, h=420, glowk=1.15), hides=dict(mon0=1, mon1=float(ss(PASS[2] - .16, PASS[2] - .02, t)))); s.see()
    for i, (w, O, z, c) in enumerate(words04()):
        x = t - PASS[i]
        if y04(t) < O[1] - .25: extrude(s, w, O + V(0, 0, z * .36), z, 0, 0, .22 if i != 1 else .10, c, (1.15 if i < 2 else 1.0) * (1 + 1.2 * math.exp(-max(x, 0) * 7)), (.13, .10, .12) if i < 2 else (.20, .004, .010), wdth=114, n=12)
    sp_ = -(y04(t + .01) - y04(t - .01)) / .02; confetti2(s, 20 - wt(t) * .2 - t, 260, 5, ((-3.4, 3.4), (y04(t) - 1, y04(t) + 9), (0, 5)), dt=.02, near=.5); A = motes(s, s.render(), 240, k=.6); d = math.exp(-(t - a) * 9); hit = sum(math.exp(-(t - p_) * 11) * (t > p_) for p_ in PASS); return zoomblur(A, .50 * d + .0032 * max(sp_ - 5, 0) + .03 * hit, .5, .46, 9, 1 + .25 * d) * (1 + 1.1 * d + .25 * hit)
# ------------------------------------------------------------------ he comes out of the year
@shot2("S04b", T0["S04b"], T1["S04b"], set="corridor", plates=3, acts=["S04b"], room=dict(haze=.5, fog=.014))
def _(S, t, q):
    f = W("N04", "forgotten") + .12; dim = [1 - .97 * float(ss(f + .035 * i, f + .10 + .035 * i, t)) * (i % 2 == (i // 4) % 2) * (1 - .45 * (math.sin(t * 90 + i * 7) > .5) * (t < f + .16 + .035 * i)) for i in range(12)]; g = np.mean(dim); s = room(S, t, q, focus=2.15, fstop=.5, screens=months(t, dim), gains=dict(fx=.35 + .65 * g)); s.see(); s.him(); return motes(s, s.render(), 260, k=.65)
