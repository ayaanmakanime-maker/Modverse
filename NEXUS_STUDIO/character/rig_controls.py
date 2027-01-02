"""Turns the render character into the animator's file: IK and FK with a switch, pole targets, look target, twenty baked actions, studio light, camera and a panel.
usage: .venv-bpy/bin/python character/rig_controls.py   -> exports/NEXUS_CHARACTER.blend   (needs character/animations/*.npz from library.py bake)"""
import sys, os, glob, math, time; R = os.path.abspath(os.path.join(os.path.dirname(__file__), "..")); sys.path.insert(0, R + "/engine")
import bpy, numpy as np; from bpy_extras import anim_utils; from mathutils import Vector, Matrix
import skel as S; import nexus_render as NR; from blib import area, mesh, Mat, world_env, link
t0 = time.time(); bpy.ops.wm.open_mainfile(filepath=R + "/character/models/NEXUS_CHARACTER.blend"); sc = bpy.context.scene; rig = bpy.data.objects["NEXUS_rig"]; ad = rig.data; sc.render.fps = 30
def sel(o): bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
# ---------------------------------------------------------------- control bones
sel(rig); bpy.ops.object.mode_set(mode="EDIT"); E = ad.edit_bones
def eb(name, head, tail, roll_from=None, parent="root"):
    b = E.new(name); b.head, b.tail = head, tail; b.use_deform = False; b.parent = E[parent]
    if roll_from: b.roll = E[roll_from].roll
    return b
for s, g in (("L", 1), ("R", -1)):
    h, f = E["hand." + s], E["foot." + s]; eb("ik.hand." + s, h.head, h.tail, "hand." + s); eb("ik.foot." + s, f.head, f.tail, "foot." + s)
    el, kn = E["fore." + s].head.copy(), E["shin." + s].head.copy(); eb("pole.elbow." + s, el + Vector((g * .10, .45, -.10)), el + Vector((g * .10, .57, -.10))); eb("pole.knee." + s, kn + Vector((0, -.50, 0)), kn + Vector((0, -.62, 0)))
eb("look", Vector((0, -1.5, 1.72)), Vector((0, -1.5, 1.84)))
bpy.ops.object.mode_set(mode="OBJECT")
groups = {"IK controls": [b.name for b in ad.bones if b.name.startswith(("ik.", "pole.", "look"))], "Body FK": [n for n in S.NAMES if not n.startswith(("string",)) and not any(n.startswith(f) for f in S.FING)], "Fingers": [n for n in S.NAMES if any(n.startswith(f) for f in S.FING)], "Cords": [n for n in S.NAMES if n.startswith("string")]}
for nm, L in groups.items(): c = ad.collections.new(nm); [c.assign(ad.bones[b]) for b in L if b in ad.bones]
ad.collections["Cords"].is_visible = False
# ---------------------------------------------------------------- little wire shapes, so that the controls are easy to grab
wc = bpy.data.collections.new("widgets"); sc.collection.children.link(wc); wc.hide_render = wc.hide_viewport = True
def widget(name, P, Ed): me = bpy.data.meshes.new(name); me.from_pydata(P, Ed, []); o = bpy.data.objects.new(name, me); wc.objects.link(o); return o
ci = [(math.cos(a) * .5, 0, math.sin(a) * .5) for a in np.linspace(0, 2 * math.pi, 33)[:-1]]; RING = widget("WGT ring", ci, [(i, (i + 1) % 32) for i in range(32)])
cu = [(x, y, z) for x in (-.5, .5) for y in (0, 1) for z in (-.5, .5)]; BOX = widget("WGT box", cu, [(a, b) for a in range(8) for b in range(a) if bin(a ^ b).count("1") == 1]); CROSS = widget("WGT cross", [(-.5, 0, 0), (.5, 0, 0), (0, -.5, 0), (0, .5, 0), (0, 0, -.5), (0, 0, .5)], [(0, 1), (2, 3), (4, 5)]); PB = rig.pose.bones
for n, w, k in [(f"ik.hand.{s}", BOX, 1.5) for s in "LR"] + [(f"ik.foot.{s}", BOX, 1.3) for s in "LR"] + [(f"pole.{j}.{s}", CROSS, .8) for s in "LR" for j in ("elbow", "knee")] + [("look", RING, 1.4)] + [(n, RING, k) for n, k in (("hips", 4.2), ("spine1", 3.4), ("spine2", 3.4), ("chest", 2.6), ("neck", 2.2), ("head", 1.5), ("root", 2.6))]:
    PB[n].custom_shape = w; PB[n].custom_shape_scale_xyz = (k,) * 3; PB[n].color.palette = "THEME01" if n.startswith(("ik", "look")) else "THEME03" if n.startswith("pole") else "THEME09"
