"""Picture core: layers (premultiplied linear RGBA), optical-flow in-betweens, space backgrounds, light effects, film response.
Everything downstream works in 1080x1920 units times S (S=1 final, S=.5 preview)."""
import os, sys, math, json, functools, collections; os.environ.setdefault("OPENCV_LOG_LEVEL", "ERROR")
import numpy as np, cv2, numba as nb
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE); import exr, worlds
S = float(os.environ.get("S", 1)); W, H = int(round(540 * S)) * 2, int(round(960 * S)) * 2; FPS = 60; ASP = H / W
cv2.setNumThreads(int(os.environ.get("CVT", 1))); lerp = lambda a, b, t: a + (b - a) * t; clamp = lambda x, a=0.0, b=1.0: min(b, max(a, x))
def sm(a, b, x): t = clamp((x - a) / (b - a)) if b != a else float(x >= a); return t * t * (3 - 2 * t)
def smn(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
eout = lambda t, p=3: 1 - (1 - clamp(t)) ** p; ein = lambda t, p=3: clamp(t) ** p; eio = lambda t: (lambda q: q * q * q * (q * (q * 6 - 15) + 10))(clamp(t))
def expo(t, k=7): t = clamp(t); return (1 - math.exp(-k * t)) / (1 - math.exp(-k))
def spring(t, w=26, d=9): return 1 - math.exp(-d * max(t, 0)) * math.cos(w * max(t, 0)) if t > 0 else 0.0
EMER, DOOM, DEEP, SILV, GUN, WHITE, GOLD, INK = [np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255 for h in ("00FF91", "007A50", "003D2B", "C7CECC", "3D4244", "F3F5ED", "B89A5A", "030504")]
srgb2lin = lambda c: np.where(np.asarray(c) <= .04045, np.asarray(c) / 12.92, ((np.asarray(c) + .055) / 1.055) ** 2.4).astype(np.float32); LEM = np.array([.05, 1.0, .24], np.float32)
# ------------------------------------------------------------------ image sequences
SEQ = os.path.join(ROOT, "renders/seq")
class LRU(collections.OrderedDict):
    def __init__(s, n): super().__init__(); s.n = n
    def get_or(s, k, f):
        if k in s: s.move_to_end(k); return s[k]
        v = s[k] = f(); 
        while len(s) > s.n: s.popitem(last=False)
        return v
_raw, _flow, _still = LRU(22), LRU(10), LRU(40)
_AL = json.loads(os.environ.get("ALIAS", "{}"))  # tests only: stand-ins for shots that are still rendering
@functools.lru_cache(None)
def frames(name):
    p = os.path.join(SEQ, name); p = p if os.path.isdir(p) else os.path.join(SEQ, _AL.get(name, name)); return sorted(int(f[:-4]) for f in os.listdir(p) if f.endswith(".exr")) if os.path.isdir(p) else []
def raw(name, i): return _raw.get_or((name, i), lambda: exr.read(f"{SEQ}/{name if os.path.isdir(os.path.join(SEQ, name)) else _AL.get(name, name)}/{i:04d}.exr"))
_dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST)
def _gray(a): h, w = a.shape[:2]; q = cv2.resize(a, (w // 2, h // 2), interpolation=cv2.INTER_AREA); m = q[..., :3].max(2) + .15 * q[..., 3]; return (np.clip(m / (m + .35), 0, 1) * 255).astype(np.uint8)
def _fl(name, i, j):
    def f(): A, B = _gray(raw(name, i)), _gray(raw(name, j)); f1 = _dis.calc(A, B, None); f1 = cv2.GaussianBlur(f1, (0, 0), 2.0); return f1 * 2
    return _flow.get_or((name, i, j), f)
def seq(name, f, flow=True):
    """frame f (float, 30 fps numbering) of a rendered sequence; in-betweens follow the motion. Missing sequences give an empty layer"""
    fr = frames(name)
    if not fr: return np.zeros((1280, 720, 4), np.float32)
    f = clamp(f, fr[0], fr[-1]); k = max(0, np.searchsorted(fr, f, "right") - 1); i = fr[k]; j = fr[min(k + 1, len(fr) - 1)]; a = 0 if j == i else (f - i) / (j - i)
    if a < .03: return raw(name, i)
    if a > .97: return raw(name, j)
    A, B = raw(name, i), raw(name, j)
    if not flow or j - i > 3: return A if a < .5 else B
    h, w = A.shape[:2]; F = _fl(name, i, j); F = cv2.resize(F, (w, h), interpolation=cv2.INTER_LINEAR); X, Y = grid(w, h); a = float(a); P = cv2.remap(A, X - a * F[..., 0], Y - a * F[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); Q = cv2.remap(B, X + (1 - a) * F[..., 0], Y + (1 - a) * F[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); return cv2.addWeighted(P, 1 - a, Q, a, 0)
@functools.lru_cache(6)
def grid(w, h): x, y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); return x, y
# ------------------------------------------------------------------ placing layers
def aff(w, h, sc, rot, dx, dy, ow=None, oh=None):
    """layer (w x h) scaled so that sc=1 fills the frame height, rotated (degrees), moved by (dx, dy) in 1080-units, about the frame centre"""
    ow, oh = ow or W, oh or H; k = oh / h * sc; c, s = math.cos(math.radians(rot)) * k, math.sin(math.radians(rot)) * k; return np.float32([[c, -s, ow / 2 + dx * S - c * w / 2 + s * h / 2], [s, c, oh / 2 + dy * S - s * w / 2 - c * h / 2]])
def fit(img, sc=1.0, rot=0.0, dx=0.0, dy=0.0, border=cv2.BORDER_CONSTANT):
    h, w = img.shape[:2]
    if (w, h) == (W, H) and sc == 1 and rot == 0 and dx == 0 and dy == 0: return img.copy()
    k = H / h * sc; return cv2.warpAffine(img, aff(w, h, sc, rot, dx, dy), (W, H), flags=cv2.INTER_AREA if k < .6 else cv2.INTER_CUBIC if k > 1.05 else cv2.INTER_LINEAR, borderMode=border)
@nb.njit(parallel=True, fastmath=True, cache=True)
def over_(d, s, o):
    for j in nb.prange(d.shape[0]):
        for i in range(d.shape[1]): a = 1 - min(1.0, max(0.0, s[j, i, 3])) * o; d[j, i, 0] = d[j, i, 0] * a + max(0.0, s[j, i, 0]) * o; d[j, i, 1] = d[j, i, 1] * a + max(0.0, s[j, i, 1]) * o; d[j, i, 2] = d[j, i, 2] * a + max(0.0, s[j, i, 2]) * o
def over(d, s, o=1.0): over_(d, s, float(o)); return d
def put(d, spr, cx, cy, sc=1.0, rot=0.0, op=1.0, add=False, sx=1.0, sy=1.0, M=None):
    """sprite (premultiplied linear RGBA, made at scale S) centred on (cx, cy) in 1080-units; only its box is touched"""
    if op <= 0 or sc <= 0: return d
    h, w = spr.shape[:2]; c, s = math.cos(math.radians(rot)) * sc, math.sin(math.radians(rot)) * sc; A = np.float32([[c * sx, -s * sy, cx * S - c * sx * w / 2 + s * sy * h / 2], [s * sx, c * sy, cy * S - s * sx * w / 2 - c * sy * h / 2]]); q = A @ np.float32([[0, w, w, 0], [0, 0, h, h], [1, 1, 1, 1]]); x0, y0 = max(0, int(q[0].min()) - 1), max(0, int(q[1].min()) - 1); x1, y1 = min(d.shape[1], int(q[0].max()) + 2), min(d.shape[0], int(q[1].max()) + 2)
    if x1 <= x0 or y1 <= y0: return d
    A[:, 2] -= (x0, y0); r = cv2.warpAffine(spr, A, (x1 - x0, y1 - y0), flags=cv2.INTER_AREA if sc < .5 else cv2.INTER_LINEAR); v = d[y0:y1, x0:x1]
    if add: v += r[..., :3] * op
    else: over_(v, r, float(op))
    return d
# ------------------------------------------------------------------ light
def blur(a, s): return cv2.GaussianBlur(a, (0, 0), max(.3, s)) if s > .25 else a
def small(a, k): return cv2.resize(a, (max(2, a.shape[1] // k), max(2, a.shape[0] // k)), interpolation=cv2.INTER_AREA)
def full(a): return cv2.resize(a, (W, H), interpolation=cv2.INTER_LINEAR)
def bloom(img, k=1.0, thr=.6):
    b = np.maximum(small(img, 4) - thr, 0); b = b / (1 + .10 * b.max(2, keepdims=True)); g1 = blur(b, 2.6 * S); d = small(b, 2); g2 = blur(d, 5.5 * S); d3 = small(d, 2); g3 = blur(d3, 11 * S); sz = (b.shape[1], b.shape[0]); return img + full(g1 * .20 + cv2.resize(g2, sz) * .17 + cv2.resize(g3, sz) * .16) * k
def rays(img, cx, cy, k=1.0, thr=1.0, reach=.055, it=5):
    b = np.maximum(small(img, 4) - thr, 0); h, w = b.shape[:2]; x, y = cx * w / 1080, cy * h / 1920; b = np.minimum(b, 4)
    for i in range(it): z = 1 + reach * 2 ** i; M = np.float32([[z, 0, x - z * x], [0, z, y - z * y]]); b = cv2.addWeighted(b, .5, cv2.warpAffine(b, M, (w, h), flags=cv2.INTER_LINEAR), .5, 0)
    return img + full(b) * k
def zoomblur(img, amt, cx=540, cy=960, it=4):
    """radial blur, amt = total scale change during the exposure"""
    if amt < .004: return img
    for i in range(it): z = 1 + amt / 2 ** (i + 1); x, y = cx * S, cy * S; M = np.float32([[z, 0, x - z * x], [0, z, y - z * y]]); img = cv2.addWeighted(img, .5, cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE), .5, 0)
    return img
def spinblur(img, deg, cx=540, cy=960, it=4):
    if abs(deg) < .2: return img
    for i in range(it): M = cv2.getRotationMatrix2D((cx * S, cy * S), deg / 2 ** (i + 1), 1); img = cv2.addWeighted(img, .5, cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE), .5, 0)
    return img
def dirblur(img, dx, dy, it=5):
    if abs(dx) + abs(dy) < 2: return img
    for i in range(it): M = np.float32([[1, 0, dx * S / 2 ** (i + 1)], [0, 1, dy * S / 2 ** (i + 1)]]); img = cv2.addWeighted(img, .5, cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT), .5, 0)
    return img
@nb.njit(parallel=True, fastmath=True, cache=True)
def film(img, ex, sat, lift):
    """linear light -> display. The curve is applied to the strongest channel so emerald stays emerald, and only real highlights go white"""
    h, w = img.shape[:2]; out = np.empty((h, w, 3), np.float32)
    for j in nb.prange(h):
        for i in range(w):
            r, g, b = max(0.0, img[j, i, 0]) * ex, max(0.0, img[j, i, 1]) * ex, max(0.0, img[j, i, 2]) * ex; m = max(r, g, b, 1e-6); f = (m * (2.51 * m + .03)) / (m * (2.43 * m + .59) + .14); f = min(1.0, f); k = f / m; t = min(1.0, max(0.0, (m - 1.0) / 11.0)); t = t * t * (3 - 2 * t) * .82; r, g, b = r * k, g * k, b * k; r += (f - r) * t; g += (f - g) * t; b += (f - b) * t; y = .2126 * r + .7152 * g + .0722 * b; r, g, b = y + (r - y) * sat, y + (g - y) * sat, y + (b - y) * sat
            for c, v in enumerate((r, g, b)): v = min(1.0, max(0.0, v + lift * (1 - v))); out[j, i, c] = 12.92 * v if v < .0031308 else 1.055 * v ** (1 / 2.4) - .055
    return out
def show(img, ex=1.0, sat=1.06, k=1.0, thr=.6): return film(bloom(img, k, thr) if k else img, float(ex), float(sat), 0.0)
# ------------------------------------------------------------------ space
@nb.njit(parallel=True, fastmath=True, cache=True)
def _neb(w, h, s, a, b, c, dens):
    o = np.zeros((h, w, 3), np.float32); n = worlds.fb; q = worlds.st
    for j in nb.prange(h):
        for i in range(w):
            x, y = (i / w - .5) * 2.2, (j / w - h / w * .5) * 2.2; u = n(x * 1.1 + s, y * 1.1, 1.3, 4); v = n(x * 1.1 + 7, y * 1.1 + s, 3.1, 4); d = n(x * 1.5 + u * 1.9 + s, y * 1.5 + v * 1.9, s * .7, 7, .55); e = worlds.rd(x * 1.9 + v * .8, y * 1.9 + u * .8 + s, 5.1, 6); m = q(-.10, .55, d) * dens; f = q(.55, .98, e) * m; g = q(.1, .6, n(x * .8 + 9 + s, y * .8, 8.8, 4))
            for k in range(3): o[j, i, k] = m * (a[k] * (1 - g) + b[k] * g) + f * c[k]
    return o
NEB = {"emerald": ((.0, .030, .016), (.004, .012, .016), (.02, .16, .07)), "ember": ((.050, .012, .003), (.012, .006, .010), (.30, .085, .015)), "cold": ((.006, .016, .032), (.010, .010, .022), (.06, .12, .17)), "gold": ((.040, .024, .008), (.014, .010, .010), (.22, .13, .04)), "void": ((.002, .008, .005), (.002, .003, .004), (.004, .03, .015))}
@functools.lru_cache(8)
def _space(kind, seed):
    p = f"{ROOT}/assets/textures/neb_{kind}_{seed}.npy"
    if os.path.exists(p): n = np.load(p).astype(np.float32)
    else: a, b, c = [np.array(q, np.float32) for q in NEB[kind]]; n = _neb(700, 1240, 3.1 + seed * 5.7, a, b, c, 1.0); os.makedirs(os.path.dirname(p), exist_ok=True); np.save(p, n.astype(np.float16))
    return n
@functools.lru_cache(4)
def _stars(seed):
    r = np.random.default_rng(seed); w, h = int(W * 1.35), int(H * 1.35); a = np.zeros((h, w, 3), np.float32); n = 1050; x, y = r.integers(4, w - 4, n), r.integers(4, h - 4, n); m = .03 + r.random(n) ** 13 * 3.0; c = np.stack([r.uniform(.8, 1.1, n), np.ones(n), r.uniform(.85, 1.25, n)], 1)
    for i in range(n): a[y[i], x[i]] += c[i] * m[i] * 1.6
    b = blur(a, .62 * S + .18) * 2.2; big = np.where(a > 3.3, a, 0); return b + blur(big, 2.4 * S) * 5
def space(kind="emerald", seed=0, px=0.0, py=0.0, sc=1.0, rot=0.0, gain=1.0, stars=1.0):
    n = fit(_space(kind, seed), 1.14 * sc, rot, px * .35, py * .35, cv2.BORDER_REFLECT) * gain
    if stars: n += fit(_stars(3 + seed), 1.22 * (1 + (sc - 1) * .6), rot, px * .6, py * .6, cv2.BORDER_REFLECT) * stars
    return n
@nb.njit(fastmath=True, cache=True)
def _splat(a, x, y, r, c):
    h, w = a.shape[:2]
    for k in range(len(x)):
        R = r[k] * 2.2; x0, x1, y0, y1 = max(0, int(x[k] - R)), min(w - 1, int(x[k] + R) + 1), max(0, int(y[k] - R)), min(h - 1, int(y[k] + R) + 1); q = 1 / (r[k] * r[k])
        for j in range(y0, y1 + 1):
            for i in range(x0, x1 + 1): e = math.exp(-((i - x[k]) ** 2 + (j - y[k]) ** 2) * q); a[j, i, 0] += c[k, 0] * e; a[j, i, 1] += c[k, 1] * e; a[j, i, 2] += c[k, 2] * e
@functools.lru_cache(32)
def _dp(n, seed): r = np.random.default_rng(seed); return r.uniform(-1, 1, (n, 3)), r.normal(size=(n, 3)), r.random(n)
def dust(img, u, n=160, seed=1, col=(.6, 1, .75), k=1.0, speed=1.0, rise=0.0, zoom=0.0, size=1.0, burst=None):
    """floating motes in front of the lens; burst=(cx, cy, age, force) throws them outward"""
    p, v, q = _dp(n, seed); z = 1.15 + p[:, 2] - zoom * u; z = .15 + np.mod(z, 2.0); x, y = p[:, 0] * 1.5 + v[:, 0] * .05 * u * speed, p[:, 1] * 2.2 + v[:, 1] * .05 * u * speed - rise * u * (.4 + q); y = np.mod(y + 2.2, 4.4) - 2.2; X, Y = 540 + x / z * 540, 960 + y / z * 540
    if burst: cx, cy, a, F = burst; d = np.stack([v[:, 0], v[:, 1]], 1); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-6; e = (1 - math.exp(-a * 3.2)) * F * (.25 + q ** 1.5 * 1.6); X, Y = cx + d[:, 0] * e, cy + d[:, 1] * e
    b = np.zeros((H // 2, W // 2, 3), np.float32); r = np.clip((.6 + q * 1.4) / z * size, .5, 14) * S * 1.4 + .35; c = (np.asarray(col, np.float32) * ((.10 + q ** 4 * 1.3) / (1 + r * .35))[:, None] * k).astype(np.float32); _splat(b, X * S / 2, Y * S / 2, r, c); img += full(b); return img
def vign(img, k=.55, cy=960):
    return img * _vg(k, cy)
@functools.lru_cache(8)
def _vg(k, cy): x, y = grid(W, H); r = np.sqrt(((x - W / 2) / (W * .78)) ** 2 + ((y - cy * S) / (H * .62)) ** 2); return (1 - k * smn(.35, 1.25, r))[..., None].astype(np.float32)
@functools.lru_cache(4)
def grain_bank(n=6): r = np.random.default_rng(9); g = [blur(r.normal(size=(H, W, 1)).astype(np.float32), .55 * max(S, .5))[..., None] for _ in range(n)]; return [q / q.std() for q in g]
@functools.lru_cache(64)
def tex_noise(w, h, f, o, seed, ridge=False): return _tn(w, h, f, o, seed, ridge)
@nb.njit(parallel=True, fastmath=True, cache=True)
def _tn(w, h, f, o, seed, ridge):
    a = np.empty((h, w), np.float32)
    for j in nb.prange(h):
        for i in range(w): x, y = i / w * f, j / w * f; a[j, i] = worlds.rd(x + seed * 7.3, y, seed * 1.7, o) if ridge else worlds.fb(x + seed * 7.3, y, seed * 1.7, o, .5)
    return a
def planet_layer(P, suns, amb=.010, q=.67, ss=1, key=None):
    """ray-cast planets at q x frame size and scale up; returns premultiplied linear RGBA"""
    w, h = int(W * q), int(H * q); f = lambda: worlds.shot(w, h, P, suns, amb, ss); a = _still.get_or(("pl", key, w), f) if key else f(); return cv2.resize(a, (W, H), interpolation=cv2.INTER_CUBIC)
