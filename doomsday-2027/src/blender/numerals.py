"""2026 as colossal metal numerals: glide, crack, burst. 2027 whole. Also the hourglass and the crown, which break the same way.
what=2026|2027|crown|glass   shot=macro|wide|burst"""
from lib import *
A = args(); WHAT = A.get("what", "2026"); SHOT = A.get("shot", "wide"); s = reset(int(A.get("w", 720)), int(A.get("h", 1280)), int(A.get("spp", 14)), bounces=5); rng = np.random.default_rng(sum(map(ord, WHAT))); F = int(A.get("n", 60)); tt = np.arange(F) / FPS; t0 = time.time()
steel = metal("steel", (.20, .215, .222), .26, 1.6, .22, .16).m; dark = metal("dark", (.045, .05, .052), .30, 2.0, .30, .16).m; gold = metal("gold", (.83, .52, .20), .24, 3, .2, .14).m
inn = Mat("inner", (.05, .06, .06), 1, .42); n_ = inn.noise(3.2, 6, .7); inn.bump(inn.noise(7, 6, .75), .7, .05); oi = inn.node("ObjectInfo"); inn.set("Emission Color", inn.mix(inn.ramp(n_, .36, .66), (.0, .10, .025), (.10, 1.0, .30))); inn.l(oi.outputs["Alpha"], inn.b.inputs["Emission Strength"])
def text(body, size=1.0, ext=.16, bev=.018, font="anton-400", sx=1.0, sy=1.0, mats=(steel,)):
    c = bpy.data.curves.new("t", "FONT"); c.body = body; c.font = bpy.data.fonts.load(f"{ROOT}/assets/fonts/{font}.ttf"); c.size = size; c.extrude = ext; c.bevel_depth = bev; c.bevel_resolution = 2; c.align_x = "CENTER"; c.align_y = "CENTER"; c.resolution_u = 8; o = link(bpy.data.objects.new("t", c)); bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bmesh.ops.scale(bm, vec=(sx, sy, 1), verts=bm.verts); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); me.materials.clear(); [me.materials.append(m) for m in mats]; return me
