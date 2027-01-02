"""From a performance to pictures, version 2. An act is a short scene with its own camera and its own place; the same camera films the set and NEXUS.
    @camera("S02")  def _(t): return loc, look, lens, roll            (t: film seconds)
    @act("S02", a, b, set="clockhall", lights=[...])  def _(p, T, c): p.mocap(...); p.look(...); ...        (T(film time) -> time inside the act)
usage: acts2.py list | look <names> [cols] | export <names|all>      -> v2/renders/perf, cloth and plates orders; see v2/engine/run2.sh for the rest"""
import sys, os, json, math; H_ = os.path.dirname(os.path.abspath(__file__)); V2 = os.path.abspath(H_ + "/.."); ROOT = os.path.abspath(V2 + "/.."); os.environ.setdefault("TIMING", V2 + "/scripts/timing.json"); os.environ.setdefault("NXDIR", V2 + "/renders/nexus"); sys.path[:0] = [H_, ROOT + "/engine"]
import numpy as np, cv2
from film import W, E, LN, END, FPS
from cam import Cam, nrm, ss, s5, flow, drift, expo, spring
from act2 import Act, S
import skel2
V = lambda *a: np.array(a, float); ACTS, CAMS, SHOTSET = {}, {}, {}
LOUD = np.load(V2 + "/scripts/loud.npy") if os.path.exists(V2 + "/scripts/loud.npy") else None
def act(name, a, b, set=None, lights=None, scale=.75, spp=12, **o):
    def go(c): ACTS[name] = dict(name=name, a=a, b=b, set=set, lights=lights, scale=scale, spp=spp, make=c, **o); return c
    return go
def camera(name):
    def go(f): CAMS[name] = f; return f
    return go
def nfr(a, b): return int(math.ceil((b - a) * FPS - 1e-6)) + 1
def cams(name, n, a, W_=1080, H=1920):
    q = [CAMS[name](a + i / FPS) for i in range(n)]; return Cam(np.array([x[0] for x in q], float), np.array([x[1] for x in q], float), np.array([x[2] for x in q], float), np.array([x[3] if len(x) > 3 else 0.0 for x in q], float), W_, H)
def hand_on(p, hdir, palm, along=.098, out=.030): h, q = nrm(V(*hdir)), nrm(V(*palm)); q = nrm(q - h * (q @ h)); return np.asarray(p, float) - h * along - q * out
def said(a, b):
    """the words that are spoken between a and b, in act time, and their loudness"""
    w = [(x, u - a, v - a) for l in LN.values() for x, u, v in l["words"] if v > a - .4 and u < b]; n = nfr(a, b); i = int(round(a * FPS)); return w, (np.pad(LOUD, (0, n + 400))[max(i, 0):][:n] if LOUD is not None else None)
def build(name):
    A = ACTS[name]; n = nfr(A["a"], A["b"]); p = Act(n / FPS, seed=A.get("seed", sum(map(ord, name)) % 97)); p.film = A["a"] + p.t; c = cams(A.get("cam", name), p.n, A["a"]); p.speak(*said(A["a"], A["b"])); x = A["make"](p, lambda t: t - A["a"], c) or {}; D, X = p.solve(c); x = {**x, **p.held()}; return A, p, c, D, X, {k: np.asarray(v, np.float32) for k, v in x.items()}
_q = []
def quick():
    if not _q: from quick import Quick; _q.append(Quick())
    return _q[0]
