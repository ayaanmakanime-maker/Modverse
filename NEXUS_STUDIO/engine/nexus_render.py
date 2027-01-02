"""Plays a saved performance on the rig and renders it with Cycles (transparent, linear light). usage: nexus_render.py job.json   (one job or a list of jobs)
job: perf (npz from Perf.save), out (folder), frames [a, b, step] or list, lights [...], spp, scale, blur, boxes (npz with crop boxes), world (colour), floor (bool), keep (save .blend)"""
import sys, os, json, time; R = os.path.abspath(os.path.join(os.path.dirname(__file__), "..")); sys.path.insert(0, R + "/engine")
import bpy, numpy as np, math
from mathutils import Matrix, Vector
from blib import channel, area, point, sun, world_env, link, mesh, Mat
import skel as S
def device():
    """NEXUS_DEVICE=GPU uses a graphics card when there is one (Metal on a Mac, otherwise OptiX, CUDA, HIP or oneAPI); the normal case is the processor"""
    if os.environ.get("NEXUS_DEVICE", "CPU").upper() != "GPU": return "CPU"
    pr = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("METAL", "OPTIX", "CUDA", "HIP", "ONEAPI"):
        try: pr.compute_device_type = kind
        except TypeError: continue                                                                # not built for this computer
        found = [d for d in pr.get_devices_for_type(kind) if d.type == kind]
        if found:
            for d in pr.devices: d.use = d.type == kind
            print("graphics card:", kind, [d.name for d in found], flush=True); return "GPU"
    print("no usable graphics card, the processor computes", flush=True); return "CPU"
