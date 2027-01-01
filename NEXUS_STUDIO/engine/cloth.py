"""Cloth simulation of the hoodie for one performance: the fleece hangs softly on the moving body, folds at the elbows, swings and settles. Pocket, seams, stitches and the N ride on it.
usage (Blender Python): cloth.py perf.npz out_folder [frames]   -> out_folder/<part>.pc2 for the renderer, sim.npz (float16) for the preview"""
import sys, os, time; R = os.path.abspath(os.path.join(os.path.dirname(__file__), "..")); sys.path.insert(0, R + "/engine")
import bpy, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from blib import channel, mesh, sm
import skel as S
PRE, HOLD = 20, 8
def pre_roll(d, n=None):
    """starts in the rest pose of the clothes and glides into the first pose"""
    o = {}; N = n or len(d["root"]); u = np.linspace(0, 1, PRE); u = u * u * (3 - 2 * u)
    for k in d.files:
        if k.startswith("q|"):
            q = d[k][:N].astype(float)
            if k.startswith("q|loc|"): o[k] = np.concatenate([u[:, None] * q[:1], np.repeat(q[:1], HOLD, 0), q]); continue
            if k == "q|root": o[k] = np.concatenate([np.repeat(q[:1], PRE + HOLD, 0), q]); continue
            a = np.array([1, 0, 0, 0.]); b = q[0] if q[0][0] >= 0 else -q[0]; sg = 1 if q[0][0] >= 0 else -1; p = a + (b - a) * u[:, None]; p /= np.linalg.norm(p, axis=1)[:, None]; o[k] = np.concatenate([p, np.repeat(b[None], HOLD, 0), q * sg])
    o["root"] = np.concatenate([np.repeat(d["root"][:1], PRE + HOLD, 0), d["root"][:N]]); o["hips"] = np.concatenate([u[:, None] * d["hips"][:1], np.repeat(d["hips"][:1], HOLD, 0), d["hips"][:N]]); return o, N
def write_pc2(path, a):
    with open(path, "wb") as f: f.write(b"POINTCACHE2\0" + np.array([1, a.shape[1]], "<i4").tobytes() + np.array([0, 1], "<f4").tobytes() + np.array([len(a)], "<i4").tobytes()); f.write(a.astype("<f4").tobytes())