def fracture(me, n, imp, name):
    """cut a closed mesh into n irregular solids (convex cells x mesh). Cut faces get material 1"""
    v = np.array([q.co for q in me.vertices]); lo, hi = v.min(0) - .02, v.max(0) + .02; f = [tuple(p.vertices) for p in me.polygons]; pts = []; ctr = np.array([np.mean(v[list(q)], 0) for q in f]); ar = np.array([p.area for p in me.polygons]) + 1e-6
    base = ctr[rng.choice(len(f), n * 6, p=ar / ar.sum())] + rng.normal(0, .06, (n * 6, 3)); w = np.exp(-np.linalg.norm(base - imp, axis=1) / 1.1) + .10; pts = np.clip(base[rng.choice(len(base), n, replace=False, p=w / w.sum())], lo, hi); src = link(bpy.data.objects.new("src", me)); out = []
    for i, p in enumerate(pts):
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); [setattr(q, "co", Vector(lo + (np.array(q.co) + .5) * (hi - lo))) for q in bm.verts]; near = np.argsort(np.linalg.norm(pts - p, axis=1))[1:22]
        for j in near:
            nn = pts[j] - p; r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=Vector((pts[j] + p) / 2 - nn * .0005), plane_no=Vector(nn), clear_outer=True); e = [g for g in r["geom_cut"] if isinstance(g, bmesh.types.BMEdge)]
            if e: 
                try: bmesh.ops.contextual_create(bm, geom=e)
                except Exception: pass
            if not bm.verts: break
        if len(bm.verts) < 4: bm.free(); continue
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); cm = bpy.data.meshes.new("c"); bm.to_mesh(cm); bm.free(); [cm.materials.append(m) for m in me.materials]; cm.polygons.foreach_set("material_index", np.ones(len(cm.polygons), np.int32)); co = link(bpy.data.objects.new("c", cm)); md = co.modifiers.new("b", "BOOLEAN"); md.operation = "INTERSECT"; md.object = src; md.solver = "EXACT"; bpy.context.view_layer.update()
        rm = bpy.data.meshes.new_from_object(co.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(co)
        if len(rm.polygons) < 4: continue
        vv = np.array([q.co for q in rm.vertices]); c = vv.mean(0); rm.vertices.foreach_set("co", (vv - c).astype(np.float32).ravel()); rm.update(); o = link(bpy.data.objects.new(f"{name}{i}", rm)); o.location = c; out.append((o, c, np.ptp(vv, 0).max()))
    bpy.data.objects.remove(src); return out
def rig(light=1.0):
    world_env(ROOT + "/assets/textures/env_dark.exr", .55 * light); area((-3.2, 2.6, 3.2), (0, 0, 0), 1.2, 260 * light, (.90, .97, 1), 3.4); area((3.4, -1.6, 1.2), (0, 0, 0), 1.0, 200 * light, (.10, 1, .42), 3.0); area((0, 3.4, -2.2), (0, 0, 0), 3.0, 300 * light, (.85, 1, .93), .6); area((2.6, 2.4, 2.4), (0, .4, 0), .5, 60 * light, (1, .75, .42), .5)
def crack_burst(parts, imp, hit, boom, core_e=9.0, speed=1.0, kick=(0, 0, 1.4), slow=None):
    """parts creep apart around the impact, light leaks out, then everything goes. slow: (seconds in slow motion after the burst, factor)"""
    ts = tt.copy(); after = np.clip(ts - boom, 0, None)
    if slow: d, k = slow; after = np.where(after < d, after * k, d * k + (after - d) * 1.0)
    for o, c, z in parts:
        r = np.linalg.norm(c - imp); g = np.clip((ts - hit - r * .20) / .10, 0, 1) * np.clip(.35 + (ts - hit) / max(boom - hit, .05), 0, 1.0); dv = c - imp; dv = dv / (np.linalg.norm(dv) + .08); crep = dv * .020 + rng.normal(0, .010, 3); v = (dv * rng.uniform(.8, 2.2) / (r + .45) ** .7 + rng.normal(0, .35, 3) + np.array(kick) * rng.uniform(.1, 1.5) ** 2) * speed; drag = (1 - np.exp(-after * .9)) / .9
        loc = c + g[:, None] * crep + drag[:, None] * v * 1.35; ax = rng.normal(size=3); ax /= np.linalg.norm(ax); an = g * rng.normal(0, .035) + after * rng.uniform(.6, 4.2) / (z + .25) ** .5; e = g * core_e * (1.0 + 1.6 * np.exp(-((ts - boom) / .09) ** 2)) * np.where(ts > boom, np.exp(-np.clip(ts - boom, 0, None) * 6) * .75 + .05, 1); al = e; anim(o, loc=loc, quat=qaxis(ax, an), color=np.stack([np.ones(F)] * 3 + [al], 1)); o.rotation_mode = "QUATERNION"
def dust(n, imp, boom, r=(.004, .02), v=3.2, m=None, slow=None):
    b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=1, radius=1); me = bpy.data.meshes.new("dust"); [setattr(q, "co", q.co * (.6 + .8 * rng.random())) for q in b.verts]; b.to_mesh(me); b.free(); me.materials.append(m or dark); a = np.clip(tt - boom, 0, None)
    if slow: d, k = slow; a = np.where(a < d, a * k, d * k + (a - d))
    for i in range(n):
        o = link(bpy.data.objects.new(f"p{i}", me)); d_ = rng.normal(size=3); d_ /= np.linalg.norm(d_); d_[2] = abs(d_[2]) * .8; p0 = np.array(imp) + rng.normal(0, .45, 3) * np.array([1, 1.4, .2]); sp = v * rng.uniform(.2, 1.4) ** 1.5; anim(o, loc=p0 + d_ * ((1 - np.exp(-a * 1.1)) / 1.1 * sp)[:, None], quat=qaxis((.3, .5, .8), a * rng.uniform(3, 14)), scale=np.where(a > 0, rng.uniform(*r), 0))
