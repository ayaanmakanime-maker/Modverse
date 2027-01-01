"""Step 2 (Blender): even quads, then a cloth simulation on the body. The fabric is a few per cent too large and its cuffs and hem are pulled in,
so it falls into folds like a heavy fleece hoodie. usage: drape.py hoodie|trousers [frames]   -> character/build/<name>_drape.npz"""
import sys, os, time; R = os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")); sys.path[:0] = [R + "/engine", R + "/character/build"]
import bpy, numpy as np
from blib import *
import skel as S
D = R + "/character/build/"; what = sys.argv[1]; FR = int(sys.argv[2]) if len(sys.argv) > 2 else 60; NQ = dict(hoodie=12000, trousers=7000)[what]; TEST = dict(q.split('=') for q in sys.argv[3:])
W, E = S.WR, S.EL
s = reset(64, 64, 1); s.render.fps = 30
def sel(o): bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
d = np.load(D + what + "_even.npz"); g = mesh(what, d["v"], d["t"], smooth=True); sel(g); t0 = time.time()
r = bpy.ops.object.quadriflow_remesh(use_mesh_symmetry=True, use_preserve_sharp=False, use_preserve_boundary=True, smooth_normals=True, mode="FACES", target_faces=NQ, seed=1); me = g.data; print("quads", r, len(me.vertices), len(me.polygons), f"{time.time()-t0:.0f}s", flush=True)
v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3); a = np.abs(v[:, 0]); n = len(v)
# body to fall on: torso, arms, legs; the head becomes a larger ball so that the hood keeps its volume
b = np.load(D + "body.npz"); bv, bf = b["v"], b["f"]; keepf = (bv[bf][:, :, 2] < 1.60).all(1); body = mesh("body", bv, bf[keepf], smooth=True)
bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=24, location=(0, .020, 1.760)); ball = bpy.context.object; ball.scale = (.145, .160, .165)
for o in (body, ball):
    o.modifiers.new("col", "COLLISION"); c = o.collision; c.thickness_outer = .004; c.thickness_inner = .02; c.cloth_friction = 12 if o is body else 25; c.damping = .3
def rows(name, w): vg = g.vertex_groups.new(name=name); [vg.add([int(i)], float(x), "REPLACE") for i, x in enumerate(w) if x > .004]; return vg
g.shape_key_add(name="Basis"); k = g.shape_key_add(name="pulled"); q = v.copy(); pin = np.zeros(n)
if what == "hoodie":
    ax = (W - E) / np.linalg.norm(W - E); al = (np.c_[a, v[:, 1:]] - W) @ ax; sgn = np.sign(v[:, 0]); p = np.c_[a, v[:, 1:]]; c0 = W + np.outer(al, ax); rad = p - c0; L = np.linalg.norm(rad, axis=1); AE = al[(a > .36)].max(); cuff = (a > .36) & (al > AE - .05)
    # the sleeve is 8 cm too long: its end slides up to just above the wrist and closes, so the fabric stacks up
    t = sm(AE - .05, AE - .022, al); tgt = W + np.outer(al - .085 * t, ax) + rad / L[:, None] * (.0455 * t + L * (1 - t))[:, None]; q[cuff] = np.c_[tgt[:, 0] * sgn, tgt[:, 1:]][cuff]; pin = np.maximum(pin, np.where(cuff, sm(AE - .036, AE - .020, al), 0))
    hem = (a < .33) & (v[:, 2] < 1.02); t = sm(1.015, .985, v[:, 2]); cx, cy = 0.0, -.005; ang = np.arctan2(v[:, 1] - cy, v[:, 0]); R_ = np.hypot(v[:, 0], v[:, 1] - cy); rb = 1 / np.sqrt((np.cos(ang) / .187) ** 2 + (np.sin(ang) / .140) ** 2); rn = R_ * (1 - t) + np.minimum(rb, R_) * t; h = np.c_[np.cos(ang) * rn, cy + np.sin(ang) * rn, v[:, 2] + .020 * t]; q[hem] = h[hem]; pin = np.maximum(pin, np.where(hem, sm(1.000, .982, v[:, 2]), 0))
    yr = np.interp(v[:, 2], [1.50, 1.575, 1.64, 1.74, 1.84, 1.95], [-.40, -.152, -.138, -.126, -.142, -.170]); hood = sm(1.57, 1.62, v[:, 2]) * (a < .22); dist = v[:, 1] - yr; pin = np.maximum(pin, hood * (sm(.040, .012, dist) * .92 + .07)); grow = np.where(a > .24, -.045, -.028); grow = np.where(hood > .5, -.012, grow)
else:
    low = v[:, 2] < .24; cx = np.interp(v[:, 2], [.15, .25], [.186, .175]); cy = np.interp(v[:, 2], [.15, .25], [.056, .045]); t = sm(.215, .185, v[:, 2]); dx, dy = a - cx, v[:, 1] - cy; L = np.hypot(dx, dy); rn = L * (1 - t) + .061 * t; h = np.c_[np.sign(v[:, 0]) * (cx + dx / L * rn), cy + dy / L * rn, v[:, 2] + .012 * t]; q[low] = h[low]; pin = np.where(low, sm(.205, .185, v[:, 2]), 0); pin = np.maximum(pin, sm(.985, 1.01, v[:, 2])); grow = np.full(n, -.055)
k.data.foreach_set("co", q.astype(np.float32).ravel()); k.value = 0; k.keyframe_insert("value", frame=1); k.value = 1; k.keyframe_insert("value", frame=30)
rows("pin", pin); m = g.modifiers.new("cloth", "CLOTH"); c = m.settings; c.quality = 6; c.mass = .45; c.air_damping = 1.5; c.tension_stiffness = 22; c.compression_stiffness = 22; c.shear_stiffness = 10; c.bending_stiffness = float(TEST.get('bend', dict(hoodie=14, trousers=5)[what])); c.tension_damping = c.compression_damping = c.shear_damping = 8; c.bending_damping = 1.5
c.vertex_group_mass = "pin"; c.pin_stiffness = 1.2; c.shrink_min = float(grow.min()); gr = rows("grow", (grow - grow.min()) / (1e-6 - grow.min())); c.vertex_group_shrink = "grow"; c.shrink_max = 0.0
cc = m.collision_settings; cc.use_collision = True; cc.collision_quality = 2; cc.distance_min = .004; cc.use_self_collision = True; cc.self_distance_min = .005; cc.self_friction = 5; m.point_cache.frame_end = FR
t0 = time.time()
for f in range(1, FR + 1):
    s.frame_set(f)
    if f in (2, 5) or f % 15 == 0: print("frame", f, f"{(time.time()-t0)/f:.2f} s each", flush=True)
e = g.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; o = np.empty(len(e.vertices) * 3); e.vertices.foreach_get("co", o); o = o.reshape(-1, 3); f4 = np.array([list(p.vertices) if len(p.vertices) == 4 else list(p.vertices) + [p.vertices[-1]] for p in e.polygons if len(p.vertices) in (3, 4)])
np.savez(D + what + TEST.get("out", "_drape") + ".npz", v=o, f=f4, rest=v, pulled=q); print("moved", np.linalg.norm(o - v, axis=1).mean().round(4), np.linalg.norm(o - v, axis=1).max().round(3), "saved", flush=True)
