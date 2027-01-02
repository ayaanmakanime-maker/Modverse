"""The stage: everything around NEXUS is drawn here, in real 3D perspective, in linear light with values above 1 for things that glow.
One Stage = one picture. Items are added with their place in space, sorted by distance, drawn with Skia (crisp vector text and images on any plane),
blurred by their distance from the focus like a real lens, mirrored in the floor, and finished with glow, film curve and grain.
Coordinates: metres, z up (the same world as Blender). On a plane: x to the right, y DOWN, in metres."""
import math, functools, os, numpy as np, skia, cv2, numba as nb
import look
from cam import Cam, nrm, ss, s5
cv2.setNumThreads(1); R = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
LIN, SRGB = skia.ColorSpace.MakeSRGBLinear(), skia.ColorSpace.MakeSRGB(); F16, PRE = skia.ColorType.kRGBA_F16_ColorType, skia.AlphaType.kPremul_AlphaType
SMP = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear); SM0 = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kNone)
# ------------------------------------------------------------------ colours (palette of the channel), linear light
def hx(h): return tuple(float(x) for x in look.hexlin(h))
INK, RED, DEEP, WHITE, STEEL, NAVY = hx("#08090D"), hx("#E01525"), hx("#550812"), hx("#F2F2F2"), hx("#8294AA"), hx("#0C1524")
HOT = (1.0, .022, .030); AMBER, SAFFRON, GREEN = hx("#FFB25E"), hx("#FF9933"), hx("#138808")
def c4(c, a=1.0, k=1.0): c = hx(c) if isinstance(c, str) else c; return skia.Color4f(float(c[0] * k), float(c[1] * k), float(c[2] * k), float(a))
MOD = skia.BlendMode.kModulate
@functools.lru_cache(600)
def gainf(k, a=1.0): return skia.ColorFilters.Blend(skia.Color4f(k / a, k / a, k / a, a), LIN, MOD)           # multiplies light without clipping at 1 (Skia's matrix filter and 'plus' mode both clip)
ADD = gainf(1.0, 1e-3)                                                                                        # light that is added: colour stays, alpha goes to (almost) zero
def pt(c=WHITE, a=1.0, k=1.0, **kw):
    """paint; k: brightness (may be above 1); add: adds light; stroke, cap, shader, blur (metres or pixels of the plane), filt (colour filter)"""
    p = skia.Paint(AntiAlias=True); p.setColor4f(c4(c, a, k), LIN)
    if "stroke" in kw: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(kw["stroke"]); p.setStrokeCap(kw.get("cap", skia.Paint.kButt_Cap)); p.setStrokeJoin(skia.Paint.kRound_Join)
    if "mode" in kw: p.setBlendMode(kw["mode"])
    if "shader" in kw: p.setColor4f(skia.Color4f(0, 0, 0, a), None); p.setShader(kw["shader"])
    if kw.get("blur", 0) > 0: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, kw["blur"]))
    f = kw.get("filt"); f = skia.ColorFilters.Compose(ADD, f) if f and kw.get("add") else ADD if kw.get("add") else f
    if f: p.setColorFilter(f)
    return p
def _stops(stops): g = max(max(max(c if not isinstance(c, str) else hx(c)) * k for _, c, a, k in stops), 1e-6); e = lambda c, a, k: skia.ColorSetARGB(int(round(min(max(a, 0), 1) * 255)), *[int(round(min(max(float(look.srgb(np.float32(x * k / g))), 0), 1) * 255)) for x in (hx(c) if isinstance(c, str) else c)]); return [e(c, a, k) for _, c, a, k in stops], [float(s[0]) for s in stops], g
def _fixa(st):
    """a stop with alpha 0 takes the colour of its neighbour, so fades do not turn grey"""
    st = [list(q) for q in st]; n = len(st)
    for i, q in enumerate(st):
        if q[2] <= 0: j = min((j for j in range(n) if st[j][2] > 0), key=lambda j: abs(j - i), default=None); q[1], q[3] = (st[j][1], st[j][3]) if j is not None else (q[1], q[3])
    return st
