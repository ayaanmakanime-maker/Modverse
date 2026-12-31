"""Version 3, the flowing cut. Every picture fills the whole phone screen without being zoomed in, plays in true slow motion and melts into the next one.
  python src/smooth.py sheet out.jpg cols frame ...      single frames side by side             (S=.4 for small pictures)
  python src/smooth.py film out.mkv [first last]         all frames, 4 workers, parts in out.mkv.parts (finished parts are kept; REDO=10,11 makes those anew)
  python src/smooth.py need                              writes the list of in-between pictures the cut needs (renders/v3/need.json)
The cut itself is data: src/flow.py"""
import os, sys, json, math, time, functools, subprocess
os.environ.setdefault("OMP_NUM_THREADS", "1")
import cv2, numpy as np
from scipy.interpolate import CubicSpline
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); V3 = f"{ROOT}/renders/v3"
S = float(os.environ.get("S", 1)); W, H = int(round(540 * S)) * 2, int(round(960 * S)) * 2; FPS = 60
if __name__ == "__main__": cv2.setNumThreads(1)
clamp = lambda x, a=0.0, b=1.0: a if x < a else b if x > b else x
lerp = lambda a, b, t: a + (b - a) * t
def sm(a, b, x): t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t)
def smn(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def ease(p, k=2.6): p = clamp(p); return p ** k / (p ** k + (1 - p) ** k)      # soft start, fast middle, soft landing; no bounce anywhere
def blur(a, s): return cv2.GaussianBlur(a, (0, 0), s) if s > .3 else a
_x = np.arange(256) / 255.; LIN = np.where(_x <= .04045, _x / 12.92, ((_x + .055) / 1.055) ** 2.4).astype(np.float32)
def lin(u8): return cv2.LUT(u8, LIN)
def srgb(x): return np.where(x <= .0031308, x * 12.92, 1.055 * np.power(np.maximum(x, 1e-9), 1 / 2.4) - .055)
class LRU(dict):
    def __init__(s, n): super().__init__(); s.n = n
    def of(s, k, f):
        if k in s: v = s.pop(k); s[k] = v; return v
        v = f(); s[k] = v
        while len(s) > s.n: s.pop(next(iter(s)))
        return v
# ------------------------------------------------------------------ pictures
_low, _hi, _ext, _mid, _dis = LRU(24), LRU(6), LRU(24), LRU(6), None
def dis():
    global _dis
    if _dis is None: _dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); _dis.setUseSpatialPropagation(True)
    return _dis
