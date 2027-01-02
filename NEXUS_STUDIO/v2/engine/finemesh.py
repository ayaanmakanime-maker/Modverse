"""Reads from the character file how the renderer refines his clothes and hands (thickness and smooth subdivision) and saves it as weights, so that the in-between pictures use exactly the same surface.
usage: .venv-bpy/bin/python v2/engine/finemesh.py      -> v2/motion/fine.npz"""
import bpy, numpy as np, os, time
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")); bpy.ops.wm.open_mainfile(filepath=R + "/character/models/NEXUS_CHARACTER.blend"); out = {}; t0 = time.time()
def co(me): a = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", a); return a.reshape(-1, 3)
def faces(me):
    me.calc_loop_triangles(); a = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", a); return a.reshape(-1, 3)
def evald(o): dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); return e.to_mesh(), e
def copymod(src, dst):
    m = dst.modifiers.new(src.name, src.type)
    for p in src.bl_rna.properties:
        if not p.is_readonly and p.identifier not in ("name", "show_viewport", "show_render"):
            try: setattr(m, p.identifier, getattr(src, p.identifier))
            except Exception: pass
    m.show_viewport = True
    if src.type == "SUBSURF": m.levels = src.render_levels
    return m
for o in [q for q in bpy.data.objects if q.type == "MESH" and any(m.type == "SUBSURF" for m in q.modifiers)]:
    me = bpy.data.meshes.new("t"); src = o.data; v = co(src); me.from_pydata(v.tolist(), [], [list(p.vertices) for p in src.polygons]); [setattr(a, "use_smooth", True) for a in me.polygons]; T = bpy.data.objects.new("T", me); bpy.context.scene.collection.objects.link(T); sol = [m for m in o.modifiers if m.type == "SOLIDIFY"]; n = len(v); th = 0.0
    if sol:
        copymod(sol[0], T); S, e = evald(T); vs = co(S); ps = [list(p.vertices) for p in S.polygons]; e.to_mesh_clear(); th = sol[0].thickness; assert len(vs) == 2 * n; half = int(np.abs(vs[:n] - v).max() > 1e-5); assert np.abs(vs[half * n:(half + 1) * n] - v).max() < 1e-5; d = vs[(1 - half) * n:(2 - half) * n] - v; nv = np.empty(n * 3, np.float32); src.vertices.foreach_get("normal", nv); sg = float(np.sign((d * nv.reshape(-1, 3)).sum(1).mean())); print(o.name, "thickness", th, "other side", sg, "first half is", "original" if half == 0 else "moved", "distance", np.linalg.norm(d, axis=1).mean(), "along the normal", ((d * nv.reshape(-1, 3)).sum(1) / np.linalg.norm(d, axis=1)).mean()); T.modifiers.clear(); me2 = bpy.data.meshes.new("t2"); me2.from_pydata(vs.tolist(), [], ps); T.data = me2; me = me2; out[f"{o.name}|solid"] = np.array([half, sg, th]); out[f"{o.name}|q"] = np.array([q for p in src.polygons for q in ([p.vertices[0], p.vertices[1], p.vertices[2], p.vertices[3 % len(p.vertices)]],)], np.int32)
    crease = [a for a in src.attributes if "crease" in a.name]; print(o.name, "creases", [(a.name, a.domain) for a in crease]); copymod([m for m in o.modifiers if m.type == "SUBSURF"][0], T); v0 = co(me); N = len(v0); E, e = evald(T); f = faces(E); ref = co(E); e.to_mesh_clear(); M = len(ref)
    nb = [set([i]) for i in range(N)]
    for p in me.polygons:
        q = list(p.vertices)
        for a in q: nb[a].update(q)
    two = [set().union(*(nb[b] for b in nb[a])) for a in range(N)]; col = np.full(N, -1)
    for a in range(N):
        used = {col[b] for c in two[a] for b in two[c]}; c = 0
        while c in used: c += 1
        col[a] = c
    C = int(col.max()) + 1; I, J, W = [], [], []; near = None
    for c in range(0, C, 3):
        x = np.zeros((N, 3), np.float32)
        for k in range(3): x[col == c + k, k] = 1
        me.vertices.foreach_set("co", x.ravel()); me.update(); E, e = evald(T); y = co(E); e.to_mesh_clear()
        for k in range(3): r = np.where(np.abs(y[:, k]) > 1e-6)[0]; I.append(r); J.append(np.full(len(r), c + k)); W.append(y[r, k])
    I, J, W = np.concatenate(I), np.concatenate(J), np.concatenate(W)
    me.vertices.foreach_set("co", v0.ravel()); me.update(); me.calc_loop_triangles(); home = list(range(N)) + [a.vertices[0] for a in me.edges] + [a.vertices[0] for a in me.polygons]; assert len(home) == M, (len(home), M)      # the refined points come in this order: points, edges, faces
    K = np.empty(len(I), np.int64); o_ = np.argsort(I, kind="stable"); I, J, W = I[o_], J[o_], W[o_]; st = np.searchsorted(I, np.arange(M + 1)); bad = 0
    for m in range(M):
        s, t = st[m], st[m + 1]; look = {col[b]: b for b in two[home[m]]}; g = [look.get(J[k], -1) for k in range(s, t)]
        if min(g) < 0 or np.abs((W[s:t, None] * v0[g]).sum(0) - ref[m]).max() > 2e-4: bad += 1; g = [home[m]] * (t - s)
        K[s:t] = g
    est = np.zeros((M, 3)); np.add.at(est, I, W[:, None] * v0[K]); print(f"{o.name}: {N} -> {M} points, {len(f)} triangles, {C} colours, {len(I)/M:.1f} weights each, {bad} unresolved, largest error {np.abs(est - ref).max()*1000:.3f} mm, {time.time()-t0:.0f} s", flush=True)
    out.update({f"{o.name}|I": I.astype(np.int32), f"{o.name}|K": K.astype(np.int32), f"{o.name}|W": W.astype(np.float32), f"{o.name}|f": f, f"{o.name}|n": np.array([n, N, M]), f"{o.name}|th": np.array(th)}); bpy.data.objects.remove(T)
np.savez_compressed(R + "/v2/motion/fine.npz", **out); print("saved", time.time() - t0)
