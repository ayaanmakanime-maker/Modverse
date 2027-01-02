"""Shots of the Moon flight, of the proof, of the computer room and of the internet."""
from gfx2 import *; from cam import Cam; import gfx2 as _G; globals().update({k: v for k, v in vars(_G).items() if not k.startswith("__")})
borrow("ch2", "moon_map", "moon", "lunar", "earthset", "stars", into=globals()); ME, EE = np.array([0, 0, 1.55]), np.array([-.55, 13.0, 4.3])
# ------------------------------------------------------------------ the real lift-off; the name stands in the sky behind the rocket
FLEW = W("N09a", "people") - .12; APR = W("N09a", "April")
@functools.lru_cache(4)
def _sky(h, w): return np.meshgrid(np.linspace(-1, 1, w), np.linspace(-1, 1, h))
def launch(t, q, x):
    """NASA's film of the lift-off: the sky is continued upwards, the name is painted between sky and rocket"""
    W_, H_2 = int(round(1080 * q)), int(round(1920 * q)); k = 1.36 + .09 * x; w = int(1920 * k * q); a = lf("a2_rise", 11.2 + 2.1 * x, min(w, 1920)); a = cv2.resize(a, (w, int(1080 * k * q)), interpolation=cv2.INTER_CUBIC) if a.shape[1] != w else a; h = a.shape[0]; cx = int(w * (.512 - .0035 * x * 2.1)); x0 = int(np.clip(cx - W_ / 2, 0, w - W_)); a = np.maximum(a[:, x0:x0 + W_], 0); top = H_2 - h; A = np.zeros((H_2, W_, 3), np.float32); A[max(top, 0):] = a[max(-top, 0):]
    if top > 0: ed = cv2.GaussianBlur(a[:max(h // 30, 2)].mean(0, keepdims=True), (0, 0), 30 * q); v = np.linspace(.52, 1, top)[:, None, None] ** 1.0; A[:top] = ed * v; f = int(40 * q); z = np.linspace(0, 1, f)[:, None, None]; A[top:top + f] = A[top:top + f] * z + ed * (1 - z)
    bg = cv2.GaussianBlur(np.median(A[:, ::max(W_ // 24, 1)], 1, keepdims=True), (0, 0), 1)[:, :1] * np.ones((1, W_, 1), np.float32); df = np.abs(A - bg).sum(-1); m = np.clip((df / (bg.sum(-1) + .02) - .55) / .5, 0, 1); ho = int(H_2 * .80); m[ho:] = 1; gl = np.maximum(A - bg, 0)
    S_ = skia.Surface.MakeRaster(skia.ImageInfo.Make(W_, H_2, ST_F16, PRE, LIN)); c = S_.getCanvas(); c.clear(0); c.scale(q, q); e = x - .04; d = .55
    for i, (tx, y, sz, wd) in enumerate((("ARTEMIS", 610, 190, 104), ("II", 900, 300, 112))):
        g, W2 = glyphs(tx, "A", 900, wd, -.01); W2 *= sz / 100
        for j, (pa, gx, gw) in enumerate(g): u_ = float(expo(.03 * j + .12 * i, .03 * j + .12 * i + d, e)); c.save(); c.translate(540 - W2 / 2 + gx * sz / 100, y + (1 - u_) * 260); c.scale(sz / 100, sz / 100); c.drawPath(pa, pt(WHITE, u_, 1.15)); c.restore()
    T = np.asarray(S_.makeImageSnapshot().toarray(colorType=skia.ColorType.kRGBA_F16_ColorType), np.float32); al = T[..., 3:4] * (1 - m[..., None]); A = A * (1 - al) + (T[..., :3] * (1 - m[..., None])) + gl * al * .9; A = A * np.float32([1.22, 1.20, 1.26]); s = Stage(V(0, 0, 0), V(0, 1, 0), 50, 0, W_, H_2, t); s.layer(40, arr_img(A), 0, 0, W_, H_2)
    hud(s, lambda c: (text(c, "LIFT-OFF, 1 APRIL 2026", 540, 420, 44, "I", 750, track=.10, al="c", paint=pt(WHITE, float(ss(.25, .5, x)), 1.1)))); src(s, "Footage: NASA", t, T0["S09"] + .15, FLEW - .1); return s.render()
from stage import F16 as ST_F16
@functools.lru_cache(6)
def _fly(i, w): a = cv2.imread(f"{R}/footage/work/flyby/{i:04d}.jpg"); return look.lin((a if a.shape[1] == w else cv2.resize(a, (w, int(round(a.shape[0] * w / a.shape[1]))), interpolation=cv2.INTER_AREA))[..., ::-1].astype(np.float32) / 255)
EIN = (.5145, .0610)                                                                              # where Earth stands in the film of the capsule
def flyby(t, q, v):
    """NASA's camera on Orion's solar wing: Earth sets behind the Moon, two minutes in one and a half seconds. The picture is turned upright (there is no up out there); at the end the camera dives to Earth, where the crew's own photograph takes over"""
    W_, H_2 = int(round(1080 * q)), int(round(1920 * q)); f = 36 + 109 * v; i = int(f); b = f - i; a = _fly(i, W_) * (1 - b) + _fly(min(i + 1, 145), W_) * b; h = a.shape[0]; y = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    a = a * (1 + 2.1 * (1 - ss(.40, .60, y)) - .28 * ss(.62, .72, y)).astype(np.float32); d = T1["S09"] - FLEW; r_ = float(np.clip((v * d - (d - .30)) / .30, 0, 1)); e = r_ ** 2.6; z = 1 + .045 * v + 2.3 * e; E0 = np.array([EIN[0] * W_, EIN[1] * h]); ex, ey = earth_at(0, 0); Pt = np.array([560 + (ex - 560) * e, 330 - 16 * v + (ey - 330) * e]) * q
    M = np.float32([[z, 0, Pt[0] - z * E0[0]], [0, z, Pt[1] - z * E0[1]]]); A = cv2.warpAffine(a, M, (W_, H_2), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=tuple(float(x) for x in np.median(a[:4], (0, 1)))); A = np.maximum(A, 0)
    if r_ > 0: A = zoomblur(A, .30 * r_ ** 2, Pt[0] / W_, Pt[1] / H_2, 9)
    s = Stage(V(0, 0, 0), V(0, 1, 0), 50, 0, W_, H_2, t); s.layer(40, arr_img(A), 0, 0, W_, H_2); x = t - FLEW; X, Y = Pt / q; u_ = float(expo(.16, .50, x)) * (1 - float(ss(0, .25, r_)))
    hud(s, lambda c: (c.drawLine(X - 40, Y, X - 40 - 110 * u_, Y, pt(HOT, u_, 2, stroke=3)), text(c, "EARTH", X - 166, Y + 15, 42, "A", 850, 106, al="r", paint=pt(WHITE, u_, 1.15)))) if u_ > .01 else None
    src(s, "Real footage: camera on Orion, 6 April 2026 (NASA), sped up", t, FLEW + .10, T1["S09"] - .12, y=1120); return s.render()
@shot2("S09", T0["S09"], T1["S09"])
def _(S, t, q):
    x = t - T0["S09"]
    if t < FLEW: A = launch(t, q, x); d = float(np.clip((t - FLEW + .20) / .20, 0, 1)) ** 2; return zoomblur(A, .5 * d, .5, .56, 9, 1 + 1.1 * d) * (1 + 3.0 * d + 2.5 * math.exp(-x * 13))
    v = (t - FLEW) / (T1["S09"] - FLEW); A = flyby(t, q, min(v, 1)); sp_ = math.exp(-(t - FLEW) * 9); return zoomblur(A, .35 * sp_, .5, .5, 9, 1 + .3 * sp_) * (1 + 4 * sp_)
# ------------------------------------------------------------------ the crew's own photograph, and the distance as a line that one can follow
FAR = W("N09a", "farther"); HOMEW = W("N09a", "home"); KM = 406771
def earth_at(z, _=0): ar = earthset()[2]; k = 1.16 - .15 * float(s5(-.3, 1.3, z)); w = 1080 * 1.16; return 540 + (EARTH[0] - .5) * w * k, 1030 + 30 + 40 * z + (EARTH[1] - .5) * w * ar * k
@shot2("S09b", T0["S09b"], T1["S09b"])
def _(S, t, q):
    x, d = t - T0["S09b"], T1["S09b"] - T0["S09b"]; z = x / d; im, fg, ar, lim = earthset(); s = stage([0, 0, 0], [0, 1, 0], 50, 0, t, q, bg=(0, 0, 0)); w = 1080 * 1.16; k = 1.16 - .15 * float(s5(-.3, 1.3, z)); end = HOMEW + .25
    def pic(im_, dy, kk, gain): return lambda c: (c.save(), c.translate(540, 1030 + dy), c.scale(kk, kk), c.drawImageRect(im_, skia.Rect.MakeWH(im_.width(), im_.height()), skia.Rect.MakeXYWH(-w / 2, -w * ar / 2, w, w * ar), SMP, pt(filt=grade(1.08, gain))), c.restore())
    ex, ey = earth_at(z, 0); g = float(s5(FAR - .15, end, t)); bx, by = 540, 1900
    def line(c):
        for i in range(1, 41):                                                                       # every mark is 10,000 km; far away the marks stand closer together
            f = 1 - 1 / (1 + i * .19); f = f / (1 - 1 / (1 + 40.68 * .19))
            if f > g: break
            X, Y = bx + (ex - bx) * f, by + (ey - by) * f; wd = (1 - f) * 120 + 5; big_ = i % 10 == 0; c.drawLine(X - wd * (1.5 if big_ else 1), Y, X + wd * (1.5 if big_ else 1), Y, pt(HOT, .9, 2.0 if big_ else 1.1, stroke=max(6 * (1 - f), 1.2) * (1.5 if big_ else 1)))
            if big_ and f < .93: text(c, f"{i * 10},000", X + wd * 1.5 + 14, Y + 12 * (1 - f) + 6, 24 + 40 * (1 - f), "A", 850, 104, paint=pt(WHITE, .95, 1.1))
        X, Y = bx + (ex - bx) * g, by + (ey - by) * g; c.drawLine(bx, by, X, Y, pt(HOT, .95, 2.4, stroke=3)); c.drawCircle(X, Y, 7, pt((1, .8, .76), 1, 4)); r_ = (x * 1.3) % 1; c.drawCircle(ex, ey, 46 + 60 * r_, pt(HOT, (1 - r_) * .8 * (g > .97), 2, stroke=3))
    hud(s, pic(im, 30 + 40 * z, k, 1.5)); hud(s, pic(fg, 30 - 34 * z, k + .06 * z, 1.5)); hud(s, line); cnt = KM * g if g < .9995 else KM
    def num(c): a = float(ss(.02, .2, x)); c.drawRect(skia.Rect.MakeXYWH(0, 200, 1080, 480), pt(a=a, shader=grad((0, 200), (0, 680), [(0, (0, 0, .003), 0, 1), (.35, (0, 0, .003), .55, 1), (.65, (0, 0, .003), .50, 1), (1, (0, 0, .003), 0, 1)]))); odo(c, 540, 440, 168, cnt, 6, a=a, k=1.1); text(c, "KILOMETRES FROM HOME", 540, 516, 42, "A", 850, 108, track=.05, al="c", paint=pt(HOT, a, 1.25)); text(c, "252,756 miles, 6 April 2026", 540, 572, 36, "I", 650, al="c", paint=pt((.82, .89, 1.0), float(ss(end - .1, end + .2, t))))
    hud(s, num); src(s, "Real photo: Artemis II crew (NASA). Scale line: graphic", t, T0["S09b"] + .2); A = s.render(); sp_ = math.exp(-x * 11); return zoomblur(A, .22 * sp_, ex / 1080, ey / 1920, 9) * (1 + .5 * sp_)
@functools.lru_cache(1)
def _earthpos():
    """where the Earth is in the photograph: middle of the brightest part above the Moon's edge"""
    im, fg, ar, lim = earthset(); a = cv2.cvtColor(im.toarray(colorType=skia.ColorType.kRGBA_F16_ColorType).astype(np.float32)[..., :3], cv2.COLOR_RGB2GRAY); h, w = a.shape; b = a[:int(h * lim) - 8]; m = b > max(b.max() * .12, .02); y, x = np.nonzero(m); return float(np.median(x)) / w, float(np.median(y)) / h
EARTH = _earthpos()
# ------------------------------------------------------------------ on the Moon
STT, UND = W("N09b", "started"), W("N09b", "understand")
@shot2("S09c", T0["S09c"], T1["S09c"], set="moon", plates=3, acts=["S09c"], room=dict(haze=0, sig=0, fog=0, sky=stars_at(.42), shine=0, mirror=False))
def _(S, t, q): s = room(S, t, q, focus=2.7, fstop=.13); s.see(); O = s.c.place(725 * q, 500 * q, 60, 0); planet(s, O, 60 / (s.px(1.0) / q) * 168, 20 + 3 * (t - T0["S09c"]), 14, sun=(.86, -.42, .30), atm=1); s.him(); src(s, "Illustration, sizes not to scale", t, T0["S09c"] + .3); return s.render()
# ------------------------------------------------------------------ the problem: a flight through the landscape of the zeta function, past the years it has stood
PRF, PROB, BEAT, HUMA, SIXT, YRS = W("N10a", "proof"), W("N10a", "problem"), W("N10a", "beaten"), W("N10a", "humanity"), W("N10a", "hundred"), W("N10a", "years")
def y10(t):
    a, b = T0["S10"], T1["S10"]; return float(flow(t, [(a - .1, -9.3), (a + 1.2, -6.3), (PRF, -3.0), (PROB + .2, 1.2), (BEAT + .3, 6.4), (HUMA + .35, 10.9), (SIXT + .75, 17.6), (b + .1, 20.6)])[0, 0])
GATE10 = [(1859, 5.6, "RIEMANN ASKS"), (1900, 10.6, "HILBERT'S LIST"), (2000, 15.3, "MILLION DOLLAR PRIZE"), (2026, 25.0, "PROOF")]
@L2.camera("S10")
def _(t): u_ = (t - T0["S10"]) / (T1["S10"] - T0["S10"]); y = y10(t); lift = float(ss(.18, .5, u_)); return V(-.45 + 1.5 * float(ss(0, .55, u_)) - 1.05 * float(ss(.55, 1, u_)), y, 1.30 + .70 * lift + .25 * math.sin(u_ * 5)), V(.0, y + 5.0, .95 + 1.25 * lift), 23, 9 * (1 - u_) * math.cos(u_ * 4)
FORM = ["ζ(s) = Σ 1/nˢ", "ζ(s) = Π 1/(1 − p⁻ˢ)", "ξ(s) = ξ(1 − s)", "ζ(½ + it) = 0", "π(x) = li(x) + O(√x ln x)", "Re(s) = ½", "s = σ + it", "ψ(x) = x − Σ xᵖ/ρ"]
FB = skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf") if os.path.exists("/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf") else skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
MATH = ["ζ(s) = Σ 1/nˢ", "ζ(s) = Π (1 − p⁻ˢ)⁻¹", "ξ(s) = ξ(1 − s)", "ζ(½ + it) = 0", "Re(s) = ½", "s = σ + it", "|π(x) − li(x)| < √x·ln(x)/8π"]
@functools.lru_cache(40)
def _fpath(tx):
    """the formula as one outline: set at a large size, so the letters keep their exact distances"""
    f = skia.Font(FB, 200); f.setSubpixel(True); f.setLinearMetrics(True); f.setHinting(skia.FontHinting.kNone); g = f.textToGlyphs(tx); w = f.getWidths(g); p = skia.Path(); x = 0.0
    for i, a in zip(g, w):
        q_ = f.getPath(i)
        if q_ is not None: p.addPath(q_, x, 0)
        x += a
    return p, x
def formula(c, tx, size, col, a, k): p, w = _fpath(tx); z = size / 200; c.save(); c.scale(z, z); c.translate(-w / 2, 70); c.drawPath(p, pt(col, .5 * a, k, blur=20, add=True)); c.drawPath(p, pt(tuple(.45 + .55 * np.array(col)), a, 1.5 * k)); c.restore()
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
    for yr, gy, nm in GATE10:                                                                       # the years the problem has stood: one gate at a time
        dd = gy - y; last = yr == 2026; a = float(ss(11.2, 7.8, dd)) if last else float(ss(6.9, 5.3, dd) * ss(1.5, 2.7, dd))
        if a < .02 or dd < .6: continue
        solid(s, str(yr), (0, gy, 2.75 if last else 2.42), 1.5 if last else .80, 9, 0, 0, .12, HOT if last else WHITE, (1.05 if not last or t < YRS - .1 else 1.35), (.2, .005, .01) if last else (.10, .12, .20), a=a); rr, up = turn(0); s.on((0, gy, 1.80 if last else 1.98), rr, up, lambda c, nm=nm, a=a, last=last: text(c, nm, 0, .05, .36 if last else .150, "A", 850, 108, al="c", paint=pt((.80, .88, 1.0), a, 1.25)), mir=False)
    big(s, "RIEMANN HYPOTHESIS", 400, 88, t - PRF + .15, "are all these zeros on one line?", out=BEAT - PRF + .1, bed=.5); n = int(round(167 * min(1, max(0, (t - BEAT) / (YRS + .05 - BEAT)))))
    if t > BEAT + .2:
        a = float(ss(BEAT + .2, BEAT + .45, t)); hud(s, lambda c: (bed(c, 190, 620, .62 * a), odo(c, 540, 452, 190, n, 3, a=a, k=1.15, col=WHITE), text(c, "YEARS UNSOLVED" if t < YRS + .1 else "YEARS. SOLVED 2026", 540, 526, 46, "A", 850, 108, track=.05, al="c", paint=pt(WHITE, a, 1.1))))
    A = motes(s, s.render(), 220, k=.5); d = math.exp(-x * 9); return zoomblur(A, .3 * d, .5, .5, 9, 1 + .2 * d) * (1 + 1.5 * d)
NOH, LNS = W("N10b", "no"), W("N10b", "lines")
@shot2("S10b", T0["S10b"], T1["S10b"], set="cathedral", plates=3, acts=["S10b"], room=dict(haze=.5, fog=.010))
def _(S, t, q):
    b = float(ss(NOH - .3, NOH + .3, t)); s = room(S, t, q, focus=3.3, fstop=.14, screens=dict(pages(t, 900 * (1 - .8 * b)), sky=_rose()), gains=dict(amb=1.5)); s.see(); s.him(); n = 17e6 * float(expo(T0["S10b"] - .1, LNS + .15, t)); n = 17e6 if t > LNS + .13 else n; out = NOH - T0["S10b"] - .1
    def go(c): a = float(ss(0, .15, t - T0["S10b"]) * (1 - ss(out, out + .3, t - T0["S10b"]))); bed(c, 200, 600, .55 * a); odo(c, 540, 432, 150, n, 8, a=a, k=1.1); text(c, "LINES OF COMPUTER CODE", 540, 508, 46, "A", 850, 108, track=.04, al="c", paint=pt(WHITE, a, 1.1))
    hud(s, go); big(s, "0 HUMANS", 420, 128, t - NOH + .05, "fully understand it so far", bed=.35); src(s, "First version, about 17 million lines. Code shown: Mathlib (Lean)", t, T0["S10b"] + .5); return motes(s, s.render(), 220, k=.5)
# ------------------------------------------------------------------ in the computer
CON = W("N11", "concerning"); INS = W("N11", "computer")
def flick(t, a, n=.9):
    """lamps of the computer lose their nerve after the time a"""
    x = t - a; return 1.0 if x < 0 or x > n else float(.18 + .82 * (math.sin(x * 53) + math.sin(x * 31 + 1) > -.1))
def status(t):
    """the little service display on the rack"""
    bad = t > CON + .08; S_ = skia.Surface.MakeRaster(skia.ImageInfo.Make(360, 200, ST_F16, PRE, LIN)); c = S_.getCanvas(); c.clear(skia.Color4f(.004, .006, .012, 1).toColor() if False else 0xFF020306); text(c, "RESIDENT PROCESS", 22, 44, 21, "I", 700, track=.06, paint=pt((.45, .6, .9), 1, .9)); text(c, "NEXUS", 22, 98, 50, "A", 900, 108, paint=pt(WHITE, 1, 1.1)); on = not bad or (t * 5) % 1 < .7; c.drawRect(skia.Rect.MakeXYWH(22, 122, 316, 54), pt(HOT if bad else (.10, .55, .30), 1 if on else .35, 1.1)); text(c, "CONCERNED" if bad else "FEELING FINE", 180, 161, 33, "A", 850, 104, al="c", paint=pt(WHITE, 1, 1.25)); return np.asarray(S_.makeImageSnapshot().toarray(colorType=skia.ColorType.kRGBA_F16_ColorType), np.float32)[..., :3]
def bed(c, y0, y1, a): c.drawRect(skia.Rect.MakeXYWH(0, y0, 1080, y1 - y0), pt(shader=grad((0, y0), (0, y1), [(0, (.002, .003, .008), 0, 1), (.32, (.002, .003, .008), a, 1), (.72, (.002, .003, .008), a, 1), (1, (.002, .003, .008), 0, 1)])))
def spot(name, t0, px, py, depth):
    """the place in the room that stands at (px, py) of the picture, `depth` metres away, when the camera of the shot is where it is at the time t0"""
    c = L2.CAMS[name](t0); return Cam(c[0], c[1], c[2], c[3] if len(c) > 3 else 0, 1080, 1920, 1).place(px, py, depth, 0)
def panel(s, O, w, h, yaw, pic_, k=1.0, a=1.0, pitch=0.0, r=.02, edge=(.5, .65, 1.0), bias=0.0, mir=True):
    """a sheet of glass with a moving picture (linear array or drawing) in the room, with a thin lit edge and a shadow-dark back"""
    rr, up = turn(yaw, pitch); fade = lambda c: (c.saveLayer(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), pt(a=a)), pic_(c), c.restore()); fn = (pic_ if a > .999 else fade) if callable(pic_) else (lambda c, im=arr_img(pic_): c.drawImageRect(im, skia.Rect.MakeWH(im.width(), im.height()), skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), SMP, pt(a=a, filt=grade(1.0, k))))
    def go(c): R_ = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), r, r); c.save(); c.clipRRect(R_, True); c.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), pt((.004, .006, .012), .90 * a)); c.save(); fn(c); c.restore(); c.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), pt(add=True, shader=grad((-w / 2, -h / 2), (w * .1, h * .3), [(0, (.6, .75, 1), .060 * a, 1), (.5, (.6, .75, 1), .015 * a, 1), (1, (.6, .75, 1), 0, 1)]))); c.restore(); c.drawRRect(R_, pt(edge, .8 * a, 1.5, stroke=.004))
    return s.on(O, rr, up, go, bias=bias, mir=mir)
