"""Films a rendered set. The plates (Cycles pictures of the set from a few camera places, one picture per light group) are laid back onto the real geometry and seen from the moving camera, so every picture
keeps the full light quality of the renderer. On top: NEXUS' true shadows and his mirror image in the wet floor, haze with visible light beams that he and the architecture cut into, lens blur and
motion blur. Room is a Stage (engine/stage.py): everything that was possible there (type, glass, lines, points, pictures in space) works here too, and is hidden behind the set where it should be."""
import sys, os, json, functools; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_, os.path.abspath(H_ + "/../../engine")]
import numpy as np, numba as nb, cv2, skia, OpenEXR
import stage as ST
from stage import Stage, arr_img, disc
from cam import Cam, nrm, ss
nj = nb.njit(fastmath=True, cache=True)
# ---------------------------------------------------------------- picture of distances
@nj
def zpass(Vc, F, f, cx, cy, W, H, near):
    """camera space points (x right, y up, z forward) -> distance along the view axis and triangle number; triangles through the camera plane are cut"""
    Z = np.full((H, W), 1e9, np.float32); T = np.full((H, W), -1, np.int32); P = np.zeros((5, 3)); Q = np.zeros((4, 3))
    for t in range(len(F)):
        n = 0; nin = 0
        for k in range(3):
            if Vc[F[t, k], 2] > near: nin += 1
        if nin == 0: continue
        if nin == 3:
            for k in range(3): Q[k, 0], Q[k, 1], Q[k, 2] = Vc[F[t, k], 0], Vc[F[t, k], 1], Vc[F[t, k], 2]
            n = 3
        else:
            for k in range(3):
                a, b = F[t, k], F[t, (k + 1) % 3]; za, zb = Vc[a, 2], Vc[b, 2]
                if za > near: Q[n, 0], Q[n, 1], Q[n, 2] = Vc[a, 0], Vc[a, 1], za; n += 1
                if (za > near) != (zb > near): u = (near - za) / (zb - za); Q[n, 0] = Vc[a, 0] + u * (Vc[b, 0] - Vc[a, 0]); Q[n, 1] = Vc[a, 1] + u * (Vc[b, 1] - Vc[a, 1]); Q[n, 2] = near; n += 1
        for k in range(n): P[k, 2] = 1 / Q[k, 2]; P[k, 0] = cx + f * Q[k, 0] * P[k, 2]; P[k, 1] = cy - f * Q[k, 1] * P[k, 2]
        for m in range(1, n - 1):
            ax, ay, aw = P[0, 0], P[0, 1], P[0, 2]; bx, by, bw = P[m, 0], P[m, 1], P[m, 2]; gx, gy, gw = P[m + 1, 0], P[m + 1, 1], P[m + 1, 2]; x0, x1 = int(np.ceil(max(0.0, min(ax, bx, gx) - .5))), int(np.floor(min(W - 1.0, max(ax, bx, gx) - .5))); y0, y1 = int(np.ceil(max(0.0, min(ay, by, gy) - .5))), int(np.floor(min(H - 1.0, max(ay, by, gy) - .5))); d = (bx - ax) * (gy - ay) - (gx - ax) * (by - ay)
            if x1 < x0 or y1 < y0 or abs(d) < 1e-12: continue
            i = 1 / d; ux, uy = (gy - ay) * i, -(gx - ax) * i; vx, vy = -(by - ay) * i, (bx - ax) * i; wx, wy = ux * (bw - aw) + vx * (gw - aw), uy * (bw - aw) + vy * (gw - aw)
            for y in range(y0, y1 + 1):
                py = y + .5 - ay; u = (x0 + .5 - ax) * ux + py * uy; v = (x0 + .5 - ax) * vx + py * vy; w = aw + (x0 + .5 - ax) * wx + py * wy
                for x in range(x0, x1 + 1):
                    if u >= -1e-6 and v >= -1e-6 and u + v <= 1 + 1e-6 and w > 0:
                        z = 1 / w
                        if z < Z[y, x]: Z[y, x] = z; T[y, x] = t
                    u += ux; v += vx; w += wx
    return Z, T
class Geo:
    def __init__(s, path):
        d = np.load(path, allow_pickle=False); s.v, s.f, s.ob, s.names, s.mv, s.screen, s.cast, s.floor = d["v"], d["f"].astype(np.int32), d["ob"], [str(x) for x in d["names"]], [str(x) for x in d["mv"]], [str(x) for x in d["screen"]], d["cast"], d["floor"].astype(np.float32); s.lamps = json.loads(str(d["lamps"])); vo = np.empty(len(s.v), np.int32); vo[s.f.ravel()] = np.repeat(s.ob, 3); s.vo = vo; s.moving = [i for i, m in enumerate(s.mv) if m]; s.scr = {}
        for i, n in enumerate(s.screen):
            if n: a = np.where(vo == i)[0]; q = s.v[a].astype(float); s.scr[i] = (n, q[0], q[1] - q[0], q[3] - q[0])
        for i, n in enumerate(s.names):
            if len(n) == 3 and n[:2] == "ds" and n[2].isdigit() and i not in s.scr:                       # the small displays on the desks of the map room
                q = s.v[np.where(vo == i)[0]].astype(float)
                if len(q) == 4: s.scr[i] = (n, q[0], q[1] - q[0], q[3] - q[0])
    def at(s, mv, k):
        """points of the set at picture k; mv: {name: (n,4,4)}"""
        if not s.moving or not mv: return s.v
        v = s.v.copy()
        for i in s.moving:
            if s.mv[i] in mv: M = mv[s.mv[i]][k]; a = s.vo == i; v[a] = (s.v[a] @ M[:3, :3].T + M[:3, 3]).astype(np.float32)
        return v
@functools.lru_cache(3)
def geo(path): return Geo(path)
@functools.lru_cache(6)
def plate(path):
    f = OpenEXR.File(path); g = {p.name(): next(iter(p.channels.values())).pixels for p in f.parts}; return {k: (v[..., :3] if v.ndim == 3 else v).astype(np.float32) for k, v in g.items()}
@functools.lru_cache(6)
def near(path):
    """solid() of a plate and, for every pixel, the smallest and largest distance and the worst solid() of the 4 x 4 pixels around it"""
    D = plate(path)["Z"]; k = np.ones((4, 4), np.uint8); ok = solid(D); q = dict(anchor=(1, 1), borderType=cv2.BORDER_REPLICATE); return ok, cv2.erode(D, k, **q), cv2.dilate(D, k, **q), cv2.erode(ok, k, **q)
@functools.lru_cache(3)
def sheets(path, ga, gp):
    """a plate as one block of ten channels: key, fx, everything else, wet"""
    q = plate(path); ga, gp = np.array(ga, np.float32), np.array(gp, np.float32); o = np.empty((*q["Z"].shape, CH), np.float32); o[..., :3], o[..., 3:6], o[..., 9] = q["key"], q["fx"], q["wet"]; o[..., 6:9] = q["amb"] * ga + q["prac"] * gp; return o
@nj
def cub(t): t2, t3 = t * t, t * t * t; return -.5 * t + t2 - .5 * t3, 1 - 2.5 * t2 + 1.5 * t3, .5 * t + 2 * t2 - 1.5 * t3, -.5 * t2 + .5 * t3
def solid(D):
    """1 where a plate pixel lies fully on one surface, 0 where an edge runs through it (its colour is a mixture there)"""
    q = 1 / np.maximum(D, 1e-3); l = np.zeros_like(q); l[:, 1:-1] = np.abs(q[:, 2:] + q[:, :-2] - 2 * q[:, 1:-1]); l[1:-1] = np.maximum(l[1:-1], np.abs(q[2:] + q[:-2] - 2 * q[1:-1])); e = (l > .018 * q + 1e-4).astype(np.uint8); return (cv2.dilate(e, np.ones((2, 2), np.uint8)) == 0).astype(np.float32)
