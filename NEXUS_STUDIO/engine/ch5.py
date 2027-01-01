"""THE STORIES WE ALMOST FORGOT: quiet. A marathon, a pill, a spacecraft, and the second that timekeepers abolished."""
from film import *; from stage import _splat; import acts as AC; from ch2 import stars, RAW; import ch0 as C0
T21, T22, T23, T24, T25, T25b, T26 = AC.T21, AC.T22, AC.T23, AC.T24, AC.T25, AC.T25b, AC.T26
STEELB = (.42, .55, .82)
def ecg(x):
    """one heartbeat, x in beats (0..1)"""
    g = lambda c, w, a: a * np.exp(-((x - c) / w) ** 2); return g(.20, .030, .12) - g(.285, .012, .14) + g(.315, .013, 1.0) - g(.350, .014, .24) + g(.52, .050, .20)
def heart(s, t, y=2.5, z=1.42, amp=.50, w=7.0, rate=.95, a=1.0, k=2.6, sweep=1.5):
    """the red line, slow as a pulse: the beat runs along it"""
    X = np.linspace(-w / 2, w / 2, 700); ph = ((t * sweep - X) / (sweep / rate)) % 1.0; P = np.c_[X, np.full(700, y), z + amp * ecg(ph)]; d = s.depth((0, y, z)); line3(s, P, .010, k=k, a=a, d=d); b = math.exp(-(((t * rate) % 1.0) - .32) ** 2 / .004); return b
# ------------------------------------------------------------------ he sits down; the year gets quiet
@shot("S21", T21, T22)
def s21(t, q):
    loc, lk, le = AC.CAMS["S21"](t); x = t - T21; s = stage(loc, lk, le, 0, t, q, focus=3.2, fstop=.55, bg=(.0008, .0011, .0022))
    for i, (px_, py_, pz, yaw, cl) in enumerate(((-.95, 3.4, 1.75, -12, "scope"), (1.15, 3.9, 1.95, 8, "a2_trail"), (2.9, 3.2, 1.6, 24, "ghat"))): shot_panel(s, (px_, py_, pz), 1.05, 1.60, clip(cl, x * .5 + i), yaw, 0, sat=.35, gain=.34 * (1 - .75 * sm(.2, 2.2, x)), tint=(.8, .92, 1.15), lit=.45, blur=5 * q)
    b = heart(s, t, 2.3, 1.28, .46, a=sm(.1, .9, x)); nx(s, "S21", t, T21, 3.15); A = s.render(floor=.5, glow=[(.2, -.1, (.012 + .010 * b, .006, .012), 1.5)]); return dust(s, A, 320, t=t * .45, col=(.55, .68, 1), k=1.1)