# ---------------------------------------------------------------- properties on the rig: 0 = FK, 1 = IK
for k, v, d in (("ik_arm_L", 0.0, "left arm: 0 FK, 1 IK"), ("ik_arm_R", 0.0, "right arm: 0 FK, 1 IK"), ("ik_leg_L", 0.0, "left leg: 0 FK, 1 IK"), ("ik_leg_R", 0.0, "right leg: 0 FK, 1 IK"), ("look_eyes", 0.0, "how much the eyes follow the bone 'look'"), ("look_head", 0.0, "how much the head turns to the bone 'look'")): rig[k] = v; rig.id_properties_ui(k).update(min=0.0, max=1.0, soft_min=0.0, soft_max=1.0, description=d)
def drive(con, prop):
    d = con.driver_add("influence").driver; d.type = "AVERAGE"; v = d.variables.new(); v.name = "x"; v.targets[0].id = rig; v.targets[0].data_path = f'["{prop}"]'
def pole_angle(base, end_tail, pole):
    """angle that keeps the rest pose exactly as it is"""
    ax = base.tail_local - base.head_local; n = (end_tail - base.head_local).cross(pole - base.head_local); p = n.cross(ax); x = base.matrix_local.col[0].to_3d(); a = x.angle(p); return -a if x.cross(p).angle(ax) < 1 else a
for s in "LR":
    B = ad.bones
    for (top, last, n, tgt, pole, end, prop) in (("uparm.", "twist.", 3, "ik.hand.", "pole.elbow.", "hand.", "ik_arm_"), ("thigh.", "shin.", 2, "ik.foot.", "pole.knee.", "foot.", "ik_leg_")):
        c = PB[last + s].constraints.new("IK"); c.name = "IK"; c.target = c.pole_target = rig; c.subtarget, c.pole_subtarget = tgt + s, pole + s; c.chain_count = n; c.use_stretch = False; c.iterations = 200; c.pole_angle = pole_angle(B[top + s], B[last + s].tail_local, B[pole + s].head_local); drive(c, prop + s); k = PB[end + s].constraints.new("COPY_ROTATION"); k.name = "IK rotation"; k.target = rig; k.subtarget = tgt + s; drive(k, prop + s)
    PB["twist." + s].lock_ik_x = PB["twist." + s].lock_ik_y = PB["twist." + s].lock_ik_z = True
# ---------------------------------------------------------------- look target for eyes and head
c = PB["head"].constraints.new("DAMPED_TRACK"); c.name = "Look"; c.target = rig; c.subtarget = "look"; c.track_axis = "TRACK_Z"; drive(c, "look_head"); EYE = (0.0, -.1764, .098); ref = bpy.data.objects.new("look.local", None); ref.empty_display_size = .02; bpy.data.collections["NEXUS_rig"].objects.link(ref); ref.parent = rig; ref.parent_type = "BONE"; ref.parent_bone = "head"; ref.location = EYE; k = ref.constraints.new("COPY_LOCATION"); k.target = rig; k.subtarget = "look"
for s in "LR":
    g = bpy.data.objects["gaze." + s]
    for i, (gain, lim) in enumerate(((.036, .0205), (.024, .0085))):
        d = g.driver_add("delta_location", i).driver; d.type = "SCRIPTED"
        for nm, ch in (("x", "LOC_X"), ("y", "LOC_Y"), ("z", "LOC_Z")): v = d.variables.new(); v.name = nm; v.type = "TRANSFORMS"; v.targets[0].id = ref; v.targets[0].transform_type = ch; v.targets[0].transform_space = "LOCAL_SPACE"
        v = d.variables.new(); v.name = "on"; v.targets[0].id = rig; v.targets[0].data_path = '["look_eyes"]'; a = "x" if i == 0 else "(y+.1764)"; d.expression = f"on*max(-{lim},min({lim},{gain}*{a}/sqrt(x*x+(y+.1764)*(y+.1764)+(z-.098)*(z-.098)+.0001)))"
