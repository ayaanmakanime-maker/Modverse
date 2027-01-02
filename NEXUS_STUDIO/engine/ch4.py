"""INDIA'S YEAR: one in six, the home World Cup, a rocket from Hyderabad, a trade deal and a group chat."""
from film import *; from stage import _splat; import acts as AC; from ch2 import stars
from ch0 import crowd
T17, T18, T18b, T19, T20, T20b, T21 = AC.T17, AC.T18, AC.T18b, AC.T19, AC.T20, AC.T20b, AC.T21
ONE6, WON, NOH = W("N17", "One"), W("N18", "won"), W("N18", "No"); TRI = (SAFFRON, (1, 1, 1), (.03, .55, .09))
def lights(s, P, size, col, a, depth, blur=0.0):
    """many points of light as one layer (adds light, hides nothing)"""
    q, z = s.c.project(np.asarray(P, float), 0); m = (z > .15) & (q[:, 0] > -20) & (q[:, 0] < s.W + 20) & (q[:, 1] > -20) & (q[:, 1] < s.H + 20); o = np.zeros((s.H, s.W, 3))
    if m.any(): _splat(o, q[m, 0], q[m, 1], np.maximum(size * s.f / z[m], .55 * s.H / 1920), np.asarray(col, float)[m], np.asarray(a, float)[m] * (s.H / 1920) ** 2 * 4)
    return s.layer(depth, arr_img(np.dstack([o, np.zeros((s.H, s.W))]).astype(np.float32)), 0, 0, blur=blur)
# ------------------------------------------------------------------ one in six
@functools.lru_cache(1)
def people(n=(34, 46), st=.30, seed=6):
    r = np.random.default_rng(seed); x, y = np.meshgrid((np.arange(n[0]) - n[0] / 2 + .5) * st, -1.9 + np.arange(n[1]) * st); P = np.stack([x.ravel(), y.ravel()], 1) + r.uniform(-.07, .07, (x.size, 2)); k = np.zeros(len(P), bool); o = r.permutation(len(P)); k[o[:int(round(len(P) / 6))]] = True; m = np.hypot(P[:, 0], P[:, 1]) > .52; return P[m], k[m], r.random((m.sum(), 2))
def person(c, x, y, h, col, k, a=1.0): r = h * .15; c.drawCircle(x, y - h * .83, r, pt(col, a, k)); p = skia.Path(); w = h * .20; p.moveTo(x - w, y); p.lineTo(x - w, y - h * .44); p.cubicTo(x - w, y - h * .66, x + w, y - h * .66, x + w, y - h * .44); p.lineTo(x + w, y); p.close(); c.drawPath(p, pt(col, a, k * .8))
@shot("S17", T17, T18)
def s17(t, q):
    loc, lk, le = AC.CAMS["S17"](t); s = stage(loc, lk, le, 0, t, q, focus=3.15, fstop=.45, bg=(.0011, .0010, .0018)); P, K, J = people(); z3 = np.c_[P, 0 * P[:, 0]]; Q, Z = s.c.project(z3, 0); wave = (t - ONE6 + .05) * 4.2; d = np.hypot(P[:, 0], P[:, 1]); on_ = np.clip((wave - d) / .5, 0, 1) * (t > ONE6 - .05); pop = np.exp(-np.maximum(wave - d, 0) * 1.0) * on_; o = np.argsort(-Z); H = .205
    def crowd_(sel):
        def go(c):
            for i in sel:
                h = H * (.9 + .2 * J[i, 0]) * s.f / Z[i] * (1 + .30 * on_[i] * K[i] + .25 * pop[i] * K[i]); x, y = Q[i]
                if x < -h or x > s.W + h or y > s.H + h: continue
                f = float(np.exp(-max(Z[i] - 3, 0) / 7)); b = (.10 + .05 * J[i, 1]) * f
                if K[i] and on_[i] > 0: e = on_[i]; person(c, x, y, h, tuple(np.array((.45, .55, .78)) * (1 - e) + np.array(SAFFRON) * e), b * (1 - e) + e * (1.5 + 1.4 * pop[i]) * (.35 + .65 * f))
                else: person(c, x, y, h, (.45, .55, .78), b * (1 - .35 * on_[i]))
        return go
    cut = s.depth((0, 0, .9)); far, near = [i for i in o if Z[i] > cut], [i for i in o if .2 < Z[i] <= cut]; s.add(cut + .9, crowd_(far), blur=1.2 * q); s.add(cut - .6, crowd_(near), blur=2.2 * q)
    shot_panel(s, (-2.05, 3.6, 2.05), 1.7, 2.5, clip("ghat", t - T17), -20, 0, gain=1.0); shot_panel(s, (2.15, 4.2, 2.20), 1.7, 2.5, clip("diya", t - T17 + 1), 20, 0, gain=1.0); nx(s, "S17", t, T17, cut); head(s, "1 IN 6", 384, 190, t - ONE6 + .02, sub="people alive live in India", subs=.22, col=SAFFRON, k=1.15); source(s, "UN World Population Prospects: 1.48 of 8.3 billion (2026)", sm(ONE6, ONE6 + .3, t)); A = s.render(floor=.35, glow=[(0, -.2, (.030, .012, .002), 1.8)]); return dust(s, A, 220, t=t, col=(1.0, .78, .5))
