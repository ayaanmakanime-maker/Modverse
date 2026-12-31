"""Every picture in the film. A scene is f(u, d, a, T): u seconds into the slot, d its length, a its arguments, T(img) draws the slot's metal type at the right depth. Returns linear light."""
from core import *
from core import _still
import typo, timeline as TL; from typo import metal, flat, tilt
BK = TL.TEMPO
V, SUN = worlds.planet, worlds.sun; HOT, COLD = (1.0, .42, .10), (.10, 1.0, .30)
K1 = [SUN((-.75, .45, .55), e=3.3), SUN((.9, -.25, -.45), (.10, 1, .45), .9, .6)]; K2 = [SUN((.8, .35, .45), (1, .90, .78), 3.4), SUN((-.9, -.1, -.5), (.10, 1, .45), .8, .6)]
AIR = [(.30, .72, 1), (1, .35, .10), (.55, .85, 1), (1, .78, .45), (.10, 1, .50), (1, .66, .36), (.35, 1, .35), (0, 0, 0)]; BG = ["emerald", "ember", "cold", "gold", "void", "gold", "emerald", "cold"]; CL = [.9, 0, 0, 0, 0, .3, 0, 0]
def glowdisc(img, cx, cy, r, col, k): # soft additive disc
    x, y = grid(W // 4, H // 4); d = np.hypot(x - cx * S / 4, y - cy * S / 4) / (r * S / 4); img += full((np.exp(-d * d) * k)[..., None] * np.float32(col)); return img
def flare(img, cx, cy, k, col=(.75, 1, .85), w=620, h=5):
    x, y = grid(W // 2, H // 2); X, Y = (x - cx * S / 2) / (w * S / 2), (y - cy * S / 2) / (h * S / 2); f = np.exp(-np.abs(X) * 2.2 - Y * Y) * k; g = np.exp(-(X * X * 60 + ((y - cy * S / 2) / (90 * S / 2)) ** 2)) * k * .5; img += full((f + g)[..., None] * np.float32(col)); return img
def lens_world(img, r, k=1.0, cx=540, cy=960):
    """the coming world, tiny, inside the clock's lens"""
    n = int(max(8, r * 2 * S)); s = _still.get_or(("mini", n), lambda: cv2.resize(worlds.shot(192, 192 * 16 // 9 // 2 * 2, [V((0, 0, 0), .80, 0, 2.2, .5, cloud=.7, air=1.2, aircol=(.3, 1, .6))], K1, .03, 2), (n, n * 16 // 9), interpolation=cv2.INTER_AREA)); return put(img, s * k, cx, cy)
def dial(u, d, a, T):
    m = a.get("mat"); z = lerp(a.get("z0", 1.0), a.get("z1", 1.03), u / d) * .95; rot = lerp(a.get("r0", 0), a.get("r1", 0), u / d); L = seq("clock_front" + (f"_{m}" if m else ""), a.get("f0", 0) + u * 30 * BK * a.get("sp", 1)); bg = a.get("bg") or {None: "emerald", "gold": "gold", "lava": "ember", "ice": "cold", "marble": "void"}[m]; img = space(bg, a.get("seed", 0), 40 * u, -30 * u, 1.05 + (z - .95) * .4, rot * .3, a.get("gain", 1.0)); col = {None: LEM, "gold": (1, .62, .25), "lava": (1, .22, .03), "ice": (.3, .7, 1), "marble": (.8, .75, .6)}[m]; glowdisc(img, 540, 960, 720 * z, col, a.get("halo", .045)); 
    if a.get("back"): T(img)
    over(img, fit(L, z, rot, a.get("dx", 0), a.get("dy", 0))); lens_world(img, 27 * z, 1.4, 540 + a.get("dx", 0), 960 + a.get("dy", 0))
    if a.get("rays"): img = rays(img, 540, 960, a["rays"], .7)
    dust(img, u + 3, 90, 2, col, .8); 
    if not a.get("back"): T(img)
    return img
_pull = json.load(open(f"{ROOT}/data/pull.json")) if os.path.exists(f"{ROOT}/data/pull.json") else None
def plate():
    p = f"{ROOT}/renders/cache/plate_{W}_{os.environ.get('TYPE', '1')}.npy"; q = p.replace(f"plate_{W}", "plate_1080")
    if os.path.exists(p): return np.load(p).astype(np.float32)
    if os.path.exists(q): return cv2.resize(np.load(q).astype(np.float32), (W, H), interpolation=cv2.INTER_AREA)
    return np.dstack([space("emerald", 0), np.ones((H, W))]).astype(np.float32)[..., :3] + planet_layer([V((0, -.31, 0), .83, 0, 2.2, .5, cloud=.6)], K1)[..., :3]
def pullout(u, d, a, T):
    """starts inside the film's last frame: the finished world turns out to be a reflection in the lens of the clock"""
    global _pull; _pull = _pull or json.load(open(f"{ROOT}/data/pull.json")); D = _pull["d"]; n = len(D) - 1; f = clamp(u / a.get("len", d)) * n; q = lambda f: (.150 * (5.65 / .150) ** eio(f / n)); dn = q(f); i = min(n, int(round(f))); L = seq("clock_pull", i); z = D[i] / dn; v = abs(math.log(q(min(n, f + .5)) / q(max(0, f - .5)))); bg = space("emerald", 0, 0, 0, 1.35 - .35 * f / n); img = over(bg, fit(L, z)); r = _pull["lens"] / (.36 * dn) * 960; P = _still.get_or(("plate",), plate); s = .150 / dn; x, y = grid(W, H); m = smn(r + 1.5, r - 1.5, np.hypot(x - W / 2, y - H / 2) / S)[..., None]; rp = max(r, 27 * .95) / r if f > n - 1 else 1; pl = cv2.warpAffine(P, cv2.getRotationMatrix2D((W / 2, H / 2), 0, max(.02, s * rp)), (W, H), flags=cv2.INTER_AREA if s < .5 else cv2.INTER_LINEAR); img = img * (1 - m) + (pl * lerp(1.0, 1.25, f / n) + np.minimum(fit(L, z)[..., :3], .8) * sm(0, .35, f / n)) * m; img = zoomblur(img, min(.42, v * .60)); dust(img, u, 90, 2, (.6, 1, .75), sm(.5, 1, f / n)); T(img); return img
def one(u, d, a, T):
    k = a.get("kind", 0); t = u / d; r = lerp(a.get("r0", .912), a.get("r1", .94), t); cx, cy = lerp(a.get("x0", 0), a.get("x1", 0), t), lerp(a.get("y0", 0), a.get("y1", 0), t); cr = lerp(a.get("c0", 0), a.get("c1", 0), t); P = [V((cx, cy, 0), r, k, a.get("seed", 3.3 + k), a.get("spin", .4) + a.get("w", .25) * u, cloud=a.get("cloud", CL[k]), air=[1, .9, .8, .7, .5, .8, 1, 0][k], aircol=AIR[k], crack=cr, wound=a.get("wound", (.2, .1, 1)), hot=a.get("hot", COLD), heat=a.get("heat", 5))]
    if a.get("moon"): q = u * .9 + 1.2; P.append(V((1.25 * math.cos(q), .22 * math.sin(q) + cy + .1, 1.0 * math.sin(q)), .13, 7, 4, q, air=0))
    img = space(a.get("bg", BG[k]), a.get("sd", 1), 50 * u, 20 * u, 1.05 + .06 * t); 
    if a.get("back"): T(img)
    over(img, planet_layer(P, a.get("suns", K1 if k % 2 == 0 else K2), .010, a.get("q", .67)))
    if cr > 0: img = rays(img, 540 + cx * 540, 960 - cy * 540, .28 * cr, .9)
    dust(img, u + k, 70, 4 + k, np.float32(AIR[k]) * .6 + .4, .7)
    if not a.get("back"): T(img)
    return img
def bolt(buf, p, q, seed, w=1.6, col=(.55, 1, .75), k=1.0, dep=0):
    r = np.random.default_rng(seed); P = np.array([p, q], float); amp = np.hypot(*(np.subtract(q, p))) * .20
    for _ in range(7): m = (P[1:] + P[:-1]) / 2 + r.normal(0, 1, (len(P) - 1, 2)) * amp * [1, .6]; Q = np.empty((len(P) + len(m), 2)); Q[::2] = P; Q[1::2] = m; P = Q; amp *= .54
    s = buf.shape[1] / 1080; cv2.polylines(buf, [np.round(P * s * 16).astype(np.int32)], False, tuple(float(c * k) for c in col), max(1, int(round(w * s))), cv2.LINE_AA, 4)
    if dep < 2:
        for _ in range(3 - dep): i = int(r.integers(12, len(P) - 20)); e = P[i] + (np.array(q) - p) * r.uniform(.12, .32) + r.normal(0, 90, 2); bolt(buf, P[i], e, seed * 7 + i, w * .55, col, k * .55, dep + 1)
def lightning(img, pts, n, seed, k=1.0, col=(.55, 1, .75), every=5):
    b = np.zeros((H // 2, W // 2, 3), np.float32); s = n // every; f = (1 - (n % every) / every) ** 1.3
    for i, (p, q) in enumerate(pts):
        if (s * 7 + i * 3 + seed) % 5 < 3: bolt(b, p, q, seed * 1000 + s * 17 + i, 2.6, col, 5 * k * f)
    img += full(b + blur(b, 7 * S) * 1.6 + blur(b, 28 * S) * 1.5); return img
def shock(img, cx, cy, r, k, w=26, col=(.9, 1, .85), sq=1.0):
    x, y = grid(W // 2, H // 2); q = np.hypot(x - cx * S / 2, (y - cy * S / 2) / sq) / (S / 2); n = 1 + .8 * cv2.resize(tex_noise(270, 480, 8.0, 5, 17), (W // 2, H // 2)); e = (np.exp(-((q - r) / w) ** 2) * 1.4 + np.exp(-np.clip(r - q, 0, None) / (w * 5)) * (q < r) * .30) * n * k; img += full(e[..., None] * np.float32(col)); return img
@functools.lru_cache(4)
def _rocks(seed, n): r = np.random.default_rng(seed); return r.uniform(-1, 1, (n, 3)), r.normal(size=(n, 3)), r.uniform(.2, 1, n) ** 2.2, r.uniform(0, 6.28, n)
def rocks(img, u, seed=1, n=70, cx=540, cy=960, spread=900, out=0.0, size=26, light=(-.6, -.7), col=(.10, .095, .09), rim=(.10, 1, .35), sp=1.0):
    """tumbling debris, drawn as small shaded polygons, nearest last"""
    p, v, q, ph = _rocks(seed, n); L = np.zeros((H, W, 4), np.float32); z = 1.25 - .85 * q; X = cx + (p[:, 0] * spread + v[:, 0] * 60 * u * sp) / z + v[:, 0] * out / z; Y = cy + (p[:, 1] * spread * 1.6 + v[:, 1] * 60 * u * sp) / z + v[:, 1] * out / z; R = size * (.25 + q * 1.3) / z
    for i in np.argsort(-z):
        if not (-90 < X[i] < 1170 and -90 < Y[i] < 2010): continue
        r = np.random.default_rng(seed * 100 + i); m = 7; an = np.sort(r.uniform(0, 6.28, m)) ; rr = r.uniform(.55, 1.1, m); rot = ph[i] + u * v[i, 2] * 1.6 * sp; pts = np.stack([np.cos(an + rot) * rr, np.sin(an + rot) * rr * (.65 + .35 * math.cos(rot * .7))], 1) * R[i]; c = np.array([X[i], Y[i]])
        for k in range(m): t = np.array([c, c + pts[k], c + pts[(k + 1) % m]]); nm = (pts[k] + pts[(k + 1) % m]); nm = nm / (np.hypot(*nm) + 1e-6); l = max(0, nm @ np.array(light)); g = max(0, -(nm @ np.array(light))); f = np.float32(col) * (.35 + 5.5 * l) + np.float32(rim) * (.9 * g ** 2); cv2.fillConvexPoly(L, np.round(t * S * 16).astype(np.int32), (float(f[0]), float(f[1]), float(f[2]), 1.0), cv2.LINE_AA, 4)
    return over(img, L)
def heat(img, cx, cy, k, u): # air between the worlds shivers
    x, y = grid(W, H); n = cv2.resize(tex_noise(270, 480, 7.0, 4, 23), (W, H)); yy = (y / S - cy) / 420; a = np.exp(-yy * yy) * k * 26 * S; M = np.float32([[1, 0, 0], [0, 1, (u * 260 * S) % H]]); n = cv2.warpAffine(n, M, (W, H), borderMode=cv2.BORDER_WRAP); return cv2.remap(img, x + n * a, y + np.roll(n, 91, 1) * a, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
def limb(c, r, ang, tz=.22):
    """screen point on a planet's near edge, in direction ang"""
    n = np.array([math.cos(ang), math.sin(ang), tz]); p = np.array(c) + r * n / np.linalg.norm(n); s = 5 / (5 - p[2]); return 540 + 540 * p[0] * s, 960 - 540 * p[1] * s
def pair(u, d, a, T):
    """two worlds, one point of contact. q: 0 far apart, 1 touching, beyond 1 the impact"""
    t = u / d; q = lerp(a.get("q0", 0), a.get("q1", 1), eio(t) if a.get("ease") else t); z = lerp(a.get("z0", 1), a.get("z1", 1.04), t); g = max(0, 1 - q); n = int(u * 60); im = max(0, q - 1); ya, yb = .96 + 1.05 * g ** 1.15 - im * .10, -1.10 - 1.05 * g ** 1.15 + im * .10; ox = .22 * g; cr = sm(.42, 1.0, q) * .32 + min(.36, im * .62); ca = V(((-.30 - ox) * z, ya * z, 0), 1.04 * z, 0, 2.2, .5 + u * .10, cloud=.95 * (1 - .5 * im), crack=cr, wound=(.26, -.92, .30), hot=COLD, heat=1.3 + im * .9); cb = V(((.30 + ox) * z, yb * z, .05), 1.02 * z, 1, 5.1, 1.0 - u * .12, air=.9, aircol=AIR[1], crack=cr, wound=(-.28, .92, .28), hot=HOT, heat=1.4 + im * 1.0); img = space(a.get("bg", "void"), 2, 20 * u, 30 * u, 1.08); T(img) if a.get("back") else None; cy = 960 + .07 * 540 * z; e = sm(.75, 1.0, q); glowdisc(img, 540, cy, 430, (1, .50, .20), .26 * e + .22 * min(im, .5)); glowdisc(img, 500, cy - 60, 420, LEM, .05 * e)
    over(img, planet_layer([ca, cb], [SUN((-.55, .25, .80), e=2.7), SUN((.9, .1, -.35), (.10, 1, .45), .8, .6)], .008, a.get("qr", .67)))
    if q > .30: # arcs jump from surface to surface, closer together as the gap shrinks
        k = sm(.26, .80, q); A_, B_ = ((-.30 - ox) * z, ya * z, 0), ((.30 + ox) * z, yb * z, .05); w = math.atan2(B_[1] - A_[1], B_[0] - A_[0]); j = np.random.default_rng((n + a.get("n0", 0)) // 5 + 50); th = [(-.42 + .21 * i) + j.uniform(-.07, .07) for i in range(5)]; lightning(img, [(limb(A_, 1.04 * z, w + h * .9), limb(B_, 1.02 * z, w + math.pi - h)) for h in th], n + a.get("n0", 0), a.get("ls", 3), .60 * k * (1 - .6 * min(1, im)), (.6, 1, .8))
    if im > 0: glowdisc(img, 540, cy, 200 + 160 * im, (1, .74, .42), 3.2 * math.exp(-im * 5.0)); shock(img, 540, cy, 1150 * eout(im / .9, 2), 1.0 * math.exp(-im * 2.2), 30, (1, .85, .6), .34); shock(img, 540, cy, 900 * eout(im / .9, 2), .8 * math.exp(-im * 1.5), 26, (.3, 1, .55)); 
    rocks(img, u + a.get("n0", 0) / 60, 5, 60 if im <= 0 else 120, 540, cy, 620, out=(1 - math.exp(-im * 2.6)) * 520, size=20 + 16 * (im > 0), col=(.045, .04, .036), rim=(1, .45, .12) if im > 0 else (.08, .7, .26)); img = heat(img, 540, cy, sm(.3, .9, q), u) if q < 1.05 else img; img = rays(img, 540, cy, .10 * e + .06 * (im > 0), 1.3); T(img) if not a.get("back") else None; return img
def city(u, d, a, T):
    f = a.get("f0", 0) + u * 30 * BK * a.get("sp", 1); t = u / d; k = a.get("kind", 1); r = lerp(a.get("r0", 1.5), a.get("r1", 1.6), t); img = space(BG[k] if k == 1 else "emerald", 1, 0, 40 * t, 1.1, 0, 1.3, .6); y0 = a.get("y0", 1.0); c = a.get("crack", 0); P = V((a.get("x", .12), y0 + .06 * t, -.6), r, k, 5.1, 1.0 + .10 * u, air=1.0, aircol=AIR[k], cloud=CL[k], crack=c, wound=(-.1, -.8, .55), hot=HOT if k == 1 else COLD, heat=2.6 if k == 1 else 1.5); over(img, planet_layer([P], [SUN((-.55, -.35, .75), (1, .92, .85), 2.4 if k == 1 else 1.15), SUN((.8, .5, -.2), (.1, 1, .45), .9)], .012, .5)); x, y = grid(W, H); hz = np.exp(-np.clip(1330 - y / S, 0, None) / 260)[..., None]; img = img * (1 - .80 * hz) + hz * (np.float32([.030, .016, .006]) if k == 1 else np.float32([.006, .042, .026])) * (1.0 + 1.2 * c)
    T(img, "back"); z = lerp(a.get("z0", 1.0), a.get("z1", 1.05), t); over(img, fit(seq("city", f), z, a.get("rot", 0), 0, a.get("dy", 0))); img = rays(img, 540, 620, a.get("rays", .16), .9); T(img, "front"); rocks(img, u + f / 30, 11, 46, 540, 900, 760, size=26, col=(.05, .045, .04), rim=(.9, .42, .14) if k == 1 else (.08, 1, .35), sp=2.4) if f > 10 else None; dust(img, u + 2, 130, 8, (1, .70, .42) if k == 1 else (.6, 1, .75), 1.0, 2, -.9 if f > 9 else .1); return img
def shot(u, d, a, T):
    """any rendered sequence in front of space"""
    t = u / d; f = a.get("f0", 0) + u * 30 * BK * a.get("sp", 1); L = seq(a["name"], f); L = L[:, ::-1] if a.get("flip") else L; img = space(a.get("bg", "emerald"), a.get("seed", 0), 60 * t, 20 * t, 1.08, 0, a.get("gain", 1.0), a.get("stars", 1.0)); 
    if a.get("disc"): c, k = a["disc"]; glowdisc(img, 540, 960, 760, c, k)
    if a.get("world") is not None: k = a["world"]; over(img, planet_layer([V((a.get("wx", .5), a.get("wy", .75), -1.2), a.get("wr", 1.25), k, 3.3 + k, .4 + u * .1, cloud=CL[k], air=.9, aircol=AIR[k])], K2, .01))
    if a.get("back"): T(img)
    over(img, fit(L, lerp(a.get("z0", 1.0), a.get("z1", 1.04), t), lerp(a.get("r0", 0), a.get("r1", 0), t), a.get("dx", 0), a.get("dy", 0)) * lerp(a.get("ex0", a.get("ex", 1.0)), a.get("ex", 1.0), t) if a.get("ex", 1) != 1 else fit(L, lerp(a.get("z0", 1.0), a.get("z1", 1.04), t), lerp(a.get("r0", 0), a.get("r1", 0), t), a.get("dx", 0), a.get("dy", 0)))
    if a.get("rays"): img = rays(img, 540, 960, a["rays"], a.get("rt", 1.0))
    dust(img, u + 5, 80, 6, a.get("dc", (.6, 1, .75)), .8, a.get("ds", 1.0), 0, 0, 1, a.get("burst") and (540, 960, max(0, u - a["burst"]), 900) if a.get("burst") and u > a["burst"] else None)
    if not a.get("back"): T(img)
    return img
@nb.njit(parallel=True, fastmath=True, cache=True)
def _corona(w, h, cx, cy, R, t, k):
    o = np.zeros((h, w, 3), np.float32)
    for j in nb.prange(h):
        for i in range(w):
            x, y = i - cx, j - cy; r = math.sqrt(x * x + y * y) / R; a = math.atan2(y, x)
            if r < .985: rim = math.exp(-(1 - r) * 26) * .22; o[j, i, 0] = rim * .9; o[j, i, 1] = rim * .8; o[j, i, 2] = rim * .5; continue
            q = r - 1; ca, sa = math.cos(a), math.sin(a); s = worlds.fb(ca * 2.4 + 3, sa * 2.4 + t * .25, q * .5, 4); s2 = worlds.fb(ca * 9 + 3, sa * 9, q * .9 - t * .5, 4); st = max(0.0, .55 + s * 1.3 + s2 * .55); L = math.exp(-q * 3.0) * st * st * 1.25 + math.exp(-q * 13) * 1.7; pr = worlds.rd(ca * 5 + 1, sa * 5, q * 5 - t, 4); L2 = math.exp(-q * 22) * worlds.st(.72, .95, pr) * 5; g = math.exp(-q * 5); f = min(1.0, max(0.0, (r - .985) / .012)); o[j, i, 0] = f * k * (L * (.18 + .95 * g) + L2 * 1.0); o[j, i, 1] = f * k * (L * (.62 + .22 * g) + L2 * .45); o[j, i, 2] = f * k * (L * (.36 + .10 * g) + L2 * .12)
    return o
def eclipse(u, d, a, T):
    t = u / d; r = lerp(a.get("r0", 470), a.get("r1", 500), t); cy = a.get("cy", 960); img = space("void", 1, 20 * u, 0, 1.1, 0, .8); q = 2; o = full(_corona(W // q, H // q, 540 * S / q, cy * S / q, r * S / q, 3 + u * a.get("w", 1.0), a.get("k", 1.5))); x, y = grid(W, H); m = smn(r + 1, r - 1, np.hypot(x - 540 * S, y - cy * S) / S)[..., None]; img = img * (1 - m) + o
    if a.get("ring", 1): b = a.get("ba", -.9) + u * .12; px, py = 540 + r * math.cos(b), cy + r * math.sin(b); k = a.get("ring", 1) * (.8 + .2 * math.sin(u * 9)); glowdisc(img, px, py, 44, (1, .95, .8), 8 * k); glowdisc(img, px, py, 120, (1, .8, .5), .35 * k); flare(img, px, py, 1.7 * k, (1, .9, .7), 460, 3); img = rays(img, px, py, .05 * k, 1.6)
    T(img); return img
@nb.njit(parallel=True, fastmath=True, cache=True)
def _iris(w, h, cx, cy, R, pup, t):
    o = np.zeros((h, w, 3), np.float32)
    for j in nb.prange(h):
        for i in range(w):
            x, y = i - cx, j - cy; r = math.sqrt(x * x + y * y) / R; a = math.atan2(y, x); ca, sa = math.cos(a), math.sin(a); q = (r - pup) / (1 - pup); n = worlds.fb(ca * 2.2, sa * 2.2, r * 2.5, 4); f = worlds.rd(ca * 13 + n * 1.2, sa * 13 + n, q * 1.1, 4); f2 = worlds.rd(ca * 30, sa * 30 + n, q * 2.0, 3); c = worlds.st(.30, .02, q + n * .16)
            if r <= pup: v = 0.0; R_ = G_ = B_ = .003
            else: v = (.10 + .95 * f * f + .40 * f2 * f2) * worlds.st(0.0, .06, q) * worlds.st(1.04, .80, r); R_ = v * (.05 + .95 * c); G_ = v * (.52 + .02 * c); B_ = v * (.26 - .12 * c)
            s = worlds.st(.95, 1.10, r); vn = worlds.st(.80, .96, worlds.rd(x / R * 3.2 + 4, y / R * 3.2, 2.0, 5)); sh = .30 * worlds.st(2.0, 1.0, r); R_ = R_ * (1 - s) + s * sh * (.62 + .10 * vn); G_ = G_ * (1 - s) + s * sh * (.60 - .32 * vn); B_ = B_ * (1 - s) + s * sh * (.56 - .30 * vn); lid = worlds.st(-1.12, -.62, y / R + .34 * (x / R) ** 2 * -1.0 + .10) * worlds.st(1.42, .92, y / R + .30 * (x / R) ** 2); lg = .62 + .5 * worlds.st(.8, -.8, (x + y) / R); o[j, i, 0] = R_ * lid * lg; o[j, i, 1] = G_ * lid * lg; o[j, i, 2] = B_ * lid * lg
    return o
def iris(u, d, a, T):
    t = u / d; r = lerp(a.get("r0", 500), a.get("r1", 520), t); p = a.get("p0", .40) - .07 * expo(t, 5); q = 2; img = full(_iris(W // q, H // q, 540 * S / q, 960 * S / q, r * S / q, p, u)) * 2.0; k = r * p * .60; put(img, _still.get_or(("ir",), lambda: worlds.shot(256, 456, [V((0, 0, 0), .84, 1, 4.3, .4, air=.9, aircol=AIR[1])], K1, .02, 2)), 540, 960, k * 2 * S / 256, add=False); x, y = grid(W, H); w = np.exp(-(((x / S - 540 + .30 * r) / 70) ** 2 + ((y / S - 960 + .42 * r) / 105) ** 2) ** 3); img += (w * 1.6)[..., None]; T(img); return img
CARDS = [("one", dict(kind=0), "comic"), ("dial", dict(), "cel"), ("one", dict(kind=5), "engrave"), ("iris", dict(), None), ("dial", dict(mat="gold"), None), ("one", dict(kind=6), "comic"), ("eclipse", dict(), "poster"), ("one", dict(kind=1), None), ("dial", dict(mat="lava"), "comic"), ("one", dict(kind=2), "cel"), ("one", dict(kind=4), "holo")]
@functools.lru_cache(12)
def card(i):
    """a framed picture of one universe (0.5 x frame), made once and kept on disk"""
    p = f"{ROOT}/renders/cache/card_{i}_{W}.npy"
    if os.path.exists(p): return np.load(p).astype(np.float32)
    import looks
    s, a, lk = CARDS[i]; im = looks.apply(lk, show(globals()[s](.1, 1.0, dict(a), lambda x: x)), 3); h = int(H * .74); y0 = (H - h) // 2; im = im[y0:y0 + h]; im = cv2.resize(im, (W // 2, int(h * .5)), interpolation=cv2.INTER_AREA); im = srgb2lin(im) * 1.15; b = int(13 * S); ph, pw = im.shape[:2]; o = np.zeros((ph + 2 * b, pw + 2 * b, 4), np.float32); o[..., :3] = np.float32([.80, .82, .74]); o[..., 3] = 1; o[b - 2:b + ph + 2, b - 2:b + pw + 2, :3] = .002; o[b:b + ph, b:b + pw, :3] = im; os.makedirs(os.path.dirname(p), exist_ok=True); np.save(p, o.astype(np.float16)); return o
def panels(u, d, a, T):
    """every universe is a printed page hanging in the dark; the camera flies through them"""
    r = np.random.default_rng(a.get("seed", 1)); N = 11; t = u / d; img = space("void", 1, 40 * u, 0, 1.15, 6 * t, .9); sg = a.get("dir", 1); cam = lerp(a.get("c0", 0), a.get("c1", 1500), eio(t) * .35 + t * .65); L = []
    for i in range(N): x = [(-330, 330)[i % 2], 0][i % 5 == 4] + r.uniform(-90, 90); y = r.uniform(-560, 560); L.append((520 * i + 60 - cam, i, x, y, sg * r.uniform(12, 34) * (1 if x < 0 else -1), r.uniform(-10, 10), r.uniform(-6, 6)))
    L = [q for q in L if q[0] > -1150]; L.sort(reverse=True); done = False
    for z, i, x, y, ry, rx, rz in L:
        if z < 500 and not done and a.get("back"): T(img); done = True
        if z > 4300: continue
        s = tilt(card(i), 540 + x * 1500 / (1500 + z + 1e-3), 960 + y * 1500 / (1500 + z), 1.0, rx + 3 * math.sin(u * 2 + i), ry * (1 - .35 * t), rz + 4 * t * sg, 1500, z); f = math.exp(-max(0, z) / 1900) * sm(-1150, -500, z); s[..., :3] *= (f if z > 0 else 1) * a.get('dim', .62); over(img, s, 1 if z > -500 else f)
    dust(img, u, 150, 9, (.7, 1, .8), 1.0, 1, 0, 1.2)
    if not done: T(img)
    return img
def black(u, d, a, T): img = np.zeros((H, W, 3), np.float32); T(img); return img
def zero(u, d, a, T):
    L = seq("counter_zero", a.get("f0", 0) + u * 30 * BK * a.get("sp", 1)); img = over(np.zeros((H, W, 3), np.float32), fit(L, a.get("z", 1.0))) * sm(0, .10, u) * a.get("ex", .8); c = a.get("collapse", d - .10); 
    if u > c: q = clamp((u - c) / (d - c)); M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, max(.004, (1 - q) ** 3)); img = zoomblur(cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_AREA), .5 * q)
    T(img); return img
_wm = json.load(open(f"{ROOT}/data/world_motion.json"))
def _proj(f):
    f = clamp(f, 0, len(_wm["cam"]) - 1); i = int(f); j = min(i + 1, len(_wm["cam"]) - 1); g = lambda k: np.array(_wm[k][i]) * (1 - f + i) + np.array(_wm[k][j]) * (f - i); c, l, up = g("cam"), g("look"), g("up"); z = c - l; z /= np.linalg.norm(z); x = np.cross(up, z); x /= np.linalg.norm(x); y = np.cross(z, x); p = -c; D = np.linalg.norm(c); k = 960 / (18 / _wm["lens"]); w = -(p @ z); r = k / math.sqrt(max(.05, D * D - 1)); return 540 + p @ x / w * k, 960 - p @ y / w * k, r, x
@nb.njit(parallel=True, fastmath=True, cache=True)
def _plasma(L, cx, cy, r, u, k, th):
    """re-lights the burning core: the renderer gives a clipped white ball, this gives it cells, currents and a rim (only where the core itself is visible)"""
    h, w = L.shape[:2]; y0, y1, x0, x1 = max(0, int(cy - r)), min(h, int(cy + r) + 1), max(0, int(cx - r)), min(w, int(cx + r) + 1)
    for j in nb.prange(y0, y1):
        for i in range(x0, x1):
            X, Y = (i - cx) / r, (cy - j) / r; q = X * X + Y * Y
            if q >= 1: continue
            Z = math.sqrt(1 - q); R_, G_, B_ = L[j, i, 0], L[j, i, 1], L[j, i, 2]; v = max(R_, G_, B_); m = max(worlds.st(th, th * 2.5, v), worlds.st(5, 11, G_ / (R_ + 1e-3)) * worlds.st(.01, .05, v)) * worlds.st(1.0, .985, q)
            if m <= 0: continue
            c, s = math.cos(u * .8), math.sin(u * .8); x, z = X * c + Z * s, -X * s + Z * c; a = worlds.fb(x * 2.1, Y * 2.1 + u * .5, z * 2.1, 3); f = worlds.rd(x * 3.1 + a * 1.5, Y * 3.1 + a * 1.2 - u * .4, z * 3.1, 5); g = worlds.fb(x * 9, Y * 9, z * 9 + u, 3); e = worlds.st(.30, .95, f + g * .16); t = (.34 + .92 * e * e) * (.70 + .30 * Z) + .60 * (1 - Z) ** 3; t *= k; hi = worlds.st(.80, 1.55, t)
            o = 1 - m; L[j, i, 0] = R_ * o + m * (.02 + .10 * t + 1.10 * hi) * t; L[j, i, 1] = G_ * o + m * (.10 + 1.25 * t + .55 * hi) * t; L[j, i, 2] = B_ * o + m * (.03 + .34 * t + .85 * hi) * t
def hero(u, d, a, T):
    u, d = u * 7.2 / d, 7.2; f = u * 30; cx, cy, r, xa = _proj(f); an = math.degrees(math.atan2(xa[2], xa[0])); img = space("emerald", 0, -an * 5, 30 * u / d, 1.0 + .10 * (1 - u / d), 0, .60); air = sm(4.0, 5.6, u); x, y = grid(W, H); dx, dy = x / S - cx, y / S - cy; q = np.hypot(dx, dy) / r; lit = .35 + .65 * smn(-.75, .75, (-dx * .62 - dy * .78) / (r * np.maximum(q, 1e-3))); glowdisc(img, cx, cy, r * 1.5, LEM, .045 * sm(0, 2, u))
    if air > 0: h = (np.exp(-np.clip(q - .985, 0, None) * 9) * .55 + np.exp(-np.clip(q - .985, 0, None) * 32) * 1.3) * lit * air; img += h[..., None] * np.float32([.16, .86, .62]) * .85
    T(img, "back"); L = fit(seq("world" if f <= 149 else "world_hold", f)); m = L[..., :3].max(2); hot = sm(4.6, 2.9, u); r0 = .74 * float(np.interp(u, [0, .5, 1.0, 1.9, 2.6], [.010, .016, .07, .55, 1.0])) * r
    if .95 < u < 3.6: _plasma(L, cx * S, cy * S, r0 * S * 1.012, u, float(np.interp(u, [.95, 1.5, 2.4, 3.2], [2.6, 1.9, 1.30, 1.0])), .22 if u < 2.35 else .22 + 3 * (u - 2.35))
    L[..., :3] /= (1 + hot * .8 * np.maximum(m - 1.2, 0) * (m < 40))[..., None]; g_ = L[..., 1]; L[..., :3] *= (1 - .42 * smn(.35, 1.6, g_) * smn(3, 9, g_ / (L[..., 0] + .02)))[..., None]; over(img, L)
    if air > 0: h = np.exp(-np.abs(np.clip(1 - q, 0, None)) * 17) * smn(1.028, 1.008, q) * lit * air * .62; img += h[..., None] * np.float32([.22, .92, .70])
    k = sm(2.3, 2.55, u) * sm(3.62, 3.4, u) if os.environ.get("TYPE", "1") != "0" else 0
    if k > 0: img *= (1 - .58 * k * np.exp(-((x / S - 540) / 560) ** 4 - ((y / S - 345) / 200) ** 4))[..., None]   # shade behind the second line, where bright land passes
    k = sm(4.8, 5.5, u) if os.environ.get("TYPE", "1") != "0" else 0
    if k > 0: img *= (1 - .52 * k * np.exp(-((x / S - 540) / 520) ** 4 - ((y / S - 1325) / 235) ** 4) * smn(1.0, .93, q))[..., None]   # a little shade on the planet where the last words stand
    k = sm(2.6, .1, u); 
    if k > 0: glowdisc(img, cx, cy, 60 + 60 * u, (.8, 1, .85), 2.6 * k); glowdisc(img, cx, cy, 260 + 90 * u, LEM, .20 * k); flare(img, cx, cy, 2.4 * k, (.7, 1, .85), 700, 5)
    img = rays(img, cx, cy, .30 * sm(1.6, .2, u) + .05 * sm(5.6, 4.2, u), 1.1); dust(img, u + 1, 150, 12, (.65, 1, .78), 1.0 - .4 * u / d, 1, 0, -.12)
    if u < 1.12 and a.get("burst", 1): B = seq("2026_burst", 28.4 + u * 30); o = 1 - sm(.80, 1.12, u); L = fit(B, 1 + .5 * max(0, u - .3) ** 2); img = over(img, L * o if o < 1 else L)
    T(img, "front"); return img
def strips(u, d, a, T):
    """three realities side by side, squeezed into one line"""
    import looks
    t = u / d; A = show(dial(u, d, dict(z0=1.0, z1=1.08, f0=a.get("f0", 0)), lambda x, *k: x)); B = looks.apply("comic", A, 0); C = looks.apply("cel", show(dial(u, d, dict(z0=1.0, z1=1.08, mat="gold"), lambda x, *k: x)), 0); e = ein(sm(.35, 1, t), 2.2); o = np.zeros((H, W, 3), np.float32); w0 = W / 3; x, y = grid(W, H); sl = (y - H / 2) * .10
    for i, P in enumerate((B, A, C)): c = W / 2 + (i - 1) * w0 * (1 - e); hw = w0 / 2 * (1 - .985 * e) - 4 * S; m = smn(hw + 1, hw - 1, np.abs(x - c - sl * (1 - e))); dy = (i - 1) * 90 * S * (1 - eout(min(1, t * 3))); mx = (x - c - sl * (1 - e)) / max(.02, 1 - .97 * e) + (W / 2 + (i - 1) * w0 * .0) ; p = cv2.remap(P, mx.astype(np.float32), (y + dy).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); o = o * (1 - m[..., None]) + p * m[..., None]; o += np.exp(-((np.abs(x - c - sl * (1 - e)) - hw) / (3 * S)) ** 2)[..., None] * EMER * .8
    img = srgb2lin(np.clip(o, 0, 1)) * 1.25; img += (np.exp(-np.abs(x - W / 2 - sl * (1 - e)) / (S * (26 + 60 * e))) * 2.6 * e)[..., None] * np.float32([.6, 1, .8]); T(img); return img
GRADE = dict(ember=[(0, (.001, .001, .001)), (.03, (.010, .006, .005)), (.12, (.10, .036, .014)), (.35, (.78, .30, .085)), (.7, (2.1, 1.15, .48)), (1.0, (3.4, 2.6, 1.7))], emerald=[(0, (.001, .002, .0015)), (.03, (.002, .012, .007)), (.12, (.006, .10, .045)), (.35, (.05, .66, .29)), (.7, (.55, 1.9, 1.0)), (1.0, (2.2, 3.2, 2.6))], steel=[(0, (.001, .0015, .0015)), (.05, (.012, .016, .015)), (.3, (.20, .235, .22)), (.7, (.95, 1.05, .98)), (1.0, (2.3, 2.4, 2.3))])
def real(u, d, a, T):
    """real footage in the public domain (docs/CREDITS.md), graded into the film's palette. disc = the Sun laid exactly over the clock and the planets; otherwise it fills the frame"""
    p = os.path.join(ROOT, "assets/public_domain", a["file"] + ".mp4"); cap = _still.get_or(("cap", p), lambda: cv2.VideoCapture(p)); fps = cap.get(cv2.CAP_PROP_FPS); n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)); gr = a.get("grade"); pos = lambda u: clamp((a.get("t0", 0) + u * a.get("sp", 1)) * fps, 0, n - 1.01)
    def rd(k):
        def load():
            cap.set(cv2.CAP_PROP_POS_FRAMES, k); f = srgb2lin(cap.read()[1][..., ::-1].astype(np.float32) / 255)
            if not gr: return f
            g = np.clip(f @ np.float32([.30, .59, .11]), 0, 1) ** (1 / 2.2); b1 = cv2.resize(cv2.GaussianBlur(cv2.resize(g, None, fx=.125, fy=.125, interpolation=cv2.INTER_AREA), (0, 0), 8), g.shape[::-1], interpolation=cv2.INTER_CUBIC); b2 = cv2.GaussianBlur(g, (0, 0), 3.0); return b1 * .55 + (g - b1) * a.get("local", 1.9) + (g - b2) * .7   # old film: pull the detail out of the haze first
        return _still.get_or(("rf", p, k, gr), load)
    def fixed():   # one black, one white and one middle for the whole shot, taken from five moments of it, so nothing flickers
        q = np.stack([rd(int(pos(d * v / 4))) for v in range(5)]); wq, xc = q.shape[2], int(a.get("eye", (.5, .5))[0] * q.shape[2]); hw = int(q.shape[1] * 9 / 32); xc = min(max(xc, hw), wq - hw); q = q[:, :, xc - hw:xc + hw]; lo, hi = np.percentile(q[:, ::4, ::4], (a.get("lo", 10), a.get("hi", 99.6))); m = float(np.clip((q[:, ::4, ::4] - lo) / (hi - lo), 0, 1).__pow__(a.get("gam", 2.0)).mean()); return lo, hi, min(1.0, a.get("mid", .10) / m)
    x = pos(u); k = int(x); f = cv2.addWeighted(rd(k), 1 - (x - k), rd(min(k + 1, n - 1)), x - k, 0); f = f[:, ::-1] if a.get("flip") else f; h, w = f.shape[:2]; t = u / d
    if gr: lo, hi, e = _still.get_or(("rl", p, a.get("t0", 0), a.get("mid", .12), a["scene"] if "scene" in a else 0), fixed); f = np.clip((f - lo) / (hi - lo), 0, 1); f = e * f ** a.get("gam", 2.0) + .40 * f ** 10
    if a.get("disc"): cx, cy, r = a["disc"]; z = lerp(a.get("r0", 501), a.get("r1", 512), t) * S / r; M = np.float32([[z, 0, W / 2 - cx * z], [0, z, H / 2 - cy * z]])
    else: ax, ay = a.get("eye", (.5, .5)); z = max(W / w, H / h) * lerp(a.get("z0", 1.0), a.get("z1", 1.08), t); M = np.float32([[z, 0, clamp(W / 2 - ax * w * z, W - w * z, 0)], [0, z, clamp(H * a.get("ey", .5) - ay * h * z, H - h * z, 0)]])
    f = np.maximum(cv2.warpAffine(np.ascontiguousarray(f), M, (W, H), flags=cv2.INTER_CUBIC if z > 1 else cv2.INTER_AREA) - (0 if gr else a.get("cut", .004)), 0)
    if gr: L = np.clip(f, 0, 1); st = GRADE[gr]; f = np.dstack([np.interp(L, [q for q, _ in st], [c[i] for _, c in st]) for i in range(3)]).astype(np.float32)
    if a.get("mono"): L = f @ np.float32([.45, .45, .10]); f = L[..., None] * np.float32(a["mono"]) + np.maximum(L - .30, 0)[..., None] * np.float32([1, .9, 1]) * 1.6
    f = f * np.float32(a.get("tint", (1, 1, 1))) * a.get("gain", 1.0)
    if a.get("disc"):
        yy, xx = _still.get_or("rgrid", lambda: np.mgrid[:H, :W].astype(np.float32)); f = f * smn(1.42, 1.10, np.hypot(xx - W / 2, yy - H / 2) / (lerp(a.get("r0", 501), a.get("r1", 512), t) * S))[..., None]   # the picture ends in space, never at its own frame
        img = space(a.get("bg", "void"), a.get("sd", 1), 40 * u, 20 * u, 1.05); q = smn(.004, .05, f.max(2))[..., None]; img = img * (1 - q) + f; glowdisc(img, 540, 960, 620, a.get("halo", (1, .6, .25)), .10); dust(img, u + 3, 70, 6, np.float32(a.get("halo", (1, .6, .25))) * .6 + .4, .7)
    else: img = f; dust(img, u + 2, 90, 9, a.get("spark", (1, .70, .42)), .9, 2, -.9)
    T(img); return img
def clip(u, d, a, T):
    """supplied footage: filled to the frame without stretching, eyes held on the anchor given in data/footage.json"""
    cap = _still.get_or(("cap", a["file"]), lambda: cv2.VideoCapture(os.path.join(ROOT, a["file"]))); fps = cap.get(cv2.CAP_PROP_FPS) or 24; k = int((a.get("t0", 0) + u * a.get("sp", 1)) * fps); f = _still.get_or(("cf", a["file"], k), lambda: (cap.set(cv2.CAP_PROP_POS_FRAMES, k), cap.read()[1])[1])
    if f is None: return black(u, d, a, T)
    h, w = f.shape[:2]; ax, ay = a.get("eye", (.5, .42)); z = max(W / w, H / h) * a.get("zoom", 1.0) * lerp(1, a.get("push", 1.05), u / d); tx = clamp(W / 2 - ax * w * z, W - w * z, 0); ty = clamp(H * a.get("eye_y", .42) - ay * h * z, H - h * z, 0); img = srgb2lin(cv2.warpAffine(f[..., ::-1], np.float32([[z, 0, tx], [0, z, ty]]), (W, H), flags=cv2.INTER_CUBIC).astype(np.float32) / 255) * a.get("gain", 1.5); T(img); return img
