"""Step 1 (numpy): turns the free base body (CC0, Blender Studio) into clothes. Everything is a distance field on a 5 mm grid:
body -> softened and inflated -> hoodie with hood, trousers, sneakers -> marching cubes -> open meshes, saved in character/build/*.npz.
Units: metres, z up, the figure looks towards -y, its left hand is at +x. Height 1.88 m (6 ft 2)."""
import numpy as np, os, embreex.rtcore_scene as rs, embreex.mesh_construction as mc, scipy.ndimage as nd
from skimage import measure
import sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../engine')); import skel as S
D = os.path.dirname(os.path.abspath(__file__)); K = 1.88 / 1.690; d = np.load(f"{D}/body_base.npz"); V = d["v"].copy(); V[:, 2] -= V[:, 2].min(); V *= K; F4 = d["f"]; F = np.concatenate([F4[:, :3], F4[:, [0, 2, 3]]])
sh = np.exp(-((V[:, 2] - 1.50) / .12) ** 2) * np.clip((np.abs(V[:, 0]) - .08) / .12, 0, 1); V[:, 0] *= 1 + .045 * sh  # a little broader in the shoulders
V = S.raise_arms(V); np.savez(f"{D}/body.npz", v=V, f=F4)
H = .005; LO = np.array([-.76, -.36, -.02]); N = np.array([304, 136, 404]); X, Y, Z = [LO[i] + H * (np.arange(N[i]) + .5) for i in range(3)]
def grid(): return np.meshgrid(X, Y, Z, indexing="ij", sparse=True)
def sm(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def inside():
    s = rs.EmbreeScene(); mc.TriangleMesh(s, V[F].astype(np.float32)); gx, gy = np.meshgrid(X, Y, indexing="ij"); n = gx.size; o = np.c_[gx.ravel() + 1e-5, gy.ravel() + 1e-5, np.full(n, LO[2] - .1)].astype(np.float32); dr = np.tile(np.float32([0, 0, 1]), (n, 1)); occ = np.zeros((n, N[2]), bool); act = np.arange(n); z0 = o[:, 2].copy(); state = np.zeros(n, bool); last = np.zeros(n)
    for _ in range(40):
        oo = o[act].copy(); oo[:, 2] = z0[act]; t = s.run(oo, dr[act], query="DISTANCE"); hit = t < 50
        act, t = act[hit], t[hit]
        if not len(act): break
        z = z0[act] + t
        for a, q in zip(act, z):
            if state[a]: occ[a, max(0, int(np.ceil((last[a] - LO[2]) / H - .5))):max(0, int(np.ceil((q - LO[2]) / H - .5)))] = True
            last[a] = q; state[a] = ~state[a]
        z0[act] = z + 1e-5
    return occ.reshape(N)
def signed(o): return ((nd.distance_transform_edt(~o) - nd.distance_transform_edt(o)) * H).astype(np.float32)
def seg(p, a, b, r0, r1):
    """rounded cone between two points"""
    a, b = np.array(a, float), np.array(b, float); ab = b - a; L2 = ab @ ab; t = np.clip(((p[0] - a[0]) * ab[0] + (p[1] - a[1]) * ab[1] + (p[2] - a[2]) * ab[2]) / L2, 0, 1)
    return np.sqrt((p[0] - a[0] - t * ab[0]) ** 2 + (p[1] - a[1] - t * ab[1]) ** 2 + (p[2] - a[2] - t * ab[2]) ** 2) - (r0 + (r1 - r0) * t)
def ell(p, c, r): q = np.sqrt(((p[0] - c[0]) / r[0]) ** 2 + ((p[1] - c[1]) / r[1]) ** 2 + ((p[2] - c[2]) / r[2]) ** 2); return (q - 1) * min(r)
def surf(f):
    v, t, n, _ = measure.marching_cubes(f, 0.0, spacing=(H, H, H)); return v + LO + H / 2, t[:, ::-1]
def clip(v, t, f):
    """cuts a triangle mesh along f = 0 and keeps f < 0 (new vertices exactly on the line)"""
    ins = f < 0; k = ins[t].sum(1); out = [t[k == 3]]; V2 = [v]; n = len(v); E = {}
    new = []
    def cut(a, b):
        key = (min(a, b), max(a, b))
        if key not in E: w = f[a] / (f[a] - f[b]); w = min(max(w, .02), .98); E[key] = n + len(new); new.append(v[a] + (v[b] - v[a]) * w)
        return E[key]
    T = []
    for q in t[(k == 1) | (k == 2)]:
        g = ins[q]; 
        if g.sum() == 1: r = np.where(g)[0][0]; a, b, c = q[r], q[(r + 1) % 3], q[(r + 2) % 3]; T.append((a, cut(a, b), cut(a, c)))
        else: r = np.where(~g)[0][0]; a, b, c = q[r], q[(r + 1) % 3], q[(r + 2) % 3]; x, y = cut(b, a), cut(c, a); T += [(x, b, c), (x, c, y)]
    if T: out.append(np.array(T)); V2.append(np.array(new))
    return np.concatenate(V2), np.concatenate(out)
def largest(v, t):
    import scipy.sparse as sp, scipy.sparse.csgraph as g
    G = sp.coo_matrix((np.ones(len(t) * 2), (np.r_[t[:, 0], t[:, 1]], np.r_[t[:, 1], t[:, 2]])), shape=(len(v),) * 2); _, l = g.connected_components(G, directed=False); big = np.bincount(l[t[:, 0]]).argmax(); t = t[l[t[:, 0]] == big]; u, i = np.unique(t, return_inverse=True); return v[u], i.reshape(-1, 3)
# joints of the figure, measured on the mesh (left side; the right side mirrors x)
J = dict(shoulder=tuple(S.SH), elbow=tuple(S.EL), wrist=tuple(S.WR))
if __name__ == "__main__":
    p = grid(); B = signed(inside())
    ax = np.abs(p[0]); P = (ax, p[1], p[2]); soft = nd.gaussian_filter(B, 5.0)
    # ---- hoodie: softened torso + roomy sleeves + wide hood with a pointed opening (from the reference picture)
    end = np.array(J["wrist"]) + S.nrm(np.array(J["wrist"]) - np.array(J["elbow"])) * .09; arm = np.minimum(seg(P, J["shoulder"], J["elbow"], .092, .082), seg(P, J["elbow"], end, .082, .070)); x, y, z = p
    tors = soft - (.024 + .022 * sm(1.38, 1.02, z) + .010 * sm(-.02, -.14, y) * sm(1.45, 1.25, z)); g = smin(tors, ell(p, (0, .005, 1.08), (.218, .170, .17)), .06); g = smin(g, arm, .030); g = smin(g, ell(p, (0, .020, 1.545), (.205, .120, .085)), .05)
    back = np.clip((y + .03) / .245, 0, 1); rnd = np.sqrt(np.clip(1 - back ** 2.3, 0, 1)); a_ = (.152 + .032 * sm(-.17, -.02, y)) * rnd + 1e-4; zc = 1.742 + .010 * sm(-.1, .1, y); up = (.205 - .010 * sm(-.05, -.18, y)) * (rnd * .9 + .1 * rnd ** 2) + 1e-4; dn = (.172 + .03 * sm(0, .12, y)) * rnd ** .7 + 1e-4
    dz = z - zc; hh = np.where(dz > 0, up, dn); n = np.where(dz > 0, 1.78, 1.72); r = (np.abs(x) / a_) ** n + (np.abs(dz) / hh) ** n; hood = ((r + 1e-9) ** (1 / n) - 1) * np.minimum(a_, hh) * .86
    neck = seg(P, (0, .030, 1.54), (0, .030, 1.66), .135, .128); g = smin(g, neck, .05); g = smin(g, hood, .050); g = nd.gaussian_filter(g, 1.3); v, t = surf(g); w, e = np.array(J["wrist"]), np.array(J["elbow"]); ax_ = (w - e) / np.linalg.norm(w - e)
    def along(v): return (np.abs(v[:, 0]) - w[0]) * ax_[0] + (v[:, 1] - w[1]) * ax_[1] + (v[:, 2] - w[2]) * ax_[2]
    def rim(v): zz = v[:, 2]; yr = np.interp(zz, [1.50, 1.575, 1.64, 1.74, 1.84, 1.95], [-.40, -.152, -.138, -.126, -.142, -.170]); return np.where((np.abs(v[:, 0]) < .2) & (zz > 1.50), yr - v[:, 1], -1.0)
    v, t = clip(v, t, rim(v)); v, t = clip(v, t, np.where(np.abs(v[:, 0]) > .36, along(v) - .050, -1.0)); v, t = clip(v, t, np.where(np.abs(v[:, 0]) <= .36, .955 - v[:, 2], -1.0)); hv, ht = largest(v, t)
    np.savez(f"{D}/hoodie.npz", v=hv, t=ht); print("hoodie", hv.shape, ht.shape, hv.min(0).round(3), hv.max(0).round(3))
    # ---- trousers
    leg = np.minimum(seg(P, (.100, 0, .95), (.143, .012, .545), .112, .091), seg(P, (.143, .012, .545), (.186, .056, .15), .091, .080)); hipb = soft - .016; q = smin(np.where(z < 1.12, hipb, 9.0), leg, .03); q = np.maximum(q, z - 1.06); q = np.maximum(q, np.where(z < .87, (.010 - ax) * sm(.88, .84, z) - 9 * (1 - sm(.88, .84, z)), -9)); q = nd.gaussian_filter(q, 1.2)
    v, t = surf(q); v, t = clip(v, t, v[:, 2] - 1.045); v, t = clip(v, t, .150 - v[:, 2]); tv, tt = largest(v, t); np.savez(f"{D}/trousers.npz", v=tv, t=tt); print("trousers", tv.shape, tt.shape, tv.min(0).round(3), tv.max(0).round(3))