def grad(p0, p1, stops): c, q, g = _stops(_fixa(stops)); s = skia.GradientShader.MakeLinear([skia.Point(*map(float, p0)), skia.Point(*map(float, p1))], c, q); return s if abs(g - 1) < 1e-3 else s.makeWithColorFilter(gainf(round(g, 4)))
def rgrad(c, r, stops): k, q, g = _stops(_fixa(stops)); s = skia.GradientShader.MakeRadial(skia.Point(*map(float, c)), float(r), k, q); return s if abs(g - 1) < 1e-3 else s.makeWithColorFilter(gainf(round(g, 4)))
# ------------------------------------------------------------------ type
_ff = {"A": skia.Typeface.MakeFromFile(f"{R}/assets/fonts/archivo-Archivo.ttf"), "I": skia.Typeface.MakeFromFile(f"{R}/assets/fonts/inter-Inter.ttf")}
@functools.lru_cache(200)
def face(fam="A", wght=800, wdth=100):
    """Archivo (A) for display, Inter (I) for labels and captions; weight and width are free"""
    V_ = skia.FontArguments.VariationPosition; ax = lambda t: int.from_bytes(t.encode(), "big"); d = dict(wght=wght, wdth=wdth) if fam == "A" else dict(opsz=24, wght=wght)
    cs = [V_.Coordinate(ax(k), float(v)) for k, v in d.items()]; co = V_.Coordinates(cs); vp = V_(co); a = skia.FontArguments(); a = a.setVariationDesignPosition(vp); r = _ff[fam].makeClone(a); _keep.append((cs, co, vp, a)); return r          # the objects must stay alive, otherwise the font falls back to its default weight
_keep = []
def font(size, fam="A", wght=800, wdth=100): f = skia.Font(face(fam, int(wght), round(float(wdth), 1)), float(size)); f.setSubpixel(True); f.setEdging(skia.Font.Edging.kAntiAlias); f.setLinearMetrics(True); f.setHinting(skia.FontHinting.kNone); return f
@functools.lru_cache(4000)
def glyphs(txt, fam, wght, wdth, track):
    """outline of a text at size 100 with its width; letters one by one so spacing can be set"""
    if not txt: return [], 0.0
    f = font(100, fam, wght, wdth); x = 0.0; o = []; g = f.textToGlyphs(txt); w = f.getWidths(g); ps = f.getPaths(g)
    for a, b in zip(w, ps): o.append((b, x, a)); x += a + track * 100
    return o, x - track * 100
def text_w(txt, size, fam="A", wght=800, wdth=100, track=0.0): return glyphs(txt, fam, int(wght), round(float(wdth), 1), round(track, 4))[1] * size / 100
def text(c, txt, x, y, size, fam="A", wght=800, wdth=100, track=0.0, al="l", paint=None, per=None):
    """text with its baseline at (x, y); al: l c r; per(i, n) -> (dx, dy, scale, rot, alpha) moves single letters"""
    g, w = glyphs(txt, fam, int(wght), round(float(wdth), 1), round(track, 4)); k = size / 100; w *= k; x = x - (w / 2 if al == "c" else w if al == "r" else 0); paint = paint or pt(); n = len(g)
    for i, (p, gx, gw) in enumerate(g):
        if p is None or p.isEmpty(): continue
        c.save(); c.translate(x + gx * k, y)
        if per:
            dx, dy, sc, ro, al_ = per(i, n)
            if al_ <= .003: c.restore(); continue
            c.translate(dx + gw * k / 2, dy - size * .35); c.rotate(ro); c.scale(sc, sc); c.translate(-gw * k / 2, size * .35); q = skia.Paint(paint); q.setAlphaf(paint.getAlphaf() * min(al_, 1))
        else: q = paint
        c.scale(k, k); c.drawPath(p, q); c.restore()
    return w
# ------------------------------------------------------------------ pictures
@functools.lru_cache(260)
def _img(path): im = skia.Image.open(path); return im.makeRasterImage(skia.Image.kAllow_CachingHint) if hasattr(im, "makeRasterImage") else im
def img(path): return _img(path if path.startswith("/") else f"{R}/{path}")
def arr_img(a):
    """float array (h, w, 3 or 4), premultiplied linear light -> skia image"""
    if a.shape[2] == 3: a = np.dstack([a, np.ones(a.shape[:2], a.dtype)])
    b = np.ascontiguousarray(a.astype(np.float16)); return skia.Image.fromarray(b, F16, PRE, LIN)