# ------------------------------------------------------------------ under two hours
UND = W("N22", "under"); HRS = W("N22", "hours")
@shot("S22", T22, T23)
def s22(t, q):
    x = t - T22; d = T23 - T22; br = UND + .30; y = t - br; s = stage([0, -3.0, 1.35], [0, 0, 1.35], 42, 0, t, q, focus=3.0, fstop=.25, bg=(.001, .001, .002)); im = clip("runlow", 1.0 + x * 1.28, loop=False); zoom = 1.62 + .10 * x / d; h = 2.3 * zoom * 1.9; backdrop(s, im, (.02, 3.0, 1.35 + .255 * h), h * .5625, h=h, sat=.55, gain=.62, tint=(.86, .95, 1.14), blur=0)
    hud(s, lambda c: (c.drawRect(skia.Rect.MakeXYWH(0, 0, 1080, 800), pt(shader=grad((0, 0), (0, 800), [(0, (.003, .005, .010), .97, 1), (.62, (.003, .005, .010), .90, 1), (1, (.003, .005, .010), 0, 1)]))), c.drawRect(skia.Rect.MakeXYWH(0, 1380, 1080, 540), pt(shader=grad((0, 1380), (0, 1920), [(0, (.003, .005, .010), 0, 1), (.22, (.003, .005, .010), .72, 1), (.38, (.001, .001, .002), 1, 1), (1, (.001, .001, .002), 1, 1)])))))
    X = np.linspace(0, 1, 60)                                                                    # the red line is the finish tape
    if y < 0: P = np.c_[-1.2 + 2.4 * X, 0 * X - .2, 1.02 + .016 * np.sin(X * 9 - t * 7) * np.sin(np.pi * X) + .05 * sm(-.18, 0, y) * 0]; P[:, 1] += -.10 * sm(-.15, 0, y) * np.exp(-((X - .5) / .16) ** 2); line3(s, P, .020, k=2.8)
    else:
        e = 1 - math.exp(-y * 3.2)
        for sd in (-1, 1): v = X; P = np.c_[sd * (1.25 - 1.25 * v * (1 - .30 * e)), -.3 - 1.0 * e * v ** 2 * .9, 1.02 + .30 * e * v * np.sin(v * 7 - y * 9 + sd) * 1.0 + .22 * e * v - .42 * y * y * v ** 2]; line3(s, P, .020, k=2.8, a=1 - sm(1.0, 1.7, y))
    sec = 7000 + 170 * float(u(-.25, UND + .30 - T22, x)); tx = f"{int(sec // 3600)}:{int(sec % 3600 // 60):02d}:{int(sec % 60):02d}"; hit = math.exp(-max(y, 0) * 5) * (y > 0); hud(s, lambda c: (text(c, tx, 540, 500, 214, "A", 900, 100, -.02, "c", pt(HOT if y > 0 else WHITE, sm(0, .25, x), 1.15 + 1.2 * hit)), text(c, "FIRST OFFICIAL MARATHON UNDER TWO HOURS", 540, 566, 34, "I", 700, track=.04, al="c", paint=pt((.80, .87, .97), sm(0, .25, y), 1)))); source(s, "Sabastian Sawe, London, 26 April 2026. Runner shown: stock footage (Mixkit)", sm(.1, .5, x)); A = s.render(); return A * (1 + .55 * hit)
# ------------------------------------------------------------------ months of life, each one a light
PILL, DBL, SUR = W("N23", "pill"), W("N23", "nearly"), W("N23", "survival")
def capsule(c, x, y, w, h, c1, c2, k, a=1.0, ang=0.0):
    """a small glowing capsule, w x h, two halves"""
    c.save(); c.translate(x, y); c.rotate(ang); r = w / 2
    for top, col in ((1, c1), (0, c2)):
        c.save(); c.clipRect(skia.Rect.MakeXYWH(-w, -h if top else 0, 2 * w, h)); c.drawRRect(rrect(-r, -h / 2, w, h, r), pt(a=a, shader=grad((-r, 0), (r, 0), [(0, tuple(v * .45 for v in col), 1, k), (.30, tuple(min(v * 1.2 + .10, 1) for v in col), 1, k), (.55, col, 1, k * .85), (1, tuple(v * .28 for v in col), 1, k)]))); c.restore()
    c.drawRect(skia.Rect.MakeXYWH(-r, -h * .012, w, h * .024), pt((0, 0, 0), .35 * a)); c.restore()
