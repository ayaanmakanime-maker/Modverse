"""Everything made from the supplied clips, comic pages and cartoon shots (data/clips.json lists them, src/up.py makes the big pictures in renders/cf).
Real people are only ever cropped, moved, timed and graded here: no face, body or action is altered. Same interface as scenes.py: f(u, d, a, T) returns linear light."""
import bisect
from core import *
from core import _still
import scenes as SC, looks, timeline as TL
from scenes import glowdisc, flare, shock, dust, rocks, lightning
CL = json.load(open(f"{ROOT}/data/clips.json")); _p = f"{ROOT}/data/tracks.json"; TR = json.load(open(_p)) if os.path.exists(_p) else {}; FA = json.load(open(f"{ROOT}/data/faces.json")) if os.path.exists(f"{ROOT}/data/faces.json") else {}; CF = f"{ROOT}/renders/cf"; RS = 2 if S <= .5 else 1
_pic = LRU(9); comic = lambda n: CL[n]["file"].startswith("comics")
@functools.lru_cache(None)
def keys(n): d = f"{CF}/{n}"; return sorted(int(f[:5]) for f in os.listdir(d) if f.endswith(".jpg")) if os.path.isdir(d) else []
@functools.lru_cache(None)
def rate(n):
    if comic(n): return 24.0
    r = cv2.VideoCapture(f"{ROOT}/assets/{CL[n]['file']}").get(cv2.CAP_PROP_FPS); return r if 5 < r < 61 else 24.0
def pic(n, k, m=False, half=False):
    """picture k of a clip as float 0..1 display values (m: its cut-out)"""
    def rd():
        a = cv2.imread(f"{CF}/{n}_m/{k:05d}.png" if m else f"{CF}/{n}/{k:05d}.jpg", (cv2.IMREAD_REDUCED_GRAYSCALE_2 if RS == 2 else cv2.IMREAD_GRAYSCALE) if m else (cv2.IMREAD_REDUCED_COLOR_2 if RS == 2 else cv2.IMREAD_COLOR))
        if a is None: return None
        a = (a if m else a[..., ::-1]).astype(np.float32) / 255; return cv2.resize(a, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA) if half else a
    return _pic.get_or((n, k, m, half), rd)
def pick(n, f): K = keys(n); i = bisect.bisect_right(K, f) - 1; i = max(0, i); j = min(i + 1, len(K) - 1); return K[i], K[j], (0.0 if j == i else clamp((f - K[i]) / (K[j] - K[i])))
def mats(n, k, a, te, h, w):
    """picture pixels -> frame pixels. D: eyes stay on the spot `at`, D = distance eyes to mouth on screen; otherwise the picture fills the frame around the point c"""
    if "D" in a:
        x, y, D0, r = TR[n][str(k)]; D = a["D"][0] * (a["D"][1] / a["D"][0]) ** te; z = D / D0 * S; ax, ay = a.get("at", (540, 560)); q = math.radians(a.get("rot", 0) - r * a.get("lev", 1)); c, s = math.cos(q) * z, math.sin(q) * z; return np.float32([[c, -s, ax * S - c * x + s * y], [s, c, ay * S - s * x - c * y]]), z
    (x0, y0), (x1, y1) = a.get("c", ((.5, .5), (.5, .5))); z0, z1 = a.get("z", (1.0, 1.08)); z = max(W / w, H / h) * max(1.0, lerp(z0, z1, te)); return np.float32([[z, 0, clamp(W / 2 - lerp(x0, x1, te) * w * z, W - w * z, 0)], [0, z, clamp(H / 2 - lerp(y0, y1, te) * h * z, H - h * z, 0)]]), z
