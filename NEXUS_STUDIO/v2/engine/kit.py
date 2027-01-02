"""Building kit for the sets (runs inside Blender's Python). Everything is modelled here from simple parts and CC0 surfaces; every lamp belongs to a light group, so the
film can switch, colour and shadow each group later without rendering again. Coordinates: metres, z up, the camera usually looks towards +y."""
import sys, os, math; H_ = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(H_ + "/../.."); sys.path[:0] = [H_, R + "/engine"]
import bpy, numpy as np
from mathutils import Matrix, Vector
from blib import mesh, sm, noise, fbm
TEX = R + "/v2/assets/tex"; GROUPS = ("key", "amb", "prac", "fx"); FONT = R + "/assets/fonts/archivo-Archivo.ttf"
V = lambda *a: np.array(a, float)
def start(W=1080, H=1920, scale=1.0, spp=48, over=.04, threads=4, bounces=4, fast=False):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = "CYCLES"; c = s.cycles; c.device = "CPU"; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .035; c.adaptive_min_samples = max(8, spp // 4); c.use_denoising = False; c.max_bounces = bounces; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transmission_bounces = 2; c.transparent_max_bounces = 6; c.volume_bounces = 0
    c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 3; c.sample_clamp_direct = 20; c.blur_glossy = .5; c.use_light_tree = True; c.use_auto_tile = False; c.pixel_filter_type = "BLACKMAN_HARRIS"; c.filter_width = 1.5; r = s.render; r.resolution_x, r.resolution_y, r.resolution_percentage = int(round(W * scale * (1 + 2 * over))), int(round(H * scale * (1 + 2 * over))), 100; r.film_transparent = True; r.use_persistent_data = True; r.threads_mode = "FIXED"; r.threads = threads; s.view_settings.view_transform = "Raw"
    vl = s.view_layers[0]; vl.use_pass_z = True; vl.cycles.denoising_store_passes = True
    for g in GROUPS: q = vl.lightgroups.add(); q.name = g
    q = vl.aovs.add(); q.name = "wet"; q.type = "VALUE"
    w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0, 0, 0, 1); w.lightgroup = "amb"; return s
def world(col=(.010, .014, .024), k=1.0): w = bpy.context.scene.world; b = w.node_tree.nodes["Background"]; b.inputs[0].default_value = (*col, 1); b.inputs[1].default_value = k
# ---------------------------------------------------------------- surfaces
_M = {}
def mat(name, tex=None, size=2.0, tint=(1, 1, 1), flat=None, rough=(.45, .7), metal=0.0, bump=.35, wet=0.0, emit=0.0, ecol=None, grime=0.0, coat=0.0, spec=.5, noise_=0.0):
    """tex: picture set in v2/assets/tex laid on from all sides (no unwrapping); size: metres per repeat; flat: one colour instead; rough: range; wet: share of puddles; grime: dark clouds"""
    if name in _M: return _M[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]; b.inputs["Metallic"].default_value = metal; b.inputs["Specular IOR Level"].default_value = spec; b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = .08; co = N.new("ShaderNodeTexCoord"); geo = N.new("ShaderNodeNewGeometry")
    def pic(k, cs): n = N.new("ShaderNodeTexImage"); p = next(f"{TEX}/{tex}_{k}.{e}" for e in ("jpg", "png") if os.path.exists(f"{TEX}/{tex}_{k}.{e}")); n.image = bpy.data.images.load(p, check_existing=True); n.image.colorspace_settings.name = cs; n.projection = "BOX"; n.projection_blend = .25; L.new(mp.outputs[0], n.inputs[0]); return n
    mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / size,) * 3; L.new(geo.outputs["Position"] if name.startswith("w:") else co.outputs["Object"], mp.inputs[0]); hgt = None
    def mul(a, col): x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1; L.new(a, x.inputs[6]); x.inputs[7].default_value = (*col, 1); return x.outputs[2]
    def rng(a, lo, hi, a0=0, a1=1): x = N.new("ShaderNodeMapRange"); x.inputs[1].default_value, x.inputs[2].default_value, x.inputs[3].default_value, x.inputs[4].default_value = a0, a1, lo, hi; L.new(a, x.inputs[0]); return x.outputs[0]
    def math_(op, a, b): x = N.new("ShaderNodeMath"); x.operation = op; [L.new(v, x.inputs[i]) if hasattr(v, "is_output") else setattr(x.inputs[i], "default_value", v) for i, v in enumerate((a, b))]; return x.outputs[0]
    if tex: col = mul(pic("diff", "sRGB").outputs[0], tint); ro = rng(pic("rough", "Non-Color").outputs[0], *rough, .1, .9); hgt = pic("disp", "Non-Color").outputs[0]
    else: rgb = N.new("ShaderNodeRGB"); rgb.outputs[0].default_value = (*(flat or tint), 1); col = rgb.outputs[0]; v_ = N.new("ShaderNodeValue"); v_.outputs[0].default_value = sum(rough) / 2; ro = v_.outputs[0]
    if grime or wet or noise_:
        nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = .55; nz.inputs["Detail"].default_value = 6; nz.inputs["Roughness"].default_value = .62; L.new(geo.outputs["Position"], nz.inputs["Vector"])
    if grime: g = rng(nz.outputs[0], 1 - grime, 1, .35, .68); x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1; L.new(col, x.inputs[6]); cb = N.new("ShaderNodeCombineColor"); [L.new(g, cb.inputs[i]) for i in range(3)]; L.new(cb.outputs[0], x.inputs[7]); col = x.outputs[2]
    if wet: n2 = N.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = .33; n2.inputs["Detail"].default_value = 4; L.new(geo.outputs["Position"], n2.inputs["Vector"]); pu = rng(n2.outputs[0], 1, 0, .5 - .5 * (wet - .5) - .07, .5 - .5 * (wet - .5) + .05); dry = math_("MULTIPLY", ro, 1.0); x = N.new("ShaderNodeMix"); L.new(pu, x.inputs[0]); x.inputs[2].default_value = .055; L.new(dry, x.inputs[3]); ro = x.outputs[0]; k = rng(pu, .45, 1.0); cb = N.new("ShaderNodeCombineColor"); [L.new(k, cb.inputs[i]) for i in range(3)]; x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1; L.new(col, x.inputs[6]); L.new(cb.outputs[0], x.inputs[7]); col = x.outputs[2]
    L.new(col, b.inputs["Base Color"]); L.new(ro, b.inputs["Roughness"])
    if wet: ao = N.new("ShaderNodeOutputAOV"); ao.aov_name = "wet"; L.new(rng(pu, .10, 1.0), ao.inputs["Value"])
    if hgt is not None and bump: bp = N.new("ShaderNodeBump"); bp.inputs["Distance"].default_value = .012 * size; (L.new(rng(pu, bump * .08, bump), bp.inputs["Strength"]) if wet else setattr(bp.inputs["Strength"], "default_value", bump)); L.new(hgt, bp.inputs["Height"]); L.new(bp.outputs[0], b.inputs["Normal"])
    if emit: b.inputs["Emission Color"].default_value = (*(ecol or flat or tint), 1); b.inputs["Emission Strength"].default_value = emit
    _M[name] = m; return m