@shot("S23", T23, T24)
def s23(t, q):
    x = t - T23; d = T24 - T23; z = u(0, d, x); op = u(DBL - .15, DBL + .45, t); s = stage([-.10 + .16 * z, -3.1 + .22 * z, 1.58], [0, 0, 1.56], 42, 0, t, q, focus=3.0, fstop=.5, bg=(.0008, .0011, .0022)); backdrop(s, clip("scope", 1 + x * .6), (.2, 9, 1.9), 17, sat=.35, gain=.13 * (1 - .5 * op), tint=(.7, .88, 1.15), blur=15 * q); r_, up = turn(0)
    if op < .99: ang = 24 + 16 * x; s.on([0, 0, 1.60], r_, up, lambda c: (c.scale(1 - .55 * op, 1 - .55 * op), capsule(c, 0, -.16 * op, .30, .80, (.88, .020, .032), (.80, .82, .88), 1.05, 1 - sm(.5, .95, op), ang)))
    n1, n2 = 6.7, 13.2; st = .0905; X0 = -6.5 * st
    def row(z0, n, c1, c2, t0, dt, name, val, hi):
        g = sm(t0 - .30, t0 + .05, t)
        def go(c):
            text(c, name, X0 - .030, -.145, .060, "I", 600, paint=pt((.72, .80, .94), g, 1)); text(c, val, X0 - .034, .245 if hi else .215, .165 if hi else .115, "A", 900, 102, -.01, paint=pt(HOT if hi else (.72, .80, .94), sm(t0 + n * dt - .25, t0 + n * dt + .15, t), 1.2 if hi else .9))
            for i in range(14 if hi else 7):
                f = min(max(n - i, 0), 1); e = float(np.clip((t - t0 - i * dt) / .16, 0, 1)); x0 = X0 + i * st
                if f <= 0: continue
                c.drawRRect(rrect(x0 - .030, -.095, .060, .19, .030), pt((.30, .38, .54), .55 * g, .5, stroke=.004))
                if e > 0:
                    c.save(); c.clipRect(skia.Rect.MakeXYWH(x0 - .05, .095 - .19 * f, .1, .19 * f + .01)); capsule(c, x0, 0, .060, .19, c1, c2, (.95 + 1.4 * math.exp(-max(t - t0 - i * dt, 0) * 5)) * (1.1 if hi else .62), e); c.restore()
        s.on([0, 0, z0], r_, up, go)
    if op > .2: row(1.90, n1, (.45, .55, .74), (.62, .70, .86), DBL + .20, .060, "Chemotherapy", "6.7 months", False); row(1.36, n2, (.95, .030, .040), (.95, .93, .92), DBL + .62, .105, "The new pill: daraxonrasib", "13.2 months", True)
    hud(s, lambda c: text(c, "MEDIAN SURVIVAL", 540, 420, 62, "A", 800, 106, .02, "c", pt(WHITE, op, 1.0))); hud(s, lambda c: text(c, "advanced pancreatic cancer, previously treated", 540, 474, 34, "I", 500, al="c", paint=pt((.66, .75, .90), op, 1))); source(s, "Phase 3 trial; approved by the US FDA on 26 August 2026", sm(DBL, DBL + .4, t)); A = s.render(floor=.5, glow=[(0, 0, (.016, .008, .014), 1.6)]); return dust(s, A, 260, t=t * .5, k=.9)
# ------------------------------------------------------------------ Voyager
WENT, LIT_, NEED, REACH = W("N24", "went"), W("N24", "light"), W("N24", "needs"), W("N24", "reach")
@functools.lru_cache(1)
def _sky1977(): a = cv2.imread(RAW + "nasa_PIA21747.jpg")[20:200, 200:1600, ::-1].reshape(-1, 3).mean(0) / 255; l = look.lin(a.astype(np.float32)); g = l.mean(); return tuple(float(v) for v in (g + (l - g) * .78) * .95 * np.array([1.03, .97, .92]))
@shot("S24a", T24, WENT - .08)
def s24a(t, q):
    """the real launch, 5 September 1977"""
    x = t - T24; d = WENT - .08 - T24; z = x / d; s = stage([0, 0, 0], [0, 1, 0], 50, 0, t, q); im = still("nasa_PIA21747", 2304); h = 7.2 * (1.06 + .07 * z); sk = _sky1977(); s.add(50, lambda c: c.drawRect(skia.Rect.MakeWH(s.W, s.H), pt(shader=grad((0, 0), (0, s.H * .5), [(0, tuple(v * .42 for v in sk), 1, 1), (1, sk, 1, 1)]))), mir=False); backdrop(s, im, (-.10, 10, -1.95 - .12 * z), h * im.width() / im.height(), h=h, sat=.78, gain=.95, tint=(1.03, .97, .92), soft=.12); hud(s, lambda c: c.drawRect(skia.Rect.MakeXYWH(0, 0, 1080, 640), pt(shader=grad((0, 0), (0, 640), [(0, (.006, .006, .012), .80, 1), (.6, (.006, .006, .012), .45, 1), (1, (.006, .006, .012), 0, 1)])))); hud(s, lambda c: c.drawRect(skia.Rect.MakeXYWH(0, 1300, 1080, 620), pt(shader=grad((0, 1300), (0, 1920), [(0, (.006, .006, .012), 0, 1), (.5, (.006, .006, .012), .62, 1), (1, (.006, .006, .012), .85, 1)])))); y = W("N24", "1977"); head(s, "1977", 440, 250, t - y + .10, sub="Voyager 1 leaves Earth, 5 September", subs=.155); source(s, "Photo: NASA/JPL-Caltech", sm(.1, .4, x)); A = s.render(); r = np.random.default_rng(int(t * 24)); return A * (1 + .025 * r.normal()) * (1 + .6 * math.exp(-x * 9))
