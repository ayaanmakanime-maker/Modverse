"""The recurring things of the Archive: the year clock, fireworks, confetti, footage panels, 3D titles, labels, the 2026 made of memories, NEXUS as a layer."""
import json, glob, zipfile
from stage import *; from mesh import *
import cam as _cam
from cam import spring, expo, back, path, flow, drift
MONTHS = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()
# ------------------------------------------------------------------ footage
@functools.lru_cache(200)
def _count(name): return len(glob.glob(f"{R}/footage/work/{name}/*.jpg"))
nfr = _count
@functools.lru_cache(150)
def _frame(name, i): return skia.Image.MakeFromEncoded(skia.Data.MakeFromFileName(f"{R}/footage/work/{name}/{i:04d}.jpg")).makeRasterImage()
def clip(name, t, loop=True):
    """frame of a cut clip at t seconds (30 fps, plays forwards and backwards when it is too short)"""
    n = _count(name)
    if n == 0:
        if os.environ.get("DEV"): name, n = "tanker", _count("tanker")          # only while building: a clip that is still being cut
        else: raise FileNotFoundError(f"the clip {name} is not there yet. Run: python3 footage/fetch.py && .venv-nx/bin/python footage/cut.py")
    i = int(t * 30 + 1e-6); i = (i % (2 * n - 2) if loop else max(0, min(i, n - 1))) if n > 1 else 0; i = 2 * n - 2 - i if i >= n else i; return _frame(name, max(0, min(i, n - 1)))
@functools.lru_cache(5000)
def _thumb(name, i):
    a = cv2.imread(f"{R}/footage/work/{name}/{i:04d}.jpg", cv2.IMREAD_REDUCED_COLOR_4)[..., ::-1]; w = 176; return u8_img(np.ascontiguousarray(cv2.resize(a, (w, max(2, int(a.shape[0] * w / a.shape[1]))), interpolation=cv2.INTER_AREA)))
def thumb(name, t):
    """a small version of a clip frame (12 pictures per second) for walls of hundreds of memories"""
    n = _count(name); i = int(t * 12) * 30 // 12 % max(n, 1); return _thumb(name, i)
def small(c, im, w, h, paint=None): k = max(w / im.width(), h / im.height()); sw, sh = w / k, h / k; c.drawImageRect(im, skia.Rect.MakeXYWH((im.width() - sw) / 2, (im.height() - sh) / 2, sw, sh), skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), SM0, paint or skia.Paint())
def still(name, mx=2200):
    """a photo (long side limited)"""
    return _still(name, mx)
@functools.lru_cache(60)
def _still(name, mx):
    p = sorted(glob.glob(f"{R}/footage/raw/{name}.*")) + sorted(glob.glob(f"{R}/footage/photos/{name}.*"))
    if not p: raise FileNotFoundError(f"the picture {name} is not there yet. Run: python3 footage/fetch.py {name}")
    p = p[0]; a = cv2.imread(p, cv2.IMREAD_COLOR)[..., ::-1]; k = min(1, mx / max(a.shape[:2])); a = cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_AREA) if k < 1 else a; return u8_img(np.ascontiguousarray(a))
def shot_panel(s, O, w, h, im, yaw=0.0, pitch=0.0, tag=None, sat=.85, gain=1.0, tint=(1, 1, 1), zoom=1.0, fx=.5, fy=.5, a=1.0, lit=1.0, dim=1.0, r=.03, blur=None, bias=0.0, over=None, gloss=1.0, edge=(.55, .70, 1.0), mir=True):
    """a glass panel with footage or a photo; tag: small text in the corner"""
    def con(c, w, h):
        cover(c, im, w, h, zoom=zoom, fx=fx, fy=fy, paint=pt(filt=grade(sat, round(gain * dim, 3), tint)))
        if tag: c.drawRect(skia.Rect.MakeXYWH(-w / 2, h / 2 - h * .30, w, h * .30), pt(shader=grad((0, h / 2 - h * .30), (0, h / 2), [(0, (0, 0, 0), 0, 1), (1, (0, 0, 0), .8, 1)]))); z = min(w * .060, h * .07); text(c, tag, -w / 2 + z * 1.1, h / 2 - z * 1.1, z, "I", 600, track=.04, paint=pt(WHITE, 1, .9 * dim))
        if over: over(c, w, h)
    return glass(s, O, w, h, yaw, pitch, con, r, a, lit * dim, blur=blur, bias=bias, gloss=gloss, edge=edge, mir=mir)
