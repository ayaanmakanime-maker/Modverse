import bpy, sys, numpy as np
p = sys.argv[1]
with bpy.data.libraries.load(p) as (a, b): b.objects = [o for o in a.objects if "male" in o.lower() or "hand" in o.lower() or "foot" in o.lower()]; print(len(a.objects), "objects:", [o for o in a.objects][:80])
for o in b.objects:
    if o and o.type == "MESH":
        v = np.array([x.co for x in o.data.vertices]); print(o.name, len(o.data.vertices), len(o.data.polygons), "min", v.min(0).round(3), "max", v.max(0).round(3), "mods", [m.type for m in o.modifiers], "scale", tuple(round(s, 3) for s in o.scale), "uv", len(o.data.uv_layers))