@shot("S24b", WENT - .08, LIT_ - .30)
def s24b(t, q):
    """the Pale Blue Dot: Earth seen by Voyager 1 itself; the picture moves away from the dot"""
    x = t - WENT + .08; d = LIT_ - .30 - WENT + .08; z = float(u(-.10, d * .92, x)); s = stage([0, 0, 0], [0, 1, 0], 50, 0, t, q, bg=(.002, .003, .006)); im = still("nasa_PIA23645", 4600); sc = math.exp(math.log(15.5) * (1 - z) + math.log(8.5) * z); fx, fy = .5955, .5195; w = sc * 1.0; cx, cz = -(fx - .5) * w * (1 - .55 * z), (fy - .5) * w * (1 - .55 * z); backdrop(s, im, (cx, 10, cz + .26), w, sat=1.1, gain=1.25, h=w * im.height() / im.width()); p = np.array([cx + (fx - .5) * w, 9.99, cz + .26 - (fy - .5) * w]); rr = .55 - .28 * z; r_, up = s.face_cam(); s.on(p, r_, up, lambda c: c.drawCircle(0, 0, rr, pt(HOT, sm(.1, .4, x), 1.8, stroke=.022)), mir=False); pin(s, p, "EARTH", "seen by Voyager 1, in 1990", 62, 120, -150, t=x - .18); source(s, "Real photo: Pale Blue Dot, NASA/JPL-Caltech", sm(.1, .3, x)); return s.render()
@functools.lru_cache(1)
def dish(n=49, m=13):
    r, a = np.meshgrid(np.linspace(.02, 1, m), np.linspace(0, 2 * np.pi, n), indexing="ij"); V_ = np.stack([r * np.cos(a), .30 * (r ** 2 - 1) * -1 * -1, r * np.sin(a)], -1).reshape(-1, 3); g = np.stack([-.60 * r * np.cos(a), np.ones_like(r), -.60 * r * np.sin(a)], -1).reshape(-1, 3); return V_, grid(n, m), nrm(g)