# ------------------------------------------------------------------ the home World Cup
@functools.lru_cache(2)
def bowl_pts(n=9000, seed=4):
    r = np.random.default_rng(seed); a, v, w = r.random(n) * 6.283, r.random(n), r.random((n, 3)); tier = (v * 3).astype(int) / 3; v = tier + (v - tier) * .80; R_ = 1.10 + .42 * v; c = np.array([(.62, .74, 1.0), SAFFRON, (1, 1, 1), (.08, .75, .22)])[np.searchsorted([.52, .78, .90, 1.01], w[:, 0])]; return np.stack([R_ * np.cos(a), R_ * np.sin(a), .03 + .30 * v ** 1.1], 1), c, w
def bowl(s, t, O=(0, 2.6, 0), R_=(6.4, 7.2), gain=1.0, blur=0.0, cheer=0.0):
    """a stadium made of thousands of lights, with four floodlights"""
    P, c, w = bowl_pts(); O = np.array(O, float); X = P * [R_[0], R_[1], 6.6] + O; X[:, 2] += cheer * .07 * np.abs(np.sin(t * 9 + w[:, 1] * 6.3)); tw = .35 + .65 * np.abs(np.sin(t * (1.5 + 4 * w[:, 2]) + w[:, 1] * 6.28)) ** 2; fl = (np.sin(t * 7 + w[:, 1] * 900) > .992) * 9.0; lights(s, X, .017, c, (tw + fl) * .55 * gain, 40, blur)
    L = []; 
    for sx in (-1, 1):
        for sy in (-.75, .95):
            b = O + [sx * R_[0] * 1.50, sy * R_[1] * 1.45, 4.3]
            for i in range(5):
                for j in range(3): L.append(b + [(i - 2) * .16, 0, j * .16])
    return lights(s, L, .055, np.tile([[1.0, .97, .90]], (len(L), 1)), np.full(len(L), 7.0 * gain), 39, blur)
def field(s, O=(0, 2.6, 0), R_=(6.4, 7.2), k=1.0):
    def go(c):
        p = skia.Path(); p.addOval(skia.Rect.MakeXYWH(-R_[0], -R_[1], 2 * R_[0], 2 * R_[1])); c.save(); c.clipPath(p, True); [c.drawRect(skia.Rect.MakeXYWH(-R_[0], -R_[1] + i * .9, 2 * R_[0], .9), pt((.010, .060, .018) if i % 2 else (.014, .082, .024), 1, k)) for i in range(17)]; c.restore(); c.drawPath(p, pt((1, 1, 1), 1, 1.5 * k, stroke=.05)); c.drawOval(skia.Rect.MakeXYWH(-R_[0] * .46, -R_[1] * .46, R_[0] * .92, R_[1] * .92), pt((1, 1, 1), .35, .6 * k, stroke=.022)); c.drawRect(skia.Rect.MakeXYWH(-.17, -1.05, .34, 2.1), pt((.36, .26, .14), 1, .55 * k)); [c.drawRect(skia.Rect.MakeXYWH(-.25, y, .5, .018), pt((1, 1, 1), 1, 1.1 * k)) for y in (-.92, .90)]
    return s.on(O, (1, 0, 0), (0, 1, 0), go, bias=8, mir=False)
def six(v): a = [(0, (0, 1.72, .12)), (.35, (-.35, 4.7, 2.7)), (.62, (-.85, 7.2, 3.5)), (1, (-1.9, 11.0, 1.55))]; return flow(np.atleast_1d(v), a)
@shot("S18a", T18, WON - .05)
def s18a(t, q):
    x = t - T18; d = WON - .05 - T18; z = x / d; s = stage([0, -3.0, 1.5], [0, 0, 1.5], 55, -4 + 6 * z, t, q, focus=3.0, fstop=.9, bg=(.0009, .0011, .0020)); r = np.random.default_rng(5)
    for i in range(46): a, b = r.uniform(-2.6, 2.6), r.uniform(.1, 3.4); dot3(s, (a * 1.5 - x * (.9 + r.random()), 6 + r.random() * 3, b * 1.35 - .3), .030, [(1, .95, .85), SAFFRON, (.6, .75, 1)][i % 3], 3.2 * (.4 + .6 * r.random()), 1, 0, blur=26 * q)
    Rm = AC.S.rot(nrm(np.array([.25, .15, 1.0])), 1300 * x) ; Rt = AC.S.rot(np.array([1.0, 0, 0]), 62) @ AC.S.rot(np.array([0, 1.0, 0]), 22); rr = .30 * (1 + 1.9 * z ** 3.2); ball(s, (.02 - .05 * z, 0, 1.50), rr, Rt @ Rm, "white", key=(-.55, -.6, .65), rim=(1.0, .55, .25), gain=1.05); head(s, "MARCH", 380, 150, x + .05, a=1 - sm(d - .25, d - .05, x)); A = s.render(); return A * (1 + .5 * sm(d - .1, d, x))
