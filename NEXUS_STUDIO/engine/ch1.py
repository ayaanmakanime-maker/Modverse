"""THE WORLD IN MOTION: Caracas, Hormuz, the map of the world. One red line runs through everything."""
from film import *; import ch0, acts as AC
T5 = ch0.T5; T6 = W("N06") - .40; T6b = W("N06", "one") - .30; T7 = W("N07") - .25; T8 = W("N08") - .40; T8b = W("N08", "it") - .28; T9 = W("N09") - .30
def arc(a, b, n=60, h=.35, t0=0.0, t1=1.0):
    """a line that rises from a and lands on b"""
    u_ = np.linspace(t0, t1, n)[:, None]; a, b = np.asarray(a, float), np.asarray(b, float); return a * (1 - u_) + b * u_ + np.array([0, 0, 1.0]) * h * 4 * u_ * (1 - u_)
def ring(s, O, r, k=3.0, a=1.0, w=.006, col=HOT, up=(0, 1, 0), right=(1, 0, 0), bias=-.02): return s.on(O, right, up, lambda c: c.drawCircle(0, 0, r, pt(col, a, k, stroke=w)), bias=bias, mir=False)
# ------------------------------------------------------------------ 3 January: a calendar page falls open, its red underline runs across the Caribbean
_rel = {}
def relief(n, *a, **k):
    if n not in _rel: _rel[n] = Relief(n, *a, **k)
    return _rel[n]
CAR = dict(caracas=(-66.90, 10.48), sanjuan=(-66.11, 18.20), north=(-69.5, 21.6))
def page(c, w, h, day, mon, k=1.0):
    """a calendar page drawn by hand: month strip, big number, weekday"""
    c.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), pt(shader=grad((0, -h / 2), (0, h / 2), [(0, (.70, .71, .74), 1, k), (1, (.46, .48, .53), 1, k)]))); c.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h * .19), pt(RED, 1, 1.15 * k)); text(c, mon, 0, -h * .345, h * .105, "A", 800, 112, .05, "c", pt(WHITE, 1, 1.1 * k)); text(c, str(day), 0, h * .285, h * .62, "A", 900, 104, -.03, "c", pt((.012, .014, .022), 1)); text(c, {1: "THURSDAY", 2: "FRIDAY", 3: "SATURDAY", 28: "SATURDAY", 4: "FRIDAY"}.get(day, ""), 0, h * .415, h * .052, "I", 600, track=.16, al="c", paint=pt((.10, .11, .14), 1)); [c.drawCircle(x * w, -h * .47, w * .017, pt((.01, .01, .015))) for x in (-.3, 0, .3)]
