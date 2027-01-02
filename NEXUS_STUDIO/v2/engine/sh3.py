"""Shots of the Moon flight, of the proof, of the computer room and of the internet."""
from gfx2 import *; import gfx2 as _G; globals().update({k: v for k, v in vars(_G).items() if not k.startswith("__")})
borrow("ch2", "moon_map", "moon", "lunar", "earthset", "stars", into=globals()); ME, EE = np.array([0, 0, 1.55]), np.array([-.55, 13.0, 4.3])
# ------------------------------------------------------------------ the real lift-off; the name stands in the sky behind the rocket
FLEW = W("N09a", "flew") - .06; APR = W("N09a", "April")
@functools.lru_cache(4)
def _sky(h, w): return np.meshgrid(np.linspace(-1, 1, w), np.linspace(-1, 1, h))
def launch(t, q, x):
    """NASA's film of the lift-off: the sky is continued upwards, the name is painted between sky and rocket"""
    W_, H_2 = int(round(1080 * q)), int(round(1920 * q)); k = 1.36 + .09 * x; w = int(1920 * k * q); a = lf("a2_rise", 11.2 + 2.1 * x, min(w, 1920)); a = cv2.resize(a, (w, int(1080 * k * q)), interpolation=cv2.INTER_CUBIC) if a.shape[1] != w else a; h = a.shape[0]; cx = int(w * (.512 - .0035 * x * 2.1)); x0 = int(np.clip(cx - W_ / 2, 0, w - W_)); a = np.maximum(a[:, x0:x0 + W_], 0); top = H_2 - h; A = np.zeros((H_2, W_, 3), np.float32); A[max(top, 0):] = a[max(-top, 0):]
    if top > 0: ed = cv2.GaussianBlur(a[:max(h // 30, 2)].mean(0, keepdims=True), (0, 0), 30 * q); v = np.linspace(.52, 1, top)[:, None, None] ** 1.0; A[:top] = ed * v; f = int(40 * q); z = np.linspace(0, 1, f)[:, None, None]; A[top:top + f] = A[top:top + f] * z + ed * (1 - z)
    bg = cv2.GaussianBlur(np.median(A[:, ::max(W_ // 24, 1)], 1, keepdims=True), (0, 0), 1)[:, :1] * np.ones((1, W_, 1), np.float32); df = np.abs(A - bg).sum(-1); m = np.clip((df / (bg.sum(-1) + .02) - .55) / .5, 0, 1); ho = int(H_2 * .80); m[ho:] = 1; gl = np.maximum(A - bg, 0)
    S_ = skia.Surface.MakeRaster(skia.ImageInfo.Make(W_, H_2, ST_F16, PRE, LIN)); c = S_.getCanvas(); c.clear(0); c.scale(q, q); e = x - .04; d = .55
    for i, (tx, y, sz, wd) in enumerate((("ARTEMIS", 640, 232, 100), ("II", 930, 300, 110))):
        g, W2 = glyphs(tx, "A", 900, wd, -.01); W2 *= sz / 100
        for j, (pa, gx, gw) in enumerate(g): u_ = float(expo(.03 * j + .12 * i, .03 * j + .12 * i + d, e)); c.save(); c.translate(540 - W2 / 2 + gx * sz / 100, y + (1 - u_) * 260); c.scale(sz / 100, sz / 100); c.drawPath(pa, pt(WHITE, u_, 1.15)); c.restore()
    T = np.asarray(S_.makeImageSnapshot().toarray(colorType=skia.ColorType.kRGBA_F16_ColorType), np.float32); al = T[..., 3:4] * (1 - m[..., None]); A = A * (1 - al) + (T[..., :3] * (1 - m[..., None])) + gl * al * .9; A = A * np.float32([1.22, 1.20, 1.26]); s = Stage(V(0, 0, 0), V(0, 1, 0), 50, 0, W_, H_2, t); s.layer(40, arr_img(A), 0, 0, W_, H_2)
    hud(s, lambda c: (text(c, "LIFT-OFF, 1 APRIL 2026", 540, 1002 + 40 * 0, 40, "I", 700, track=.12, al="c", paint=pt(WHITE, float(ss(.30, .55, x)))))); src(s, "Footage: NASA", t, T0["S09"] + .15, FLEW - .1); return s.render()
from stage import F16 as ST_F16
def orbitcam(v):
    """the camera follows the capsule around the far side of the Moon; v = 0..1"""
    K1 = [(0, (2.25, 2.1, 2.05)), (.35, (1.55, -1.9, 1.95)), (.70, (-.9, -2.9, 1.85)), (1, (-2.5, -2.2, 2.05))]; K2 = [(0, (.9, -.6, 1.6)), (.35, (.25, -.25, 1.6)), (.7, (-.15, .3, 1.75)), (1, (-.35, 1.6, 2.1))]; return flow(v, K1)[0], flow(v, K2)[0], 24 + 6 * v, 16 - 22 * v
@shot2("S09", T0["S09"], T1["S09"])
def _(S, t, q):
    x = t - T0["S09"]
    if t < FLEW: A = launch(t, q, x); d = float(np.clip((t - FLEW + .20) / .20, 0, 1)) ** 2; return zoomblur(A, .5 * d, .5, .56, 9, 1 + 1.1 * d) * (1 + 3.0 * d + 2.5 * math.exp(-x * 13))
    v = (t - FLEW) / (T1["S09"] - FLEW); loc, lk, le, ro = orbitcam(.06 + .94 * v ** .85); s = stage(loc, lk, le, ro, t, q, focus=3.0, fstop=.30, bg=(.0003, .0004, .0008)); moon(s, ME, 1.0, 190 + 20 * v, sun=(.80, -.30, .26), gain=.62); L = lunar(); n = int((.34 + .29 * v) * 399); line3(s, L[max(0, n - 240):n + 1], .010, k=3.4); dot3(s, L[n], .022, k=8, d=s.depth(L[n]) - .05); planet(s, EE + V(1.6, 0, .9), .85, 100, 10, sun=(.62, -.42, .30), atm=1); mid = L[max(n - 60, 0)]; A = s.render(); A = stars(s, A, 1.0); sp_ = math.exp(-(t - FLEW) * 9); return zoomblur(A, .35 * sp_, .5, .5, 9, 1 + .3 * sp_) * (1 + 5 * sp_)
# ------------------------------------------------------------------ the crew's own photograph, and the distance as a line that one can follow
FAR = W("N09a", "farther"); HOMEW = W("N09a", "home"); KM = 406771
@shot2("S09b", T0["S09b"], T1["S09b"])
def _(S, t, q):
    x, d = t - T0["S09b"], T1["S09b"] - T0["S09b"]; z = x / d; im, fg, ar, lim = earthset(); s = stage([0, 0, 0], [0, 1, 0], 50, 0, t, q, bg=(0, 0, 0)); w = 1080 * 1.16; k = 1.16 - .15 * float(s5(-.3, 1.3, z)); end = HOMEW + .25
    def pic(im_, dy, kk, gain): return lambda c: (c.save(), c.translate(540, 1030 + dy), c.scale(kk, kk), c.drawImageRect(im_, skia.Rect.MakeWH(im_.width(), im_.height()), skia.Rect.MakeXYWH(-w / 2, -w * ar / 2, w, w * ar), SMP, pt(filt=grade(1.08, gain))), c.restore())
    ex, ey = 540 + (EARTH[0] - .5) * w * k, 1030 + 30 + 40 * z + (EARTH[1] - .5) * w * ar * k; g = float(s5(FAR - .15, end, t)); bx, by = 540, 1900
    def line(c):
        for i in range(1, 41):                                                                       # every mark is 10,000 km; far away the marks stand closer together
            f = 1 - 1 / (1 + i * .19); f = f / (1 - 1 / (1 + 40.68 * .19))
            if f > g: break
            X, Y = bx + (ex - bx) * f, by + (ey - by) * f; wd = (1 - f) * 120 + 5; big_ = i % 10 == 0; c.drawLine(X - wd * (1.5 if big_ else 1), Y, X + wd * (1.5 if big_ else 1), Y, pt(HOT, .9, 2.0 if big_ else 1.1, stroke=max(6 * (1 - f), 1.2) * (1.5 if big_ else 1)))
            if big_ and f < .93: text(c, f"{i * 10},000", X + wd * 1.5 + 14, Y + 12 * (1 - f) + 6, 24 + 40 * (1 - f), "A", 850, 104, paint=pt(WHITE, .95, 1.1))
        X, Y = bx + (ex - bx) * g, by + (ey - by) * g; c.drawLine(bx, by, X, Y, pt(HOT, .95, 2.4, stroke=3)); c.drawCircle(X, Y, 7, pt((1, .8, .76), 1, 4)); r_ = (x * 1.3) % 1; c.drawCircle(ex, ey, 46 + 60 * r_, pt(HOT, (1 - r_) * .8 * (g > .97), 2, stroke=3))
    hud(s, pic(im, 30 + 40 * z, k, 1.5)); hud(s, line); hud(s, pic(fg, 30 - 34 * z, k + .06 * z, 1.5)); cnt = KM * g if g < .9995 else KM
    def num(c): a = float(ss(.02, .2, x)); c.drawRect(skia.Rect.MakeXYWH(0, 200, 1080, 480), pt(a=a, shader=grad((0, 200), (0, 680), [(0, (0, 0, .003), 0, 1), (.35, (0, 0, .003), .55, 1), (.65, (0, 0, .003), .50, 1), (1, (0, 0, .003), 0, 1)]))); odo(c, 540, 440, 168, cnt, 6, a=a, k=1.1); text(c, "KILOMETRES FROM HOME", 540, 516, 42, "A", 850, 108, track=.05, al="c", paint=pt(HOT, a, 1.25)); text(c, "252,756 miles, 6 April 2026", 540, 572, 36, "I", 650, al="c", paint=pt((.82, .89, 1.0), float(ss(end - .1, end + .2, t))))
    hud(s, num); src(s, "Real photo: Artemis II crew (NASA). Scale line: graphic", t, T0["S09b"] + .2); A = s.render(); return A * (1 + 2.6 * math.exp(-x * 12))
@functools.lru_cache(1)
def _earthpos():
    """where the Earth is in the photograph: middle of the brightest part above the Moon's edge"""
    im, fg, ar, lim = earthset(); a = cv2.cvtColor(im.toarray(colorType=skia.ColorType.kRGBA_F16_ColorType).astype(np.float32)[..., :3], cv2.COLOR_RGB2GRAY); h, w = a.shape; b = a[:int(h * lim) - 8]; m = b > max(b.max() * .12, .02); y, x = np.nonzero(m); return float(np.median(x)) / w, float(np.median(y)) / h
EARTH = _earthpos()
# ------------------------------------------------------------------ on the Moon
STT, UND = W("N09b", "started"), W("N09b", "understand")
@shot2("S09c", T0["S09c"], T1["S09c"], set="moon", plates=3, acts=["S09c"], room=dict(haze=0, sig=0, fog=0, sky=stars_at(1.0), shine=0, mirror=False))
def _(S, t, q): s = room(S, t, q, focus=2.7, fstop=.13); s.see(); O = s.c.place(725 * q, 500 * q, 60, 0); planet(s, O, 60 / (s.px(1.0) / q) * 168, 20 + 3 * (t - T0["S09c"]), 14, sun=(.86, -.42, .30), atm=1); s.him(); src(s, "Illustration, sizes not to scale", t, T0["S09c"] + .3); return s.render()
# ------------------------------------------------------------------ the problem: a flight through the landscape of the zeta function, past the years it has stood
PRF, PROB, BEAT, HUMA, SIXT, YRS = W("N10a", "proof"), W("N10a", "problem"), W("N10a", "beaten"), W("N10a", "humanity"), W("N10a", "hundred"), W("N10a", "years")
def y10(t):
    a, b = T0["S10"], T1["S10"]; return float(flow(t, [(a - .1, -9.3), (a + 1.2, -6.3), (PRF, -3.0), (PROB + .2, 1.2), (BEAT + .3, 6.4), (HUMA + .35, 10.9), (SIXT + .75, 17.6), (b + .1, 20.6)])[0, 0])
GATE10 = [(1859, 5.6, "RIEMANN ASKS"), (1900, 10.6, "HILBERT'S LIST"), (2000, 15.3, "MILLION DOLLAR PRIZE"), (2026, 25.0, "PROOF")]
@L2.camera("S10")
def _(t): u_ = (t - T0["S10"]) / (T1["S10"] - T0["S10"]); y = y10(t); lift = float(ss(.18, .5, u_)); return V(-1.15 + 2.2 * float(ss(0, .55, u_)) - 1.05 * float(ss(.55, 1, u_)), y, .62 + 1.35 * lift + .25 * math.sin(u_ * 5)), V(.0, y + 5.0, .95 + 1.25 * lift), 23, 9 * (1 - u_) * math.cos(u_ * 4)
FORM = ["ζ(s) = Σ 1/nˢ", "ζ(s) = Π 1/(1 − p⁻ˢ)", "ξ(s) = ξ(1 − s)", "ζ(½ + it) = 0", "π(x) = li(x) + O(√x ln x)", "Re(s) = ½", "s = σ + it", "ψ(x) = x − Σ xᵖ/ρ"]
FB = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf") if os.path.exists("/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf") else skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
MATH = ["ζ(s) = Σ 1/nˢ", "ζ(s) = Π (1 − p⁻ˢ)⁻¹", "ξ(s) = ξ(1 − s)", "ζ(½ + it) = 0", "Re(s) = ½", "s = σ + it", "|π(x) − li(x)| < √x·ln(x)/8π"]
def formula(c, tx, size, col, a, k): f = skia.Font(FB, size); f.setEdging(skia.Font.Edging.kAntiAlias); w = f.measureText(tx); c.drawString(tx, -w / 2, size * .35, f, pt(col, .5 * a, k, blur=size * .10, add=True)); c.drawString(tx, -w / 2, size * .35, f, pt(tuple(.45 + .55 * np.array(col)), a, 1.5 * k))
def pages(t, v=420): return {f"code{j}": sat(_roll(j, (t * v + j * 700)), 1.0, 1.15) for j in range(4)}
@functools.lru_cache(8)
def _codea(j): a = np.maximum(np.asarray(codepage(j).toarray(colorType=skia.ColorType.kRGBA_F16_ColorType), np.float32)[..., :3], 0); k = 300 / a.shape[1]; return cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
@functools.lru_cache(8)
def _codel(j): return np.vstack([_codea((j + i) % 4) for i in range(4)])
def _roll(j, y, h=1360):
    """a pillar of code that runs upwards (real Lean code from the library Mathlib)"""
    L = _codel(j); n = len(L); i = int(y * .9) % n; return np.take(L, np.arange(i, i + h) % n, 0)
@functools.lru_cache(2)
def _rose(w=700):
    X, Y = np.meshgrid(np.linspace(-1, 1, w), np.linspace(-1, 1, w)); r, a = np.hypot(X, Y), np.arctan2(Y, X); o = np.zeros((w, w, 3), np.float32)
    for n, r0, r1, c in ((34, .05, .98, (.25, .42, 1.0)), (17, .05, .74, (.30, .5, 1.0)), (68, .76, .98, (.18, .30, .8))): l = np.abs((a / (2 * np.pi) * n + .5) % 1 - .5) * 2 * np.pi * r / n; o += (np.exp(-(l / .0035) ** 2) * (r > r0) * (r < r1))[..., None] * np.float32(c)
    for r0 in (.18, .34, .55, .74, .98): o += np.exp(-((r - r0) / .0045) ** 2)[..., None] * np.float32([.5, .7, 1.2]) * 1.2
    return o + (np.exp(-(r / .5) ** 2) * .16)[..., None] * np.float32([.35, .55, 1.2])
@shot2("S10", T0["S10"], T1["S10"], set="cathedral", plates=[0, .12, .24, .36, .48, .6, .72, .84, 1], room=dict(haze=.55, fog=.012))
def _(S, t, q):
    x = t - T0["S10"]; y = y10(t); hit = [max(t - z, 0) for z in (PROB, BEAT, HUMA + .3, YRS)]; s = room(S, t, q, focus=5.5, fstop=.14, screens=dict(pages(t, 260), sky=_rose() * (1.0 + .5 * float(ss(YRS - .1, YRS + .3, t))))); s.see()
    for i, z0 in enumerate(PL.ZEROS):                                                                # every zero lights up when the camera comes near
        p = PL.zplace(.5, z0); dd = p[1] - y; a = float(ss(9.5, 6.5, dd)) if dd > .25 else 0
        if a > .01: light_at(s, (p + V(0, 0, .06))[None], .05, HOT, 7 * a); r_, up = s.face_cam(); s.on(p + V(.55, 0, .34), r_, up, lambda c, z0=z0, a=a: (text(c, f"½ + {z0:.2f} i", 0, .05, .15, "I", 650, paint=pt((.85, .92, 1), a * .95, 1.3))), mir=False)
    for i in range(11):                                                                              # equations drift in the air
        r = np.random.default_rng(40 + i); p = V((1.15 + 1.3 * r.random()) * (-1) ** i, -5.2 + 3.0 * i + r.random(), 1.35 + 1.7 * r.random() + .07 * math.sin(t * .9 + i)); dd = p[1] - y
        if .8 < dd < 13: a = float(ss(13, 9, dd) * ss(.8, 2.2, dd)); rr, up = turn(-10 * (-1) ** i + 4 * math.sin(t * .6 + i)); s.on(p, rr, up, lambda c, i=i, a=a: formula(c, MATH[i % len(MATH)], .22, (.45, .66, 1.0), a, 1.5), mir=True)
    for (yr, gy, nm), h in zip(GATE10, hit):
        if gy - y > .6: e = float(ss(0, .01, 1)); a = float(ss(14 if yr < 2026 else 20, 9 if yr < 2026 else 12, gy - y)); c_ = HOT if yr == 2026 else WHITE; f = float(a > .02); solid(s, str(yr), (0, gy, 2.52 if yr < 2026 else 2.75), .92 if yr < 2026 else 1.5, 9 if f else 0, 0, 0, .12, c_, (.35 + .75 * a) * (1.2 if yr == 2026 and t > YRS - .1 else 1), (.10, .12, .20) if yr < 2026 else (.2, .005, .01)); rr, up = turn(0); s.on((0, gy, 2.02 if yr < 2026 else 1.92), rr, up, lambda c, nm=nm, a=a: text(c, nm, 0, .08, .20 if yr < 2026 else .36, "A", 850, 108, al="c", paint=pt((.80, .88, 1.0), a, 1.2)), mir=False)
    big(s, "RIEMANN HYPOTHESIS", 400, 88, t - PRF + .15, "are all these zeros on one line?", out=BEAT - PRF + .1); n = int(round(167 * min(1, max(0, (t - BEAT) / (YRS + .05 - BEAT)))))
    if t > BEAT + .2:
        a = float(ss(BEAT + .2, BEAT + .45, t)); hud(s, lambda c: (odo(c, 540, 452, 190, n, 3, a=a, k=1.15, col=WHITE), text(c, "YEARS UNSOLVED" if t < YRS + .1 else "YEARS. SOLVED 2026", 540, 522, 44, "A", 850, 108, track=.05, al="c", paint=pt(HOT, a, 1.25))))
    A = motes(s, s.render(), 220, k=.5); d = math.exp(-x * 9); return zoomblur(A, .3 * d, .5, .5, 9, 1 + .2 * d) * (1 + 1.5 * d)
NOH, LNS = W("N10b", "no"), W("N10b", "lines")
@shot2("S10b", T0["S10b"], T1["S10b"], set="cathedral", plates=3, acts=["S10b"], room=dict(haze=.5, fog=.010))
def _(S, t, q):
    b = float(ss(NOH - .3, NOH + .3, t)); s = room(S, t, q, focus=3.3, fstop=.14, screens=dict(pages(t, 900 * (1 - .8 * b)), sky=_rose()), gains=dict(amb=1.5)); s.see(); s.him(); n = 17e6 * float(expo(T0["S10b"] - .1, LNS + .15, t)); n = 17e6 if t > LNS + .13 else n; out = NOH - T0["S10b"] - .1
    def go(c): a = float(ss(0, .15, t - T0["S10b"]) * (1 - ss(out, out + .3, t - T0["S10b"]))); odo(c, 540, 432, 150, n, 8, a=a, k=1.1); text(c, "LINES OF COMPUTER CODE", 540, 504, 44, "A", 850, 108, track=.04, al="c", paint=pt(HOT, a, 1.25))
    hud(s, go); big(s, "0 HUMANS", 420, 128, t - NOH + .05, "fully understand it so far", bed=.35); src(s, "First version, about 17 million lines. Code shown: Mathlib (Lean)", t, T0["S10b"] + .5); return motes(s, s.render(), 220, k=.5)
# ------------------------------------------------------------------ in the computer
CON = W("N11", "concerning"); INS = W("N11", "computer")
def flick(t, a, n=.9):
    """lamps of the computer lose their nerve after the time a"""
    x = t - a; return 1.0 if x < 0 or x > n else float(.18 + .82 * (math.sin(x * 53) + math.sin(x * 31 + 1) > -.1))
def status(t):
    """the little service display on the rack"""
    bad = t > CON + .08; S_ = skia.Surface.MakeRaster(skia.ImageInfo.Make(360, 200, ST_F16, PRE, LIN)); c = S_.getCanvas(); c.clear(skia.Color4f(.004, .006, .012, 1).toColor() if False else 0xFF020306); text(c, "RESIDENT PROCESS", 22, 44, 21, "I", 700, track=.06, paint=pt((.45, .6, .9), 1, .9)); text(c, "NEXUS", 22, 98, 50, "A", 900, 108, paint=pt(WHITE, 1, 1.1)); on = not bad or (t * 5) % 1 < .7; c.drawRect(skia.Rect.MakeXYWH(22, 122, 316, 54), pt(HOT if bad else (.10, .55, .30), 1 if on else .35, 1.1)); text(c, "CONCERNED" if bad else "FEELING FINE", 180, 161, 33, "A", 850, 104, al="c", paint=pt(WHITE, 1, 1.25)); return np.asarray(S_.makeImageSnapshot().toarray(colorType=skia.ColorType.kRGBA_F16_ColorType), np.float32)[..., :3]
def panel(s, O, w, h, yaw, pic_, k=1.0, a=1.0, pitch=0.0, r=.02, edge=(.5, .65, 1.0), bias=0.0, mir=True):
    """a sheet of glass with a moving picture (linear array or drawing) in the room, with a thin lit edge and a shadow-dark back"""
    rr, up = turn(yaw, pitch); fn = pic_ if callable(pic_) else (lambda c, im=arr_img(pic_): c.drawImageRect(im, skia.Rect.MakeWH(im.width(), im.height()), skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), SMP, pt(a=a, filt=grade(1.0, k))))
    def go(c): R_ = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), r, r); c.save(); c.clipRRect(R_, True); c.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), pt((.004, .006, .012), .90 * a)); fn(c); c.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), pt(add=True, shader=grad((-w / 2, -h / 2), (w * .1, h * .3), [(0, (.6, .75, 1), .085 * a, 1), (.5, (.6, .75, 1), .02 * a, 1), (1, (.6, .75, 1), 0, 1)]))); c.restore(); c.drawRRect(R_, pt(edge, .8 * a, 1.5, stroke=.004))
    return s.on(O, rr, up, go, bias=bias, mir=mir)
