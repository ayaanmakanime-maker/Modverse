"""The split-mask cartoon: the edges of the small picture cut its lightning off, so on a tall screen the bolt would end in mid-air.
This follows the bolt through every drawing (renders/v3/bolt.json, from which smooth.py lets it run on to the top and bottom of the screen) and wipes its stumps out of the painted surroundings.
   python src/bolt.py          run once, after extend.py          (untouched surroundings stay in renders/v3/ext_raw)"""
import json, os, shutil, sys, cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import smooth as M
n = "a_split"; c = M.src(n); K = np.arange(0, .461, .02); RAW, EXT = f"{M.V3}/ext_raw/{n}", f"{M.V3}/ext/{n}"
def run(row, near):
    """the bright cream-coloured stretch of a picture row that lies nearest to where the bolt was in the row before"""
    m = (row[:, 2] > 215) & (row[:, 1] > 205) & (row[:, 0] > 95); d = np.diff(np.r_[0, m.astype(int), 0]); a, b = np.where(d == 1)[0], np.where(d == -1)[0]
    if not len(a): return None
    k = [(q - p) - (.35 * abs((p + q) / 2 - near) if near else 0) for p, q in zip(a, b)]; i = int(np.argmax(k)); return ((a[i] + b[i]) / 2, b[i] - a[i]) if b[i] - a[i] > 2 and k[i] > -25 else None
def follow(im, up):
    h, w = im.shape[:2]; X, B, Q, near = [], [], [], None
    for k in K:
        y = int(round(3 + k * h)); r = run(im[y if up else h - 1 - y], near)
        if r is None:
            if not Q or k - Q[-1] > .05: break   # thin places may be skipped
            continue
        near = r[0]; Q.append(k); X.append(r[0] / w); B.append(min(r[1] / w, .026))
    k = K[K <= (Q[-1] if Q else 0) + 1e-6]; return dict(x=np.interp(k, Q, X).tolist(), w=np.interp(k, Q, B).tolist()) if len(k) >= 6 else None
out = {"top": [], "bottom": []}
for i in range(c.n_):
    im = cv2.GaussianBlur(cv2.imread(c.path(i)), (0, 0), 1.5)
    for side in out: out[side].append(follow(im, side == "top"))
json.dump(dict(step=.02, **out), open(f"{M.V3}/bolt.json", "w")); print("drawings with a bolt at the top", [i for i, p in enumerate(out["top"]) if p], "at the bottom", [i for i, p in enumerate(out["bottom"]) if p])
if not os.path.isdir(RAW): shutil.copytree(EXT, RAW)
hh = round(640 / c.asp); t = int(round(hh * .40))
for f in sorted(x for x in os.listdir(RAW) if len(x) == 9):
    E = cv2.imread(f"{RAW}/{f}"); i = c.fr.index(int(f[:5])); H = E.shape[0]; m = np.zeros(E.shape[:2], np.uint8); z = int(.10 * hh); hot = ((E[..., 2] > 62) & (E[..., 1] > 50)).astype(np.uint8)
    for side, (y0, y1) in dict(top=(0, t + z), bottom=(t + hh - z, H)).items():   # a little way into the picture too: that strip shows through the soft seam
        p = out[side][i]
        if p: x = int(p["x"][0] * 640); a, b = (x - 60, x + 110) if side == "top" else (x - 120, x + 70); m[y0:y1, max(0, a):b] = hot[y0:y1, max(0, a):b]
    if m.any(): m = cv2.dilate(m, np.ones((19, 19), np.uint8)); m[t + 2 * z:t + hh - 2 * z] = 0; g = cv2.inpaint(E, m, 6, cv2.INPAINT_TELEA); s = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 3)[..., None]; g = cv2.GaussianBlur(g, (0, 0), 3) * s + g * (1 - s); E = g.clip(0, 255).astype(np.uint8)
    cv2.imwrite(f"{EXT}/{f}", E, [1, 95])
