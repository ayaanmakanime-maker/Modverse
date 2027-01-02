"""Cycles computes only the key frames of a scene; the pictures between them are rebuilt by following every point of the body, its clothes and the things in its hands through their real 3D movement.
Cloth grain and seams stay locked to the surface, edges come from the computed pictures, and a place that is hidden in one key frame is taken from the other one.
usage: between.py keys <name|all>             -> writes the list of key frames into renders/perf/<name>.json
       between.py reblur <name|all>          -> deletes finished pictures with fast movement, so that fill makes them again
       between.py fill <name|all> [worker workers]   -> renders/nexus/<name>/*.exr from renders/cy/<name>/*.exr"""
import sys, os, json, numpy as np, cv2, numba as nb; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import skel as S
from cam import Cam
from quick import Quick
from look import read
R = os.path.abspath(os.path.join(os.path.dirname(__file__), "..")); cv2.setNumThreads(1)
@nb.njit(fastmath=True, cache=True)
def raster(P, Z, F, A, W, H, G):
    """z-buffer with perspective-correct values A (n, k) and the number of the garment part G per triangle"""
    K = A.shape[1]; zb = np.full((H, W), 1e9, np.float32); o = np.zeros((H, W, K), np.float32); gb = np.full((H, W), -1, np.int16)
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
                wa, wb, wc = w / za, u / zb_, v / zc; z = 1 / (wa + wb + wc)
                if z < zb[y, x]:
                    zb[y, x] = z; gb[y, x] = G[t]
                    for k in range(K): o[y, x, k] = (wa * A[a, k] + wb * A[b, k] + wc * A[c, k]) * z
    return zb, o, gb
@nb.njit(cache=True)
def seen(g, zz, mx, my, gk, zk):
    """1 where a surface point of picture i can also be seen in picture k: nothing may lie in front of it there, not even beside it (a cord counts as soon as it touches the place)"""
    H, W = g.shape; o = np.ones((H, W), np.float32)
    for y in range(H):
        for x in range(W):
            if g[y, x] < 0: continue
            cx, cy = int(np.floor(mx[y, x] + .5)), int(np.floor(my[y, x] + .5)); z = zz[y, x]
            for j in range(-2, 3):
                for i in range(-2, 3):
                    u, v = cx + i, cy + j
                    if u < 0 or v < 0 or u >= W or v >= H or gk[v, u] < 0: continue
                    if zk[v, u] < z - (.030 if gk[v, u] == g[y, x] else .0015): o[y, x] = 0.0
    return o
def boxmesh(size, center, n=6):
    """a box whose sides are cut into small squares"""
    w, t, h = size; c = np.array(center, float); V, F = [], []; g = np.linspace(-1, 1, n + 1)
    for ax in range(3):
        for sg in (-1, 1):
            k = len(V); p = np.zeros(((n + 1) ** 2, 3)); uu, vv = np.meshgrid(g, g, indexing="ij"); o = [i for i in range(3) if i != ax]; p[:, ax] = sg; p[:, o[0]] = uu.ravel(); p[:, o[1]] = vv.ravel(); V += list(p * np.array([w, t, h]) / 2 + c)
            for i in range(n):
                for j in range(n): a = k + i * (n + 1) + j; F += [(a, a + 1, a + n + 1), (a + 1, a + n + 2, a + n + 1)]
    return np.array(V), np.array(F)
def ballmesh(r, n=24):
    th, ph = np.meshgrid(np.linspace(0, np.pi, n), np.linspace(0, 2 * np.pi, 2 * n), indexing="ij"); V = r * np.stack([np.sin(th) * np.cos(ph), np.sin(th) * np.sin(ph), np.cos(th)], -1).reshape(-1, 3); m = 2 * n; F = []
    for i in range(n - 1):
        for j in range(m - 1): a = i * m + j; F += [(a, a + 1, a + m), (a + 1, a + m + 1, a + m)]
    return V, np.array(F)