smooth = lambda x: x * x * (3 - 2 * x)
if WHAT in ("2026", "2027"):
    rows = (("20", .925), (WHAT[2:], -.925)) if SHOT != "line" else ((WHAT, 0),); ims = np.array([.18, .10, .16]); parts = []; mats = (steel, inn.m)
    for body, y in rows:
        me = text(body, 2.12, .22, .022, sx=1.16, sy=1.52, mats=mats); v = np.array([q.co for q in me.vertices]); me.vertices.foreach_set("co", (v - (v.max(0) + v.min(0)) / 2 + np.array([0, y, 0])).astype(np.float32).ravel()); me.update()
        if SHOT == "burst" or "crack" in A: parts += fracture(me, int(A.get("cells", 95)), ims, body)
        else: me.materials[1] = dark; o = link(bpy.data.objects.new(body, me))
    v = None; rig(); print("@@ numerals", len(parts), "pieces", f"{time.time() - t0:.0f} s", flush=True)
    if SHOT == "line": cam = camera((0, -1.1, 9.4), (0, .05, 0), 46)
    if SHOT == "macro": k = tt / tt[-1]; cam = camera(lens=64, fstop=4, focus=1.55); L = np.stack([-1.10 + 1.5 * k, .30 + .55 * k, 1.75 - .25 * k], 1); anim_cam(cam, L, L + np.stack([.34 + 0 * k, .34 + 0 * k, -1.5 + 0 * k], 1), np.repeat([[.25, 1, 0]], F, 0))
    if SHOT == "wide": k = smooth(tt / tt[-1]); a = -.75 + .66 * k; d = 8.6 - 3.3 * k; cam = camera(lens=46); anim_cam(cam, np.stack([d * np.sin(a), -1.6 + 1.3 * k, d * np.cos(a)], 1), np.zeros((F, 3)), np.repeat([[.06, 1, 0]], F, 0))
    if SHOT == "burst":
        hit, boom = float(A.get("hit", .10)), float(A.get("boom", .95)); crack_burst(parts, ims, hit, boom, 7.0, 1.55, slow=(.50, .28)); dust(260, ims, boom, slow=(.50, .28)); pt = point((.18, .1, -.5), 1, (.15, 1, .42), .3); channel(pt.data, "energy", np.interp(tt, [0, hit, boom - .06, boom, boom + .5], [0, 5, 60, 900, 120])); k = np.clip(tt / boom, 0, 1); d = 5.25 - .55 * smooth(k) + np.clip(tt - boom, 0, None) * -.25; cam = camera(lens=46); anim_cam(cam, np.stack([.25 - .2 * k, -.3 + .2 * k, d], 1), np.zeros((F, 3)))
if WHAT == "crown":
    # an original crown: a ring of clock hands standing on their hubs
    parts = []; mats = (gold, inn.m); L = []
    def lathe(prof, n=96): p = np.array(prof); a = np.arange(n) / n * 2 * np.pi; v = np.stack([np.outer(np.cos(a), p[:, 0]), np.repeat(p[None, :, 1], n, 0), np.outer(np.sin(a), p[:, 0])], -1).reshape(-1, 3); m = len(p); i, j = np.meshgrid(np.arange(n), np.arange(m), indexing="ij"); q = lambda i, j: (i % n) * m + j % m; return v, np.stack([q(i, j), q(i, j + 1), q(i + 1, j + 1), q(i + 1, j)], -1).reshape(-1, 4)
    v, f = lathe([(.98, -.62), (1.10, -.62), (1.13, -.52), (1.09, -.42), (1.13, -.30), (1.08, -.22), (.98, -.22)]); band = mesh("band", v, f[:, ::-1]); [band.data.materials.append(m) for m in mats]; whole = [band.data]
    for i in range(12):
        a = i / 12 * 2 * math.pi; h = 1.25 if i % 3 == 0 else .82; w = .13 if i % 3 == 0 else .10; pr = [(-w * .5, 0), (-w, h * .30), (-w * .42, h * .62), (0, h), (w * .42, h * .62), (w, h * .30), (w * .5, 0)]; n = len(pr); V = [(x, y - .25, z) for z in (-.035, .035) for x, y in pr]; Fc = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]; m4 = Matrix.Rotation(a, 4, "Y") @ Matrix.Translation((0, 0, 1.05)) @ Matrix.Rotation(-.10, 4, "X"); V = [tuple(m4 @ Vector(q)) for q in V]; me = bpy.data.meshes.new("hand"); me.from_pydata(V, [], Fc); me.update(); [me.materials.append(m) for m in mats]; whole.append(me)
    imp = np.array([.2, .2, 1.0]); 
    for i, me in enumerate(whole): parts += fracture(me, 44 if i == 0 else 7, imp, f"k{i}_")
    print("@@ crown pieces", len(parts), f"{time.time() - t0:.0f} s", flush=True); rig(1.0); hit, boom = .06, .40; crack_burst(parts, imp, hit, boom, 3.6, 1.7); dust(160, imp, boom); k = tt / tt[-1]; cam = camera(lens=52); a = -.5 + .35 * k; d = 6.5 - .9 * k; anim_cam(cam, np.stack([d * np.sin(a), 1.35 - .35 * k, d * np.cos(a)], 1), np.repeat([[0, .02, 0]], F, 0))
