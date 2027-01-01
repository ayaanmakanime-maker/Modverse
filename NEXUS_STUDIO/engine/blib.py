"""Shared helpers for every 3D scene. Runs inside the bpy module (Blender 5.0, Cycles on the CPU). Everything is generated from fixed seeds."""
import bpy, bmesh, math, os, sys, time, numpy as np
from mathutils import Vector, Quaternion, Matrix, Euler
from bpy_extras import anim_utils
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")); FPS = 30
EMERALD, GOLD, WHITE, DEEP = (0.05, 1.0, 0.24), (1.0, 0.52, 0.14), (1.0, 0.98, 0.93), (0.0, 0.18, 0.09)

# ---------------------------------------------------------------- noise (gradient noise on a hashed lattice, vectorised)
_P = np.random.default_rng(7).permutation(256).astype(np.int64); _P = np.concatenate([_P, _P, _P])
_G = np.random.default_rng(8).normal(size=(256, 3)); _G /= np.linalg.norm(_G, axis=1)[:, None]
def noise(p):
    p = np.asarray(p, float); i = np.floor(p).astype(np.int64); f = p - i; u = f * f * f * (f * (f * 6 - 15) + 10); i &= 255; r = np.zeros(p.shape[:-1])
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                h = _P[_P[_P[(i[..., 0] + dx) & 255] + ((i[..., 1] + dy) & 255)] + ((i[..., 2] + dz) & 255)]; g = _G[h]; d = f - np.array([dx, dy, dz])
                w = (u[..., 0] if dx else 1 - u[..., 0]) * (u[..., 1] if dy else 1 - u[..., 1]) * (u[..., 2] if dz else 1 - u[..., 2]); r += w * (g * d).sum(-1)
    return r * 1.6
def fbm(p, o=5, lac=2.03, g=0.5):
    a, s, r = 1.0, np.zeros(p.shape[:-1]), 0.0; q = np.asarray(p, float)
    for _ in range(o): s = s + a * noise(q); r += a; q = q * lac + 17.3; a *= g
    return s / r
def ridged(p, o=5): 
    a, s, r = 1.0, np.zeros(p.shape[:-1]), 0.0; q = np.asarray(p, float)
    for _ in range(o): s = s + a * (1 - np.abs(noise(q)) * 1.7) ** 2; r += a; q = q * 2.07 + 9.1; a *= 0.5
    return s / r
