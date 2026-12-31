"""Cuts with a body: whip, punch, spin, ink, shards, torn paper, energy ring, portal, slices, letters as windows. A = picture going out, B = picture coming in (display values), p = 0..1."""
from core import *
_h = lambda *a: np.random.default_rng(abs(hash(a)) % (2 ** 31))
def shift(a, dx, dy, border=cv2.BORDER_REFLECT): return cv2.warpAffine(a, np.float32([[1, 0, dx * S], [0, 1, dy * S]]), (W, H), borderMode=border)
def zoom(a, z, rot=0.0, cx=540, cy=960, dx=0, dy=0): M = cv2.getRotationMatrix2D((cx * S, cy * S), rot, z); M[:, 2] += (dx * S, dy * S); return cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
def whip(A, B, p, d=(1, 0), **k):
    e, e0 = eio(p), eio(max(0, p - .12)); v = (e - e0) / .12; sx, sy = d[0] * 1080, d[1] * 1920; o = shift(A, -sx * e, -sy * e, cv2.BORDER_REFLECT) if e < .5 else shift(B, sx * (1 - e), sy * (1 - e), cv2.BORDER_REFLECT)
    x, y = grid(W, H); q = (x / W * d[0] + y / H * d[1]) if d[0] + d[1] > 0 else (1 - (x / W * abs(d[0]) + y / H * abs(d[1]))); seam = smn(-.03, .03, q - (1 - e))[..., None]; a_, b_ = shift(A, -sx * e, -sy * e), shift(B, sx * (1 - e), sy * (1 - e)); o = a_ * (1 - seam) + b_ * seam; return dirblur(o, d[0] * 340 * v * .55, d[1] * 460 * v * .55)
def punch(A, B, p, c=(540, 960), k=.9, **_):
    if p < .45: q = ein(p / .45, 2); return zoomblur(zoom(A, 1 + k * q, 0, *c), .32 * q, *c)
    q = eout((p - .45) / .55, 3); return zoomblur(zoom(B, 1 + .55 * (1 - q), 0, *c), .34 * (1 - q), *c)
def pull(A, B, p, c=(540, 960), **_):
    if p < .45: q = ein(p / .45, 2); return zoomblur(zoom(A, 1 - .30 * q, 0, *c), .28 * q, *c)
    q = eout((p - .45) / .55, 3); return zoomblur(zoom(B, 1 - .28 * (1 - q), 0, *c), .30 * (1 - q), *c)
def spin(A, B, p, c=(540, 960), deg=95, **_):
    if p < .5: q = ein(p / .5, 2); return spinblur(zoom(A, 1 + .25 * q, deg * q, *c), 38 * q * np.sign(deg), *c)
    q = eout((p - .5) / .5, 3); return spinblur(zoom(B, 1 + .25 * (1 - q), -deg * (1 - q), *c), 38 * (1 - q) * np.sign(deg), *c)
def ink(A, B, p, c=(540, 960), col=(.010, .016, .013), seed=1, **_):
    x, y = grid(W, H); n = cv2.resize(tex_noise(270, 480, 5.5, 6, 20 + seed), (W, H)); n2 = cv2.resize(tex_noise(270, 480, 26.0, 3, 21 + seed), (W, H)); r = np.hypot(x - c[0] * S, y - c[1] * S) / (H * .62); T = r + n * .62 + n2 * .06; f = lerp(-.35, 1.65, eout(p, 1.6)); a = smn(f + .02, f - .02, T); b = smn(f - .20, f - .26, T); ed = np.float32(col); o = A * (1 - a)[..., None] + ed * a[..., None]; o = o * (1 - b)[..., None] + B * b[..., None]; rim = np.exp(-((T - f + .23) / .022) ** 2)[..., None]; return np.clip(o + rim * EMER * .55, 0, 1)
@functools.lru_cache(6)
def _shards(seed, cx, cy, n=62):
    from scipy.spatial import Delaunay
    r = np.random.default_rng(seed); a = r.uniform(0, 2 * np.pi, n); d = (r.random(n) ** 1.7) * 1250 + 25; P = np.concatenate([np.stack([cx + np.cos(a) * d, cy + np.sin(a) * d], 1), [[-60, -60], [1140, -60], [1140, 1980], [-60, 1980], [540, -60], [540, 1980], [-60, 640], [-60, 1300], [1140, 640], [1140, 1300]]]); P = np.clip(P, (-60, -60), (1140, 1980)); T = Delaunay(P).simplices; C = P[T].mean(1); return P, T, C, r.normal(size=(len(T), 3)), r.uniform(.5, 1.5, len(T))