CH = 10                                                                                             # channels of a plate: three lights with three colours, and how wet the place is
@nj
def way(Z, T, ob, L, Rc, f, cx, cy, C2L, C2R, f2, S2):
    """how far every pixel moves until the next picture (for motion blur); C2*: camera a moment later, S2: movement of the parts"""
    H, W = Z.shape; mv = np.zeros((H, W, 2), np.float32)
    for y in range(H):
        for x in range(W):
            z = Z[y, x]
            if z > 1e8: continue
            o = ob[T[y, x]]; dx, dy = (x + .5 - cx) / f, (cy - y - .5) / f; px = L[0] + z * (dx * Rc[0, 0] + dy * Rc[1, 0] + Rc[2, 0]); py = L[1] + z * (dx * Rc[0, 1] + dy * Rc[1, 1] + Rc[2, 1]); pz_ = L[2] + z * (dx * Rc[0, 2] + dy * Rc[1, 2] + Rc[2, 2])
            a, b, c = S2[o, 0, 0] * px + S2[o, 0, 1] * py + S2[o, 0, 2] * pz_ + S2[o, 0, 3] - C2L[0], S2[o, 1, 0] * px + S2[o, 1, 1] * py + S2[o, 1, 2] * pz_ + S2[o, 1, 3] - C2L[1], S2[o, 2, 0] * px + S2[o, 2, 1] * py + S2[o, 2, 2] * pz_ + S2[o, 2, 3] - C2L[2]; qz = a * C2R[2, 0] + b * C2R[2, 1] + c * C2R[2, 2]
            if qz > .05: mv[y, x, 0] = cx + f2 * (a * C2R[0, 0] + b * C2R[0, 1] + c * C2R[0, 2]) / qz - x - .5; mv[y, x, 1] = cy - f2 * (a * C2R[1, 0] + b * C2R[1, 1] + c * C2R[1, 2]) / qz - y - .5
    return mv
@nj
def from_plate(Z, T, ob, L, Rc, f, cx, cy, A, PL, PR, pf, pcx, pcy, w0, I, D, G, lo, hi, ok4, out, ws):
    """for every pixel: place in space -> place in this plate -> its light, added to out with its weight in ws. A: (objects, 3, 4) movement since the plate; I: (h, w, CH); D: distances; G: see solid(); lo, hi, ok4: see near().
    Only plate pixels of the same surface are used, so colours never leak over an edge"""
    H, W = Z.shape; h, w = D.shape; tmp = np.zeros(CH, np.float32)
    for y in range(H):
        for x in range(W):
            z = Z[y, x]
            if z > 1e8: continue
            o = ob[T[y, x]]; dx, dy = (x + .5 - cx) / f, (cy - y - .5) / f; px = L[0] + z * (dx * Rc[0, 0] + dy * Rc[1, 0] + Rc[2, 0]); py = L[1] + z * (dx * Rc[0, 1] + dy * Rc[1, 1] + Rc[2, 1]); pz_ = L[2] + z * (dx * Rc[0, 2] + dy * Rc[1, 2] + Rc[2, 2])
            a = A[o, 0, 0] * px + A[o, 0, 1] * py + A[o, 0, 2] * pz_ + A[o, 0, 3] - PL[0]; b = A[o, 1, 0] * px + A[o, 1, 1] * py + A[o, 1, 2] * pz_ + A[o, 1, 3] - PL[1]; c = A[o, 2, 0] * px + A[o, 2, 1] * py + A[o, 2, 2] * pz_ + A[o, 2, 3] - PL[2]; qz = a * PR[2, 0] + b * PR[2, 1] + c * PR[2, 2]
            if qz < .04: continue
            u = pcx + pf * (a * PR[0, 0] + b * PR[0, 1] + c * PR[0, 2]) / qz - .5; v = pcy - pf * (a * PR[1, 0] + b * PR[1, 1] + c * PR[1, 2]) / qz - .5
            if u < -.4 or v < -.4 or u > w - .6 or v > h - .6: continue
            e_ = min(u + 1, v + 1, w - u, h - v) / (.14 * h); bw = 1.0 if e_ >= 1 else max(e_ * e_ * (3 - 2 * e_), .002); wp = np.float32(w0 * bw)                  # a plate fades out towards its border, so reflections that differ between two plates never end in a straight line
            iu, iv = int(np.floor(u)), int(np.floor(v)); fu, fv = u - iu, v - iv; tol = .010 * qz + .020
            if 1 <= iu < w - 2 and 1 <= iv < h - 2 and ok4[iv, iu] > .5 and lo[iv, iu] >= qz - tol * 1.8 and hi[iv, iu] <= qz + tol * 1.8:
                a0, a1, a2, a3 = cub(np.float32(fu)); b0, b1, b2, b3 = cub(np.float32(fv))
                for k in range(CH):
                    s0 = a0 * I[iv - 1, iu - 1, k] + a1 * I[iv - 1, iu, k] + a2 * I[iv - 1, iu + 1, k] + a3 * I[iv - 1, iu + 2, k]; s1 = a0 * I[iv, iu - 1, k] + a1 * I[iv, iu, k] + a2 * I[iv, iu + 1, k] + a3 * I[iv, iu + 2, k]
                    s2 = a0 * I[iv + 1, iu - 1, k] + a1 * I[iv + 1, iu, k] + a2 * I[iv + 1, iu + 1, k] + a3 * I[iv + 1, iu + 2, k]; s3 = a0 * I[iv + 2, iu - 1, k] + a1 * I[iv + 2, iu, k] + a2 * I[iv + 2, iu + 1, k] + a3 * I[iv + 2, iu + 2, k]
                    out[y, x, k] += wp * np.float32(max(b0 * s0 + b1 * s1 + b2 * s2 + b3 * s3, 0.0))
                ws[y, x] += wp; continue
            for k in range(CH): tmp[k] = 0
            for rad in (1, 3):                                                                   # first the four nearest pixels, then a wider search on the same surface
                sw = 0.0; r0, r1 = (0, 2) if rad == 1 else (-2, 4)
                for j in range(r0, r1):
                    yy = iv + j
                    if yy < 0 or yy >= h: continue
                    for i in range(r0, r1):
                        xx = iu + i
                        if xx < 0 or xx >= w or abs(D[yy, xx] - qz) > tol: continue
                        g = (1 - abs(fv - j)) * (1 - abs(fu - i)) if rad == 1 else np.exp(-.55 * ((fu - i) ** 2 + (fv - j) ** 2))
                        g *= 1.0 if G[yy, xx] > .5 else .012
                        if g <= 0: continue
                        sw += g
                        for k in range(CH): tmp[k] += g * I[yy, xx, k]
                q = sw if rad == 1 else .05 * min(sw, 1.0)
                if sw > (.25 if rad == 1 else 1e-5):
                    q *= w0 * bw
                    for k in range(CH): out[y, x, k] += q * tmp[k] / sw
                    ws[y, x] += q; break
                for k in range(CH): tmp[k] = 0
@nj
def settle(Z, out, ws):
    """weights to one; hole: 1 = seen by no plate, 2 = nothing there"""
    H, W = Z.shape; hole = np.zeros((H, W), np.float32)
    for y in range(H):
        for x in range(W):
            if Z[y, x] > 1e8: hole[y, x] = 2; continue
            if ws[y, x] > 1e-7:
                i = np.float32(1 / ws[y, x])
                for k in range(CH): out[y, x, k] *= i
            else:
                hole[y, x] = 1
                for k in range(CH): out[y, x, k] = 0
    return hole
def resolve(Z, T, ob, L, Rc, f, cx, cy, A, PL, PR, pf, pcx, pcy, pz, w0, img, C2L, C2R, f2, S2, nr):
    """the set seen from here out of its plates; nr[p]: near() of plate p"""
    out = np.zeros((*Z.shape, CH), np.float32); ws = np.zeros(Z.shape, np.float32)
    for p in range(len(PL)): from_plate(Z, T, ob, L, Rc, f, cx, cy, np.ascontiguousarray(A[:, p]), PL[p], np.ascontiguousarray(PR[p]), float(pf[p]), float(pcx[p]), float(pcy[p]), float(w0[p]), img[p], pz[p], *nr[p], out, ws)
    return out, settle(Z, out, ws), way(Z, T, ob, L, Rc, f, cx, cy, C2L, C2R, f2, S2)