def patchup(o, hid, g, r=26):
    """places that a thing in his hand covers in both key pictures take the colour of the nearest visible place of the same part of the body"""
    if not hid.any(): return o
    for k in np.unique(g[hid]):
        m = hid & (g == k); ys, xs = np.where(m); y0, y1, x0, x1 = max(ys.min() - r, 0), ys.max() + r, max(xs.min() - r, 0), xs.max() + r; w = (slice(y0, y1), slice(x0, x1)); ok = (g[w] == k) & ~hid[w]
        if not ok.any(): continue
        d, lab = cv2.distanceTransformWithLabels((~ok).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); gy, gx = np.where(ok); iy, ix = np.zeros(lab.max() + 1, int), np.zeros(lab.max() + 1, int); iy[lab[gy, gx]] = gy; ix[lab[gy, gx]] = gx; q = m[w] & (d < r); c = o[w]; c[q] = c[iy[lab[q]], ix[lab[q]]]
    return o
class Scene:
    def __init__(s, name, q=None):
        s.q = q or Quick(); s.name = name; s.job = json.load(open(f"{R}/renders/perf/{name}.json")); d = s.d = np.load(s.job["perf"]); s.n = len(d["root"]); s.scale = s.job["scale"]; W, H = int(round(1080 * s.scale)), int(round(1920 * s.scale)); M = d["cam_R"]; c = s.cam = Cam(d["cam_loc"], d["cam_loc"] + M[:, 2], d["cam_lens"], 0.0, W, H); c.R = M; s.box = np.load(s.job["boxes"])["b"]; s.cache = {}
        s.sh = {k[2:]: d[k] for k in d.files if k.startswith("s|")}; F = [s.q.f.astype(np.int64)]; G = [s.q.part[s.q.f[:, 0]]]; s.props = []; k = len(s.q.v)
        for nm, p in (s.job.get("props") or {}).items(): v, f = ballmesh(p["size"][0] / 2) if p.get("kind") == "ball" else boxmesh(p["size"], p.get("center", (0, 0, 0))); s.props.append((nm, v)); F.append(f + k); G.append(np.full(len(f), 200 + len(s.props))); k += len(v)
        s.F = np.concatenate(F); s.G = np.concatenate(G).astype(np.int16); s.bones = s._bones()
    def _bones(s):
        """world rotations and places of all bones from the saved rotations (the same way Blender works them out)"""
        d, n = s.d, s.n; D, X = {}, {}
        for b in S.NAMES:
            p = S.PAR[b]; q = S.q2m(d["q|" + b].astype(float))
            if p is None: D[b] = S.R0[b] @ q @ S.R0[b].T; X[b] = S.ap(np.broadcast_to(S.R0[b], (n, 3, 3)), d["root"].astype(float)); continue
            base = D[p] @ S.R0[b]; X[b] = X[p] + S.ap(D[p], S.HEAD[b] - S.HEAD[p])
            if b == "hips": X[b] = X[b] + S.ap(base, d["hips"].astype(float))
            if "q|loc|" + b in d.files: X[b] = X[b] + S.ap(base, d["q|loc|" + b].astype(float))
            D[b] = base @ q @ S.R0[b].T
        return D, X
    def verts(s, i):
        if i not in s.cache:
            D, X = s.bones; v = [s.q.skin(D, X, i, {a: w[i] for a, w in s.sh.items()})]
            for nm, p in s.props: on = s.d[f"prop|{nm}|on"][i] if f"prop|{nm}|on" in s.d.files else 1.0; v.append(s.d[f"prop|{nm}|loc"][i] + (p * on) @ S.q2m(s.d[f"prop|{nm}|q"][i].astype(float)).T)
            v = np.concatenate(v); P, Z = s.cam.project(v, i); s.cache[i] = (P.astype(np.float32), Z.astype(np.float32))
            if len(s.cache) > 14: s.cache.pop(next(iter(s.cache)))
        return s.cache[i]
    def depth(s, i):
        k = ("z", i)
        if k not in s.cache: P, Z = s.verts(i); z, _, g = raster(P, Z, s.F, np.zeros((len(P), 0), np.float32), s.cam.W, s.cam.H, s.G); s.cache[k] = (z, g)
        return s.cache[k]
    def inner(s, i):
        """how far a place lies inside the outline of key picture i, in pixels"""
        k = ("i", i)
        if k not in s.cache: s.cache[k] = cv2.distanceTransform((s.depth(i)[0] < 1e8).astype(np.uint8), cv2.DIST_L2, 5)
        return s.cache[k]
    def full(s, a, i):
        x0, y0 = [int(round(v * s.scale)) for v in s.box[i][:2]]; o = np.zeros((s.cam.H, s.cam.W, 4), np.float32); h, w = a.shape[:2]; h, w = min(h, s.cam.H - y0), min(w, s.cam.W - x0); o[y0:y0 + h, x0:x0 + w] = a[:h, :w]; return o
    def fill(s, i, a, b, A, B):
        """picture i from the full key pictures A (frame a) and B (frame b)"""
        P, Z = s.verts(i); Pa, Za = s.verts(a); Pb, Zb = s.verts(b); z, at, g = raster(P, Z, s.F, np.c_[Pa, Za, Pb, Zb].astype(np.float32), s.cam.W, s.cam.H, s.G); hit = z < 1e8
        if not hit.any(): return A * 0
        y, x = np.mgrid[0:s.cam.H, 0:s.cam.W].astype(np.float32); x += .5; y += .5; va, vb = np.dstack([at[..., 0] - x, at[..., 1] - y]), np.dstack([at[..., 3] - x, at[..., 4] - y]); far, lab = cv2.distanceTransformWithLabels((~hit).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); idx = np.zeros(lab.max() + 1, np.int64); ys, xs = np.where(hit); idx[lab[ys, xs]] = ys * s.cam.W + xs; near = idx[lab]
        va, vb = va.reshape(-1, 2)[near], vb.reshape(-1, 2)[near]; za, zb = at[..., 2], at[..., 5]
        def get(I, v, zz, k, w0):
            mx, my = x + v[..., 0] - .5, y + v[..., 1] - .5; p = cv2.remap(I, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT); zk, gk = s.depth(k); vis = seen(g, zz, mx, my, gk, zk); ins = (mx > 1) & (my > 1) & (mx < s.cam.W - 2) & (my < s.cam.H - 2)
            deep = cv2.remap(s.inner(k), mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT) > 1.5; bad = ~hit & (far > 1.2) & deep; return p, (np.where(bad, 0, vis) * np.where(ins, 1.0, .02) + .002) * w0, bad, hit & (vis < .5) & (g < 200) & (gk[np.clip(np.floor(my + .5), 0, s.cam.H - 1).astype(int), np.clip(np.floor(mx + .5), 0, s.cam.W - 1).astype(int)] >= 200)      # bad: outside the body, but the key picture shows a surface there; last: covered by a thing in his hand
        pa, wa, ba, ha = get(A, va, za, a, (b - i) / (b - a)); pb, wb, bb, hb = get(B, vb, zb, b, (i - a) / (b - a)); o = (pa * wa[..., None] + pb * wb[..., None]) / (wa + wb)[..., None]; o[..., 3] = np.clip(o[..., 3], 0, 1); o[..., :3] = np.maximum(o[..., :3], 0); o[ba & bb] = 0; return patchup(o, ha & hb, g)