@shot2("S11", T0["S11"], T1["S11"], set="servers", plates=3, acts=["S11"], room=dict(haze=.45))
def _(S, t, q):
    f = flick(t, CON + .05); s = room(S, t, q, focus=1.42, fstop=.60, gains=dict(fx=f * (1.15 + .1 * math.sin(t * 2)), prac=.5 + .5 * f)); s.see(); s.him(); a = float(ss(W("N11", "lives") - .15, W("N11", "lives") + .15, t)); hud(s, lambda c: (c.save(), c.translate(72, 250), c.scale(1.0, a), c.drawImageRect(arr_img(status(t)), skia.Rect.MakeWH(360, 200), skia.Rect.MakeXYWH(0, 0, 396, 220), SMP, pt(a=a)), c.drawRect(skia.Rect.MakeXYWH(0, 0, 396, 220), pt((.45, .6, .9), .8 * a, 1.2, stroke=2.5)), c.restore())) if a > .01 else None; return motes(s, s.render(), 160, k=.5)
# ------------------------------------------------------------------ lessons learned
HUM, LES = W("N12a", "humanity"), W("N12a", "lesson")
def folder(c, w, h, t):
    """a search in the archive that finds nothing"""
    k = w / 600; c.save(); c.scale(k, k); x0, y0 = -300, -h / k / 2; text(c, "ARCHIVE OF MANKIND", x0 + 34, y0 + 56, 25, "I", 700, track=.10, paint=pt((.50, .64, .95), 1, 1.0)); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x0 + 30, y0 + 80, 540, 78), 14, 14), pt((.05, .07, .12), 1, 1.2)); q_ = "lessons learned"; n = int(np.clip((t - HUM + .25) / .035, 0, len(q_))); text(c, q_[:n], x0 + 56, y0 + 131, 38, "I", 600, paint=pt(WHITE, 1, 1.2)); w0 = text_w(q_[:n], 38, "I", 600); (t * 2.2) % 1 < .6 and c.drawRect(skia.Rect.MakeXYWH(x0 + 60 + w0, y0 + 98, 4, 42), pt(HOT, 1, 2)); e = t - LES + .12
    if e < 0: a = (t * 400) % 360; c.drawArc(skia.Rect.MakeXYWH(-34, y0 + 214, 68, 68), a, 250, False, pt((.5, .65, 1), 1 if n >= len(q_) else 0, 1.5, stroke=7, cap=skia.Paint.kRound_Cap))
    else: z = sp(e, 3.2, .55); c.save(); c.translate(0, y0 + 268); c.scale(z, z); text(c, "0", 0, 40, 150, "A", 900, 108, al="c", paint=pt(HOT, 1, 1.35)); c.restore(); text(c, "results found", 0, y0 + 362, 38, "I", 650, al="c", paint=pt(WHITE, min(1, e * 6), 1.15))
    c.restore()
