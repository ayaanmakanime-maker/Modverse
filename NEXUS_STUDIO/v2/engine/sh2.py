"""Shots of the map room and of the United Nations: Caracas, Hormuz, the map of the world."""
from gfx2 import *
# ------------------------------------------------------------------ tools for the table
def flat(s, txt, O, size, col=WHITE, k=1.0, a=1.0, right=(1, 0, 0), up=(0, 1, 0), track=.06, wdth=112, blur=None): return s.on(O, right, up, lambda c: text(c, txt, 0, size * .36, size, "A", 900, wdth, track, "c", pt(col, a, k)), blur=blur, mir=False) if a > .01 else s
def trail(s, P, width, head_, tail, k=3.0, col=HOT, a=1.0, d=None):
    """the part of a line between two shares of its length, brighter at its head"""
    n = len(P); i1 = int(np.clip(head_, 0, 1) * (n - 1)); i0 = int(np.clip(tail, 0, 1) * (n - 1)); return line3(s, P[i0:i1 + 1], width, col, k, a, d=d) if i1 - i0 > 2 else s
def ringon(s, O, r, k=3.0, a=1.0, w=.006, col=HOT): return s.on(O, (1, 0, 0), (0, 1, 0), lambda c: c.drawCircle(0, 0, r, pt(col, a, k, stroke=w)), mir=False) if a > .01 else s
def barrel(c, x, y, r, h, col=(.05, .06, .075), k=1.0, a=1.0, hot=0.0, tilt=.30):
    """an oil barrel: light from the left, two ribs, a lid seen a little from above; x, y: middle of its foot"""
    e = r * tilt; base = tuple(np.array(col) * (1 - hot) + np.array((.80, .012, .02)) * hot); g = grad((x - r, 0), (x + r, 0), [(0, base, 1, .55 * k), (.16, base, 1, 2.3 * k), (.34, base, 1, 1.25 * k), (.72, base, 1, .40 * k), (.93, base, 1, .55 * k), (1, (.3, .45, .9), 1, .30 * k)]); p = skia.Path(); p.moveTo(x - r, y - h); p.lineTo(x - r, y); p.arcTo(skia.Rect.MakeLTRB(x - r, y - e, x + r, y + e), 180, -180, False); p.lineTo(x + r, y - h); p.close(); c.drawPath(p, pt(a=a, shader=g))
    for q in (.33, .67): z = y - h * q; c.drawArc(skia.Rect.MakeLTRB(x - r * 1.03, z - e, x + r * 1.03, z + e), 0, 180, False, pt(a=a, stroke=h * .035, shader=g)); c.drawArc(skia.Rect.MakeLTRB(x - r * 1.03, z - e + h * .026, x + r * 1.03, z + e + h * .026), 0, 180, False, pt((0, 0, 0), .55 * a, stroke=h * .014))
    c.drawOval(skia.Rect.MakeLTRB(x - r, y - h - e, x + r, y - h + e), pt(base, a, 1.9 * k)); c.drawOval(skia.Rect.MakeLTRB(x - r * .90, y - h - e * .84, x + r * .90, y - h + e * .90), pt(base, a, .80 * k)); c.drawOval(skia.Rect.MakeLTRB(x + r * .30, y - h - e * .35, x + r * .52, y - h + e * .10), pt((.01, .01, .012), a))
    if hot: c.drawOval(skia.Rect.MakeLTRB(x - r * 1.7, y - h * 1.3, x + r * 1.7, y + h * .3), pt(add=True, shader=rgrad((x, y - h / 2), h * .9, [(0, HOT, .22 * hot * a, 2.0), (1, HOT, 0, 1)])))
def tanker(s, p, d, L=.030, a=1.0, wake=1.0, k=1.0):
    """a tanker model on the sea: hull, deck, bridge, wake (sizes and places are illustrative)"""
    d = nrm(np.asarray(d, float) * [1, 1, 0]); r_ = V(-d[1], d[0], 0); up = V(0, 0, 1); w = L * .17; h = L * .085
    def go(c, W0=np.asarray(p, float)):
        c.scale(1, -1); P = lambda q: (lambda o: o.close() or o)(functools.reduce(lambda o, v: (o.lineTo(*v) or o), q[1:], (lambda o: o.moveTo(*q[0]) or o)(skia.Path())))
        if wake: c.drawPath(P([(-L * .5, -w * .6), (-L * .5, w * .6), (-L * 2.6, w * 2.3), (-L * 2.6, -w * 2.3)]), pt(a=a * wake, shader=grad((-L * .5, 0), (-L * 2.6, 0), [(0, (.75, .85, 1), .42, .8), (1, (.6, .75, 1), 0, .6)])))
        c.drawPath(P([(L * .56, 0), (L * .40, w), (-L * .5, w), (-L * .5, -w), (L * .40, -w)]), pt((.42, .03, .03), a, .55 * k))
    def deck(c):
        c.scale(1, -1); P = skia.Path(); P.moveTo(L * .54, 0); [P.lineTo(*v) for v in ((L * .39, w * .90), (-L * .48, w * .90), (-L * .48, -w * .90), (L * .39, -w * .90))]; P.close(); c.drawPath(P, pt((.16, .20, .24), a, 1.3 * k)); c.drawRect(skia.Rect.MakeXYWH(-L * .30, -w * .10, L * .62, w * .20), pt((.55, .16, .12), a, .9 * k)); c.drawRect(skia.Rect.MakeXYWH(-L * .46, -w * .72, L * .11, w * 1.44), pt((.85, .86, .88), a, 1.5 * k)); c.drawCircle(-L * .40, 0, w * .16, pt((1, .75, .4), a, 4 * k))
    s.on(p, d, r_, go, mir=False); s.on(np.asarray(p, float) + up * h, d, r_, deck, mir=False, bias=-.002); return s