def flow(a, b): return dis().calc(cv2.cvtColor(a, cv2.COLOR_BGR2GRAY), cv2.cvtColor(b, cv2.COLOR_BGR2GRAY), None)
@functools.lru_cache(8)
def _grid(h, w): x, y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); return np.dstack([x, y])
def warp(im, f): g = _grid(*f.shape[:2]) + f; return cv2.remap(im, g[..., 0], g[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
LOWW = 960; CALM = dict(mask=1.5, silh=1.2, thorhd=1.0, prof=.9, ground=1.7)   # how strongly flicker is evened out
class Clip:
    """moving picture: low (geometry), hi (what is seen), ext (painted surroundings), mid (in-between pictures from RIFE)"""
    def __init__(s, n):
        s.n = n; s.dir = f"{ROOT}/renders/cf/{n}" if n.startswith("a_") else f"{ROOT}/renders/wf/{n}"; s.fr = sorted(int(f[:5]) for f in os.listdir(s.dir) if f[:5].isdigit() and f.endswith(".jpg")); s.a = s.fr[0]; s.step = max(1, s.fr[1] - s.fr[0]) if len(s.fr) > 1 else 1; s.n_ = len(s.fr)
        s.hid = f"{V3}/hi/{n}" if os.path.isdir(f"{V3}/hi/{n}") else s.dir; d = f"{V3}/ext/{n}"; s.ex = sorted(int(f[:5]) for f in os.listdir(d) if len(f) == 9) if os.path.isdir(d) else []
        h, w = cv2.imread(f"{s.dir}/{s.fr[0]:05d}.jpg").shape[:2]; s.asp = w / h; s.nat = next((cv2.imread(q).shape[0] for q in (f"{s.hid}/{f:05d}.jpg" for f in s.fr) if s.hid != s.dir and os.path.exists(q)), 0)   # height of the enhanced pictures
        q = np.array([cv2.imread(f"{s.dir}/{f:05d}.jpg", cv2.IMREAD_REDUCED_COLOR_8).astype(np.float32).mean() for f in s.fr]) if CALM.get(n) else np.ones(s.n_); k = np.exp(-.5 * (np.arange(-9, 10) / 3.5) ** 2); p = np.pad(q, 9, mode="reflect" if s.n_ > 9 else "edge"); s.gain = np.clip((np.convolve(p, k / k.sum(), "valid") / q) ** CALM.get(n, 0), .45, 2.0)
    def bright(s, f): i = int(clamp(math.floor(f), 0, s.n_ - 1)); j = min(i + 1, s.n_ - 1); u = f - i; return float(s.gain[i] * (1 - u) + s.gain[j] * u)
    def path(s, i): return f"{s.dir}/{s.fr[int(clamp(i, 0, s.n_ - 1))]:05d}.jpg"
    def low(s, i): return _low.of((s.n, i), lambda: (lambda im: cv2.resize(im, (LOWW, round(LOWW / s.asp)), interpolation=cv2.INTER_AREA))(cv2.imread(s.path(i))))
    def hi(s, i, hh):
        def f():
            p = f"{s.hid}/{s.fr[int(clamp(i, 0, s.n_ - 1))]:05d}.jpg"; im = cv2.imread(p if os.path.exists(p) else s.path(i)); z = hh / im.shape[0]; ww = round(hh * s.asp)   # always exactly this size: a picture that is a few pixels wider would hop
            if im.shape[0] == hh and abs(im.shape[1] - ww) <= 2: im = im[:, :ww] if im.shape[1] >= ww else cv2.copyMakeBorder(im, 0, 0, 0, ww - im.shape[1], cv2.BORDER_REPLICATE)
            elif im.shape[:2] != (hh, ww): im = cv2.resize(im, (ww, hh), interpolation=cv2.INTER_AREA if z < .9 else cv2.INTER_CUBIC)
            if not os.path.exists(p) or s.hid == s.dir and not s.n.startswith("a_"): im = cv2.addWeighted(im, 1.35, blur(im, 1.9 * hh / 1200), -.35, 0)
            return im
        return _hi.of((s.n, i, hh), f)
    def key(s, f): i = int(math.floor(f)); return i, int(round((f - i) * 48))
    def at(s, f, hh):
        """film picture at source time f (frames, fractional), hh pixels high"""
        f = clamp(f, 0, s.n_ - 1); i, q = s.key(f)
        if q == 48: i, q = i + 1, 0
        if q == 0 or i >= s.n_ - 1: return s.hi(i, hh)
        return _mid.of((s.n, i, q, hh), lambda: s._between(i, q, hh))
    def _between(s, i, q, hh):
        u = q / 48; L0, L1 = s.low(i), s.low(i + 1); p = f"{V3}/mid/{s.n}/{s.fr[int(i)]:05d}_{q:02d}.jpg"; lh, lw = L0.shape[:2]
        if os.path.exists(p): M = cv2.resize(cv2.imread(p), (lw, lh), interpolation=cv2.INTER_AREA); f0, f1 = flow(M, L0), flow(M, L1)
        else:   # quick stand-in for previews
            a, b = flow(L0, L1), flow(L1, L0); f0, f1 = warp(b, -(1 - u) * 0 + 0 * b) * 0 - u * a, -(1 - u) * b; m0, m1 = warp(L0, f0), warp(L1, f1); M = cv2.addWeighted(m0, 1 - u, m1, u, 0)
        e0 = blur(np.abs(warp(L0, f0).astype(np.float32) - M).max(2), 2.0); e1 = blur(np.abs(warp(L1, f1).astype(np.float32) - M).max(2), 2.0)
        w0, w1, wm = (1 - u) * np.exp(-(e0 / 9) ** 2) + 1e-4, u * np.exp(-(e1 / 9) ** 2) + 1e-4, .06 * (1 - np.exp(-(np.minimum(e0, e1) / 12) ** 2)); t = w0 + w1 + wm; ow = round(hh * s.asp); up = lambda a: cv2.resize(a, (ow, hh), interpolation=cv2.INTER_LINEAR)
        w0, w1, wm = up(w0 / t)[..., None], up(w1 / t)[..., None], up(wm / t)[..., None]; k = np.float32([ow / lw, hh / lh]); A = warp(s.hi(i, hh), up(f0) * k); B = warp(s.hi(i + 1, hh), up(f1) * k); o = A * w0 + B * w1
        if wm.max() > .02: o += up(M) * wm
        return np.clip(o + .5, 0, 255).astype(np.uint8)
    def around(s, f):
        """painted surroundings at source time f -> picture 640 wide, rows above the film picture, film rows"""
        x = float(np.interp(clamp(f, 0, s.n_ - 1), np.arange(s.n_), s.fr)); E = s.ex; rd = lambda k: _ext.of((s.n, k), lambda: cv2.imread(f"{V3}/ext/{s.n}/{k:05d}.jpg")); hh = round(640 / s.asp); t = int(round(hh * .40))
        if not E: return None, t, hh
        j = int(np.searchsorted(E, x)); k0, k1 = E[max(0, j - 1)], E[min(j, len(E) - 1)]; k0 = k1 if x >= k1 else k0
        if k0 == k1 or x <= k0: return rd(k0), t, hh
        def f_():
            a, b = rd(k0), rd(k1); u = (x - k0) / (k1 - k0)
            if s.n.startswith("a_"): u = sm(.2, .8, u); return cv2.addWeighted(a, 1 - u, b, u, 0)   # drawings jump too far from one to the next to be bent into each other
            fa, fb = _ext.of((s.n, k0, k1, "f"), lambda: (flow(a, b), flow(b, a))); return cv2.addWeighted(warp(a, -u * fa), 1 - u, warp(b, -(1 - u) * fb), u, 0)
        return _ext.of((s.n, round(x * 48)), f_), t, hh
class Still:
    """comic picture, already painted to full height; a depth map lets the camera slide around it"""
    def __init__(s, n):
        s.n = n; m = json.load(open(f"{V3}/still/{n}.json")); s.top, s.fh, s.asp = m["top"], m["h"], m["w"] / m["h"]; s.n_ = 1; s.pic = {}
    def load(s, hh):
        def f():
            im = cv2.imread(f"{V3}/still/{s.n}.jpg"); z = hh / s.fh; im = cv2.resize(im, None, fx=z, fy=z, interpolation=cv2.INTER_AREA if z < 1 else cv2.INTER_CUBIC); p = f"{V3}/still/{s.n}_d.png"
            d = cv2.resize(cv2.imread(p, 0), (im.shape[1] // 4, im.shape[0] // 4), interpolation=cv2.INTER_AREA).astype(np.float32) / 255 if os.path.exists(p) else None; return im, d, s.top * z
        return _hi.of((s.n, hh), f)
_src = {}
def src(n):
    if n not in _src: _src[n] = Still(n) if n.startswith("c_") else Clip(n)
    return _src[n]
# ------------------------------------------------------------------ one shot, seen through its camera
import flow as TL
SH = TL.SHOTS; BEAT = TL.BEAT; sec = lambda b: b * BEAT; N = int(round(sec(TL.BEATS) * FPS))
for i, s in enumerate(SH):
    s["i"] = i; s["e"] = SH[i + 1]["b"] if i + 1 < len(SH) else TL.BEATS; s["in"] = s.get("tr", ("cut", 0.0, {})); pre = s["in"][1] * s["in"][2].get("lead", .5); s["t0"] = sec(s["b"] - pre)
for i, s in enumerate(SH): nx = SH[i + 1]["in"] if i + 1 < len(SH) else TL.LOOP; s["t1"] = sec(s["e"] + nx[1] * (1 - nx[2].get("lead", .5))) if i + 1 < len(SH) else sec(TL.BEATS); s["out"] = nx
def ramp(u, a):
    """playing speed inside a shot: quick at both ends, slow in the middle. a = 0 steady"""
    x = 2 * u - 1; return lerp(u, .5 + .5 * math.copysign(abs(x) ** 3, x), a)
def surge(t, a):
    """time that runs a little faster on each beat and a little slower between beats (once the drums play, and not where the song holds its breath)"""
    b = t / BEAT; k = sm(TL.DRUMS - .5, TL.DRUMS + .5, b) * (1 - sm(TL.BEATS - 1.6, TL.BEATS - .8, b))
    for x, y in TL.STOPS: k *= 1 - sm(x - .4, x, b) * (1 - sm(y, y + .5, b))
    return t + a * k * BEAT / (2 * math.pi) * math.sin(2 * math.pi * (b - .06))
def tau(s, t): u = clamp((surge(t, s.get("vel", .62)) - s["t0"]) / (s["t1"] - s["t0"]), s.get("pre", 0)); f0, f1 = s.get("fr", (0, 0)); return lerp(f0, f1, ramp(u, s.get("ramp", .35)))
def cam(s, t):
    u = (surge(t, .55) - s["t0"]) / (s["t1"] - s["t0"]); K = s["cam"]; dx, dy = .0032 * math.sin(2 * math.pi * t / 5.3), .0055 * math.sin(2 * math.pi * t / 6.7)   # the camera never stands quite still
    if len(K) == 2: a, b = K; return lerp(a[0], b[0], u) + dx, lerp(a[1], b[1], u) + dy, math.exp(lerp(math.log(a[2]), math.log(b[2]), u))
    if "_sp" not in s: x = [k[3] for k in K]; s["_sp"] = CubicSpline(x, [[k[0], k[1], math.log(k[2])] for k in K], bc_type="natural")
    c = s["_sp"](u); return float(c[0]) + dx, float(c[1]) + dy, math.exp(float(c[2]))
def bolt(o, c, f, P, mx, my, pw, ph, seam):
    """lets the lightning of the split mask run on beyond the top and bottom edge of its picture (paths measured by bolt.py; the present place, width and strength are read from the picture itself)"""
    D = _ext.of("bolt", lambda: json.load(open(f"{V3}/bolt.json"))); i = int(f); u = f - i; oh, ow = o.shape[:2]; h, w = P.shape[:2]; px = pw / 1848
    for side, up in (("top", True), ("bottom", False)):
        A, B = D[side][i], D[side][min(i + 1, c.n_ - 1)]
        if not A and not B: continue
        A, B = A or B, B or A; m = min(len(A["x"]), len(B["x"])); X = lerp(np.array(A["x"][:m]), np.array(B["x"][:m]), u); Wd = lerp(np.array(A["w"][:m]), np.array(B["w"][:m]), u); x0 = X[0] * w; r = int(.045 * w); a = int(clamp(x0 - r, 0, w - 2 * r)); R = P[2:9] if up else P[-9:-2]; v = R[:, a:a + 2 * r, 1:].min(2).mean(0); v = np.convolve(v, np.ones(5) / 5, "same"); k = int(v.argmax()); st = sm(80, 200, float(v[k]))
        if st <= 0: continue
        l = q = k; cut = .82 * v[k]
        while l > 0 and v[l - 1] > cut: l -= 1
        while q < 2 * r - 1 and v[q + 1] > cut: q += 1
        dx = (a + (l + q + 1) / 2) / w - X[0]; wd = (q - l + 1) / w; Y = np.arange(oh, dtype=np.float32) + .5; K = ((my - Y) if up else (Y - my - ph)) / ph; rows = np.where((K > -.027) & (K < .75))[0]
        if not len(rows): continue
        K = K[rows]; g = np.arange(m) * D["step"]; j = min(m - 1, 7); ko = g[j]; e = np.interp(K, g[:j + 1], X[:j + 1]) + np.maximum(K - ko, 0) * clamp((X[j] - X[0]) / ko, -.32, .32) + np.minimum(K, 0) * (X[1] - X[0]) / D["step"] + .0035 * smn(.02, .14, K) * (np.sin(K * 23 + 2 * up) + .5 * np.sin(K * 57 + 1)); xc = mx + pw * (2 * X[0] - e + dx); b = lerp(wd, np.interp(K, g, Wd), smn(0, .06, K)) * (1 - .3 * smn(.05, .6, K)) * (1 + .16 * smn(0, .05, K) * np.sin(K * 34 + 3 * up)); sl = np.gradient(xc, rows.astype(np.float32)) if len(rows) > 2 else np.zeros(len(rows)); sl = np.convolve(np.pad(sl, 4, mode="edge"), np.ones(9) / 9, "valid")
        d = np.abs(np.arange(ow, dtype=np.float32)[None] + .5 - xc[:, None].astype(np.float32)) / np.sqrt(1 + sl ** 2)[:, None].astype(np.float32) - np.maximum(b * pw / 2 - 4.7 * px, .5 * px)[:, None].astype(np.float32); d = np.maximum(d, 0) / (13 * px); z = np.exp(-d ** 1.6) * st; y = np.dstack([.68 * z ** 1.4, .965 * z, .955 * z]) * 255; o[rows] += lin(y.astype(np.uint8)) * (1 - smn(0, seam, -K - .004))[:, None, None].astype(np.float32)   # comes in exactly as the picture fades out
    return o
def canvas(s, t, win, q):
    """what the camera of shot s sees at film second t inside win = (x0, y0, x1, y1), screen pixels, which may reach beyond the screen; q = output pixels per screen pixel. Linear light."""
    x0, y0, x1, y1 = map(float, win); ow, oh = max(2, int(round((x1 - x0) * q))), max(2, int(round((y1 - y0) * q))); cx, cy, Hf = cam(s, t); c = src(s["n"]); hs = max(48, int(math.ceil(max(k[2] for k in s["cam"]) * S * s.get("res", 1.0) / 16)) * 16); hs = c.nat if isinstance(c, Clip) and c.nat and abs(c.nat / hs - 1) < .02 else hs
    if isinstance(c, Still):
        P, D, top = c.load(hs); z = Hf * S / hs * q; w = hs * c.asp; mx, my = ow / 2 + (W / 2 - (x0 + x1) / 2) * q - cx * w * z, oh / 2 + (H / 2 - (y0 + y1) / 2) * q - (cy * hs + top) * z
        if D is None or not s.get("par"): o = cv2.warpAffine(P, np.float32([[z, 0, mx], [0, z, my]]), (ow, oh), flags=cv2.INTER_LINEAR if z < 1.05 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101)
        else:
            u = (t - s["t0"]) / (s["t1"] - s["t0"]); px, py, pz = s["par"]; v = 2 * u - 1; g = _grid(oh, ow); X, Y = (g[..., 0] - mx) / z, (g[..., 1] - my) / z; d = cv2.remap(D, X / 4, Y / 4, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101) - .5; k = hs / 1200.
            o = cv2.remap(P, X - d * px * v * k - d * pz * v * (X - cx * w) / w, Y - d * py * v * k - d * pz * v * (Y - cy * hs - top) / hs, cv2.INTER_LINEAR if z < 1.05 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101)
        o = lin(o)
    else:
        f = tau(s, t); P = c.at(f, hs); E, tp, eh = c.around(f); h, w = P.shape[:2]; z = Hf * S / h * q; mx, my = ow / 2 + (W / 2 - (x0 + x1) / 2) * q - cx * w * z, oh / 2 + (H / 2 - (y0 + y1) / 2) * q - cy * h * z
        o = lin(cv2.warpAffine(P, np.float32([[z, 0, mx], [0, z, my]]), (ow, oh), flags=cv2.INTER_LINEAR if z < 1.05 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101)); fy = (np.arange(oh, dtype=np.float32) - my) / (z * h); fe = s.get("seam", .07)
        a = smn(0, fe, fy - .004) * smn(0, fe, .996 - fy)
        if a.min() < .999 and E is not None:
            k = w / 640; ze = z * k; e = lin(cv2.warpAffine(E, np.float32([[ze, 0, mx], [0, ze, my - tp * ze]]), (ow, oh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)); rows = np.where(a < .999)[0]; e = blur(e, 1.3 * ze) if ze > .5 else e; a = a[:, None, None]; o = o * a + e * (1 - a)
        if s.get("bolt"): o = bolt(o, c, clamp(f, 0, c.n_ - 1), P, mx, my, w * z, h * z, fe)
    g = np.float32(s.get("rgb", (1, 1, 1))[::-1]) * s.get("g", 1.0) * (1.0 if isinstance(c, Still) else c.bright(clamp(tau(s, t), 0, c.n_ - 1))); return o * g
def layer(s, t, X):
    """shot s at film second t, moved by the transforms X = [(scale, degrees, dx, dy, pivot x, pivot y), ...]; several transforms are averaged: that is the motion blur"""
    if len(X) == 1 and abs(X[0][0] - 1) < 1e-4 and abs(X[0][1]) < 1e-3 and abs(X[0][2]) + abs(X[0][3]) < .02: return canvas(s, t, (0, 0, W, H), 1.0)
    C = np.float32([[0, 0], [W, 0], [0, H], [W, H]]); lo, hi_, Ms = np.array([1e9, 1e9]), -np.array([1e9, 1e9]), []
    for (z, r, dx, dy, px, py) in X:
        c, n = z * math.cos(math.radians(r)), z * math.sin(math.radians(r)); M = np.array([[c, -n, px + dx - c * px + n * py], [n, c, py + dy - n * px - c * py], [0, 0, 1.0]]); I = np.linalg.inv(M); p = C @ I[:2, :2].T + I[:2, 2]; lo, hi_ = np.minimum(lo, p.min(0)), np.maximum(hi_, p.max(0)); Ms.append(M)
    lim = 1.5; lo = np.maximum(lo - 4, [-lim * W, -lim * H]); hi_ = np.minimum(hi_ + 4, [(1 + lim) * W, (1 + lim) * H]); zz = max(x[0] for x in X); q = clamp(zz, .45, 1.3); hi_ = lo + np.ceil((hi_ - lo) * q) / q; C_ = canvas(s, t, (lo[0], lo[1], hi_[0], hi_[1]), q); T = np.array([[1 / q, 0, lo[0]], [0, 1 / q, lo[1]], [0, 0, 1.0]]); o = None
    for M in Ms: m = (M @ T)[:2].astype(np.float32); a = cv2.warpAffine(C_, m, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101); o = a if o is None else cv2.add(o, a, o)
    return o / len(Ms)
# ------------------------------------------------------------------ from one shot to the next
SHUT = 1.35 / FPS   # how long the shutter stays open: a little longer than a frame, so fast moves turn to silk
def times(t, reach, step=4.5, most=22): n = int(clamp(math.ceil(reach / step), 1, most)); return [t] if n == 1 else [t + SHUT * ((k + .5) / n - .5) for k in range(n)]
def mix(a, b, m): r = np.sqrt(np.maximum(a, 0)) * (1 - m) + np.sqrt(np.maximum(b, 0)) * m; return r * r   # blend as the eye sees it: neither picture bursts in
def anchor(s, t):
    """where the face of shot s stands on the screen (eyes: x, y, size)"""
    A = s["eyes"]; f = clamp((t - s["t0"]) / (s["t1"] - s["t0"])); ex, ey, ed = [lerp(a, b, f) for a, b in zip(A[0], A[-1])]; cx, cy, Hf = cam(s, t); w = src(s["n"]).asp; return W / 2 + (ex - cx) * w * Hf * S, H / 2 + (ey - cy) * Hf * S, ed * w * Hf * S
def join(A, B, t, kind, L, o):
    """A flows into B; L = seconds it takes, o = options"""
    T = sec(B["b"]); ld = o.get("lead", .5); P = lambda x: clamp((x - (T - L * ld)) / L); k = o.get("k", 2.4); E = lambda x: ease(P(x), k); e = E(t); de = abs(E(t + SHUT / 2) - E(t - SHUT / 2)); c = (W / 2, H / 2)
    if kind == "zoom":     # one long push (z > 1) or pull (z < 1) through both pictures, with a hint of turn
        z = math.log(o.get("z", 2.0)); r = o.get("rot", 0); px, py = o.get("at", (.5, .5)); px, py = px * W, py * H; ts = times(t, de * abs(z) * H * .5 * 1.1 + de * abs(math.radians(r)) * H * .5); f = lambda x, d: (math.exp(z * (E(x) - d)), r * (E(x) - d), 0, 0, px, py)
        m = sm(.30, .70, e); a = layer(A, t, [f(x, 0) for x in ts]) if m < 1 else 0; b = layer(B, t, [f(x, 1) for x in ts]) if m > 0 else 0; return a if m <= 0 else b if m >= 1 else mix(a, b, m)
    if kind == "slide":    # the camera glides from one picture to its neighbour, the seam between them is a wide blend
        dx, dy = o.get("d", (1, 0)); D = (dx * W, dy * H); L_ = W if dx else H; g = o.get("seam", .30) * W; k = max(0, int(round(de * L_ * .66 - 1))); k1, k2 = 1 + 2 * (k // 2), 1 + 2 * ((k + 1) // 2); m = k + 4   # odd widths only: an even one would move the picture
        def side(s, q): ox, oy = D[0] * q, D[1] * q; c = canvas(s, t, (ox - m, oy, ox + W + m, oy + H) if dx else (ox, oy - m, ox + W, oy + H + m), 1.0); z = lambda n: (n, 1) if dx else (1, n); c = cv2.blur(cv2.blur(c, z(k1)), z(k2)) if k else c; return c[:, m:m + W] if dx else c[m:m + H]   # blurred twice: streaks that fade out at both ends
        ax = np.arange(L_, dtype=np.float32); ax = ax if (dx or dy) > 0 else L_ - ax; w = smn(-g, g, ax - lerp(L_ + g, -g, e)); w = w[None, :, None] if dx else w[:, None, None]
        if w.max() <= 0: return side(A, e)
        if w.min() >= 1: return side(B, e - 1)
        return mix(side(A, e), side(B, e - 1), w)
    if kind == "eye":      # through the eye of the mask into the next place
        z = math.log(o.get("z", 6.0)); ex, ey, ed = anchor(A, t); ex += o.get("side", 0) * ed / 2; q = lambda x: (math.exp(z * E(x)), 0, (c[0] - ex) * E(x), (c[1] - ey) * E(x), ex, ey); ts = times(t, de * z * H * .55); a = layer(A, t, [q(x) for x in ts]); zb = o.get("zb", .55); b = layer(B, t, [(math.exp(-math.log(zb) * (E(x) - 1)), 0, 0, 0, *c) for x in ts])
        x, y = ex + (c[0] - ex) * e, ey + (c[1] - ey) * e; r = o.get("r", (.13, .055)); grow = math.exp(z * e) * sm(0, .55, e) * (1 + 2.2 * e ** 3); X = _grid(H, W); d = np.sqrt(((X[..., 0] - x) / (r[0] * W * grow + 1)) ** 2 + ((X[..., 1] - y) / (r[1] * H * grow + 1)) ** 2); m = (1 - smn(.45, 1.25, d)) * sm(0, .12, e); m = m + (1 - m) * sm(.72, .97, e); m = m[..., None]; return mix(a, b, m)
    if kind == "melt":     # the lights of one picture turn into the lights of the next
        a, b = layer(A, t, [(1 + o.get("push", .06) * e, 0, 0, 0, *c)]), layer(B, t, [(1 + o.get("push", .06) * (e - 1), 0, 0, 0, *c)]); la = blur(cv2.resize(a.max(2), (W // 8, H // 8), interpolation=cv2.INTER_AREA), 7 * S); la = la / (la + .18); la = cv2.resize(la, (W, H), interpolation=cv2.INTER_LINEAR); w = .55
        p = P(t); m = smn(0, 1, (p * (1 + w) - w * (1 - la)) if o.get("bright", 1) else (p * (1 + w) - w * la))[..., None]; gl = math.sin(math.pi * p) ** 2 * o.get("glow", .5); r = mix(a, b, m)   # the light swells, it is not switched on
        if gl > .001: s_ = cv2.resize(r, (W // 6, H // 6), interpolation=cv2.INTER_AREA); s_ = blur(s_, 16 * S); r = r + cv2.resize(s_, (W, H), interpolation=cv2.INTER_LINEAR) * gl * np.float32(o.get("tint", (1, 1, 1))[::-1])
        return r
    if kind == "face":     # same face, next reality: the eyes stay where they are while the world changes
        ax, ay, ad = anchor(A, t); bx, by, bd = anchor(B, t); x, y, d = lerp(ax, bx, e), lerp(ay, by, e), math.exp(lerp(math.log(ad), math.log(bd), e)); a = layer(A, t, [(d / ad, 0, x - ax, y - ay, ax, ay)]); b = layer(B, t, [(d / bd, 0, x - bx, y - by, bx, by)]); p = P(t); m = sm(.18, .82, p)
        la = blur(cv2.resize(b.max(2), (W // 8, H // 8), interpolation=cv2.INTER_AREA), 4 * S); la = cv2.resize(la / (la + .15), (W, H), interpolation=cv2.INTER_LINEAR)[..., None]; m = np.clip(m + (la - .5) * .5 * math.sin(math.pi * p), 0, 1); return mix(a, b, m)
    return mix(layer(A, t, [(1, 0, 0, 0, *c)]), layer(B, t, [(1, 0, 0, 0, *c)]), sm(0, 1, P(t)))
def picture(t):
    """linear picture at film second t, before the common look"""
    i = max([0] + [j for j, s in enumerate(SH) if s["t0"] <= t]); B = SH[i]
    if i and t < SH[i - 1]["t1"]: return join(SH[i - 1], B, t, B["in"][0], sec(B["in"][1]), B["in"][2])
    if i == len(SH) - 1 and t > sec(TL.BEATS - TL.LOOP[1]):   # the end melts into the opening picture, so the film can run round and round
        m = sm(0, 1, (t - sec(TL.BEATS - TL.LOOP[1])) / sec(TL.LOOP[1])); return mix(layer(B, t, [(1, 0, 0, 0, W / 2, H / 2)]), layer(SH[0], t - sec(TL.BEATS), [(1, 0, 0, 0, W / 2, H / 2)]), m)
    return layer(B, t, [(1, 0, 0, 0, W / 2, H / 2)])
# ------------------------------------------------------------------ the common look
@functools.lru_cache(1)
def _vig(): g = _grid(H, W); r = np.sqrt(((g[..., 0] - W / 2) / (W * .80)) ** 2 + ((g[..., 1] - H * .47) / (H * .66)) ** 2); return (1 - .46 * smn(.42, 1.25, r))[..., None].astype(np.float32)
@functools.lru_cache(1)
def _grain(): r = np.random.default_rng(9); return [blur(r.normal(size=(H, W)).astype(np.float32), .6 * max(S, .6))[..., None] for _ in range(5)]
@functools.lru_cache(1)
def _motes(): r = np.random.default_rng(21); n = 46; return r.uniform(0, 1, (n, 2)), r.uniform(.15, 1, n) ** 2.2, r.uniform(0, 6.28, n), r.uniform(.6, 1.4, n)
def motes(img, t):
    """a few soft specks of light float through the whole film, across every change of picture; none in front of the actors"""
    b = t / BEAT; k_ = TL.MOTES * (1 - sm(22.5, 23.2, b) * (1 - sm(27.8, 28.6, b))) * (1 - sm(32.1, 32.6, b) * (1 - sm(33.6, 34.1, b)))
    if k_ < .01: return img
    P, z, ph, sp = _motes(); L = np.zeros((H // 2, W // 2), np.float32)
    for (x, y), d, p, v in zip(P, z, ph, sp):
        X = ((x + .010 * v * t + .02 * math.sin(.5 * v * t + p)) % 1.1 - .05) * W / 2; Y = ((y - .022 * v * (.4 + d) * t) % 1.1 - .05) * H / 2; r = (1.3 + 9 * d) * S; a = (.05 + .20 * (1 - d) ** 2) * (.5 + .5 * math.sin(.9 * v * t + p)); k = int(r * 3) + 2; x0, y0 = int(X) - k, int(Y) - k
        if x0 < 0 or y0 < 0 or x0 + 2 * k >= W // 2 or y0 + 2 * k >= H // 2: continue
        g = _grid(2 * k, 2 * k); L[y0:y0 + 2 * k, x0:x0 + 2 * k] += a * np.exp(-((g[..., 0] + x0 - X) ** 2 + (g[..., 1] + y0 - Y) ** 2) / (r * r))
    return img + cv2.resize(L, (W, H), interpolation=cv2.INTER_LINEAR)[..., None] * np.float32((.52, .80, .62)) * k_
def curve(x): a, b, c, d, e = 2.51, .03, 2.43, .59, .14; return np.clip(x * (a * x + b) / (x * (c * x + d) + e), 0, 1)
def look(img, t, n):
    img = motes(img, t); q = cv2.resize(img, (W // 4, H // 4), interpolation=cv2.INTER_AREA); y = q @ np.float32((.07, .72, .21)); q = q * smn(.22, .95, y)[..., None]; g = blur(q, 5 * S) * .5 + blur(q, 17 * S) * .5; b = t / BEAT; pulse = 1 + .16 * math.exp(-3.2 * ((b - TL.DRUMS) % 1)) * (TL.DRUMS <= b < TL.BEATS - 1 and not any(x <= b < y_ for x, y_ in TL.STOPS))
    img = img + cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR) * .34 * pulse; img = img * _vig(); x = curve(img * .92); x = np.clip(x + (x - blur(x, 1.5 * S)) * .38, 0, 1); l = x @ np.float32((.07, .72, .21)); l = l[..., None]; x = l + (x - l) * 1.10
    sh = 1 - smn(0, .38, l); hi = smn(.45, 1.0, l); x = x * (1 + sh * np.float32((.02, .035, -.05))) + sh * np.float32((.0035, .0045, .0010)) + hi * np.float32((-.030, .004, .020)); o = srgb(np.clip(x, 0, 1)) * 255; o = o + _grain()[(n * 3) % 5] * (2.0 * (1 - .55 * l)); return np.clip(o + .5, 0, 255).astype(np.uint8)
# ------------------------------------------------------------------ the one word
@functools.lru_cache(4)
def _word(txt, size, track, font):
    from PIL import Image, ImageDraw, ImageFont
    k = 2; f = ImageFont.truetype(f"{ROOT}/assets/fonts/{font}.ttf", int(size * S * k)); w = [f.getlength(c) for c in txt]; T = track * size * S * k; im = Image.new("L", (int(sum(w) + T * (len(txt) - 1)) + int(120 * S * k), int(size * S * k * 1.9)), 0); d = ImageDraw.Draw(im); x = 60 * S * k
    for c, a in zip(txt, w): d.text((x, im.height / 2), c, font=f, fill=255, anchor="lm"); x += a + T
    return cv2.resize(np.asarray(im), (im.width // k, im.height // k), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
def words(img, t):
    for w in TL.WORDS:
        a, b = sec(w["b"]), sec(w["e"])
        if not a <= t <= b or os.environ.get("TYPE") == "0": continue
        q = sm(0, w.get("fade", .55), t - a) * sm(0, w.get("fade", .55), b - t); u = (t - a) / (b - a); m = _word(w["t"], w["size"], w["track"], w["font"]); z = 1 + .06 * u; bl = (1 - q) * 9 * S; M = np.float32([[z, 0, w["x"] * W - z * m.shape[1] / 2], [0, z, w["y"] * H - z * m.shape[0] / 2]]); l = cv2.warpAffine(m, M, (W, H), flags=cv2.INTER_LINEAR); l = blur(l, bl)
        gl = cv2.resize(blur(cv2.resize(l, (W // 4, H // 4), interpolation=cv2.INTER_AREA), 5 * S), (W, H), interpolation=cv2.INTER_LINEAR); img = img * (1 - .55 * q * gl[..., None]); img = img + (l * q * w.get("a", .95))[..., None] * np.float32((.86, .95, .90)) + gl[..., None] * q * .28 * np.float32((.55, .95, .70))
    return img
def frame(n): t = n / FPS; return look(words(picture(t), t), t, n)
# ------------------------------------------------------------------ running it
CH = 30
def _work(a):
    c, out, n0, n1 = a; p = f"{out}.parts/{c:04d}.mkv"
    if os.path.exists(p) and str(c) not in os.environ.get("REDO", "").split(","): return c
    r = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-preset", "veryfast", "-crf", os.environ.get("CRF", "11"), "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-threads", "1", p + ".tmp.mkv"], stdin=subprocess.PIPE)
    for n in range(n0, n1): r.stdin.write(frame(n).tobytes())
    r.stdin.close(); r.wait(); os.replace(p + ".tmp.mkv", p); return c
def main():
    k = sys.argv[1]
    if k == "sheet":
        fr = [int(x) for x in sys.argv[4:]]; from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(int(os.environ.get("J", 4))) as ex: P = list(ex.map(_lab, fr))
        C = int(sys.argv[3])
        while len(P) % C: P.append(np.zeros_like(P[0]))
        cv2.imwrite(sys.argv[2], np.vstack([np.hstack(P[i:i + C]) for i in range(0, len(P), C)]), [1, 92])
    if k == "need":
        need = {}
        for n in range(N):
            t = n / FPS
            for s in SH:
                for T in ([t] + ([t - sec(TL.BEATS)] if s["i"] == 0 and t > sec(TL.BEATS - TL.LOOP[1]) else [])):
                    if (s["t0"] <= T <= s["t1"]) and not s["n"].startswith("c_"):
                        c = src(s["n"]); i, q = c.key(clamp(tau(s, T), 0, c.n_ - 1))
                        if 0 < q < 48 and i < c.n_ - 1: need.setdefault(s["n"], set()).add((i, q))
        need = {a: sorted(b) for a, b in need.items()}; json.dump(need, open(f"{V3}/need.json", "w")); print({a: len(b) for a, b in need.items()}, "total", sum(map(len, need.values())))
    if k == "film":
        out = sys.argv[2]; a, b = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (0, N); os.makedirs(out + ".parts", exist_ok=True); from concurrent.futures import ProcessPoolExecutor, as_completed; t0 = time.time(); J = [(c, out, c * CH, min(N, (c + 1) * CH)) for c in range(a // CH, (b + CH - 1) // CH)]
        with ProcessPoolExecutor(int(os.environ.get("J", 4))) as ex:
            for i, f in enumerate(as_completed([ex.submit(_work, j) for j in J])): c = f.result(); (i % 8 == 7 or i == len(J) - 1) and print(f"@@ {i + 1}/{len(J)} parts, {time.time() - t0:.0f} s", flush=True)
        if not os.environ.get("NOJOIN"): open(out + ".txt", "w").write("".join(f"file '{os.path.abspath(out)}.parts/{j[0]:04d}.mkv'\n" for j in J)); subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", out + ".txt", "-c", "copy", out], check=True); print("@@ joined", out)
def _lab(n): im = frame(n).copy(); cv2.putText(im, f"{n} {n / FPS / BEAT:.1f}", (6, 16), 0, .45, (255, 255, 255), 1, 16); return im
if __name__ == "__main__": main()