@shot("S06", T5, T6)
def s06(t, q):
    day = W("N05", "Caracas"); fly = W("N05", "fly"); x = t - T5; M = relief("caribbean", 6.4, 7.0); O = np.array([0, 0, 0]); cc = M.at(*CAR["caracas"], O, .012); sj = M.at(*CAR["sanjuan"], O, .012); no = M.at(*CAR["north"], O, .012); go = u(T5 + .55, T5 + 1.75, t); up_ = u(fly - .15, T6 + .15, t)
    L0, K0 = np.array([.0, -2.1, 3.05]), np.array([.0, .35, 3.0]); L1, K1 = cc + [.30, -2.35, 1.75], cc + [0, .25, .05]; L2, K2 = cc + [-.35, -2.9, 2.9], (cc + no) / 2 + [0, .3, .25]; loc = L0 + (L1 - L0) * go + (L2 - L1) * up_ + [.10 * math.sin(x * .7), 0, 0]; lk = K0 + (K1 - K0) * go + (K2 - K1) * up_; s = stage(loc, lk, 36, 0, t, q, focus=float(np.linalg.norm(loc - (cc if go > .5 else np.array([0, .35, 3.0])))), fstop=.7 * (1 - go) + .45, bg=(.0008, .0012, .0026)); M.draw(s, O, tint=(1.15, 1.1, 1.05))
    f = expo(0, .5, x + .10); fall = u(T5 + .62, T5 + 1.5, t); s.on([0, .35 + .6 * fall, 3.02 - .25 * fall + (1 - f) * .5], *turn(-9 + 9 * f, -78 * fall), lambda c: page(c, .92, 1.10, 3, "JANUARY", 1.0 - .8 * fall)) if fall < .99 else None
    for i in (1, 0):                                                                             # the first two days flip away over the top
        y = float(np.clip((x - .03 - .15 * i) / .20, 0, 1)); a_ = math.radians(172 * y ** 1.25)
        if y < 1: r1, u1 = turn(-9 + 9 * f, 0); O1 = np.array([0, .35, 3.02 + (1 - f) * .5]); bk = nrm(np.cross(u1, r1)); U1 = u1 * math.cos(a_) + bk * math.sin(a_); C1 = O1 + u1 * .55 - U1 * .55 - bk * .004 * (2 - i); s.on(C1, r1, U1, (lambda c, i=i: page(c, .92, 1.10, i + 1, "JANUARY", 1.0 - .5 * math.sin(a_))) if a_ < math.pi / 2 else (lambda c: c.drawRect(skia.Rect.MakeXYWH(-.46, -.55, .92, 1.10), pt((.34, .35, .39), 1, .6))), bias=-.01 * (2 - i) - .03 * (y > 0), mir=False, blur=2.0 * math.sin(a_) * q)
    ul = u(W("N05", "three") - .10, W("N05", "three") + .28, t); hit = t - day
    if ul > 0 and t < day:                                                                       # the underline lets go of the page, falls and becomes the route
        g = u(T5 + .66, T5 + 1.26, t); vv = np.linspace(0, 1, 24)[:, None]; U = np.c_[-.30 + .60 * ul * vv, 0 * vv + .345, 0 * vv + 2.70]; B = sj + (arc(sj, cc, 24, .26, 0, .10) - sj); h_ = np.sin(np.pi * vv) * .05 * math.sin(math.pi * g); line3(s, U * (1 - g) + B * g + np.c_[0 * vv, 0 * vv, h_], .016 * (1 - g) + .010 * g, k=3.2, a=1 - sm(T5 + 1.30, T5 + 1.55, t))
    r0 = u(T5 + 1.05, day + .05, t); line3(s, arc(sj, cc, 50, .26, 0, max(r0, .01)), .010, k=3.0) if r0 > .01 else None
    dot3(s, sj, .014, k=3, a=min(1, r0 * 6)); 
    if hit > 0: [ring(s, cc + [0, 0, .004 * j], .10 + .62 * ((hit * .9 + j * .33) % 1), 2.6, (1 - ((hit * .9 + j * .33) % 1)) * .8, .007) for j in range(3)]; dot3(s, cc, .030, k=5.5); pin(s, cc, "CARACAS", "3 January 2026", 76, 70, 120, t=hit, a=1 - sm(fly + .15, fly + .45, t))
    if up_ > 0: e = u(fly, fly + 1.5, t); line3(s, arc(cc, no + [-.1, 1.0, .35], 70, .75, 0, e), .013, k=3.6); dot3(s, arc(cc, no + [-.1, 1.0, .35], 70, .75, 0, max(e, .02))[-1], .026, k=6); pin(s, arc(cc, no + [-.1, 1.0, .35], 9, .75)[4], "TO NEW YORK", "Nicolás Maduro in US custody", 60, 90, -60, t=t - fly - .45)
    A = s.render(); A = dust(s, A, 260, t=t, k=.8); return A
