"""The pictures between two rendered key pictures, and the blur of movement, both worked out from the real 3D movement of his body.
Every point of a picture is looked up in the two key pictures. Each part of him (torso, sleeves, hood, every finger, cords ...) has its own clean colour layer, so that nothing of the thing behind it or in front of it sticks to its edge;
the outline comes from the body itself (many points per pixel), not from the key pictures; a place that only one key picture shows is faded in softly; and a fast hand is drawn at many moments of the exposure, with the right thing behind it.
fill(s, i, a, b, A, B)   the picture i between the keys a and b        key(s, i, I)   a key picture with the blur of its movement          s: setview.Actor, pictures: whole frame, float32 RGBA, light values"""
import os, numpy as np, cv2, numba as nb, skel as S, scipy.sparse as sp_
cv2.setNumThreads(1); SHUTTER = .5
@nb.njit(fastmath=True, cache=True)
def zpass(P, Z, F, need, jx, jy, zb, tb, ub, vb):
    """which triangle each pixel sees (its point moved by jx, jy), only where need is set"""
    H, W = need.shape
    for y in range(H):
        for x in range(W): zb[y, x] = 1e9; tb[y, x] = -1
    for t in range(len(F)):
        a, b, c = F[t]; za, zB, zc = Z[a], Z[b], Z[c]
        if za < .02 or zB < .02 or zc < .02: continue
        ax, ay, bx, by, cx, cy = P[a, 0] - jx, P[a, 1] - jy, P[b, 0] - jx, P[b, 1] - jy, P[c, 0] - jx, P[c, 1] - jy
        x0, x1, y0, y1 = int(np.ceil(min(ax, bx, cx) - .5)), int(np.floor(max(ax, bx, cx) - .5)), int(np.ceil(min(ay, by, cy) - .5)), int(np.floor(max(ay, by, cy) - .5)); x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, W - 1), min(y1, H - 1)
        if x1 < x0 or y1 < y0: continue
        d = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
        if abs(d) < 1e-9: continue
        d = 1 / d
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if not need[y, x]: continue
                px, py = x + .5 - ax, y + .5 - ay; u = (px * (cy - ay) - (cx - ax) * py) * d; v = ((bx - ax) * py - px * (by - ay)) * d; w = 1 - u - v
                if u < -.002 or v < -.002 or w < -.002: continue
                z = 1 / (w / za + u / zB + v / zc)
                if z < zb[y, x]: zb[y, x] = z; tb[y, x] = t; ub[y, x] = u; vb[y, x] = v
@nb.njit(fastmath=True, cache=True)
def attr(tb, ub, vb, zb, F, Z, A, o):
    H, W = tb.shape; K = A.shape[1]
    for y in range(H):
        for x in range(W):
            t = tb[y, x]
            if t < 0: continue
            a, b, c = F[t]; u, v, z = ub[y, x], vb[y, x], zb[y, x]; wa, wb, wc = (1 - u - v) / Z[a] * z, u / Z[b] * z, v / Z[c] * z
            for k in range(K): o[y, x, k] = wa * A[a, k] + wb * A[b, k] + wc * A[c, k]
@nb.njit(fastmath=True, cache=True)
def cub(buf, st, h, w, y, x, o):
    """smooth look-up in one colour layer"""
    y = min(max(y, 0.), h - 1.001); x = min(max(x, 0.), w - 1.001); iy, ix = int(y), int(x); fy, fx = y - iy, x - ix; a = -.6; o[0] = 0.; o[1] = 0.; o[2] = 0.
    wy = (a * fy * (1 - fy) ** 2, 1 - (a + 3) * fy ** 2 + (a + 2) * fy ** 3, 1 - (a + 3) * (1 - fy) ** 2 + (a + 2) * (1 - fy) ** 3, a * fy ** 2 * (1 - fy)); wx = (a * fx * (1 - fx) ** 2, 1 - (a + 3) * fx ** 2 + (a + 2) * fx ** 3, 1 - (a + 3) * (1 - fx) ** 2 + (a + 2) * (1 - fx) ** 3, a * fx ** 2 * (1 - fx))
    for j in range(4):
        yy = min(max(iy + j - 1, 0), h - 1)
        for i in range(4):
            xx = min(max(ix + i - 1, 0), w - 1); k = st + (yy * w + xx) * 3; g = wy[j] * wx[i]; o[0] += g * buf[k]; o[1] += g * buf[k + 1]; o[2] += g * buf[k + 2]
    for i in range(3): o[i] = max(o[i], 0.)
