"""Looks for pictures that do not fit between their neighbours: something that flashes up, disappears or jumps for one picture, and for places where the movement stops for a moment.
usage: .venv-nx/bin/python v2/scripts/glitch.py <film.mp4 | folder of a shot> [how many to list] [sheet.jpg]
A picture is compared with the middle of the picture before and the one after, block by block. Cuts and their transitions are known and left out."""
import sys, os, subprocess, glob, numpy as np, cv2
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + "/../engine"); W_, H_, B = 270, 480, 15
def read(p): q = subprocess.Popen(["ffmpeg", "-v", "error", "-threads", "2", "-i", p, "-vf", f"scale={W_}:{H_}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE); return iter(lambda: q.stdout.read(W_ * H_ * 3), b"")
def frames(p):
    for f in ([p] if os.path.isfile(p) else sorted(glob.glob(p + "/?????.mkv"))):
        for b in read(f):
            if len(b) == W_ * H_ * 3: yield np.frombuffer(b, np.uint8).reshape(H_, W_, 3)
def picture(p, j):
    """picture number j of a film or of the pieces of a shot"""
    f, j = (p, j) if os.path.isfile(p) else (f"{p}/{j // 30 * 30:05d}.mkv", j % 30); c = cv2.VideoCapture(f); c.set(cv2.CAP_PROP_POS_FRAMES, j); ok, im = c.read(); return im if ok else np.zeros((480, 270, 3), np.uint8)
def blocks(a): return a.reshape(H_ // B, B, W_ // B, B, 3).mean((1, 3, 4))
def measure(p):
    """for every picture: the strongest block that is different from both neighbours although those two agree; and the movement to the next picture"""
    odd, mov, where = [0.0], [], [(0, 0)]; a = b = None
    for c in frames(p):
        c = c.astype(np.float32)
        if b is not None: mov.append(float(np.abs(c - b).mean()))
        if a is not None: d = blocks(np.abs(b - (a + c) / 2)) - 1.15 * blocks(np.abs(c - a)); i = np.unravel_index(d.argmax(), d.shape); odd.append(float(d[i])); where.append((int(i[1] * B * 4), int(i[0] * B * 4)))
        a, b = b, c
    return np.array(odd + [0.0]), np.array(mov), where + [(0, 0)]
def known(n):
    """pictures that belong to a cut"""
    import join2 as J; k = np.zeros(n, bool)
    for s in J.ORDER: f = J.F0[s]; a, b = J.TR.get(s, ("", 1, 1))[1:]; k[max(f - a - 1, 0):f + b + 2] = True
    return k
if __name__ == "__main__":
    p = sys.argv[1]; most = int(sys.argv[2]) if len(sys.argv) > 2 else 20; odd, mov, where = measure(p); n = len(odd); k = known(n) if os.path.isfile(p) else np.zeros(n, bool); o = np.where(k, 0, odd); L = []
    while len(L) < most and o.max() > 5: i = int(o.argmax()); L.append(i); o[max(i - 2, 0):i + 3] = 0
    for i in L: print(f"{i:5d}  {i / 30:7.2f} s  strength {odd[i]:5.1f}  at x {where[i][0]} y {where[i][1]}")
    m = np.r_[mov, mov[-1:]]; still = [i for i in range(2, n - 2) if not k[i] and m[i] < .12 * min(m[i - 2:i].max(), m[i + 1:i + 3].max()) and m[i - 2:i + 3].max() > 1.5]; print(n, "pictures;", len(L), "odd ones;", "movement stops for one picture at", still[:30])
    if len(sys.argv) > 3 and L:
        R = []
        for i in L[:10]:
            row = []
            for j in (i - 1, i, i + 1): im = cv2.resize(picture(p, j), (270, 480), interpolation=cv2.INTER_AREA).copy(); cv2.putText(im, str(j), (6, 470), 0, .6, (90, 255, 120), 2); x, y = where[i]; cv2.circle(im, (x // 4 + 7, y // 4 + 7), 16, (0, 255, 255), 1); row.append(im)
            R.append(np.hstack(row))
        while len(R) % 3: R.append(np.zeros_like(R[0]))
        cv2.imwrite(sys.argv[3], np.vstack([np.hstack(R[i:i + 3]) for i in range(0, len(R), 3)]), [1, 88])