def glow(name, col, k): return mat(name, flat=(.01, .01, .01), emit=k, ecol=col)
def picture(name, path, k=1.0, emit=True, col=(1, 1, 1)):
    """a picture on a surface with its own uv, shining or lit"""
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]; t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(path, check_existing=True); b.inputs["Roughness"].default_value = .35
    if emit: L.new(t.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = k; b.inputs["Base Color"].default_value = (.01, .01, .012, 1)
    else: L.new(t.outputs[0], b.inputs["Base Color"])
    return m
# ---------------------------------------------------------------- shapes
def tag(o, group=None, mv=None, screen=None, cast=True, floor=0.0, cam=True):
    """group: light group of a shining thing; mv: name of its movement; screen: name of a live picture that is put on in the film; cast: throws shadows in the haze; floor: strength of NEXUS' mirror image"""
    if group: o.lightgroup = group
    if mv: o["mv"] = mv
    if screen: o["screen"] = screen
    o["cast"] = int(cast); o["floor"] = float(floor); o.visible_camera = cam; return o
def box(name, c, size, m=None, rot=None, bevel=0.0, **k):
    w, d, h = np.array(size, float) / 2; v = [(x, y, z) for x in (-w, w) for y in (-d, d) for z in (-h, h)]; o = mesh(name, v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m); o.location = tuple(c)
    if rot: o.rotation_euler = [math.radians(a) for a in rot]
    if bevel: b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = 2; b.limit_method = "ANGLE"
    return tag(o, **k)
def boxes(name, C, S, m=None, **k):
    """many boxes in one object: centres (n,3), sizes (n,3)"""
    C, S = np.asarray(C, float), np.broadcast_to(np.asarray(S, float), np.shape(C)); q = np.array([(x, y, z) for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)]); v = (C[:, None] + q[None] * S[:, None]).reshape(-1, 3); f = np.array([(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); return tag(mesh(name, v, (f[None] + 8 * np.arange(len(C))[:, None, None]).reshape(-1, 4), m), **k)
def sweep(name, path, prof, m=None, closed=False, up=(0, 0, 1), smooth=False, flip=False, **k):
    """a profile (k,2) pulled along a path (n,3)"""
    P = np.asarray(path, float); Q = np.asarray(prof, float); n, q = len(P), len(Q); T = np.roll(P, -1, 0) - np.roll(P, 1, 0) if closed else np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; U = np.asarray(up, float); X = np.cross(T, U); X /= np.maximum(np.linalg.norm(X, axis=1)[:, None], 1e-9); Y = np.cross(X, T); v = (P[:, None] + X[:, None] * Q[None, :, :1] + Y[:, None] * Q[None, :, 1:]).reshape(-1, 3); f = [(i * q + j, i * q + (j + 1) % q, ((i + 1) % n) * q + (j + 1) % q, ((i + 1) % n) * q + j) for i in range(n if closed else n - 1) for j in range(q)]
    if not closed: f += [tuple(range(q))[::-1], tuple((n - 1) * q + j for j in range(q))]
    return tag(mesh(name, v, f, m, smooth=smooth), **k)
def tube(name, a, b, r, m=None, n=16, **k): a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; u = (0, 0, 1) if abs(d[2]) < .9 * np.linalg.norm(d) else (0, 1, 0); t = np.linspace(0, 2 * np.pi, n, endpoint=False); return sweep(name, [a, b], np.c_[np.cos(t), np.sin(t)] * r, m, up=u, smooth=n > 10, **k)
def pipe(name, path, r, m=None, n=12, **k): t = np.linspace(0, 2 * np.pi, n, endpoint=False); return sweep(name, path, np.c_[np.cos(t), np.sin(t)] * r, m, up=(.01, .02, 1), smooth=True, **k)
def ring(name, c, r0, r1, th, m=None, n=128, axis="y", a0=0.0, a1=360.0, **k):
    """flat ring (r0..r1) of thickness th around an axis"""
    full = a1 - a0 >= 359.9; t = np.radians(np.linspace(a0, a1, n, endpoint=not full)); e = np.stack([np.sin(t), 0 * t, np.cos(t)], 1) if axis == "y" else np.stack([np.cos(t), np.sin(t), 0 * t], 1); ax = V(0, 1, 0) if axis == "y" else V(0, 0, 1); v = np.concatenate([e * r0 - ax * th / 2, e * r1 - ax * th / 2, e * r1 + ax * th / 2, e * r0 + ax * th / 2]) + np.asarray(c, float); f = [(a * n + i, a * n + (i + 1) % n, ((a + 1) % 4) * n + (i + 1) % n, ((a + 1) % 4) * n + i) for a in range(4) for i in range(n if full else n - 1)]
    if not full: f += [(0, n, 2 * n, 3 * n), (n - 1, 4 * n - 1, 3 * n - 1, 2 * n - 1)]
    return tag(mesh(name, v, f, m), **k)
def disc(name, c, r, th, m=None, n=64, axis="y", **k):
    t = np.linspace(0, 2 * np.pi, n, endpoint=False); e = np.stack([np.sin(t), 0 * t, np.cos(t)], 1) if axis == "y" else np.stack([np.cos(t), np.sin(t), 0 * t], 1); ax = V(0, 1, 0) if axis == "y" else V(0, 0, 1); v = np.concatenate([e * r - ax * th / 2, e * r + ax * th / 2]) + np.asarray(c, float); return tag(mesh(name, v, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], m), **k)
def gear(name, c, r, teeth, th, m=None, spokes=5, hole=.62, hub=.16, **k):
    """toothed wheel around the y axis; r: pitch radius"""
    md = 2 * r / teeth; n = teeth * 8; a = np.linspace(0, 2 * np.pi, n, endpoint=False); ph = (np.arange(n) % 8); rr = np.where((ph == 1) | (ph == 2) | (ph == 3), r + md * .95, np.where((ph == 0) | (ph == 4), r + md * .05, r - md * 1.15)); e = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); ri = r * hole if spokes else r * hub; y = V(0, th / 2, 0); v = np.concatenate([e * ri - y, e * rr[:, None] - y, e * rr[:, None] + y, e * ri + y]); f = [(q * n + i, q * n + (i + 1) % n, ((q + 1) % 4) * n + (i + 1) % n, ((q + 1) % 4) * n + i) for q in range(4) for i in range(n)]; v = list(v); f = list(f); add = lambda V_, F_: (f.extend([tuple(int(x) + len(v) for x in q) for q in F_]), v.extend(V_))
    for i in range(spokes):
        t = 2 * np.pi * i / spokes; d, s_ = V(np.sin(t), 0, np.cos(t)), V(np.cos(t), 0, -np.sin(t)); w0, w1 = r * .085, r * .055; q = [d * r * hub * .6 + s_ * g * w0 + y * .7 * h for g in (-1, 1) for h in (-1, 1)] + [d * ri * 1.03 + s_ * g * w1 + y * .7 * h for g in (-1, 1) for h in (-1, 1)]; add(q, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    if spokes: n2 = 40; t = np.linspace(0, 2 * np.pi, n2, endpoint=False); e2 = np.stack([np.sin(t), 0 * t, np.cos(t)], 1) * r * hub; add(np.concatenate([e2 - y * 1.5, e2 + y * 1.5]), [tuple(range(n2)), tuple(range(2 * n2 - 1, n2 - 1, -1))] + [(i, (i + 1) % n2, n2 + (i + 1) % n2, n2 + i) for i in range(n2)])
    o = mesh(name, v, f, m); o.location = tuple(c); return tag(o, **k)
def text3(name, s, c, size, m=None, depth=.02, face_="-y", wght=None, al="CENTER", rot=0.0, bevel=.0, **k):
    """solid letters; face_: direction they look to; rot: turned in their plane, degrees clockwise"""
    cu = bpy.data.curves.new(name, "FONT"); cu.body = s; cu.size = size; cu.extrude = depth / 2; cu.align_x = al; cu.align_y = "CENTER"; cu.bevel_depth = bevel; cu.font = bpy.data.fonts.load(R + "/v2/assets/ArchivoBlack.ttf" if os.path.exists(R + "/v2/assets/ArchivoBlack.ttf") else FONT, check_existing=True); o = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(o); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    me.materials.clear(); me.materials.append(m) if m else None; B = {"-y": Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0))), "+y": Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0))), "+z": Matrix.Identity(3), "-x": Matrix(((0, 0, -1), (-1, 0, 0), (0, 1, 0))), "+x": Matrix(((0, 0, 1), (1, 0, 0), (0, 1, 0)))}[face_]; o.matrix_world = Matrix.Translation(Vector(c)) @ (B @ Matrix.Rotation(-math.radians(rot), 3, "Z")).to_4x4(); return tag(o, **k)
