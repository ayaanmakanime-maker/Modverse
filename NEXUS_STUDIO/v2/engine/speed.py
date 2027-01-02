"""How fast hands, elbows, knees and head move, and where a joint jumps (sudden change of speed). usage: speed.py <names|all>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import numpy as np, glob, json, setview as SV
V2 = os.path.abspath(os.path.dirname(os.path.abspath(__file__)) + "/.."); N = sorted(os.path.basename(p)[:-4] for p in glob.glob(V2 + "/renders/perf/*.npz")) if sys.argv[1] == "all" else sys.argv[1].split(",")
for n in N:
    a = SV.Actor(n); D, X = a.bones; o = []; t0 = None
    for nm, j in (("handR", "hand.R"), ("handL", "hand.L"), ("elbowR", "fore.R"), ("elbowL", "fore.L"), ("kneeR", "shin.R"), ("kneeL", "shin.L"), ("head", "head"), ("hips", "hips")):
        if j not in X: continue
        p = np.asarray(X[j]).astype(float).reshape(len(X[j]), -1)[:, -3:]; v = np.diff(p, axis=0) * 30; sp = np.linalg.norm(v, axis=1); ac = np.linalg.norm(np.diff(v, axis=0), axis=1); i, k = int(sp.argmax()), int(ac.argmax()); o.append(f"{nm} {sp[i]:.1f} m/s @{i} jump {ac[k]:.1f} @{k}")
    print(n.ljust(5), " | ".join(o))