def u8_img(a): b = np.ascontiguousarray(a if a.shape[2] == 4 else np.dstack([a, np.full(a.shape[:2], 255, np.uint8)])); return skia.Image.fromarray(b, skia.ColorType.kRGBA_8888_ColorType, skia.AlphaType.kUnpremul_AlphaType, SRGB)
@functools.lru_cache(300)
def grade(sat=1.0, gain=1.0, tint=(1, 1, 1), lift=0.0):
    """colour change in linear light: saturation and tint (clipped at 1), then brightness (not clipped)"""
    l = np.array([.2126, .7152, .0722]); M = np.eye(3) * sat + (1 - sat) * np.tile(l, (3, 1)); M = M * np.array(tint)[:, None]; m = np.zeros(20)
    for i in range(3): m[i * 5:i * 5 + 3] = M[i]; m[i * 5 + 4] = lift
    m[18] = 1; f = skia.ColorFilters.Matrix(m.tolist()); return f if gain == 1 else skia.ColorFilters.Compose(gainf(round(float(gain), 3)), f)
def cover(c, im, w, h, x=None, y=None, zoom=1.0, fx=.5, fy=.5, paint=None, r=0.0):
    """fills a w x h window (top left at x, y; default: centred) with a picture, keeping its shape; fx, fy: which part stays visible"""
    x = -w / 2 if x is None else x; y = -h / 2 if y is None else y; k = max(w / im.width(), h / im.height()) * zoom; sw, sh = w / k, h / k; sx, sy = (im.width() - sw) * fx, (im.height() - sh) * fy; c.save(); rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r)
    c.clipRRect(rr, True); c.drawImageRect(im, skia.Rect.MakeXYWH(sx, sy, sw, sh), skia.Rect.MakeXYWH(x, y, w, h), SMP, paint or skia.Paint()); c.restore()
def rrect(x, y, w, h, r): return skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r)
# ------------------------------------------------------------------ the stage
BINS = (0, 2.0, 3.4, 5.6, 9, 15, 25, 42)
@functools.lru_cache(64)
def disc(r):
    """round lens blur"""
    n = int(math.ceil(r)); y, x = np.mgrid[-n:n + 1, -n:n + 1]; d = np.hypot(x, y); k = np.clip(r + .5 - d, 0, 1) * (1 + .35 * (d / max(r, 1)) ** 2); return (k / k.sum()).astype(np.float32)