# ------------------------------------------------------------------ Hormuz as a model on a table; the ships become fewer and fewer
LANE = [(51.4, 27.1), (53.2, 26.35), (54.8, 26.05), (55.75, 26.30), (56.35, 26.58), (56.62, 26.42), (56.72, 25.95), (57.1, 25.45), (58.2, 24.9)]; GAP = (56.45, 26.56)
@functools.lru_cache(2)
def lane(n=400): P = np.array(LANE); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; u_ = np.linspace(0, d[-1], n); return flow(u_, [(a, p) for a, p in zip(d, P)])
def ships(s, M, O, t, dens, k=1.0, size=.013, seed=4, n=64):
    """every dot is a ship (illustration); dens: share of the ships that is still sailing"""
    L = lane(); r = np.random.default_rng(seed); ph = r.random(n); off = r.normal(size=n) * .035; spd = .030 * (.8 + .4 * r.random(n)); keep = np.argsort(np.argsort(r.random(n))) / n
    for i in range(n):
        al = float(np.clip((dens - keep[i]) * 12 + .5, 0, 1))
        if al <= .02: continue
        v = (ph[i] + spd[i] * t * (1 if i % 2 else -1)) % 1; j = v * (len(L) - 1); a = L[int(j)] + (L[min(int(j) + 1, len(L) - 1)] - L[int(j)]) * (j % 1); p = M.at(a[0] + off[i], a[1] + off[i] * .6 + (.035 if i % 2 else -.035), O, .012); dot3(s, p, size, (1.0, .78, .42), 2.4 * k, al * min(1, v * 14, (1 - v) * 14), .8)
@shot("S07", T6, T6b)
def s07(t, q):
    x = t - T6; em = W("N06", "empties"); ho = W("N06", "strait"); M = relief("gulf", 7.2, 6.0); O = np.zeros(3); g = M.at(*GAP, O, .01); z = u(ho - .7, em + .2, t); L0, K0 = g + [-1.3, -2.1, 4.2], g + [-.9, .75, 0]; L1, K1 = g + [.22, -1.75, 1.60], g + [0, .10, .0]; loc, lk = L0 + (L1 - L0) * z, K0 + (K1 - K0) * z; s = stage(loc, lk, 36, -2 + 3 * z, t, q, focus=float(np.linalg.norm(loc - g)), fstop=.5, bg=(.0008, .0012, .0026)); M.draw(s, O, tint=(1.1, 1.05, 1.05)); dens = 1 - .95 * u(em - .55, em + .45, t); ships(s, M, O, t, dens, size=.011 + .004 * (1 - z)); P = np.array([M.at(a, b, O, .010) for a, b in lane(90)]); line3(s, P, .007, k=1.4 + 1.2 * z, a=.55 + .3 * z)
    d1 = W("N06", "weeks"); head(s, "28 FEB 2026", 420, 104, t - d1, 72, "l", a=1 - sm(ho - .25, ho, t), sub="US and Israeli strikes on Iran begin", subs=.36) if t > d1 else None
    if t > ho: pin(s, g, "STRAIT OF HORMUZ", "ship positions are illustrative", 62, -330, -250, t=t - ho); ring(s, g, .16 + .05 * math.sin(t * 5), 3.0, min(1, (t - ho) * 4), .007)
    A = s.render(); return dust(s, A, 220, t=t, k=.7)
TABLE = AC.TABLE
@shot("S07b", T6b, T7)
def s07b(t, q):
    loc, lk, le = AC.CAMS["S07"](t); s = stage(loc, lk, le, 0, t, q, focus=2.45, fstop=.8, bg=(.0009, .0012, .0024)); M = relief("hormuz", AC.TW, 7.0); M.draw(s, TABLE, tint=(1.25, 1.2, 1.15), fade=.10, depth=2.45); g = M.at(*GAP, TABLE, .01); ships(s, M, TABLE, t, .06, size=.006, n=46); ring(s, g, .070, 3.2, 1, .005, bias=-.1); r, up = turn(0)
    for sgn in (-1, 1): s.on(TABLE + [sgn * .74, 0, -.03], [0, 1, 0], [0, 0, 1], lambda c: c.drawRect(skia.Rect.MakeXYWH(-.53, -.02, 1.06, .05), pt((.02, .03, .05))))
    x_ = t - T6b; backdrop(s, clip("strait", x_), (0, 8, 3.2), 16, sat=.20, gain=.20, soft=.35, blur=9); f5 = W("N06", "fifth"); nx(s, "S07", t, T6b, 1.6, blur=0)
    def drops(c):
        for i in range(5):
            e = sp(t - f5 - i * .05, 3.2, .55)
            if e > .01: c.save(); c.translate(540 + (i - 2) * 104, 262); c.scale(e, e); c.drawPath(drop(36), pt(HOT if i == 0 else (.20, .26, .36), 1, 2.2 if i == 0 else 1.0)); c.restore()
    hud(s, drops); source(s, "One fifth of world oil use: US Energy Information Administration", sm(f5 - .3, f5, t))
    A = s.render(floor=.30, glow=[(0, -.5, (.020, .004, .004), 1.0)]); return A