@nb.njit(fastmath=True, cache=True)
def side(buf, mid, o, r, y, x, z, out):
    """colour of part r at a place of a key picture; where the part covers itself (rim and inside of the hood, a bent sleeve) the depth z says which side is meant"""
    st, y0, x0, h, w = o[r, 0], o[r, 1], o[r, 2], o[r, 3], o[r, 4]; y = y - y0; x = x - x0; iy, ix = min(max(int(y + .5), 0), h - 1), min(max(int(x + .5), 0), w - 1); far = z > mid[o[r, 5] + iy * w + ix]; cub(buf, st + (h * w * 3 if far else 0), h, w, y, x, out)
@nb.njit(fastmath=True, cache=True)
def shade(tb, ub, vb, zb, F, G, Z, Pa, Za, Pb, Zb, ja, jb, oa, ba, ma, ob, bb, mb, wa_, wb_, C, N):
    """adds the colours of one set of points; ja, jb: shift of the points inside the pixel, taken back in the key picture so that cloth keeps its sharpness"""
    H, W = tb.shape; p, q = np.zeros(3), np.zeros(3)
    for y in range(H):
        for x in range(W):
            t = tb[y, x]
            if t < 0: continue
            a, b, c = F[t]; r = G[t]; u, v, z = ub[y, x], vb[y, x], zb[y, x]; w0, w1, w2 = (1 - u - v) / Z[a] * z, u / Z[b] * z, v / Z[c] * z; wa, wb = wa_[y, x], wb_[y, x]
            if oa[r, 0] < 0: wa = 0.
            if ob[r, 0] < 0: wb = 0.
            s = wa + wb
            if s <= 0: continue
            if wa > 0: side(ba, ma, oa, r, w0 * Pa[a, 1] + w1 * Pa[b, 1] + w2 * Pa[c, 1] - jb - .5, w0 * Pa[a, 0] + w1 * Pa[b, 0] + w2 * Pa[c, 0] - ja - .5, w0 * Za[a] + w1 * Za[b] + w2 * Za[c], p)
            if wb > 0: side(bb, mb, ob, r, w0 * Pb[a, 1] + w1 * Pb[b, 1] + w2 * Pb[c, 1] - jb - .5, w0 * Pb[a, 0] + w1 * Pb[b, 0] + w2 * Pb[c, 0] - ja - .5, w0 * Zb[a] + w1 * Zb[b] + w2 * Zb[c], q)
            for k in range(3): C[y, x, k] += ((p[k] if wa > 0 else 0.) * wa + (q[k] if wb > 0 else 0.) * wb) / s
            N[y, x] += 1
@nb.njit(cache=True)
def steps(z, r, J, far=2):
    """pixels beside an inner edge: one on the near side, two on the far side"""
    H, W = z.shape; o = np.zeros((H, W), np.uint8)
    for y in range(H):
        for x in range(W):
            if r[y, x] < 0: continue
            for j in range(-far, far + 1):
                for i in range(-far, far + 1):
                    v, u = y + j, x + i
                    if v < 0 or u < 0 or v >= H or u >= W or r[v, u] < 0: continue
                    dz = z[v, u] - z[y, x]; lim = J[r[y, x], r[v, u]] * max(abs(i), abs(j), 1)
                    if abs(dz) > lim and (dz < 0 or max(abs(i), abs(j)) <= 1): o[y, x] = 1
    return o
@nb.njit(fastmath=True, cache=True)
def share(tb, zb, G, need, r, z, J, own, oth):
    """counts for every edge pixel how many of its points lie on its own surface and how many on another one (the rest is empty)"""
    H, W = r.shape
    for y in range(H):
        for x in range(W):
            if not need[y, x] or tb[y, x] < 0: continue
            if r[y, x] < 0: oth[y, x] += 1; continue
            l = J[G[tb[y, x]], r[y, x]]
            if l > 0 and abs(zb[y, x] - z[y, x]) < 1.5 * l: own[y, x] += 1
            else: oth[y, x] += 1