class Stage:
    def __init__(s, loc, look_, lens=50, roll=0.0, W=1080, H=1920, t=0.0, focus=None, fstop=0.0, bg=(0, 0, 0), fog=0.0, fogc=(.0016, .0024, .0045)):
        """focus: distance in metres; fstop: strength of the lens blur (0 = all sharp; 1 = portrait lens)"""
        s.c = Cam(loc, look_, lens, roll, W, H, 1); s.W, s.H, s.t, s.focus, s.fs, s.bg, s.fog, s.fogc = W, H, t, focus, fstop, bg, fog, fogc; s.items = []; f = s.c.f(0); r, u, n = s.c.R[0]; L = s.c.loc[0]; K = np.array([W / 2 * n + f * r, H / 2 * n - f * u, n * 0, n]); s.P = np.c_[K, -K @ L]; s.P[2] = [0, 0, 0, 0]; s.f = f; s.mirror = False
    def depth(s, p): return float((np.asarray(p, float) - s.c.loc[0]) @ s.c.R[0][2])
    def xy(s, p): q = s.P[[0, 1, 3], :3] @ np.asarray(p, float) + s.P[[0, 1, 3], 3]; return q[0] / q[2], q[1] / q[2], q[2]
    def px(s, d): return s.f / max(d, 1e-3)                              # pixels per metre at a distance
    def coc(s, d): return 0.0 if not s.focus or not s.fs else abs(1 / max(d, .05) - 1 / s.focus) * s.f * .016 * s.fs * (s.H / 1920) ** 0
    def add(s, d, fn, blur=None, mir=True): s.items.append((d if np.isscalar(d) else s.depth(d), len(s.items), fn, blur, mir)); return s
    def plane(s, c, O, right, up, k=1.0):
        """makes the canvas draw on a plane in space (x to the right, y down, metres / k)"""
        U, V_ = np.asarray(right, float) / k, -np.asarray(up, float) / k; O = np.asarray(O, float); P = s.P[[0, 1, 3]]
        if s.mirror: O, U, V_ = O * [1, 1, -1], U * [1, 1, -1], V_ * [1, 1, -1]
        M = np.stack([P[:, :3] @ U, P[:, :3] @ V_, P[:, :3] @ O + P[:, 3]], 1); c.concat(skia.Matrix.MakeAll(*[float(x) for x in M.ravel()]))
    def on(s, O, right, up, fn, k=1.0, blur=None, bias=0.0, mir=True):
        """adds a drawing fn(canvas) on a plane in space; k: design units per metre"""
        O = np.asarray(O, float); d = s.depth(O)
        if d < .03: return s
        def go(c): c.save(); s.plane(c, O, right, up, k); fn(c); c.restore()
        return s.add(d + bias, go, blur, mir)
    def face_cam(s): return s.c.R[0][0], s.c.R[0][1]
    def layer(s, d, im, x, y, w=None, h=None, blur=0.0, a=1.0, mir=None):
        """a finished picture in screen space (NEXUS, effects) at a distance"""
        def go(c):
            p = skia.Paint(); p.setAlphaf(a)
            c.drawImageRect(im, skia.Rect.MakeWH(im.width(), im.height()), skia.Rect.MakeXYWH(x, y, w or im.width(), h or im.height()), SM0, p)
        return s.add(d, go, blur, False)
    def _draw(s, items, scale=1.0):
        W, H = int(round(s.W * scale)), int(round(s.H * scale)); A = np.zeros((H, W, 4), np.float16); info = skia.ImageInfo.Make(W, H, F16, PRE, LIN); S = skia.Surface.MakeRasterDirect(info, A, W * 8); m = S.getCanvas(); m.clear(skia.Color4f(*s.bg, 1.0) if not s.mirror else skia.Color4f(0, 0, 0, 0)); m.scale(scale, scale); run = []
        def flush():
            if not run: return
            cc = run[0][0]
            if cc < 1.3:
                for _, fn in run: fn(m)
            else:
                q = 1 if cc * scale < 3 else 2 if cc * scale < 6 else 4 if cc * scale < 16 else 8; w, h = max(2, W // q), max(2, H // q); B = np.zeros((h, w, 4), np.float16); T = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(w, h, F16, PRE, LIN), B, w * 8); k = T.getCanvas(); k.clear(skia.Color4f(0, 0, 0, 0)); k.scale(w / s.W, h / s.H)
                for _, fn in run: fn(k)
                T.flushAndSubmit() if hasattr(T, "flushAndSubmit") else None; f = cv2.filter2D(B.astype(np.float32), -1, disc(round(cc * scale / q, 1)), borderType=cv2.BORDER_REPLICATE); im = arr_img(f); m.save(); m.resetMatrix(); m.drawImageRect(im, skia.Rect.MakeWH(w, h), skia.Rect.MakeWH(W, H), SM0, skia.Paint()); m.restore()
            run.clear()
        for d, _, fn, bl, mr in sorted(items, key=lambda q: (-q[0], q[1])):
            cc = s.coc(d) if bl is None else bl; cc = 0 if cc < 1.3 else min(BINS[1:], key=lambda b: abs(math.log(b / cc)))
            if run and run[0][0] != cc: flush()
            run.append((cc, fn))
        flush(); del m; return A.astype(np.float32)
    def reflection(s, k=.30, rough=5.0, scale=.34):
        """the floor mirrors everything that stands on it; rougher and weaker towards the viewer"""
        it = [q for q in s.items if q[4]]
        if not it or s.c.loc[0][2] < .02: return None
        s.mirror = True; A = s._draw(it, scale); s.mirror = False; h, w = A.shape[:2]; A = cv2.GaussianBlur(A, (0, 0), rough * scale * .8, sigmaY=rough * scale * 2.6); y, x = np.mgrid[0:h, 0:w].astype(np.float32); D = s.c.scaled(scale).ray(x + .5, y + .5, 0); dz = D[..., 2]; on = np.clip(-dz * 120, 0, 1); fr = .10 + .90 * (1 - np.clip(-dz, 0, 1)) ** 3; dist = np.where(dz < -1e-4, s.c.loc[0][2] / np.maximum(-dz, 1e-4), 1e3); A = A * (on * fr * k * np.exp(-dist / 34))[..., None]; return cv2.resize(A, (s.W, s.H), interpolation=cv2.INTER_LINEAR)
    def render(s, floor=None, rough=5.0, glow=None):
        """linear picture (h, w, 3); floor: strength of the mirror floor or None; glow: [(x, y, colour, radius m)] light pools on the floor"""
        back = [q for q in s.items if q[0] > 60]; A = s._draw(back)[..., :3] if floor is not None else s._draw(s.items)[..., :3]
        if floor is not None:
            G = s.ground(glow or []); Rf = s.reflection(floor, rough); A = np.where(G[1][..., None] > 0, G[0], A); A = A + (Rf[..., :3] if Rf is not None else 0); bg = s.bg; s.bg = (0, 0, 0); T = Stage.__new__(Stage); T.__dict__.update(s.__dict__); T.mirror = False; B = s._over([q for q in s.items if q[0] <= 60], A); s.bg = bg; A = B
        return A
    def _over(s, items, base):
        """draws the items over an existing picture"""
        im = arr_img(base); return s._draw([(1e6, -1, lambda c: c.drawImage(im, 0, 0), 0.0, False)] + items)[..., :3]
    def ground(s, glow):
        h, w = s.H // 4, s.W // 4; y, x = np.mgrid[0:h, 0:w].astype(np.float32); D = s.c.scaled(.25).ray(x + .5, y + .5, 0); dz = D[..., 2]; m = dz < -1e-3; k = np.where(m, s.c.loc[0][2] / np.maximum(-dz, 1e-3), 0); P = s.c.loc[0] + D * k[..., None]; o = np.zeros((h, w, 3), np.float32) + np.array([.0011, .0014, .0021], np.float32)
        for gx, gy, col, r in glow: q = (P[..., 0] - gx) ** 2 + (P[..., 1] - gy) ** 2; o += (1 / (1 + q / (r * r)) ** 2)[..., None] * np.array(col, np.float32)
        o *= np.exp(-k / 30)[..., None]; M = cv2.resize(np.clip(-dz * 400, 0, 1).astype(np.float32), (s.W, s.H)); return cv2.resize(o, (s.W, s.H)) * M[..., None], M
# ------------------------------------------------------------------ building blocks
UP = np.array([0, 0, 1.0])
def turn(yaw, pitch=0.0):
    """right and up vectors of a panel; yaw 0 faces the viewer at -y, positive turns it towards +x"""
    a, b = math.radians(yaw), math.radians(pitch); r = np.array([math.cos(a), math.sin(a), 0]); n = np.array([math.sin(a), -math.cos(a), 0]); return r, UP * math.cos(b) + n * math.sin(b)
def glass(s, O, w, h, yaw=0.0, pitch=0.0, content=None, r=.035, a=1.0, lit=1.0, edge=(.55, .70, 1.0), thick=.022, fill=.50, k=1.0, blur=None, bias=0.0, gloss=1.0, mir=True):
    """a slab of dark glass; content(canvas, w, h) draws inside, origin in the middle, metres, y down"""
    R_, U_ = turn(yaw, pitch); N = np.cross(R_, U_); N = -N if (s.c.loc[0] - O) @ N < 0 else N; O = np.asarray(O, float); front = (s.c.loc[0] - O) @ np.cross(R_, U_) > 0
    if a <= .004: return s
    def back(c): c.drawRRect(rrect(-w / 2, -h / 2, w, h, r), pt(edge, .30 * a, .55 * lit, stroke=max(.0045, 1.1 / s.px(s.depth(O)))))
    def body(c):
        q = rrect(-w / 2, -h / 2, w, h, r); c.drawRRect(q, pt((.0035, .0052, .0095), fill * a))
        if content is not None:
            if a < .995: c.saveLayerAlpha(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), int(a * 255))
            c.save(); c.clipRRect(q, True); content(c, w, h); c.restore()
            if a < .995: c.restore()
        if gloss: c.save(); c.clipRRect(q, True); c.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), pt(add=True, shader=grad((-w / 2, -h / 2), (w * .12, h * .30), [(0, (.6, .75, 1), .085 * a * gloss, lit), (.42, (.6, .75, 1), .020 * a * gloss, lit), (.43, (.6, .75, 1), .0, 1), (1, (0, 0, 0), 0, 1)]))); c.restore()
        e = max(.0032, 1.25 / s.px(s.depth(O))); c.drawRRect(q, pt(stroke=e, shader=grad((-w / 2, -h / 2), (w / 2, h / 2), [(0, edge, .95 * a, 1.5 * lit), (.35, edge, .42 * a, .55 * lit), (.72, edge, .30 * a, .40 * lit), (1, edge, .85 * a, 1.1 * lit)])))
    s.on(O - N * thick, R_, U_, back, 1.0, blur, bias + .001, mir); return s.on(O, R_, U_, body, 1.0, blur, bias, mir)
