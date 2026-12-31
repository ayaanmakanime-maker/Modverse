"""Is it smooth?  python src/flowcheck.py film.mp4 [chart.png]
Reads the finished film small and measures: jumps (a frame that differs from its neighbours far more than they differ among themselves), standstill, light flicker (share of the picture, pairs per second),
rows that stay black (bars), and how well the last frame leads into the first."""
import sys, subprocess, numpy as np, cv2
w, h = 180, 320
def read(p): r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-vf", f"scale={w}:{h}:flags=area", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True, check=True).stdout; return np.frombuffer(r, np.uint8).reshape(-1, h, w, 3)
def main():
    F = read(sys.argv[1]); n = len(F); G = F.astype(np.float32).mean(3); d = np.abs(np.diff(G, axis=0, append=G[:1])).mean((1, 2)); print(n, "frames; last to first frame differ by %.2f of 255 (typical neighbour difference %.2f)" % (d[-1], np.median(d)))
    e = np.minimum(np.roll(d, 1), np.roll(d, -1)); j = np.where((d > 2.0 * e + .8))[0]; print("jumps (difference more than twice that of both neighbours):", [(int(k) + 1, round(float(d[k]), 1), round(float(e[k]), 1)) for k in j] or "none")
    print("largest difference between two frames %.1f, 99 %% below %.1f; frames that repeat the one before: %d" % (d.max(), np.percentile(d, 99), int((d < .02).sum())))
    L = np.power(G[:, :, 2:178].reshape(n, 40, 8, 22, 8).mean((2, 4)) / 255, 2.2); worst = 0; pairs = 0   # flicker: opposing changes of 10 % brightness within one second, per spot
    for a in range(0, n - 60, 6):
        s = L[a:a + 60]; c = np.zeros(s.shape[1:], int); ext = s[0].copy(); dirn = np.zeros(s.shape[1:], int)
        for x in s[1:]:
            up, dn = (x - ext > .10) & (np.minimum(x, ext) < .8), (ext - x > .10) & (np.minimum(x, ext) < .8); c += (up & (dirn != 1)) | (dn & (dirn != -1)); dirn = np.where(up, 1, np.where(dn, -1, dirn)); ext = np.where(up | dn | ((dirn == 1) & (x > ext)) | ((dirn == -1) & (x < ext)), x, ext)
        worst = max(worst, float((c >= 6).mean())); pairs = max(pairs, float(np.sort(c.ravel())[int(c.size * .75)]) / 2)
    print("flicker: at most %.1f %% of the picture flashes three times or more within a second (limit 25 %%); a quarter of the picture flashes at most %.1f times (limit 3)" % (worst * 100, pairs))
    r = G.max(2); print("rows that are black all through the film: %d; darkest frame mean %.1f, brightest %.1f; frames with a dead black band above or below: %d" % (int((r.max(0) < 6).sum()), G.mean((1, 2)).min(), G.mean((1, 2)).max(), int(((r[:, :12].max(1) < 5) | (r[:, -12:].max(1) < 5)).sum())))
    if len(sys.argv) > 2:
        k = int(np.ceil(n / 1900)); im = np.full((260, n // k + 20, 3), 18, np.uint8); y = lambda v: int(250 - min(v, 24) * 10)
        for i in range(n // k): v = d[i * k:(i + 1) * k].max(); cv2.line(im, (10 + i, 250), (10 + i, y(v)), (120, 220, 140), 1)
        cv2.imwrite(sys.argv[2], im)
if __name__ == "__main__": main()