@shot("S18b", WON - .05, NOH - .08)
def s18b(t, q):
    x = t - WON + .05; d = NOH - .03 - WON; v = float(np.clip(x / 1.9, 0, 1)) ** .82; z = u(0, 2.3, x); B = six(v)[0]; s = stage(np.array([.62, -2.3, .55]) * (1 - z) + np.array([.15, -2.9, 3.35]) * z, np.array([0, 1.9, 1.02]) * (1 - z) + np.array([-.45, 6.2, 2.45]) * z, 32, 2 - 3 * z, t, q, focus=8, fstop=.10, bg=(.0008, .0010, .0020)); land = x - 1.9; field(s); bowl(s, t, cheer=sm(1.5, 2.1, x), gain=1.0 + .5 * sm(1.6, 2.2, x)); P = six(np.linspace(0, v, 60)); line3(s, P, .028, k=3.4, a=1 - .5 * sm(2.2, 3, x)); ball(s, B, .085, AC.S.rot(np.array([1.0, .3, 0]), 900 * x), "white", key=(-.3, -.5, .8), gain=1.3, a=float(1 - sm(1.86, 1.92, x)))
    if x < .5: [s.on((0, 1.72, .02), (1, 0, 0), (0, 1, 0), lambda c, i=i: c.drawCircle(0, 0, .1 + (1.5 + i) * x, pt((1, .9, .7), 1 - x / .5, 2, stroke=.02)), mir=False) for i in range(2)]
    if land > -.1: confetti(s, land + 2.0, 420, 8, box=((-3.4, 2.4), (-.6, 7.5), (.1, 5.2)), size=(.030, .046), a=sm(-.1, .25, land))
    ip = W("N18", "India") - T18; head(s, "INDIA", 480, 250, x + .1, k=1.1, sub="T20 World Cup champions", subs=.155); hm = W("N18", "home"); hud(s, lambda c: (c.drawRRect(rrect(218, 556, 644, 72, 36), pt((.006, .008, .014), .82 * sm(hm - .15, hm + .1, t))), text(c, "AT HOME, IN AHMEDABAD", 540, 606, 40, "I", 800, track=.05, al="c", paint=pt(SAFFRON, sm(hm - .15, hm + .1, t), 1.15)))); source(s, "Final, 8 March 2026: India beat New Zealand by 96 runs", sm(.2, .5, x)); A = s.render(); A = sparks(s, A, six(1.0)[0], land, 260, 3, sp=3.0, col=(1, .62, .25), size=.02) if land > 0 else A; return A * (1 + 2.6 * math.exp(-x * 13))
HOSTS = [("2007", "South Africa"), ("2009", "England"), ("2010", "West Indies"), ("2012", "Sri Lanka"), ("2014", "Bangladesh"), ("2016", "India"), ("2021", "UAE + Oman"), ("2022", "Australia"), ("2024", "USA + West Indies"), ("2026", "India + Sri Lanka")]
@shot("S18c", NOH - .08, T18b)
def s18c(t, q):
    x = t - NOH + .08; d = T18b - NOH + .08; z = u(0, d, x); s = stage([-.26 + .36 * z, -3.12 + .20 * z, 1.70], [0, 0, 1.66], 42, -1.5 + 2 * z, t, q, focus=3.0, fstop=.6, bg=(.0008, .0010, .0020)); bowl(s, t, O=(0, 6.5, 0), gain=.9, blur=7 * q, cheer=.5); w, h = 1.25, 1.13
    def con(c, w, h):
        rh = h / 10.5
        for i, (y, n) in enumerate(HOSTS):
            yy = -h / 2 + rh * (.25 + i + .74); e = sm(.02 * i, .02 * i + .15, x + .1); last = i == 9; st = expo(.20 + .105 * i, .36 + .105 * i, x) if not last else 0; lit = sm(1.32, 1.50, x) if last else 0; col = tuple(np.array(WHITE if isinstance(WHITE, tuple) else hx_(WHITE)) * (1 - lit) + np.array(SAFFRON) * lit); k = (1 - .62 * st) * (1 + 1.3 * lit)
            text(c, y, -w / 2 + .07, yy, .078, "A", 800, 104, paint=pt(col, e, k)); text(c, n, -w / 2 + .33, yy, .078, "A", 700 if not last else 900, 104, paint=pt(col, e, k))
            if st > 0: c.drawRect(skia.Rect.MakeXYWH(-w / 2 + .06, yy - .032, (w - .12) * float(st), .008), pt(HOT, 1, 2.2))
            if last and lit > 0: p = skia.Path(); p.moveTo(w / 2 - .150, yy - .030); p.lineTo(w / 2 - .120, yy); p.lineTo(w / 2 - .055, yy - .070); m = skia.PathMeasure(p, False); o = skia.Path(); m.getSegment(0, m.getLength() * lit, o, True); c.drawPath(o, pt(SAFFRON, 1, 2, stroke=.015, cap=skia.Paint.kRound_Cap))
    glass(s, (0, 0, 1.705), w, h, 0, 0, con, .04, 1, 1.1); head(s, "HOSTS WHO WON", 345, 96, x + .1, wdth=104, sub="T20 World Cup, 2007 to 2026", subs=.36); confetti(s, x + 4.5, 130, 9, box=((-1.6, 1.6), (-1.2, 2.2), (0, 3.6)), split=[2.9]) if x > 1.3 else None; A = s.render(floor=.35, glow=[(0, 0, (.024, .010, .003), 1.6)]); return A
