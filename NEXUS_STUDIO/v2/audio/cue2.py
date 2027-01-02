"""What the performance itself tells the sound: when his feet touch the ground, how fast his arms and body move, how far he is from the camera.
move(act) -> dict(steps=[(film time, side, strength, distance, side of the picture)], cloth=[(film time, length, strength)], dist)"""
import sys, os, json, numpy as np
V2 = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); ROOT = os.path.abspath(V2 + "/.."); os.environ.setdefault("TIMING", V2 + "/scripts/timing.json"); sys.path[:0] = [V2 + "/engine", ROOT + "/audio", ROOT + "/engine"]
FPS = 30; _C = V2 + "/renders/moves.json"
def measure(names):
    import actlib2 as L2, acts2, setview as SV
    from cam import Cam
    o = {}
    for n in names:
        a = SV.Actor(n); D, X = a.bones; t0 = L2.ACTS[n]["a"]; N = a.n; cam = a.cam; P = lambda b: np.asarray(X[b], float)
        ax = P("chest"); q, z = cam.project(ax[:, None] if False else ax.mean(0)[None], 0); loc = np.asarray(cam.loc); loc = loc if len(loc) == N else np.repeat(loc[:1], N, 0); dist = np.linalg.norm(ax - loc, axis=1); st = []
        for sd, k in ((".L", 1), (".R", -1)):
            f = P("foot" + sd); v = np.r_[0, np.linalg.norm(np.diff(f[:, :2], axis=0), axis=1)] * FPS; h = f[:, 2]; fast = v > .45; i = 1
            while i < N:
                if fast[i - 1] and not fast[i] and v[max(i - 8, 0):i].max() > .8: st.append([round(t0 + (i - 1.0) / FPS, 3), k, round(float(min(1, v[max(i - 8, 0):i].max() / 2.2)), 2), round(float(dist[i]), 2)])
                i += 1
        hd = np.stack([P("hand.L") - ax, P("hand.R") - ax], 1); s_ = np.r_[np.zeros((1, 2)), np.linalg.norm(np.diff(hd, axis=0), axis=2)] * FPS; tr = np.r_[0, np.linalg.norm(np.diff(ax, axis=0), axis=1)] * FPS; w = np.maximum(s_.max(1), tr * .9); w = np.convolve(np.pad(w, 2, "edge"), np.ones(5) / 5, "valid"); cl = []; i = 0
        while i < N:
            if w[i] > .55:
                j = i
                while j < N and w[j] > .38: j += 1
                cl.append([round(t0 + i / FPS - .03, 3), round((j - i) / FPS + .08, 3), round(float(min(1, w[i:j].max() / 2.6)), 2)]); i = j
            i += 1
        o[n] = dict(steps=sorted(st), cloth=cl, dist=round(float(np.median(dist)), 2)); print(n, len(st), "steps", len(cl), "cloth", flush=True)
    return o
def move(): return json.load(open(_C)) if os.path.exists(_C) else {}
if __name__ == "__main__":
    os.chdir(ROOT); import acts2, actlib2 as L2; names = sys.argv[1].split(",") if len(sys.argv) > 1 and sys.argv[1] != "all" else [n for n in L2.ACTS if os.path.exists(f"{V2}/renders/perf/{n}.json")]; d = move(); d.update(measure(names)); json.dump(d, open(_C, "w"), indent=0)
