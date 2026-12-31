"""Type. metal(): letters as bevelled, worn metal with a lit extrusion, built from a distance field. flat(): printed letters. Sprites are premultiplied linear RGBA."""
from core import *
from PIL import Image, ImageDraw, ImageFont
F = {"anton": "anton-400", "bebas": "bebas-neue-400", "cinzel": "cinzel-900", "cinzelb": "cinzel-700", "mono": "jetbrains-mono-500", "monob": "jetbrains-mono-700", "oswald": "oswald-700", "grotesk": "space-grotesk-700"}
@functools.lru_cache(200)
def font(name, px): return ImageFont.truetype(f"{ROOT}/assets/fonts/{F[name]}.ttf", px)
@functools.lru_cache(200)
def mask(text, fnt="anton", size=200, track=0.0, sy=1.0, pad=40, ss=2, lead=1.0):
    """coverage 0..1, lines centred; size in 1080-units, track in ems"""
    px = max(6, int(round(size * S * ss))); f = font(fnt, px); L = text.split("\n"); tr = track * px; ws = [sum(f.getlength(c) + tr for c in l) - tr for l in L]; asc, de = f.getmetrics(); bb = [f.getbbox(l or " ") for l in L]; top, bot = min(b[1] for b in bb), max(b[3] for b in bb); lh = (bot - top) * 1.0 + px * .16 * lead; p = int(pad * S * ss); w = int(max(ws)) + 2 * p; h = int(lh * (len(L) - 1) + bot - top) + 2 * p; im = Image.new("L", (w, h)); d = ImageDraw.Draw(im)
    for k, l in enumerate(L):
        x = (w - ws[k]) / 2
        for c in l: d.text((x, p - top + k * lh), c, font=f, fill=255); x += f.getlength(c) + tr
    a = np.asarray(im, np.float32) / 255; return cv2.resize(a, (max(1, w // ss), max(1, int(h * sy) // ss)), interpolation=cv2.INTER_AREA)
def width(text, fnt, size, track=0.0): f = font(fnt, 200); return sum(f.getlength(c) + track * 200 for c in text) / 200 * size
def fitsize(text, fnt, w, track=0.0): return w / max(width(l, fnt, 1.0, track) for l in text.split("\n"))
STY = {"steel": ((.030, .036, .038), (.80, .88, .88), (.05, 1, .24)), "gold": ((.07, .032, .008), (1.35, .86, .36), (1, .75, .35)), "dark": ((.006, .009, .008), (.30, .36, .35), (.05, 1, .24)), "white": ((.30, .32, .31), (1.7, 1.75, 1.7), (.6, 1, .75)), "ember": ((.05, .012, .004), (1.4, .62, .24), (1, .35, .06))}
@functools.lru_cache(80)
def metal(text, fnt="anton", size=200, track=0.0, sy=1.0, sty="steel", bev=7.0, ext=(0, 26), glow=.0, lead=1.0, seed=1, rim=.55, shadow=.62):
    """ext = where the back of the letters sits (dx, dy in 1080-units): gives the block its depth"""
    pad = 46 + max(abs(ext[0]), abs(ext[1])); m = mask(text, fnt, size, track, sy, pad, 2, lead); h, w = m.shape; dk, li, em = [np.array(q, np.float32) for q in STY[sty]]; b = max(1.2, bev * S); d = cv2.distanceTransform((m > .5).astype(np.uint8), cv2.DIST_L2, 5) + np.clip(m - .5, -.5, .5); hgt = np.minimum(d, b); hgt = blur(hgt, .22 * b + .5); gx, gy = cv2.Sobel(hgt, cv2.CV_32F, 1, 0, ksize=3) / 8, cv2.Sobel(hgt, cv2.CV_32F, 0, 1, ksize=3) / 8
    n1 = tex_noise(256, 256, 5.0, 6, seed); n1 = cv2.resize(n1, (w, h), interpolation=cv2.INTER_CUBIC) if max(w, h) > 256 else cv2.resize(n1, (w, h)); br = tex_noise(512, 64, 34.0, 3, seed + 3); br = cv2.resize(br, (w, h), interpolation=cv2.INTER_LINEAR); gx = gx + cv2.Sobel(n1, cv2.CV_32F, 1, 0, ksize=3) * .22; gy = gy + cv2.Sobel(n1, cv2.CV_32F, 0, 1, ksize=3) * .22
    X, Y = np.meshgrid(np.linspace(-1, 1, w, dtype=np.float32), np.linspace(-1, 1, h, dtype=np.float32)); rx, ry = -gx * 1.6 - X * .10, -gy * 1.6 - Y * .34 + n1 * .10 + br * .030
    key = np.exp(-((ry + .20 - rx * .30) / .075) ** 2) * .42 + np.exp(-((ry + .78) / .20) ** 2) * 1.5 + np.exp(-((ry - .13 + rx * .35) / .035) ** 2) * .22 + smn(.05, -.45, ry) * .085 + .022; low = np.exp(-((ry - .78) / .26) ** 2); side = np.exp(-((rx - .75) / .3) ** 2) * .5 + np.exp(-((rx + .75) / .3) ** 2) * .8; wear = np.clip(.80 + n1 * .75, .3, 1.15)
    f = dk + li * ((key + side * .55) * wear)[..., None] + em * (low * rim * .9)[..., None]; edge = np.exp(-((d - 1.2 * S) / (1.0 * S)) ** 2) * (.35 + .65 * smn(.2, -.6, Y)); f = f + li * (edge * .55)[..., None]
    a = np.clip(m, 0, 1); out = np.zeros((h, w, 4), np.float32); ex, ey = ext[0] * S, ext[1] * S; N = int(max(abs(ex), abs(ey)) / 1.0) + 1
    if N > 1: # block sides: the swept silhouette, darker with depth, lit along the sweep
        sw = np.zeros((h, w), np.float32); dep = np.zeros((h, w), np.float32)
        for k in range(N, 0, -max(1, N // 28)): t = k / N; M = np.float32([[1 - .0 * t, 0, ex * t], [0, 1, ey * t]]); q = cv2.warpAffine(a, M, (w, h)); dep = np.where(q > .5, t, dep); sw = np.maximum(sw, q)
        gxs = cv2.Sobel(blur(a, 1.6 * S), cv2.CV_32F, 1, 0, ksize=3); c = (dk * 1.2 + li * .11 * (1 - dep)[..., None] * (1 + .5 * n1[..., None])) + em * (.16 * rim * smn(.35, 1.0, dep))[..., None]; out[..., :3] = c * sw[..., None]; out[..., 3] = sw
    out[..., :3] = f * a[..., None] + out[..., :3] * (1 - a[..., None]); out[..., 3] = a + out[..., 3] * (1 - a)
    if shadow: k = np.clip(blur(out[..., 3], 15 * S) * 1.5, 0, 1) * shadow; k = cv2.warpAffine(k, np.float32([[1, 0, 0], [0, 1, 8 * S]]), (w, h)); out[..., 3] = out[..., 3] + k * (1 - out[..., 3])
    if glow: g = blur(a, 16 * S) * .5 + blur(a, 5 * S) * .5; out[..., :3] += em * (g * glow * 3 * (1 - a))[..., None]
    return out
@functools.lru_cache(80)
def flat(text, fnt="oswald", size=60, track=0.0, sy=1.0, col=(.9, .95, .9), glow=0.0, gcol=(.05, 1, .24), lead=1.0, out=0.0, ocol=(.002, .004, .003), sh=(0, 0), scol=(.05, 1, .24)):
    """sh = offset of a solid drop (comic lettering), out = outline width"""
    m = mask(text, fnt, size, track, sy, 40 + out + abs(sh[0]) + abs(sh[1]), 2, lead); h, w = m.shape; o = np.zeros((h, w, 4), np.float32)
    if out: ok = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(out * 2 * S) | 1,) * 2); mo = cv2.dilate(m, ok); 
    else: mo = m
    if sh != (0, 0): s_ = cv2.warpAffine(mo, np.float32([[1, 0, sh[0] * S], [0, 1, sh[1] * S]]), (w, h)); o[..., :3] = np.float32(scol) * s_[..., None]; o[..., 3] = s_
    if out: o[..., :3] = np.float32(ocol) * mo[..., None] + o[..., :3] * (1 - mo[..., None]); o[..., 3] = mo + o[..., 3] * (1 - mo)
    o[..., :3] = np.float32(col) * m[..., None] + o[..., :3] * (1 - m[..., None]); o[..., 3] = m + o[..., 3] * (1 - m)
    if glow: g = blur(m, 9 * S) * .6 + blur(m, 3 * S) * .4; o[..., :3] += np.float32(gcol) * (g * glow)[..., None]
    return o
def persp(spr, quad):
    """warp a sprite into 4 points (1080-units, tl tr br bl) on a full-frame layer"""
    h, w = spr.shape[:2]; M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), np.float32(quad) * S); return cv2.warpPerspective(spr, M, (W, H), flags=cv2.INTER_LINEAR)
def tilt(spr, cx, cy, sc=1.0, rx=0.0, ry=0.0, rz=0.0, f=1700.0, z=0.0):
    """sprite as a card in space (degrees), seen in perspective"""
    h, w = spr.shape[0] / S * sc / 2, spr.shape[1] / S * sc / 2; P = np.array([[-w, -h, 0], [w, -h, 0], [w, h, 0], [-w, h, 0]]); a, b, c = map(math.radians, (rx, ry, rz)); R = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]]) @ np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]]) @ np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]]); Q = P @ R.T; k = f / np.maximum(60, f + Q[:, 2] + z); return persp(spr, np.stack([cx + Q[:, 0] * k, cy + Q[:, 1] * k], 1))
if __name__ == "__main__":
    im = space("emerald", 0); y = 260
    for t, a in (("DOOMS\nDAY", dict(size=430, sy=1.25, ext=(0, 34))), ("GOD.", dict(size=420, sty="gold", ext=(-14, 30))), ("ONE CONSTANT.", dict(fnt="cinzel", size=104, bev=4, ext=(0, 10))), ("3 SECONDS LEFT.", dict(fnt="oswald", size=130, bev=4, ext=(0, 12), sty="white"))): m = metal(t, **a); hh = m.shape[0] / S; put(im, m, 540, y + hh / 2 - 90); y += hh - 90
    put(im, flat("A NEW YEAR. A NEW WORLD.", "mono", 34, .12, col=(.7, .9, .8), glow=.4), 540, 1820); put(im, flat("KRAK!", "anton", 150, 0, 1.0, (.9, .95, .85), out=7, sh=(9, 10)), 800, 1180, rot=-12); cv2.imwrite(f"{ROOT}/renders/p.jpg", (show(im)[..., ::-1] * 255).astype(np.uint8))
