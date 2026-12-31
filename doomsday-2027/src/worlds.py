"""Planets, eclipses and storms: a small analytic ray-caster (numba, linear light). No meshes; every pixel meets one or two spheres.
Each planet = dict(c=(x,y,z), r, kind, seed, spin, crack 0..1, burst) in a camera space where the screen is y in [-1.778, 1.778], x in [-1, 1] at z = 0, looking down -z from z = 5."""
import numpy as np, numba as nb, math
_p = np.random.default_rng(5).permutation(256).astype(np.int32); PERM = np.concatenate([_p, _p]).astype(np.int32); _g = np.random.default_rng(6).normal(size=(256, 3)); GR = (_g / np.linalg.norm(_g, axis=1)[:, None]).astype(np.float32)
@nb.njit(fastmath=True, cache=True)
def ns(x, y, z):
    xi, yi, zi = math.floor(x), math.floor(y), math.floor(z); fx, fy, fz = x - xi, y - yi, z - zi; X, Y, Z = int(xi) & 255, int(yi) & 255, int(zi) & 255; u, v, w = fx * fx * fx * (fx * (fx * 6 - 15) + 10), fy * fy * fy * (fy * (fy * 6 - 15) + 10), fz * fz * fz * (fz * (fz * 6 - 15) + 10); r = 0.0
    for a in range(2):
        pa = PERM[(X + a) & 255]; wa = u if a else 1 - u
        for b in range(2):
            pb = PERM[(pa + ((Y + b) & 255)) & 511]; wb = v if b else 1 - v
            for c in range(2): g = PERM[(pb + ((Z + c) & 255)) & 511]; r += wa * wb * (w if c else 1 - w) * (GR[g, 0] * (fx - a) + GR[g, 1] * (fy - b) + GR[g, 2] * (fz - c))
    return r * 1.6
@nb.njit(fastmath=True, cache=True)
def fb(x, y, z, o, g=0.5):
    a, s, r = 1.0, 0.0, 0.0
    for _ in range(o): s += a * ns(x, y, z); r += a; x, y, z = x * 2.03 + 17.3, y * 2.03 + 5.1, z * 2.03 + 9.7; a *= g
    return s / r
@nb.njit(fastmath=True, cache=True)
def rd(x, y, z, o):
    a, s, r = 1.0, 0.0, 0.0
    for _ in range(o): n = 1 - abs(ns(x, y, z)) * 1.7; s += a * n * n; r += a; x, y, z = x * 2.07 + 9.1, y * 2.07 + 3.3, z * 2.07 + 1.7; a *= .5
    return s / r