def backdrop(s, im, O, w, yaw=0.0, pitch=0.0, sat=.9, gain=1.0, tint=(1, 1, 1), add=False, a=1.0, blur=None, h=None, fx=.5, fy=.5, bias=0.0, mir=False, soft=0.0, oval=False):
    """a picture hanging freely in space (no glass); add: only its light; soft: share of the height and width that fades out, or (top, bottom, sides); oval: fades out in all directions, so that no straight edge can be seen"""
    r, u = turn(yaw, pitch); h = h or w * im.height() / im.width(); st, sb, sd = soft if isinstance(soft, tuple) else (soft,) * 3; ease = [(k / 8, (1, 1, 1), (k / 8) ** 2 * (3 - 2 * k / 8), 1) for k in range(9)]
    def go(c):
        p = pt(filt=grade(sat, gain, tint), add=add, a=a)
        if soft or oval: c.saveLayer(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), pt(add=add) if add else None); p = pt(filt=grade(sat, gain, tint), a=a)
        cover(c, im, w, h, fx=fx, fy=fy, paint=p); R_ = skia.Rect.MakeXYWH(-w / 2 - .01, -h / 2 - .01, w + .02, h + .02)
        if soft:
            for (p0, p1, k) in (((0, -h / 2), (0, -h / 2 + h * st), st), ((0, h / 2), (0, h / 2 - h * sb), sb), ((-w / 2, 0), (-w / 2 + w * sd, 0), sd), ((w / 2, 0), (w / 2 - w * sd, 0), sd)):
                if k: c.drawRect(R_, pt(mode=skia.BlendMode.kDstIn, shader=grad(p0, p1, ease)))
        if oval: m = skia.Matrix(); m.setScale(w / 2, h / 2); g = [(1 - x) ** 2 * (1 + 2 * x) for x in (0, .12, .25, .4, .55, .7, .85, 1)]; c.drawRect(R_, pt(mode=skia.BlendMode.kDstIn, shader=skia.GradientShader.MakeRadial((0, 0), 1.0, [skia.Color4f(1, 1, 1, v) for v in g], [.30 + .70 * x for x in (0, .12, .25, .4, .55, .7, .85, 1)], skia.TileMode.kClamp, 0, m)))
        if soft or oval: c.restore()
    return s.on(O, r, u, go, blur=blur, bias=bias, mir=mir)