def sm(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

# ---------------------------------------------------------------- scene
def reset(w=1080, h=1920, spp=24, transparent=True, blur=0.5, bounces=4):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = "CYCLES"; c = s.cycles
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, 100; s.render.fps = FPS; s.render.film_transparent = transparent
    c.device = "CPU"; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.04; c.adaptive_min_samples = 8; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.denoising_input_passes = "RGB_ALBEDO_NORMAL"; c.denoising_prefilter = "FAST"
    c.max_bounces = bounces; c.diffuse_bounces = 1; c.glossy_bounces = 3; c.transmission_bounces = 4; c.transparent_max_bounces = 8; c.volume_bounces = 0; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4; c.blur_glossy = 0.6; c.use_light_tree = True
    s.render.use_persistent_data = True; s.render.threads_mode = "FIXED"; s.render.threads = 4; s.render.use_motion_blur = blur > 0; s.render.motion_blur_shutter = blur
    s.view_settings.view_transform = "Raw" if False else s.view_settings.view_transform
    i = s.render.image_settings; i.file_format = "OPEN_EXR"; i.color_mode = "RGBA"; i.color_depth = "16"; i.exr_codec = "DWAA"
    return s
def link(o): bpy.context.scene.collection.objects.link(o); return o
def world_env(path=None, strength=1.0, rot=0.0, color=(0, 0, 0)):
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True; n = w.node_tree; n.nodes.clear(); bg = n.nodes.new("ShaderNodeBackground"); out = n.nodes.new("ShaderNodeOutputWorld"); n.links.new(bg.outputs[0], out.inputs[0]); bg.inputs[1].default_value = strength; bg.inputs[0].default_value = (*color, 1); mp = None
    if path:
        t = n.nodes.new("ShaderNodeTexEnvironment"); t.image = bpy.data.images.load(path); mp = n.nodes.new("ShaderNodeMapping"); tc = n.nodes.new("ShaderNodeTexCoord"); n.links.new(tc.outputs["Generated"], mp.inputs[0]); n.links.new(mp.outputs[0], t.inputs[0]); n.links.new(t.outputs[0], bg.inputs[0]); mp.inputs["Rotation"].default_value = (0, 0, rot)
    return w, mp
def camera(loc=(0, 0, 5), look=(0, 0, 0), lens=50, up=(0, 1, 0), fstop=None, focus=None):
    d = bpy.data.cameras.new("cam"); o = link(bpy.data.objects.new("cam", d)); d.sensor_fit = "VERTICAL"; d.sensor_height = 36; d.lens = lens; d.clip_start = 0.001; d.clip_end = 500; o.rotation_mode = "QUATERNION"; aim(o, loc, look, up); bpy.context.scene.camera = o
    if fstop: d.dof.use_dof = True; d.dof.aperture_fstop = fstop; d.dof.focus_distance = focus or (Vector(look) - Vector(loc)).length
    return o
def aim_q(loc, look, up=(0, 1, 0)):
    z = (Vector(loc) - Vector(look)).normalized(); x = Vector(up).cross(z); x = x.normalized() if x.length > 1e-6 else Vector((1, 0, 0)); y = z.cross(x); return Matrix((x, y, z)).transposed().to_quaternion()
def aim(o, loc, look, up=(0, 1, 0)): o.location = loc; o.rotation_quaternion = aim_q(loc, look, up)
def sun(d=(-1, 1, 1), e=4.0, col=WHITE, ang=0.6):
    l = bpy.data.lights.new("sun", "SUN"); l.energy = e; l.color = col; l.angle = math.radians(ang); o = link(bpy.data.objects.new("sun", l)); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector(d).to_track_quat("Z", "Y"); return o
def area(loc, look, size, e, col=WHITE, sy=None):
    l = bpy.data.lights.new("area", "AREA"); l.energy = e; l.color = col; l.size = size
    if sy: l.shape = "RECTANGLE"; l.size_y = sy
    o = link(bpy.data.objects.new("area", l)); o.location = loc; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = (Vector(loc) - Vector(look)).to_track_quat("Z", "Y"); return o
def point(loc, e, col=WHITE, r=0.05): l = bpy.data.lights.new("pt", "POINT"); l.energy = e; l.color = col; l.shadow_soft_size = r; o = link(bpy.data.objects.new("pt", l)); o.location = loc; return o

# ---------------------------------------------------------------- meshes
def mesh(name, v, f, mat=None, attrs=None, smooth=False, loc=(0, 0, 0), mat_idx=None):
    """v: (n,3); f: (m,3|4) int array or list of index lists; attrs: {name: (n,) or (n,3)}"""
    me = bpy.data.meshes.new(name); v = np.asarray(v, np.float32)
    if isinstance(f, np.ndarray):
        k = f.shape[1]; me.vertices.add(len(v)); me.vertices.foreach_set("co", v.ravel()); me.loops.add(f.size); me.loops.foreach_set("vertex_index", f.astype(np.int32).ravel()); me.polygons.add(len(f)); me.polygons.foreach_set("loop_start", np.arange(0, f.size, k, dtype=np.int32))
        me.update(calc_edges=True); me.validate(clean_customdata=False)
    else: me.from_pydata(v.tolist(), [], f); me.update()
    if smooth: me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    if mat_idx is not None: me.polygons.foreach_set("material_index", np.asarray(mat_idx, np.int32))
    for k, a in (attrs or {}).items():
        a = np.asarray(a, np.float32)
        if a.ndim == 1: me.attributes.new(k, "FLOAT", "POINT").data.foreach_set("value", a)
        else: me.attributes.new(k, "FLOAT_COLOR", "POINT").data.foreach_set("color", np.concatenate([a, np.ones((len(a), 1), np.float32)], 1).ravel())
    o = link(bpy.data.objects.new(name, me)); o.location = loc
    for m in (mat if isinstance(mat, (list, tuple)) else [mat] if mat else []): me.materials.append(m)
    return o
def join_np(parts):
    """[(v,f3,attrs)] -> one"""
    V, F, A, n = [], [], {}, 0
    for v, f, a in parts:
        V.append(v); F.append(f + n); n += len(v)
        for k in a: A.setdefault(k, []).append(a[k])
    return np.concatenate(V), np.concatenate(F), {k: np.concatenate(q) for k, q in A.items()}
BOX_V = np.array([[x, y, z] for z in (0, 1) for y in (-.5, .5) for x in (-.5, .5)], float); BOX_F = np.array([[0, 2, 1], [1, 2, 3], [4, 5, 6], [5, 7, 6], [0, 1, 4], [1, 5, 4], [2, 6, 3], [3, 6, 7], [0, 4, 2], [2, 4, 6], [1, 3, 5], [3, 7, 5]])
def boxes(org, ax, ay, az, sx, sy, sz):
    """many boxes at once: base centre org (n,3), unit axes, sizes"""
    n = len(org); v = org[:, None] + BOX_V[None, :, 0:1] * (ax * sx[:, None])[:, None] + BOX_V[None, :, 1:2] * (ay * sy[:, None])[:, None] + BOX_V[None, :, 2:3] * (az * sz[:, None])[:, None]; f = (BOX_F[None] + 8 * np.arange(n)[:, None, None]).reshape(-1, 3); return v.reshape(-1, 3), f
def cones(org, ax, ay, az, r, h, k=4):
    n = len(org); t = np.arange(k) / k * 2 * np.pi + math.pi / k; ring = org[:, None] + r[:, None, None] * (np.cos(t)[None, :, None] * ax[:, None] + np.sin(t)[None, :, None] * ay[:, None]); tip = org + az * h[:, None]; v = np.concatenate([ring, tip[:, None]], 1).reshape(-1, 3)
    f = np.array([[i, (i + 1) % k, k] for i in range(k)]); return v, (f[None] + (k + 1) * np.arange(n)[:, None, None]).reshape(-1, 3)

# ---------------------------------------------------------------- materials
class Mat:
    def __init__(s, name, base=(.5, .5, .5), metal=0.0, rough=0.5, emit=None, es=0.0, ior=1.5, alpha=1.0, spec=0.5, coat=0.0, trans=0.0):
        s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.n = s.t.nodes; s.n.clear(); s.out = s.n.new("ShaderNodeOutputMaterial"); s.b = s.n.new("ShaderNodeBsdfPrincipled"); s.l(s.b.outputs[0], s.out.inputs[0]); i = s.b.inputs
        i["Base Color"].default_value = (*base, 1); i["Metallic"].default_value = metal; i["Roughness"].default_value = rough; i["IOR"].default_value = ior; i["Alpha"].default_value = alpha; i["Specular IOR Level"].default_value = spec; i["Coat Weight"].default_value = coat; i["Transmission Weight"].default_value = trans
        if emit: i["Emission Color"].default_value = (*emit, 1); i["Emission Strength"].default_value = es
    def l(s, a, b): s.t.links.new(a, b)
    def node(s, kind, **kw):
        q = s.n.new("ShaderNode" + kind)
        for k, v in kw.items():
            if k.startswith("i_"): q.inputs[int(k[2:]) if k[2:].isdigit() else k[2:].replace("_", " ")].default_value = v
            else: setattr(q, k, v)
        return q
    def attr(s, name): return s.node("Attribute", attribute_name=name)
    def noise(s, scale, detail=4, rough=0.6, coord="Object", vec=None, dist=0.0):
        q = s.node("TexNoise"); q.inputs["Scale"].default_value = scale; q.inputs["Detail"].default_value = detail; q.inputs["Roughness"].default_value = rough; q.inputs["Distortion"].default_value = dist; s.l(vec or s.node("TexCoord").outputs[coord], q.inputs["Vector"]); return q.outputs[0]
    def math(s, op, a, b=None, clamp=False):
        q = s.node("Math", operation=op, use_clamp=clamp)
        for k, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (int, float)): q.inputs[k].default_value = v
            else: s.l(v, q.inputs[k])
        return q.outputs[0]
    def ramp(s, x, a, b, lo=0.0, hi=1.0): q = s.node("MapRange", interpolation_type="SMOOTHSTEP"); s.l(x, q.inputs[0]); [q.inputs[i + 1].default_value.__class__ and setattr(q.inputs[i + 1], "default_value", v) for i, v in enumerate((a, b, lo, hi))]; return q.outputs[0]
    def mix(s, fac, a, b):
        q = s.node("Mix", data_type="RGBA"); ins = [i for i in q.inputs if i.type == "RGBA"]
        if isinstance(fac, (int, float)): q.inputs[0].default_value = fac
        else: s.l(fac, q.inputs[0])
        for i, v in zip(ins, (a, b)):
            if isinstance(v, tuple): i.default_value = (*v, 1)
            else: s.l(v, i)
        return [o for o in q.outputs if o.type == "RGBA"][0]
    def bump(s, h, strength=0.3, dist=0.02): q = s.node("Bump"); q.inputs["Strength"].default_value = strength; q.inputs["Distance"].default_value = dist; s.l(h, q.inputs["Height"]); s.l(q.outputs[0], s.b.inputs["Normal"]); return s
    def set(s, name, v): s.l(v, s.b.inputs[name]) if not isinstance(v, (int, float, tuple)) else setattr(s.b.inputs[name], "default_value", v); return s
