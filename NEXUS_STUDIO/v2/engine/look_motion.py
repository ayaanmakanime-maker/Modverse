"""Quick look at recorded clips on NEXUS. usage: look_motion.py <clip> <out.jpg> [pictures per second] [seconds from] [to] [side view]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2, mocap as MC, skel2 as S
from quick import Quick
from cam import Cam
def sheet(name, out, rate=2.0, a=0.0, b=None, size=(150, 250), cols=12, views=(0,), fix=False):
    C = MC.clip(name); n = len(C["hip"]); b = min(b or 1e9, (n - 1) / C["fps"]); t = np.arange(a, b, 1 / rate); o = MC.sample(name, t); P = MC.to_P(o); D, X = S.solve(P); q = Quick(); W, H = size; im = []
    for i in range(len(t)):
        V_ = q.skin(D, X, i); r = P["root"][i] * 0 if fix else P["root"][i]; row = []
        for v in views: d = S.V(np.sin(np.radians(v)), -np.cos(np.radians(v)), 0); c = Cam(r + d * 4.3 + [0, 0, 1.25], r + S.V(0, 0, .95), 50, 0, W, H); g = q.draw(V_, c, 0)[0].copy(); cv2.putText(g, f"{t[i]:.1f}", (3, 12), 0, .38, (255, 220, 60), 1); row.append(g)
        im.append(np.vstack(row))
    while len(im) % cols: im.append(im[0] * 0)
    cv2.imwrite(out, np.vstack([np.hstack(im[i:i + cols]) for i in range(0, len(im), cols)])[..., ::-1], [1, 88]); print(name, n, out)
if __name__ == "__main__":
    a = sys.argv; sheet(a[1], a[2], float(a[3]) if len(a) > 3 else 2, float(a[4]) if len(a) > 4 else 0, float(a[5]) if len(a) > 5 else None, views=(0, 90) if len(a) > 6 else (0,))