@functools.lru_cache(8)
def _tex2(b0, b1, b2, b3, w, h):
    """a piece of the night and day Earth (NASA) in Mercator, dark enough to draw on"""
    X, Y = np.meshgrid(np.linspace(b0, b2, w), np.linspace(1, 0, h)); m = lambda la: np.log(np.tan(np.pi / 4 + np.radians(la) / 2)); q = m(b1) + Y * (m(b3) - m(b1)); la = np.degrees(2 * np.arctan(np.exp(q)) - np.pi / 2); d, n = marble("blue"), marble("black"); u_, v_ = ((X + 180) / 360 * 4096 - .5).astype(np.float32), ((90 - la) / 180 * 2048 - .5).astype(np.float32); f = lambda t_: cv2.remap(t_, u_, v_, cv2.INTER_LINEAR); D, N = f(d), f(n); T = world_tex(); hh, ww = T.shape[:2]; C = cv2.remap(T, ((X + 180) / 360 * ww - .5).astype(np.float32), ((90 - la) / 180 * hh - .5).astype(np.float32), cv2.INTER_AREA if False else cv2.INTER_LINEAR); return sat(D, .55, .34, (.85, .95, 1.25)) + N * np.float32([2.0, 1.35, .75]) + C[..., 3:4] * np.float32([.16, .24, .40])
def chart(box, w, h, routes=(), marks=()):
    """a wall screen with a real map; routes: [(points lon lat, share, colour)], marks: [(lon, lat, name, alpha)]"""
    A = _tex2(*box, w, h).copy(); im = np.dstack([A, np.ones((h, w), np.float32)]).astype(np.float16); S = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(w, h, ST_F16, PRE, LIN), im, w * 8); c = S.getCanvas(); m = lambda la: math.log(math.tan(math.pi / 4 + math.radians(la) / 2)); X = lambda lo, la: ((lo - box[0]) / (box[2] - box[0]) * w, (1 - (m(la) - m(box[1])) / (m(box[3]) - m(box[1]))) * h)
    for P, v, col in routes:
        q = [X(*p) for p in P]; n = max(int(v * (len(q) - 1)), 1)
        if v > .01: p_ = skia.Path(); p_.moveTo(*q[0]); [p_.lineTo(*z) for z in q[1:n + 1]]; c.drawPath(p_, pt(col, .35, 2, stroke=h * .030, blur=h * .012, add=True)); c.drawPath(p_, pt(col, 1, 2.6, stroke=h * .010, cap=skia.Paint.kRound_Cap)); c.drawCircle(*q[n], h * .016, pt((1, .8, .75), 1, 3))
    for lo, la, nm, al in marks:
        if al > .01: x, y = X(lo, la); c.drawCircle(x, y, h * .013, pt(WHITE, al, 1.6)); text(c, nm, x + h * .03, y + h * .02, h * .062, "A", 850, 104, paint=pt(WHITE, al, 1.3))
    del c, S; return im[..., :3].astype(np.float32)
from stage import F16 as ST_F16
def great(a, b, n=80, bow=0.0):
    """the shortest way over the Earth between two towns, in longitude and latitude"""
    p, q = (V(math.cos(math.radians(la)) * math.cos(math.radians(lo)), math.cos(math.radians(la)) * math.sin(math.radians(lo)), math.sin(math.radians(la))) for lo, la in (a, b)); w = math.acos(float(p @ q)); v = np.linspace(0, 1, n)[:, None]; P = (np.sin((1 - v) * w) * p + np.sin(v * w) * q) / math.sin(w); return [(math.degrees(math.atan2(y, x)), math.degrees(math.asin(z))) for x, y, z in P]
BOX_ATL = (-95, 4, -45, 47); NYC, CCS = (-73.9, 40.7), (-66.91, 10.46)
# ------------------------------------------------------------------ Caracas: in from the sea, over the mountain, down to the city
CA = PL.terrain("caracas"); CW_ = dict(set="warroom", geo="war_caracas", args=dict(land="caracas")); HZ = PL.terrain("hormuz"); HW_ = dict(set="warroom", geo="war_hormuz", args=dict(land="hormuz"))
RAID = W("N05", "raid"); CCST = W("N05", "Caracas")
@L2.camera("S05")
def _(t):
    a, b = T0["S05"], T1["S05"]; K_ = [(a - .1, CA.at(-66.80, 10.735, .060)), (a + .55, CA.at(-66.825, 10.70, .095)), (a + 1.35, CA.at(-66.855, 10.615, .165)), (b + .1, CA.at(-66.835, 10.575, .255))]; L_ = [(a - .1, CA.at(-66.90, 10.575, .11)), (a + .55, CA.at(-66.90, 10.56, .10)), (a + 1.35, CA.at(-66.905, 10.50, .01)), (b + .1, CA.at(-66.90, 10.465, .035))]; u_ = (t - a) / (b - a); return flow(t, K_)[0], flow(t, L_)[0], 27, 5 - 7 * u_