@nb.njit(fastmath=True, cache=True)
def unmix(I, z, r, e, own, oth, J, C, ok):
    """the pure colour of the surface in an edge pixel: what the surface behind or in front adds to the pixel is taken away"""
    H, W = r.shape
    for y in range(H):
        for x in range(W):
            if r[y, x] < 0: continue
            if not e[y, x]: ok[y, x] = 1; C[y, x] = I[y, x, :3]; continue
            if own[y, x] < .42: continue
            o0 = o1 = o2 = n = 0.
            if oth[y, x] > .02:
                for d in range(1, 5):
                    for j in range(-d, d + 1):
                        for i in range(-d, d + 1):
                            if max(abs(i), abs(j)) != d: continue
                            v, u = y + j, x + i
                            if v < 0 or u < 0 or v >= H or u >= W or r[v, u] < 0 or e[v, u]: continue
                            if abs(z[v, u] - z[y, x]) > J[r[v, u], r[y, x]] * d: o0 += I[v, u, 0]; o1 += I[v, u, 1]; o2 += I[v, u, 2]; n += 1
                    if n > 0: break
                if n == 0: continue
                f = oth[y, x] / n; o0 *= f; o1 *= f; o2 *= f
            f = 1 / own[y, x]; m = 0.
            for j in range(-1, 2):
                for i in range(-1, 2):
                    if 0 <= y + j < H and 0 <= x + i < W: m = max(m, I[y + j, x + i, 0], I[y + j, x + i, 1], I[y + j, x + i, 2])
            C[y, x, 0] = min(max((I[y, x, 0] - o0) * f, 0.), 2 * m); C[y, x, 1] = min(max((I[y, x, 1] - o1) * f, 0.), 2 * m); C[y, x, 2] = min(max((I[y, x, 2] - o2) * f, 0.), 2 * m); ok[y, x] = 1
@nb.njit(cache=True)
def hidden(r, zz, mx, my, rk, zk, J):
    """1 where a point of this picture is covered by something nearer in key picture k (at least three of the four pixels around it)"""
    H, W = r.shape; o = np.zeros((H, W), np.uint8)
    for y in range(H):
        for x in range(W):
            if r[y, x] < 0: continue
            cx, cy = int(np.floor(mx[y, x])), int(np.floor(my[y, x])); z = zz[y, x]; n = 0
            if cx < 0 or cy < 0 or cx >= W - 1 or cy >= H - 1: o[y, x] = 1; continue
            for j in range(2):
                for i in range(2):
                    q = rk[cy + j, cx + i]
                    if q >= 0 and zk[cy + j, cx + i] < z - (max(.008, J[q, q] * .6) if q == r[y, x] else .0006 if q >= 37 and q < 40 and (r[y, x] == 31 or r[y, x] >= 37 and r[y, x] < 40) else .004): n += 1
            o[y, x] = n >= 3
    return o
@nb.njit(fastmath=True, cache=True)
def pick(P, Z, F, I, m):
    """the triangles that can touch a wanted place (I: sums of the wanted places, m: how far they may move)"""
    H, W = I.shape[0] - 1, I.shape[1] - 1; o = np.empty(len(F), np.int32); n = 0
    for t in range(len(F)):
        a, b, c = F[t]
        if Z[a] < .02 or Z[b] < .02 or Z[c] < .02: continue
        x0, x1 = int(min(P[a, 0], P[b, 0], P[c, 0]) - m), int(max(P[a, 0], P[b, 0], P[c, 0]) + m) + 2; y0, y1 = int(min(P[a, 1], P[b, 1], P[c, 1]) - m), int(max(P[a, 1], P[b, 1], P[c, 1]) + m) + 2
        x0, y0, x1, y1 = min(max(x0, 0), W), min(max(y0, 0), H), max(min(x1, W), 0), max(min(y1, H), 0)
        if x1 > x0 and y1 > y0 and I[y1, x1] - I[y0, x1] - I[y1, x0] + I[y0, x0] > 0: o[n] = t; n += 1
    return o[:n].copy()
