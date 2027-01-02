"""Photosensitivity check of a finished film, after WCAG 2.3.1 and ITU-R BT.1702.
A flash is a pair of opposite brightness changes of 10 % or more (darker part below 0.8) or a pair of changes to and from strong red, on at least a quarter of the screen. More than three in one second can cause seizures.
usage: .venv-nx/bin/python scripts/flash.py <video>   -> prints the result, writes docs/flash_<name>.json"""
import sys, os, json, subprocess, numpy as np
W, H = 60, 106; AREA = .25


def read(p):
    q = subprocess.Popen(["ffmpeg", "-v", "error", "-threads", "2", "-i", p, "-vf", f"scale={W}:{H}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE); o = []
    while len(b := q.stdout.read(W * H * 3)) == W * H * 3: o.append(np.frombuffer(b, np.uint8).reshape(H, W, 3))
    x = np.stack(o).astype(np.float32) / 255; return np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4)


def changes(v, ok, least):
    """for every picture: the part of the screen that has just finished a rise, and a fall, of at least `least`"""
    n = len(v); start = v[0].copy(); way = np.zeros(v[0].shape, np.int8); done = np.zeros(v[0].shape, bool); up, down = np.zeros(n), np.zeros(n)
    for i in range(1, n):
        d = v[i] - v[i - 1]; s = np.sign(np.where(np.abs(d) < .02 * least, 0, d)).astype(np.int8); turn = (s != 0) & (s != way); start = np.where(turn, v[i - 1], start); done &= ~turn; way = np.where(turn, s, way)
        c = v[i] - start; hit = (np.abs(c) >= least) & ~done & ok(np.minimum(v[i], start), i); up[i], down[i] = (hit & (c > 0)).mean(), (hit & (c < 0)).mean(); done |= hit
    return up, down


def most(up, down, fps):
    """(flashes per second at the worst place, its time in seconds)"""
    a, b = (np.convolve(x, np.ones(3), "same") for x in (up, down)); ev, last = [], 0
    for i in range(len(up)):
        k = 1 if a[i] >= AREA and a[i] >= b[i] else -1 if b[i] >= AREA else 0
        if k and k != last: ev.append(i); last = k
    ev = np.array(ev); w = [(int(((ev >= i) & (ev < i + fps)).sum()), i) for i in ev] or [(0, 0)]; m = max(w, key=lambda q: q[0]); return m[0] / 2, round(m[1] / fps, 2)


def main(p, fps=30):
    x = read(p); light = x @ np.array([.2126, .7152, .0722], np.float32); red = np.maximum(0, x[..., 0] - x[..., 1] - x[..., 2]) * 320; strong = x[..., 0] / (x.sum(-1) + 1e-6) >= .8
    g = most(*changes(light, lambda low, i: low < .8, .1), fps); r = most(*changes(red, lambda low, i: strong[i] | strong[i - 1], 20), fps); n = os.path.basename(p).rsplit(".", 1)[0]
    o = dict(file=os.path.basename(p), pictures=len(x), flashes_per_second=g[0], at=g[1], red_flashes_per_second=r[0], red_at=r[1], limit=3, problems=[t for t, v in (("too many flashes", g[0]), ("too many red flashes", r[0])) if v > 3])
    json.dump(o, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs", f"flash_{n}.json"), "w"), indent=1); print(json.dumps(o))


if __name__ == "__main__": main(sys.argv[1])