@functools.lru_cache(1)
def _lights():
    r = np.random.default_rng(3); n = 1500; lo = -66.90 + .085 * np.clip(r.normal(size=n), -1.8, 1.8); la = 10.487 + .019 * np.clip(r.normal(size=n), -1.9, 1.9) - .05 * np.abs(lo + 66.90) * (lo > -66.9); c = r.normal(size=(5, 2)) * [.07, .012] + [-66.90, 10.487]; h = CA.height(*CA.uv(lo, la)) / CA.k; ok = h < 1120; P = CA.at(lo, la, .0035)[ok]; return P, r.random((n, 2))[ok]
def flight(j, v):
    """the way of aircraft j: over the sea, low over the ridge, into the valley (not the real route)"""
    o = (j - 3) * .019; K_ = [(0, (-66.84 + o * 1.6, 10.80, .030)), (.38, (-66.86 + o * 1.4, 10.640, .050)), (.62, (-66.875 + o, 10.545, .040)), (1, (-66.910 + o * .55, 10.455 + .008 * (j % 2), .040))]; q = flow(np.atleast_1d(v), K_); return np.array([CA.at(a, b, c) for a, b, c in q])
@shot2("S05", T0["S05"], T1["S05"], plates=[0, .22, .45, .7, 1], **CW_, room=dict(haze=.35, gains=dict(key=(.13, .18, .33), fx=.7, amb=1.5)))
def _(S, t, q):
    x = t - T0["S05"]; s = room(S, t, q, focus=.62, fstop=.050, screens=desks(t), sea=((.34, .95, 1.75), PL.TOP)); s.see(); P, r = _lights(); light_at(s, P, .0011 + .0013 * r[:, 0] ** 2, (1.0, .60, .27), (1.6 + 3.4 * r[:, 1] ** 2) * (.85 + .15 * np.sin(t * (4 + 5 * r[:, 0]) + 40 * r[:, 1])))
    for j in range(7):
        v = (x - .12 - .07 * ((j * 3) % 7)) / 2.25
        if 0 < v < 1.25: p = flight(j, min(v, 1))[0]; T_ = flight(j, np.linspace(max(v - .16, 0), min(v, 1), 22)); line3(s, T_, .0011, (1, .30, .22), 1.5, .55, halo=.4, core=False); light_at(s, p[None], .0026, (1, .92, .86), 7 * (1 if (t * 2.2 + j * .37) % 1 < .5 else .55)); light_at(s, p[None] - [0, 0, .0], .0016, HOT, 9 * ((t * 1.7 + j * .21) % 1 < .16))
    big(s, "3 JANUARY 2026", 430, 104, t - W("N05") - .02, "US forces raid Venezuela's capital", out=T1["S05"] - W("N05") - .42)
    if t > CCST - .05: solid(s, "CARACAS", CA.at(-66.909, 10.462, .050), .056, t - CCST + .05, 180, 0, .016, WHITE, .95, (.10, .12, .17), mir=False)
    src(s, "Relief from satellite data. Flight paths are schematic", t, T0["S05"] + .5); return motes(s, s.render(), 120, k=.35)
FLY = W("N05", "fly")
@functools.lru_cache(1)
def _out(): K_ = [(0, CA.at(-66.91, 10.445, .012)), (.16, CA.at(-66.89, 10.56, .07)), (.34, (.38, .60, 1.16)), (.52, (.86, 1.25, 1.66)), (.74, (.88, 2.9, 2.10)), (1, (.18, 4.80, 1.93))]; return flow(np.linspace(0, 1, 260), K_)
WG = dict(city_dusk=3.2, tanker=.85, strait=.75, tripoli=.8)                                      # the brightness of each film on the side screens
def desk(j, t, w=464, h=168):
    """a small display on a desk: moving curves, columns or a sweep, no words and no numbers"""
    im = np.zeros((h, w, 4), np.float16); im[..., 3] = 1; im[..., 0], im[..., 1], im[..., 2] = .012, .026, .062; S_ = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(w, h, ST_F16, PRE, LIN), im, w * 8); c = S_.getCanvas(); B_, T_ = (.34, .58, 1.0), t + j * 7.3; rnd = np.random.default_rng(40 + j); ln = lambda x0, y0, x1, y1, col, a, k, sw: c.drawLine(x0, y0, x1, y1, pt(col, a, k, stroke=sw, cap=skia.Paint.kRound_Cap))
    [ln(x, 8, x, h - 8, B_, .16, .8, 1.5) for x in range(24, w, 52)]; [ln(8, y, w - 8, y, B_, .16, .8, 1.5) for y in range(20, h, 32)]
    def wave(x0, x1, y, am, f, col, sp_):
        q = skia.Path(); X_ = np.linspace(x0, x1, 90); Y_ = y + am * (np.sin(X_ * f + T_ * sp_) * .6 + np.sin(X_ * f * 2.3 - T_ * sp_ * 1.4 + j) * .3 + np.sin(X_ * f * 5.1 + T_ * 3 * sp_) * .1); q.moveTo(float(X_[0]), float(Y_[0])); [q.lineTo(float(a_), float(b_)) for a_, b_ in zip(X_[1:], Y_[1:])]; c.drawPath(q, pt(col, .30, 1.6, stroke=10, blur=4, add=True)); c.drawPath(q, pt(col, 1, 1.9, stroke=3.6, cap=skia.Paint.kRound_Cap))
    def rows(x0, x1, y0):
        for i in range(6): L_ = (x1 - x0) * (.35 + .6 * rnd.random()) * min(1, max(0, (T_ * .8 + i * .17) % 1.6 * 2)); ln(x0, y0 + i * 21, x0 + max(L_, 4), y0 + i * 21, B_ if rnd.random() > .2 else HOT, .85, .9, 6)
    if j % 3 == 0: wave(14, w * .66, h * .34, 30, .034, B_, 2.2); wave(14, w * .66, h * .70, 22, .055, HOT, 3.1); rows(w * .72, w - 16, 32)
    elif j % 3 == 1:
        for i in range(15): v_ = .25 + .65 * abs(math.sin(i * 1.7 + T_ * (.8 + .5 * rnd.random()))); c.drawRect(skia.Rect.MakeXYWH(20 + i * 19, h - 18 - v_ * (h - 44), 11, v_ * (h - 44)), pt(HOT if i == 9 else B_, .95, 1.1))
        wave(w * .70, w - 14, h * .5, 34, .06, WHITE, 2.6)
    else:
        x, y, r = w * .24, h * .5, h * .42; [c.drawCircle(x, y, r * k_, pt(B_, .6, 1.0, stroke=2)) for k_ in (1, .66, .33)]; a_ = T_ * 2.1; [ln(x, y, x + r * math.cos(a_ - i * .05), y + r * math.sin(a_ - i * .05), B_, .9 * (1 - i / 12), 1.6, 3.4) for i in range(12)]
        for i in range(5): b_ = rnd.random() * 6.28; d_ = r * (.25 + .65 * rnd.random()); c.drawCircle(x + d_ * math.cos(b_), y + d_ * math.sin(b_), 4.6, pt(HOT, .2 + .8 * math.exp(-((a_ - b_) % 6.283) * .7), 2.4))
        rows(w * .52, w - 16, 32)
    del c, S_; return im[..., :3].astype(np.float32)