def shatter(A, B, p, c=(540, 960), seed=3, tint=(.05, 1, .5), hold=.10, **_):
    """the picture is a pane of glass: it cracks, then the pieces tumble towards the lens"""
    P, T, C, R, V = _shards(seed, *c); t = max(0, p - hold) / (1 - hold); o = B * (1 - .45 * (1 - t) * (t > 0)); o = o.copy(); order = np.argsort([np.hypot(*(q - c)) for q in C])[::-1]; lay = np.zeros((H, W, 1), np.float32) 
    for i in order:
        q = P[T[i]]; dv = (C[i] - c); dl = np.hypot(*dv) + 60; tt = max(0, t - dl / 1300 * .16); e = tt ** 1.25; z = 1 + e * 1.9 * V[i]; off = dv / dl * e * 1050 * V[i] * (.6 + 200 / dl) + np.array([0, 520 * e * e]); ax, ay, az = R[i] * e * 2.4; q3 = np.concatenate([q - C[i], np.zeros((3, 1))], 1); cx_, sx_, cy_, sy_, cz_, sz_ = math.cos(ax), math.sin(ax), math.cos(ay), math.sin(ay), math.cos(az), math.sin(az); M = np.array([[cz_, -sz_, 0], [sz_, cz_, 0], [0, 0, 1]]) @ np.array([[cy_, 0, sy_], [0, 1, 0], [-sy_, 0, cy_]]) @ np.array([[1, 0, 0], [0, cx_, -sx_], [0, sx_, cx_]]); w = q3 @ M.T; f = z * 1500 / np.maximum(300, 1500 - w[:, 2]); d = (C[i] + off + w[:, :2] * f[:, None]) * S; s = q * S; x0, y0 = np.maximum(np.floor(d.min(0)).astype(int) - 2, 0); x1, y1 = np.minimum(np.ceil(d.max(0)).astype(int) + 3, (W, H))
        if x1 <= x0 or y1 <= y0 or abs(np.cross(d[1] - d[0], d[2] - d[0])) < 30: continue
        dd = (d - (x0, y0)).astype(np.float32); m = cv2.getAffineTransform(np.clip(s, -80 * S, None).astype(np.float32), dd); r = cv2.warpAffine(A, m, (x1 - x0, y1 - y0), borderMode=cv2.BORDER_REFLECT); k = np.zeros((y1 - y0, x1 - x0), np.float32); cv2.fillConvexPoly(k, np.round(dd * 16).astype(np.int32), 1.0, cv2.LINE_AA, 4); nz = (M @ [0, 0, 1]); gl = max(0, 1 - abs(nz[0] * .8 + nz[1] * .5 - .42) * 4) * .75 * (e > 0); ln = np.zeros_like(k); cv2.polylines(ln, [np.round(dd * 16).astype(np.int32)], True, 1.0, max(1, int(2 * S)), cv2.LINE_AA, 4); v = o[y0:y1, x0:x1]; k = k[..., None]; op = 1 - .25 * min(1, e * 2); r = r * (.82 + .35 * abs(nz[2])) + gl * np.float32([.65, 1, .82]); v[:] = v * (1 - k * op) + r * k * op + ln[..., None] * np.float32(tint) * (.55 if p > .02 else 0) * (1 - .5 * t)
    return np.clip(o, 0, 1)
def paper(A, B, p, seed=2, ang=-9, white=(.86, .84, .76), **_):
    x, y = grid(W, H); a = math.radians(ang); u, v = (x - W / 2) * math.cos(a) + (y - H / 2) * math.sin(a), -(x - W / 2) * math.sin(a) + (y - H / 2) * math.cos(a); n = cv2.resize(tex_noise(1024, 4, 9.0, 6, 40 + seed)[1:2], (W * 2, 1), interpolation=cv2.INTER_LINEAR)[0]; n2 = cv2.resize(tex_noise(2048, 4, 90.0, 3, 41 + seed)[1:2], (W * 2, 1), interpolation=cv2.INTER_LINEAR)[0]; e = ein(p, 1.8); rip = clamp(p * 4); idx = np.clip(u + W, 0, 2 * W - 1).astype(int); edge = n[idx] * 230 * S + n2[idx] * 26 * S; o = B.copy(); gap = e * 1250 * S
    for sg in (-1, 1): 
        dy = sg * gap; rot = sg * 7 * e; M = cv2.getRotationMatrix2D((W / 2, H / 2), rot, 1 + .08 * e); M[:, 2] += (0, dy); d = (v * sg - edge * sg); d2 = d - (15 + 13 * n2[idx]) * S * 1.0; full_ = np.dstack([A * (smn(-1, 1, d2))[..., None] + np.float32(white) * (1 - smn(-1, 1, d2))[..., None] * (.92 + .5 * n2[idx])[..., None], smn(-1.2, 1.2, d)]); w = cv2.warpAffine(full_, M, (W, H), borderMode=cv2.BORDER_CONSTANT); al = w[..., 3:]; s_ = blur(shift(w[..., 3], 0, -14 * sg), 16 * S)[..., None]; o = o * (1 - .55 * s_ * rip); o = o * (1 - al) + w[..., :3] * al
    return np.clip(o, 0, 1)