def speed(s, i):
    """how far the fastest parts move during one frame, in pixels"""
    a, b = max(i - 1, 0), min(i + 1, s.n - 1); return float(np.percentile(np.abs(s.verts(b)[0] - s.verts(a)[0]) / max(b - a, 1), 99.8))
def mblur(s, I, i, shutter=.5, N=9):
    """blur of movement for half a frame time, along the real path of every point of the body"""
    a, b = max(i - 1, 0), min(i + 1, s.n - 1); P, Z = s.verts(i); Pa, _ = s.verts(a); Pb, _ = s.verts(b); v = (Pb - Pa) / max(b - a, 1)
    m = np.percentile(np.abs(v), 99.8)
    if m < 3: return I
    N = int(np.clip(np.ceil(m * shutter / 3.0), N, 45))                                         # fine enough that no separate outlines can be seen
    z, at, g = raster(P, Z, s.F, v.astype(np.float32), s.cam.W, s.cam.H, s.G); hit = z < 1e8
    if not hit.any(): return I
    _, lab = cv2.distanceTransformWithLabels((~hit).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); idx = np.zeros(lab.max() + 1, np.int64); ys, xs = np.where(hit); idx[lab[ys, xs]] = ys * s.cam.W + xs; w = at.reshape(-1, 2)[idx[lab]]; w = cv2.GaussianBlur(w, (0, 0), 3.0); y, x = np.mgrid[0:s.cam.H, 0:s.cam.W].astype(np.float32); o = np.zeros_like(I)
    for k in np.linspace(-shutter / 2, shutter / 2, N, dtype=np.float32): o += cv2.remap(I, x + w[..., 0] * k, y + w[..., 1] * k, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return o / N
def keys(s, px=34.0, most=4):
    """key frames: close together where he moves fast, blinks or looks somewhere else, up to four frames apart when he is calm"""
    sel = np.arange(0, len(s.q.v), 23); D, X = s.bones; P = []
    for i in range(s.n): P.append(s.verts(i)[0][sel] / s.scale)
    P = np.array(P); d = np.linalg.norm(np.diff(P, axis=0), axis=-1); inside = ((P[1:] > -40) & (P[1:] < [1120, 1960])).all(-1); m = np.array([np.percentile(a[k], 98.5) if k.any() else 0 for a, k in zip(d, inside)]); g = np.linalg.norm(np.diff(s.d["gaze"][:, :2], axis=0), axis=1) / .012; lid = sum(np.abs(np.diff(s.sh[f"eye.{q}|{w}"])) for q in "LR" for w in ("close", "squint", "wide")) * .45; c = m / px + np.minimum(g, .5) + np.minimum(lid, .6); o = [0]; acc = 0
    for i in range(1, s.n):
        acc += c[i - 1]
        if i - o[-1] >= most or acc >= 1 or i == s.n - 1: o.append(i); acc = 0
    return o
def write(p, a):
    import OpenEXR
    with OpenEXR.File({"compression": OpenEXR.DWAA_COMPRESSION, "type": OpenEXR.scanlineimage}, {"RGBA": a.astype(np.float16)}) as f: f.write(p + ".part"); os.replace(p + ".part", p)
if __name__ == "__main__":
    mode = sys.argv[1]; N = sorted(f[:-5] for f in os.listdir(R + "/renders/perf") if f.endswith(".json") and f[:-5] != "all") if sys.argv[2] == "all" else sys.argv[2].split(","); q = Quick(); tot = 0
    for nm in N:
        s = Scene(nm, q)
        if mode == "keys":
            k = keys(s); s.job["frames"] = [int(i) for i in k]; s.job["out"] = f"{R}/renders/cy/{nm}"; s.job.update(blur=0, threads=4); json.dump(s.job, open(f"{R}/renders/perf/{nm}.json", "w"), indent=1); a = s.box[k]; mp = ((a[:, 2] - a[:, 0]) * (a[:, 3] - a[:, 1])).sum() / 1e6 * s.scale ** 2; tot += mp; print(nm, s.n, "frames", len(k), "keys", f"{mp:.0f} Mpx", flush=True)
        elif mode == "reblur":
            K = s.job["frames"]; f = [i for i in sorted({v for x, y in zip(K, K[1:]) if y - x == 1 for v in (x, y)}) if speed(s, i) * .5 > 27 and os.path.exists(f"{R}/renders/nexus/{nm}/{i:05d}.exr")]; [os.remove(f"{R}/renders/nexus/{nm}/{i:05d}.exr") for i in f]; print(nm, len(f), "fast pictures", f, flush=True)
        else:
            w, ws = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (0, 1); K = s.job["frames"]; out = f"{R}/renders/nexus/{nm}"; os.makedirs(out, exist_ok=True); segs = list(zip(K, K[1:]))
            for j, (a, b) in enumerate(segs):
                if j % ws != w: continue
                pa, pb = f"{R}/renders/cy/{nm}/{a:05d}.exr", f"{R}/renders/cy/{nm}/{b:05d}.exr"
                if not (os.path.exists(pa) and os.path.exists(pb)): continue
                todo = [i for i in range(a, b) if not os.path.exists(f"{out}/{i:05d}.exr")] + ([b] if b == K[-1] and not os.path.exists(f"{out}/{b:05d}.exr") else [])
                if not todo: continue
                A, B = s.full(read(pa), a), s.full(read(pb), b)
                for i in todo:
                    I = A if i == a else B if i == b else s.fill(i, a, b, A, B); I = mblur(s, I, i); x0, y0, x1, y1 = [int(round(v * s.scale)) for v in s.box[i]]
                    if x1 > x0 and y1 > y0: write(f"{out}/{i:05d}.exr", I[y0:y1, x0:x1])
            print(nm, "filled", flush=True)
    if mode == "keys": print("total", f"{tot:.0f} Mpx")
