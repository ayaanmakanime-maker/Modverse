"""Small textured 3D renderer for the stage: relief maps, the world map that changes its projection and curls into a globe, balls, digits."""
import numpy as np, numba as nb, cv2, functools, math, os
from stage import *; import look
G = R + "/assets/geo/"
@nb.njit(cache=True, fastmath=True, boundscheck=False)
def _ras(P, Z, A, F, W, H):
    """z-buffer with perspective-correct attributes; P pixels, Z depth, A (n, k)"""
    k = A.shape[1]; zb = np.zeros((H, W), np.float32); o = np.zeros((H, W, k), np.float32)
    for t in range(len(F)):
        a, b, c = F[t, 0], F[t, 1], F[t, 2]
        if Z[a] < .03 or Z[b] < .03 or Z[c] < .03: continue
        x0, y0, x1, y1, x2, y2 = P[a, 0], P[a, 1], P[b, 0], P[b, 1], P[c, 0], P[c, 1]; ar = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if abs(ar) < 1e-9: continue
        xa, xb = max(0, int(math.floor(min(x0, x1, x2) - .5))), min(W - 1, int(math.ceil(max(x0, x1, x2) - .5))); ya, yb = max(0, int(math.floor(min(y0, y1, y2) - .5))), min(H - 1, int(math.ceil(max(y0, y1, y2) - .5))); ia, ib, ic = 1 / Z[a], 1 / Z[b], 1 / Z[c]
        for y in range(ya, yb + 1):
            py = y + .5
            for x in range(xa, xb + 1):
                px = x + .5; w1 = ((px - x0) * (y2 - y0) - (x2 - x0) * (py - y0)) / ar; w2 = ((x1 - x0) * (py - y0) - (px - x0) * (y1 - y0)) / ar; w0 = 1 - w1 - w2
                if w0 < -1e-4 or w1 < -1e-4 or w2 < -1e-4: continue
                iz = w0 * ia + w1 * ib + w2 * ic
                if iz > zb[y, x]:
                    zb[y, x] = iz
                    for j in range(k): o[y, x, j] = (w0 * ia * A[a, j] + w1 * ib * A[b, j] + w2 * ic * A[c, j]) / iz
    return zb, o
def draw(s, V, F, A, shade, ss_=1, pad=3):
    """returns (picture RGBA premultiplied, x, y, mean depth); shade(attributes, 1/depth, mask, world ray) -> rgb or rgba"""
    c = s.c.scaled(ss_) if ss_ != 1 else s.c; q = c.view(V, 0); z = q[:, 2]; f = c.f(0) / np.maximum(z, 1e-6); P = np.stack([c.W / 2 + q[:, 0] * f, c.H / 2 - q[:, 1] * f], -1); on = z > .03
    if not on.any(): return None
    x0, y0 = np.floor(np.clip(P[on].min(0) - pad, 0, [c.W, c.H])).astype(int); x1, y1 = np.ceil(np.clip(P[on].max(0) + pad, 0, [c.W, c.H])).astype(int)
    if (~on).any(): x0, y0, x1, y1 = 0, 0, c.W, c.H
    if x1 - x0 < 2 or y1 - y0 < 2: return None
    zb, at = _ras((P - [x0, y0]).astype(np.float64), z.astype(np.float64), A.astype(np.float32), F.astype(np.int64), int(x1 - x0), int(y1 - y0)); m = zb > 0
    yy, xx = np.mgrid[y0:y1, x0:x1]; rgb = np.asarray(shade(at, zb, m, lambda: c.ray(xx + .5, yy + .5, 0)), np.float32); al = rgb[..., 3] if rgb.shape[-1] == 4 else np.ones(m.shape, np.float32); al = np.where(m, al, 0).astype(np.float32); o = np.dstack([np.where(m[..., None], rgb[..., :3], 0) * (al[..., None] if rgb.shape[-1] == 3 else 1), al]).astype(np.float32)
    if ss_ != 1: h, w = int(math.ceil(o.shape[0] / ss_)), int(math.ceil(o.shape[1] / ss_)); o = cv2.resize(o, (w, h), interpolation=cv2.INTER_AREA); x0, y0 = int(round(x0 / ss_)), int(round(y0 / ss_))
    else: o = cv2.GaussianBlur(o, (0, 0), .55)
    return o, int(x0), int(y0), float(np.median(z[on]))