# ---------------------------------------------------------------- the twenty actions: one action each, with a slot for the rig, the eyes and every shape key set
def thin(Y, tol):
    """the fewest key frames from which straight lines rebuild the movement within tol (Ramer, Douglas, Peucker over all channels at once)"""
    n = len(Y); keep = {0, n - 1}; st = [(0, n - 1)]
    while st:
        a, b = st.pop()
        if b - a < 2: continue
        x = np.arange(a + 1, b); w = ((x - a) / (b - a))[:, None]; e = np.abs(Y[a + 1:b] - (Y[a] * (1 - w) + Y[b] * w)).max(1); k = int(e.argmax())
        if e[k] > tol: m = a + 1 + k; keep.add(m); st += [(a, m), (m, b)]
    return np.array(sorted(keep))
def put(act, slots, id_, path, arr, tol, group=None):
    k = (id_.id_type, id_.name)
    if k not in slots: slots[k] = act.slots.new(id_type=id_.id_type, name=id_.name)
    cb = anim_utils.action_ensure_channelbag_for_slot(act, slots[k]); arr = np.asarray(arr, float); arr = arr[:, None] if arr.ndim == 1 else arr; n = len(arr); F = thin(arr, tol); err = 0.0
    for i in range(arr.shape[1]):
        y = arr[:, i]; f = F if np.ptp(y) > 1e-6 else F[:1]; fc = cb.fcurves.new(path, index=i); fc.keyframe_points.add(len(f)); co = np.empty(2 * len(f)); co[0::2] = f; co[1::2] = y[f]; fc.keyframe_points.foreach_set("co", co); fc.keyframe_points.foreach_set("interpolation", np.ones(len(f), np.int32)); fc.update()
        if group: fc.group = cb.groups.get(group) or cb.groups.new(group)
        err = max(err, max(abs(fc.evaluate(j) - y[j]) for j in range(0, n, 5)))
    return err
worst = 0
for f in sorted(glob.glob(R + "/character/animations/[0-9]*.npz")):
    nm = os.path.basename(f)[:-4]; d = np.load(f); a = bpy.data.actions.new(nm); a.use_fake_user = True; sl = {}; n = len(d["root"]); e = 0
    for k in d.files:
        if k.startswith("q|loc|"): e = max(e, put(a, sl, rig, f'pose.bones["{k[6:]}"].location', d[k], .0006, k[6:]))
        elif k.startswith("q|"): e = max(e, put(a, sl, rig, f'pose.bones["{k[2:]}"].rotation_quaternion', d[k], .0012, k[2:]))
    e = max(e, put(a, sl, rig, 'pose.bones["root"].location', d["root"], .0006, "root"), put(a, sl, rig, 'pose.bones["hips"].location', d["hips"], .0006, "hips"))
    for k in d.files:
        if k.startswith("s|"):
            o, b = k[2:].split("|"); kb = bpy.data.objects[o].data.shape_keys
            if b in kb.key_blocks: put(a, sl, kb, f'key_blocks["{b}"].value', d[k], .01 if o[:3] in ("eye", "lid", "bro") else .03)
    for s in "LR": g = bpy.data.objects["gaze." + s]; put(a, sl, g, "location", np.array(g.location) + np.c_[d["gaze"][:, 0], d["gaze"][:, 1], np.zeros(n)], .0002)
    a.use_frame_range = True; a.frame_start, a.frame_end = 0, n - 1; a.asset_mark(); a.asset_data.description = str(d["note"]); a.asset_data.author = "NEXUS Studio"; a.asset_data.tags.new("NEXUS"); worst = max(worst, e); print(nm, n, "frames", len(sl), "slots, biggest difference to the full curve", round(e, 4), flush=True)
