"""One world, many media: every function takes a finished display picture (H, W, 3 in 0..1) and redraws it as if printed, painted, engraved, projected...
All stay on dark grounds, so that fast switches change the medium and not the brightness of the whole screen."""
from core import *
lum = lambda a: a @ np.float32([.30, .59, .11])
def _sm8(a, r=7, it=2, k=2):
    s = (np.clip(small(a, k), 0, 1) * 255).astype(np.uint8)
    for _ in range(it): s = cv2.bilateralFilter(s, r, 42, 5)
    return cv2.resize(s, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255
def xdog(L, s=1.3, p=16.0, eps=.52, phi=11.0):
    s *= max(S, .5); a, b = blur(L, s), blur(L, s * 1.7); d = (1 + p) * a - p * b; return np.where(d >= eps, 1.0, 1 + np.tanh(phi * (d - eps))).astype(np.float32)
@functools.lru_cache(12)
def screen(cell, ang, kind="dot"):
    x, y = grid(W, H); c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang)); q = cell * S; u, v = (x * c + y * s) / q, (-x * s + y * c) / q
    if kind == "dot": return (.5 - .25 * (np.cos(2 * np.pi * u) + np.cos(2 * np.pi * v))).astype(np.float32)
    return (.5 - .5 * np.cos(2 * np.pi * v)).astype(np.float32)