def hx_(c): return look.hexlin(c)
def star(c, x, y, r, col, k, a=1.0): p = skia.Path(); [(p.moveTo if i == 0 else p.lineTo)(x + (r if i % 2 == 0 else r * .45) * math.sin(i * .62832), y - (r if i % 2 == 0 else r * .45) * math.cos(i * .62832)) for i in range(10)]; p.close(); c.drawPath(p, pt(col, a, k))
@shot("S18d", T18b, T19)
def s18d(t, q):
    loc, lk, le = AC.CAMS["S18"](t); e = u(AC.TOSS + .05, T19 + .05, t); s = stage(loc, lk, le, 0, t, q, focus=2.5, fstop=.7, bg=(.0009, .0010, .0018)); bowl(s, t, O=(0, 8.5, -.3), gain=.95, blur=10 * q, cheer=1); b = AC.ball_at(t); x = t - AC.TOSS; Rm = AC.S.rot(nrm(np.array([1.0, .2, .3])), 40 + 620 * max(x, 0)); ball(s, b, AC.BALLR, Rm, "white", key=(-.5, -.6, .65), rim=(1, .6, .3), gain=1.05, depth=s.depth(b) - .05); d = s.depth((0, 0, 1.4)); nx(s, "S18", t, T18b, d)
    if x > 0: P = np.array([AC.ball_at(v) for v in np.linspace(AC.TOSS, t, 24)]); line3(s, P, .006 + .003 * e, k=2.6, d=d - .05)
    wt = [W("N18", "team"), W("N18", "ever", 1), W("N18", "three")]; fd = 1 - sm(AC.TOSS + .25, T19 - .05, t)
    hud(s, lambda c: [(star(c, 290 + 250 * i, 318, 70 * sp(t - a_ + .08, 3.4, .45), SAFFRON if i < 2 else HOT, 1.9 if i < 2 else 2.6, fd), text(c, y, 290 + 250 * i, 448, 48, "A", 800, 104, al="c", paint=pt(WHITE, sm(a_, a_ + .15, t) * fd, 1.05))) for i, (a_, y) in enumerate(zip(wt, ("2007", "2024", "2026"))) if t > a_ - .08]); A = s.render(floor=.35, glow=[(0, 0, (.030, .012, .002), 1.5)]); return dust(s, A, 180, t=t, col=(1, .8, .55)) * (1 + 2.2 * sm(T19 - .12, T19, t) ** 2)
# ------------------------------------------------------------------ the rocket (own 3D model, labelled as an illustration)
@functools.lru_cache(1)
def rocket():
    """a slim solid-fuel rocket as a turned profile: (height, radius); nose at the top"""
    Z_ = [(0, .060), (.02, .085), (.06, .085), (.075, .100), (.93, .100), (.95, .098), (1.00, .098), (1.02, .100), (1.55, .100), (1.58, .088), (1.62, .088), (1.64, .090), (1.92, .090), (1.95, .096), (2.18, .096), (2.27, .084), (2.35, .060), (2.41, .032), (2.44, .0)]; z = np.array([a for a, _ in Z_]); r = np.array([b for _, b in Z_]); na = 49; an = np.linspace(0, 2 * np.pi, na); V_ = np.stack([np.outer(r, np.cos(an)), np.outer(r, np.sin(an)), np.repeat(z[:, None], na, 1)], -1).reshape(-1, 3); dz = np.gradient(r, z); N = np.stack([np.outer(np.ones(len(z)), np.cos(an)), np.outer(np.ones(len(z)), np.sin(an)), np.repeat(-dz[:, None], na, 1)], -1).reshape(-1, 3); return V_, grid(na, len(z)), nrm(N), np.repeat(z, na), np.tile(an, len(z))
def draw_rocket(s, O, R3=None, scale=1.0, key=(-.6, -.5, .3), fire=1.0, warm=1.0, gain=1.0):
    V_, F, N, z, an = rocket(); R3 = np.eye(3) if R3 is None else R3; W0 = V_ @ R3.T * scale + np.asarray(O, float); k1 = nrm(np.array(key, float)); A_ = np.c_[N @ R3.T, z, np.cos(an), np.sin(an)]
    def shade(at, zb, m, ray):
        n = at[..., :3]; n = n / (np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9); h = at[..., 3:4]; D = ray(); nl = np.clip((n * k1).sum(-1), 0, 1)[..., None]; blk = ((h > .93) & (h < 1.03)) | ((h > 1.55) & (h < 1.65)) | (h < .07) | ((h > 1.905) & (h < 1.945)); red = (h > 1.70) & (h < 1.74); al = np.where(blk, np.array([[.012, .013, .016]]), np.where(red, np.array([[.55, .012, .016]]), np.array([[.72, .73, .76]]))); pan = 1 - .10 * (np.abs(((h * 9) % 1) - .5) > .47); hv = nrm(k1 - D); sp_ = np.clip((n * hv).sum(-1), 0, 1)[..., None] ** 30; fr = (1 - np.clip(-(n * D).sum(-1), 0, 1))[..., None] ** 3; up = np.clip(1 - h / .9, 0, 1) ** 2; o = al * pan * (.05 + 1.5 * nl) + sp_ * .22 + fr * np.array([.25, .38, .75]) * .30 + al * up * np.array([1.0, .42, .12]) * .9 * warm; return (o * gain).astype(np.float32)
    r = draw(s, W0, F, A_, shade); s.layer(s.depth(np.asarray(O) + R3 @ [0, 0, 1.2 * scale]), arr_img(r[0]), r[1], r[2]) if r else None; return s