def put(s, V, F, A, shade, depth=None, blur=None, ss_=1, a=1.0):
    r = draw(s, V, F, A, shade, ss_)
    if r: s.layer(r[3] if depth is None else depth, arr_img(r[0]), r[1], r[2], blur=blur, a=a)
    return r
def tex(t, u, v, wrap=False):
    """texture lookup with u, v in pixels"""
    return cv2.remap(t, u.astype(np.float32), v.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP if wrap else cv2.BORDER_REPLICATE)
@functools.lru_cache(8)
def grid(nx, ny): i = np.arange((nx - 1) * (ny - 1)); y, x = i // (nx - 1), i % (nx - 1); a = y * nx + x; return np.concatenate([np.stack([a, a + 1, a + nx], 1), np.stack([a + 1, a + nx + 1, a + nx], 1)])
# ------------------------------------------------------------------ world: projections (lon, lat in degrees -> x, y; the equator is 2 * pi wide)
def mercator(lo, la): la = np.clip(la, -84, 84); return np.radians(lo), np.log(np.tan(np.pi / 4 + np.radians(la) / 2))
def equal_earth(lo, la):
    A1, A2, A3, A4, M = 1.340264, -.081106, .000893, .003796, math.sqrt(3) / 2; t = np.arcsin(M * np.sin(np.radians(la))); d = 9 * A4 * t ** 8 + 7 * A3 * t ** 6 + 3 * A2 * t ** 2 + A1; x = 2 * math.sqrt(3) * np.radians(lo) * np.cos(t) / (3 * d); y = A4 * t ** 9 + A3 * t ** 7 + A2 * t ** 3 + A1 * t; return x * 1.0, y * 1.0
def sphere(lo, la): a, b = np.radians(lo), np.radians(la); return np.stack([np.cos(b) * np.sin(a), -np.cos(b) * np.cos(a), np.sin(b)], -1)          # lon 0 faces the viewer (-y)
@functools.lru_cache(4)
def world_tex(w=5400):
    """stylised world: channels land, Africa, Greenland, coast line, each 0..1 (equirectangular, w x w/2); only coastlines, no borders"""
    h = w // 2; import json; ss2 = 1; d = np.load(G + "land_50m.npz"); k = np.cumsum(d["n"])[:-1]; L = np.zeros((h, w), np.uint8); px = lambda a: np.round(np.stack([(a[:, 0] + 180) / 360 * w, (90 - a[:, 1]) / 180 * h], 1) * 16).astype(np.int32)
    R_ = np.split(d["pts"], k); [cv2.fillPoly(L, [px(a)], 255, cv2.LINE_AA, 4) for a, o in zip(R_, d["hole"]) if not o]; [cv2.fillPoly(L, [px(a)], 0, cv2.LINE_AA, 4) for a, o in zip(R_, d["hole"]) if o]; C = np.zeros((h, w), np.uint8); [cv2.polylines(C, [px(a)], True, 255, 3, cv2.LINE_AA, 4) for a in R_]
    z = np.load(G + "countries.npz"); af = np.zeros((h, w), np.uint8); gr = np.zeros((h, w), np.uint8); i = 0
    for n, c in zip(z["n"], z["c"]): a = z["pts"][i:i + n]; i += n; t = af if c == 1 else gr; cv2.fillPoly(t, [px(a)], 255, cv2.LINE_AA, 4); cv2.polylines(t, [px(a)], True, 255, 5, cv2.LINE_AA, 4)
    af = np.minimum(af, L); gr = np.minimum(gr, L); C[:, :12] = 0; C[:, -12:] = 0; C[h - 40:] = 0; return np.dstack([L, af, gr, C]).astype(np.float32) / 255