def drop(r): p = skia.Path(); p.moveTo(0, -r * 1.35); p.cubicTo(r * .25, -r * .75, r * .9, -r * .25, r * .9, r * .28); p.cubicTo(r * .9, r * .85, r * .45, r * 1.1, 0, r * 1.1); p.cubicTo(-r * .45, r * 1.1, -r * .9, r * .85, -r * .9, r * .28); p.cubicTo(-r * .9, -r * .25, -r * .25, -r * .75, 0, -r * 1.35); p.close(); return p
# ------------------------------------------------------------------ the line becomes a graph and falls off a cliff
@shot("S07c", T7, T8)
def s07c(t, q):
    x = t - T7; d = T8 - T7; z = u(0, d, x); s = stage([-.9 + 1.5 * z, -5.0, 1.75 - .35 * z], [.15 + .25 * z, 0, 1.45 - .28 * z], 44, 0, t, q, focus=5.0, fstop=.5, bg=(.0008, .0011, .0022)); backdrop(s, clip("tanker_far", x + 1), (0, 9, 3.4), 15, sat=.22, gain=.34, soft=.25, blur=5)
    X = np.linspace(-2.6, 1.55, 260); w0 = .15; r = np.random.default_rng(3); nz = np.interp(X, np.linspace(-2.6, 1.55, 60), r.normal(size=60)); v = np.where(X < w0, 120 + 7 * nz, 0) + np.where(X >= w0, 5.8 + 114 * np.exp(-((X - w0) / .055)) + 1.6 * nz * (X > w0 + .25), 0); Z_ = .80 + v / 120 * 1.25; n = int(260 * np.clip(u(-.25, 1.15, x) * 1.0, .02, 1)); P = np.stack([X, 0 * X, Z_], 1)
    [line3(s, [[-2.6, .02, .80 + k * 1.25], [2.4, .02, .80 + k * 1.25]], .003, (.35, .45, .62), .55, .8, halo=0, core=False) for k in (0, .5, 1)]; line3(s, P[:n], .020, k=3.3); dot3(s, P[n - 1], .038, k=6); r_, up = turn(0); s.on([0, .03, 0], r_, up, lambda c: c.drawPath(area(P[:n]), pt(shader=grad((0, -2.0), (0, -.80), [(0, HOT, .16, .7), (1, HOT, .0, .7)]))), mir=False); head(s, "~120", 452, 120, x + .15, 72, "l", sub="ships a day before the war", subs=.28); head(s, "~6", 908, 150, x - .62, 1008, "r", HOT, 2.2, sub="a day, 1 to 18 March", subs=.225)
    hud(s, lambda c: (text(c, "“…the largest supply disruption in the history", 72, 1226, 38, "I", 600, paint=pt(WHITE, sm(.5, .9, x), 1.0)), text(c, "of the global oil market.”", 72, 1276, 38, "I", 600, paint=pt(WHITE, sm(.6, 1.0, x), 1.0)), text(c, "International Energy Agency, 12 March 2026", 72, 1320, 26, "I", 500, paint=pt((.62, .70, .84), sm(.8, 1.2, x), 1.0)))); source(s, "Ships: Lloyd's List; Kpler, via AFP, 18 March 2026", sm(.3, .7, x)); return s.render(floor=.38, glow=[(0, 0, (.02, .002, .003), 1.6)])