# ------------------------------------------------------------------ parts
_FINE = []
def fine(q):
    """the surface as the renderer sees it: thickness and smooth subdivision of cloth and hands, as weights (see finemesh.py)"""
    if not _FINE:
        d = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../motion/fine.npz")); parts = []; F = []; home = []; inner = []; st = 0
        for j, nm in enumerate(q.names):
            ids = np.where(q.part == j)[0]; ft = q.f[q.part[q.f[:, 0]] == j].astype(np.int64)
            if f"{nm}|f" in d.files:
                n, N, M = d[f"{nm}|n"]; A = sp_.csr_matrix((d[f"{nm}|W"], (d[f"{nm}|I"], d[f"{nm}|K"])), (M, N)); so = d[f"{nm}|solid"] if f"{nm}|solid" in d.files else None; assert n == len(ids), nm; h0 = np.asarray(A.argmax(1)).ravel(); inner.append((h0 >= n) if so is not None and so[0] == 0 else np.zeros(M, bool)); h = h0 % n; parts.append((ids, A, so, d[f"{nm}|q"].astype(np.int64) if so is not None else None)); F.append(d[f"{nm}|f"].astype(np.int64) + st); home.append(ids[h]); st += M
            else: parts.append((ids, None, None, None)); F.append(ft - ids[0] + st); home.append(ids); inner.append(np.zeros(len(ids), bool)); st += len(ids); assert ids[-1] - ids[0] == len(ids) - 1
        _FINE.append((parts, np.concatenate(F), np.concatenate(home), st, np.concatenate(inner)))
    return _FINE[0]
@nb.njit(fastmath=True, cache=True)
def normals(v, q):
    """normals at the points of a mesh of four-sided faces, weighted with the angle (as the renderer does it)"""
    o = np.zeros_like(v); p = np.empty((4, 3), np.float32)
    for f in range(len(q)):
        for i in range(4): p[i] = v[q[f, i]]
        a, b = p[2] - p[0], p[3] - p[1]; n = np.array([a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], np.float32); n /= np.sqrt((n * n).sum()) + 1e-12
        for i in range(4): e, g = p[(i + 1) % 4] - p[i], p[i - 1] - p[i]; w = np.arccos(min(max((e * g).sum() / (np.sqrt((e * e).sum() * (g * g).sum()) + 1e-12), -1.), 1.)); o[q[f, i]] += n * w
    for i in range(len(o)): o[i] /= np.sqrt((o[i] * o[i]).sum()) + 1e-12
    return o
def faces(s):
    if not hasattr(s, "_ff"): parts, F, home, n, _ = fine(s.q); b = len(s.q.v); s._ff = np.concatenate([F] + [s.F[s.G == 200 + j + 1] - b + n for j in range(len(s.props))]).astype(np.int64)
    return s._ff
def verts(s, i):
    """places of all points of the refined surface in picture i, and their distance"""
    k = ("f", i)
    if k not in s.cache:
        w = s.world(i); parts = fine(s.q)[0]; o = []
        for ids, A, so, q in parts:
            v = w[ids]
            if so is not None: u = v + normals(v, q) * np.float32(so[1] * so[2]); v = np.concatenate([v, u] if so[0] == 0 else [u, v])
            o.append(A @ v if A is not None else v)
        v = np.concatenate(o + [w[len(s.q.v):]]); P, Z = s.cam.project(v, i); s.cache[k] = (P.astype(np.float32), Z.astype(np.float32))
    return s.cache[k]