@functools.lru_cache(1)
def drum(n=21): a = np.linspace(0, 2 * np.pi, n); z = np.array([0, 0, 1, 1.0]); r = np.array([0, 1, 1, 0.0]); V_ = np.stack([np.outer(r, np.cos(a)), np.repeat(z[:, None], n, 1), np.outer(r, np.sin(a))], -1).reshape(-1, 3); N = np.stack([np.outer([0, 1, 1, 0], np.cos(a)), np.repeat(np.array([-1, -.01, .01, 1.0])[:, None], n, 1), np.outer([0, 1, 1, 0], np.sin(a))], -1).reshape(-1, 3); return V_, grid(n, 4), nrm(N)
def voyager(s, O, R3, k=.34, key=(-.5, -.8, .35), gain=1.0):
    """own simple 3D model of Voyager 1: dish 3.7 m, ten-sided body, booms (dish points along -y of its frame)"""
    O = np.asarray(O, float); k1 = nrm(np.array(key, float)); S_ = k / 1.85
    def solid(V_, F, N, sc, off, alb, spec=.2):
        W0 = (V_ * sc + off) * S_ @ R3.T + O; A_ = np.c_[(N / sc) @ R3.T, V_]
        def shade(at, zb, m, ray): n = nrm(at[..., :3]); D = ray(); n = np.where(((n * D).sum(-1) > 0)[..., None], -n, n); nl = np.clip((n * k1).sum(-1), 0, 1)[..., None]; h = nrm(k1 - D); sp_ = np.clip((n * h).sum(-1), 0, 1)[..., None] ** 24 * spec; rim = (1 - np.clip(-(n * D).sum(-1), 0, 1))[..., None] ** 2.5; rad = np.hypot(at[..., 3:4], at[..., 5:6]); ring_ = 1 - .30 * (np.abs(((rad * 6) % 1) - .5) > .46); return ((np.array(alb) * ring_ * (.035 + 1.5 * nl) + sp_ + rim * np.array([.30, .45, .95]) * .30) * gain).astype(np.float32)
        r = draw(s, W0, F, A_, shade); s.layer(s.depth(W0.mean(0)), arr_img(r[0]), r[1], r[2]) if r else None
    def boom(a, b, w=.05, col=(.30, .36, .46), kk=.9): P = np.array([np.array(a, float) * (1 - v) + np.array(b, float) * v for v in np.linspace(0, 1, 12)]) * S_ @ R3.T + O; line3(s, P, w * S_, col, kk * gain, halo=0, core=False, d=s.depth(P.mean(0)))
    boom((0, .9, 0), (-3.1, 1.3, -.3), .10); boom((0, .9, 0), (8.5, 1.5, .8), .045); boom((0, .9, 0), (2.6, 1.3, -.4), .10); boom((.2, 1, 0), (-5.6, 1.2, 4.2), .02); boom((-.2, 1, 0), (5.2, 1.2, 4.6), .02)
    for a, b, c_ in ((-2.2, 1.18, -.20), (-2.75, 1.25, -.26), (-3.3, 1.32, -.32)): V_, F, N = drum(); solid(V_[:, [1, 0, 2]] - [.5, 0, 0], F, N[:, [1, 0, 2]], np.array([.42, .20, .20]), np.array([a, b, c_]), (.20, .21, .24))
    V_, F, N = drum(); solid(V_, F, N, np.array([.90, .48, .90]), np.array([0, .55, 0]), (.16, .15, .15), .3); solid(V_ - [0, .5, 0], F, N, np.array([.30, .5, .30]), np.array([2.7, 1.3, -.45]), (.35, .33, .30)); solid(V_, F, N, np.array([.26, .55, .26]), np.array([0, -.95, 0]), (.62, .62, .64)); V_, F, N = dish(); solid(V_, F, N, np.array([1.85, 1.85, 1.85]), np.array([0, .42, 0]), (.74, .75, .78), .15)