@shot2("S12", T0["S12"], T1["S12"], set="servers", plates=3, acts=["S12"], room=dict(haze=.45))
def _(S, t, q):
    s = room(S, t, q, focus=2.1, fstop=.45); s.see(); s.him(); e = sp(t - HUM + .35, 2.2, .62) if t > HUM - .35 else 0
    if e: panel(s, V(-.66 - .5 * (1 - e), .30, 1.86), .86, .58, 20 - 50 * (1 - e), lambda c: folder(c, .86, .58, t), pitch=2)
    return motes(s, s.render(), 160, k=.5)
UNF, ACC, NET = W("N12b"), W("N12b", "access"), W("N12b", "internet")
@shot2("S12b", T0["S12b"], T1["S12b"], set="servers", plates=3, acts=["S12b"], room=dict(haze=.42))
def _(S, t, q):
    s = room(S, t, q, focus=1.9, fstop=.45); s.see(); s.him(); x = t - ACC + .25; r_ = np.random.default_rng(9)
    for i in range(13):                                                                              # feeds fall into the room, more and more
        d = x - .09 * i
        if d < 0: continue
        sd = -1 if i % 2 else 1; e = sp(d, 1.8, .6); px, py, pz = sd * (.62 + .9 * r_.random()), -.45 + 2.2 * r_.random(), 1.05 + 1.25 * r_.random(); push = float(ss(NET - .1, NET + .35, t)) * (1 if sd > 0 else .6); O = V(px + sd * .34 * push, py, pz + 2.2 * (1 - e) + .02 * math.sin(t * 1.3 + i)); w = .40 + .1 * (i % 3); sc = t * (.8 + .25 * (i % 4)) + 3 * i; panel(s, O, w, w * 1.6, -sd * (18 + 14 * push) + 4 * math.sin(t + i), (lambda c, w=w, sc=sc, i=i: feed(c, w, w * 1.6, t + i * 3, sc, 1.05)) if i % 3 else (lambda c, w=w, sc=sc, i=i: (c.scale(w / 1.72, w / 1.72), aifeed(c, 1.72, 1.72 * 1.6, t, sc * .4, .95))), a=min(1, d * 6), r=.02)
    return motes(s, s.render(), 160, k=.5)