def area(P): p = skia.Path(); p.moveTo(float(P[0, 0]), -.80); [p.lineTo(float(a), float(-c)) for a, _, c in P]; p.lineTo(float(P[-1, 0]), -.80); p.close(); return p
# ------------------------------------------------------------------ the map of the world: Mercator 1569 -> Equal Earth, 164 to 1, 457 years
def seats():
    """171 seats as half circles, sorted from the left end to the right end: (x, z, order)"""
    P = [(r, math.pi * (1 - (k + .5) / m)) for r, m in zip(np.linspace(.335, .60, 6), (21, 24, 27, 30, 33, 36)) for k in range(m)]; P = sorted(P, key=lambda p: (-p[1], p[0])); return [(r * math.cos(a), r * math.sin(a)) for r, a in P]
SEATS = seats()
@shot("S08", T8, T8b)
def s08(t, q):
    one = W("N08", "one"); no_ = W("N08", "one", 1); tru = W("N08", "for"); tr2 = W("N08", "true"); un = W("N08", "UN") - .30; mo = u(tru - .1, tr2 + .55, t); x = t - T8; z = (t - T8) / (T8b - T8); loc = np.array([.35 - .6 * z, -4.6 + .35 * z, 1.9]); s = stage(loc, [0, 0, 1.62], 40, 1.2 - 2 * z, t, q, focus=4.5, fstop=.35, bg=(.0008, .0011, .0022)); hi = sm(tru, tr2, t)
    op = float(expo(.16, 1.0, x)); sq = max(.004, op + .05 * math.sin(min(max(x - .16, 0) / .84, 1) * math.pi) * (1 - op)); cz = 1.78 - .10 * (1 - op); world(s, (0, 0, cz), 1.30, mo, 0.0, pitch=-4, yaw=-10 + 16 * z, hi=hi, green=sm(tru, tr2, t) * .8, sq=sq, a=sm(.15, .24, x)); wh = s.where
    ea = 1 - sm(un + .5, un + 1.3, t)                                                            # the line of the chart settles and becomes the equator; the map is pulled out of it
    if ea > 0:
        lo = np.linspace(-180, 180, 120); E_ = np.array([wh(v, 0) for v in lo]) + [0, -.012, 0]; v = np.linspace(-1, 1, 120); shp = np.where(v < -.25, .30 + .02 * np.sin(v * 40), -.34 + .62 * np.exp(-np.maximum(v + .25, 0) / .055)); rel = 1 - float(expo(-.02, .34, x)); E_ = E_ * (1 - rel) + rel * np.c_[v * 2.0, 0 * v - .02, 0 * v + cz]; E_[:, 2] += shp * rel; line3(s, E_, .013, k=3.0 * ea + .4, a=ea, d=s.depth((0, -.35, cz)))
    vt = t - one + .10; n = 171; r_, up = turn(0); fade = 1 - sm(tru - .30, tru + .12, t)
    if t > un and fade > 0:
        lit = float(np.clip((t - one + .10) / (no_ - .12 - one + .10), 0, 1)) * 164; cnt = int(lit); red = t >= no_; rh = math.exp(-max(t - no_, 0) * 5) if red else 0
        def dots(c):
            for i, (px_, pz) in enumerate(SEATS):
                e = float(spring(t - un - i / 171 * .75, 3.2, .55)) if t > un + i / 171 * .75 else 0
                if e <= .01: continue
                on = i < lit; p = float(np.clip(1 - (lit - i) / 7, 0, 1)) if on else 0
                if i == 164: w, col, k = .0215 * (1 + .9 * rh), (HOT if red else (.20, .26, .37)), (3.0 + 5 * rh if red else .9)
                else: w, col, k = .0205 * (1 + .35 * p), (WHITE if on else (.20, .26, .37)), (.95 + 1.6 * p if on else .9)
                c.drawCircle(px_, -pz + .05 * (1 - min(e, 1)), w * e, pt(col, fade, k))
        O = [0, -1.1, 1.005 - .25 * (1 - fade)]; s.on([0, -1.05, 1.30], r_, up, lambda c: c.drawRect(skia.Rect.MakeXYWH(-1.0, -.75, 2.0, 1.35), pt(shader=rgrad((0, .15), .78, [(0, (.002, .003, .006), .93 * fade * sm(un, un + .5, t), 1), (.70, (.002, .003, .006), .86 * fade * sm(un, un + .5, t), 1), (1, (.002, .003, .006), 0, 1)]))), bias=-.4, mir=False); s.on(O, r_, up, dots, bias=-.5, mir=False)
        na = fade * sm(un + .5, un + .8, t); s.on(O, r_, up, lambda c: (text(c, f"{cnt}", -.085, -.088, .142, "A", 900, 104, -.02, "c", pt(WHITE, na, 1.15)), text(c, "FOR", -.085, -.030, .040, "I", 700, track=.08, al="c", paint=pt((.66, .74, .88), na)), text(c, "1" if red else "0", .170, -.088, .142 * (1 + .25 * rh), "A", 900, 104, -.02, "c", pt(HOT, na, 1.3 + 2 * rh)), text(c, "AGAINST", .170, -.030, .040, "I", 700, track=.04, al="c", paint=pt((.66, .74, .88), na))), bias=-.55, mir=False)
    if mo > .02: g = wh(-40, 73); a = wh(19, 5); label(s, a + [.10, -.15, .02], "AFRICA", "30.4 million km²", .100, t=t - tr2 + .15, k=1.2); label(s, g + [-.22, -.15, .10], "GREENLAND", "2.2 million km²", .062, t=t - tr2, k=1.0)
    hud(s, lambda c: (text(c, "MERCATOR MAP, 1569", 540, 384, 32, "I", 700, track=.10, al="c", paint=pt((.72, .80, .93), sm(.8, 1.2, x) * (1 - sm(.0, .25, mo)))), text(c, "EQUAL EARTH MAP", 540, 470, 32, "I", 700, track=.10, al="c", paint=pt((.72, .80, .93), sm(.5, .95, mo))))); source(s, "UN General Assembly, 4 September 2026 (non-binding; 6 abstentions)", sm(.4, .8, x)); return s.render(floor=.34, glow=[(0, 0, (.006, .008, .014), 1.6)])