def plume(s, O, dn, L, w, t, k=1.0, seed=0):
    """exhaust flame: three soft tongues of light in the plane of the camera"""
    dn = nrm(np.asarray(dn, float)); O = np.asarray(O, float); v = nrm(O - s.c.loc[0]); sd = nrm(np.cross(dn, v)); fl = 1 + .07 * math.sin(t * 71 + seed) + .05 * math.sin(t * 113)
    for ww, LL, col, kk, bl in ((1.9, 1.0, (1.0, .22, .04), 2.2, .55), (1.1, .82, (1.0, .50, .14), 4.2, .28), (.55, .60, (1.0, .88, .66), 8.0, .12)):
        def go(c, ww=ww, LL=LL, col=col, kk=kk): a, b = w * ww, L * LL * fl; p = skia.Path(); p.moveTo(-w * .55, 0); p.cubicTo(-a, b * .22, -a * .75, b * .6, 0, b); p.cubicTo(a * .75, b * .6, a, b * .22, w * .55, 0); p.close(); c.drawPath(p, pt(shader=grad((0, 0), (0, b), [(0, col, 1, kk * k), (.45, col, .72, kk * k), (1, col, 0, kk * k)]), add=True))
        s.on(O, sd, -dn, go, blur=w * s.px(s.depth(O)) * bl, bias=.05, mir=False)
    return s
@functools.lru_cache(1)
def puffs(n=42, seed=9): r = np.random.default_rng(seed); return r.random((n, 6))
REA, ORB, FST, TRY = W("N19", "reached"), W("N19", "orbit"), W("N19", "first"), W("N19", "try")
@shot("S19", T19, REA - .10)
def s19(t, q):
    x = t - T19; d = REA - .10 - T19; z = x / d; h = 3.5 + 7.5 * x + 1.4 * x * x; up = np.array([.10 * math.sin(x * 2), 0, 1.0]); O = np.array([.10 + .02 * math.sin(x * 9), 0, h]); s = stage([1.35 - 1.5 * z, -4.9 + .35 * z, h + .05 + .6 * z], [.05, 0, h + 1.02 - .10 * z], 38, 5 - 7 * z, t, q, focus=4.9, fstop=.25, bg=(.0007, .0010, .0024))
    hz = h * 24
    s.add(90, lambda c: c.drawRect(skia.Rect.MakeWH(s.W, s.H), pt(shader=grad((0, 0), (0, s.H), [(0, (.004, .008, .026), 1, 1), (.42, (.020, .030, .075), 1, 1), (.74, (.42, .145, .055), 1, 1.15 - .5 * z), (.90, (1.0, .46, .14), 1, 1.35 - .7 * z), (1, (.75, .22, .07), 1, 1.0 - .5 * z)]))), mir=False)
    for a, b, c_, e, f, g in puffs():                                                              # clouds and smoke rush past
        y = 2 + b * 7; p = np.array([(a - .5) * 8.5, y, h - 3 + ((c_ * 9 - 5.6 * x * (1 + .5 * e)) % 9) - 1.5]); sz = .5 + 1.0 * e; s.add(s.depth(p), (lambda c, p=p, sz=sz, f=f: (lambda X: [c.drawCircle(X[0] + o_ * sz * s.f / X[2], X[1] + (abs(o_) * .25) * sz * s.f / X[2], sz * (1 - abs(o_) * .45) * s.f / X[2], pt(shader=rgrad((X[0] + o_ * sz * s.f / X[2], X[1]), sz * s.f / X[2], [(0, (.62, .40, .33), .17 + .10 * f, .75), (.5, (.36, .28, .32), .09, .7), (1, (.2, .2, .3), 0, .6)]))) for o_ in (-.9, -.35, .3, .85)])(s.xy(p))), mir=False)
    T_ = np.array([[.10 - .22 * v ** 2 * 4, .15 * v, h - v * 12] for v in np.linspace(.02, 1, 40)]); line3(s, T_, .035, k=3.0, d=s.depth(O) + .3); draw_rocket(s, O, AC.S.rot(np.array([0, 0, 1.0]), 30 * x), .80, key=(-.75, -.45, .15)); plume(s, O + [0, 0, .02], (-.02, 0, -1), 1.75, .125, t, .55); hud(s, lambda c: c.drawRect(skia.Rect.MakeXYWH(0, 0, 1080, 760), pt(shader=grad((0, 0), (0, 760), [(0, (.002, .004, .012), .75, 1), (1, (.002, .004, .012), 0, 1)])))); head(s, "VIKRAM-1", 410, 170, x + .02, sub="Skyroot Aerospace, Hyderabad", subs=.20); source(s, "Illustration: own 3D model", 1); A = s.render(); return A * (1 + 2.6 * math.exp(-x * 13))
# ------------------------------------------------------------------ orbit, then the same planet turns from India to Europe
GO = np.array([0, 0, 1.62]); GR = .66
def eglobe(s, lon, tilt, sun): return world(s, GO, 2 * GR, 1.0, 1.0, spin=-lon, tilt=tilt, real=1.0, sun=sun, night=1.3)
@functools.lru_cache(8)
def _orb(lon, tilt, n=260):
    """climb from Sriharikota (80.2 E, 13.7 N), then one round orbit; points in world space for the globe at rest"""
    cs, sn = math.cos(math.radians(-lon)), math.sin(math.radians(-lon)); a1 = math.radians(tilt); M = np.array([[1, 0, 0], [0, math.cos(a1), -math.sin(a1)], [0, math.sin(a1), math.cos(a1)]]) @ np.array([[cs, -sn, 0], [sn, cs, 0], [0, 0, 1]]); p0 = M @ sphere(np.array(80.23), np.array(13.72)); dr = nrm(M @ (sphere(np.array(88.0), np.array(4.0)) - sphere(np.array(80.23), np.array(13.72)))); e2 = nrm(dr - p0 * (dr @ p0)); v = np.linspace(0, 1, n); an = v * 2 * np.pi * 1.06; alt = 1 + .17 * (1 - np.exp(-(an / .42) ** 1.5)); return (p0[None] * np.cos(an)[:, None] + e2[None] * np.sin(an)[:, None]) * alt[:, None] * GR + GO