def desks(t): return {f"ds{j}": desk(j, t) for j in range(6)}
def war_walls(t, mid, w=560, l="city_dusk", r="strait"): h = int(w * 1.72 / 2.9); g = lambda n, o: sat(crop(lf(n, t + o, int(w * 1.15)), w, h), .7, WG.get(n, 1.5)); return dict(wall0=g(l, 1), wall1=mid, wall2=g(r, 2), **desks(t))
def gulf_walls(t): return war_walls(t, sat(crop(lf(first("tripoli", "tanker"), t, 720), 620, 368, .5, .55), .75, .62), l="tanker")           # the same pictures on the walls in all shots at the Gulf table
@shot2("S05b", T0["S05b"], T1["S05b"], plates=3, acts=["S05b"], **CW_, room=dict(haze=.32, gains=dict(key=(.72, .78, .95))))
def _(S, t, q):
    e = float(s5(FLY - .05, FLY + 1.25, t)); v = float(ss(FLY + 1.0, FLY + 2.0, t)); m = chart(BOX_ATL, 620, 368, [(great(CCS, NYC), v, HOT)], [(*CCS, "CARACAS", 1.0), (*NYC, "NEW YORK", float(ss(FLY + 1.55, FLY + 1.9, t)))]); s = room(S, t, q, focus=3.6, fstop=.13, screens=war_walls(t, m * (2.4 + 2.4 * float(ss(FLY + .9, FLY + 1.2, t)))), dims=dict(lamplight=.13)); s.see(); P, r = _lights(); light_at(s, P[::2], .0026, (1.0, .62, .30), .9 + 1.6 * r[::2, 1]); s.him(); R_ = _out(); trail(s, R_, .0075, e, max(0, e - .55) if e < 1 else .45 * min(1, (t - FLY - 1.25) * 2) + .45, 3.4)
    if e > 0: light_at(s, R_[int(e * 259)][None], .013, (1, .55, .45), 9 * (1 - float(ss(.97, 1, e)) * .6))
    light_at(s, CA.at(-66.91, 10.445, .012)[None], .010, HOT, 6 * (.6 + .4 * math.sin(t * 7))); big(s, "NICOLÁS MADURO", 364, 92, t - FLY - .30, "in US custody, flown to New York", out=9); src(s, "Route schematic. He pleaded not guilty, trial set for June 2027", t, T0["S05b"] + .4, solid_=.965); return motes(s, s.render(), 180, k=.45)
# ------------------------------------------------------------------ Hormuz
STRK, NARR = W("N06a", "strike"), W("N06a", "Strait"); EMP = W("N06a", "empties"); GAP = (56.45, 26.56)
LANE = [(54.7, 25.85), (55.35, 26.13), (55.85, 26.36), (56.25, 26.58), (56.52, 26.60), (56.74, 26.38), (56.86, 26.02), (57.10, 25.62), (57.55, 25.28), (57.95, 25.08)]
@functools.lru_cache(1)
def lane(n=500): P = np.array(LANE); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; Q = flow(np.linspace(0, d[-1], n), [(a, p) for a, p in zip(d, P)]); return HZ.at(Q[:, 0], Q[:, 1], .0)
def fleet(s, t, dens, n=44, L=.030, k=1.0):
    """ships in two lanes; dens: share that still sails"""
    Q = lane(); r = np.random.default_rng(4); ph, sp_, kp = r.random(n), .024 * (.8 + .4 * r.random(n)), np.argsort(np.argsort(r.random(n))) / n; dr = np.gradient(Q, axis=0); dr = nrm(dr * [1, 1, 0]); sd = np.stack([-dr[:, 1], dr[:, 0], 0 * dr[:, 0]], 1)
    for i in range(n):
        f = float(np.clip((dens - kp[i]) * 10 + .5, 0, 1)); g = 1 if i % 2 else -1
        if f <= .02: continue
        v = (ph[i] + sp_[i] * t * g) % 1; j = int(v * 499); e = min(1, v * 16, (1 - v) * 16); p = Q[j] * [1, 1, 0] + sd[j] * (.019 * g) + V(0, 0, PL.TOP + .004); tanker(s, p, dr[j] * g, L * (.85 + .3 * (i % 3) / 2), f * e, 1.0, k)
    return s
