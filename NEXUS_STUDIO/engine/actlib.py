"""Tools for writing performances: an act is a short scene with its own camera; it can be previewed, and exported for Cycles. Used by acts.py (episode 001), character/showcase.py and engine/episode.py."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from film import *; from perform import Perf; import skel as S
from cam import Cam, nrm
def V(*a): return np.array(a, float)
ACTS = {}
def act(name, a, b, rig="film", scale=.75, spp=12, **o):
    def go(c): ACTS[name] = dict(name=name, a=a, b=b, rig=rig, scale=scale, spp=spp, make=c, **o); return c
    return go
CAMS = {}
def camera(name):
    def go(f): CAMS[name] = f; return f
    return go
def mix(a, b, e): return np.asarray(a, float) * (1 - e) + np.asarray(b, float) * e
def zt(t, a, b): return float(np.clip((t - a) / (b - a), 0, 1))
def hand_on(p, hdir, palm, along=.098, out=.030):
    """wrist place so that the middle of the closed hand is at p"""
    h, q = nrm(V(*hdir)), nrm(V(*palm)); q = nrm(q - h * (q @ h)); return np.asarray(p, float) - h * along - q * out
# ------------------------------------------------------------------ from an act to pictures
def cams(name, n, a, W_=1080, H=1920, off=0.0):
    c = [CAMS[name](a + off + i / FPS) for i in range(n)]; return Cam(np.array([q[0] for q in c]), np.array([q[1] for q in c]), np.array([q[2] for q in c]), 0.0, W_, H)
def build(name):
    A = ACTS[name]; n = int(math.ceil((A["b"] - A["a"]) * FPS - 1e-6)) + 1; p = Perf(n / FPS, seed=sum(map(ord, name)) % 97 if name not in ("S02", "S03") else 11); p.film = A["a"] + p.t; c = cams(name, p.n, A["a"]); x = A["make"](p, lambda t: t - A["a"], c) or {}; D, X = p.solve(c); return A, p, c, D, X, {k: np.asarray(v, np.float32) for k, v in x.items()}
def preview(name, q=None, every=None, cols=8, size=(216, 384)):
    from quick import Quick; import PIL.Image as I; q = q or Quick(); A, p, c, D, X, x = build(name); c2 = cams(name, p.n, A["a"], *size); k = list(range(0, p.n, every or max(1, p.n // 15))); o = []
    for i in k:
        im = q.draw(q.skin(D, X, i, {a: v[i] for a, v in p.shapes.items()}), c2, i)[0].copy(); cv2.putText(im, f"{A['a'] + i / FPS:.2f}", (4, 14), 0, .42, (255, 220, 60), 1)
        for nm, pr in (A.get("props") or {}).items():
            L_, Q_ = x[f"prop|{nm}|loc"][i], S.q2m(x[f"prop|{nm}|q"][i]); w, t, h = pr["size"]; ce = pr.get("center", (0, 0, 0)); cs = [L_ + Q_ @ V(ce[0] + a * w / 2, ce[1] + b * t / 2, ce[2] + d * h / 2) for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)]; P, Z = c2.project(np.array(cs), i)
            if (Z > .05).all() and x.get(f"prop|{nm}|on", np.ones(p.n))[i] > .5: [cv2.line(im, tuple(int(v) for v in P[a]), tuple(int(v) for v in P[b]), (255, 60, 60), 1) for a in range(8) for b in range(a) if bin(a ^ b).count("1") == 1]
        o.append(im)
    while len(o) % cols: o.append(o[0] * 0)
    os.makedirs(R + "/previews/work", exist_ok=True); I.fromarray(np.concatenate([np.concatenate(o[i:i + cols], 1) for i in range(0, len(o), cols)], 0)).save(f"{R}/previews/work/act_{name}.jpg", quality=88); return q
def boxes(q, p, c, D, X, pad=26, step=20):
    """the part of the picture that NEXUS fills, per frame (multiples of 20 px), so that only this part is computed"""
    o = np.zeros((p.n, 4), int)
    for i in range(p.n):
        v = q.skin(D, X, i, {a: s_[i] for a, s_ in p.shapes.items()}); P, Z = c.project(v, i); m = Z > .05
        if not m.any(): continue
        a, b = P[m].min(0) - pad, P[m].max(0) + pad; a = np.clip(np.floor(a / step) * step, 0, [1080, 1920]); b = np.clip(np.ceil(b / step) * step, 0, [1080, 1920]); o[i] = [a[0], a[1], b[0], b[1]] if b[0] > a[0] and b[1] > a[1] else [0, 0, 0, 0]
    return o
def export(name, scale=None, spp=None, q=None):
    from quick import Quick; q = q or Quick(); A, p, c, D, X, x = build(name); os.makedirs(R + "/renders/perf", exist_ok=True); os.makedirs(f"{NXDIR}/{name}", exist_ok=True); f = f"{R}/renders/perf/{name}.npz"; p.save(f, c, **x); b = boxes(q, p, c, D, X)
    for nm, pr in (A.get("props") or {}).items():
        if pr.get("holdout"): continue
        w, t, h = pr["size"]; ce = pr.get("center", (0, 0, 0))
        for i in range(p.n):
            if x.get(f"prop|{nm}|on", np.ones(p.n))[i] < .5: continue
            M = S.q2m(x[f"prop|{nm}|q"][i]); u_ = np.linspace(-1, 1, 21); pts = np.array([x[f"prop|{nm}|loc"][i] + M @ V(ce[0] + a_ * w / 2 * ss_, ce[1], ce[2] + d_ * h / 2 * tt_) for a_, d_, ss_, tt_ in [(1, 1, s1, s2) for s1 in u_ for s2 in (-1, 1)] + [(1, 1, s2, s1) for s1 in u_ for s2 in (-1, 1)]]); P, Z = c.project(pts, i); m = (Z > .05)
            if not m.any(): continue
            lo = np.clip(np.floor((P[m].min(0) - 24) / 20) * 20, 0, [1080, 1920]); hi = np.clip(np.ceil((P[m].max(0) + 24) / 20) * 20, 0, [1080, 1920]); b[i] = [min(b[i][0], lo[0]), min(b[i][1], lo[1]), max(b[i][2], hi[0]), max(b[i][3], hi[1])]
    np.savez(f"{NXDIR}/{name}/box.npz", b=b); j = dict(perf=f, out=f"{NXDIR}/{name}", lights=A["rig"], scale=scale or A["scale"], spp=spp or A["spp"], boxes=f"{NXDIR}/{name}/box.npz", tag=name, props=A.get("props")); json.dump(j, open(f"{R}/renders/perf/{name}.json", "w"), indent=1); print(name, p.n, "frames", "area", round(float(((b[:, 2] - b[:, 0]) * (b[:, 3] - b[:, 1])).mean() / 1080 / 1920), 2), flush=True); return q
def main(argv):
    m = argv[1]; N = list(ACTS) if len(argv) < 3 or argv[2] == "all" else argv[2].split(",")
    if m == "list": [print(k, round(v["a"], 2), round(v["b"], 2), round(v["b"] - v["a"], 2)) for k, v in ACTS.items()]; print("total", round(sum(v["b"] - v["a"] for v in ACTS.values()), 1), "s")
    else:
        q = None
        for k in N: q = preview(k, q) if m == "preview" else export(k, float(argv[3]) if len(argv) > 3 else None, int(argv[4]) if len(argv) > 4 else None, q)