if WHAT == "glass":
    # hourglass: two steel plates, four rods, a heap of glowing sand and its last falling thread; the bulbs burst
    parts = []; gl = Mat("glass", (.78, .96, .88), 0, .02, ior=1.35, trans=1, spec=.6); mats = (gl.m, gl.m); prof = [(.62, -1.18), (.80, -.98), (.84, -.72), (.66, -.40), (.28, -.13), (.085, 0), (.28, .13), (.66, .40), (.84, .72), (.80, .98), (.62, 1.18)]; pr = np.array(prof); u = np.linspace(0, len(pr) - 1, 45); rr = np.interp(u, range(len(pr)), pr[:, 0]); yy = np.interp(u, range(len(pr)), pr[:, 1]); ker = np.ones(5) / 5; rr = np.convolve(np.pad(rr, 2, "edge"), ker, "valid"); n = 56; a = np.arange(n) / n * 2 * np.pi
    def shell(r, y): m = len(r); v = np.stack([np.outer(np.cos(a), r), np.repeat(y[None], n, 0), np.outer(np.sin(a), r)], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(n), np.arange(m), indexing="ij"); q = lambda i, j: (i % n) * m + j % m; return v, np.stack([q(i, j), q(i, j + 1), q(i + 1, j + 1), q(i + 1, j)], -1).reshape(-1, 4)
    R = np.concatenate([rr, (rr - .035)[::-1]]); Y = np.concatenate([yy, yy[::-1]]); v, f = shell(R, Y); o = mesh("bulb", v, f[:, ::-1]); [o.data.materials.append(m) for m in mats]; imp = np.array([.25, .1, .5]); parts = fracture(o.data, 80, imp, "g"); print("@@ hourglass pieces", len(parts), f"{time.time() - t0:.0f} s", flush=True)
    for y in (-1.26, 1.26): v, f = shell(np.array([.02, 1.02, 1.06, 1.02, .02]), np.array([-.07, -.07, 0, .07, .07]) + y); mesh("plate", v, f[:, ::-1], steel, smooth=False)
    for i in range(4): q = i / 4 * 2 * math.pi + .6; v, f = shell(np.array([.035, .055, .035, .035, .055, .035]), np.linspace(-1.2, 1.2, 6)); mesh("rod", v + np.array([.90 * math.cos(q), 0, .90 * math.sin(q)]), f[:, ::-1], gold)
    sand = glow("sand", (.12, 1, .36), 3.2).m; v, f = shell(np.array([.001, .60, .74, .55, .22, .001]), np.array([-1.12, -1.12, -.94, -.70, -.46, -.36])); mesh("heap", v, f[:, ::-1], sand); v, f = shell(np.array([.010, .012, .010]), np.array([-.45, 0, .3])); mesh("thread", v, f[:, ::-1], sand); v, f = shell(np.array([.001, .16, .001]), np.array([.02, .22, .24])); mesh("last", v, f[:, ::-1], sand)
    rig(.9); hit, boom = .06, .36; crack_burst(parts, imp, hit, boom, 0, 1.6); gm = glow("grain", (.12, 1, .36), 5).m; dust(420, (0, -.6, 0), boom, (.006, .018), 3.6, gm); point((0, -.8, 0), 26, (.12, 1, .36), .3); k = tt / tt[-1]; cam = camera(lens=52); a = .45 - .35 * k; d = 6.7 - .9 * k; anim_cam(cam, np.stack([d * np.sin(a), .5 - .2 * k, d * np.cos(a)], 1), np.zeros((F, 3)))
print("@@ ready", f"{time.time() - t0:.0f} s", flush=True)
fr = [int(q) for q in A["f"].split(",")] if "f" in A else range(int(A.get("a", 0)), int(A.get("b", F)), int(A.get("step", 1))); render(A.get("out", f"{WHAT}_{SHOT}"), fr)