def verts(me): v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", v); return v.reshape(-1, 3)
def simulate(perf, out, frames=None):
    os.makedirs(out, exist_ok=True); bpy.ops.wm.open_mainfile(filepath=R + "/character/models/NEXUS_CHARACTER.blend"); s = bpy.context.scene; d = np.load(perf); o, N = pre_roll(d, frames); rig = bpy.data.objects["NEXUS_rig"]; T = PRE + HOLD + N; s.render.fps = 30; s.frame_start, s.frame_end = 1, T
    for k, q in o.items():
        if k.startswith("q|loc|"): channel(rig, f'pose.bones["{k[6:]}"].location', q, 1)
        elif k.startswith("q|"): channel(rig, f'pose.bones["{k[2:]}"].rotation_quaternion', q, 1)
    channel(rig, 'pose.bones["root"].location', o["root"], 1); channel(rig, 'pose.bones["hips"].location', o["hips"], 1); H = bpy.data.objects["hoodie"]
    for q in bpy.data.objects:
        if q.type == "MESH" and q is not H: q.hide_viewport = True
    for m in list(H.modifiers):
        if m.type != "ARMATURE": H.modifiers.remove(m)
    # body below the cloth
    b = np.load(R + "/character/build/body_skin.npz"); bv, bf, W, nm = b["v"], b["f"], b["W"], [str(x) for x in b["names"]]; ab = np.c_[np.abs(bv[:, 0]), bv[:, 1:]]; al = (ab - S.WR) @ S.nrm(S.WR - S.EL); okv = (bv[:, 2] > .88) & (bv[:, 2] < 1.60) & ((al < .02) | (ab[:, 0] < .30)); keep = okv[bf].all(1); body = mesh("body", bv, bf[keep], smooth=True)
    for j, n in enumerate(nm):
        i = np.where(W[:, j] > .01)[0]
        if len(i): g = body.vertex_groups.new(name=n); [g.add([int(x)], float(W[x, j]), "REPLACE") for x in i]
    m = body.modifiers.new("rig", "ARMATURE"); m.object = rig; body.modifiers.new("col", "COLLISION"); c = body.collision; c.thickness_outer = .006; c.thickness_inner = .03; c.cloth_friction = 8; c.damping = .4
    v = verts(H.data); a = np.abs(v[:, 0]); ax = S.nrm(S.WR - S.SH); u = (np.c_[a, v[:, 1:]] - S.SH) @ ax; ue = u[a > .3].max(); z = v[:, 2]
    cz = float(os.environ.get("TORSO", .50)); pin = np.full(len(v), cz); un = u / ue; arm_ = sm(.16, .24, a) * (z < 1.60); pin = pin * (1 - arm_) + arm_ * float(os.environ.get("SLEEVE", .0)); pin = np.maximum(pin, sm(ue - .050, ue - .020, u) * (a > .3)); pin = np.maximum(pin, sm(1.005, .985, z) * (a < .33)); pin = np.maximum(pin, .66 * sm(1.44, 1.53, z) * sm(.25, .15, a)); pin = np.maximum(pin, (.90 + .10 * sm(-.02, -.07, v[:, 1])) * sm(1.545, 1.60, z) * (a < .235))
    g = H.vertex_groups.new(name="pin"); [g.add(np.where(np.abs(pin - w) < .005)[0].tolist(), float(w), "REPLACE") for w in np.unique(np.round(pin, 2))]; gr = H.vertex_groups.new(name="grow"); w_ = np.where(a > .22, 1.0, .35) * sm(1.60, 1.52, z); [gr.add(np.where(np.abs(w_ - w) < .005)[0].tolist(), float(1 - w), "REPLACE") for w in np.unique(np.round(w_, 2)) if w < 1]
    m = H.modifiers.new("cloth", "CLOTH"); c = m.settings; c.quality = 6; c.mass = .42; c.air_damping = 1.2; c.tension_stiffness = 26; c.compression_stiffness = 26; c.shear_stiffness = 12; c.bending_stiffness = float(os.environ.get('BEND', 16)); c.tension_damping = c.compression_damping = 6; c.shear_damping = 6; c.bending_damping = 2.0; c.vertex_group_mass = "pin"; c.pin_stiffness = 1.0; c.vertex_group_shrink = "grow"; c.shrink_min = float(os.environ.get('GROW', -.012)); c.shrink_max = 0
    q = m.collision_settings; q.use_collision = True; q.collision_quality = 2; q.distance_min = .004; q.use_self_collision = os.environ.get('SELF', '0') == '1'; q.self_distance_min = .006; q.self_friction = 5; m.point_cache.frame_start = 1; m.point_cache.frame_end = T
    t0 = time.time(); f = np.array([list(p.vertices) if len(p.vertices) == 4 else list(p.vertices) + [p.vertices[-1]] for p in H.data.polygons]); A = np.empty((N, len(v), 3), np.float32)
    for k in range(1, T + 1):
        s.frame_set(k); i = k - 1 - PRE - HOLD
        if i >= 0: A[i] = verts(H.evaluated_get(bpy.context.evaluated_depsgraph_get()).data)
    print("cloth", os.path.basename(out), f"{T} frames, {(time.time()-t0)/T:.2f} s each; largest step {np.abs(np.diff(A, axis=0)).max() if N > 1 else 0:.3f} m", flush=True)
    write_pc2(out + "/hoodie.pc2", A); store = {"hoodie": A.astype(np.float16)}
    # parts that are sewn on
    tri = np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]); tri = tri[(tri[:, 0] != tri[:, 2]) & (tri[:, 1] != tri[:, 2])]; bv_ = BVHTree.FromPolygons([tuple(x) for x in v], [tuple(x) for x in tri])
    def frame(V): p0, p1, p2 = V[:, tri[:, 0]], V[:, tri[:, 1]], V[:, tri[:, 2]]; x = S.nrm(p1 - p0); n_ = S.nrm(np.cross(p1 - p0, p2 - p0)); return p0, np.stack([x, np.cross(n_, x), n_], -1)
    # smooth frames: average of the triangles around each vertex
    def vframe(V):
        n_ = np.zeros_like(V); fn = np.cross(V[tri[:, 1]] - V[tri[:, 0]], V[tri[:, 2]] - V[tri[:, 0]])
        for j in range(3): np.add.at(n_, tri[:, j], fn)
        return S.nrm(n_)
    for name in ("pocket", "seams", "stitches", "N insignia"):
        ob = bpy.data.objects[name]; p = verts(ob.data).astype(float); hit = [bv_.find_nearest(Vector(x)) for x in p]; ti = np.array([h[2] for h in hit]); T3 = tri[ti]; q = np.array([tuple(h[0]) for h in hit]); e0, e1, e2 = v[T3[:, 1]] - v[T3[:, 0]], v[T3[:, 2]] - v[T3[:, 0]], q - v[T3[:, 0]]; d00, d01, d11, d20, d21 = (e0 * e0).sum(1), (e0 * e1).sum(1), (e1 * e1).sum(1), (e2 * e0).sum(1), (e2 * e1).sum(1); de = d00 * d11 - d01 * d01 + 1e-20; b1 = (d11 * d20 - d01 * d21) / de; b2 = (d00 * d21 - d01 * d20) / de; B = np.stack([1 - b1 - b2, b1, b2], 1)
        n0 = vframe(v); N0 = S.nrm((n0[T3] * B[..., None]).sum(1)); X0 = S.nrm(e0 - (e0 * N0).sum(1)[:, None] * N0); F0 = np.stack([X0, np.cross(N0, X0), N0], -1); off = np.einsum("nji,nj->ni", F0, p - q); sk = {}
        if ob.data.shape_keys:
            for kb in ob.data.shape_keys.key_blocks:
                if kb.name != "Basis": w = np.empty(len(p) * 3); kb.data.foreach_get("co", w); sk[kb.name] = np.einsum("nji,nj->ni", F0, w.reshape(-1, 3) - p)
        o_ = np.empty((N, len(p), 3), np.float32)
        for i in range(N):
            V = A[i]; n_ = vframe(V); Ni = S.nrm((n_[T3] * B[..., None]).sum(1)); e = V[T3[:, 1]] - V[T3[:, 0]]; Xi = S.nrm(e - (e * Ni).sum(1)[:, None] * Ni); F1 = np.stack([Xi, np.cross(Ni, Xi), Ni], -1); of = off + sum(d[f"s|{name}|{k}"][i] * w for k, w in sk.items()) if sk else off; o_[i] = (V[T3] * B[..., None]).sum(1) + np.einsum("nij,nj->ni", F1, of)
        write_pc2(f"{out}/{name}.pc2", o_)
        if name != "stitches": store[name] = o_.astype(np.float16)
    np.savez(out + "/sim.npz", **store); print("sewn parts done", f"{time.time()-t0:.0f} s", flush=True)
if __name__ == "__main__": simulate(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else None)
