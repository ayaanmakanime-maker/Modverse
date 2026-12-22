"""Measure cadence and flashing from a rendered video.

  python scripts/motion_scan.py VIDEO
Prints, per scene, the share of frames that differ from the one before (camera on ones, drawings on twos) and the longest
still run; then the busiest one-second window for general flashes, counted as WCAG 2.3.1 does on whole-frame mean
luminance: pairs of opposing changes of at least 10 % of maximum relative luminance where the darker state is below 0.80.
Also counts saturated-red flashes on the whole-frame mean. A mean hides small areas, so this is a screen, not a certified test.
"""
import json, pathlib, subprocess, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parent.parent
W, H = 180, 320
S = json.load(open(ROOT / "config/film.json"))["scenes"]
p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
prev, diff, lum, red, area = None, [0.0], [], [], [0.0]
pl = None
while True:
    b = p.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    f = np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.float32) / 255
    lin = np.where(f <= 0.04045, f / 12.92, ((f + 0.055) / 1.055) ** 2.4)
    L = lin @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    lum.append(float(L.mean())); s = lin.sum(2) + 1e-6; red.append(float((lin[..., 0] / s >= 0.8).mean()))
    if prev is not None:
        diff.append(float(np.abs(f - prev).mean() * 255)); area.append(float((np.abs(L - pl) >= 0.1).mean()))
    prev, pl = f, L
diff = np.array(diff); lum = np.array(lum); red = np.array(red); n = len(lum)
print("frames", n)
for s in S:
    a, b = round(s["start"] * 24), min(n, round(s["end"] * 24)); d = diff[a + 1:b]
    run = best = 0
    for x in d: run = run + 1 if x < 0.25 else 0; best = max(best, run)
    print(f"{s['id']} moving {100 * (d >= 0.25).mean():3.0f}%  mean change {d.mean():5.2f}  longest still run {best + 1} fr")
def swings(x, th, dark=None):
    out, ext, sign = [], x[0], 0
    for i, v in enumerate(x):
        if sign >= 0 and ext - v >= th and (dark is None or min(v, ext) < dark):
            out.append(i); sign, ext = -1, v
        elif sign <= 0 and v - ext >= th and (dark is None or min(v, ext) < dark):
            out.append(i); sign, ext = 1, v
        elif sign > 0: ext = max(ext, v)
        elif sign < 0: ext = min(ext, v)
        else: ext = ext
    return np.array(out, int)
for name, ev in (("general", swings(lum, 0.1, 0.8)), ("saturated red", swings(red, 0.25))):
    w = [(int(((ev >= i) & (ev < i + 24)).sum()), i / 24) for i in range(n)]; m = max(w) if w else (0, 0)
    print(f"{name}: busiest second has {m[0]} opposing swings = {m[0] // 2} flashes, at {m[1]:.2f}s (limit is 3 flashes)")
    top = sorted({round(t * 2) / 2 for k, t in w if k >= 4}); print("   windows with 2+ flashes start at:", top)