def orbit(s, lon, tilt, v, a=1.0, k=3.2):
    P = _orb(lon, tilt); n = int(np.clip(v, 0, 1) * (len(P) - 1)); cd = s.depth(GO); D = (P - s.c.loc[0]) @ s.c.R[0][2]; i = 0
    while i < n:
        back_ = D[i] > cd; j = i
        while j < n and (D[j] > cd) == back_: j += 1
        line3(s, P[max(i - 1, 0):j + 1], .010, k=k * (.45 if back_ else 1), a=a, d=cd + (.5 if back_ else -.5), blur=0); i = j
    return P[n]
@shot("S19b", REA - .10, T20)
def s19b(t, q):
    x = t - REA + .10; d = T20 - REA + .10; z = u(0, d + .2, x); s = stage([.9 - .9 * z, -3.1 - .55 * z, 1.95 - .22 * z], GO + [0, 0, .02 + .06 * z], 42, -6 + 6 * z, t, q, bg=(.0003, .0004, .0009)); sun = (-.45, -.75, .40); eglobe(s, 80, 14, sun); v = .03 + .97 * u(-.25, d * .96, x); p = orbit(s, 80, 14, v); dot3(s, p, .020, k=7, d=s.depth(p) - (.55 if s.depth(p) < s.depth(GO) else -.45)); g = s.where(80.23, 13.72); dot3(s, g, .010, SAFFRON, 4, d=s.depth(GO) - .4); pin(s, g, "SRIHARIKOTA", None, 34, -60, 210, t=x - .15, al="r"); head(s, "FIRST TRY", 410, 170, t - FST + .25, sub="India’s first private rocket in orbit", subs=.195, col=HOT, k=1.15) if t > FST - .25 else head(s, "ORBIT", 410, 170, t - ORB + .1); source(s, "Vikram-1, Skyroot Aerospace, 18 July 2026", sm(.1, .4, x)); A = s.render(); A = stars(s, A, .8); return A * (1 + 1.6 * math.exp(-x * 12))
SEA = [(72.8, 18.9), (66, 16.5), (57, 14), (50, 12.2), (44.5, 12.0), (42.8, 13.4), (39, 19.5), (35.2, 26.5), (32.6, 29.8), (32.4, 31.6), (27, 33.6), (18, 35.2), (11, 37.6), (3, 37.3), (-5.6, 35.95), (-9.6, 37.5), (-9.9, 43.2), (-5.6, 48.4), (0.2, 50.2), (3.2, 51.35)]
@functools.lru_cache(1)
def sea(n=160): P = np.array(SEA, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; return flow(np.linspace(0, d[-1], n), [(a, tuple(p)) for a, p in zip(d, P)])
NIN, BEG = W("N20", "nineteen"), W("N20", "began"); SGN = W("N20", "signed"); BIL = W("N20", "billion")
@shot("S20", T20, NIN - .10)
def s20(t, q):
    x = t - T20; d = NIN - .10 - T20; e = u(-.25, 1.75, x); lon = 80 - 42 * e; tl = 14 + 16 * e; z = u(0, d, x); s = stage([0, -3.65 + .55 * z, 1.73], GO + [0, 0, .08 + .02 * z], 42, 0, t, q, bg=(.0003, .0004, .0009)); eglobe(s, lon, tl, (-.35, -.80, .42)); orbit(s, lon, tl, 1.0, a=float(1 - sm(0, .5, x))) if x < .5 else None; cd = s.depth(GO); L = sea(); v = u(W("N20", "India") - .1, SGN + .05, t); m = max(int(v * 159), 2); P = np.array([(s.where(a, b) - GO) * 1.006 + GO for a, b in L[:m]]); D = (P - s.c.loc[0]) @ s.c.R[0][2]; ok = D < cd - .12
    if ok.sum() > 3: line3(s, P[ok], .0095, k=3.4, d=cd - .4)
    for i in range(9):                                                                           # ships run along the route in both directions
        f = ((i / 9 + (1 if i % 2 else -1) * (x * .11)) % 1.0)
        if f < v: a, b = L[int(f * 159)]; g = (s.where(a, b) - GO) * 1.008 + GO; (dot3(s, g, .0075, (1, .95, .88), 4.0, sm(SGN - .3, SGN, t), .6, d=cd - .45) if s.depth(g) < cd - .15 else None)
    g1, g2 = s.where(72.8, 18.9), s.where(4.35, 50.85); pin(s, g1, "INDIA", None, 46, 40, 150, t=t - W("N20", "India") + .1); pin(s, g2, "EUROPE", None, 46, -40, -150, t=t - W("N20", "Europe") + .1, al="r"); dot3(s, g1, .012, SAFFRON, 5, d=cd - .5); dot3(s, g2, .012, (.25, .45, 1.0), 5, d=cd - .5); n = 2e9 * float(u(W("N20", "two") - .1, W("N20", "people") + .25, t)) ** 1.5
    head(s, "TRADE DEAL", 400, 120, t - W("N20", "trade") + .1, a=1 - sm(W("N20", "two") - .25, W("N20", "two") - .05, t)) if t < W("N20", "two") else None
    if t > W("N20", "two") - .12: hud(s, lambda c: (text(c, ("≈ " if n > 1.999e9 else "") + f"{int(round(n / 1e6)) * 1000000:,}", 540, 400, 126, "A", 900, 102, -.02, "c", pt(WHITE, sm(W("N20", "two") - .12, W("N20", "two") + .05, t), 1.1)), text(c, "PEOPLE", 540, 458, 38, "I", 700, track=.18, al="c", paint=pt(HOT, sm(BIL, BIL + .2, t), 1.25))))
    source(s, "India–EU free trade agreement, signed 16 December 2026, Brussels", sm(.1, .4, x)); A = s.render(); return stars(s, A, .8)
def ypage(c, w, h, y, k=1.0, last=False):
    c.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), pt(shader=grad((0, -h / 2), (0, h / 2), [(0, (.74, .75, .78), 1, k), (1, (.50, .52, .57), 1, k)]))); c.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h * .17), pt(RED, 1, 1.15 * k)); text(c, "TALKS BEGIN" if y == 2007 else "SIGNED" if last else "TALKS", 0, -h * .385, h * .075, "A", 800, 108, .06, "c", pt(WHITE, 1, 1.1 * k)); text(c, str(y), 0, h * .13, h * .33, "A", 900, 100, -.03, "c", pt((.012, .014, .022), 1)); [c.drawCircle(a * w, -h * .47, w * .016, pt((.01, .01, .015))) for a in (-.3, 0, .3)]
    if last: text(c, "16 December", 0, h * .225, h * .070, "I", 700, al="c", paint=pt((.05, .06, .09), 1))
