"""Reflection environments for the metal: a dark nebula with narrow studio strips, painted with numpy."""
import os, sys, numpy as np; os.environ["OPENCV_IO_ENABLE_OPENEXR"] = "1"; import cv2; sys.path.insert(0, os.path.dirname(__file__)); import exr
R = os.path.join(os.path.dirname(__file__), "../assets/textures"); rng = np.random.default_rng(3); H, W = 512, 1024
def cloud(s, o=5):
    r = np.zeros((H, W), np.float32); a = 1
    for i in range(o): n = rng.random((max(2, H // s), max(2, W // s))).astype(np.float32); n[:, -1] = n[:, 0]; r += a * cv2.resize(n, (W, H), interpolation=cv2.INTER_CUBIC); a *= .55; s = max(2, s // 2)
    r -= r.min(); return r / r.max()
y, x = np.mgrid[0:H, 0:W].astype(np.float32); u, v = x / W, y / H
def strip(cu, cv, su, sv, soft=.25): du = np.abs((u - cu + .5) % 1 - .5) / su; dv = np.abs(v - cv) / sv; f = lambda q: np.clip((1 - q) / soft, 0, 1); return f(du) * f(dv)
band = np.exp(-((v - .5 - .12 * np.sin(u * 6.28 + 1)) / .16) ** 2); neb = cloud(256) ** 2 * band
img = np.zeros((H, W, 3), np.float32); em, wh, go = np.array([.42, 1, 0]), np.array([.95, .98, 1]), np.array([.25, .6, 1]) # stored BGR
img += .004 + neb[..., None] * em * .5 + (cloud(128) ** 3 * band)[..., None] * wh * .15
for c in ((.12, .42, .012, .34, wh * 9), (.155, .42, .004, .30, wh * 5), (.62, .40, .018, .36, em * 6), (.40, .12, .16, .02, wh * 7), (.85, .55, .008, .25, go * 5), (.90, .20, .10, .012, wh * 4), (.30, .86, .12, .016, em * 4)): img += strip(*c[:4])[..., None] * c[4]
s = rng.random((H, W)) > .9985; img[s] += rng.random((s.sum(), 1)) * 6
os.makedirs(R, exist_ok=True); exr.write(R + "/env_dark.exr", img[..., ::-1]); print("env ok", img.max())