def metal(name, base, rough=0.28, scale=6.0, scratch=0.25, var=0.18):
    m = Mat(name, base, 1.0, rough); n = m.noise(scale, 6, 0.65); m.set("Roughness", m.ramp(n, 0.3, 0.75, max(0.03, rough - var), rough + var)); h = m.noise(scale * 7, 5, 0.7); m.bump(h, scratch, 0.01); return m
def glow(name, col, s): m = Mat(name, (0, 0, 0), 0, 1, col, s); return m

# ---------------------------------------------------------------- animation
def channel(o, path, arr, f0=0):
    """arr (frames, k): one value per frame, straight lines between frames"""
    ad = o.animation_data_create()
    if ad.action is None: a = bpy.data.actions.new(o.name); sl = a.slots.new(id_type=o.id_type, name=o.name); ad.action = a; ad.action_slot = sl
    cb = anim_utils.action_ensure_channelbag_for_slot(ad.action, ad.action_slot); arr = np.asarray(arr, float); arr = arr[:, None] if arr.ndim == 1 else arr; n = len(arr); t = np.arange(f0, f0 + n, dtype=float)
    for k in range(arr.shape[1]):
        fc = cb.fcurves.new(path, index=k); fc.keyframe_points.add(n); co = np.empty(2 * n); co[0::2] = t; co[1::2] = arr[:, k]; fc.keyframe_points.foreach_set("co", co); fc.keyframe_points.foreach_set("interpolation", np.ones(n, np.int32)); fc.extrapolation = "LINEAR"; fc.update()
