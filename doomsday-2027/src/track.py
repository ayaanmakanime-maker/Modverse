"""Where Doom's eyes are in every frame. One frame per clip is marked by hand in data/faces.json (x, y = bridge of the nose between the eyes, d = distance eyes to mouth, r = tilt in degrees, in pixels of
renders/cf); the rest is tracked from there with optical flow and a similarity fit.   python src/track.py   -> data/tracks.json"""
import cv2, numpy as np, json, glob, os, sys, math
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); FA = json.load(open(f"{ROOT}/data/faces.json")); out = json.load(open(f"{ROOT}/data/tracks.json")) if os.path.exists(f"{ROOT}/data/tracks.json") else {}
def rd(p): g = cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2GRAY); s = 480 / g.shape[0]; g = cv2.resize(g, None, fx=s, fy=s, interpolation=cv2.INTER_AREA); return cv2.createCLAHE(3.0, (6, 6)).apply(g), s
for n, a in FA.items():
    if n == "_": continue
    if len(sys.argv) > 1 and n not in sys.argv[1:]: continue
    L = sorted(glob.glob(f"{ROOT}/renders/cf/{n}/*.jpg")); K = [int(os.path.basename(p)[:5]) for p in L]
    if not L: print("no pictures yet:", n); continue
    i0 = int(np.argmin([abs(k - a["k"]) for k in K])); T = {K[i0]: [a["x"], a["y"], a["d"], a.get("r", 0.0)]}; T.update({k: T[K[i0]] for k in K} if a.get("still") else {})
    if len(L) > 1 and not a.get("still"):
        for st in (1, -1):
            i = i0; A, s = rd(L[i]); x, y, d, r = T[K[i0]]
            while 0 <= i + st < len(L):
                B, _ = rd(L[i + st]); m = np.zeros_like(A); R = a.get("rad", 1.25) * d * s; cv2.circle(m, (int(x * s), int((y + .35 * d) * s)), int(max(24, R)), 255, -1); p = cv2.goodFeaturesToTrack(A, 160, .01, 5, mask=m); M = None
                if p is not None and len(p) >= 6:
                    q, ok, _ = cv2.calcOpticalFlowPyrLK(A, B, p, None, winSize=(27, 27), maxLevel=4); q2, ok2, _ = cv2.calcOpticalFlowPyrLK(B, A, q, None, winSize=(27, 27), maxLevel=4); g = (ok.ravel() == 1) & (ok2.ravel() == 1) & (np.abs(p - q2).reshape(-1, 2).max(1) < 1.5)
                    if g.sum() >= 6: M, inl = cv2.estimateAffinePartial2D(p[g], q[g], method=cv2.RANSAC, ransacReprojThreshold=2.0)
                if M is not None:
                    v = M @ np.array([x * s, y * s, 1]); k = float(np.hypot(M[0, 0], M[1, 0])); dr = math.degrees(math.atan2(M[1, 0], M[0, 0]))
                    if .85 < k < 1.18 and abs(dr) < 8: x, y, d, r = float(v[0] / s), float(v[1] / s), d * k, r + dr
                i += st; T[K[i]] = [x, y, d, r]; A = B
    ks = sorted(T); V = np.array([T[k] for k in ks]); 
    if len(ks) > 5: w = np.array([1, 2, 3, 2, 1.]) / 9; P = np.pad(V, ((2, 2), (0, 0)), "edge"); V = np.stack([np.convolve(P[:, c], w, "valid") for c in range(4)], 1)
    out[n] = {str(k): [round(float(q), 2) for q in v] for k, v in zip(ks, V)}; print(n, len(ks), "first", out[n][str(ks[0])], "last", out[n][str(ks[-1])])
json.dump(out, open(f"{ROOT}/data/tracks.json", "w"))