# ---------------------------------------------------------------- studio, camera, panel
st = bpy.data.collections.new("STUDIO"); sc.collection.children.link(st)
def to(o, c): [x.objects.unlink(o) for x in list(o.users_collection)]; c.objects.link(o)
world_env(color=(.006, .007, .010))
for i, l in enumerate(NR.RIG["film"]): o = area(l["loc"], l["look"], l.get("size", 1), l["e"], tuple(l["col"]), l.get("sy")); o.name = ("blue rim", "blue side", "red rim", "key", "fill", "extra")[min(i, 5)]; to(o, st)
pl = bpy.data.lights.new("eye glow", "POINT"); pl.energy, pl.color, pl.shadow_soft_size, pl.use_shadow = .35, (1, .05, .03), .03, False; po = bpy.data.objects.new("eye glow", pl); st.objects.link(po); po.parent = rig; po.parent_type = "BONE"; po.parent_bone = "head"; po.location = (0, -.155, .26)
fl = mesh("floor", [(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [(0, 1, 2, 3)], Mat("floor", (.012, .013, .017), 0, .32).m); to(fl, st)
cd = bpy.data.cameras.new("camera"); co = bpy.data.objects.new("camera", cd); st.objects.link(co); cd.lens, cd.sensor_fit, cd.sensor_height = 44, "VERTICAL", 36; co.location = (-.10, -3.9, 1.45); co.rotation_euler = (Vector((0, 0, 1.12)) - co.location).to_track_quat("-Z", "Y").to_euler(); sc.camera = co
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.render.film_transparent = False; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
tx = bpy.data.texts.new("NEXUS panel"); tx.from_string(open(R + "/character/rigs/nexus_panel.py").read()); tx.use_module = False
ns = {"__name__": "nexus_panel"}; exec(compile(tx.as_string(), "panel", "exec"), ns)
# ---------------------------------------------------------------- tests with numbers
def ev(): bpy.context.view_layer.update(); return rig.evaluated_get(bpy.context.evaluated_depsgraph_get()).pose.bones
def err(names, M): e = ev(); return max((e[n].matrix.translation - M[n]).length for n in names) * 1000
PARTS = [f"{b}.{s}" for s in "LR" for b in ("uparm", "fore", "hand", "thigh", "shin", "foot")]; res = {}
ns["use"]("05_explain_both_hands"); worst_snap = 0
for fr in (0, 40, 75, 130):
    sc.frame_set(fr); [rig.__setitem__(k, 0.0) for k in ("ik_arm_L", "ik_arm_R", "ik_leg_L", "ik_leg_R")]; rig.update_tag(); M = {n: ev()[n].matrix.translation.copy() for n in PARTS}; ns["snap"](); [rig.__setitem__(k, 1.0) for k in ("ik_arm_L", "ik_arm_R", "ik_leg_L", "ik_leg_R")]; rig.update_tag(); worst_snap = max(worst_snap, err(PARTS, M))
res["IK against FK after snapping (mm, worst joint)"] = round(worst_snap, 2); sc.frame_set(75); ns["snap"](); m = PB["ik.hand.L"].matrix.copy(); m.translation += Vector((.05, -.06, .12)); PB["ik.hand.L"].matrix = m; res["hand reaches a moved IK control (mm off)"] = round((ev()["hand.L"].matrix.translation - m.translation).length * 1000, 2)
[rig.__setitem__(k, 0.0) for k in ("ik_arm_L", "ik_arm_R", "ik_leg_L", "ik_leg_R")]; [setattr(PB[b], "matrix_basis", Matrix.Identity(4)) for b in groups["IK controls"]]
rig["look_eyes"] = 1.0; PB["look"].location = (.9, 0, 0); rig.update_tag(); ev(); g = bpy.data.objects["gaze.L"].evaluated_get(bpy.context.evaluated_depsgraph_get()); res["eyes follow the look target (m)"] = [round(v, 4) for v in g.delta_location[:2]]; rig["look_eyes"] = 0.0; PB["look"].location = (0, 0, 0); rig.update_tag()
ns["use"]("02_breathing_idle"); sc.frame_set(0); print("TEST", res, "worst key reduction", round(worst, 4)); out = R + "/exports/NEXUS_CHARACTER.blend"; bpy.ops.wm.save_as_mainfile(filepath=out, compress=True); print("saved", out, os.path.getsize(out) // 1024, "kB", f"{time.time() - t0:.0f} s")
if len(sys.argv) > 1: sc.render.resolution_percentage = 40; sc.cycles.samples = 16; sc.render.threads_mode = "FIXED"; sc.render.threads = 2; ns["use"](sys.argv[1]); sc.frame_set(int(sys.argv[2])); sc.render.filepath = sys.argv[3]; sc.render.image_settings.file_format = "PNG"; bpy.ops.render.render(write_still=True)