@functools.lru_cache(4)
def marble(name="blue", w=4096):
    i = cv2.imread(f"{R}/footage/raw/geo/{name}_marble.jpg")[..., ::-1]; i = cv2.resize(i, (w, w // 2), interpolation=cv2.INTER_AREA); return look.lin(i.astype(np.float32) / 255)
def world(s, O, scale, morph, curl, spin=0.0, tilt=0.0, mode="chart", hi=0.0, green=0.0, yaw=0.0, pitch=0.0, sun=(-.5, -.75, .35), real=0.0, a=1.0, nx=241, ny=121, depth=None, blur=None, night=1.0, lift=0.0, ss_=1, glow=1.0, sq=1.0):
    """the world map: morph 0 Mercator, 1 Equal Earth; curl 0 flat sheet, 1 globe; real 0 chart colours, 1 satellite picture (NASA Blue Marble and Black Marble); hi lights up Africa"""
    lo, la = np.meshgrid(np.linspace(-180, 180, nx), np.linspace(84 if curl < .999 else 90, -84 if curl < .999 else -90, ny)); la = la if curl < .999 or True else la; mx, my = mercator(lo, la); ex, ey = equal_earth(lo, la); k = 1 - morph; x, y = mx * k + ex * 1.19 * (1 - k), my * k * .80 + ey * 1.19 * (1 - k); flat = np.stack([x * .318, 0 * x, y * .318], -1); pol = 90 - (90 - np.abs(la)) * (1 if curl < .999 else 1); ball = sphere(lo, la) * .5
    c = curl; 
    if 0 < c < 1:                                                                                  # roll the sheet: its radius of curvature shrinks from very large to the globe's
        r = .5 / max(c, 1e-3) ** 1.6; u, v = flat[..., 0] * (1 - c) + np.radians(lo) * .5 * c, flat[..., 2] * (1 - c) + np.radians(la) * .5 * c; A_, B_ = u / r, v / r; rr = np.stack([r * np.cos(B_) * np.sin(A_), r - r * np.cos(B_) * np.cos(A_) - c * .5, r * np.sin(B_)], -1); V = rr * (1 - s5(.75, 1, c)) + ball * s5(.75, 1, c)
    else: V = ball if c >= 1 else flat
    V = V * [1, 1, sq] if sq != 1 else V
    Nn = None; V = V.reshape(-1, 3); cs, sn = math.cos(math.radians(spin)), math.sin(math.radians(spin))
    if c > 0: Rz = np.array([[cs, -sn, 0], [sn, cs, 0], [0, 0, 1]]); V = V @ Rz.T if c >= 1 else V @ np.array([[math.cos(math.radians(spin * c)), -math.sin(math.radians(spin * c)), 0], [math.sin(math.radians(spin * c)), math.cos(math.radians(spin * c)), 0], [0, 0, 1]]).T
    a1, a2 = math.radians(tilt + pitch), math.radians(yaw); V = V @ np.array([[1, 0, 0], [0, math.cos(a1), -math.sin(a1)], [0, math.sin(a1), math.cos(a1)]]).T @ np.array([[math.cos(a2), -math.sin(a2), 0], [math.sin(a2), math.cos(a2), 0], [0, 0, 1]]).T; V = V * scale; F = grid(nx, ny); P = V.reshape(ny, nx, 3); N = nrm(np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0))).reshape(-1, 3); N = -N if c < .5 and N[len(N) // 2] @ (s.c.loc[0] - O - V[len(V) // 2]) < 0 else N; N = N if (c < 1) else nrm(V); W0 = V + np.asarray(O, float); At = np.c_[(lo.ravel() + 180) / 360, (90 - la.ravel()) / 180, N]; sn_ = nrm(np.array(sun, float)); T = world_tex()
    def shade(at, zb, m, ray):
        h, w = T.shape[:2]; t = tex(T, at[..., 0] * w - .5, at[..., 1] * h - .5); n = at[..., 2:5]; n = n / (np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9); D = ray(); nv = np.abs((n * D).sum(-1)); dif = np.clip((n * sn_).sum(-1), 0, 1); L, Af, Gr, C = [t[..., i:i + 1] for i in range(4)]; g = np.minimum(np.abs(((at[..., 0] * 24) % 1) - .5), 1) * 2; gl = (np.clip(1 - np.minimum(1 - g, 1) / .012, 0, 1) if False else 0); fx, fy = at[..., 0] * 24, at[..., 1] * 12; dx, dy = np.abs(fx - np.round(fx)), np.abs(fy - np.round(fy)); e = .011; gl = np.clip(1 - dx / e, 0, 1) + np.clip(1 - dy / e, 0, 1)
        sea, land = np.array([.0032, .0052, .0105]), np.array([.034, .046, .066]); sh = (.75 + .5 * dif * c + .25 * (1 - c))[..., None]; o = sea * (1 - L) + land * L * sh; o = o + np.array(HOT) * Af * hi * 1.05 + np.array([.30, .42, .62]) * Gr * green; o = o + C * (np.array([.20, .28, .42]) * (1 - Af * hi) + np.array([2.2, .22, .22]) * Af * hi) * .75 * glow + np.clip(gl, 0, 1)[..., None] * np.array([.05, .07, .11]) * .30
        if real > 0:
            b = marble("blue"); nl = marble("black"); hb, wb = b.shape[:2]; dy_ = tex(b, at[..., 0] * wb - .5, at[..., 1] * hb - .5); ng = tex(nl, at[..., 0] * wb - .5, at[..., 1] * hb - .5); ls = ss(-.12, .25, (n * sn_).sum(-1))[..., None]; rim = (1 - np.clip(nv, 0, 1))[..., None] ** 3.2; rr = dy_ * (.05 + 1.55 * np.clip((n * sn_).sum(-1), 0, 1)[..., None]) * 1.15 + ng * np.array([1.5, 1.05, .62]) * (1 - ls) * 2.2 * night + rim * np.array([.16, .36, .95]) * (.18 + 1.2 * ls) * c; o = o * (1 - real) + rr * real
        return np.dstack([o.astype(np.float32), np.full(m.shape, a, np.float32)]) * (a if a < 1 else 1) if a < 1 else o
    d = s.depth(O) if depth is None else depth; r = draw(s, W0, F, At, shade, ss_)
    if r: s.layer(d, arr_img(r[0]), r[1], r[2], blur=blur)
    def where(lon, lat):
        """place of a town on the current shape"""
        m_ = 84 if curl < .999 else 90; u, v = (lon + 180) / 360 * (nx - 1), (m_ - lat) / (2 * m_) * (ny - 1); i, j = int(np.clip(u, 0, nx - 2)), int(np.clip(v, 0, ny - 2)); fu, fv = u - i, v - j; Q = W0.reshape(ny, nx, 3); return (Q[j, i] * (1 - fu) + Q[j, i + 1] * fu) * (1 - fv) + (Q[j + 1, i] * (1 - fu) + Q[j + 1, i + 1] * fu) * fv
    s.where = where; return s
# ------------------------------------------------------------------ relief maps (height data: AWS open terrain tiles)
class Relief:
    """a piece of the Earth as a dark model with contour lines; width in metres on the stage"""
    def __init__(s, name, width=3.0, ex=9.0, step=2, accent=None):
        d = np.load(G + f"relief_{name}.npz"); h = d["h"].astype(np.float32); s.z, s.x0, s.y0 = int(d["z"]), int(d["x0"]), int(d["y0"]); s.h = h; H, W = h.shape; s.W, s.H_ = W, H; s.k = width / W; s.ex = ex; mpp = 156543.03 * math.cos(math.radians(s.ll(W / 2, H / 2)[1])) / 2 ** s.z; s.vz = s.k / mpp * ex; hs = cv2.GaussianBlur(h, (0, 0), 1.2); gy, gx = np.gradient(hs); gx, gy = gx / mpp * 14, gy / mpp * 14; n = 1 / np.sqrt(gx * gx + gy * gy + 1); s.sh = np.clip((.55 * gx + .62 * gy + .62) * n, 0, 2); land = cv2.GaussianBlur((h > 0).astype(np.float32), (0, 0), .7); up = 2; big = cv2.resize(hs, None, fx=up, fy=up, interpolation=cv2.INTER_CUBIC); g = np.hypot(*np.gradient(big)) + 1e-3; it = lambda st: np.clip(1.15 - np.abs(((big / st + .5) % 1) - .5) * st / g, 0, 1); ct = np.where(big > 30, it(400.0) * .8, 0) + np.where(big < -30, it(200.0) * .25, 0); co = np.clip(1.6 - np.abs(big) / np.maximum(g, 1.5) / 1.3, 0, 1) * (np.hypot(*np.gradient(cv2.resize(land, None, fx=up, fy=up))) > .02)
        L = cv2.resize(land, None, fx=up, fy=up)[..., None]; S_ = cv2.resize(s.sh, None, fx=up, fy=up)[..., None]; dp = np.clip(-big / 2500, 0, 1)[..., None]; s.t = (np.array([.0042, .0075, .0150]) * (1 - .55 * dp) * (1 - L) + np.array([.030, .040, .058]) * (.25 + 1.25 * S_) * L * (.8 + np.clip(big, 0, 3000)[..., None] / 3000) + np.clip(ct, 0, 1)[..., None] * np.array([.10, .15, .24]) * .55 + cv2.GaussianBlur(co.astype(np.float32), (0, 0), .8)[..., None] * np.array([.55, .78, 1.2]) * .75).astype(np.float32); s.up = up
        lp = G + f"lights_{name}.npz"                                                                # city lights (NASA Black Marble): warm on the Caribbean map, cool on the Gulf maps, where the warm dots are ships
        if os.path.exists(lp): l = cv2.resize(np.load(lp)["l"], (s.t.shape[1], s.t.shape[0]), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255; l = np.clip((l - .28) / .72, 0, 1); cl, kl = (np.array([1.0, .66, .34], np.float32), 1.15) if name == "caribbean" else (np.array([.52, .70, 1.0], np.float32), .42); s.t += (l ** 1.5)[..., None] * cl * kl + cv2.GaussianBlur(l, (0, 0), 7 * up)[..., None] * cl * kl * .30
        del ct, co, g, big; iy, ix = np.arange(0, H, step * 3), np.arange(0, W, step * 3); X, Y = np.meshgrid(ix, iy); z = np.maximum(cv2.GaussianBlur(h, (0, 0), 2.2)[Y, X], 0); s.V = np.stack([(X - W / 2) * s.k, (H / 2 - Y) * s.k, z * s.vz], -1).reshape(-1, 3); s.F = grid(len(ix), len(iy)); s.A = np.c_[X.ravel() * up, Y.ravel() * up]
    def ll(s, x, y): n = 256 * 2 ** s.z; X, Y = x + s.x0, y + s.y0; return X / n * 360 - 180, math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * Y / n))))
    def px(s, lon, lat): n = 256 * 2 ** s.z; return (lon + 180) / 360 * n - s.x0, (1 - np.arcsinh(np.tan(np.radians(lat))) / np.pi) / 2 * n - s.y0
    def at(s, lon, lat, O=(0, 0, 0), up=.004): x, y = s.px(np.asarray(lon, float), np.asarray(lat, float)); z = np.maximum(s.h[np.clip(np.asarray(y).astype(int), 0, s.H_ - 1), np.clip(np.asarray(x).astype(int), 0, s.W - 1)], 0) * s.vz; return np.stack([(x - s.W / 2) * s.k, (s.H_ / 2 - y) * s.k, z + up], -1) + np.asarray(O, float)
    def draw(s, st, O=(0, 0, 0), a=1.0, tint=None, fade=.16, blur=None, reveal=None, depth=None):
        O = np.asarray(O, float); t = s.t
        def shade(at, zb, m, ray):
            o = tex(t, at[..., 0], at[..., 1]); u, v = at[..., 0] / (s.W * s.up), at[..., 1] / (s.H_ * s.up); e = np.minimum(np.minimum(u, 1 - u) * s.W / s.H_, np.minimum(v, 1 - v)); al = np.clip(e / fade, 0, 1) ** 1.3 * a
            if reveal is not None: r = np.hypot((u - reveal[0]) * s.W / s.H_, v - reveal[1]); al = al * np.clip((reveal[2] - r) / .10, 0, 1); o = o + (np.exp(-((r - reveal[2] + .05) / .018) ** 2))[..., None] * np.array([1.2, .05, .06]) * .5
            if tint is not None: o = o * np.array(tint, np.float32)
            return np.dstack([o * al[..., None], al]).astype(np.float32)
        r = draw(st, s.V + O, s.F, s.A, shade)
        if r: st.layer(st.depth(O) + .5 if depth is None else depth, arr_img(r[0]), r[1], r[2], blur=blur)
        return st