def anim(o, loc=None, quat=None, scale=None, color=None, f0=0):
    if loc is not None: channel(o, "location", loc, f0)
    if quat is not None:
        q = np.asarray(quat, float).copy()
        for i in range(1, len(q)):
            if np.dot(q[i], q[i - 1]) < 0: q[i] = -q[i]
        o.rotation_mode = "QUATERNION"; channel(o, "rotation_quaternion", q, f0)
    if scale is not None: s = np.asarray(scale, float); channel(o, "scale", s if s.ndim == 2 else np.repeat(s[:, None], 3, 1), f0)
    if color is not None: channel(o, "color", color, f0)
def anim_cam(o, locs, looks, ups=None, lens=None, focus=None):
    n = len(locs); anim(o, locs, [tuple(aim_q(locs[i], looks[i], ups[i] if ups is not None else (0, 1, 0))) for i in range(n)])
    if lens is not None: channel(o.data, "lens", lens)
    if focus is not None: channel(o.data, "dof.focus_distance", focus)
def qmul(a, b): w, x, y, z = np.moveaxis(a, -1, 0); W, X, Y, Z = np.moveaxis(b, -1, 0); return np.stack([w * W - x * X - y * Y - z * Z, w * X + x * W + y * Z - z * Y, w * Y - x * Z + y * W + z * X, w * Z + x * Y - y * X + z * W], -1)
def qaxis(ax, ang): ang = np.asarray(ang, float); s = np.sin(ang / 2); return np.stack([np.cos(ang / 2), ax[0] * s, ax[1] * s, ax[2] * s], -1)
def qrot(q, v): u = q[..., 1:]; w = q[..., :1]; t = 2 * np.cross(u, v); return v + w * t + np.cross(u, t)

# ---------------------------------------------------------------- render
def args():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]; return {q.split("=")[0]: (q.split("=")[1] if "=" in q else "1") for q in a}
def render(name, frames, out=None):
    s = bpy.context.scene; d = out or os.path.join(ROOT, "renders/seq", name); os.makedirs(d, exist_ok=True); t0 = time.time(); k = 0
    for f in frames:
        p = os.path.join(d, f"{f:04d}.exr")
        if os.path.exists(p) and os.path.getsize(p) > 1000 and "force" not in args(): continue
        s.frame_set(f); s.render.filepath = p[:-4] + ".tmp.exr"; bpy.ops.render.render(write_still=True); os.replace(p[:-4] + ".tmp.exr", p); k += 1
        if k in (1, 2) or k % 20 == 0: print(f"@@ {name} frame {f}: {(time.time() - t0) / k:.1f} s each", flush=True)
    print(f"@@ {name} done: {k} frames in {time.time() - t0:.0f} s", flush=True)