@functools.lru_cache(4)
def paper(seed=0): n = tex_noise(540, 960, 26.0, 5, 11 + seed); f = tex_noise(540, 960, 160.0, 2, 5 + seed); return cv2.resize(1 + n * .10 + f * .10, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
def sat(a, k): y = lum(a)[..., None]; return np.clip(y + (a - y) * k, 0, 1)
def _calm(a): return cv2.medianBlur((np.clip(a, 0, 1) * 255).astype(np.uint8), 5 if S > .6 else 3).astype(np.float32) / 255  # stars out, edges stay
def comic(a, n=0, dot=11, lines=True, hue=None):
    a = _calm(a); b = _sm8(np.clip(a * 1.18 + .015, 0, 1)); L = lum(b); m = b.max(2); c = b / np.maximum(m, .02)[..., None]; c = np.clip(lerp(np.ones_like(c), c, 1.35), 0, 1)
    if hue is not None: c = c * .35 + np.float32(hue) * .65
    s1 = screen(dot, 24); t = np.clip(m * 1.22, 0, 1); v = np.where(t < .11, .0, np.where(t < .46, np.where((t - .07) * 1.65 > s1, .52, .13), np.where(t < .80, np.where((t - .44) * 2.2 > s1, .96, .56), 1.0))).astype(np.float32); k = .004 + .0; col = c * v[..., None]; col = np.where((t > .90)[..., None], lerp(col, np.float32([.96, .95, .88]), .72), col); col = np.where(((t < .11))[..., None], c * .035 + np.float32([.010, .016, .013]), col)
    sh = np.float32([[1, 0, 3.2 * S], [0, 1, -2.4 * S]]); col = cv2.warpAffine(col, sh, (W, H), borderMode=cv2.BORDER_REPLICATE); e = xdog(lum(np.clip(a * 1.2, 0, 1)), 1.7, 20, .06, 26); ink = np.clip(1 - (1 - e) * 1.0, 0, 1) if lines else 1; g = cv2.Laplacian(blur(L, 1.6 * S), cv2.CV_32F); ln = np.clip(1 - np.clip(np.abs(g) * 30 * S ** .5 - .10, 0, 1), 0, 1); o = col * (ink * ln)[..., None] if lines else col; return np.clip(o * paper() * .97 + .012, 0, 1)
def cel(a, n=0, tint=None):
    a = _calm(a); b = _sm8(np.clip(a * 1.15, 0, 1), 9, 3, 3); m = b.max(2); c = np.clip(lerp(np.ones_like(b), b / np.maximum(m, .02)[..., None], 1.25), 0, 1); st = lambda x, e: smn(x - e, x + e, m); v = .05 + .20 * st(.10, .012) + .33 * st(.32, .015) + .42 * st(.62, .02); shade = np.float32([.62, .95, 1.02]); hi = np.float32([1.05, 1.0, .90]); o = c * v[..., None] * lerp(shade, hi, smn(.1, .8, v)[..., None]); o += np.float32([.006, .030, .026]) * (1 - st(.10, .03))[..., None]; o = np.where((st(.88, .01) > .5)[..., None], np.float32([.98, 1, .95]), o); g = cv2.Laplacian(blur(lum(b), 1.4 * S + .3), cv2.CV_32F); ln = np.clip(np.abs(g) * 34 * S ** .5 - .16, 0, 1)[..., None]; return np.clip(o * (1 - ln) + np.float32([.004, .035, .030]) * ln, 0, 1)
def engrave(a, n=0, ink=(.93, .86, .66), ground=(.026, .024, .019)):
    b = _sm8(np.clip(a * 1.25, 0, 1), 7, 1); L = np.clip(lum(b) * .55 + b.max(2) * .60, 0, 1); Ls = blur(L, 5 * S); x, y = grid(W, H); q = 8.6 * S; p = (y * .94 + x * .34) / q + Ls * 3.6 + cv2.resize(tex_noise(135, 240, 5.0, 3, 3), (W, H)) * .55; s = .5 - .5 * np.cos(2 * np.pi * p); p2 = (y * .5 - x * .87) / q + Ls * 2.0; s2 = .5 - .5 * np.cos(2 * np.pi * p2); w = 6 / S ** .3; l1 = np.clip((L * 1.18 - s) * w + .5, 0, 1); l2 = np.clip((L * 1.5 - .62 - s2) * w + .5, 0, 1); v = np.clip(np.maximum(l1 * smn(.035, .10, L), l2 * .9), 0, 1); e = 1 - np.clip(np.abs(cv2.Laplacian(blur(L, 1.5 * S), cv2.CV_32F)) * 22 * S ** .5, 0, 1); v = v * (.35 + .65 * e); return np.clip((np.float32(ground) * (1 - v)[..., None] + np.float32(ink) * v[..., None]) * paper(1), 0, 1)
def holo(a, n=0, col=(.10, 1.0, .52)):
    L = np.clip(lum(a) * .7 + a.max(2) * .5, 0, 1); r = np.random.default_rng(n // 2); g = blur(L, 1.3 * S); e = np.clip(np.hypot(cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1)) * 2.3, 0, 1); ys = np.arange(H, dtype=np.float32); sc = .62 + .38 * np.sin(ys * 2 * np.pi / (6.0 * S) - n * .5); band = np.exp(-((ys / H - ((n * .017) % 1.3) + .15) / .03) ** 2) * .5; v = (L * .36 + e * .95) * sc[:, None] * (1 + band[:, None]); o = v[..., None] * np.float32(col); o += (blur(e, 7 * S) * .5)[..., None] * np.float32(col); 
    for _ in range(3): y0 = int(r.integers(0, H - 60)); hh = int(r.integers(8, 46) * S) + 1; o[y0:y0 + hh] = np.roll(o[y0:y0 + hh], int(r.integers(-26, 26) * S), 1)
    return np.clip(o + e[..., None] * .16 + np.float32([.003, .016, .010]), 0, 1)
@functools.lru_cache(4)
def _cells(n=520, seed=4):
    from scipy.spatial import cKDTree
    r = np.random.default_rng(seed); k = 2; w, h = W // k, H // k; g = int((n * w / h) ** .5) + 1; gy = int(g * h / w) + 1; p = np.stack(np.meshgrid(np.arange(g), np.arange(gy)), -1).reshape(-1, 2) + r.uniform(.05, .95, (g * gy, 2)); p = p / [g, gy] * [w, h]; x, y = np.meshgrid(np.arange(w), np.arange(h)); d, i = cKDTree(p).query(np.stack([x.ravel(), y.ravel()], 1), k=2); e = (d[:, 1] - d[:, 0]).reshape(h, w).astype(np.float32); return i[:, 0].reshape(h, w), p, cv2.resize(e, (W, H)) * k, r.uniform(.72, 1.25, len(p)).astype(np.float32)
def glass(a, n=0):
    i, p, e, r = _cells(); k = 2; b = blur(small(a, k), 5 * S); px, py = np.clip(p[:, 0].astype(int), 0, b.shape[1] - 1), np.clip(p[:, 1].astype(int), 0, b.shape[0] - 1); c = b[py, px]; m = c.max(1, keepdims=True); c = np.clip(lerp(np.ones_like(c), c / np.maximum(m, .03), 1.9), 0, 1) * np.clip(m * 1.35 + .035, 0, 1) * r[:, None]; o = cv2.resize(c[i].astype(np.float32), (W, H), interpolation=cv2.INTER_NEAREST); o = o * (1 + .28 * cv2.resize(tex_noise(270, 480, 22.0, 4, 6), (W, H)))[..., None]; lead = smn(3.0 * S, 5.6 * S, e)[..., None]; hl = np.exp(-((e - 6.8 * S) / (1.7 * S)) ** 2)[..., None]; o = o * lead + o * hl * .55; return np.clip(o + blur(small(o, 4), 7 * S).mean() * 0 + .006, 0, 1)
def plan(a, n=0):
    L = np.clip(lum(a) * .6 + a.max(2) * .6, 0, 1); g = blur(L, 1.1 * S); e = np.clip(np.hypot(cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1)) * 2.6 - .10, 0, 1); x, y = grid(W, H); q = 54 * S; ln = lambda q, w: np.maximum(np.abs((x - W / 2) % q - q / 2) > q / 2 - w, np.abs((y - H / 2) % q - q / 2) > q / 2 - w).astype(np.float32); gr = ln(q, .55 * max(S, .6)) * .10 + ln(q * 5, .9 * max(S, .6)) * .16; r = np.hypot(x - W / 2, y - H / 2); ring = sum(np.exp(-((r - R * S) / (1.0 * max(S, .6))) ** 2) for R in (250, 380, 560, 700)) * .32; base = np.float32([.004, .105, .078]) * (1 + .25 * cv2.resize(tex_noise(135, 240, 4.0, 4, 8), (W, H)))[..., None] + L[..., None] * np.float32([.02, .10, .08]); return np.clip(base + (e * .95 + gr + ring)[..., None] * np.float32([.78, 1.0, .90]), 0, 1)
@functools.lru_cache(2)
def _glyphs(ch="  .:-+17320689"):
    from typo import font
    from PIL import Image, ImageDraw
    w, h = max(3, int(16 * S)), max(5, int(26 * S)); o = []
    for c in ch: im = Image.new("L", (w * 3, h * 3)); ImageDraw.Draw(im).text((w * 1.5, h * 1.5), c, font=font("monob", int(h * 3 * .92)), fill=255, anchor="mm"); o.append(cv2.resize(np.asarray(im, np.float32) / 255, (w, h), interpolation=cv2.INTER_AREA))
    return np.stack(o), w, h
def digits(a, n=0):
    g, w, h = _glyphs(); ny, nx = H // h + 1, W // w + 1; s = cv2.resize(a, (nx, ny), interpolation=cv2.INTER_AREA); L = np.clip(lum(s) * .7 + s.max(2) * .6, 0, 1); r = np.random.default_rng(n // 4); k = np.clip((L ** .75 * (len(g) - 1) + r.uniform(-.6, .6, L.shape)).astype(int), 0, len(g) - 1); o = g[k].transpose(0, 2, 1, 3).reshape(ny * h, nx * w)[:H, :W]; c = np.repeat(np.repeat(np.clip(lerp(np.ones_like(s), s / np.maximum(s.max(2, keepdims=True), .03), 1.2) * (.35 + .9 * L[..., None]), 0, 1), h, 0), w, 1)[:H, :W]; return np.clip(o[..., None] * c * 1.15 + small_full(s) * .16, 0, 1)
small_full = lambda s: cv2.resize(s, (W, H), interpolation=cv2.INTER_LINEAR)
def neg(a, n=0): L = 1 - np.clip(lum(a) * 1.05, 0, 1); L = L ** 1.2; return np.clip(L[..., None] * np.float32([.50, .74, .62]) + a * .10, 0, 1)
def duo(a, n=0): L = np.clip(lum(a) * 1.35, 0, 1); return np.clip(np.where(L[..., None] < .5, lerp(np.float32([.008, .018, .014]), np.float32([0, .48, .31]), L[..., None] * 2), lerp(np.float32([0, .48, .31]), np.float32([.95, .96, .90]), L[..., None] * 2 - 1)), 0, 1)
def poster(a, n=0): # torn screen print: gold and black
    b = _sm8(np.clip(a * 1.2, 0, 1), 9, 2, 3); L = b.max(2); s = screen(9, 45, "line"); v = np.where(L > .66, 1.0, np.where(L > .20, ((L - .12) * 1.5 > s) * .85, 0)).astype(np.float32); return np.clip((np.float32([.022, .016, .010]) + v[..., None] * np.float32([.82, .60, .26])) * paper(2), 0, 1)
LOOK = dict(comic=comic, cel=cel, engrave=engrave, holo=holo, glass=glass, plan=plan, digits=digits, neg=neg, duo=duo, poster=poster)
def apply(name, a, n=0): return a if not name else LOOK[name](a.astype(np.float32), n).astype(np.float32)
