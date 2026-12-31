"""EXR frames -> one contact sheet (quick filmic look).  peek.py out.jpg [--h 700] a.exr b.exr ..."""
import sys, os, numpy as np; sys.path.insert(0, os.path.dirname(__file__)); import exr, cv2
a = sys.argv[1:]; out = a.pop(0); h = 700
if a[0] == "--h": a.pop(0); h = int(a.pop(0))
R = []
for p in a:
    x = exr.read(p); c = np.clip(x[..., :3], 0, None); c = c + cv2.GaussianBlur(np.clip(c - .8, 0, 30), (0, 0), c.shape[1] / 60) * .35; c = np.clip((c * (2.51 * c + .03)) / (c * (2.43 * c + .59) + .14), 0, 1) ** (1 / 2.2); c = cv2.resize(c, (int(h * c.shape[1] / c.shape[0]), h), interpolation=cv2.INTER_AREA); c = (c[..., ::-1] * 255).astype(np.uint8).copy(); cv2.putText(c, "/".join(p.split("/")[-2:])[:-4], (6, 18), 0, .5, (255, 255, 255), 1, cv2.LINE_AA); R.append(c)
cv2.imwrite(out, np.concatenate(R, 1), [cv2.IMWRITE_JPEG_QUALITY, 90])
