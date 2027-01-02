"""Renders NEXUS for version 2: the program of version 1 (engine/nexus_render.py, unchanged) with quicker settings. Measured on a close picture of act S11 (1080 x 1480 points, film level 0 to 255):
12 samples with the light tree: 51 processor seconds, mean noise 1.08; 8 samples without it: 29 processor seconds, mean noise 1.27, same brightness to .07. One bounce is enough because the materials never
use more than one diffuse and one glossy bounce. usage (Blender Python): render2.py job.json"""
import sys, os, json; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.abspath(H_ + "/../../engine"))
import bpy, numpy as np, nexus_render as NR
def scene(j):
    s = NR.scene(min(j.get("spp", 8), 8), j.get("scale", 1.0), j.get("blur", .5), threads=j.get("threads", 4)); c = s.cycles; c.adaptive_min_samples = 4; c.use_light_tree = False; c.max_bounces = 1; return s
def tablets(P):
    """props with form "tablet" become a real film-coated tablet: oval outline (length x, width y), domed on both sides, with a narrow straight rim. The plain box of version 1 stays the stand-in for moves and shadows"""
    for nm, q in (P or {}).items():
        if q.get("form") != "tablet": continue
        w, t, h = np.array(q["size"], float) / 2; A = np.linspace(0, 2 * np.pi, 96, endpoint=False); e = 2 / 2.25; X = w * np.sign(np.cos(A)) * abs(np.cos(A)) ** e; Y = t * np.sign(np.sin(A)) * abs(np.sin(A)) ** e; r = np.sin(np.linspace(0, np.pi / 2, 16))[1:]; rim = .30 * h
        up = [np.stack([X * k, Y * k, np.full(96, rim + (h - rim) * (1 - k ** 2.2) ** .82)], 1) for k in r]; v = np.concatenate([[[0, 0, h]]] + up + [u * [1, 1, -1] for u in up[::-1]] + [[[0, 0, -h]]]); v = v + np.array(q.get("center", (0, 0, 0)), float); m = 2 * len(r); i = np.arange(96); j = (i + 1) % 96
        f = [(0, 1 + a, 1 + b) for a, b in zip(i, j)] + [(1 + 96 * g + a, 1 + 96 * (g + 1) + a, 1 + 96 * (g + 1) + b, 1 + 96 * g + b) for g in range(m - 1) for a, b in zip(i, j)] + [(len(v) - 1, 1 + 96 * (m - 1) + b, 1 + 96 * (m - 1) + a) for a, b in zip(i, j)]
        o = bpy.data.objects[nm]; mat = o.data.materials[0]; d = bpy.data.meshes.new(nm + " tablet"); d.from_pydata([tuple(x) for x in v], [], [tuple(int(x) for x in y) for y in f]); d.polygons.foreach_set("use_smooth", [True] * len(d.polygons)); d.update(); d.materials.append(mat); o.data = d; [o.modifiers.remove(x) for x in list(o.modifiers)]
if __name__ == "__main__":
    J = json.load(open(sys.argv[1])); J = J if isinstance(J, list) else [J]
    for j in J:
        d = np.load(j["perf"]); s = scene(j); NR.play(s, d, j.get("cache")); L = j.get("lights", "portrait"); NR.lights(s, NR.RIG[L] if isinstance(L, str) else L, d, j.get("world", (.006, .007, .010))); NR.props(j.get("props"), d); tablets(j.get("props"))
        NR.render(s, j["out"], j.get("frames") or list(range(len(d["root"]))), np.load(j["boxes"])["b"] if j.get("boxes") else None, j.get("tag", ""))
