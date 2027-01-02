"""Key pictures and in-betweens of version 2 (same method as engine/between.py, but with the simulated hoodie and more real pictures).
usage: between2.py keys <names> | fill <names> [worker workers]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json, numpy as np, setview as SV, between as B
B.Scene = SV.Actor; R = B.R
if __name__ == "__main__":
    mode, N = sys.argv[1], sys.argv[2].split(","); tot = 0
    for nm in N:
        s = SV.Actor(nm)
        if mode == "keys":
            k = B.keys(s, px=float(os.environ.get("PX", 26)), most=int(os.environ.get("MOST", 3))); j = s.job; j.update(frames=[int(i) for i in k], out=f"{R}/renders/cy/{nm}", blur=0, threads=4); json.dump(j, open(f"{R}/renders/perf/{nm}.json", "w"), indent=1); a = s.box[k]; mp = ((a[:, 2] - a[:, 0]) * (a[:, 3] - a[:, 1])).sum() / 1e6 * s.scale ** 2; tot += mp; print(nm, s.n, "pictures", len(k), "keys", f"{mp:.0f} Mpx", flush=True); continue
        w, ws = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (0, 1); K = s.job["frames"]; out = f"{R}/renders/nexus/{nm}"; cy = f"{R}/renders/cy/{nm}"
        for j, (a, b) in enumerate(zip(K, K[1:])):
            pa, pb = f"{cy}/{a:05d}.exr", f"{cy}/{b:05d}.exr"
            if j % ws != w or not (os.path.exists(pa) and os.path.exists(pb)): continue
            todo = [i for i in range(a, b) if not os.path.exists(f"{out}/{i:05d}.exr")] + ([b] if b == K[-1] and not os.path.exists(f"{out}/{b:05d}.exr") else [])
            if not todo: continue
            A, C = s.full(B.read(pa), a), s.full(B.read(pb), b)
            for i in todo:
                I = A if i == a else C if i == b else s.fill(i, a, b, A, C); I = B.mblur(s, I, i); x0, y0, x1, y1 = [int(round(v * s.scale)) for v in s.box[i]]
                if x1 > x0 and y1 > y0: B.write(f"{out}/{i:05d}.exr", I[y0:y1, x0:x1])
        print(nm, "filled", flush=True)
    if mode == "keys": print("total", f"{tot:.0f} Mpx")
