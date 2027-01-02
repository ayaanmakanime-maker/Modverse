"""Takes small clouds and their shadows out of the satellite picture of Caracas: colour from the ground around them, fine texture from a cloudless slope nearby. -> v2/assets/maps/caracas_clear.jpg (retouched, for the model on the table only)"""
import cv2, numpy as np, os
V = os.path.abspath(os.path.join(os.path.dirname(__file__), "..")) + "/assets/maps/"
a = cv2.imread(V + "caracas.jpg").astype(np.float32) / 255; h = cv2.resize(np.load(V + "caracas.npz")["h"].astype(np.float32), a.shape[1::-1]); g = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY); sat = (a.max(2) - a.min(2)) / np.maximum(a.max(2), 1e-3); land = h > 15
white = (g > .60) & (sat < .16) & land & (h > 950) | ((g > .74) & (sat < .12) & land); near = cv2.dilate(white.astype(np.uint8), np.ones((61, 61), np.uint8)) > 0; dark = (g < .085) & land & ((h > 700) | near)
m = cv2.morphologyEx((white | dark).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); n, lab, st, _c = cv2.connectedComponentsWithStats(m, connectivity=8); big = np.zeros_like(m)
for i in range(1, n): big[lab == i] = 1 if st[i, 4] > 24 else 0
m = cv2.dilate(big, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17))); k = 4; s = cv2.resize(a, None, fx=1 / k, fy=1 / k, interpolation=cv2.INTER_AREA); ms = (cv2.resize(m.astype(np.float32), s.shape[1::-1], interpolation=cv2.INTER_AREA) > .02).astype(np.uint8); low = cv2.inpaint((s * 255).astype(np.uint8), ms, 9, cv2.INPAINT_TELEA).astype(np.float32) / 255; low = cv2.resize(cv2.GaussianBlur(low, (0, 0), 1.2), a.shape[1::-1], interpolation=cv2.INTER_CUBIC)
det = a - cv2.GaussianBlur(a, (0, 0), 7); bad = m.astype(bool).copy(); D = np.zeros_like(a)
for dy, dx in ((110, 30), (-110, -40), (60, 220), (-60, -220), (190, 0), (0, 320), (-190, 90)):
    sh = np.roll(det, (dy, dx), (0, 1)); ok = bad & ~np.roll(m.astype(bool), (dy, dx), (0, 1)) & np.roll(land, (dy, dx), (0, 1)); D[ok] = sh[ok]; bad &= ~ok
f = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 3)[..., None]; f = np.clip(f * 1.6, 0, 1); o = a * (1 - f) + np.clip(low + D * .9, 0, 1) * f
cv2.imwrite(V + "caracas_clear.jpg", (np.clip(o, 0, 1) * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93]); print("retouched share", round(float(m.mean()), 3))