VD = 46.0
@shot("S24c", LIT_ - .30, T25)
def s24c(t, q):
    """a pulse of light leaves the Earth; the camera rides along; after 24 hours it reaches the spacecraft"""
    x = t - LIT_ + .30; ta, tb = .35, REACH + .10 - LIT_ + .30; f = float(u(ta - .15, tb, x)); hrs = 24 * f; O = np.array([0, VD, 2.6]); E0 = np.array([0, 0, 1.3]); pos = E0 + (O + [0, -.45, 0] - E0) * f; side = u(tb - .9, tb + .5, x); g = u(0, .9, x); loc = pos + np.array([.55 - 1.05 * side, -2.9 + .12 * side, .30 - .50 * side]); lk = pos + np.array([0, 1.6 - 1.0 * side, .12 + .10 * side]); s = stage(loc, lk, 42, 5 - 8 * f, t, q, focus=2.9, fstop=.12, bg=(.0003, .0004, .0009))
    if f < .5: world(s, E0 + [-.42, -.35, -.25], 1.15, 1.0, 1.0, spin=-78, tilt=18, real=1.0, sun=(-.6, -.65, .4), a=1.0)
    P = np.array([E0 + (pos - E0) * v for v in np.linspace(0, 1, 90) ** .5]); line3(s, P, .0085, k=3.0); dot3(s, pos, .020, k=7 + 6 * math.exp(-abs(x - tb) * 6)); 
    if f < .97: Q = np.array([pos + (O - pos) * v for v in np.linspace(.0, 1, 60)]); line3(s, Q, .0035, (.45, .58, .85), .8, .6, halo=0, core=False)
    for i in range(1, 24):                                                                       # one mark for every hour of the way
        p = E0 + (O - E0) * (i / 24); dz = s.depth(p)
        if .5 < dz < 26: s.on(p, *s.face_cam(), lambda c, i=i, dz=dz: (c.drawCircle(0, 0, .085, pt((.50, .64, .95) if i / 24 > f else HOT, .8 * min(1, dz / 2), .8 if i / 24 > f else 1.6, stroke=.007))), mir=False)
    R3 = AC.S.rot(np.array([0, 0, 1.0]), 16) @ AC.S.rot(np.array([1.0, 0, 0]), 14) @ AC.S.rot(np.array([0, 1.0, 0]), 10 + 2 * x)
    if s.depth(O) < 34: voyager(s, O, R3, .42, gain=.50 + .35 * math.exp(-max(x - tb, 0) * 2.2) * (x > tb)); pin(s, O + [-.30, 0, -.20], "VOYAGER 1", None, 48, -30, 260, t=x - tb + .45, al="r")
    done = sm(tb - .05, tb + .2, x); txt = f"{int(hrs):02d}:{int(hrs * 60 % 60):02d}"; hud(s, lambda c: (text(c, txt, 540, 470, 210, "A", 900, 102, -.02, "c", pt(HOT if done > .5 else WHITE, sm(.05, .3, x), 1.15)), text(c, "HOURS AT THE SPEED OF LIGHT", 540, 536, 34, "I", 700, track=.12, al="c", paint=pt((.66, .76, .92), sm(.2, .5, x) * (1 - min(1, done * 2)), 1)), text(c, "ONE LIGHT-DAY: 25.9 BILLION KM", 540, 536, 36, "I", 700, track=.06, al="c", paint=pt(WHITE, max(0, done * 2 - 1), 1.05)))); source(s, "18 November 2026 (NASA/JPL). Spacecraft: own 3D model", sm(.1, .4, x)); A = s.render(); A = stars(s, A, 1.1); return dust(s, A, 420, t=0, box=(3.2, 7, 3.2), col=(.7, .8, 1), k=1.0, size=.0016)