def line3(s, P, width=.012, col=HOT, k=3.0, a=1.0, halo=1.0, d=None, blur=None, core=True, seg=1):
    """a glowing line through points in space (n, 3); width in metres, drawn piece by piece so it gets thinner with distance"""
    P = np.asarray(P, float)
    def one(j0, j1, dd):
        def go(c):
            Q = P[j0:j1 + 1] * ([1, 1, -1] if s.mirror else [1, 1, 1]); q = Q @ s.P[[0, 1, 3], :3].T + s.P[[0, 1, 3], 3]; ok = q[:, 2] > .04
            if ok.sum() < 2: return
            q = q[ok]; x, y = q[:, 0] / q[:, 2], q[:, 1] / q[:, 2]; wd = max(width * s.f / float(q[:, 2].mean()), .9); p = skia.Path(); p.moveTo(x[0], y[0]); [p.lineTo(u, v) for u, v in zip(x[1:], y[1:])]
            if halo: c.drawPath(p, pt(col, .16 * a * halo, k, stroke=wd * 4.2, blur=wd * 2.6, add=True, cap=skia.Paint.kRound_Cap)); c.drawPath(p, pt(col, .22 * a * halo, k, stroke=wd * 1.9, blur=wd * .7, add=True, cap=skia.Paint.kRound_Cap))
            c.drawPath(p, pt(col, a, k, stroke=wd, cap=skia.Paint.kRound_Cap))
            if core: c.drawPath(p, pt((1, .42, .36), a * .9, k * .9, stroke=wd * .38, cap=skia.Paint.kRound_Cap))
        s.add(dd, go, blur)
    n = len(P); dz = (P - s.c.loc[0]) @ s.c.R[0][2]
    if d is not None or s.fs == 0 or n < 6: one(0, n - 1, d if d is not None else float(np.median(np.maximum(dz, .05)))); return s
    m = max(4, n // 24)
    for j in range(0, n - 1, m):
        e = min(j + m, n - 1); q = dz[j:e + 1]
        if q.max() > .05: one(j, e, float(max(q.mean(), .05)))
    return s
def dot3(s, p, r=.02, col=HOT, k=4.0, a=1.0, halo=1.0, blur=None, d=None):
    def go(c):
        x, y, z = s.xy(np.asarray(p, float) * ([1, 1, -1] if s.mirror else [1, 1, 1]))
        if z < .04: return
        q = max(r * s.f / z, .7)
        if halo: c.drawCircle(x, y, q * 6, pt(add=True, shader=rgrad((x, y), q * 6, [(0, col, .35 * a * halo, k), (.35, col, .08 * a * halo, k), (1, col, 0, k)])))
        c.drawCircle(x, y, q, pt(col, a, k)); c.drawCircle(x, y, q * .55, pt((1, .55, .48), a, k))
    return s.add(p if d is None else d, go, blur)
@nb.njit(cache=True, fastmath=True)
def _splat(o, x, y, r, c, a):
    H, W = o.shape[:2]
    for i in range(len(x)):
        q = r[i]; x0, x1 = max(0, int(x[i] - q - 1)), min(W - 1, int(x[i] + q + 1)); y0, y1 = max(0, int(y[i] - q - 1)), min(H - 1, int(y[i] + q + 1)); g = a[i] / (q * q + .6)
        for yy in range(y0, y1 + 1):
            for xx in range(x0, x1 + 1):
                d = ((xx + .5 - x[i]) ** 2 + (yy + .5 - y[i]) ** 2) ** .5; w = min(1.0, max(0.0, q + .6 - d))
                if w > 0: o[yy, xx, 0] += c[i, 0] * g * w; o[yy, xx, 1] += c[i, 1] * g * w; o[yy, xx, 2] += c[i, 2] * g * w
def dust(s, base, n=500, seed=1, box=(5, 6, 3.6), vel=(.02, .01, .035), col=(.55, .68, 1.0), k=1.0, size=.0021, t=None):
    """floating dust around the camera, lit from above; out of focus close to the lens"""
    r = np.random.default_rng(seed); t = s.t if t is None else t; p = r.random((n, 3)) * np.array(box) * [1, 1, 1]; w = r.random((n, 3)); p = p + np.array(vel) * t * (.4 + w[:, :1]) + .05 * np.sin(t * .6 * (.5 + w) + 6.28 * w[:, [1, 2, 0]]); L = s.c.loc[0]; b = np.array(box); o = L - b / 2 + [0, 0, 0]; o[2] = 0; p = (p - o) % b + o; q, z = s.c.project(p, 0); m = (z > .18) & (q[:, 0] > -30) & (q[:, 0] < s.W + 30) & (q[:, 1] > -30) & (q[:, 1] < s.H + 30); q, z, w = q[m], z[m], w[m]; fo = s.focus or 3.0; rad = size * s.f / z * (.5 + w[:, 0]) + np.minimum(np.abs(1 / z - 1 / fo) * s.f * .0075 * max(s.fs, .6), 26 * s.H / 1920); tw = .55 + .45 * np.sin(t * (1 + 2 * w[:, 1]) + 9 * w[:, 2]); A = np.zeros_like(base); _splat(A, q[:, 0].astype(np.float64), q[:, 1].astype(np.float64), rad.astype(np.float64), np.repeat(np.array(col, np.float64)[None], len(q), 0), (k * tw * .9 * np.exp(-z / 7) * np.clip((z - .18) * 3, 0, 1)).astype(np.float64) * (s.H / 1920) ** 2); return base + A
def beam(s, base, x, y, w, h, ang=0.0, col=(.30, .45, .9), k=.05, soft=.5):
    """a soft shaft of light from above, in screen space"""
    q = 8; hh, ww = s.H // q, s.W // q; Y, X = np.mgrid[0:hh, 0:ww].astype(np.float32) * q; a = math.radians(ang); dx, dy = X - x, Y - y; u = dx * math.cos(a) + dy * math.sin(a); v = -dx * math.sin(a) + dy * math.cos(a); W_ = w * (1 + 1.6 * np.clip(v / h, 0, 2)); g = np.exp(-(u / (W_ * .5)) ** 2 * 2) * np.clip(v / (h * .05), 0, 1) * np.exp(-np.maximum(v, 0) / (h * .55)); g = cv2.GaussianBlur(g.astype(np.float32), (0, 0), 3); return base + cv2.resize(g, (s.W, s.H))[..., None] * np.array(col, np.float32) * k
# ------------------------------------------------------------------ finish: glow, film, grain
@functools.lru_cache(4)
def _vig(W, H, k): y, x = np.mgrid[0:H, 0:W].astype(np.float32); r = np.hypot((x - W / 2) / (W * .86), (y - H * .47) / (H * .66)); return (1 - k * np.clip((r - .42) / .75, 0, 1) ** 1.6)[..., None].astype(np.float32)
@functools.lru_cache(4)
def _grain(W, H, n=7): r = np.random.default_rng(5); return [cv2.GaussianBlur(r.normal(size=(H, W)).astype(np.float32), (0, 0), .62 * max(H / 1920, .5))[..., None] for _ in range(n)]
@nb.njit(fastmath=True, cache=True)
def _glow_src(x, thr, B):
    for i in range(x.shape[0]):
        for j in range(x.shape[1]):
            r, g, b = x[i, j, 0], x[i, j, 1], x[i, j, 2]; r = r if r == r else 0.; g = g if g == g else 0.; b = b if b == b else 0.; m = max(r, g, b); f = min(max((m - thr) / max(m, 1e-6), 0.), 1.); B[i, j, 0] = min(r, 60.) * f; B[i, j, 1] = min(g, 60.) * f; B[i, j, 2] = min(b, 60.) * f
@nb.njit(fastmath=True, cache=True)
def _glow_add(x, b1, b2, b3, bloom, X, M):
    for i in range(x.shape[0]):
        for j in range(x.shape[1]):
            m = 0.
            for c in range(3): v = x[i, j, c]; v = min(v if v == v else 0., 60.) + (b1[i, j, c] * .45 + b2[i, j, c] * .33 + b3[i, j, c] * .22) * bloom; X[i, j, c] = v; m = max(m, v)
            M[i, j] = min(max(m - 1., 0.), 6.)
@nb.njit(fastmath=True, cache=True)
def _look(x, h, tint, vig, grn, hal, exposure, sat, lift, grain, toe, knee, keep, lut, out):
    """glow + halation + vignette + saturation + film curve + sRGB + grain, in one pass"""
    nl = lut.shape[0] - 1
    def cv(v):
        v = max(v, 0.); v = v * (v + toe * .35) / (v + toe); return v if v < knee else knee + (1 - knee) * (1 - math.exp(-(v - knee) / (1 - knee)))
    for i in range(x.shape[0]):
        for j in range(x.shape[1]):
            v = exposure * vig[i, j, 0]; o = h[i, j] * hal; r = (x[i, j, 0] + o * .9) * v * tint[0]; g = (x[i, j, 1] + o * .12) * v * tint[1]; b = (x[i, j, 2] + o * .07) * v * tint[2]
            l = .2126 * r + .7152 * g + .0722 * b; r = max(l + (r - l) * sat, 0.); g = max(l + (g - l) * sat, 0.); b = max(l + (b - l) * sat, 0.); m = max(r, g, b); cm = cv(m); f = cm / max(m, 1e-6); hot = min(max((m - 1.1) / 5, 0.), 1.) * .55
            r = (r * f + (cm - r * f) * hot) * keep + cv(r) * (1 - keep) + lift; g = (g * f + (cm - g * f) * hot) * keep + cv(g) * (1 - keep) + lift; b = (b * f + (cm - b * f) * hot) * keep + cv(b) * (1 - keep) + lift
            p = math.sqrt(min(max(r, 0.), 1.)) * nl; q = int(p); R = lut[q] + (lut[min(q + 1, nl)] - lut[q]) * (p - q); p = math.sqrt(min(max(g, 0.), 1.)) * nl; q = int(p); G = lut[q] + (lut[min(q + 1, nl)] - lut[q]) * (p - q); p = math.sqrt(min(max(b, 0.), 1.)) * nl; q = int(p); B = lut[q] + (lut[min(q + 1, nl)] - lut[q]) * (p - q)
            m = min(max((R + G + B) / 3, 0.), 1.); d = grn[i, j, 0] * grain * (.35 + .9 * math.sqrt(m) * (1 - .6 * m)); out[i, j, 0] = int(min(max((R + d) * 255 + .5, 0.), 255.)); out[i, j, 1] = int(min(max((G + d) * 255 + .5, 0.), 255.)); out[i, j, 2] = int(min(max((B + d) * 255 + .5, 0.), 255.))
_LUT = look.srgb(np.linspace(0, 1, 4097) ** 2).astype(np.float32)                                # screen value over the square root of the light
def finish(x, n=0, exposure=1.0, vig=.55, grain=.020, bloom=.42, thr=.85, sat=1.04, tint=(1, 1, 1), lift=0.0, hal=.10):
    """linear picture -> 8-bit sRGB"""
    H, W = x.shape[:2]; k = H / 1920; x = np.ascontiguousarray(x, np.float32); B, X = np.empty((2, H, W, 3), np.float32); M = np.empty((H, W), np.float32); out = np.empty((H, W, 3), np.uint8); _glow_src(x, thr, B)
    _glow_add(x, look.blur(B, 5 * k), look.blur(B, 18 * k), look.blur(B, 64 * k), bloom, X, M); _look(X, look.blur(M, 11 * k) if hal else M, np.asarray(tint, np.float32), _vig(W, H, vig), _grain(W, H)[n % 7].astype(np.float32), hal, exposure, sat, lift, grain, .018, .72, .90, _LUT, out); return out