@nj
def lit(O, gk, gf, sk, sf):
    """the three lights together: key and fx with his shadows, the rest"""
    H, W = sk.shape; o = np.empty((H, W, 3), np.float32)
    for y in range(H):
        for x in range(W):
            a, b = sk[y, x], sf[y, x]
            for k in range(3): o[y, x, k] = O[y, x, k] * gk[k] * a + O[y, x, 3 + k] * gf[k] * b + O[y, x, 6 + k]
    return o
@nj
def smear(I, mv, n, lo):
    """motion blur: light collected along the way a pixel moves while the shutter is open"""
    H, W, C = I.shape; o = np.empty_like(I)
    for y in range(H):
        for x in range(W):
            dx, dy = mv[y, x, 0], mv[y, x, 1]; l = np.sqrt(dx * dx + dy * dy)
            if l < lo:
                for k in range(C): o[y, x, k] = I[y, x, k]
                continue
            m = min(n, max(3, int(l * .95) | 1)); s = np.zeros(C)                      # about one look per pixel of way, between the pixels: no single copies of letters can be seen
            for i in range(m):
                u = i / (m - 1) - .5; a = min(max(x + u * dx, 0.), W - 1.001); b = min(max(y + u * dy, 0.), H - 1.001); xx, yy = int(a), int(b); a -= xx; b -= yy; w0, w1, w2, w3 = (1 - a) * (1 - b), a * (1 - b), (1 - a) * b, a * b
                for k in range(C): s[k] += w0 * I[yy, xx, k] + w1 * I[yy, xx + 1, k] + w2 * I[yy + 1, xx, k] + w3 * I[yy + 1, xx + 1, k]
            for k in range(C): o[y, x, k] = s[k] / m
    return o
# ---------------------------------------------------------------- shadows
class Shade:
    """picture of distances from a lamp"""
    def __init__(s, loc, look, fov, n=512): s.loc, s.n = np.asarray(loc, float), n; c = Cam(s.loc, look if np.hypot(*(np.asarray(look, float) - s.loc)[:2]) > 1e-3 else np.asarray(look, float) + [0, 1e-2, 0], 18 / np.tan(np.radians(fov / 2)), 0, n, n); s.R = c.R[0]; s.f = c.f(0); s.Z = np.full((n, n), 1e9, np.float32)
    def draw(s, v, f): s.Z, _ = zpass((v - s.loc) @ s.R.T, f, s.f, s.n / 2, s.n / 2, s.n, s.n, .05); return s
@nj
def pcss(Z, T, L, Rc, f, cx, cy, sL, sR, sf, sn, sZ, size, step, ofs, skip_up):
    """share of a lamp that reaches every step-th pixel past NEXUS (soft edges grow with the distance)"""
    H, W = Z.shape; h, w = H // step, W // step; o = np.ones((h, w), np.float32); n = len(ofs)
    for y in range(h):
        for x in range(w):
            X, Y = x * step + step // 2, y * step + step // 2; z = Z[Y, X]
            if z > 1e8: continue
            dx, dy = (X + .5 - cx) / f, (cy - Y - .5) / f; a = L[0] + z * (dx * Rc[0, 0] + dy * Rc[1, 0] + Rc[2, 0]) - sL[0]; b = L[1] + z * (dx * Rc[0, 1] + dy * Rc[1, 1] + Rc[2, 1]) - sL[1]; c = L[2] + z * (dx * Rc[0, 2] + dy * Rc[1, 2] + Rc[2, 2]) - sL[2]; q = a * sR[2, 0] + b * sR[2, 1] + c * sR[2, 2]
            if q < .1: continue
            u = sn / 2 + sf * (a * sR[0, 0] + b * sR[0, 1] + c * sR[0, 2]) / q; v = sn / 2 - sf * (a * sR[1, 0] + b * sR[1, 1] + c * sR[1, 2]) / q; r0 = sf * size * .5 / q * 1.6
            if u < -r0 or v < -r0 or u > sn + r0 or v > sn + r0: continue
            k = (x * 7 + y * 13) % 16 * .3927; cs, sn_ = np.cos(k), np.sin(k); s, m = 0.0, 0
            for i in range(n):
                ii, jj = int(u + r0 * (ofs[i, 0] * cs - ofs[i, 1] * sn_)), int(v + r0 * (ofs[i, 0] * sn_ + ofs[i, 1] * cs))
                if 0 <= ii < sn and 0 <= jj < sn and sZ[jj, ii] < q - .04: s += sZ[jj, ii]; m += 1
            if m == 0: continue
            db = s / m; r = max(sf * size * .5 * (q - db) / (db * q), 1.0); m = 0
            for i in range(n):
                ii, jj = int(u + r * (ofs[i, 0] * cs - ofs[i, 1] * sn_)), int(v + r * (ofs[i, 0] * sn_ + ofs[i, 1] * cs))
                if 0 <= ii < sn and 0 <= jj < sn and sZ[jj, ii] < q - .04: m += 1
            o[y, x] = 1 - m / n
    return o
def _spiral(n): i = np.arange(n) + .5; r = np.sqrt(i / n); a = i * 2.39996; return np.c_[r * np.cos(a), r * np.sin(a)].astype(np.float32)
OFS = _spiral(20)
# ---------------------------------------------------------------- light in the haze
@nj
def fsin(x):
    """sine, exact to a thousandth, many times faster"""
    x = x - 6.283185307 * np.floor(x * .159154943 + .5); y = 1.27323954 * x - .405284735 * x * abs(x); return .225 * (y * abs(y) - y) + y
@nj
def fexp(x):
    """e to the power of -x for x >= 0, exact to about a hundredth of a percent in the range of the haze"""
    y = 1.0 / (1.0 + x * .0078125 * (1.0 + x * .00390625 * (1.0 + x * .002604167))); y *= y; y *= y; y *= y; y *= y; y *= y; y *= y; y *= y; return y
@nj
def haze(D, L, Rc, f, cx, cy, step, lamps, SR, Sf, Sn, SZ, NR, Nf, Nn, NZ, N, sig, t, seed):
    """light scattered towards the camera up to the distance D (already small picture); lamps: loc 3, axis 3, rgb 3, cos outer, cos inner, kind (0 area, 1 spot, 2 point), has nexus map"""
    h, w = D.shape; o = np.zeros((h, w, 3), np.float32); m = len(lamps); U = np.empty((N, 64)); V_ = np.empty((N, 64))
    for i in range(N):
        for k in range(64): u0 = (i + (k + .5) / 64) / N; U[i, k] = u0 ** 1.35; V_[i, k] = 1.35 * u0 ** .35 / N
    for y in range(h):
        for x in range(w):
            dx, dy = ((x + .5) * step - cx) / f, (cy - (y + .5) * step) / f; rx, ry, rz = dx * Rc[0, 0] + dy * Rc[1, 0] + Rc[2, 0], dx * Rc[0, 1] + dy * Rc[1, 1] + Rc[2, 1], dx * Rc[0, 2] + dy * Rc[1, 2] + Rc[2, 2]; ln = np.sqrt(rx * rx + ry * ry + rz * rz); zm = min(D[y, x], 42.0); jj = int(((52.9829189 * ((.06711056 * (x + seed * 5.588) + .00583715 * (y + seed * 5.588)) % 1.0)) % 1.0) * 64) & 63
            for i in range(N):
                z = zm * U[i, jj]; dz = zm * V_[i, jj] * ln; X, Y, Zz = L[0] + rx * z, L[1] + ry * z, L[2] + rz * z
                if Zz < 0: break
                dn = sig * (.72 + .28 * fsin(X * 1.3 + .35 * t + 1.7 * fsin(Zz * .9 - .2 * t)) * fsin(Y * .9 - .22 * t + 1.3 * fsin(X * .7))) * (1.0 + .6 * fexp(Zz * 1.1)); at = fexp(sig * .9 * z * ln)
                for k in range(m):
                    q = lamps[k]; a, b, c = X - q[0], Y - q[1], Zz - q[2]; d2 = a * a + b * b + c * c + .25; d = np.sqrt(d2); cs = (a * q[3] + b * q[4] + c * q[5]) / d
                    if q[11] < 2:
                        if cs < q[9]: continue
                        g = min(1.0, (cs - q[9]) / (q[10] - q[9] + 1e-6)); g = g * g * (3 - 2 * g)
                        if q[11] == 0: g *= cs
                    else: g = 1.0
                    if Sn[k] > 0:
                        r = SR[k]; e = a * r[2, 0] + b * r[2, 1] + c * r[2, 2]
                        if e > .05:
                            uu, vv = int(Sn[k] / 2 + Sf[k] * (a * r[0, 0] + b * r[0, 1] + c * r[0, 2]) / e), int(Sn[k] / 2 - Sf[k] * (a * r[1, 0] + b * r[1, 1] + c * r[1, 2]) / e)
                            if uu < 0 or vv < 0 or uu >= Sn[k] or vv >= Sn[k]: continue
                            if SZ[k, vv, uu] < e - .05: continue
                    if Nn[k] > 0:
                        r = NR[k]; e = a * r[2, 0] + b * r[2, 1] + c * r[2, 2]
                        if e > .05:
                            uu, vv = int(Nn[k] / 2 + Nf[k] * (a * r[0, 0] + b * r[0, 1] + c * r[0, 2]) / e), int(Nn[k] / 2 - Nf[k] * (a * r[1, 0] + b * r[1, 1] + c * r[1, 2]) / e)
                            if 0 <= uu < Nn[k] and 0 <= vv < Nn[k] and NZ[k, vv, uu] < e - .05: continue
                    cp = -(a * rx + b * ry + c * rz) / (d * ln); c2 = cp * cp; ph = .55 + .45 * c2 + (.55 * c2 * c2 * c2 if cp < 0 else 0.0); s = dn * dz * at * g * ph / d2
                    o[y, x, 0] += s * q[6]; o[y, x, 1] += s * q[7]; o[y, x, 2] += s * q[8]
    return o