# ------------------------------------------------------------------ 23:59:60
TIM, VOT, ABO, LSE, NOM = W("N25", "world's"), W("N25", "voted"), W("N25", "abolish"), W("N25", "second"), W("N25", "No")
LEAPS = [1972, 1972.5, 1973, 1974, 1975, 1976, 1977, 1978, 1979, 1981, 1982, 1983, 1985, 1987, 1989, 1990, 1992, 1993, 1994, 1995, 1997, 1998, 2005, 2008, 2012, 2015, 2016]
@shot("S25a", T25, T25b)
def s25a(t, q):
    x = t - T25; d = T25b - T25; z = u(0, d, x); k60 = TIM + .05; on60 = t >= k60; cut = ABO + .05; fall = max(t - cut - .30, 0); s = stage([.50 - .62 * z, -3.35 + .30 * z, 1.62], [0, 0, 1.58], 42, 2 - 2.5 * z, t, q, focus=3.2, fstop=.5, bg=(.0008, .0010, .0020)); sz = .345; a_ = expo(0, .7, x + .1); lz = 1.62
    new = t >= ABO + 1.0
    for gx, tx in ((-.455, "00" if new else "23"), (-.228, ":"), (0, "00" if new else "59"), (.228, ":")): extrude(s, tx, (gx, 0, lz), sz, deep=.06, col=(.80, .87, 1.0), k=1.0 * a_, wdth=100, side=(.10, .13, .20))
    ps = math.exp(-max(t - k60, 0) * 5) if on60 else math.exp(-((x - .2) % 1) * 5) * .5; nw = new
    if not on60: extrude(s, "59", (.455, 0, lz), sz, deep=.06, col=(.80, .87, 1.0), k=1.0 * a_ + .5 * ps, wdth=100, side=(.10, .13, .20))
    elif fall < 1.2:                                                                              # the sixtieth second is cut in two and falls out of the clock
        half = [(1, 1), (-1, -1)] if fall > 0 else [(0, 0)]; r_, up = turn(0)
        for top, sg in half:
            yaw = 20 * fall * sg; O = np.array([.455 + .22 * sg * fall, -.9 * fall * (1 if top > 0 else .6), lz + .25 * sg * fall - 2.3 * fall ** 2]); rr, uu = turn(yaw * 2, 60 * fall * sg); rr = rr * math.cos(.5 * fall * sg) + uu * math.sin(.5 * fall * sg); uu = nrm(np.cross(np.cross(rr, uu), rr))
            def go(c, top=top): c.save(); top and c.clipRect(skia.Rect.MakeXYWH(-1, -1 if top > 0 else .002, 2, .998)); text(c, "60", 0, sz * .36, sz, "A", 900, 100, -.02, "c", pt(HOT, 1, 1.25 + 1.6 * ps)); c.restore()
            [s.on(O + np.cross(rr, uu) * -.012 * i, rr, uu, (lambda c, top=top: (c.save(), c.clipRect(skia.Rect.MakeXYWH(-1, -1 if top > 0 else .002, 2, .998)) if top else None, text(c, "60", 0, sz * .36, sz, "A", 900, 100, -.02, "c", pt((.20, .012, .018), 1, .8)), c.restore())), mir=False, bias=.004 * i) for i in range(4, 0, -1)]; s.on(O, rr, uu, go, bias=-.02)
    if nw: e = sp(t - cut - .95, 3.2, .6); extrude(s, "00", (.455, 0, lz), sz * (.6 + .4 * e), deep=.06, col=(.80, .87, 1.0), k=1.0, wdth=100, side=(.10, .13, .20))
    if t > cut - .22: e = float(u(cut - .22, cut + .10, t)); line3(s, [[.455 - .36 + .72 * e * v, -.05, lz + .012] for v in np.linspace(0, 1, 20)], .011, k=3.0, a=1 - sm(cut + .5, cut + .9, t), d=s.depth((.455, -.3, lz)))
    lb = sm(k60 + .1, k60 + .4, t) * (1 - sm(cut, cut + .3, t)); hud(s, lambda c: (text(c, "THE LEAP SECOND", 540, 550, 84, "A", 900, 106, al="c", paint=pt(HOT, lb, 1.2)), [text(c, l_, 540, 612 + 44 * i, 34, "I", 500, al="c", paint=pt((.70, .79, .93), lb, 1)) for i, l_ in enumerate(("an extra second, added now and then", "to keep clocks in step with the Earth"))])) if lb > .01 else None
    if t > NOM - .25:                                                                             # all 27 that ever existed
        g = t - NOM + .25; X = lambda y_: 110 + (y_ - 1971) / 57 * 860; hud(s, lambda c: (text(c, "27 IN 54 YEARS. THEN NONE.", 540, 500, 62, "A", 900, 104, al="c", paint=pt(WHITE, sm(0, .3, g), 1.05)), c.drawRect(skia.Rect.MakeXYWH(110, 620, 860 * sm(0, .6, g), 3), pt((.34, .42, .58), 1, 1)), [(c.drawRect(skia.Rect.MakeXYWH(X(v) - 2.5, 560, 5, 60), pt(HOT, sm(.012 * i, .012 * i + .12, g), 1.5))) for i, v in enumerate(LEAPS)], text(c, "1972", X(1972), 664, 30, "I", 600, al="c", paint=pt((.66, .76, .92), sm(.1, .3, g))), text(c, "2016", X(2016), 664, 30, "I", 600, al="c", paint=pt((.66, .76, .92), sm(.3, .5, g))), text(c, "2027", X(2026.6), 664, 30, "I", 600, al="c", paint=pt(WHITE, sm(.5, .7, g)))))
    source(s, "General Conference on Weights and Measures, 15 October 2026", sm(.1, .4, x)); A = s.render(floor=.55, glow=[(.3 if on60 else 0, 0, (.020, .004, .007) if on60 else (.008, .011, .020), 1.5)]); return dust(s, A, 200, t=t, k=.7)
# ------------------------------------------------------------------ he still holds it
@shot("S25b", T25b, T26)
def s25b(t, q): loc, lk, le = AC.CAMS["S25"](t); s = C0.frozen(t, q, loc, lk, le, fstop=1.3); nx(s, "S25", t, T25b, 2.4); return s.render(floor=.35, glow=[(0, 0, (.04, .006, .004), 1.4)])