def quad(name, c, right, up, w, h, m=None, **k):
    """a flat picture surface with uv"""
    c, r, u = np.asarray(c, float), np.asarray(right, float), np.asarray(up, float); v = [c - r * w / 2 - u * h / 2, c + r * w / 2 - u * h / 2, c + r * w / 2 + u * h / 2, c - r * w / 2 + u * h / 2]; o = mesh(name, v, [(0, 1, 2, 3)], m); uv = o.data.uv_layers.new(name="uv"); [setattr(uv.data[i], "uv", q) for i, q in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)])]; return tag(o, **k)
def grid(name, X, Y, Z, m=None, uv=True, smooth=True, **k):
    """height field or any surface from three (h, w) arrays"""
    h, w = Z.shape; v = np.stack([X, Y, Z], -1).reshape(-1, 3); i = np.arange(h * w).reshape(h, w); f = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); o = mesh(name, v, f, m, smooth=smooth)
    if uv: l = o.data.uv_layers.new(name="uv"); q = f.ravel(); u_ = np.stack([(q % w) / (w - 1), (q // w) / (h - 1)], -1).astype(np.float32); l.data.foreach_set("uv", u_.ravel())
    return tag(o, **k)
def many(name, o, M):
    """linked copies of an object at the matrices M (n,4,4)"""
    for i, q in enumerate(M): c = o.copy(); c.name = f"{name}{i}"; c.matrix_world = Matrix(q.tolist()); bpy.context.scene.collection.objects.link(c)
    return o
# ---------------------------------------------------------------- lamps
LAMPS = []
def lamp(name, kind, loc, look, e, col=(1, 1, 1), size=.5, sy=None, group="key", spot=40, blend=.35, beam=0.0, soft=None):
    """kind: area spot point; beam: strength of the visible light beam in the haze (0 = none)"""
    l = bpy.data.lights.new(name, dict(area="AREA", spot="SPOT", point="POINT")[kind]); l.energy = e; l.color = col; o = bpy.data.objects.new(name, l); bpy.context.scene.collection.objects.link(o); loc, look = np.array(loc, float), np.array(look, float); o.location = loc; d = look - loc; o.rotation_euler = Vector(d).to_track_quat("-Z", "Y").to_euler()
    if kind == "area": l.shape = "RECTANGLE" if sy else "DISK"; l.size = size; l.size_y = sy or size
    elif kind == "spot": l.spot_size = math.radians(spot); l.spot_blend = blend; l.shadow_soft_size = size
    else: l.shadow_soft_size = size
    o.lightgroup = group; o.visible_camera = False; LAMPS.append(dict(name=name, kind=kind, loc=loc.tolist(), look=look.tolist(), e=e, col=list(col), size=size, sy=sy, group=group, spot=spot, blend=blend, beam=beam)); return o
def lookat(o, t): o.rotation_euler = Vector(np.asarray(t, float) - np.array(o.location)).to_track_quat("-Z", "Y").to_euler()