@functools.lru_cache(16)
def _edge(w, h): x, y = grid(w, h); e = .05 * min(w, h); return (smn(0, e, x) * smn(0, e, w - 1 - x) * smn(0, e, y) * smn(0, e, h - 1 - y)).astype(np.float32)
@functools.lru_cache(16)
def _win(w, h, x0, y0, x1, y1): x, y = grid(w, h); e = .10 * h; f = lambda q, a, b, lo, hi: smn(a, a + e, q) * smn(b, b - e, q); return (f(x, x0 * w, x1 * w, 0, w) * f(y, y0 * h, y1 * h, 0, h)).astype(np.float32) * np.ones((h, w), np.float32)
def laid(n, k, a, te, mt=False):
    """one picture on the frame: (linear light, cut-out or None, scale)"""
    full_ = pic(n, k); h, w = full_.shape[0] * RS, full_.shape[1] * RS; M, z = mats(n, k, a, te, h, w); half = z * RS < .55; src = pic(n, k, half=True) if half else full_; g = RS * (2 if half else 1); A = M.copy(); A[:, :2] *= g; im = cv2.warpAffine(src, A, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    if "D" in a:   # a close picture that does not reach the edges melts into its own blurred surroundings
        I = cv2.invertAffineTransform(M); p = I @ np.float32([[0, W, W, 0], [0, 0, H, H], [1, 1, 1, 1]])
        if p[0].min() < 0 or p[1].min() < 0 or p[0].max() > w or p[1].max() > h:
            m = cv2.warpAffine(_edge(src.shape[1], src.shape[0]), A, (W, H), flags=cv2.INTER_LINEAR); o = cv2.resize(cv2.warpAffine(src, A * .125, (W // 8, H // 8), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT_101), (W // 8, H // 8)); o = cv2.resize(blur(o, 3.2 * S + .8), (W, H), interpolation=cv2.INTER_CUBIC) * .72; im = o + (im - o) * m[..., None]
        if "win" in FA.get(n, {}): v = FA[n]["win"]; m = cv2.warpAffine(_win(src.shape[1], src.shape[0], *v), A, (W, H), flags=cv2.INTER_LINEAR); im = im * m[..., None] + .035 * (1 - m[..., None])

    c = None
    if mt: q = pic(n, k, True); c = None if q is None else np.clip(cv2.warpAffine(q, M @ np.float32([[RS, 0, 0], [0, RS, 0], [0, 0, 1]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE), 0, 1)
    return np.clip(im, 0, 1), c, z
def _soft(p): h, w = p.shape[:2]; z = max(W / w, H / h) * 1.25; q = cv2.warpAffine(p, np.float32([[z, 0, W / 2 - w * z / 2], [0, z, H / 2 - h * z / 2]]), (W, H), flags=cv2.INTER_LINEAR); q = cv2.resize(q, (W // 8, H // 8), interpolation=cv2.INTER_AREA); return cv2.resize(blur(q, 9 * S), (W, H), interpolation=cv2.INTER_CUBIC) * .42
@functools.lru_cache(6)
def _bulge(cx, cy): x, y = grid(W, H); return np.exp(-((x - cx * S) / (430 * S)) ** 2 - ((y - cy * S) / (640 * S)) ** 2).astype(np.float32)
def turn(im, t, a):
    """a still page gets depth: the middle of the drawing moves further than its surroundings while the camera drifts"""
    k = a.get("par", 46) * S * (t - .5); b = _bulge(*a.get("bump", (540, 860))); X, Y = grid(W, H); return cv2.remap(im, X - k * b, Y + .45 * k * b, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
def crisp(im, n, z): s, k = ((1.0, .30) if CL[n].get("sr") else (2.3, .62)); return np.clip(im + k * (im - blur(im, s * S * max(1, min(1.6, z)))), 0, 1)
def clip(u, d, a, T):
    n = a["n"]; K = keys(n); t = clamp(u / d, -.4, 1.4)
    if not K: img = np.zeros((H, W, 3), np.float32); img[:] = (.02, .05, .035); return T(img)   # still being made
    te = t if a.get("sig") else .5 * expo(t, 6) + .5 * t if t > 0 else t; f = K[0] + (a["hold"] if "hold" in a else a.get("f", 0) + u * rate(n) * a.get("sp", 1)); f = clamp(f, K[0], K[-1]); k0, k1, q = pick(n, f); im, c, z = laid(n, k0 if q < .5 or ("D" in a and a.get("sp", 1) < .75) else k1, a, te, a.get("matte"))
    if "D" in a and a.get("sp", 1) < .75 and .05 < q and "hold" not in a and len(K) > 1: im = cv2.addWeighted(im, 1 - q, laid(n, k1, a, te)[0], q, 0)   # slow motion: neighbouring frames melt together with the face held still
    im = crisp(im, n, z); im = turn(im, t, a) if comic(n) else im; b = a.get("bp", 0 if comic(n) else .012); img = np.maximum(srgb2lin(np.maximum(im - b, 0) / (1 - b)), 0) * a.get("g", 1.4)
    if a.get("world"): img = mirror(img, n, k0, a, te)
    if c is not None: B = T(img * a.get("back", .80), "back"); return T(B + (img - B) * c[..., None], "front")
    return T(img)
# ------------------------------------------------------------------ the loop: the last planet is the light on his mask
def plate(): return _still.get_or(("plate",), lambda: np.load(f"{ROOT}/renders/cache/doomplate_{W}_{os.environ.get('TYPE', '1')}.npy").astype(np.float32))
def _ball(): cx, cy, r, _ = SC._proj(9999); return cx, cy, r
def _spot(n, k, a, te):
    h, w = CL[n]["size"] if "size" in CL[n] else [v * RS for v in pic(n, k).shape[:2]]; M, z = mats(n, k, a, te, h, w); x, y, D, r = TR[n][str(k)]; ox, oy, rr = FA[n]["ref"]; q = math.radians(r); p = M @ np.array([x + D * (ox * math.cos(q) - oy * math.sin(q)), y + D * (ox * math.sin(q) + oy * math.cos(q)), 1.0]); return p[0] / S, p[1] / S, rr * D * z / S
def mirror(img, n, k, a, te, p=1.0, blurry=0.0):
    """p = 1: the last frame of the film lies as a small reflection on the metal; p = 0: it fills the whole frame"""
    if not os.path.exists(f"{ROOT}/renders/cache/doomplate_{W}_{os.environ.get('TYPE', '1')}.npy"): return img
    cx, cy, R = _ball(); ax, ay, rr = _spot(n, k, a, te); s1 = rr / R; s = s1 ** p; Fx, Fy = (ax - s1 * cx) / (1 - s1), (ay - s1 * cy) / (1 - s1); Z = s / s1; sq = lerp(1, .84, p ** 3); L = plate()
    if Z > 1.001: img = cv2.warpAffine(img, np.float32([[Z, 0, Fx * S * (1 - Z)], [0, Z, Fy * S * (1 - Z)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    px, py = Fx + s * (cx - Fx), Fy + s * (cy - Fy); g = L
    lv = 0
    while s < .55 / 2 ** lv and lv < 3: lv += 1
    g = _still.get_or(("pl", lv), lambda: cv2.resize(L, None, fx=.5 ** lv, fy=.5 ** lv, interpolation=cv2.INTER_AREA)) if lv else L; q = 2 ** lv; M = np.float32([[s * sq * q, 0, (px - s * sq * cx) * S], [0, s * q, (py - s * cy) * S]]); g = cv2.warpAffine(g, M, (W, H), flags=cv2.INTER_LINEAR); x, y = grid(W, H); e = np.hypot((x / S - px) / sq, y / S - py) / (R * s); w = sm(.05, .55, p); ones = ((np.abs((x / S - px) / sq + cx * s - 540 * s) < 540 * s) & (np.abs(y / S - py + cy * s - 960 * s) < 960 * s)).astype(np.float32); ones = blur(ones, 14 * S * p + .3) if p > 0 else ones; m = ones * (1 - w) + w * smn(1.42, .98, e); o = lerp(1, .55, sm(.5, 1, p)); lum = img.max(2) if p > .5 else 1
    return zoomblur(img * (1 - m * o)[..., None] + g * (m * lerp(1, 1.15, p))[..., None], blurry, Fx, Fy)
def finale(u, d, a, T):
    u, d = u + a.get("off", 0), a.get("total", d); lp = a.get("loop", .46); dh = d - lp   # off, total: the last world can be cut into pieces
    if u <= dh: return SC.hero(u, dh, a, T)
    p = clamp((u - dh) / lp); e = eio(p) * .6 + .4 * p; s = TL.SLOTS[0]["a"]; n = s["n"]; k = pick(n, keys(n)[0] + s.get("f", 0))[0]; im, _, z = laid(n, k, s, 0.0); im = crisp(im, n, z); b = s.get("bp", .012); img = srgb2lin(np.maximum(im - b, 0) / (1 - b)) * s.get("g", 1.4); return mirror(img, n, k, s, 0.0, e, .16 * math.sin(math.pi * p))
# ------------------------------------------------------------------ three realities at once
def tri(u, d, a, T):
    t = u / d; e = ein(sm(.35, 1, t), 2.2); o = np.zeros((H, W, 3), np.float32); w0 = W / 3; x, y = grid(W, H); sl = (y - H / 2) * .10
    for i, (n, c, f, g) in enumerate(a["p"]):
        K = keys(n)
        if not K: continue
        im, _, z = laid(n, pick(n, K[0] + f + u * rate(n))[0], dict(c=c or ((.5, .5), (.5, .5)), z=(1.0, 1.12)), t); P = srgb2lin(crisp(im, n, z)) * g; c = W / 2 + (i - 1) * w0 * (1 - e); hw = w0 / 2 * (1 - .985 * e) - 4 * S; m = smn(hw + 1, hw - 1, np.abs(x - c - sl * (1 - e))); dy = (i - 1) * 150 * S * (1 - eout(min(1, t * 3))); mx = (x - c - sl * (1 - e)) / max(.02, 1 - .97 * e) + W / 2; p = cv2.remap(P, mx.astype(np.float32), (y + dy).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); o = o * (1 - m[..., None]) + p * m[..., None]; o += np.exp(-((np.abs(x - c - sl * (1 - e)) - hw) / (3 * S)) ** 2)[..., None] * srgb2lin(EMER) * .9
    o += (np.exp(-np.abs(x - W / 2 - sl * (1 - e)) / (S * (20 + 26 * e))) * 1.3 * e)[..., None] * np.float32([.35, 1, .6]); return T(o)
# ------------------------------------------------------------------ whole pictures: nothing is cut down to a slice; the picture ends in its own soft, dark surroundings
WF = f"{ROOT}/renders/wf"; WL = json.load(open(f"{ROOT}/data/wide.json")) if os.path.exists(f"{ROOT}/data/wide.json") else {}; BEAT = .685833
@functools.lru_cache(None)
def wkeys(n): return sorted(int(f[:5]) for f in os.listdir(f"{WF}/{n}") if f.endswith(".jpg"))
def whole(n, f):
    """(picture, its key, height and width in full pixels) f source frames after the first one; film from renders/wf, pages and cartoons from renders/cf"""
    if n in WL:
        K = wkeys(n); k = K[int(clamp(f, 0, len(K) - 1))]; rd = lambda: cv2.imread(f"{WF}/{n}/{k:05d}.jpg", cv2.IMREAD_REDUCED_COLOR_2 if RS == 2 else cv2.IMREAD_COLOR)[..., ::-1].astype(np.float32) / 255; P = _pic.get_or((n, k, "w"), rd)
    else: K = keys(n); k = pick(n, clamp(K[0] + f, K[0], K[-1]))[0]; P = pic(n, k)
    return P, k, P.shape[0] * RS, P.shape[1] * RS
WE = dict(ent=("walk", 1 / 2.490566, 417, 0, 1, 0), begin=("begin", .25, 234, 0, 2, 0), blast=("blast", .25, 234, 0, 2, 0), mask=("storm", .25, 310, 0, 5 / 3, 1963))   # film shot -> tracked eyes: clip, its scale, its left edge, top, scale of the whole picture, frame offset
def eyes(n, k):
    if n in WE: m, s, bx, by, z, o = WE[n]; q = TR[m]; j = str(min((int(v) for v in q), key=lambda v: abs(v - (k + o)))); x, y, D, r = q[j]; return (x * s + bx) * z, (y * s + by) * z
    q = TR[n]; j = str(min((int(v) for v in q), key=lambda v: abs(v - k))); return q[j][0], q[j][1]
def setpic(P, z, px, py, sx, sy, key, e=110, dark=.86):
    """picture point (px, py) lands on the frame point (sx, sy) at scale z; outside its edges the picture goes on as blurred, darkening light"""
    h, w = P.shape[0] * RS, P.shape[1] * RS; q = RS
    A = np.float32([[z * q, 0, sx - px * z], [0, z * q, sy - py * z]]); small_ = _pic.get_or((key, "s"), lambda: blur(cv2.resize(P, (max(8, w // 24), max(8, h // 24)), interpolation=cv2.INTER_AREA), 1.0)); B = np.float32([[z * w / small_.shape[1] / 8, 0, A[0, 2] / 8], [0, z * h / small_.shape[0] / 8, A[1, 2] / 8]])
    if z * q < .56: P = _pic.get_or((key, "h"), lambda: cv2.resize(P, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)); A[:, :2] *= 2
    im = cv2.warpAffine(P, A, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); x0, y0, x1, y1 = sx - px * z, sy - py * z, sx + (w - px) * z, sy + (h - py) * z; im = np.clip(im + .42 * (im - blur(im, 1.7 * S)), 0, 1)
    if y0 <= 1 and x0 <= 1 and x1 >= W - 1 and y1 >= H - 1: return im
    bg = cv2.warpAffine(small_, B, (W // 8, H // 8), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101); bg = cv2.resize(blur(bg, 5.5 * S + .6), (W, H), interpolation=cv2.INTER_CUBIC); x, y = grid(W, H); e *= S; m = np.ones((H, W), np.float32)
    if y0 > 1: m *= smn(y0, y0 + e, y)
    if y1 < H - 1: m *= smn(y1, y1 - e, y)
    if x0 > 1: m *= smn(x0, x0 + e, x)
    if x1 < W - 1: m *= smn(x1, x1 - e, x)
    d = np.maximum(np.maximum(np.maximum(y0 - y, y - y1), np.maximum(x0 - x, x - x1)), 0); bg = np.clip(bg, 0, 1) * (dark * (1 - .80 * smn(0, 640 * S, d)))[..., None]; return bg + (im - bg) * m[..., None]
def wide(u, d, a, T):
    n = a["n"]; t = clamp(u / d, -.3, 1.3); te = .35 * expo(t, 6) + .65 * t if t > 0 else t; r = 23.976 if n in WL else rate(n); P, k, h, w = whole(n, a["hold"] if "hold" in a else a.get("f", 0) + max(0, u) * r * a.get("sp", 1.0)); z0, z1 = a.get("z", (1.0, 1.05)); film_ = n in WL
    hh = a.get("hh", 860 if film_ else 1080 * h / w * 1.004)   # comic panels and cartoons: always the whole picture
    z = hh * S / h * lerp(z0, z1, te); e = a.get("e", 110 if film_ else 9); dk = a.get("dark", .86 if film_ else .50)
    if "eye" in a: ex, ey = eyes(n, k); im = setpic(P, z, ex, ey, a["eye"][0] * S, a["eye"][1] * S, (n, k), e, dk)
    else: (cx0, cx1) = a.get("c", (.5, .5)); half = W / 2 / z; px = clamp(lerp(cx0, cx1, te) * w, half, w - half) if w * z >= W else w / 2; im = setpic(P, z, px, h / 2, W / 2, a.get("y", 900) * S, (n, k), e, dk)
    b = .012 if film_ else 0; img = srgb2lin(np.maximum(im - b, 0) / (1 - b)) * a.get("g", 1.35); return T(img)
def stack(u, d, a, T):
    """several whole pictures on one screen, one above the other; each strip shoots in on its own beat fraction: p = [(name, first frame, speed, (pan from, to), light, beats after the cut), ...]"""
    L = a["p"]; N = len(L); gap = 10 * S; hs = (H - gap * (N - 1)) / N; o = np.zeros((H, W, 3), np.float32); o[:] = .0015
    for i, (n, f, sp, (c0, c1), g, at) in enumerate(L):
        v0 = u - at * BEAT; v = max(0, v0)   # before its turn a strip is already there, out of focus and almost dark
        t = clamp(v / max(.2, d - at * BEAT)); r = 23.976 if n in WL else rate(n); P, k, h, w = whole(n, f + v * r * sp); ya, yb = int(round(i * (hs + gap))), int(round(i * (hs + gap) + hs)); hh = yb - ya; z = max(hh / h, W / w) * lerp(1.0, 1.05, t); half = W / 2 / z; px = clamp(lerp(c0, c1, t) * w, half, w - half); cy = clamp(a.get("cy", {}).get(i, .5) * h, hh / 2 / z, h - hh / 2 / z); q = RS
        A = np.float32([[z * q, 0, W / 2 - px * z], [0, z * q, hh / 2 - cy * z]])
        if z * q < .56: P = _pic.get_or(((n, k), "h"), lambda: cv2.resize(P, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)); A[:, :2] *= 2
        im = cv2.warpAffine(P, A, (W, hh), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101); im = np.clip(im + .42 * (im - blur(im, 1.7 * S)), 0, 1); im = srgb2lin(im) * g; dim = blur(cv2.resize(im, (W // 8, hh // 8), interpolation=cv2.INTER_AREA), 3 * S); dim = cv2.resize(dim, (W, hh), interpolation=cv2.INTER_CUBIC) * .075
        if v0 < 0: o[ya:yb] = dim; continue
        o[ya:yb] = dim; im *= 1 + .5 * math.exp(-v * 16); e = eout(min(1, v / .15), 3)
        if e < 1: dx = (1 - e) * (1, -1)[i % 2] * W * 1.05; q2 = int(max(1, 260 * S * (1 - e))); im = cv2.blur(im, (q2 | 1, 1)); M = np.float32([[1, 0, dx], [0, 1, 0]]); m = cv2.warpAffine(np.ones((hh, W), np.float32), M, (W, hh)); im = cv2.warpAffine(im, M, (W, hh)); o[ya:yb] = o[ya:yb] * (1 - m[..., None]) + im
        else: o[ya:yb] = im
    return T(o)
# ------------------------------------------------------------------ pages of every reality, hanging in the dark
CARDS = [("c_god", 0), ("a_eyes", 8), ("c_trio", 0), ("begin", 30), ("c_white2", 0), ("a_split", 30), ("c_seat", 0), ("walk", 16), ("c_statue", 0), ("a_cape", 12), ("c_map", 0)]
@functools.lru_cache(12)
def card(i):
    n, f = CARDS[i]; K = keys(n)
    if not K: return np.zeros((40, 40, 4), np.float32)
    p = whole(n, f)[0] if n in WL else pic(n, pick(n, K[0] + f)[0]); h, w = p.shape[:2]; mw, mh = W * .74, H * .38; asp = clamp(w / h, .50, 2.6); cw, ch = min(w, h * asp), min(h, w / asp); p = p[int((h - ch) / 2):int((h + ch) / 2), int((w - cw) / 2):int((w + cw) / 2)]; z = min(mw / cw, mh / ch); im = cv2.resize(p, (int(cw * z), int(ch * z)), interpolation=cv2.INTER_AREA if z < 1 else cv2.INTER_CUBIC); im = srgb2lin(np.clip(im, 0, 1)) * (1.1 if comic(n) else 1.7); b = int(13 * S); ph, pw = im.shape[:2]; o = np.zeros((ph + 2 * b, pw + 2 * b, 4), np.float32); o[..., :3] = np.float32([.80, .82, .74]); o[..., 3] = 1; o[b - 2:b + ph + 2, b - 2:b + pw + 2, :3] = .002; o[b:b + ph, b:b + pw, :3] = im; return o   # every page is seen whole
if os.environ.get("CUT") != "original": SC.card = card
# ------------------------------------------------------------------ the God Emperor in layers
def god(u, d, a, T):
    n = "c_god"; K = keys(n); t = u / d
    if not K: img = np.zeros((H, W, 3), np.float32); img[:] = .1; return T(T(img, "back"), "front")
    te = .55 * expo(t, 5) + .45 * t; g = a.get("g", 1.0); x, y = grid(W, H); src = pic(n, K[0]); mt = pic(n, K[0], True); f = dict(c=((.52, .3), (.52, .3)), z=(1.25, 1.32)); img = srgb2lin(np.clip(blur(laid(n, K[0], f, te)[0], 9 * S), 0, 1)) * g * .20; r = np.hypot(x / S - 540, y / S - 760); img *= ((.30 + .70 * smn(1200, 200, r)) * (.35 + .65 * smn(260, 900, y / S)))[..., None]; glowdisc(img, 540, 900, 520, (1, .93, .74), .16 + .30 * math.exp(-u * 5)); img = SC.rays(img, 540, 700, .14, .5); T(img, "back")
    def lay(z, fy, dx=0.0): M = np.float32([[z * RS, 0, (540 + dx) * S - 1352 * z], [0, z * RS, fy * S - 360 * z]]); return np.clip(cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), 0, 1), np.clip(cv2.warpAffine(mt, M, (W, H), flags=cv2.INTER_LINEAR), 0, 1)
    z = lerp(1.72, 2.02, te) * S; im, c = lay(z, lerp(985, 955, te)); im = crisp(im, n, z); im = turn(im, t, dict(par=60, bump=(540, 1000))); sh = blur(np.roll(c, int(18 * S), 0), 30 * S); img *= (1 - .66 * sh * (1 - c))[..., None]; e = np.clip(blur(c, 7 * S) - c * 0, 0, 1) * (1 - c); img += (e * .55)[..., None] * np.float32([1, .95, .80]); F = srgb2lin(im) * g * (.82 + .30 * smn(1500, 600, y / S))[..., None]; img = img * (1 - c[..., None]) + F * c[..., None]; dust(img, u + 2, 110, 21, (1, .94, .78), .9, 1, 0, .5); return T(img, "front")
# ------------------------------------------------------------------ flying through the pages
def pages(u, d, a, T):
    r = np.random.default_rng(a.get("seed", 1)); N = 15; t = u / d; img = SC.space("void", 1, 40 * u, 0, 1.15, 6 * t, .9); cam = lerp(-260, 330 * N - 1500, .55 * t + .45 * eio(t)); L = []
    for i in range(N): s = (-1, 1)[i % 2]; L.append((330 * i - cam, i, s * (250 + r.uniform(0, 130)), r.uniform(-520, 520), -s * r.uniform(14, 32), r.uniform(-9, 9), r.uniform(-7, 7)))
    L = sorted([q for q in L if q[0] > -520], reverse=True)
    for z, i, x, y, ry, rx, rz in L:
        s = typo_tilt(card(i % len(CARDS)), 540 + x * 1500 / (1500 + z), 960 + y * 1500 / (1500 + z), 1.0, rx + 3 * math.sin(u * 2 + i), ry * (1 - .35 * t), rz + 5 * t, 1500, z); f = math.exp(-max(0, z) / 1700) * sm(-520, -160, z); s[..., :3] *= (f if z > 0 else 1) * (.72 if os.environ.get("TYPE", "1") != "0" else .60); over(img, s, 1 if z > -160 else f)
    dust(img, u, 150, 9, (.7, 1, .8), 1.0, 1, 0, 1.2); return T(img)
from typo import tilt as typo_tilt