@shot2("S11", T0["S11"], T1["S11"], set="servers", plates=3, acts=["S11"], room=dict(haze=.45))
def _(S, t, q):
    f = flick(t, CON + .05); s = room(S, t, q, focus=1.42, fstop=.60, gains=dict(fx=f * (1.15 + .1 * math.sin(t * 2)), prac=.5 + .5 * f)); s.see(); s.him(); a = float(ss(W("N11", "lives") - .15, W("N11", "lives") + .15, t)); hud(s, lambda c: (c.save(), c.translate(64, 172), c.scale(1.0, a), c.drawImageRect(arr_img(status(t)), skia.Rect.MakeWH(360, 200), skia.Rect.MakeXYWH(0, 0, 378, 210), SMP, pt(a=a)), c.drawRect(skia.Rect.MakeXYWH(0, 0, 378, 210), pt((.45, .6, .9), .8 * a, 1.2, stroke=2.5)), c.restore())) if a > .01 else None; return motes(s, s.render(), 160, k=.5)
# ------------------------------------------------------------------ lessons learned
HUM, LES = W("N12a", "humanity"), W("N12a", "lesson")
def folder(c, w, h, t):
    """a search in the archive that finds nothing: one wide line, the answer comes at the end"""
    k = w / 1000; c.save(); c.scale(k, k); x0, y0 = -500, -h / k / 2; text(c, "ARCHIVE OF MANKIND", x0 + 40, y0 + 62, 34, "I", 700, track=.10, paint=pt((.56, .70, 1), 1, 1.1)); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x0 + 36, y0 + 88, 928, 104), 18, 18), pt((.05, .07, .12), 1, 1.3)); c.drawCircle(x0 + 88, y0 + 136, 20, pt((.6, .72, 1), 1, 1.2, stroke=7)); c.drawLine(x0 + 103, y0 + 151, x0 + 120, y0 + 168, pt((.6, .72, 1), 1, 1.2, stroke=8, cap=skia.Paint.kRound_Cap)); q_ = "lessons learned"; n = int(np.clip((t - HUM + .30) / .036, 0, len(q_))); text(c, q_[:n], x0 + 146, y0 + 160, 58, "I", 600, paint=pt(WHITE, 1, 1.2)); w0 = text_w(q_[:n], 58, "I", 600); (t * 2.2) % 1 < .6 and c.drawRect(skia.Rect.MakeXYWH(x0 + 152 + w0, y0 + 108, 5, 62), pt(HOT, 1, 2)); e = t - LES + .12
    if e < 0: [c.drawCircle(x0 + 62 + 40 * i, y0 + 250, 9, pt((.5, .65, 1), (.3 + .7 * max(0, math.sin(t * 9 - i * .9))) * (n >= len(q_)), 1.5)) for i in range(5)]
    else: z = sp(e, 3.2, .55); c.save(); c.translate(x0 + 84, y0 + 262); c.scale(z, z); text(c, "0", 0, 38, 118, "A", 900, 108, al="c", paint=pt(HOT, 1, 1.35)); c.restore(); text(c, "results found", x0 + 150, y0 + 290, 62, "I", 650, paint=pt(WHITE, min(1, e * 6), 1.15))
    c.restore()
