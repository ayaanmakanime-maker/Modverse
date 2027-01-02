"""Key pictures and in-betweens of version 2: which pictures are rendered in full, and how the ones between them are made (inbetween.py).
usage: between2.py keys <names> | fill <names> [worker workers]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json, numpy as np, setview as SV, between as B, inbetween as IB
B.Scene = SV.Actor; R = B.R
def keys(s, px=30.0, pg=120.0, most=4):
    """key pictures: close together where his body or the fabric moves against itself, blinks or looks elsewhere. What the camera alone does (shift, turn, zoom of the whole figure) is followed exactly by the in-betweens and counts little"""
    sel = np.arange(0, len(s.q.v), 23); P = np.array([s.verts(i)[0][sel] / s.scale for i in range(s.n)]); c = np.zeros(s.n - 1)
    for i in range(s.n - 1):
        a, b = P[i], P[i + 1]; k = ((a > -40) & (a < [1120, 1960]) & np.isfinite(a).all(1, keepdims=True) & np.isfinite(b).all(1, keepdims=True)).all(1)
        if k.sum() < 30: continue
        a, b = a[k], b[k]; M = np.c_[a, np.ones(len(a))]; w = np.ones(len(a))
        for _ in range(4): W = np.sqrt(w)[:, None]; A = np.linalg.lstsq(M * W, b * W, rcond=None)[0]; r = np.linalg.norm(b - M @ A, axis=1); w = 1 / (1 + (r / max(np.median(r), .3)) ** 2)
        c[i] = np.percentile(r, 97) / px + np.percentile(np.linalg.norm(b - a, axis=1), 90) / pg
    g = np.linalg.norm(np.diff(s.d["gaze"][:, :2], axis=0), axis=1) / .012; lid = sum(np.abs(np.diff(s.sh[f"eye.{q}|{w}"])) for q in "LR" for w in ("close", "squint", "wide")) * .45; c = c + np.minimum(g, .35) + np.minimum(lid, .5); o = [0]; acc = 0
    for i in range(1, s.n):
        acc += c[i - 1]
        if i - o[-1] >= most or acc >= 1 or i == s.n - 1: o.append(i); acc = 0
    return o
if __name__ == "__main__":
    mode, N = sys.argv[1], sys.argv[2].split(","); tot = 0
    for nm in N:
        s = SV.Actor(nm)
        if mode == "keys":
            k = keys(s, px=float(os.environ.get("PX", 52)), pg=float(os.environ.get("PG", 180)), most=int(os.environ.get("MOST", 4))); j = s.job; j.update(frames=[int(i) for i in k], out=f"{R}/renders/cy/{nm}", blur=0, threads=4); json.dump(j, open(f"{R}/renders/perf/{nm}.json", "w"), indent=1); a = s.box[k]; mp = ((a[:, 2] - a[:, 0]) * (a[:, 3] - a[:, 1])).sum() / 1e6 * s.scale ** 2; tot += mp; print(nm, s.n, "pictures", len(k), "keys", f"{mp:.0f} Mpx", flush=True); continue
        w, ws = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (0, 1); K = s.job["frames"]; out = f"{R}/renders/nexus/{nm}"; cy = f"{R}/renders/cy/{nm}"
        S_ = list(zip(K, K[1:])); last = (None, None); bad = 0                # every worker takes one stretch of the shot, so that each key picture is prepared only once
        for a, b in S_[w * len(S_) // ws:(w + 1) * len(S_) // ws]:
            pa, pb = f"{cy}/{a:05d}.exr", f"{cy}/{b:05d}.exr"; todo = [i for i in range(a, b + (b == K[-1])) if not os.path.exists(f"{out}/{i:05d}.exr")]
            if not todo: continue
            if not (os.path.exists(pa) and os.path.exists(pb)): bad += len(todo); continue
            A = last[1] if last[0] == a else s.full(B.read(pa), a); C = s.full(B.read(pb), b); last = (b, C); IB.tidy(s, a - 1, b + 1)
            for i in todo:
                I = IB.key(s, i, A if i == a else C) if i in (a, b) else IB.fill(s, i, a, b, A, C); x0, y0, x1, y1 = [int(round(v * s.scale)) for v in s.box[i]]
                if x1 > x0 and y1 > y0: B.write(f"{out}/{i:05d}.exr", I[y0:y1, x0:x1])
        if bad: print(nm, "MISSING key pictures for", bad, "pictures", flush=True)
        print(nm, "filled", flush=True)
    if mode == "keys": print("total", f"{tot:.0f} Mpx")
