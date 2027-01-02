"""Renders NEXUS for version 2: the program of version 1 (engine/nexus_render.py, unchanged) with quicker settings. Measured on a close picture of act S11 (1080 x 1480 points, film level 0 to 255):
12 samples with the light tree: 51 processor seconds, mean noise 1.08; 8 samples without it: 29 processor seconds, mean noise 1.27, same brightness to .07. One bounce is enough because the materials never
use more than one diffuse and one glossy bounce. usage (Blender Python): render2.py job.json"""
import sys, os, json; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.abspath(H_ + "/../../engine"))
import bpy, numpy as np, nexus_render as NR
def scene(j):
    s = NR.scene(min(j.get("spp", 8), 8), j.get("scale", 1.0), j.get("blur", .5), threads=j.get("threads", 4)); c = s.cycles; c.adaptive_min_samples = 4; c.use_light_tree = False; c.max_bounces = 1; return s
if __name__ == "__main__":
    J = json.load(open(sys.argv[1])); J = J if isinstance(J, list) else [J]
    for j in J:
        d = np.load(j["perf"]); s = scene(j); NR.play(s, d, j.get("cache")); L = j.get("lights", "portrait"); NR.lights(s, NR.RIG[L] if isinstance(L, str) else L, d, j.get("world", (.006, .007, .010))); NR.props(j.get("props"), d)
        NR.render(s, j["out"], j.get("frames") or list(range(len(d["root"]))), np.load(j["boxes"])["b"] if j.get("boxes") else None, j.get("tag", ""))