# ------------------------------------------------------------------ the year clock: twelve months instead of twelve hours
def clock(s, O, rad=1.0, yaw=0.0, pitch=0.0, hour=0.0, minute=0.0, sec=0.0, a=1.0, lit=1.0, hand=1.0, second=True, back_=.62, blur=None, pulse=0.0, month=None, roll=0.0, yr=1.0):
    """hour, minute, sec: degrees clockwise from the top; month: lights up one month name; everything has real depth"""
    r, u = turn(yaw, pitch); n = np.cross(r, u); O = np.asarray(O, float); c_, s_ = math.cos(math.radians(roll)), math.sin(math.radians(roll)); r, u = r * c_ - u * s_, u * c_ + r * s_; n = -n if n @ (s.c.loc[0] - O) < 0 else n; Q = rad; on = lambda z, fn, **k: s.on(O + n * z * Q, r, u, fn, blur=blur, bias=-z * 2e-3, **k); px = lambda w: max(w * Q, 1.0 / s.px(s.depth(O)))
    def face(c):
        c.drawCircle(0, 0, Q, pt(shader=rgrad((0, 0), Q, [(0, (.010, .016, .034), back_ * a, 1), (.70, (.006, .009, .018), back_ * a, 1), (1, (.002, .003, .006), min(1, back_ * 1.35) * a, 1)])))
        c.drawCircle(0, 0, Q * .985, pt(add=True, shader=rgrad((0, 0), Q, [(0, HOT, .05 * a * (1 + 4 * pulse), 1.0), (.8, HOT, .006 * a * (1 + 4 * pulse), 1), (1, HOT, .0, 1)])))
    def rim(k, w, e):
        def go(c):
            g = [(0, (.75, .85, 1), 1, 1.5 * lit * e), (.18, (.22, .28, .40), 1, .5 * lit * e), (.42, (.05, .07, .11), 1, .5 * lit * e), (.60, (.38, .46, .62), 1, .8 * lit * e), (.80, (.06, .08, .12), 1, .5 * lit * e), (1, (.55, .65, .85), 1, 1.0 * lit * e)]; c.drawCircle(0, 0, Q * k, pt(stroke=Q * w, a=a, shader=grad((-Q * .8, -Q), (Q * .8, Q), g)))
        return go
    def ticks(c):
        for i in range(60):
            c.save(); c.rotate(i * 6); big = i % 5 == 0; w, l = (.014, .085) if big else (.0055, .040); c.drawRect(skia.Rect.MakeXYWH(-px(w) / 2, -Q * .935, px(w), Q * l), pt((.80, .88, 1), a * (1 if big else .55), (1.25 if big else .7) * lit)); c.restore()
    def names(c):
        for i, m in enumerate(MONTHS):
            an = math.radians((i + 1) * 30); x, y = math.sin(an) * Q * .735, -math.cos(an) * Q * .735; on_ = month is not None and month % 12 == i; text(c, m, x, y + Q * .034, Q * .096, "A", 800 if on_ else 600, 112, .02, "c", pt(HOT if on_ else (.72, .80, .95), a, (2.6 if on_ else .62) * lit))
        text(c, "2026", 0, Q * .36, Q * .12, "A", 500, 120, .10, "c", pt((.50, .58, .72), a * .9 * yr, .55 * lit))
    def bar(an, l, w, tail, col, k, tip=.5):
        def go(c): c.save(); c.rotate(an); p = skia.Path(); p.moveTo(-Q * w / 2, Q * tail); p.lineTo(-Q * w / 2 * 1.0, -Q * l * .82); p.lineTo(-Q * w / 2 * tip, -Q * l); p.lineTo(Q * w / 2 * tip, -Q * l); p.lineTo(Q * w / 2, -Q * l * .82); p.lineTo(Q * w / 2, Q * tail); p.close(); c.drawPath(p, pt(a=a, shader=grad((-Q * w / 2, 0), (Q * w / 2, 0), [(0, col, 1, k * 1.25), (.46, col, 1, k * .8), (.50, col, 1, k * .30), (1, col, 1, k * .55)]))); c.restore()
        return go
    def shade(an, l, w, d): return lambda c: (c.save(), c.translate(Q * d, Q * d * 1.3), c.rotate(an), c.drawRect(skia.Rect.MakeXYWH(-Q * w / 2, -Q * l, Q * w, Q * l * 1.12), pt((0, 0, 0), .55 * a, blur=Q * .018)), c.restore())
    on(-.05, rim(1.02, .035, .35)); on(-.045, face); on(-.03, rim(1.012, .030, .6)); on(0, rim(1.0, .050, 1.0)); on(.004, rim(.955, .008, .8)); on(.006, ticks); on(.010, names)
    if hand: on(.012, shade(hour, .50, .05, .022)); on(.013, shade(minute, .78, .035, .03)); on(.050, bar(hour, .50, .050, .10, (.80, .87, 1), 1.0 * lit)); on(.066, bar(minute, .78, .034, .12, (.80, .87, 1), 1.1 * lit))
    if second:
        on(.014, shade(sec, .90, .016, .042)); on(.090, lambda c: (c.save(), c.rotate(sec), c.drawRect(skia.Rect.MakeXYWH(-Q * .05, -Q * .90, Q * .10, Q * 1.12), pt(HOT, .30 * a, 1.6, add=True, blur=Q * .035)), c.restore())); on(.091, bar(sec, .90, .017, .22, HOT, 3.0, .55)); on(.093, lambda c: (c.drawCircle(0, 0, Q * .040, pt(HOT, a, 2.2)), c.drawCircle(0, 0, Q * .016, pt((.02, .02, .03), a))))
    return s
