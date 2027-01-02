"""Hoodie, version 2: a real cloth simulation of the whole hoodie (Blender), of which only the MOVEMENT is used: how far the simulated fleece swings, sags and folds away from the
sculpted hoodie is added to the sculpted hoodie. So his look stays exactly the same and the fabric still behaves like fabric. Pocket, seams, stitches and the N ride on it.
usage (Blender Python): cloth2.py perf.npz out_folder      -> out_folder/raw.npz; then (python of .venv-nx) cloth2_post.py out_folder"""
import sys, os, time; H_ = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(H_ + "/../.."); sys.path[:0] = [R + "/engine"]
import bpy, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from blib import channel, mesh, sm
import skel as S
from cloth import pre_roll, write_pc2, verts, PRE, HOLD
PARTS = ("pocket", "seams", "stitches", "N insignia")
def simulate(perf, out):
    os.makedirs(out, exist_ok=True); t0 = time.time(); bpy.ops.wm.open_mainfile(filepath=R + "/character/models/NEXUS_CHARACTER.blend"); s = bpy.context.scene; d = np.load(perf); o, N = pre_roll(d); rig = bpy.data.objects["NEXUS_rig"]; T = PRE + HOLD + N; s.render.fps = 30; s.frame_start, s.frame_end = 1, T
    for k, q in o.items():
        if k.startswith("q|loc|"): channel(rig, f'pose.bones["{k[6:]}"].location', q, 1)
        elif k.startswith("q|"): channel(rig, f'pose.bones["{k[2:]}"].rotation_quaternion', q, 1)
    channel(rig, 'pose.bones["root"].location', o["root"], 1); channel(rig, 'pose.bones["hips"].location', o["hips"], 1); H = bpy.data.objects["hoodie"]; D = {"hoodie": H.copy()}; D["hoodie"].name = "design"; s.collection.objects.link(D["hoodie"]); D["hoodie"].data = H.data.copy()
    for p in PARTS: D[p] = bpy.data.objects[p]
    for q in D.values():                                                                          # the sculpted clothes: bones, and the folds of the inner elbow
        for m in list(q.modifiers):
            if m.type != "ARMATURE": q.modifiers.remove(m)
        kb = q.data.shape_keys
        for k in d.files:
            if k.startswith("s|") and kb and k[2:].split("|")[0] in (q.name if q.name != "design" else "hoodie",):
                b = k.split("|")[2]
                if b in kb.key_blocks and (b.startswith("elbow") or b.startswith("bulge")): channel(kb, f'key_blocks["{b}"].value', np.r_[np.zeros(PRE), np.full(HOLD, d[k][0]), d[k][:N]], 1)
    for q in bpy.data.objects:
        if q.type == "MESH" and q is not H and q not in D.values(): q.hide_viewport = True
    for m in list(H.modifiers):
        if m.type != "ARMATURE": H.modifiers.remove(m)
    b = np.load(R + "/character/build/body_skin.npz"); bv, bf, W, nm = b["v"], b["f"], b["W"], [str(x) for x in b["names"]]; ab = np.c_[np.abs(bv[:, 0]), bv[:, 1:]]; al = (ab - S.WR) @ S.nrm(S.WR - S.EL); okv = (bv[:, 2] > .88) & (bv[:, 2] < 1.60) & ((al < .02) | (ab[:, 0] < .30)); keep = okv[bf].all(1); body = mesh("body", bv, bf[keep], smooth=True)
    for j, n in enumerate(nm):
        i = np.where(W[:, j] > .01)[0]
        if len(i): g = body.vertex_groups.new(name=n); [g.add([int(x)], float(W[x, j]), "REPLACE") for x in i]
    m = body.modifiers.new("rig", "ARMATURE"); m.object = rig; body.modifiers.new("col", "COLLISION"); c = body.collision; c.thickness_outer = .006; c.thickness_inner = .03; c.cloth_friction = 8; c.damping = .4
    v = verts(H.data); a = np.abs(v[:, 0]); ax = S.nrm(S.WR - S.SH); u = (np.c_[a, v[:, 1:]] - S.SH) @ ax; ue = u[a > .3].max(); z = v[:, 2]; un = u / ue
    arm_ = sm(.16, .24, a) * (z < 1.60); pin = np.full(len(v), .38); pin = pin * (1 - arm_) + arm_ * .06; pin = np.maximum(pin, sm(ue - .050, ue - .020, u) * (a > .3)); pin = np.maximum(pin, sm(1.005, .985, z) * (a < .33)); pin = np.maximum(pin, .66 * sm(1.44, 1.53, z) * sm(.25, .15, a)); hood = sm(1.50, 1.56, z) * (a < .26); pin = np.maximum(pin, .86 * hood); pin = np.maximum(pin, sm(1.60, 1.66, z))
    g = H.vertex_groups.new(name="pin"); [g.add(np.where(np.abs(pin - w) < .005)[0].tolist(), float(w), "REPLACE") for w in np.unique(np.round(pin, 2))]
    m = H.modifiers.new("cloth", "CLOTH"); c = m.settings; c.quality = 6; c.mass = .42; c.air_damping = 1.2; c.tension_stiffness = 26; c.compression_stiffness = 26; c.shear_stiffness = 12; c.bending_stiffness = 14; c.tension_damping = c.compression_damping = 6; c.shear_damping = 6; c.bending_damping = 2.0; c.vertex_group_mass = "pin"; c.pin_stiffness = 1.0
    q = m.collision_settings; q.use_collision = True; q.collision_quality = 2; q.distance_min = .004; q.use_self_collision = False; m.point_cache.frame_start = 1; m.point_cache.frame_end = T
    A = np.empty((N, len(v), 3), np.float32); B = {k: np.empty((N, len(q.data.vertices), 3), np.float32) for k, q in D.items()}
    for k in range(1, T + 1):
        s.frame_set(k); i = k - 1 - PRE - HOLD
        if i < 0: continue
        dg = bpy.context.evaluated_depsgraph_get(); A[i] = verts(H.evaluated_get(dg).data)
        for p, q in D.items(): B[p][i] = verts(q.evaluated_get(dg).data)
    print("cloth", os.path.basename(out), f"{T} frames, {(time.time()-t0)/T:.2f} s each", flush=True)
    f = np.array([list(p.vertices) if len(p.vertices) == 4 else list(p.vertices) + [p.vertices[-1]] for p in H.data.polygons]); tri = np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]); tri = tri[(tri[:, 0] != tri[:, 2]) & (tri[:, 1] != tri[:, 2])]; bvh = BVHTree.FromPolygons([tuple(x) for x in v], [tuple(x) for x in tri]); o_ = dict(A=A, v=v, f=f, tri=tri)
    for p in PARTS: pv = verts(D[p].data).astype(float); hit = [bvh.find_nearest(Vector(x)) for x in pv]; o_.update({"pv|" + p: pv, "ti|" + p: np.array([h[2] for h in hit]), "q|" + p: np.array([tuple(h[0]) for h in hit])})
    for k, q in B.items(): o_["B|" + k] = q
    np.savez(out + "/raw.npz", **o_)
if __name__ == "__main__": simulate(sys.argv[1], sys.argv[2])