def wave(A, B, p, c=(540, 960), col=(.05, 1, .42), k=1.0, w=.075, full_=1.25, **_):
    """a ring of emerald energy sweeps out and leaves the next world behind it, bending the picture on its way"""
    x, y = grid(W, H); dx, dy = x - c[0] * S, y - c[1] * S; r = np.hypot(dx, dy) / (H * .5); R = lerp(-.05, full_, eout(p, 1.7)); d = r - R; g = np.exp(-(d / w) ** 2); q = np.exp(-(d / (w * .32)) ** 2); n = 1 + .5 * cv2.resize(tex_noise(270, 480, 9.0, 4, 13), (W, H)); amp = 74 * S * g * (1 - p * .4); ux, uy = dx / (r * H * .5 + 1), dy / (r * H * .5 + 1); mx, my = x - ux * amp, y - uy * amp; a_ = cv2.remap(A, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); b_ = cv2.remap(B, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); m = smn(.012, -.012, d)[..., None]; f = (1 - p * .55) * k; return np.clip(a_ * (1 - m) + b_ * m + (q * .85 * n * f)[..., None] * np.float32([.75, 1, .85]) * .6 + (g * n * .62 * f)[..., None] * np.float32(col), 0, 1)
def portal(A, B, p, c=(540, 960), r0=0.0, r1=1150, rim=(.86, .60, .26), **_):
    """a machined ring opens onto the next world"""
    x, y = grid(W, H); r = np.hypot(x - c[0] * S, y - c[1] * S) / S; R = lerp(r0, r1, eio(p) if r0 else ein(p, 1.6)); w = 34 + 26 * p; d = r - R; m = smn(1, -1, d)[..., None]; t = (d / w); on = smn(-.02, .02, t) * smn(1.02, .98, t); a = np.arctan2(y - c[1] * S, x - c[0] * S); sh = .10 + .9 * np.exp(-((t - .28) / .13) ** 2) * (.55 + .45 * np.cos(a * 2 + 1 + p * 4)) + .35 * np.exp(-((t - .82) / .08) ** 2); z = zoom(B, 1.35 - .35 * eout(p)); o = A * (1 - m) + z * m; o = o * (1 - on[..., None]) + (sh * on)[..., None] * np.float32(rim); return np.clip(o + (np.exp(-(np.minimum(np.abs(d), np.abs(d - w)) / 9) ** 2) * .5)[..., None] * EMER, 0, 1)
def slices(A, B, p, n=8, ang=28, seed=1, **_):
    x, y = grid(W, H); a = math.radians(ang); v = (-(x - W / 2) * math.sin(a) + (y - H / 2) * math.cos(a)) / H; k = np.clip(np.floor((v + .75) / 1.5 * n), 0, n - 1).astype(np.int32); r = _h(seed, 5).uniform(.0, .35, n).astype(np.float32); q = np.clip((p - r) / .65, 0, 1); q = (q ** 2.2).astype(np.float32); sg = np.where(np.arange(n) % 2, 1, -1).astype(np.float32); off = (q * sg * 2300 * S)[k]; mx, my = x - off * math.cos(a), y - off * math.sin(a); a_ = cv2.remap(A, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(-1, -1, -1)); m = (a_[..., :1] >= -.02); f = np.abs(((v + .75) / 1.5 * n) % 1 - .5) > .485; o = np.where(m, a_ + (f * (.0 + (q[k] > 0) * .5))[..., None] * EMER, B); return np.clip(o, 0, 1).astype(np.float32)
def letters(A, B, p, text="2026", size=300, c=(.5, .5), pos=(540, 960), sy=1.25, fnt="anton", z1=30, **_):
    """the next world is seen through the letters, which grow past the lens; c = the point of the word that swallows the frame"""
    from typo import mask
    m = mask(text, fnt, size, 0, sy, 30); h, w = m.shape; z = math.exp(math.log(z1) * ein(p, 2.2)); k = eio(min(1, p * 1.6)); q = lerp(np.array([.5, .5]), np.array(c), k); at = lerp(np.array(pos, float), np.array([540.0, 960.0]), k) * S; M = np.float32([[z, 0, at[0] - q[0] * w * z], [0, z, at[1] - q[1] * h * z]]); k = cv2.warpAffine(m, M, (W, H), flags=cv2.INTER_LINEAR); ed = np.clip(blur(k, 6 * S + .4) - k, 0, 1)[..., None]; k = k[..., None]; return np.clip(A * (1 - k) * (1 - .45 * min(1, p * 4)) + zoom(B, 1.25 - .25 * eout(p)) * k + ed * EMER * .9, 0, 1)
def glitch(A, B, p, seed=1, **_):
    r = _h(seed, int(p * 12)); a = A if p < .5 else B; o = a.copy(); k = (1 - abs(p - .5) * 2)
    for _ in range(9): y0 = int(r.integers(0, H)); h = int(r.integers(14, 190) * S); d = int(r.normal(0, 130) * S * k); src = B if r.random() < p else A; o[y0:y0 + h] = np.roll(src[y0:y0 + h], d, 1)
    s = int(16 * S * k); return np.dstack([np.roll(o[..., 0], s, 1), o[..., 1], np.roll(o[..., 2], -s, 1)])
def cut(A, B, p, **_): return B
T = dict(whip=whip, punch=punch, pull=pull, spin=spin, ink=ink, shatter=shatter, paper=paper, wave=wave, portal=portal, slices=slices, letters=letters, glitch=glitch, cut=cut)
