"""Builds the v3 teaser's image layers: rough-edged title mattes, the CREATE cutouts and the photo cards.
usage: prep_v3.py <edited teaser.mp4>   (needs cv2 + numpy; writes to assets/v3)"""
import sys, subprocess, numpy as np, cv2
SRC = sys.argv[1]; OUT = 'assets/v3/'
rng = np.random.default_rng(7)


def noise(h, w, cell, amp):
    n = rng.standard_normal((h // cell + 3, w // cell + 3)).astype(np.float32)
    n = cv2.resize(n, (w + 2 * cell, h + 2 * cell), interpolation=cv2.INTER_CUBIC)[cell:cell + h, cell:cell + w]
    return n * amp


def rough(m, k=.72):  # torn-paper edge: warp the matte with noise, then re-threshold it
    h, w = m.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dx = noise(h, w, 26, 3.2 * k) + noise(h, w, 9, 2.0 * k); dy = noise(h, w, 26, 3.2 * k) + noise(h, w, 9, 2.0 * k)
    o = cv2.remap(m, xx + dx, yy + dy, cv2.INTER_LINEAR)
    o = cv2.GaussianBlur(o, (0, 0), 2.2) + noise(h, w, 3, 9)
    o = np.clip((o - 96) / 64, 0, 1)
    return cv2.GaussianBlur(o, (0, 0), .8)


def edge_blur(a, frac=.10):  # lens softness at both ends of the line, as in the reference
    h, w = a.shape; b = cv2.GaussianBlur(a, (0, 0), 9)
    x = np.linspace(0, 1, w); m = np.clip(1 - np.minimum(x, 1 - x) / frac, 0, 1)[None] ** 1.5 * .9
    return a * (1 - m) + b * m


def save(a, name, rgb=(250, 249, 253)):
    o = np.zeros((*a.shape, 4), np.uint8); o[..., :3] = rgb[::-1]; o[..., 3] = (np.clip(a, 0, 1) * 255).astype(np.uint8)
    cv2.imwrite(OUT + name, o)


# title mattes are drawn by title.js (browser text), so the font handling matches the page
for tag in ('l', 'p1', 'p2'):
    m = cv2.imread(f'{OUT}title_{tag}.png', 0).astype(np.float32)
    for v in range(4): save(edge_blur(rough(m)), f'tiny_{tag}_{v}.png')


def frame(t):
    r = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', f'{t:.4f}', '-i', SRC, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
    return np.frombuffer(r, np.uint8).reshape(576, 1024, 3).astype(np.float32)


# CREATE: enlarge the flat white-on-purple word and cut it back to a crisp matte
F = 5.46; at = lambda i: frame(F + i / 30 + .002)
big = at(34); bg = big[300, 10]; d = np.clip((big - bg)[..., 1] / (250 - bg[1]), 0, 1)
d = cv2.resize(d.astype(np.float32), None, fx=3, fy=3, interpolation=cv2.INTER_LANCZOS4)
d = np.clip((cv2.GaussianBlur(d, (0, 0), 2) - .62) / .16, 0, 1)
ys, xs = np.where(d > .5); save(d[ys.min() - 6:ys.max() + 6, xs.min() - 6:xs.max() + 6], 'create.png')
for n, i in (('balloon0', 38), ('balloon1', 39), ('balloon2', 40), ('paper', 42)):
    f = at(i); k = np.linalg.norm(f - f[300, 6], axis=2); a = np.clip((k - 26) / 40, 0, 1).astype(np.float32)
    a[:20] = 0; a[-20:] = 0; a[:, :12] = 0; a[:, -12:] = 0
    big = cv2.resize(f, None, fx=2, fy=2, interpolation=cv2.INTER_LANCZOS4); big = np.clip(big + .8 * (big - cv2.GaussianBlur(big, (0, 0), 2)), 0, 255)
    cv2.imwrite(f'{OUT}{n}.png', np.dstack([big, 255 * cv2.resize(a, None, fx=2, fy=2)]).astype(np.uint8))


# photo cards: normalise the page colour to white and mask everything that isn't the card, so they multiply onto our page
def card(img):
    g = cv2.cvtColor(img.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32); g = np.clip(g / 238, 0, 1)
    ink = cv2.morphologyEx((g < .9).astype(np.uint8), cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))  # drops the thin filler text
    m = cv2.morphologyEx(ink, cv2.MORPH_CLOSE, np.ones((31, 31), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m); keep = np.zeros_like(m)
    for i in range(1, n):
        if st[i, 4] > 12000:
            pts = cv2.findContours((lab == i).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0][0]
            cv2.fillConvexPoly(keep, cv2.convexHull(pts), 1)
    keep = cv2.GaussianBlur(cv2.dilate(keep, np.ones((5, 5), np.uint8)).astype(np.float32), (0, 0), 1)
    return (255 * (1 - keep * (1 - g))).astype(np.uint8), float(keep.mean())


for f in range(25):
    if 10 <= f <= 17:
        b = frame(4.5 + (4 + f) / 30 + .002)[144:527, 371:707]
        c = cv2.resize(b, (838, 956), interpolation=cv2.INTER_LANCZOS4)
    else:
        c = cv2.resize(cv2.imread(f'assets/ref/card/{3 + f:03d}.png').astype(np.float32), (838, 956), interpolation=cv2.INTER_LANCZOS4)
    c = np.clip(c, 0, 255)
    o, k = card(c)
    cv2.imwrite(f'{OUT}card/{f:03d}.png', o); print(f, round(k, 2), end=' ')
print()

# the small photo in the page's bottom corner: one of the student shots again, framed in black
c = cv2.imread(OUT + 'card/010.png', 0); ys, xs = np.where(c < 120); x0, x1 = np.percentile(xs, [.2, 99.8]).astype(int); y0 = int(np.percentile(ys, .2))
t = cv2.resize(c[y0 + 40:y0 + 40 + int((x1 - x0 - 50) * .75), x0 + 25:x1 - 25], (640, 480), interpolation=cv2.INTER_AREA)
cv2.imwrite(OUT + 'thumb.png', cv2.copyMakeBorder(t, 9, 9, 9, 9, cv2.BORDER_CONSTANT, value=12))