@functools.lru_cache(1)
def sign(n=150):
    """an abstract pen flourish (nobody's real signature)"""
    K_ = [(-.50, .02), (-.44, -.16), (-.36, -.18), (-.37, .06), (-.44, .10), (-.34, -.02), (-.24, -.08), (-.23, .03), (-.15, -.06), (-.12, .04), (-.05, -.07), (-.01, .03), (.06, -.20), (.10, -.14), (.05, .08), (.14, -.02), (.21, -.07), (.23, .03), (.32, -.05), (.52, -.12)]; return flow(np.linspace(0, 1, n), [(i / 19, p) for i, p in enumerate(K_)])
@shot("S20b", NIN - .10, T20b)
def s20b(t, q):
    x = t - NIN + .10; d = T20b - NIN + .10; z = u(0, d, x); s = stage([.42 - .5 * z, -2.9 + .25 * z, 1.72], [0, 0, 1.60], 42, 2 - 2.5 * z, t, q, focus=2.9, fstop=.5, bg=(.0008, .0010, .0018)); w, h = .84, 1.00; O = np.array([0, 0, 1.665]); r_, up = turn(0); DT = (BEG - .30 - NIN) / 19; top = O + [0, 0, h / 2]; R0 = AC.S.rot; s.on(O + [0, .02, 0], r_, up, lambda c: ypage(c, w, h, 2026, .78, True), mir=True); we = float(u(0, .34, x)); W1 = np.array([top + [-.55 + 1.1 * v, .03, .03] for v in np.linspace(0, 1, 50)]); line3(s, W1, .012, (.5, .6, .8), 1.2, halo=0, core=False, d=s.depth(O) + .1, a=sm(.30, .55, x))
    if x < .75: G_ = flow(np.linspace(0, 1, 50), [(v, p) for v, p in zip((0, .12, .35, .62, .80, 1), [(353, 800), (335, 890), (545, 985), (668, 1245), (780, 1190), (853, 1135)])]); P_ = np.array([s.c.place(p[0] * q, p[1] * q, 2.9, 0) for p in G_]); line3(s, P_ * (1 - we) + W1 * we, .013, k=3.2, a=1 - sm(.38, .70, x), d=s.depth(O) - .6)
    for i in range(18, -1, -1):                                                                    # nineteen years flip over the top
        y = x - .10 - i * DT; f = float(np.clip(y / .20, 0, 1)); a = 172 * f ** 1.25
        if f >= 1 or y < -2.2 * DT and i < 18: continue
        U_ = R0(np.array([1.0, 0, 0]), a) @ np.array([0, 0, 1.0]); C = top - U_ * h / 2 - np.array([0, .003 * (19 - i), 0]); s.on(C, r_, U_, lambda c, i=i, a=a: ypage(c, w, h, 2007 + i, .78 * (1 - .55 * math.sin(math.radians(a)))) if a < 90 else c.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), pt((.34, .35, .39), 1, .6)), bias=-.004 * (19 - i) - .02 * (f > 0), mir=False, blur=1.5 * f * q)
    sg = u(BEG - .32, T20b - .08, t); P = sign(); m = max(int(sg * 149), 0)
    if m > 2: pa = skia.Path(); pa.moveTo(*map(float, P[0])); [pa.lineTo(*map(float, p)) for p in P[1:m + 1]]; s.on(O + [0, -.01, -.405], r_, up, lambda c: (c.scale(.66, .66), c.drawPath(pa, pt(HOT, 1, 1.3, stroke=.022, cap=skia.Paint.kRound_Cap)), None), bias=-.15, mir=False)
    yr = 2007 + int(np.clip((x - .12) / DT + .5, 0, 19)); head(s, "19 YEARS", 395, 150, x + .05, col=HOT, k=1.15); source(s, "Talks opened in 2007. Signature: illustration", sm(.1, .4, x)); A = s.render(floor=.35, glow=[(0, 0, (.012, .010, .014), 1.5)]); return dust(s, A, 150, t=t, k=.6)
