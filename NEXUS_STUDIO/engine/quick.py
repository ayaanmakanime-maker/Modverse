"""Fast preview of NEXUS without Blender: numpy skinning and a numba z-buffer (about 20 pictures per second at 270 x 480). Also gives depth and shadow masks to the compositor."""
import numpy as np, os, numba as nb
import skel as S
from cam import Cam
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
@nb.njit(fastmath=True, cache=True)
def raster(P, Z, F, N, C, W, H):
    zb = np.full((H, W), 1e9, np.float32); im = np.zeros((H, W, 3), np.float32); nm = np.zeros((H, W, 3), np.float32)
    for t in range(len(F)):
        a, b, c = F[t]; za, zb_, zc = Z[a], Z[b], Z[c]
        if za < .02 or zb_ < .02 or zc < .02: continue
        ax, ay, bx, by, cx, cy = P[a, 0], P[a, 1], P[b, 0], P[b, 1], P[c, 0], P[c, 1]; x0, x1 = max(0, int(np.floor(min(ax, bx, cx)))), min(W - 1, int(np.ceil(max(ax, bx, cx)))); y0, y1 = max(0, int(np.floor(min(ay, by, cy)))), min(H - 1, int(np.ceil(max(ay, by, cy))))
        if x1 < x0 or y1 < y0: continue
        d = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
        if abs(d) < 1e-9: continue
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                px, py = x + .5, y + .5; u = ((px - ax) * (cy - ay) - (cx - ax) * (py - ay)) / d; v = ((bx - ax) * (py - ay) - (px - ax) * (by - ay)) / d; w = 1 - u - v
                if u < -.002 or v < -.002 or w < -.002: continue
                z = w * za + u * zb_ + v * zc
                if z < zb[y, x]:
                    zb[y, x] = z
                    for k in range(3): nm[y, x, k] = w * N[a, k] + u * N[b, k] + v * N[c, k]; im[y, x, k] = w * C[a, k] + u * C[b, k] + v * C[c, k]
    return zb, im, nm
@nb.njit(fastmath=True, cache=True)
def normals(V, F):
    n = np.zeros_like(V)
    for t in range(len(F)):
        a, b, c = F[t]; e0, e1, e2 = V[b, 0] - V[a, 0], V[b, 1] - V[a, 1], V[b, 2] - V[a, 2]; f0, f1, f2 = V[c, 0] - V[a, 0], V[c, 1] - V[a, 1], V[c, 2] - V[a, 2]; x, y, z = e1 * f2 - e2 * f1, e2 * f0 - e0 * f2, e0 * f1 - e1 * f0
        for i in (a, b, c): n[i, 0] += x; n[i, 1] += y; n[i, 2] += z
    for i in range(len(n)): l = np.sqrt(n[i, 0] ** 2 + n[i, 1] ** 2 + n[i, 2] ** 2) + 1e-12; n[i] /= l
    return n
class Quick:
    def __init__(s):
        d = np.load(ROOT + "/character/models/skin.npz"); s.v, s.f, s.c, s.i, s.w, s.part, s.names = d["v"].astype(np.float32), d["f"], d["c"], d["i"].astype(int), d["w"], d["part"], [str(x) for x in d["names"]]; s.sk = {k[3:]: d[k] for k in d.files if k.startswith("SK|")}; s.head = np.array([S.HEAD[n] for n in S.NAMES], np.float32)
    def skin(s, D, X, k, shapes=None, sim=None):
        """vertex places of frame k; shapes {'eye.L|close': weight}"""
        v = s.v
        if shapes:
            v = v.copy()
            for n, w in shapes.items():
                if n in s.sk and abs(w) > 1e-3: m = s.part == s.names.index(n.split("|")[0]); v[m] += s.sk[n] * w
        R = np.array([D[n][k] for n in S.NAMES], np.float32); T = np.array([X[n][k] for n in S.NAMES], np.float32) - np.einsum("bij,bj->bi", R, s.head); o = np.zeros_like(v)
        for j in range(s.i.shape[1]):
            m = np.where(s.w[:, j] > 1e-4)[0]; b = s.i[m, j]; o[m] += s.w[m, j, None] * (np.einsum("nij,nj->ni", R[b], v[m]) + T[b])
        if sim is not None:
            for n in sim.files: o[s.part == s.names.index(n)] = sim[n][k]
        return o
    def draw(s, V, cam, i, bg=(.035, .038, .05), floor=True, extra=None):
        F, C = s.f, s.c
        if extra: F, C, V = np.concatenate([F, extra[1] + len(V)]), np.concatenate([C, extra[2]]), np.concatenate([V, extra[0]])
        V = V.astype(np.float32); N = normals(V, F); P, Z = cam.project(V, i); zb, im, nm = raster(P.astype(np.float32), Z.astype(np.float32), F.astype(np.int64), N, C.astype(np.float32), cam.W, cam.H); hit = zb < 1e8; L = np.array([[.35, -.75, .55], [-.9, .25, .35], [.85, .45, .2]]); L /= np.linalg.norm(L, axis=1)[:, None]; nm /= np.linalg.norm(nm, axis=-1, keepdims=True) + 1e-9; vdir = -cam.R[i][2]; nm *= np.sign((nm * vdir).sum(-1, keepdims=True) + 1e-6); l = np.clip(nm @ L.T, 0, None); em = im.max(-1, keepdims=True) > 1.2; sh = im * (.25 + 1.1 * l[..., :1]) + .35 * (im + .03) * l[..., 1:2] * np.array([.5, .8, 2.2]) + .5 * (im + .03) * l[..., 2:3] * np.array([1.6, .5, .5]); o = np.where(em, im * .55, sh); g = np.zeros_like(o) + np.array(bg)
        if floor:
            y, x = np.mgrid[0:cam.H, 0:cam.W]; d = cam.ray(x + .5, y + .5, i); k = np.where(d[..., 2] < -1e-3, -cam.loc[i][2] / np.minimum(d[..., 2], -1e-3), 1e9); p = cam.loc[i] + d * k[..., None]; on = k < 40; ch = ((np.floor(p[..., 0] * 2) + np.floor(p[..., 1] * 2)) % 2) * .018 + .045; g = np.where(on[..., None], (ch * np.exp(-k / 14))[..., None] + .01, g); hit = hit & ((zb < (k * (d @ cam.R[i][2])) + .02) | ~on)
        return (np.clip(np.where(hit[..., None], o, g), 0, 1) ** (1 / 2.2) * 255).astype(np.uint8), np.where(hit, zb, 1e9)
