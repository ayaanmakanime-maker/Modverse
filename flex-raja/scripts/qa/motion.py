"""Frame-to-frame change over the whole film: cuts, flashes, frozen stretches, black or empty frames.   motion.py film.mp4"""
import sys, json, subprocess, numpy as np, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")); f = sys.argv[1]; W, H = 108, 192
raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", f, "-vf", f"scale={W}:{H}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
x = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3).astype(np.float32); n = len(x); lum = x @ np.array([0.2126, 0.7152, 0.0722], np.float32); d = np.abs(np.diff(lum, axis=0)).mean((1, 2)); mean = lum.mean((1, 2)); sd = lum.std((1, 2))
import re; src = "".join(open(f"{ROOT}/src/episodes/ep01/part{i}.ts").read() for i in range(1, 6)); S = [(m[0], int(m[1]), int(m[2])) for m in re.findall(r'id: "(E01_\d\d)", from: (\d+), to: (\d+)', src)]; S.sort(key=lambda q: q[1])
print("frames", n, "| shots", len(S), "| gaps or overlaps:", [(a[0], b[0]) for a, b in zip(S, S[1:]) if a[2] != b[1]] or "none", "| covers", S[0][1], "to", S[-1][2])
cuts = {s[1] for s in S}; print("changes over 28 that are not shot cuts:", [(i + 1, round(float(d[i]), 1)) for i in range(n - 1) if d[i] > 28 and i + 1 not in cuts])
print("nearly black or empty frames:", [i for i in range(n) if mean[i] < 8 or sd[i] < 5]); run = []; j = 0
while j < n - 1:
    k = j
    while k < n - 1 and d[k] < 0.05: k += 1
    if k - j >= 6: run.append((j, k))
    j = max(k, j + 1)
print("frozen for 6 frames or more:", run or "none"); up = [i for i in range(1, n) if mean[i] - mean[i - 1] > 20.0]; dn = [i for i in range(1, n) if mean[i - 1] - mean[i] > 20.0]; ev = sorted(up + dn); worst = max((sum(1 for q in ev if a <= q < a + 24) for a in range(n)), default=0)
print("whole-picture brightness jumps:", ev, "| most inside any one second:", worst, "(broadcast flash limit is 3 pairs = 6)")
