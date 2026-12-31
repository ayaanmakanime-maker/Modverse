"""Cut-outs of Doom, so that words and light can stand behind him: GrabCut from a rough outline, frame by frame.   python src/matte.py walk begin ...  -> renders/cf/<name>_m/*.png"""
import cv2, numpy as np, json, glob, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); J = json.load(open(f"{ROOT}/data/mattes.json"))
for n in sys.argv[1:]:
    a = J[n]; L = [p for p in sorted(glob.glob(f"{ROOT}/renders/cf/{n}/*.jpg")) if "k" not in a or a["k"][0] <= int(os.path.basename(p)[:5]) <= a["k"][1]]; d = f"{ROOT}/renders/cf/{n}_m"; os.makedirs(d, exist_ok=True); prev = None
    for p in L:
        f = cv2.imread(p); H, W = f.shape[:2]; s = a.get("h", 360) / H; q = cv2.resize(f, None, fx=s, fy=s, interpolation=cv2.INTER_AREA); q = cv2.convertScaleAbs(np.clip((q / 255.) ** a.get("gam", .6) * 255, 0, 255)); h, w = q.shape[:2]; m = np.full((h, w), cv2.GC_BGD, np.uint8); P = lambda pts: (np.array(pts) * [w, h]).astype(np.int32)
        cv2.fillPoly(m, [P(a["may"])], int(cv2.GC_PR_BGD)); cv2.fillPoly(m, [P(a["likely"])], int(cv2.GC_PR_FGD)); [cv2.fillPoly(m, [P(z)], int(cv2.GC_FGD)) for z in a["sure"]]
        if prev is not None: e = cv2.erode(prev, np.ones((9, 9), np.uint8)); g = cv2.dilate(prev, np.ones((13, 13), np.uint8)); m[(e > 0) & (m != cv2.GC_BGD)] = cv2.GC_PR_FGD; m[(g == 0) & (m == cv2.GC_PR_FGD)] = cv2.GC_PR_BGD
        b, g_ = np.zeros((1, 65)), np.zeros((1, 65)); cv2.grabCut(q, m, None, b, g_, a.get("it", 4), cv2.GC_INIT_WITH_MASK); o = ((m == 1) | (m == 3)).astype(np.uint8); o = cv2.morphologyEx(o, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); c, lb, st, _ = cv2.connectedComponentsWithStats(o)
        if c > 1: o = (lb == 1 + int(np.argmax(st[1:, 4]))).astype(np.uint8)
        o = cv2.morphologyEx(o, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8)); prev = o; z = cv2.GaussianBlur(cv2.resize(o.astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC), (0, 0), a.get("soft", 4)); z = np.clip((z - .35) / .45, 0, 1); cv2.imwrite(f"{d}/{os.path.basename(p)[:-4]}.png", (z * 255).astype(np.uint8))
    print(n, len(L), "cut-outs")