def regions(s):
    """number of the part for every triangle, and how large a step in depth still belongs to one surface"""
    if hasattr(s, "_reg"): return s._reg
    q = s.q; bone = np.array(S.NAMES)[q.i[np.arange(len(q.v)), q.w.argmax(1)]]; nm = np.array(q.names)[q.part]; sd = np.where(np.char.endswith(bone, ".L") | np.char.endswith(bone, "_L"), 1, np.where(np.char.endswith(bone, ".R") | np.char.endswith(bone, "_R"), 2, 0)); low = np.char.lower(bone); has = lambda *k: np.any([np.char.find(low, w) >= 0 for w in k], axis=0); R = np.zeros(len(q.v), np.int16)
    arm = has("uparm", "fore", "twist", "hand") & (sd > 0); leg = has("thigh", "shin", "foot", "toe") & (sd > 0); cloth = np.isin(nm, ["hoodie", "seams", "pocket", "N insignia", "waistband", "eyelet.L", "eyelet.R", "cuff.L", "cuff.R"]); R[cloth & arm] = sd[cloth & arm]; R[cloth & ~arm & has("head", "neck")] = 3; low_ = cloth & has("fore", "twist", "hand"); R[low_ & (sd == 1)] = 34; R[low_ & (sd == 2)] = 35; R[nm == "hood hem"] = 33; R[(nm == "cuff.L")] = 34; R[(nm == "cuff.R")] = 35
    for k, n in enumerate(("cord.L", "cord.R")): R[(nm == n) | (nm == n.replace("cord", "cord tip"))] = 4 + k
    tr = np.char.startswith(nm, "cargo") | np.char.startswith(nm, "ankle"); R[tr] = 8; R[tr & leg] = 5 + sd[tr & leg]
    for k, w in enumerate("LR"):
        R[nm == f"sneaker.{w}"] = 9 + k; h = nm == f"hand.{w}"; R[h] = 11 + 10 * k
        for j, f in enumerate(("thumb", "index", "middle", "ring", "pinky")): R[h & has(f)] = 12 + 10 * k + j
    R[np.isin(nm, ["face", "neck"])] = 31; R[np.isin(nm, ["brow.L", "brow.R"])] = 37; R[np.isin(nm, ["eye.L", "eye.R"])] = 38; R[np.isin(nm, ["lids.L", "lids.R"])] = 39; n = 44 + len(s.props); J = np.zeros((n, n), np.float32); J[np.arange(n), np.arange(n)] = .020
    for a, b in ((0, 1), (0, 2), (0, 3), (8, 6), (8, 7), (3, 33), (36, 33), (1, 34), (2, 35)): J[a, b] = J[b, a] = .020
    for o in (11, 21): J[o:o + 6, o:o + 6] = .0075
    _, F, home, _, inner = fine(q); Rf = R[home]; Rf[inner & (Rf == 3)] = 36; G = Rf[F[:, 0]]; G = np.concatenate([G] + [np.full((s.G == 200 + j + 1).sum(), 44 + j, np.int16) for j in range(len(s.props))]).astype(np.int16); s._reg = G, J, R; return s._reg
def buffers(s):
    H, W = s.cam.H, s.cam.W; return np.empty((H, W), np.float32), np.empty((H, W), np.int32), np.empty((H, W), np.float32), np.empty((H, W), np.float32)
def centre(s, i):
    """depth, part and triangle of every pixel of picture i"""
    k = ("c", i)
    if k not in s.cache: G, J, _ = regions(s); P, Z = verts(s, i); b = buffers(s); zpass(P, Z, faces(s), np.ones((s.cam.H, s.cam.W), np.bool_), 0., 0., *b); r = np.where(b[1] >= 0, G[np.maximum(b[1], 0)], -1).astype(np.int16); s.cache[k] = (*b, r)
    return s.cache[k]
def near(mask):
    """for every pixel the number of the nearest pixel of the mask, and how far it is"""
    d, lab = cv2.distanceTransformWithLabels((~mask).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); idx = np.zeros(lab.max() + 1, np.int64); ys, xs = np.where(mask); idx[lab[ys, xs]] = ys * mask.shape[1] + xs; return idx[lab], d