# ------------------------------------------------------------------ Goa
CHAT = [(0, "sys", "Group created 2011"), (.02, "Rohan", "Goa this year. Final."), (.04, "Aisha", "100% in"), (.07, "Dev", "dates??"), (.55, "Priya", "next month, pakka"), (1.05, "sys", "15 years later"), (1.45, "Rohan", "so… Goa?"), (1.95, "sys", "Seen by everyone")]
def chat(c, w, h, t, k=1.0):
    """a group chat, .98 wide; new messages push the old ones up under the head line"""
    cols = dict(Rohan=(1.0, .45, .30), Aisha=(.45, .80, 1.0), Dev=(.55, .95, .60), Priya=(1.0, .75, .30)); M = [(a, who, tx, .100 if who == "sys" else .122 if who == "Rohan" else .158) for a, who, tx in CHAT if t >= a]; ends = -h / 2 + .215 + sum(hh * min(1.0, float(s5(0, .22, t - a))) for a, _, _, hh in M); y = -h / 2 + .215 - max(0, ends - (h / 2 - .035))
    c.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), pt((.008, .012, .020), .96, k))
    for a, who, tx, hh in M:
        e = sp(t - a, 4.0, .6); e1 = min(e, 1)
        if who == "sys": ww = text_w(tx, .040, "I", 600) + .07; c.drawRRect(rrect(-ww / 2, y, ww, .066, .033), pt((.045, .060, .095), e1, k)); text(c, tx, 0, y + .047, .040, "I", 600, al="c", paint=pt((.72, .80, .95), e1, k)); y += hh; continue
        me = who == "Rohan"; ww = max(text_w(tx, .052, "I", 500), text_w(who, .036, "I", 700) if not me else 0) + .075; b = hh - .030; x0 = w / 2 - .05 - ww if me else -w / 2 + .05; ax = x0 + (ww if me else 0); c.save(); c.translate(ax, y + b); c.scale(.6 + .4 * e, .6 + .4 * e); c.translate(-ax, -(y + b)); c.drawRRect(rrect(x0, y, ww, b, .030), pt((.33, .016, .024) if me else (.040, .054, .086), e1, k))
        if not me: text(c, who, x0 + .036, y + .045, .036, "I", 700, paint=pt(cols[who], e1, 1.1 * k))
        text(c, tx, x0 + .036, y + b - .030, .052, "I", 500, paint=pt(WHITE, e1, 1.05 * k)); c.restore(); y += hh
    c.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, .165), pt((.020, .030, .050), 1, k)); c.drawCircle(-w / 2 + .09, -h / 2 + .083, .052, pt(SAFFRON, 1, .9 * k)); text(c, "G", -w / 2 + .09, -h / 2 + .108, .070, "A", 900, al="c", paint=pt((.05, .02, 0), 1)); text(c, "GOA TRIP", -w / 2 + .17, -h / 2 + .078, .058, "A", 800, 104, paint=pt(WHITE, 1, 1.05 * k)); text(c, "11 members, 0 trips", -w / 2 + .17, -h / 2 + .130, .038, "I", 500, paint=pt((.58, .68, .86), 1, k))
@shot("S20c", T20b, T21)
def s20c(t, q):
    loc, lk, le = AC.CAMS["S20"](t); g = W("N20", "group"); s = stage(loc, lk, le, 0, t, q, focus=2.8, fstop=.6, bg=(.0008, .0010, .0018)); e = sp(t - g + .55, 2.6, .62); shot_panel(s, (-1.7, 4.4, 2.1), 2.2, 2.9, clip("city_dusk", t - T20b), -14, 0, gain=.55, blur=6 * q)
    if t > g - .55:                                                                              # out of his hand, then right in front of the viewer
        f = float(flow(t, [(g - .02, 0.0), (g + .42, 1.0)])) if t > g - .02 else 0.0; f = min(max(f, 0), 1); d1 = 1.42; A0 = np.array([.262, -.05, 1.62]); A1 = s.c.place(540 * q, 1108 * q, d1, 0); pm = s.px(d1) / q; w1, h1 = 930 / pm, 560 / pm; w_, h_ = .60 * (1 - f) + w1 * f, .80 * (1 - f) + h1 * f
        glass(s, A0 * (1 - f) + A1 * f + np.array([0, 0, .10 * math.sin(math.pi * f)]), w_, h_ * min(e, 1) + 1e-3, -8 * (1 - f), 0, lambda c, w, h: (c.scale(w / .98, w / .98), chat(c, .98, h * .98 / w, t - g + .25, 1.25)), .035 * w_ / .60, min(1.0, e), 1.2, bias=.2 * (1 - f), blur=0)
    nx(s, "S20", t, T20b, 2.75); A = s.render(floor=.4, glow=[(0, 0, (.022, .012, .004), 1.5)]); return dust(s, A, 150, t=t, k=.6) * (1 - .97 * sm(T21 - .20, T21 - .04, t))