# ------------------------------------------------------------------ balls
@functools.lru_cache(4)
def ball_mesh(nx=97, ny=49): lo, la = np.meshgrid(np.linspace(-180, 180, nx), np.linspace(90, -90, ny)); return sphere(lo, la).reshape(-1, 3), grid(nx, ny)
@functools.lru_cache(2)
def football_dirs():
    """faces of the classic 32-panel ball: 12 pentagons and 20 hexagons, each divided by its distance from the centre"""
    p = (1 + 5 ** .5) / 2; v = [(0, a, b * p) for a in (-1, 1) for b in (-1, 1)]; v += [(y, z, x) for x, y, z in v] + [(z, x, y) for x, y, z in v]; P5 = np.unique(np.round(nrm(np.array(v, float)), 9), axis=0); P6 = []
    for i in range(12):
        for j in range(i):
            for k in range(j):
                if min(P5[i] @ P5[j], P5[j] @ P5[k], P5[i] @ P5[k]) > .44: P6.append(nrm(P5[i] + P5[j] + P5[k]))
    return P5 / .9393, np.array(P6) / .9149
def ball(s, O, r, Rm, kind="football", key=(-.45, -.65, .62), mix=1.0, amb=.05, rim=(.35, .5, 1.0), a=1.0, depth=None, blur=None, gain=1.0):
    """a lit ball; Rm: rotation matrix; kind: football (classic 32 panels), cricket (red leather, white seam) or white (the white ball of T20 cricket)"""
    V, F = ball_mesh(); W0 = V @ np.asarray(Rm).T * r + np.asarray(O, float); k1 = nrm(np.array(key, float)); pd = football_dirs()
    def shade(at, zb, m, ray):
        p = at[..., :3]; p = p / (np.linalg.norm(p, axis=-1, keepdims=True) + 1e-9); n = p @ np.asarray(Rm).T; D = ray(); nl = np.clip((n * k1).sum(-1), 0, 1)[..., None]; h = nrm(k1 - D); sp = np.clip((n * h).sum(-1), 0, 1)[..., None] ** 42; fr = (1 - np.clip(-(n * D).sum(-1), 0, 1))[..., None] ** 3
        if kind == "football":
            d5, d6 = (p @ pd[0].T).max(-1), np.sort(p @ pd[1].T, -1)[..., -2:]; pen = np.clip((d5 - d6[..., 1]) / .006 + .5, 0, 1)[..., None]; top = np.sort(np.stack([d5, d6[..., 1], d6[..., 0]], -1), -1); seam = np.clip(1 - np.abs(top[..., 2:3] - top[..., 1:2]) / .012, 0, 1); al = np.array([.80, .80, .82]) * (1 - pen) + np.array([.006, .006, .008]) * pen; al = al * (1 - .72 * seam); o = al * (amb + 1.5 * nl) + sp * .35
        else:
            z = np.abs(p[..., 2:3]); th = np.arctan2(p[..., 1:2], p[..., 0:1]); st = (np.sin(th * 62) > .1); line = np.clip(1 - np.abs(z - .075) / .016, 0, 1) * st + np.clip(1 - np.abs(z - .035) / .013, 0, 1) * (np.sin(th * 62 + 1.5) > .1) + np.clip(1 - z / .006, 0, 1) * .5; nz = .92 + .08 * np.sin(p[..., :1] * 41 + 3 * np.sin(p[..., 1:2] * 37)); al = np.array([.33, .008, .010]) * nz * (1 - np.clip(line, 0, 1)) + np.array([.78, .74, .66]) * np.clip(line, 0, 1)
            if kind == "white": al = np.array([.78, .775, .74]) * (.985 + .015 * np.sin(p[..., :1] * 23 + 5 * p[..., 1:2])) * (1 - np.clip(line, 0, 1)) + np.where(p[..., 2:3] > 0, np.array([[.42, .012, .016]]), np.array([[.010, .10, .045]])) * np.clip(line, 0, 1)
            o = al * (amb + 1.55 * nl) + sp * (.55 if kind == "cricket" else .30)
        return np.dstack([((o + fr * np.array(rim) * .35) * gain).astype(np.float32), np.ones(m.shape, np.float32)]) * a
    r_ = draw(s, W0, F, V, shade); d = s.depth(O) if depth is None else depth
    if r_: s.layer(d, arr_img(r_[0]), r_[1], r_[2], blur=blur)
    return s
