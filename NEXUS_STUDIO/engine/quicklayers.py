"""Fast stand-in layers of NEXUS for the animatic (simple shading, no cloth fibres, seconds instead of hours).
usage: quicklayers.py <names|all> [scale]  -> renders/quick/<name>/<frame>.exr ; then run make.py with NXDIR=renders/quick"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from actlib import *; import importlib; importlib.import_module("episode" if os.environ.get("CHAPTERS") == "episode" else "acts"); from quick import Quick; from between import write, boxmesh, ballmesh
def run(name, q, k=.3):
    a, p, c, D, X, x = build(name); W_, H_ = int(1080 * k), int(1920 * k); c2 = cams(name, p.n, a["a"], W_, H_); out = f"{os.environ.get('NXDIR') or R + '/renders/quick'}/{name}"; os.makedirs(out, exist_ok=True); b = boxes(q, p, c, D, X)
    for i in range(p.n):
        ex = []
        for nm, pr in (a.get("props") or {}).items():
            if pr.get("holdout") or x.get(f"prop|{nm}|on", np.ones(p.n))[i] < .5: continue
            m = ballmesh(pr["size"][0] / 2) if pr.get("kind") == "ball" else boxmesh(pr["size"], pr.get("center", (0, 0, 0))); L_, Q_ = x[f"prop|{nm}|loc"][i], S.q2m(x[f"prop|{nm}|q"][i]); v = L_ + m[0] @ Q_.T; ex.append((v, m[1]))
        extra = None
        if ex: n = np.cumsum([0] + [len(v) for v, f in ex]); extra = (np.concatenate([v for v, f in ex]), np.concatenate([f + o for (v, f), o in zip(ex, n)]), np.tile(np.array([[.9, .03, .05]]), (n[-1] if len(q.c) == len(q.v) else sum(len(f) for v, f in ex), 1)))
        im, z = q.draw(q.skin(D, X, i, {s: v[i] for s, v in p.shapes.items()}), c2, i, floor=False, extra=extra); al = (z < 1e8).astype(np.float32); al = cv2.GaussianBlur(al, (3, 3), .6); rgb = (im / 255.0).astype(np.float32) ** 2.2 * 1.3 * al[..., None]; x0, y0, x1, y1 = b[i]
        if nm_ := (x1 <= x0): b[i] = [0, 0, 20, 20]; x0, y0, x1, y1 = b[i]
        cr = np.dstack([rgb, al])[int(y0 * k):max(int(y1 * k), int(y0 * k) + 2), int(x0 * k):max(int(x1 * k), int(x0 * k) + 2)]; write(f"{out}/{i:05d}.exr", cr)
    np.savez(f"{out}/box.npz", b=b); print(name, p.n, flush=True)
if __name__ == "__main__":
    q = Quick(); [run(n, q, float(sys.argv[2]) if len(sys.argv) > 2 else .3) for n in (list(ACTS) if sys.argv[1] == "all" else sys.argv[1].split(","))]