@shot2("S06", T0["S06"], T1["S06"], plates=3, acts=["S06"], **HW_, room=dict(haze=.32))
def _(S, t, q):
    x = t - STRK; m = sat(crop(lf(first("tripoli", "tanker"), t, 720), 620, 368, .5, .55), .75, .62); s = room(S, t, q, focus=2.2, fstop=.22, screens=war_walls(t, m, l="tanker")); s.see(); s.him(); fleet(s, t, 1.0); solid(s, "IRAN", HZ.at(56.75, 27.30, .115), .17, t - T0["S06"] - .15, 0, 0, .022, WHITE, .95, (.10, .12, .17), mir=False); c0 = HZ.at(56.4, 27.55, .10)
    if x > -.1:
        for j in range(3): g = ((x + .1) * .62 - j * .22); ringon(s, c0, .05 + 1.0 * g, 3.2, float(np.clip(1 - g, 0, 1) * (g > 0)) * .8, .008)
    big(s, "28 FEBRUARY 2026", 330, 96, t - W("N06a", "US") + .05, "US and Israeli strikes on Iran begin", out=9, bed=.55, subc=(.95, .97, 1.0)); return motes(s, s.render(), 180, k=.4)
@L2.camera("S06b")
def _(t): a, b = T0["S06b"], T1["S06b"]; u_ = (t - a) / (b - a); g = HZ.at(*GAP); return flow(t, [(a - .1, HZ.at(57.75, 25.06, .17)), (a + 1.1, HZ.at(57.12, 25.72, .22)), (b + .1, HZ.at(56.90, 25.86, .46))])[0], flow(t, [(a - .1, HZ.at(56.95, 25.95, .0)), (a + 1.1, HZ.at(56.62, 26.35, .0)), (b + .1, g + V(-.04, .02, -.02))])[0], 30, -5 + 6 * u_
@shot2("S06b", T0["S06b"], T1["S06b"], plates=[0, .33, .66, 1], **HW_, room=dict(haze=.3))
def _(S, t, q): d = 1 - .955 * float(ss(EMP - .65, EMP + .45, t)); s = room(S, t, q, focus=.72, fstop=.06, screens=gulf_walls(t)); s.see(); fleet(s, t, d, k=1.1); tagline(s, HZ.at(*GAP, .01), "STRAIT OF HORMUZ", "ship positions are illustrative", t - NARR, -60, -330, 56, al="l"); g = HZ.at(*GAP, .008); w = max(t - EMP, 0); ringon(s, g, .035 + .13 * ((w * .8) % 1), 3.0, (1 - (w * .8) % 1) * (w > 0), .004); return motes(s, s.render(), 120, k=.35)
FIF = W("N06b", "fifth")
@shot2("S06c", T0["S06c"], T1["S06c"], plates=3, acts=["S06c"], **HW_, room=dict(haze=.26))
def _(S, t, q):
    s = room(S, t, q, focus=1.0, fstop=.16, screens=gulf_walls(t)); s.see(); fleet(s, t, .05, k=.8); s.him(); g = HZ.at(56.42, 26.52, .006); wd = W("N06b", "gap"); ringon(s, g, .030 + .02 * math.sin(t * 5), 3.0, float(ss(wd - .1, wd + .2, t)) * .8, .0032); f0 = T0["S06c"] + .55; r_, up = s.face_cam(); c0 = s.c.loc[0]; fw = s.c.R[0][2]; D = .60; X0 = s.c.place(540 * q, 1130 * q, D, 0); pxm = s.px(D) / q
    for i in range(5):
        x = t - f0 - .07 * i
        if x <= 0: continue
        e = sp(x, 2.8, .6); h_ = float(ss(FIF - .10, FIF + .18, t)) * (i == 2); up1 = sp(t - FIF + .05, 2.4, .5) * (i == 2) if t > FIF - .05 else 0; P = X0 + r_ * ((i - 2) * 150 / pxm) + up * ((1 - e) * -420 / pxm + up1 * 46 / pxm); s.on(P, r_, up, lambda c, h_=h_, x=x: barrel(c, 0, 0, 58 / pxm, 152 / pxm, k=1.0 + .5 * h_, a=min(1, x * 8), hot=h_), blur=0, mir=False)
    hud(s, lambda c: bed(c, 1120, 1480, .80 * float(ss(FIF - .1, FIF + .2, t)))); big(s, "1 IN 5", 1292, 138, t - FIF + .12, "barrels of the world's oil passed here", col=HOT, k=1.2, subs=42); src(s, "Before the war. Source: US Energy Information Administration", t, FIF + .1, y=140); return motes(s, s.render(), 120, k=.35)