# ------------------------------------------------------------------ confetti: every piece is a small rotating rectangle with its own place in space
@functools.lru_cache(8)
def _conf(n, seed): r = np.random.default_rng(seed); return r.random((n, 3)), r.normal(size=(n, 3)), r.random((n, 4)), r.random((n, 3))
CONF = np.array([HOT, (.85, .85, .88), (.10, .14, .24), (.75, .02, .03), (.95, .62, .22), (.45, .52, .65)], float)
def confetti(s, t, n=240, seed=3, box=((-2.6, 2.6), (-1.6, 3.5), (0, 4.4)), size=(.020, .034), fall=.75, split=None, k=1.0, key=(-.4, -.5, .8), up=0.0, a=1.0, avoid=None):
    """split: list of depths that cut the cloud into groups, so some pieces are in front of NEXUS and some behind"""
    p, v, q, w = _conf(n, seed); b = np.array(box, float); L = b[:, 1] - b[:, 0]; z = (p[:, 2] * L[2] - (fall * (.6 + .8 * q[:, 0])) * t + up * t) % L[2]; pos = np.stack([b[0, 0] + p[:, 0] * L[0] + .10 * np.sin(2.1 * t * (.6 + q[:, 1]) + 6.28 * q[:, 2]), b[1, 0] + p[:, 1] * L[1] + .08 * np.cos(1.7 * t * (.6 + q[:, 2]) + 6.28 * q[:, 1]), b[2, 0] + z], 1); ax = nrm(v); an = 360 * (w[:, 0] + t * (.5 + 1.4 * w[:, 1])); Rm = np.stack([np.eye(3)] * n)
    K = np.zeros((n, 3, 3)); K[:, 0, 1], K[:, 0, 2], K[:, 1, 0], K[:, 1, 2], K[:, 2, 0], K[:, 2, 1] = -ax[:, 2], ax[:, 1], ax[:, 2], -ax[:, 0], -ax[:, 1], ax[:, 0]; A_ = np.radians(an)[:, None, None]; Rm = Rm + np.sin(A_) * K + (1 - np.cos(A_)) * (K @ K); sz = (.6 + .8 * w[:, 2])[:, None]; U, V_ = Rm[:, :, 0] * size[0] * sz, Rm[:, :, 1] * size[1] * sz; N = Rm[:, :, 2]; C = np.stack([pos - U - V_, pos + U - V_, pos + U + V_, pos - U + V_], 1); P, Z = s.c.project(C, 0); d = Z.mean(1); ok = Z.min(1) > .12; l = np.abs(N @ nrm(np.array(key, float))); col = CONF[(q[:, 3] * len(CONF)).astype(int)] * (.18 + 1.1 * l[:, None]) * k; sp = np.clip(l - .93, 0, 1)[:, None] * 22 * k; col = col + sp; av = np.ones(n); cuts = [0] + sorted(split or [3.0]) + [1e3]
    for q_, r_ in avoid or ():                                                        # nothing may fly in front of his face
        x0, y0, z0 = s.xy(q_); e = np.hypot(P[..., 0].mean(1) - x0, P[..., 1].mean(1) - y0) / (s.px(z0) * r_); av = np.where(d < z0, av * np.clip((e - 1) / .45, 0, 1), av)
    ok = ok & (av > .01)
    for j in range(len(cuts) - 1):
        m = np.where(ok & (d >= cuts[j]) & (d < cuts[j + 1]))[0]
        if not len(m): continue
        for bn in np.array_split(m[np.argsort(-d[m])], max(1, len(m) // 50)):
            def go(c, bn=bn):
                for i in bn: p_ = skia.Path(); p_.addPoly([skia.Point(float(x), float(y)) for x, y in P[i]], True); c.drawPath(p_, pt(tuple(col[i]), a * float(av[i])))
            s.add(float(d[bn].mean()), go, None, False)
    return s
def sparks(s, base, O, t, n=220, seed=1, sp=2.2, life=1.0, col=(1, .55, .22), k=6.0, g=2.2, size=.006):
    """a burst of glowing points; t seconds after the start"""
    if t < 0 or t > life * 1.6: return base
    r = np.random.default_rng(seed); d = nrm(r.normal(size=(n, 3))) * (sp * (.35 + .65 * r.random((n, 1)) ** .5)); lf = life * (.5 + r.random(n)); u = t / lf; p = np.asarray(O, float) + d * (1 - np.exp(-2.2 * t)) / 2.2 + np.array([0, 0, -g * t * t / 2]); q, z = s.c.project(p, 0); m = (z > .1) & (u < 1); q, z, u_ = q[m], z[m], u[m]; A = np.zeros_like(base); _splat(A, q[:, 0].astype(float), q[:, 1].astype(float), np.maximum(size * s.f / z, .7).astype(float), np.repeat(np.array(col, float)[None], len(q), 0), (k * (1 - u_) ** 1.5).astype(float) * np.maximum(size * s.f / z, .7) ** 2 * .5); return base + A
from stage import _splat
# ------------------------------------------------------------------ type in space
def extrude(s, txt, O, size, yaw=0.0, pitch=0.0, deep=.08, col=WHITE, k=1.0, side=(.10, .12, .17), wght=900, wdth=110, track=-.02, al="c", a=1.0, n=9, blur=None, bias=0.0, per=None, fam="A", edge=None, mir=True):
    """solid letters: slices from back to front; the front catches the light"""
    r, u = turn(yaw, pitch); nn = np.cross(r, u); O = np.asarray(O, float); nn = nn if nn @ (s.c.loc[0] - O) > 0 else -nn
    for i in range(n if a > .98 else 0):
        z = -deep * (1 - i / n); g = .35 + .65 * i / n; s.on(O + nn * z, r, u, lambda c, g=g: text(c, txt, 0, size * .36, size, fam, wght, wdth, track, al, pt(side, 1, g * k), per), blur=blur, bias=bias + (1 - i / n) * 1e-3 * 4, mir=mir)
    def front(c):
        p = pt(a=a, shader=grad((0, -size * .5), (0, size * .5), [(0, col, 1, 1.25 * k), (.55, col, 1, .92 * k), (1, col, 1, .62 * k)])); text(c, txt, 0, size * .36, size, fam, wght, wdth, track, al, p, per)
        if edge: text(c, txt, 0, size * .36, size, fam, wght, wdth, track, al, pt(edge, .9 * a, 1.4 * k, stroke=max(.6 / (s.px(s.depth(O)) * size / 100), .5)), per)
    return s.on(O, r, u, front, blur=blur, bias=bias, mir=mir)
def rise(t, i, n, gap=.028, d=.55, dy=.9, rot=0):
    """letters come up one after the other and settle"""
    x = t - i * gap; e = float(spring(x, 2.6, .62)) if x > 0 else 0.0; return 0.0, (1 - e) * dy, 1.0, (1 - min(e, 1)) * rot, float(ss(0, .10, x))
def label(s, O, head, sub=None, size=.07, yaw=0.0, pitch=0.0, al="l", a=1.0, t=9.0, col=WHITE, k=1.0, bar=True, blur=None, bias=-.05, red=None, wdth=105):
    """a label in space: strong line, quiet line, small red mark"""
    r, u = turn(yaw, pitch); e = float(expo(0, .55, t)); 
    if a * e <= .004: return s
    def go(c):
        m = size * .42 if al != "c" else 0
        if bar and al != "c": c.drawRect(skia.Rect.MakeXYWH((-size * .17 if al == "l" else 0), -size * .78 * e, size * .17, size * (.92 + (.72 if sub else 0)) * e), pt(HOT, a, 2.4))
        x = m if al == "l" else -m if al == "r" else 0; text(c, head, x, 0, size, "A", 800, wdth, .0, al, pt(red or col, a * e, 1.15 * k), lambda i, n: (0, (1 - float(expo(0, .5, t - i * .012))) * size * .5, 1, 0, float(ss(0, .2, t - i * .012))))
        if sub:
            for j, l in enumerate(sub.split("\n")): text(c, l, x, size * (.66 + .56 * j), size * .46, "I", 500, track=.01, al=al, paint=pt((.62, .70, .84), a * float(ss(.12, .5, t)), 1.0 * k))
    return s.on(O, r, u, go, blur=blur, bias=bias, mir=False)
def ui_text(c, x, y, txt, size, col=WHITE, a=1.0, wght=600, al="l", track=0.0, k=1.0, fam="I", wdth=100): return text(c, txt, x, y, size, fam, wght, wdth, track, al, pt(col, a, k))
def hud(s, fn, a=1.0): return s.add(.031, lambda c: (c.save(), c.scale(s.W / 1080, s.H / 1920), fn(c), c.restore()), 0.0, False)
def source(s, txt, a=1.0, y=188, bed=0.0):
    """small source line at the top, in the calm zone of every platform"""
    return hud(s, lambda c: (c.drawRect(skia.Rect.MakeXYWH(-20, 0, 1120, 330), pt(shader=grad((0, 0), (0, 330), [(0, (.002, .003, .006), .50 * a, 1), (.55, (.002, .003, .006), .38 * a, 1), (1, (.002, .003, .006), 0, 1)]))), c.drawRRect(rrect(48, y - 34, 56 + text_w(txt, 24, "I", 600, 100, .01), 52, 12), pt((.004, .005, .010), bed * a)) if bed else None, c.drawRect(skia.Rect.MakeXYWH(64, y - 17, 4, 21), pt(HOT, a, 1.8)), text(c, txt, 80, y, 24, "I", 600, track=.01, paint=pt((.74, .81, .93), a * .95, 1.0)))) if a > .01 else s
# ------------------------------------------------------------------ the year as a giant number made of memories
@functools.lru_cache(8)
def digit_cells(txt="20\n26", cols=34, wdth=96, wght=900, cell=1.5):
    """centres of cells that fill the digits (x right, z up, height of the whole block = 1)"""
    L = txt.split("\n"); H = 900; im = np.zeros((H * len(L), 1200), np.uint8)
    for i, l in enumerate(L): A = np.zeros((H, 1200, 4), np.uint8); S = skia.Surface.MakeRasterDirect(skia.ImageInfo.MakeN32Premul(1200, H), A, 4800); c = S.getCanvas(); text(c, l, 600, H * .93, 1150, "A", wght, wdth, -.03, "c", pt()); del c, S; im[i * H:(i + 1) * H] = A[..., 3]
    ys, xs = np.where(im > 99); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max(); im = im[y0:y1 + 1, x0:x1 + 1]; h, w = im.shape; cw = w / cols; ch = cw / cell; rows = int(round(h / ch)); ch = h / rows; o = []
    for j in range(rows):
        for i in range(cols):
            f = im[int(j * ch):int((j + 1) * ch), int(i * cw):int((i + 1) * cw)].mean() / 255
            if f > .46: o.append(((i + .5) * cw / h - w / h / 2, .5 - (j + .5) * ch / h, f))
    return np.array(o), cw / h, ch / h
# ------------------------------------------------------------------ NEXUS (pictures rendered with Cycles, linear light, transparent)
def exr(p): return look.read(p) if os.path.exists(p) else None
@functools.lru_cache(12)
def _perf(name): p = f"{R}/renders/perf/{name}.npz"; d = np.load(p) if os.path.exists(p) else None; return None if d is None else {k: d[k] for k in ("head", "cam_loc", "cam_R", "cam_lens")}
def soften(x, folder, i, b):
    """for pictures whose folder holds a file called soften: there the glow of his eyes did not turn with his head and was too strong where the hood came close to it. Limits pure red highlights on the cloth around his head."""
    d = _perf(os.path.basename(folder.rstrip("/")))
    if d is None or i >= len(d["head"]): return x
    L, M, f = d["cam_loc"][i], d["cam_R"][i], 54.4 * d["cam_lens"][i]; v = d["head"][i] + [0, 0, .13] - L; z = v @ M[2]; q = x.shape[1] / max(b[2] - b[0], 1); cx, cy, m = (540 + f * (v @ M[0]) / z - b[0]) * q, (960 - f * (v @ M[1]) / z - b[1]) * q, f / z * q
    yy, xx = np.ogrid[:x.shape[0], :x.shape[1]]; r, g = x[..., 0], x[..., 1]; near = np.clip((.34 - np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / m) / .10, 0, 1); w = near * np.clip((.024 - g / np.maximum(r, 1e-4)) / .010, 0, 1); c = (near > 0) & (x[..., 3] > .9) & (r > .04); k = float(np.clip(1.3 * np.median(r[c]), .26, .46)) if c.sum() > 50 else .46          # his brows and eyes hold more green than the spot and stay as they are
    e = np.maximum(r - k, 0); x = x.copy(); x[..., 0] = r - w * (e - .30 * k * (1 - np.exp(-e / (.75 * k)))); return x
def nexus(s, folder, i, depth, a=1.0, gain=1.0, tint=None, shadow=True, blur=None, box=None):
    """puts a rendered frame on the stage; folder holds <frame>.npy or .exr and box.npz with the crop of every frame"""
    p = f"{folder}/{i:05d}.exr"; x = exr(p)
    if x is None: return s
    b = np.load(f"{folder}/box.npz")["b"][i] if os.path.exists(f"{folder}/box.npz") else None; x = x * gain if gain != 1 else x; k = s.W / 1080
    if b is not None and os.path.exists(f"{folder}/soften"): x = soften(x, folder, i, b)
    if tint is not None: x[..., :3] *= np.array(tint, np.float32)
    x0, y0, x1, y1 = (0, 0, 1080, 1920) if b is None else b; return s.layer(depth, arr_img(x), x0 * k, y0 * k, (x1 - x0) * k, (y1 - y0) * k, a=a, blur=blur)