# ---------------------------------------------------------------- lens blur of the set
def block(L):
    """pictures of different size in one block"""
    n = max(q.shape[0] for q in L); o = np.zeros((len(L), n, max(q.shape[1] for q in L)), np.float32)
    for k, q in enumerate(L): o[k, :q.shape[0], :q.shape[1]] = q
    return o
RAD = (0, 1.5, 3, 6, 11, 19, 32)
def lens(I, C, near):
    """I (h,w,3), C radius in pixels per pixel, near: mask of what lies in front of the focus. Far parts never bleed out of sharp things, near parts lie softly over them"""
    if C.max() < 1.0: return I
    H, W = C.shape; sharp = (C < 1.0).astype(np.float32); far = ((C >= 1.0) & ~near).astype(np.float32); ne = ((C >= 1.0) & near).astype(np.float32)
    def stack(m):
        M = m[..., None]; o = np.zeros_like(I); wsum = np.zeros((H, W), np.float32); J = np.dstack([I * M, m]); prev = None
        for a in range(1, len(RAD)):
            r0, r1, r2 = RAD[a - 1], RAD[a], RAD[a + 1] if a + 1 < len(RAD) else 1e9; w = np.clip(np.where(C <= r1, (C - r0) / (r1 - r0), (r2 - C) / (r2 - r1)), 0, 1) * (1 if a < len(RAD) - 1 else 1); w = np.where((a == 1) & (C < r1), 1, w) if a == 1 else w; w = np.where((a == len(RAD) - 1) & (C > r1), 1, w)
            if (w * m).max() <= 0 and a > 1: continue
            q = 1 if r1 < 4 else 2 if r1 < 12 else 4; S = cv2.resize(J, (W // q, H // q), interpolation=cv2.INTER_AREA) if q > 1 else J; B = cv2.filter2D(S, -1, disc(round(r1 / q, 1)), borderType=cv2.BORDER_REPLICATE); B = cv2.resize(B, (W, H), interpolation=cv2.INTER_LINEAR) if q > 1 else B; yield a, w, B
    o = I.copy()
    if far.any():
        acc = np.zeros_like(I); ws = np.zeros((H, W), np.float32)
        for a, w, B in stack(np.maximum(far, (C < 1.6) & ~near & (C >= 1.0))): c = B[..., :3] / np.maximum(B[..., 3:], 1e-3); acc += c * w[..., None]; ws += w
        f = acc / np.maximum(ws, 1e-3)[..., None]; k = np.clip((C - 1.0) / .6, 0, 1) * (far > 0); o = o * (1 - k[..., None]) + f * k[..., None]
    if ne.any():
        cn = float(np.median(C[ne > 0])); cn = max(cn, 1.5); q = 1 if cn < 4 else 2 if cn < 12 else 4; J = np.dstack([I * ne[..., None], ne]); S = cv2.resize(J, (W // q, H // q), interpolation=cv2.INTER_AREA); B = cv2.resize(cv2.filter2D(S, -1, disc(round(cn / q, 1)), borderType=cv2.BORDER_REPLICATE), (W, H)); bg = o * (1 - ne[..., None]) + cv2.GaussianBlur(o * (1 - ne[..., None]), (0, 0), cn * 1.5) / np.maximum(cv2.GaussianBlur(1 - ne, (0, 0), cn * 1.5), 1e-2)[..., None] * ne[..., None]; o = bg * (1 - B[..., 3:]) + B[..., :3]
    return o
def darker(I, m, v, q):
    """a lit part of the set made darker, in place. The pixels around it hold a share of its light: that share is estimated and made darker as well, so no bright line stays at the edge"""
    if not m.any(): return
    ys, xs = np.where(m); r = max(2, int(round(3.5 * q))); b = 4 * r + 2; y0, y1, x0, x1 = max(ys.min() - b, 0), ys.max() + b + 1, max(xs.min() - b, 0), xs.max() + b + 1; A = I[y0:y1, x0:x1]; M = m[y0:y1, x0:x1]; D = cv2.dilate(M.astype(np.uint8), np.ones((2 * r + 1, 2 * r + 1), np.uint8)) > 0; n = (4 * r + 1, 4 * r + 1)
    f, g = M.astype(np.float32), (~D).astype(np.float32); wf, wg = cv2.blur(f, n), cv2.blur(g, n); L = cv2.blur(A * f[..., None], n) / np.maximum(wf, 1e-4)[..., None]; O = np.where(wg[..., None] > 1e-3, cv2.blur(A * g[..., None], n) / np.maximum(wg, 1e-3)[..., None], A * v); e = D & ~M & (wf > 1e-4)
    a = np.clip((A - O).sum(-1) / np.maximum((L - O).sum(-1), 1e-3), 0, 1)[..., None]; A[e] = np.where((L - O).sum(-1, keepdims=True) > .05, np.minimum(A, (1 - a) * O + a * L * v), A)[e]; A[M] *= v
def vanish(I, m, h, q):
    """a white sign on a dark wall switched off (h = 1), in place: its letters and their white shine on the wall take the colour of the dark wall around them, coloured lines that cross it stay"""
    if h <= 0 or not m.any(): return
    ys, xs = np.where(m); b = int(70 * q) + 2; y0, y1, x0, x1 = max(ys.min() - b, 0), ys.max() + b + 1, max(xs.min() - b, 0), xs.max() + b + 1; A = I[y0:y1, x0:x1]; r = max(2, int(round(18 * q))); M = m[y0:y1, x0:x1].astype(np.uint8); D = cv2.GaussianBlur(cv2.dilate(M, np.ones((2 * r + 1, 2 * r + 1), np.uint8)).astype(np.float32), (0, 0), 3 * q); v = A.max(-1); n = (v - A.min(-1)) / np.maximum(v, 1e-5)
    g = (v < .035).astype(np.float32) * (1 - cv2.dilate(M, np.ones((3, 3), np.uint8))); num, den = A * 0, g * 0
    for sg, w in ((3 * q, 1.0), (10 * q, .05), (30 * q, .002)): num += cv2.GaussianBlur(A * g[..., None], (0, 0), sg) * w; den += cv2.GaussianBlur(g, (0, 0), sg) * w
    W = D * np.maximum(np.clip((.85 - n) / .25, 0, 1) * np.clip((v - .012) / .02, 0, 1), cv2.dilate(M, np.ones((3, 3), np.uint8))); A += (cv2.GaussianBlur(cv2.dilate(W, np.ones((3, 3), np.uint8)), (0, 0), .8 * q) * h)[..., None] * (num / np.maximum(den, 1e-6)[..., None] - A)
# ---------------------------------------------------------------- NEXUS as a body in the room
import between as BT, quick as QK
from quick import Quick
V2 = os.path.abspath(H_ + "/.."); BT.R = os.environ.get("V2R", V2); _Q = []
class Actor(BT.Scene):
    """a performance: his skin and clothes in space (with the simulated hoodie), and the finished pictures of him"""
    def __init__(s, name):
        if not _Q: _Q.append(Quick())
        super().__init__(name, _Q[0]); p = f"{BT.R}/renders/cloth/{name}/sim.npz"; s.sim = np.load(p) if os.path.exists(p) else None; s.simd = {k: s.sim[k] for k in s.sim.files} if s.sim is not None else None; s.w = {}; s.Gv = np.r_[s.q.part, np.concatenate([np.full(len(p), 200 + j) for j, (_, p) in enumerate(s.props)])] if s.props else s.q.part
    def world(s, i):
        i = int(min(max(i, 0), s.n - 1))
        if i not in s.w:
            D, X = s.bones; v = [s.q.skin(D, X, i, {a: w[i] for a, w in s.sh.items()})]
            if s.simd: [v[0].__setitem__(s.q.part == s.q.names.index(k), q[i]) for k, q in s.simd.items()]
            for nm, p in s.props: on = s.d[f"prop|{nm}|on"][i] if f"prop|{nm}|on" in s.d.files else 1.0; v.append(s.d[f"prop|{nm}|loc"][i] + (p * on) @ S_.q2m(s.d[f"prop|{nm}|q"][i].astype(float)).T)
            s.w[i] = np.concatenate(v).astype(np.float32)
            if len(s.w) > 12: s.w.pop(next(iter(s.w)))
        return s.w[i]
    def verts(s, i):
        if i not in s.cache:
            P, Z = s.cam.project(s.world(i), i); s.cache[i] = (P.astype(np.float32), Z.astype(np.float32))
            if len(s.cache) > 14: s.cache.pop(next(iter(s.cache)))
        return s.cache[i]
    def picture(s, i):
        import look; p = f"{BT.R}/renders/nexus/{s.name}/{i:05d}.exr"
        if os.path.exists(p): return look.read(p)
        return s.rough(i) if os.environ.get("ROUGH") else None
    def hands(s, i, size, q=.5):
        """share of every pixel of his picture that is hand, from his body in space; size: height and width of the picture"""
        if not hasattr(s, "_hf"): nm = [j for j, n in enumerate(s.q.names) if n.startswith("hand.")]; v = np.isin(s.Gv, nm); s._hc = np.repeat(v[:, None], 3, 1).astype(np.float32); s._hf = s.F.astype(np.int64)
        V = s.world(i); P, Z = s.cam.project(V, i); C = s._hc[:len(V)]; W, H = int(s.cam.W * q), int(s.cam.H * q); im = QK.raster((P * q).astype(np.float32), Z.astype(np.float32), s._hf, C, C, W, H)[1][..., 0]; x0, y0, x1, y1 = [v * q * s.cam.W / 1080 for v in s.box[i]]; h, w = size; M = np.float32([[(x1 - x0) / w, 0, x0 + (x1 - x0) / w * .5 - .5], [0, (y1 - y0) / h, y0 + (y1 - y0) / h * .5 - .5]])
        return cv2.GaussianBlur(cv2.warpAffine(cv2.dilate(im, np.ones((3, 3), np.uint8)), M, (w, h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP), (0, 0), 1.2)
    def blackhands(s, im, i, top=.045):
        """his hands are black, also close under a strong lamp: what is brighter than top is held back softly. The brightness of the surroundings of a pixel decides, so the shape of the fingers stays; the coloured light along their edges stays too"""
        M = s.hands(i, im.shape[:2])
        if M.max() < .01: return None
        c = im[..., :3]; m = c.max(-1); n = (m - c.min(-1)) / np.maximum(m, 1e-5); q = 4; h, w = m.shape; lo = lambda a: cv2.GaussianBlur(cv2.resize(a, (max(w // q, 1), max(h // q, 1)), interpolation=cv2.INTER_AREA), (0, 0), 3.0); b = cv2.resize(lo(np.minimum(m, .6) * M) / np.maximum(lo(M), 1e-3), (w, h), interpolation=cv2.INTER_LINEAR)
        return 1 - M * np.clip((.80 - n) / .30, 0, 1) * (1 - (1 + (b / top) ** 3) ** (-1 / 3))
    def rough(s, i):
        """only for tests while his pictures are not rendered yet: a quick shaded body"""
        i = int(min(max(i, 0), s.n - 1)); V = s.world(i); F = s.F.astype(np.int64); C = np.concatenate([s.q.c, np.full((len(V) - len(s.q.c), 3), .9, np.float32)]).astype(np.float32); P, Z = s.cam.project(V, i); W, H = s.cam.W, s.cam.H; z, im, nm = QK.raster(P.astype(np.float32), Z.astype(np.float32), F, QK.normals(V, F), C, W, H); hit = (z < 1e8).astype(np.float32); nm /= np.linalg.norm(nm, axis=-1, keepdims=True) + 1e-9; nm *= np.sign((nm * -s.cam.R[i][2]).sum(-1, keepdims=True) + 1e-6); l = np.clip(nm @ nrm(np.array([[-.55, -.60, .55], [-.75, .55, .35], [.8, .5, .2]])).T, 0, None); em = im.max(-1, keepdims=True) > 1.2; o = np.where(em, im * 1.2, im * (.05 + .55 * l[..., :1]) + .5 * (im + .02) * l[..., 1:2] * np.array([.15, .45, 1.6]) + .5 * (im + .02) * l[..., 2:3] * np.array([1.6, .2, .2])); b = [int(round(v * s.scale)) for v in s.box[i]]; A = cv2.GaussianBlur(np.dstack([o * hit[..., None], hit]).astype(np.float32), (3, 3), .6); return A[b[1]:b[3], b[0]:b[2]]
import skel as S_
@functools.lru_cache(4)
def actor(name): return Actor(name)
# ---------------------------------------------------------------- a set during one shot
class SetShot:
    def __init__(s, name):
        s.dir = f"{BT.R}/renders/{os.environ.get('SETDIR', 'sets')}/{name}"; s.job = json.load(open(s.dir + "/job.json")); c = np.load(s.job["cam"]); s.loc, s.look, s.lens, s.roll, s.R = c["loc"], c["look"], c["lens"], c["roll"], c["R"]; s.n = len(s.loc); s.mv = {k: v for k, v in np.load(s.job["mv"]).items()} if s.job.get("mv") else {}; s.geo = geo(s.job["geo"]); s.frames = sorted(int(f[:5]) for f in os.listdir(s.dir) if f.endswith(".exr") and f[:5].isdigit()); s.sc, s.over = s.job.get("scale", 1.0), s.job.get("over", .04); s.maps = {}; s.vk = {}
    def verts(s, k):
        if k not in s.vk: s.vk = {k: s.geo.at(s.mv, k)}
        return s.vk[k]
    def lampmap(s, l, n=1024):
        """what the set itself cuts out of the light of a lamp"""
        if l["name"] not in s.maps: m = s.geo.cast[s.geo.ob] > 0; s.maps[l["name"]] = Shade(l["loc"], l["look"], l["spot"] + 3 if l["kind"] == "spot" else l.get("fov", 84), n).draw(s.verts(0), s.geo.f[m])
        return s.maps[l["name"]]
@functools.lru_cache(2)
def setshot(name): return SetShot(name)
def rsz(a, size, it):
    """resize for any number of channels"""
    if a.ndim == 2 or a.shape[2] <= 4: return cv2.resize(a, size, interpolation=it)
    return np.concatenate([(lambda q: q if q.ndim == 3 else q[..., None])(cv2.resize(a[..., i:i + 4], size, interpolation=it)) for i in range(0, a.shape[2], 4)], 2)
def rmap(im, x, y, border=cv2.BORDER_REPLICATE):
    """values of a picture at a long list of places"""
    n = len(x); h = -(-n // 2048); q = lambda a: np.pad(np.asarray(a, np.float32).ravel(), (0, h * 2048 - n)).reshape(h, 2048); o = cv2.remap(im.astype(np.float32), q(x), q(y), cv2.INTER_LINEAR, borderMode=border); return o.reshape(h * 2048, -1)[:n]
def gbl(a, sg): return cv2.GaussianBlur(a, (0, 0), sg) if a.ndim == 2 or a.shape[2] <= 4 else np.concatenate([(lambda q: q if q.ndim == 3 else q[..., None])(cv2.GaussianBlur(a[..., i:i + 4], (0, 0), sg)) for i in range(0, a.shape[2], 4)], 2)
ONE = np.ones(3, np.float32); g3 = lambda g: np.broadcast_to(np.asarray(g, np.float32), (3,))
class Room(Stage):
    """s = Room('S02', k, t=t, focus=3.2, fstop=.6, gains=dict(fx=1.4), actors=[('S02', 12)], screens=dict(city=picture), haze=1.0)"""
    def __init__(s, name, k, t=0.0, focus=None, fstop=0.0, q=1.0, gains=None, actors=(), screens=None, haze=1.0, sig=.045, fogc=(.010, .013, .022), fog=.012, shadow=(("key", None), ("fx", None)), blur=True, mirror=1.0, lampk=None, steps=30, ao=.8, sky=None, shine=.8, dims=None, hides=None, sea=None):
        st = s.st = setshot(name); k = s.k = int(min(max(k, 0), st.n - 1)); W, H = int(round(1080 * q)), int(round(1920 * q)); super().__init__(st.loc[k], st.look[k], float(st.lens[k]), float(st.roll[k]), W, H, t, focus, fstop); s.gains = {g: g3((gains or {}).get(g, 1.0)) for g in ("key", "amb", "prac", "fx")}; s.actors = [(actor(a), int(i)) for a, i in actors]; s.screens = screens or {}; s.hz, s.sig, s.fogk, s.fogcol, s.shk, s.mb, s.mir, s.lk, s.steps, s.aok = haze, sig, fog, np.asarray(fogc, np.float32), shadow, blur, mirror, lampk or {}, steps, ao; s.occ = []; s.base = None; s.dims = dims or {}; s.hides = hides or {}; s.sea = sea; s.sky, s.shine = sky, shine                       # sky(directions (n,3)) -> light where there is no set; shine: how strongly type and lines are mirrored in the wet floor
    # ---- the set seen from here
    def see(s):
        st, k, W, H = s.st, s.k, s.W, s.H; G = st.geo; v = st.verts(k); f = s.f; L, Rc = s.c.loc[0], s.c.R[0]; Z, T = zpass((v - L) @ Rc.T, G.f, f, W / 2, H / 2, W, H, .03); s.Z, s.T = Z, T; fr = st.frames; a = max([x for x in fr if x <= k], default=fr[0]); b = min([x for x in fr if x >= k], default=fr[-1]); use = [a] if a == b else [a, b]; wt = np.array([1.0] if a == b else [(b - k) / (b - a) + .02, (k - a) / (b - a) + .02]); im, pz, pf, pcx, pcy, nr = [], [], [], [], [], []
        for p in use:
            fn = f"{st.dir}/{p:05d}.exr"; q = plate(fn); h, w = q["Z"].shape; im.append(sheets(fn, tuple(map(float, s.gains["amb"])), tuple(map(float, s.gains["prac"])))); pz.append(q["Z"]); nr.append(near(fn)); pf.append(st.lens[p] / 36 * 1920 * st.sc); pcx.append(w / 2); pcy.append(h / 2)
        n = len(G.names); E34 = np.eye(4)[:3]; A = np.tile(E34, (n, len(use), 1, 1)); S2 = np.tile(E34, (n, 1, 1)); k2 = min(k + 1, st.n - 1)
        for o in G.moving:
            m = st.mv.get(G.mv[o])
            if m is None: continue
            inv = np.linalg.inv(m[k]); S2[o] = (m[k2] @ inv)[:3]
            for j, p in enumerate(use): A[o, j] = (m[p] @ inv)[:3]
        O, hole, mv = resolve(Z, T, G.ob, L, Rc, f, W / 2, H / 2, A, st.loc[use], st.R[use], np.array(pf), np.array(pcx), np.array(pcy), pz, wt, im, st.loc[k2], st.R[k2], st.lens[k2] / 36 * H, S2, nr)
        bad = hole > .5
        if (hole == 1).any():
            m = (~bad).astype(np.float32); q = 8; lo = rsz(O * m[..., None], (W // q, H // q), cv2.INTER_AREA); lm = cv2.resize(m, (W // q, H // q), interpolation=cv2.INTER_AREA); num, den = lo * 0, lm * 0
            for sg, w_ in ((1.5, 1.0), (6, .05), (24, .002)): num += gbl(lo, sg) * w_; den += cv2.GaussianBlur(lm, (0, 0), sg) * w_
            fl = rsz(num / np.maximum(den, 1e-6)[..., None], (W, H), cv2.INTER_LINEAR); m1 = hole == 1; O[m1] = fl[m1]
        sk, sf = s.shadows("key"), s.shadows("fx"); I = lit(O, np.array(s.gains["key"], np.float32), np.array(s.gains["fx"], np.float32), sk, sf); s.wet = np.clip(O[..., 9], 0, 1); s.ob = np.where(T >= 0, G.ob[T], -1)
        for nm, v_ in s.dims.items():                                                            # single parts of the set made darker, for example a lit sign behind big type
            if v_ < 1 and nm in G.names: darker(I, s.ob == G.names.index(nm), v_, W / 1080)
        for nm, v_ in s.hides.items():
            if nm in G.names: vanish(I, s.ob == G.names.index(nm), v_, W / 1080)
        if s.sea is not None and "relief" in G.names:                                            # the water of a relief map keeps the colour of water, also where it mirrors a red room; sea: colour and height of the water
            c_, z0 = s.sea; ys, xs = np.where(s.ob == G.names.index("relief"))
            if len(ys): zw = L[2] + Z[ys, xs] * (np.stack([(xs + .5 - W / 2) / f, (H / 2 - ys - .5) / f, np.ones(len(xs))], 1) @ Rc[:, 2]) - z0; w_ = (.85 * np.clip((.0026 - zw) / .0020, 0, 1))[:, None]; v_ = I[ys, xs]; I[ys, xs] = v_ * (1 - w_) + w_ * (v_ @ np.float32([.30, .50, .20]))[:, None] * np.float32(c_)
        for o, (nm, c0, ru, uu) in G.scr.items():
            if nm not in s.screens: continue
            m = s.ob == o
            if not m.any(): continue
            tex = s.screens[nm]; ys, xs = np.where(m); z = Z[m]; d = np.stack([(xs + .5 - W / 2) / f, (H / 2 - ys - .5) / f, np.ones(len(xs))], 1) @ Rc; p = L + d * z[:, None] - c0; u = p @ ru / (ru @ ru); w_ = p @ uu / (uu @ uu); h, w = tex.shape[:2]; I[m] = rmap(tex, u * w - .5, (1 - w_) * h - .5)
        I = I * s.contact()[..., None]; I = I + s.image_of_him()
        if s.fogk: e = np.exp(-s.fogk * np.minimum(Z, 90)); I = I * e[..., None] + s.fogcol * (1 - e[..., None])
        h2 = hole == 2; I[h2] = s.fogcol * (1 - np.exp(-s.fogk * 90)) if s.fogk else 0
        if s.sky is not None and h2.any(): ys, xs = np.where(h2); I[h2] = s.sky(nrm(np.stack([(xs + .5 - W / 2) / f, (H / 2 - ys - .5) / f, np.ones(len(xs))], 1) @ Rc), s)
        zz = 1 / np.maximum(Z, .05); ed = (cv2.dilate(zz, np.ones((3, 3), np.uint8)) - cv2.erode(zz, np.ones((3, 3), np.uint8)) > .03 * zz) | (cv2.Laplacian(s.ob.astype(np.float32), cv2.CV_32F) != 0); I[ed] = cv2.GaussianBlur(I, (3, 3), .75)[ed]                     # smooth edges
        if s.fs and s.focus: C = np.abs(1 / np.maximum(Z, .05) - 1 / s.focus) * f * .016 * s.fs; I = lens(I, np.minimum(C, 32).astype(np.float32), Z < s.focus)
        if s.mb: m = mv * .5; I = smear(I, m, 45, 1.6) if np.abs(m).max() > 1.6 else I
        s.base = I.astype(np.float32); return s
    def shadows(s, g):
        """NEXUS' shadow in the light of group g"""
        o = np.ones((s.H, s.W), np.float32)
        if not s.actors or g not in [x[0] for x in s.shk]: return o
        L = [l for l in s.st.geo.lamps if l["group"] == g]
        if not L: return o
        tot = sum(l["e"] for l in L); st_ = 2 if s.W > 700 else 1
        for l in L:
            if l["e"] < .15 * tot: continue
            r = np.ones((s.H // st_, s.W // st_), np.float32)
            for a, i in s.actors:
                v = a.world(i); c = (v.min(0) + v.max(0)) / 2; d = np.linalg.norm(c - l["loc"]); sh = Shade(l["loc"], c, np.degrees(2 * np.arctan(1.18 / max(d, 1.2))) + 2, 360).draw(v, a.F.astype(np.int32)); r = np.minimum(r, pcss(s.Z, s.T, s.c.loc[0], s.c.R[0], s.f, s.W / 2, s.H / 2, sh.loc, sh.R, sh.f, sh.n, sh.Z, float(l["size"]), st_, OFS, 0))
            r = cv2.GaussianBlur(r, (0, 0), 1.6 / st_ + .4); o *= 1 - (1 - cv2.resize(r, (s.W, s.H), interpolation=cv2.INTER_LINEAR)) * l["e"] / tot
        return o
    def contact(s):
        """the dark touch of his shoes on the floor"""
        o = np.ones((s.H, s.W), np.float32)
        if not s.actors or not s.aok: return o
        st = s.st; fl = np.where(s.ob >= 0, st.geo.floor[np.maximum(s.ob, 0)], 0) > 0
        if not fl.any(): return o
        ys, xs = np.where(fl); z = s.Z[fl]; d = np.stack([(xs + .5 - s.W / 2) / s.f, (s.H / 2 - ys - .5) / s.f, np.ones(len(xs))], 1) @ s.c.R[0]; p = s.c.loc[0] + d * z[:, None]; r = np.ones(len(xs), np.float32)
        for a, i in s.actors:
            v = a.world(i); c = (v.min(0) + v.max(0))[:2] / 2; n = 160; hw = 1.1; m = v[:, 2] < .75; g = np.full((n, n), 9.0, np.float32); q = ((v[m, :2] - c + hw) / (2 * hw) * n).astype(int); ok = ((q >= 0) & (q < n)).all(1); np.minimum.at(g, (q[ok, 1], q[ok, 0]), v[m, 2][ok] - p[:, 2].mean()); g = cv2.erode(g, np.ones((3, 3), np.uint8)); k = 0
            for sg, hh, w in ((1.2, .03, .62), (4.5, .12, .42), (13, .45, .34)): k = 1 - (1 - k) * (1 - w * cv2.GaussianBlur(np.exp(-np.maximum(g, 0) / hh), (0, 0), sg))
            u = ((p[:, :2] - c + hw) / (2 * hw) * n - .5).astype(np.float32); r *= 1 - s.aok * rmap(k, u[:, 0], u[:, 1], cv2.BORDER_CONSTANT)[:, 0]
        o[fl] = r; return o
    def image_of_him(s):
        """his mirror image in the wet floor, coloured with the finished pictures of him"""
        W, H = s.W, s.H; o = np.zeros((H, W, 3), np.float32)
        if not s.actors or not s.mir: return o
        fl = np.where(s.ob >= 0, s.st.geo.floor[np.maximum(s.ob, 0)], 0) > 0
        if not fl.any(): return o
        q = .5; w, h = int(W * q), int(H * q); acc = np.zeros((h, w, 4), np.float32)
        for a, i in s.actors:
            v = a.world(i); im = a.picture(i); c = np.full((len(v), 3), .004, np.float32)
            if im is not None:
                P, Z = a.cam.project(v, i); z, _ = a.depth(i); b = a.box[i]; x, y = np.clip((P[:, 0]).astype(int), 0, a.cam.W - 1), np.clip(P[:, 1].astype(int), 0, a.cam.H - 1); vis = Z < z[y, x] + .03; x2, y2 = (P[:, 0] - b[0] * a.scale).astype(int), (P[:, 1] - b[1] * a.scale).astype(int); ok = vis & (x2 >= 0) & (y2 >= 0) & (x2 < im.shape[1]) & (y2 < im.shape[0]); c[ok] = im[y2[ok], x2[ok], :3]; lo = ~ok
                if ok.any(): med = {g: c[ok & (a.Gv == g)].mean(0) * .6 if (ok & (a.Gv == g)).any() else np.float32(.004) for g in np.unique(a.Gv)}; [c.__setitem__(lo & (a.Gv == g), m) for g, m in med.items()]
            vm = v * [1, 1, -1]; cm = s.c.scaled(q); P, Z = cm.project(vm, 0); z, at, _ = BT.raster(P.astype(np.float32), Z.astype(np.float32), a.F, np.c_[c, v[:, 2]].astype(np.float32), w, h, a.G); hit = z < 1e8; I = np.dstack([at[..., :3] * hit[..., None], hit.astype(np.float32)]).astype(np.float32); hg = np.where(hit, at[..., 3], 0).astype(np.float32); b0, b1 = cv2.GaussianBlur(I, (0, 0), 1.3 * W / 1080, sigmaY=2.6 * W / 1080), cv2.GaussianBlur(I, (0, 0), 4.5 * W / 1080, sigmaY=13 * W / 1080); hb = cv2.GaussianBlur(hg, (0, 0), 6); k = np.clip(hb / 1.0, 0, 1)[..., None]; acc = np.maximum(acc, b0 * (1 - k) + b1 * k)
        acc = cv2.resize(acc, (W, H)); g8 = 8 if W % 8 == 0 and H % 8 == 0 else 1; y, x = np.mgrid[0:H // g8, 0:W // g8].astype(np.float32) * g8 + g8 / 2; d = s.c.ray(x, y, 0); cs = np.clip(-d[..., 2], 0, 1); F = cv2.resize((.035 + .965 * (1 - cs) ** 5).astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR); k = (F * s.wet * np.float32(s.mir * 1.5) * fl)[..., None]; s.darken = None; return acc[..., :3] * k        # how strongly the floor mirrors changes slowly over the picture: every eighth point is enough
    # ---- haze with beams
    def beams(s):
        if not s.hz: return 0
        L = [l for l in s.st.geo.lamps if l["beam"] > 0 and l["name"] not in s.lk or s.lk.get(l["name"], 0) > 0]; q = 5; w, h = s.W // q, s.H // q; D = s.Z[q // 2::q, q // 2::q][:h, :w].copy()
        for a, i in s.actors: z = s.bodyz(a, i); D = np.minimum(D, z[q // 2::q, q // 2::q][:h, :w])
        if not L: return 0
        la, SR, Sf, Sn, SZ, NR, Nf, Nn, NZ = [], [], [], [], [], [], [], [], []
        for l in L:
            ax = np.array(l["look"]) - l["loc"]; ax /= np.linalg.norm(ax); gk = s.gains[l["group"]] * (s.lk.get(l["name"], l["beam"])) * l["e"] * .030 * np.array(l["col"]); half = np.radians(l["spot"] / 2); la.append([*l["loc"], *ax, *gk, np.cos(half) if l["kind"] == "spot" else .06, np.cos(half * (1 - l["blend"])) if l["kind"] == "spot" else .5, dict(area=0, spot=1, point=2)[l["kind"]]]); m = s.st.lampmap(l); SR.append(m.R); Sf.append(m.f); Sn.append(m.n); SZ.append(m.Z); d = (None, 1)
            if s.actors: a, i = s.actors[0]; v = a.world(i); c = (v.min(0) + v.max(0)) / 2; dd = np.linalg.norm(c - l["loc"]); sh = Shade(l["loc"], c, np.degrees(2 * np.arctan(1.15 / max(dd, 1.2))) + 2, 220).draw(v, a.F.astype(np.int32)); NR.append(sh.R); Nf.append(sh.f); Nn.append(sh.n); NZ.append(sh.Z)
            else: NR.append(np.eye(3)); Nf.append(1.0); Nn.append(0); NZ.append(np.zeros((1, 1), np.float32))
        o = haze(D, s.c.loc[0], s.c.R[0], s.f, s.W / 2, s.H / 2, q, np.array(la), np.array(SR), np.array(Sf), np.array(Sn), block(SZ), np.array(NR), np.array(Nf), np.array(Nn), block(NZ), s.steps, s.sig, float(s.t), s.k % 16); o = cv2.GaussianBlur(o, (0, 0), 1.36); return cv2.resize(o, (s.W, s.H), interpolation=cv2.INTER_CUBIC).clip(0) * s.hz
    def bodyz(s, a, i):
        key = (a.name, i)
        if getattr(s, "_bz", (None,))[0] != key: v = a.world(i); z, _ = zpass((v - s.c.loc[0]) @ s.c.R[0].T, a.F.astype(np.int32), s.f, s.W / 2, s.H / 2, s.W, s.H, .05); s._bz = (key, z)
        return s._bz[1]
    def him(s, j=0, gain=1.0, tint=None, a=1.0, d=None, blur=0.0, hand=.045):
        """puts the finished picture of NEXUS into the room, hidden where the set is in front of him"""
        A, i = s.actors[j]; im = A.picture(i)
        if im is None: return s
        b = A.box[i]; im = im.copy(); g_ = A.blackhands(im, i, hand) if hand and os.path.exists(f"{BT.R}/renders/nexus/{A.name}/{i:05d}.exr") else None
        if g_ is not None: im[..., :3] *= g_[..., None]
        im[..., :3] *= np.asarray(gain if tint is None else np.asarray(tint) * gain, np.float32); x0, y0, x1, y1 = [v * s.W / 1080 for v in b]; w, h = int(round(x1 - x0)), int(round(y1 - y0))
        if w < 2 or h < 2: return s                                                                     # he has left the picture
        im = cv2.resize(im, (w, h), interpolation=cv2.INTER_CUBIC if w > im.shape[1] else cv2.INTER_AREA).clip(0); im[..., 3] = np.minimum(im[..., 3], 1); z = s.bodyz(A, i); X0, Y0 = int(round(x0)), int(round(y0)); zb, zs = z[Y0:Y0 + h, X0:X0 + w], s.Z[Y0:Y0 + h, X0:X0 + w]
        if zb.shape == im.shape[:2]:
            e = cv2.dilate(-zb, np.ones((3, 3), np.uint8)); e = np.where(-e < 1e8, -e, 1e9); front = ((zs < e - .012) & (e < 1e8)).astype(np.float32)
            if front.any(): im = im * (1 - cv2.GaussianBlur(front, (0, 0), .7))[..., None]
        dist = d or float(np.median(zb[zb < 1e8])) if zb.size and (zb < 1e8).any() else d or 3.0; return s.layer(dist, arr_img(im), X0, Y0, w, h, blur=blur, a=a)
    # ---- drawing
    def behind(s, d, fn, tol=.02):
        """wraps a drawing so that the set (and only the set) hides it"""
        def go(c):
            if s.mirror: return fn(c)
            m = np.clip((s.Z - (d - tol)) / .03 + .5, 0, 1); a = (m * 255).astype(np.uint8); z = np.dstack([a, a, a, a]); im = skia.Image.fromarray(np.ascontiguousarray(z), skia.ColorType.kRGBA_8888_ColorType, skia.AlphaType.kPremul_AlphaType); c.saveLayer(); fn(c); c.save(); p = skia.Paint(); p.setBlendMode(skia.BlendMode.kDstIn); M = c.getTotalMatrix(); c.resetMatrix(); k = c.imageInfo().width() / s.W; c.scale(k, k); c.drawImageRect(im, skia.Rect.MakeWH(s.W, s.H), skia.Rect.MakeWH(s.W, s.H), ST.SM0, p); c.restore(); c.restore()
        return go
    def on(s, O, right, up, fn, k=1.0, blur=None, bias=0.0, mir=True, occ=True):
        n = len(s.items); super().on(O, right, up, fn, k, blur, bias, mir)
        if occ and len(s.items) > n: q = s.items[-1]; s.items[-1] = (q[0], q[1], s.behind(q[0], q[2]), q[3], q[4])
        return s
    def _draw(s, items, scale=1.0):
        if s.mirror or scale != 1.0: return super()._draw(items, scale)
        A = np.zeros((s.H, s.W, 4), np.float16); A[..., :3] = s.cur; A[..., 3] = 1; return s._paint(items, A)
    def _paint(s, items, A):
        import math; W, H = s.W, s.H; info = skia.ImageInfo.Make(W, H, ST.F16, ST.PRE, ST.LIN); S = skia.Surface.MakeRasterDirect(info, A, W * 8); m = S.getCanvas(); run = []
        def flush():
            if not run: return
            cc = run[0][0]
            if cc < 1.3: [fn(m) for _, fn in run]
            else:
                q = 1 if cc < 3 else 2 if cc < 6 else 4 if cc < 16 else 8; w, h = max(2, W // q), max(2, H // q); B = np.zeros((h, w, 4), np.float16); T = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(w, h, ST.F16, ST.PRE, ST.LIN), B, w * 8); k = T.getCanvas(); k.clear(skia.Color4f(0, 0, 0, 0)); k.scale(w / W, h / H); [fn(k) for _, fn in run]; f = cv2.filter2D(B.astype(np.float32), -1, disc(round(cc / q, 1)), borderType=cv2.BORDER_REPLICATE); im = arr_img(f); m.save(); m.resetMatrix(); m.drawImageRect(im, skia.Rect.MakeWH(w, h), skia.Rect.MakeWH(W, H), ST.SM0, skia.Paint()); m.restore()
            run.clear()
        for d, _, fn, bl, mr in sorted(items, key=lambda q: (-q[0], q[1])):
            cc = s.coc(d) if bl is None else bl; cc = 0 if cc < 1.3 else min(ST.BINS[1:], key=lambda b: abs(math.log(b / cc)))
            if run and run[0][0] != cc: flush()
            run.append((cc, fn))
        flush(); del m; return A.astype(np.float32)
    def render(s, **k):
        if s.base is None: s.see()
        if s.shine and any(q[4] for q in s.items):
            fl = np.where(s.ob >= 0, s.st.geo.floor[np.maximum(s.ob, 0)], 0)
            if fl.max() > 0:
                Rf = s.reflection(1.0, 7.0)
                if Rf is not None: s.base = s.base + Rf[..., :3] * (s.wet * s.shine * 1.6 * fl)[..., None]
        s.cur = s.base; A = s._draw([q for q in s.items if q[0] > .25])[..., :3]; A = A + s.beams(); s.cur = A; return s._draw([q for q in s.items if q[0] <= .25])[..., :3]
# ---------------------------------------------------------------- ordering plates
def order(name, set_, cam, frames, mv=None, args=None, scale=.6, spp=24, geo_name=None, over=.04):
    """writes the job of a shot: cam: Cam with one place per picture; frames: pictures that the renderer computes"""
    d = f"{BT.R}/renders/{os.environ.get('SETDIR', 'sets')}/{name}"; os.makedirs(d, exist_ok=True); np.savez(d + "/cam.npz", loc=cam.loc, look=cam.look, lens=cam.lens, roll=cam.roll, R=cam.R); j = dict(set=set_, args=args or {}, cam=d + "/cam.npz", frames=[int(f) for f in frames], out=d, scale=scale, spp=spp, threads=4, over=over, geo=f"{BT.R}/renders/geo/{geo_name or set_}.npz", tag=name)
    if mv: np.savez(d + "/mv.npz", **mv); j["mv"] = d + "/mv.npz"
    json.dump(j, open(d + "/job.json", "w"), indent=1); return j