LRG, HIST = W("N07", "largest"), W("N07", "history")
@functools.lru_cache(4)
def _hd(name, i, w): a = cv2.imread(f"{R}/footage/work/{name}/{i:04d}.jpg"); return look.lin(cv2.resize(a, (w, int(round(a.shape[0] * w / a.shape[1]))), interpolation=cv2.INTER_AREA)[..., ::-1].astype(np.float32) / 255)
@shot2("S07", T0["S07"], T1["S07"], plates=[0, .09, .15, .19, .23, .27, .32, .38, .5, 1], acts=["S07"], set="warroom", geo="war_hormuz_big", args=dict(land="hormuz", big=True), room=dict(haze=.34))
def _(S, t, q):
    """real footage of the blockade fills the picture, then the camera pulls back out of it into the map room"""
    a = T0["S07"]; x = t - a; i = int(math.floor(x * 30 + 1e-6)) + 42; near = float(1 - ss(.45, 1.1, x)); w = 1160 if x < .75 else 760; foot_ = sat(_hd("blockade_v", min(i, 160), w), .96, 1.15 + .25 * (1 - near)); h = foot_.shape[0]; tw, th = int(round(h * 3.0 / 4.4)), h; x0 = max((w - tw) // 2, 0); tex = foot_[:, x0:x0 + tw]
    s = room(S, t, q, focus=float(flow(t, [(a - .1, 3.9), (a + .6, 5.4), (a + 1.2, 4.6), (HIST - .1, 4.4), (HIST + .35, 1.95), (a + 3.4, 1.95)])[0, 0]), fstop=.10 + .16 * float(ss(.6, 1.4, x)), screens=dict(wall0=sat(crop(lf("tripoli", t, 660), 560, 332), .7, .7), wall1=tex, wall2=sat(crop(lf("strait", t, 660), 560, 332), .7, .55), **desks(t))); s.see(); s.him(); r_, up = s.face_cam(); D0 = a + 1.02
    for i in range(16):
        an = 2 * math.pi * i / 16 + .25 * x; z0 = 2.13 + .05 * math.sin(t * 1.7 + i); p0 = V(.66 * math.cos(an), .60 * math.sin(an), z0); v = max(t - D0 - .088 * ((i * 5) % 16), 0); z = p0[2] - .5 * 5.2 * v * v
        if s.depth(p0) < .12: continue
        if z > PL.TOP + .05: s.on(V(p0[0], p0[1], z), r_, up, lambda c, v=v, i=i: (c.rotate(v * 160 * (-1) ** i), barrel(c, 0, .055, .046, .118, (.10, .11, .14), 1.5, 1, .85 * min(1, v * 6))), mir=False)
        elif v < 1.6: y = v - math.sqrt(2 * (p0[2] - PL.TOP - .05) / 5.2); ringon(s, V(p0[0], p0[1], PL.TOP + .03), .03 + .30 * y, 2.2, max(0, 1 - y * 1.8) * .7, .004)
    n = 16.1 * float(expo(a + .95, a + 1.95, t)); k = float(ss(a + .92, a + 1.15, t)); M_ = 1 / 226.0
    def go(c):                                                                                      # the number stands in the room, a hand's width in front of the wall of light
        c.scale(M_, M_); text(c, f"{n:.1f}", 0, 0, 236, "A", 900, 106, al="c", paint=pt(HOT, k, 1.35)); text(c, "MILLION BARRELS A DAY", 0, 68, 46.5, "A", 900, 104, al="c", paint=pt(WHITE, k, 1.5)); text(c, "gone at the worst point", 0, 118, 39, "I", 700, al="c", paint=pt((.86, .92, 1), float(ss(a + 1.35, a + 1.65, t)), 1.3))
    if k > 0: s.on(V(-.03, 4.55, 4.22), V(1, 0, 0), V(0, 0, 1), lambda c: c.drawRect(skia.Rect.MakeXYWH(-1.5, -1.35, 3.0, 2.2), pt(a=k, shader=grad((0, -1.35), (0, .85), [(0, (.002, .004, .012), .0, 1), (.30, (.002, .004, .012), .74, 1), (.80, (.002, .004, .012), .74, 1), (1, (.002, .004, .012), .35, 1)]))), blur=0, mir=False); s.on(V(-.03, 4.5, 4.22), V(1, 0, 0), V(0, 0, 1), go, blur=0, mir=False)
    src(s, "Real footage: US Navy, Arabian Sea, April 2026", t, a + .10, a + 1.30); src(s, "International Energy Agency, World Energy Outlook 2026", t, a + 1.50, y=136); return motes(s, s.render(), 180, k=.45 * (1 - near))
# ------------------------------------------------------------------ the map of the world
def maptex(m, w=1500, h=844, hi=0.0, gr=0.0, t=0.0, k=1.0):
    """the whole world on the big wall, between the old map (m = 0, Mercator) and the new one (m = 1, Equal Earth); only coast lines, no borders"""
    la = np.linspace(-84, 84, 1200); rad = np.radians(la); my = np.log(np.tan(np.pi / 4 + rad / 2)); ex, ey = equal_earth(np.full_like(la, 180.0), la); kx, ky = (1 - m) * 1.0 + m * ex / np.pi * 1.16, (1 - m) * my + m * ey * 1.16; sc = 6.283 * 1.03 / w; X = (np.arange(w) + .5 - w / 2) * sc; Y = (h / 2 - np.arange(h) - .5) * sc + .34 * (1 - m) + .06 * m; l = np.interp(Y, ky, la); kk = np.interp(Y, ky, kx); lo = X[None] / kk[:, None]; lo = np.degrees(lo); ok = (np.abs(lo) <= 180) & (np.abs(l) < 83.6)[:, None]; T = world_tex(); hh, ww = T.shape[:2]; f = cv2.remap(T, ((lo + 180) / 360 * ww - .5).astype(np.float32), np.repeat(((90 - l) / 180 * hh - .5).astype(np.float32)[:, None], w, 1), cv2.INTER_LINEAR); f = cv2.GaussianBlur(f, (0, 0), .6); L_, Af, Gr, C = [f[..., i:i + 1] for i in range(4)]; gx, gy = np.abs((lo / 15 + .5) % 1 - .5), np.abs((l / 15 + .5) % 1 - .5)[:, None]; gl = np.clip(1 - gx * 15 / np.degrees(sc) / 1.1, 0, 1) + np.clip(1 - gy * 15 / np.degrees(sc) / 1.1, 0, 1); o = np.float32([.012, .020, .046]) * (1 - L_) + np.float32([.085, .115, .175]) * L_ + np.clip(gl, 0, 1)[..., None] * np.float32([.020, .030, .055]) + C * np.float32([.30, .44, .72]); p = 1 + .10 * math.sin(t * 5); o = o + Af * np.float32([1.1, .030, .045]) * hi * p + C * Af * np.float32([1.6, .5, .5]) * hi + Gr * np.float32([.30, .50, .95]) * gr; return (np.where(ok[..., None], o, np.float32([.005, .007, .015])) * k).astype(np.float32)
MAPW = W("N08a", "map")
def votes():
    """which seat glows how (the places in the hall are not the real ones)"""
    r = np.random.default_rng(11); o = r.permutation(193); k = np.zeros(193, int); k[o[:164]] = 1; k[o[164]] = 2; k[o[165:171]] = 3; return k
@shot2("S08", T0["S08"], T1["S08"], set="unhall", plates=[0, .3, .6, 1], acts=["S08"], room=dict(haze=.5, gains=dict(fx=1.15)))
def _(S, t, q): g = float(ss(MAPW - .25, MAPW + .25, t)); s = room(S, t, q, focus=9, fstop=.10, screens=dict(map=maptex(0, hi=.0 + .30 * g, t=t, k=.75 + .45 * g))); s.see(); s.him(); big(s, "4 SEPTEMBER 2026", 430, 92, t - W("N08a", "September") + .1, "the UN votes on how we draw the world", out=9, bed=.5); src(s, "Illustration of the hall, not the real room", t, T0["S08"] + .5, solid_=.975); return motes(s, s.render(), 200, k=.4)
_RAY = np.random.default_rng(11).random(512).astype(np.float32)
def projector(s, t, k=1.0, O=V(0, -12.3, 4.95)):
    """the light that throws the big map, seen from the stage: a small bright window far back and its beam in the haze above the heads"""
    x, y, _z = s.xy(O); w, h = s.W // 4, s.H // 4; Y, X = np.mgrid[0:h, 0:w].astype(np.float32); dx, dy = X * 4 + 2 - x, y - Y * 4 - 2; r = np.hypot(dx, dy) * 1080 / s.W + 1e-3; th = np.arctan2(dy, dx); n = lambda f, v: np.interp((th * f + v) % 512, np.arange(513), np.r_[_RAY, _RAY[:1]]).astype(np.float32)
    ray = .46 * n(7, t * .35) + .34 * n(19, 90 - t * .55) + .20 * n(47, 200 + t * .9); fan = np.clip((dy / np.maximum(r * s.W / 1080, 1) + .16) / .55, 0, 1); fan = fan * fan * (3 - 2 * fan); body = fan * (.16 + 1.25 * ray ** 2.2) / (1 + (r / 210) ** 1.15)
    I = k * (.150 * body + .50 * np.exp(-(r / 26) ** 1.3) + .10 * np.exp(-r / 90)); hot = k * 4.2 * np.exp(-(r / 8.5) ** 2); im = np.dstack([I * .46 + hot, I * .68 + hot, I * 1.0 + hot, 0 * I]).astype(np.float32); return s.layer(9.0, arr_img(im), 0, 0, s.W, s.H)
ONE, SHW, SIZ = W("N08b", "one", 1), W("N08b", "showing"), W("N08b", "size")
@functools.lru_cache(4)
def _shape(which):
    """outline of Africa (1) or Greenland (2) as it looks when its size is right, in units of 1000 km, centred"""
    z = np.load(G + "countries.npz"); i = 0; o = []
    c0 = (18.0, 2.0) if which == 1 else (-41.0, 72.5)
    for n, c in zip(z["n"], z["c"]):
        a = z["pts"][i:i + n]; i += n
        if c == which: l0, p0 = math.radians(c0[0]), math.radians(c0[1]); lo, la = np.radians(a[:, 0]), np.radians(a[:, 1]); kq = np.sqrt(2 / np.maximum(1 + math.sin(p0) * np.sin(la) + math.cos(p0) * np.cos(la) * np.cos(lo - l0), 1e-6)); o.append(np.stack([kq * np.cos(la) * np.sin(lo - l0), kq * (math.cos(p0) * np.sin(la) - math.sin(p0) * np.cos(la) * np.cos(lo - l0))], 1) * 6.371)
    return o
@functools.lru_cache(4)
def _shpath(which):
    p = skia.Path()
    for a in _shape(which): p.moveTo(float(a[0, 0]), -float(a[0, 1])); [p.lineTo(float(x), -float(y)) for x, y in a[1:]]; p.close()
    return skia.Simplify(p)
def country(s, O, which, km, col, k=1.0, a=1.0, yaw=180, fill=.32, gap=.02):
    """a country as a sheet of light: several thin layers give it depth; km: metres in the room per 1000 km"""
    r_, up = turn(yaw); nn = np.cross(r_, up); nn = nn if nn @ (s.c.loc[0] - O) > 0 else -nn; P = _shpath(which)
    for j in range(4, -1, -1): s.on(O - nn * gap * j, r_, up, lambda c, j=j: (c.scale(km, km), c.drawPath(P, pt(col, (fill if j == 0 else .05) * a, .9 * k)), c.drawPath(P, pt(col if j else tuple(.5 + .5 * np.array(col)), (1.0 if j == 0 else .22) * a, (2.3 if j == 0 else 1.0) * k, stroke=(.055 if j == 0 else .03)))), mir=False)
    return s
@shot2("S08b", T0["S08b"], T1["S08b"], set="unhall", plates=3, acts=["S08b"], room=dict(haze=.34))
def _(S, t, q):
    a = T0["S08b"]; s = room(S, t, q, focus=2.9, fstop=.30, screens=dict(map=maptex(0, 300, 168))); s.see(); P, A_ = PL.seats(); K_ = votes(); d = np.hypot(P[:, 0], P[:, 1] - 6); wv = (t - a + .05) * 11; on = np.clip((wv - (d - 4.5)) / .8, 0, 1); col = np.array([(0, 0, 0), (.62, .80, 1.0), HOT, (1, .62, .20)])[K_]; k1 = np.where(K_ == 1, 2.6, np.where(K_ == 2, 9.0 * (t > ONE - .1), np.where(K_ == 3, 2.6, 0))); light_at(s, P + [0, 0, .80], np.where(K_ == 2, .085, .036), col, k1 * on); projector(s, t); s.him(); e = float(s5(SHW - .10, SIZ + .10, t)); g0 = float(ss(SHW - .55, SHW - .15, t)); w = .16 + .30 * e
    if g0 > 0: country(s, V(0, 5.70, 1.24), 1, w * 2 * .86 / 7.4, HOT, 1.0, g0, fill=.26); country(s, s.c.place((868 + 50 * e) * q, (1065 + 30 * e) * q, 2.55, 0), 2, (.275 - .187 * e) * .60, (.45, .68, 1.0), 1.0, g0, fill=.30)
    f = ONE - a; x = t - a
    def go(c):
        o = float(1 - ss(SHW - .30, SHW - .05, t)); k_ = float(ss(0, .2, x)) * o
        if k_ > 0: n = int(round(164 * min(1, max(0, (x - .02) / (f - .10))))); y = 470; text(c, str(n), 630 - 50, y, 210, "A", 900, 104, -.02, "r", pt((.82, .90, 1.0), k_, 1.25)); text(c, ":", 630, y - 12, 190, "A", 900, 100, al="c", paint=pt(WHITE, k_)); z = sp(t - ONE + .05, 3.2, .5) if t > ONE - .05 else 0; c.save(); c.translate(730, y); c.scale(max(z, .01), max(z, .01)); text(c, "1", 0, 0, 210, "A", 900, 104, al="c", paint=pt(HOT, k_, 1.4)); c.restore(); text(c, "FOR", 580, y + 62, 36, "I", 700, track=.14, al="r", paint=pt((.82, .90, 1), k_)); text(c, "AGAINST", 692, y + 62, 36, "I", 700, track=.14, paint=pt(HOT, k_ * min(1, z), 1.3))
    hud(s, go); h2 = float(ss(SIZ - .30, SIZ, t)); big(s, "14 TIMES LARGER", 440, 92, t - SIZ + .35, "than Greenland. The old map shows them alike", out=9) if h2 > 0 else None; src(s, "UN vote of 4 September 2026. Places in the hall are not the real ones", t, a + .3, SHW - .1); return motes(s, s.render(), 200, k=.45)
Y0_, Y1_ = W("N08c", "four"), W("N08c", "years")
@shot2("S08c", T0["S08c"], T1["S08c"], set="unhall", plates=2, acts=["S08c"], room=dict(haze=.34))
def _(S, t, q):
    s = room(S, t, q, focus=2.0, fstop=.55, screens=dict(map=maptex(1, 300, 168))); s.see(); P, A_ = PL.seats(); K_ = votes(); light_at(s, P + [0, 0, .80], .034, np.array([(0, 0, 0), (.62, .80, 1.0), HOT, (1, .62, .20)])[K_], np.where(K_ > 0, 1.7, 0)); projector(s, t, .9); s.him(); a = T0["S08c"]; e = float(s5(Y0_ - .05, Y1_ + .12, t)); yr = 1569 + 457 * e; yr = 2026.0 if e > .9995 else yr
    def go(c): k_ = float(ss(.05, .35, t - a)); odo(c, 540, 386, 176, yr, 4, sep="", k=1.05, a=k_, col=WHITE); f = float(ss(Y1_ + .05, Y1_ + .3, t)); text(c, "Mercator draws his map", 540, 446, 38, "I", 650, al="c", paint=pt((.80, .87, .98), k_ * (1 - float(ss(Y0_, Y0_ + .25, t))))); text(c, "457 YEARS LATER", 540, 448, 46, "A", 850, 108, al="c", paint=pt(HOT, f, 1.25))
    hud(s, go); return motes(s, s.render(), 200, k=.45)