@nb.njit(fastmath=True, cache=True)
def st(a, b, x): t = min(1.0, max(0.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
@nb.njit(fastmath=True, cache=True)
def surface(kind, x, y, z, s, t):
    """-> colour rgb, glow rgb, water 0..1, relief"""
    r = g = b = er = eg = eb = wa = 0.0; h = 0.0
    if kind == 0: # drowned world: deep sea, island chains, thick weather
        wx, wy = fb(x * 1.4 + s, y * 1.4, z * 1.4, 3), fb(x * 1.4, y * 1.4 + s, z * 1.4 + 4, 3); h = fb(x * 1.7 + wx * 1.1 + s, y * 1.7 + wy * 1.1, z * 1.7, 6); l = st(.08, .16, h); k = st(.16, .42, h); r = .008 * (1 - l) + l * (.10 + .30 * k); g = .050 * (1 - l) + l * (.14 + .22 * k); b = .075 * (1 - l) + l * (.07 + .18 * k); d = st(-.35, .08, h); g += .055 * d * (1 - l); b += .045 * d * (1 - l); wa = 1 - l
    elif kind == 1: # ember world: black crust over fire
        h = rd(x * 1.9 + s, y * 1.9, z * 1.9, 6); f = st(.70, .90, rd(x * 2.6 + s + 3, y * 2.6, z * 2.6, 5)) ; q = fb(x * 1.1, y * 1.1 + s, z * 1.1, 3); f *= st(-.35, .25, q); r, g, b = .035 + .07 * h, .028 + .045 * h, .028 + .04 * h; er, eg, eb = 3.6 * f, .72 * f * f + .10 * f, .10 * f * f
    elif kind == 2: # frozen world
        h = rd(x * 2.1 + s, y * 2.1, z * 2.1, 6); c = st(.76, .92, rd(x * 1.6, y * 1.6 + s, z * 1.6, 4)); r, g, b = .55 + .35 * h - .42 * c, .68 + .28 * h - .30 * c, .82 + .18 * h - .12 * c
    elif kind == 3: # banded giant
        w = fb(x * 2.2 + s, y * 5.5, z * 2.2, 5); q = math.sin(y * 15 + w * 3.4) * .5 + .5; q2 = math.sin(y * 34 + w * 7 + 1) * .5 + .5; r, g, b = .20 + .55 * q, .15 + .36 * q + .07 * q2, .09 + .16 * q + .08 * q2; h = w * .1
    elif kind == 4: # machine world: plates and lit seams
        a1, a2 = math.atan2(z, x) * 5.0, y * 8.0; c1, c2 = abs((a1 * 3) % 1 - .5), abs((a2 * 3) % 1 - .5); c3, c4 = abs((a1 * 14) % 1 - .5), abs((a2 * 14) % 1 - .5); e = max(st(.46, .49, c1), st(.46, .49, c2)); e2 = max(st(.43, .48, c3), st(.43, .48, c4)); n = ns(math.floor(a1 * 14) * 1.7, math.floor(a2 * 14) * 1.3, s); r = g = b = .05 + .06 * max(0.0, n) + .05 * fb(x * 5, y * 5, z * 5, 4); g += .008; er, eg, eb = .05 * e, 1.5 * e + .25 * e2 * max(0.0, n), .45 * e + .1 * e2 * max(0.0, n); h = -.2 * e
    elif kind == 5: # dune world
        u = fb(x * 1.6 + s, y * 1.6, z * 1.6, 5); d = abs(math.sin((x * 1.2 + y * 2.2) * 13 + u * 11)); h = .25 * d + u * .7; k = st(-.3, .5, u); r, g, b = .36 + .34 * k + .10 * d, .17 + .20 * k + .07 * d, .06 + .10 * k + .03 * d
    elif kind == 6: # poisoned world
        u = fb(x * 1.3 + s, y * 1.3, z * 1.3, 4); w = fb(x * 2 + u * 2.6, y * 2 + u * 2.2 + s, z * 2, 6); k = st(-.35, .45, w); r, g, b = .015 + .16 * k, .06 + .42 * k * k + .06 * k, .035 + .10 * k; h = w * .3
    else: # dead moon
        h = fb(x * 3 + s, y * 3, z * 3, 6) * .5
        for i in range(14): cx, cy, cz = ns(i * 3.1 + s, 1.3, .7) * 2, ns(.2, i * 2.7 + s, 4.4) * 2, ns(2.2, 3.1, i * 2.3 + s) * 2; L = math.sqrt(cx * cx + cy * cy + cz * cz) + 1e-5; q = x * cx / L + y * cy / L + z * cz / L; R = .10 + .16 * ((i * 37) % 10) / 10; d = math.acos(min(1.0, max(-1.0, q))) / R; h += (-.6 * math.exp(-d ** 4) + .35 * math.exp(-((d - 1) / .22) ** 2)) * R * 3
        q = .20 + .16 * h; r, g, b = q, q * .97, q * .92
    return r, g, b, er, eg, eb, wa, h
@nb.njit(fastmath=True, cache=True)
def cell(x, y, z, s):
    """distance to the nearest cell wall (3D Voronoi), and the cell's random number"""
    xi, yi, zi = math.floor(x), math.floor(y), math.floor(z); d1 = d2 = 9.0; idv = 0.0
    for a in range(-1, 2):
        for b in range(-1, 2):
            for c in range(-1, 2):
                X, Y, Z = xi + a, yi + b, zi + c; h = PERM[(PERM[(PERM[int(X + s) & 255] + (int(Y) & 255)) & 511] + (int(Z) & 255)) & 511]; px, py, pz = X + .5 + GR[h, 0] * .45, Y + .5 + GR[h, 1] * .45, Z + .5 + GR[h, 2] * .45; d = math.sqrt((px - x) ** 2 + (py - y) ** 2 + (pz - z) ** 2)
                if d < d1: d2 = d1; d1 = d; idv = h / 255.0
                elif d < d2: d2 = d
    return d2 - d1, idv
@nb.njit(parallel=True, fastmath=True, cache=True)
def render(W, H, P, S, amb, out, ss_x, ss_y):
    """P: (n, 24) planets  S: (m, 7) suns dir+rgb   out (H,W,4) premultiplied"""
    n = P.shape[0]; asp = H / W; cz = 5.0
    for j in nb.prange(H):
        for i in range(W):
            sx, sy = ((i + ss_x) / W * 2 - 1), (1 - (j + ss_y) / H * 2) * asp; dx, dy, dz = sx, sy, -cz; L = math.sqrt(dx * dx + dy * dy + dz * dz); dx /= L; dy /= L; dz /= L; best = 1e9; hit = -1
            for k in range(n):
                ox, oy, oz = -P[k, 0], -P[k, 1], cz - P[k, 2]; bq = ox * dx + oy * dy + oz * dz; cc = ox * ox + oy * oy + oz * oz - P[k, 3] ** 2; D = bq * bq - cc
                if D > 0:
                    t = -bq - math.sqrt(D)
                    if t > 0 and t < best: best = t; hit = k
            R = G = B = A = 0.0
            if hit >= 0:
                k = hit; r0 = P[k, 3]; hx, hy, hz = dx * best, dy * best, cz + dz * best; nx, ny, nz = (hx - P[k, 0]) / r0, (hy - P[k, 1]) / r0, (hz - P[k, 2]) / r0; ca, sa = math.cos(P[k, 6]), math.sin(P[k, 6]); ct, stl = math.cos(P[k, 7]), math.sin(P[k, 7]); y1, x1 = ny * ct - nx * stl, nx * ct + ny * stl; X, Y, Z = x1 * ca + nz * sa, y1, -x1 * sa + nz * ca; kd = int(P[k, 4]); s = P[k, 5]; e = .0025 / max(.35, r0)
                r, g, b, er, eg, eb, wa, h = surface(kd, X, Y, Z, s, 0.0); h1 = surface(kd, X + e, Y, Z, s, 0.0)[7]; h2 = surface(kd, X, Y + e, Z, s, 0.0)[7]; h3 = surface(kd, X, Y, Z + e, s, 0.0)[7]; bm = P[k, 8]; gx, gy, gz = (h1 - h) / e, (h2 - h) / e, (h3 - h) / e; q = gx * X + gy * Y + gz * Z; gx -= q * X; gy -= q * Y; gz -= q * Z; bx, by, bz = gx * ca - gz * sa, gy, gx * sa + gz * ca; bx, by = bx * ct - by * stl, by * ct + bx * stl
                if wa > .5: bm *= .15
                mx, my, mz = nx - bx * bm, ny - by * bm, nz - bz * bm; L = math.sqrt(mx * mx + my * my + mz * mz); mx /= L; my /= L; mz /= L
                cl = 0.0
                if P[k, 9] > 0: u = fb(X * 1.5 + s + 9, Y * 1.5, Z * 1.5, 4); cl = st(.02, .42, fb(X * 2.3 + u * 1.9, Y * 3.6 + u * 1.7, Z * 2.3 + s * 2, 7, .56)) * P[k, 9]; r, g, b = r + (.86 - r) * cl, g + (.90 - g) * cl, b + (.93 - b) * cl; er *= 1 - cl; eg *= 1 - cl; eb *= 1 - cl; mx, my, mz = mx + (nx - mx) * cl, my + (ny - my) * cl, mz + (nz - mz) * cl
                LR = LG = LB = 0.0; spR = spG = spB = 0.0; vis = max(0.0, -(nx * dx + ny * dy + nz * dz)); rim = (1 - vis) ** 3.2
                for m in range(S.shape[0]):
                    lx, ly, lz = S[m, 0], S[m, 1], S[m, 2]; nl = mx * lx + my * ly + mz * lz; ng = nx * lx + ny * ly + nz * lz; sh = 1.0
                    for o in range(n):
                        if o == k: continue
                        ax, ay, az = P[o, 0] - hx, P[o, 1] - hy, P[o, 2] - hz; tt = ax * lx + ay * ly + az * lz
                        if tt > 0: d = math.sqrt(max(0.0, ax * ax + ay * ay + az * az - tt * tt)); sh *= st(P[o, 3] * .90, P[o, 3] * 1.10, d)
                    w = max(0.0, nl) * st(-.06, .10, ng) * sh; tw = st(-.18, .30, ng); LR += S[m, 3] * w; LG += S[m, 4] * w; LB += S[m, 5] * w
                    if wa > .5 and cl < .6: hx2, hy2, hz2 = lx - dx, ly - dy, lz - dz; q = math.sqrt(hx2 * hx2 + hy2 * hy2 + hz2 * hz2); sp = max(0.0, (mx * hx2 + my * hy2 + mz * hz2) / q) ** 90 * 2.6 * w * (1 - cl); spR += S[m, 3] * sp; spG += S[m, 4] * sp; spB += S[m, 5] * sp
                    at = P[k, 10] * rim * tw * sh * 1.5; R += P[k, 11] * at * S[m, 6]; G += P[k, 12] * at * S[m, 6]; B += P[k, 13] * at * S[m, 6]
                R += r * (LR + amb) + spR + er; G += g * (LG + amb) + spG + eg; B += b * (LB + amb) + spB + eb
                cr = P[k, 14]
                if cr > 0: # cracks run outward from the wound
                    ix, iy, iz = P[k, 15], P[k, 16], P[k, 17]; dd = math.acos(min(1.0, max(-1.0, nx * ix + ny * iy + nz * iz))); wo = fb(X * 5 + s, Y * 5, Z * 5, 3) * .35; f1, _ = cell(X * 3.0 + wo, Y * 3.0 + wo, Z * 3.0, s); f2, _ = cell(X * 8.5 + wo * 2, Y * 8.5, Z * 8.5 + wo * 2, s + 3); fr = cr * 3.3; on = st(fr, fr - .55, dd + wo * .5); wd = .05 + .11 * on * cr + .16 * max(0.0, 1 - dd / (.5 + fr * .4)) * cr; c1 = st(wd, wd * .15, f1) * on; c2 = st(wd * 1.3, .0, f2) * on * .55 * st(fr, fr - 1.2, dd); wnd = st(.42 * cr + .02, .0, dd + wo * .25) * cr; f = min(1.6, c1 + c2 + wnd * .9); hot = P[k, 21] * f; R = R * (1 - min(1.0, f)) + hot * P[k, 18]; G = G * (1 - min(1.0, f)) + hot * P[k, 19]; B = B * (1 - min(1.0, f)) + hot * P[k, 20]; gl = st(fr + .15, fr - .1, dd) * st(fr - .7, fr - .05, dd) * .30 * cr; R += gl * P[k, 18]; G += gl * P[k, 19]; B += gl * P[k, 20]
                A = 1.0
            # air: glow outside the limb
            for k in range(n):
                if P[k, 10] <= 0: continue
                ox, oy, oz = P[k, 0], P[k, 1], P[k, 2] - cz; tt = ox * dx + oy * dy + oz * dz
                if tt <= 0: continue
                if hit >= 0 and best < tt - P[k, 3] and hit != k: continue
                px, py, pz = dx * tt - ox, dy * tt - oy, dz * tt - oz; d = math.sqrt(px * px + py * py + pz * pz); q = (d - P[k, 3]) / P[k, 3]
                if q > 0 and (hit < 0 or best > tt - P[k, 3] * .2):
                    for m in range(S.shape[0]): lit = st(-.35, .55, (px * S[m, 0] + py * S[m, 1] + pz * S[m, 2]) / (d + 1e-6)); a = P[k, 10] * (math.exp(-q * 26) * .62 + math.exp(-q * 7) * .10) * (lit * .97 + .03) * S[m, 6]; R += P[k, 11] * a; G += P[k, 12] * a; B += P[k, 13] * a
            out[j, i, 0] += R; out[j, i, 1] += G; out[j, i, 2] += B; out[j, i, 3] += A
def planet(c=(0, 0, 0), r=.8, kind=0, seed=1.0, spin=0.0, tilt=.35, bump=.05, cloud=0.0, air=1.0, aircol=(.35, .75, 1.0), crack=0.0, wound=(0, 0, 1), hot=(1.0, .42, .10), heat=6.0):
    w = np.array(wound, float); w /= np.linalg.norm(w); return [*c, r, kind, seed, spin, tilt, bump, cloud, air, *aircol, crack, *w, *hot, heat, 0, 0]
def sun(d, col=(1, .96, .9), e=3.0, air=1.0): d = np.array(d, float); d /= np.linalg.norm(d); return [*d, *(np.array(col) * e), air]
def shot(W, H, planets, suns, amb=.012, ss=2):
    P, S = np.array(planets, np.float64), np.array(suns, np.float64); out = np.zeros((H, W, 4), np.float64); O = [(.5, .5)] if ss == 1 else [(.25, .75), (.75, .25)] if ss == 2 else [(.375, .125), (.875, .375), (.125, .625), (.625, .875)]
    for a, b in O: render(W, H, P, S, amb, out, a, b)
    return (out / len(O)).astype(np.float32)
if __name__ == "__main__":
    import sys, os, time; sys.path.insert(0, os.path.dirname(__file__)); import exr
    R = os.path.join(os.path.dirname(__file__), "../renders/seq/t_w"); os.makedirs(R, exist_ok=True); t = time.time(); s1 = [sun((-.75, .45, .55), e=3.4), sun((.9, -.2, -.5), (.1, 1, .45), .9, .6)]
    for i, k in enumerate((0, 1, 2, 3, 4, 5, 6, 7)): exr.write(f"{R}/{i:04d}.exr", shot(360, 640, [planet((0, 0, 0), .84, k, 3.3 + k, .4, cloud=.9 if k == 0 else .35 if k == 5 else 0, air=[1, .9, .8, .7, .5, .8, 1, .0][k], aircol=[(.30, .72, 1), (1, .35, .10), (.55, .85, 1), (1, .78, .45), (.1, 1, .5), (1, .66, .36), (.35, 1, .35), (0, 0, 0)][k])], s1, ss=1)); print(k, round(time.time() - t, 1))
    exr.write(f"{R}/0008.exr", shot(360, 640, [planet((-.35, .95, -.2), 1.05, 0, 2.2, .5, cloud=.95, crack=.55, wound=(.35, -.8, .45), hot=(.12, 1, .35)), planet((.42, -1.02, .1), .98, 1, 5.1, 1.0, air=.9, aircol=(1, .35, .1), crack=.5, wound=(-.3, .85, .4), hot=(1, .5, .12))], s1, ss=1)); print("pair", round(time.time() - t, 1))