@shot2("S12", T0["S12"], T1["S12"], set="servers", plates=3, acts=["S12"], room=dict(haze=.45))
def _(S, t, q):
    s = room(S, t, q, focus=2.1, fstop=.45); s.see(); s.him(); e = sp(t - HUM + .35, 2.2, .62) if t > HUM - .35 else 0
    if e: O = spot("S12", HUM + .5, 540, 330, 2.75); panel(s, O + V(0, 0, .9 * (1 - e)), 1.04, .335, 5 * math.sin(t * .8), lambda c: folder(c, 1.04, .335, t), pitch=-10 * (1 - e))
    return motes(s, s.render(), 160, k=.5)
FEEDS = [(930, 560, 2.9, .46, -14), (110, 700, 3.1, .48, 14), (985, 1150, 2.6, .44, -18), (60, 1330, 2.7, .46, 18), (330, 250, 3.3, .50, 6), (760, 230, 3.4, .50, -6), (1010, 1690, 2.3, .44, -20), (50, 1790, 2.3, .44, 20), (545, 130, 3.9, .56, 0), (900, 860, 4.2, .60, -8), (190, 1050, 4.3, .62, 8), (1035, 320, 2.2, .40, -24), (35, 330, 2.2, .40, 24), (1120, 1480, 1.15, .30, -30), (-60, 980, 1.10, .30, 30)]
UNF, ACC, NET = W("N12b"), W("N12b", "access"), W("N12b", "internet")
@shot2("S12b", T0["S12b"], T1["S12b"], set="servers", plates=3, acts=["S12b"], room=dict(haze=.42))
def _(S, t, q):
    s = room(S, t, q, focus=1.9, fstop=.45); s.see(); s.him(); x = t - ACC + .25; r_ = np.random.default_rng(9)
    for i, (px, py, dp, w, yw) in enumerate(FEEDS):                                                  # feeds fall into the room from above, more and more, on every side of him
        d = x - .085 * i
        if d < 0: continue
        sd = 1 if px > 540 else -1; e = sp(d, 1.7, .62); push = float(ss(NET - .1, NET + .35, t)); O = spot("S12b", ACC + .4, px, py, dp) + V(sd * .16 * push, 0, 2.3 * (1 - e) + .02 * math.sin(t * 1.3 + i)); sc = t * (.8 + .25 * (i % 4)) + 3 * i; panel(s, O, w, w * 1.6, yw + 5 * (1 - e) * sd + 3 * math.sin(t + i), lambda c, w=w, sc=sc, i=i: feed(c, w, w * 1.6, t + i * 3, sc, 1.05), a=min(1, d * 6), r=.02)
    return motes(s, s.render(), 160, k=.5)