def sheet(name, cols=10, every=None, size=(216, 384), count=20):
    """preview without Blender: -> v2/previews/act_<name>.jpg"""
    q = quick(); A, p, c, D, X, x = build(name); c2 = cams(A.get("cam", name), p.n, A["a"], *size); k = list(range(0, p.n, every or max(1, p.n // count))); o = []
    for i in k: im = q.draw(q.skin(D, X, i, {a: v[i] for a, v in p.shapes.items()}), c2, i, extra=solid(x, A, i))[0].copy(); cv2.putText(im, f"{A['a'] + i / FPS:.2f}", (4, 14), 0, .42, (255, 220, 60), 1); o.append(im)
    while len(o) % cols: o.append(o[0] * 0)
    os.makedirs(V2 + "/previews", exist_ok=True); f = f"{V2}/previews/act_{name}.jpg"; cv2.imwrite(f, np.concatenate([np.concatenate(o[i:i + cols], 1) for i in range(0, len(o), cols)], 0)[..., ::-1], [1, 86]); print(name, p.n, "pictures, standing foot slides at most", round(p.slide(), 1), "mm", f)
def solid(x, A, i):
    """his props as triangles for the quick preview"""
    from between import boxmesh, ballmesh
    V_, F_, C_, n = [], [], [], 0
    for nm, q in (A.get("props") or {}).items():
        if f"{nm}" and f"prop|{nm}|loc" not in x: continue
        on = x[f"prop|{nm}|on"][i] if f"prop|{nm}|on" in x else 1.0
        if on < .5: continue
        v, f = ballmesh(q["size"][0] / 2) if q.get("kind") == "ball" else boxmesh(q["size"], q.get("center", (0, 0, 0))); V_.append(x[f"prop|{nm}|loc"][i] + v @ S.q2m(x[f"prop|{nm}|q"][i].astype(float)).T); F_.append(f + n); C_.append(np.tile(np.array([.2, .95, 1.0], np.float32), (len(v), 1))); n += len(v)
    return (np.concatenate(V_).astype(np.float32), np.concatenate(F_), np.concatenate(C_)) if V_ else None
def strip(names, count=10, size=(162, 288), out=None):
    """one row of small pictures per performance"""
    q = quick(); rows = []
    for name in names:
        A, p, c, D, X, x = build(name); c2 = cams(A.get("cam", name), p.n, A["a"], *size); o = []
        for i in np.linspace(0, p.n - 1, count).astype(int): im = q.draw(q.skin(D, X, i, {a: v[i] for a, v in p.shapes.items()}), c2, i, extra=solid(x, A, i))[0].copy(); cv2.putText(im, f"{name} {A['a'] + i / FPS:.1f}", (3, 11), 0, .34, (255, 220, 60), 1); o.append(im)
        r = p.P["root"]; print(name, p.n, "slide", round(p.slide(), 1), "mm  walks", np.round(r[-1] - r[0], 2), flush=True); rows.append(np.concatenate(o, 1))
    cv2.imwrite(out or V2 + "/previews/strip.jpg", np.concatenate(rows, 0)[..., ::-1], [1, 86])
def boxes(q, p, c, D, X, pad=42, step=20, A=None, x=None):
    o = np.zeros((p.n, 4), int)
    for i in range(p.n):
        v = q.skin(D, X, i, {a: s_[i] for a, s_ in p.shapes.items()}); e = solid(x, A, i) if A is not None else None; v = v if e is None else np.concatenate([v, e[0]]); P, Z = c.project(v, i); m = Z > .05
        if not m.any(): continue
        a, b = P[m].min(0) - pad, P[m].max(0) + pad; a = np.clip(np.floor(a / step) * step, 0, [1080, 1920]); b = np.clip(np.ceil(b / step) * step, 0, [1080, 1920]); o[i] = [a[0], a[1], b[0], b[1]] if b[0] > a[0] and b[1] > a[1] else [0, 0, 0, 0]
    return o
def export(name):
    q = quick(); A, p, c, D, X, x = build(name); d = V2 + "/renders"; [os.makedirs(f"{d}/{k}", exist_ok=True) for k in ("perf", "cy/" + name, "nexus/" + name, "cloth/" + name)]; f = f"{d}/perf/{name}.npz"; p.save(f, c, **x); b = boxes(q, p, c, D, X, A=A, x=x); np.savez(f"{d}/nexus/{name}/box.npz", b=b); L = A["lights"](p, c) if callable(A["lights"]) else A["lights"]
    j = dict(perf=f, out=f"{d}/cy/{name}", lights=L or "film", scale=A["scale"], spp=A["spp"], boxes=f"{d}/nexus/{name}/box.npz", tag=name, props=A.get("props"), cache=f"{d}/cloth/{name}", world=A.get("world", (.006, .007, .010)), floor=A.get("floor", False)); json.dump(j, open(f"{d}/perf/{name}.json", "w"), indent=1); print(name, p.n, "pictures, foot slide", round(p.slide(), 1), "mm, touch", round(p.touch(), 1), "mm")