def layers(s, k, I):
    """the clean colours of every part in key picture k: an edge that is mixed with something else is replaced by the colour just beside it"""
    key = ("l", k)
    if key in s.cache: return s.cache[key]
    G, J, _ = regions(s); z, _, _, _, r = centre(s, k); hit = r >= 0; H, W = r.shape; _, e = edges(s, k); need = e; P, Z = verts(s, k); F = faces(s); T = pick(P, Z, F, cv2.integral(need.astype(np.uint8)), 2.); F, GT = F[T], G[T]; own, oth = np.zeros((H, W), np.float32), np.zeros((H, W), np.float32); bf = buffers(s); q = jitter(14)
    for jx, jy in q: zpass(P, Z, F, need, jx, jy, *bf); share(bf[1], bf[0], GT, need, r, z, J, own, oth)
    C, ok_ = np.zeros((H, W, 3), np.float32), np.zeros((H, W), np.uint8); unmix(I, z, r, e, own / len(q), oth / len(q), J, C, ok_); rr = r; n = len(J); off = np.full((n, 6), -1, np.int64); out = []; mids = []; st = mt = 0; M = 10; K9 = np.ones((9, 9), np.uint8); Ju = J > 0
    for p in range(n):
        m = rr == p
        if not m.any(): continue
        ys, xs = np.where(m.any(1))[0], np.where(m.any(0))[0]; y0, y1, x0, x1 = max(ys[0] - M, 0), min(ys[-1] + M + 1, H), max(xs[0] - M, 0), min(xs[-1] + M + 1, W); w = (slice(y0, y1), slice(x0, x1)); mm = m[w]; fam = (Ju[p][rr[w]] & hit[w] & (cv2.dilate(mm.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0)) if Ju[p].sum() > 1 else mm; ok = fam & (ok_[w] > 0)
        if not (ok & mm).any(): ok = fam
        zz = z[w]; lo, hi = cv2.erode(np.where(fam, zz, 1e9).astype(np.float32), K9), cv2.dilate(np.where(fam, zz, -1e9).astype(np.float32), K9); mid = np.where(hi > lo, (lo + hi) * .5, 1e9).astype(np.float32); two = hi - lo > max(float(J[p, p]), .006) * 1.2; cw = C[w].reshape(-1, 3); off[p] = (st, y0, x0, y1 - y0, x1 - x0, mt); mid[~two] = 1e9
        for far in (False, True):
            g = ok & (~two | ((zz > mid) == far)) if two.any() else ok
            if not g.any(): g = ok
            if far and not two.any(): L = out[-1]
            else: g1 = g & mm; ix, _ = near(g1 if g1.any() else g); L = cv2.GaussianBlur(cw[ix].astype(np.float32).reshape(*g.shape, 3), (0, 0), 1.8); L = np.where(g[..., None], C[w], L).ravel()
            out.append(L); st += L.size
        mids.append(mid.ravel()); mt += mid.size
    s.cache[key] = (off, np.concatenate(out) if out else np.zeros(3, np.float32), np.concatenate(mids) if mids else np.zeros(1, np.float32)); return s.cache[key]
JIT = np.random.default_rng(5).permutation(64)
def jitter(n):
    """points inside a pixel, spread like the filter of the renderer"""
    i = np.arange(n) + .5; u, v = i / n, (i * .7548776662) % 1; r = .80 * np.sqrt(-np.log(1 - .86 * u)) * .62; return np.c_[r * np.cos(2 * np.pi * v), r * np.sin(2 * np.pi * v)]
def reach(sp, least):
    """every place that is touched during the exposure by something faster than least (pixels)"""
    o = sp > least
    for q in (1.5, 3, 6, 12, 24, 48):
        m = sp > max(q * .5, least)
        if m.any(): o = o | (cv2.distanceTransform((~m).astype(np.uint8), cv2.DIST_L2, 5) < q * .5 + 1.5)
    return o
def edges(s, i):
    z, _, _, _, r = centre(s, i); e = steps(z, r, regions(s)[1], 1); h = (r >= 0).astype(np.uint8); K = np.ones((3, 3), np.uint8); o = (e > 0) | (cv2.dilate(h, K) != cv2.erode(h, K)); return cv2.dilate(o.astype(np.uint8), K) > 0, o
def compose(s, i, keys, shutter=SHUTTER, calm=10, most=34):
    """picture i from one or two key pictures: keys = [(k, picture, weight)]"""
    G, J, _ = regions(s); F = faces(s); H, W = s.cam.H, s.cam.W; P, Z = verts(s, i); z, t, u, v, r = centre(s, i); hit = r >= 0
    if not hit.any(): return np.zeros((H, W, 4), np.float32)
    a, b = max(i - 1, 0), min(i + 1, s.n - 1); vel = ((verts(s, b)[0] - verts(s, a)[0]) / max(b - a, 1)).astype(np.float32); vz = ((verts(s, b)[1] - verts(s, a)[1]) / max(b - a, 1)).astype(np.float32); K = []; idx, _ = near(hit)
    for k, I, w in keys:
        Pk, Zk = verts(s, k)
        if k == i: ramp = np.ones((H, W), np.float32)
        else: at = np.zeros((H, W, 3), np.float32); attr(t, u, v, z, F, Z, np.c_[Pk, Zk].astype(np.float32), at); ck = centre(s, k); hid = hidden(r, at[..., 2], at[..., 0] - .5, at[..., 1] - .5, ck[4], ck[0], J); hid = cv2.medianBlur(hid, 3); ramp = (np.minimum(cv2.distanceTransform((hid == 0).astype(np.uint8), cv2.DIST_L2, 5) / 6, 1) ** 1.5).reshape(-1)[idx].reshape(H, W)
        K.append((Pk, Zk, *layers(s, k, I), ((ramp + .002) * w).astype(np.float32)))
    A, B = [K[0], K[0][:5] + (K[0][5] * 0,)] if len(K) == 1 else K; sp = np.zeros((H, W, 2), np.float32); attr(t, u, v, z, F, Z, vel, sp); fast = np.where(hit, np.linalg.norm(sp, axis=2) * shutter, 0).astype(np.float32); need, _ = edges(s, i)
    if shutter > 0: need = need | reach(fast, .9); quick = reach(fast, 3.0); top = float(np.percentile(fast[hit], 99.7))
    else: quick, top = np.zeros_like(need), 0
    C, N = np.zeros((H, W, 3), np.float32), np.zeros((H, W), np.float32); base = np.where(need, -1, t).astype(np.int32); shade(base, u, v, z, F, G, Z, A[0], A[1], B[0], B[1], 0., 0., A[2], A[3], A[4], B[2], B[3], B[4], A[5], B[5], C, N); n = int(np.clip(round(top * 1.1), calm, most)) if quick.any() else calm; q = jitter(calm); q = np.concatenate([q, jitter(max(n - calm, 1))])[:n]; bf = buffers(s); far = 2. + .5 * float(fast.max())
    T = pick(P, Z, F, cv2.integral(need.astype(np.uint8)), far); sets = [(need, F[T], G[T])]
    if n > calm: T = pick(P, Z, F, cv2.integral(quick.astype(np.uint8)), far); sets.append((quick, F[T], G[T]))
    for k in range(n): m, f, g = sets[k >= calm]; h_ = ((k + .5) * .6180339887 + .13) % 1 - .5; Pt, Zt = (P + vel * np.float32(h_ * shutter)), (Z + vz * np.float32(h_ * shutter)); zpass(Pt, Zt, f, m, q[k, 0], q[k, 1], *bf); shade(bf[1], bf[2], bf[3], bf[0], f, g, Zt, A[0], A[1], B[0], B[1], q[k, 0], q[k, 1], A[2], A[3], A[4], B[2], B[3], B[4], A[5], B[5], C, N)
    cnt = np.where(quick & need, n, np.where(need, calm, 1)).astype(np.float32); return np.dstack([C / cnt[..., None], np.minimum(N / cnt, 1)]).astype(np.float32)
def tidy(s, lo, hi):
    """forgets everything that was prepared for pictures outside lo..hi"""
    for k in [k for k in s.cache if not lo <= (k[1] if isinstance(k, tuple) else k) <= hi]: del s.cache[k]
def fill(s, i, a, b, A, B, shutter=SHUTTER): return compose(s, i, [(a, A, (b - i) / (b - a)), (b, B, (i - a) / (b - a))], shutter)
def key(s, i, I, shutter=SHUTTER): return compose(s, i, [(i, I, 1.0)], shutter)