def scene(spp=12, scale=1.0, blur=.5, bounces=3, threads=os.cpu_count() or 4, W=1080, H=1920):
    bpy.ops.wm.open_mainfile(filepath=R + "/character/models/NEXUS_CHARACTER.blend"); s = bpy.context.scene; c = s.cycles; s.render.engine = "CYCLES"; c.device = device(); c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.adaptive_min_samples = max(4, spp // 2); c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.denoising_input_passes = "RGB_ALBEDO_NORMAL"; c.denoising_prefilter = "FAST"; c.denoising_quality = "FAST" if hasattr(c, "denoising_quality") else c.denoising_quality
    c.max_bounces = bounces; c.diffuse_bounces = 1; c.glossy_bounces = 1; c.transmission_bounces = 0; c.transparent_max_bounces = 4; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 3; c.sample_clamp_direct = 12; c.use_light_tree = True; c.use_auto_tile = False
    s.render.film_transparent = True; s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = int(round(W * scale)), int(round(H * scale)), 100; s.render.fps = 30; s.render.use_persistent_data = True; s.render.threads_mode = "FIXED"; s.render.threads = threads; s.render.use_motion_blur = blur > 0; s.render.motion_blur_shutter = blur; s.render.use_compositing = s.render.use_sequencer = False; i = s.render.image_settings; i.file_format = "OPEN_EXR"; i.color_mode = "RGBA"; i.color_depth = "16"; i.exr_codec = "DWAA"; return s
def play(s, d, cache=None):
    """key frames for bones, face, eyes and camera; cache: folder with simulated cloth"""
    if cache:
        for p in sorted(os.listdir(cache)):
            if p.endswith(".pc2"):
                o = bpy.data.objects[p[:-4]]; [o.modifiers.remove(m) for m in list(o.modifiers) if m.type == "ARMATURE"]; m = o.modifiers.new("cloth", "MESH_CACHE"); m.cache_format = "PC2"; m.filepath = os.path.join(cache, p); m.frame_start = 0; o.modifiers.move(len(o.modifiers) - 1, 0)
    rig = bpy.data.objects["NEXUS_rig"]; n = len(d["root"]); s.frame_start, s.frame_end = 0, n - 1
    for k in d.files:
        if k.startswith("q|loc|"): channel(rig, f'pose.bones["{k[6:]}"].location', d[k])
        elif k.startswith("q|"): channel(rig, f'pose.bones["{k[2:]}"].rotation_quaternion', d[k])
    channel(rig, 'pose.bones["root"].location', d["root"]); channel(rig, 'pose.bones["hips"].location', d["hips"])
    for k in d.files:
        if k.startswith("s|"):
            o, b = k[2:].split("|"); kb = bpy.data.objects[o].data.shape_keys; a = d[k]
            if b in kb.key_blocks and np.abs(a).max() > 1e-4: channel(kb, f'key_blocks["{b}"].value', a)
    for sd in "LR": g = bpy.data.objects["gaze." + sd]; b = np.array(g.location); channel(g, "location", b + np.c_[d["gaze"][:, 0], d["gaze"][:, 1], np.zeros(n)])
    if "cam_loc" in d.files:
        c = bpy.data.cameras.new("cam"); o = link(bpy.data.objects.new("cam", c)); c.sensor_fit = "VERTICAL"; c.sensor_height = 36; c.clip_start = .01; o.rotation_mode = "QUATERNION"; M = d["cam_R"]; q = S.m2q(np.stack([M[:, 0], M[:, 1], -M[:, 2]], -1)); channel(o, "location", d["cam_loc"]); channel(o, "rotation_quaternion", q); channel(c, "lens", d["cam_lens"]); s.camera = o
def lights(s, L, d, world=(.006, .007, .010)):
    """[{kind, loc, look, size, sy, e, col, follow, keys: [(frame, energy)]}]; follow: moves with NEXUS"""
    world_env(color=tuple(world)); base = d["root"]; n = len(base); R0 = S.R0["root"]; base = base @ R0.T; out = []
    for l in L:
        if l.get("kind", "area") == "area": o = area(l["loc"], l["look"], l.get("size", 1), l["e"], tuple(l.get("col", (1, 1, 1))), l.get("sy"))
        elif l["kind"] == "point": o = point(l["loc"], l["e"], tuple(l["col"]), l.get("size", .05))
        else: o = sun(l["loc"], l["e"], tuple(l["col"]), l.get("size", 1))
        if l.get("follow", True): channel(o, "location", np.array(l["loc"]) + base * [1, 1, 0])
        if "keys" in l: k = np.array(l["keys"], float); channel(o.data, "energy", np.interp(np.arange(n), k[:, 0], k[:, 1]))
        out.append(o)
    o = point((0, -.155, .26), .35, (1, .05, .03), .03); o.name = "eye glow"; o.data.use_shadow = False; o.parent = bpy.data.objects["NEXUS_rig"]; o.parent_type = "BONE"; o.parent_bone = "head"          # the glow of his eyes turns with his head
    return out
def props(P, d):
    """things he touches, rendered together with him so that contact, shadows and light are real. P: {name: {kind: box|ball|plane, size, center, col, emit, rough, holdout, image}}; their movement comes from the performance file"""
    for nm, q in (P or {}).items():
        w, t, h = q["size"]; c = q.get("center", (0, 0, 0))
        if q.get("kind") == "ball": bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=w / 2); o = bpy.context.object; o.name = nm; bpy.ops.object.shade_smooth()
        else:
            v = [(c[0] + x * w / 2, c[1] + y * t / 2, c[2] + z * h / 2) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]; o = mesh(nm, v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], None)
            if q.get("bevel"): b = o.modifiers.new("edge", "BEVEL"); b.width = q["bevel"]; b.segments = 3
        m = bpy.data.materials.new(nm); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*q.get("col", (.02, .02, .025)), 1); b.inputs["Roughness"].default_value = q.get("rough", .3); b.inputs["Metallic"].default_value = q.get("metal", 0)
        if q.get("emit"): b.inputs["Emission Color"].default_value = (*q.get("ecol", q.get("col", (1, 1, 1))), 1); b.inputs["Emission Strength"].default_value = q["emit"]
        o.data.materials.clear(); o.data.materials.append(m); o.is_holdout = bool(q.get("holdout")); o.is_shadow_catcher = bool(q.get("catch")); o.visible_camera = q.get("seen", True); o.rotation_mode = "QUATERNION"; channel(o, "location", d[f"prop|{nm}|loc"]); channel(o, "rotation_quaternion", d[f"prop|{nm}|q"])
        if f"prop|{nm}|on" in d.files: channel(o, "scale", np.repeat(d[f"prop|{nm}|on"][:, None], 3, 1))