@shot("S08b", T8b, T9)
def s08b(t, q):
    """457 years: the counter runs, he waits for it to finish"""
    loc, lk, le = AC.CAMS["S08"](t); s = stage(loc, lk, le, 0, t, q, focus=2.45, fstop=1.0, bg=(.0008, .0011, .0022)); world(s, (.05, 1.9, 1.75), 1.75, 1.0, 0.0, yaw=-8, hi=.55, green=.3); a, b = W("N08", "only") - .1, W("N08", "years", end=True) - .15; y = 1569 + 457 * float(u(a, b, t) ** .8); nx(s, "S08", t, T8b, 2.45); x = sm(T8b, T8b + .25, t)
    hud(s, lambda c: (text(c, str(int(round(y))), 540, 358, 180, "A", 900, 108, -.02, "c", pt(HOT, x, 1.25)), c.drawRect(skia.Rect.MakeXYWH(210, 392, 660, 7), pt((.16, .20, .28), x)), c.drawRect(skia.Rect.MakeXYWH(210, 392, 660 * (y - 1569) / 457, 7), pt(HOT, x, 2.6)), text(c, "1569", 210, 444, 34, "I", 600, paint=pt((.66, .74, .88), x)), text(c, "2026", 870, 444, 34, "I", 600, al="r", paint=pt((.66, .74, .88), x)))); return s.render(floor=.3)
