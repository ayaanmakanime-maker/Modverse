"""Step 1c (numpy): the left high-top sneaker as a distance field -> character/build/shoe.npz (upper with raised panels, chunky sole, laces; attribute 'tint' 0 black, 1 red, 2 dark grey). The right one is its mirror image."""
import numpy as np, os; from functools import reduce; from skimage import measure; import scipy.ndimage as nd, pymeshlab as ml
D = os.path.dirname(os.path.abspath(__file__)); h = .0027; O = np.array([.190, .056, 0]); f = np.array([.342, -.940, 0]); s = np.array([.940, .342, 0]); up = np.array([0, 0, 1.])
U, W, Z = [np.arange(a, b, h) for a, b in ((-.115, .275), (-.090, .090), (-.014, .240))]; u, w, z = np.meshgrid(U, W, Z, indexing="ij", sparse=True)
def smin(a, b, k): q = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - q) + a * q - k * q * (1 - q)
def ell(c, r): q = np.sqrt(((u - c[0]) / r[0]) ** 2 + ((w - c[1]) / r[1]) ** 2 + ((z - c[2]) / r[2]) ** 2); return (q - 1) * min(r)
def cap(a, b, r0, r1, su=1.0): a, b = np.array(a), np.array(b); d = b - a; t = np.clip(((u - a[0]) * d[0] + (w - a[1]) * d[1] + (z - a[2]) * d[2]) / (d @ d), 0, 1); return np.sqrt(((u - a[0] - t * d[0]) / su) ** 2 + (w - a[1] - t * d[1]) ** 2 + (z - a[2] - t * d[2]) ** 2) - (r0 + (r1 - r0) * t)
def sm(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
# ---- outline of the sole (top view): half width over the length, round at both ends
XS = np.array([-.088, -.080, -.060, -.030, .02, .07, .12, .155, .185, .210, .230, .243]); WS = np.array([.0, .022, .039, .0445, .0425, .0455, .0540, .0565, .0520, .0415, .0250, .0]); CW = np.array([0, 0, 0, 0, .001, .003, .004, .003, .001, -.002, -.004, -.005])
wd = np.interp(u, XS, WS); ce = np.interp(u, XS, CW); out = np.sqrt(np.maximum(np.abs(w - ce) - wd, 0) ** 2 + (np.maximum(XS[0] - u, 0) + np.maximum(u - XS[-1], 0)) ** 2); ins = np.maximum(np.abs(w - ce) - wd, np.maximum(XS[0] - u, u - XS[-1])); pl = nd.gaussian_filter(np.where(out > 0, out, np.broadcast_to(ins, np.broadcast_shapes(out.shape, ins.shape)))[..., 0], 2.0)[..., None]
spring = .012 * sm(.150, .243, u) ** 1.3; th = .034 + .004 * sm(.02, -.08, u) - .003 * sm(.15, .24, u)
side = .0055 * np.sin(np.clip((z - spring) / th, 0, 1) * np.pi) ** .6; groove = .0022 * np.exp(-((z - spring - th * .36) / .0022) ** 2); sole = np.maximum(pl - side + groove, np.maximum(spring - z, z - spring - th)); tread = .0016 * (np.sin(u * 2 * np.pi / .011) > 0) * (z < spring + .005); sole = sole + tread
# ---- upper: toe box, vamp, heel, collar
g = smin(cap((-.022, 0, .060), (-.030, 0, .215), .0455, .0505, 1.12), cap((.000, .001, .074), (.140, .004, .050), .0450, .0420), .035); g = smin(g, ell((.160, .003, .036), (.078, .0535, .0455)), .030)
inner = cap((-.022, 0, .140), (-.034, 0, .300), .0410, .0450, 1.12); rimz = .196 + .014 * sm(.0, -.09, u) - .010 * sm(.0, .06, u); g = np.maximum(g, z - rimz); g = np.maximum(g, .030 - z)
ang = np.hypot((u + .030) / 1.12, w); collar = np.hypot(ang - .0475, z - rimz + .003) - .0075; g = smin(g, collar, .006); g = np.maximum(g, -np.maximum(inner, .150 - z))
# raised panels (1.8 mm): toe guard, lace bands, heel counter, ankle strap
def edge(d, e=.0016): return np.clip(.5 - d / e / 2, 0, 1)
guard = np.maximum(-(u - .168 - .020 * (1 - (w / .055) ** 2) - .25 * (z - .045)), z - .068); heel = np.maximum(u + .018 + .20 * (z - .09), z - .118); xl = .064 - (z - .100) * .28; lace = np.where(z > .088, np.abs(np.abs(w) - .0245) - .0085, 1); lace = np.maximum(lace, np.maximum(.005 - u, u - .105)); strap = np.maximum(np.abs(z - .166 - .10 * (u + .03)) - .0125, u - .018)
quarter = np.maximum(np.abs(u - .050 + .55 * (z - .065)) - .012, z - .102)
pan = reduce(np.maximum, [edge(guard), edge(heel), edge(lace), edge(strap), edge(quarter)]); g = g - .0019 * pan
tongue = np.maximum(cap((.070, 0, .098), (.030, 0, .224), .027, .033), np.abs((u - .070) * .953 + (z - .098) * .302 - .016) - .0065); g = smin(g, tongue, .005)
def mc(x, n): v, t, _, _ = measure.marching_cubes(nd.gaussian_filter(x, .7), 0, spacing=(h, h, h)); m = ml.MeshSet(verbose=False); m.add_mesh(ml.Mesh(v + [U[0], W[0], Z[0]], t[:, ::-1])); m.meshing_decimation_quadric_edge_collapse(targetfacenum=n, qualitythr=.5, preservenormal=True, planarquadric=True); q = m.current_mesh(); return q.vertex_matrix(), q.face_matrix()
def world(v): return O + v[:, :1] * f + v[:, 1:2] * s + v[:, 2:] * up
uv, ut = mc(g, 16000); sv, st = mc(sole, 9000)
sp = .012 * sm(.150, .243, sv[:, 0]) ** 1.3; zz = (sv[:, 2] - sp) / .034; tint = np.full(len(sv), 2.0); tu = np.zeros(len(uv)); tu[(uv[:, 0] < -.070) & (np.abs(uv[:, 1]) < .011) & (uv[:, 2] > .120)] = 1.0
parts = [(world(uv), ut, tu), (world(sv), st, tint)]; SOLE = np.r_[np.full(len(uv), -1.0), zz]
def band(P, Nn, wi, t):
    """a flat lace: rectangle wi x t swept along P"""
    P = np.array(P); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N = Nn - (Nn * T).sum(1)[:, None] * T; N /= np.linalg.norm(N, axis=1)[:, None]; B = np.cross(T, N); a = np.linspace(0, 2 * np.pi, 10, endpoint=False); cs, sn = np.cos(a), np.sin(a); v = (P[:, None] + wi * np.sign(cs)[None, :, None] * np.abs(cs)[None, :, None] ** .7 * B[:, None] + t * sn[None, :, None] * N[:, None]).reshape(-1, 3); q = []
    for i in range(len(P) - 1):
        for j in range(10): A, B_, C, E = i * 10 + j, i * 10 + (j + 1) % 10, (i + 1) * 10 + (j + 1) % 10, (i + 1) * 10 + j; q += [(A, B_, C), (A, C, E)]
    return v, np.array(q)
G = nd.gaussian_filter(g, .7); gx, gy, gz = np.gradient(G, h)
def outside(p, d):
    """walks along -d from far away until the surface is met"""
    for k in np.arange(.09, -.03, -.0009):
        q = p + d * k; i = np.round((q - [U[0], W[0], Z[0]]) / h).astype(int)
        if (i < 0).any() or (i >= G.shape).any(): continue
        if G[tuple(i)] < 0: n_ = np.array([gx[tuple(i)], gy[tuple(i)], gz[tuple(i)]]); return q, n_ / np.linalg.norm(n_)
    return p, d
for i, t in enumerate(np.linspace(0, 1, 8)):
    c = np.array([.112 - .082 * t ** .9, 0, .060 + .128 * t ** 1.25]); d = np.array([.55 + .35 * t, 0, .83 - .55 * t]); d /= np.linalg.norm(d); al = np.array([-d[2], 0, d[0]]); P, N = [], []
    for y in np.linspace(-.030, .030, 13): q, n_ = outside(c + [0, y, 0] + al * ((.0045 if i % 2 else -.0045) * y / .030), d); P.append(q + n_ * .0026); N.append(n_)
    P = np.array(P); N = np.array(N)
    for _ in range(3): P[1:-1] = (P[:-2] + P[2:] + 2 * P[1:-1]) / 4; N[1:-1] = (N[:-2] + N[2:] + 2 * N[1:-1]) / 4
    v, q = band(P, N, .0036, .0015); parts.append((world(v), q, np.full(len(v), 2.0)))
n = 0; V, T, A = [], [], []
for v, t, a in parts: V.append(v); T.append(t + n); A.append(a); n += len(v)
np.savez(f"{D}/shoe.npz", v=np.concatenate(V), t=np.concatenate(T), tint=np.concatenate(A), sole=np.r_[SOLE, np.full(n - len(SOLE), -1.0)]); print("shoe", n, "vertices", sum(len(t) for t in T), "faces", np.concatenate(V).min(0).round(3), np.concatenate(V).max(0).round(3))