def render(s, out, frames, boxes=None, tag=""):
    os.makedirs(out, exist_ok=True); t0 = time.time(); k = 0; W, H = s.render.resolution_x, s.render.resolution_y
    for f in frames:
        p = f"{out}/{f:05d}.exr"
        if os.path.exists(p): continue
        s.frame_set(int(f))
        if boxes is not None:
            x0, y0, x1, y1 = [float(v) for v in boxes[int(f)]]                                  # in pixels of the full 1080 x 1920 picture
            if x1 <= x0 or y1 <= y0: continue
            s.render.use_border = s.render.use_crop_to_border = True; s.render.border_min_x, s.render.border_max_x = x0 / 1080, x1 / 1080; s.render.border_min_y, s.render.border_max_y = 1 - y1 / 1920, 1 - y0 / 1920
        s.render.filepath = p[:-4] + ".part.exr"; bpy.ops.render.render(write_still=True); os.replace(p[:-4] + ".part.exr", p); k += 1; print(tag, "frame", f, f"{(time.time()-t0)/k:.1f} s each", flush=True)
RIG = {"portrait": [dict(loc=(-2.0, 1.25, 2.45), look=(0, 0, 1.45), size=.8, e=150, col=(.30, .50, 1.0)), dict(loc=(1.9, 1.35, 2.2), look=(0, 0, 1.4), size=.8, e=120, col=(1, .10, .09)), dict(loc=(1.5, -2.6, 2.9), look=(0, 0, 1.45), size=1.3, e=95, col=(1, .93, .90)), dict(loc=(-2.6, -2.2, 1.5), look=(0, 0, 1.3), size=1.8, e=13, col=(.62, .76, 1))]}
_F = [dict(loc=(-1.45, 1.35, 2.55), look=(0, 0, 1.50), size=.5, e=330, col=(.08, .27, 1.0)), dict(loc=(-2.0, .50, 1.35), look=(0, 0, 1.25), size=.35, sy=1.4, e=85, col=(.10, .30, 1.0)), dict(loc=(1.6, 1.35, 2.1), look=(0, 0, 1.4), size=.5, e=120, col=(1, .05, .05)), dict(loc=(-1.25, -1.30, 3.15), look=(0, 0, 1.40), size=.45, e=66, col=(1, .93, .90)), dict(loc=(2.0, -2.3, 1.5), look=(0, 0, 1.3), size=1.4, e=6, col=(1, .70, .66))]
def _var(k=1.0, blue=1.0, red=1.0, fill=1.0, extra=()): return [dict(l, e=l["e"] * m) for l, m in zip(_F, (blue, blue, red, k, fill))] + list(extra)
RIG.update(film=_F,                                                                              # the light of the channel picture: hard blue edge from the left, red edge from the right, small key from above
    clock=_var(1.0, 1.0, 1.2, 1.4, [dict(loc=(0, 2.2, 3.1), look=(0, 0, 1.6), size=1.6, e=90, col=(1, .30, .14))]), walk=_var(1.1, 1.0, 1.0, 1.4, [dict(loc=(0, -2.6, 2.7), look=(0, 0, 1.0), size=1.2, e=24, col=(1, .95, .93))]),
    table=_var(.85, 1.0, .9, 1.2, [dict(loc=(0, -.62, .98), look=(0, -.1, 1.7), size=1.1, e=9, col=(.45, .62, 1.0), follow=False)]), moon=_var(.9, 1.25, .45, 1.5, [dict(loc=(.6, 2.6, 2.6), look=(0, 0, 1.0), size=1.4, e=120, col=(.55, .72, 1.0))]),
    quiet=_var(.55, .75, .55, 1.0), phone=_var(.9, 1.0, 1.0, 1.0), day=_var(1.05, 1.0, 1.1, 1.3), close=_var(.8, 1.0, 1.0, 1.4))
if __name__ == "__main__":
    J = json.load(open(sys.argv[1])); J = J if isinstance(J, list) else [J]
    for j in J:
        d = np.load(j["perf"]); s = scene(j.get("spp", 12), j.get("scale", 1.0), j.get("blur", .5), threads=j.get("threads", 4)); play(s, d, j.get("cache")); L = j.get("lights", "portrait"); lights(s, RIG[L] if isinstance(L, str) else L, d, j.get("world", (.006, .007, .010))); props(j.get("props"), d); fr = j.get("frames") or list(range(len(d["root"])))
        if j.get("floor"): mesh("floor", [(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [(0, 1, 2, 3)], Mat("floor", (.012, .013, .017), 0, .32).m)
        if j.get("keep"): bpy.ops.wm.save_as_mainfile(filepath=j["keep"], compress=True)
        render(s, j["out"], fr, np.load(j["boxes"])["b"] if j.get("boxes") else None, j.get("tag", ""))
