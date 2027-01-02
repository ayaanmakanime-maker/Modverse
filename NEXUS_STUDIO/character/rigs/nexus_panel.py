"""NEXUS panel: View3D > sidebar (N) > NEXUS. Plays the library actions, blends FK and IK, snaps the IK controls, moves the look target and the face.
The file NEXUS_CHARACTER.blend contains this text; press "Run Script" once per session."""
import bpy, math
from mathutils import Matrix
RIG = "NEXUS_rig"
def rig(): return bpy.data.objects[RIG]
def owners():
    """everything that an action of the library moves: rig, both eyes, all shape keys"""
    o = [rig()] + [bpy.data.objects["gaze." + s] for s in "LR"]; return o + [x.data.shape_keys for x in bpy.data.objects if x.type == "MESH" and x.data.shape_keys]
def use(name):
    """puts one action of the library on the whole character"""
    a = bpy.data.actions[name]; slots = {s.identifier: s for s in a.slots}
    for d in owners():
        ad = d.animation_data_create(); sl = slots.get({"OBJECT": "OB", "KEY": "KE"}[d.id_type] + d.name); ad.action = None
        if sl: ad.action = a; ad.action_slot = sl
        elif d.id_type == "KEY": [setattr(k, "value", 0.0) for k in d.key_blocks[1:]]
    f = a.frame_range; bpy.context.scene.frame_start, bpy.context.scene.frame_end = int(f[0]), int(f[1]); bpy.context.scene.frame_set(int(f[0]))
PROPS = ("ik_arm_L", "ik_arm_R", "ik_leg_L", "ik_leg_R")
def _mats(names): bpy.context.view_layer.update(); e = rig().evaluated_get(bpy.context.evaluated_depsgraph_get()).pose.bones; return {n: e[n].matrix.copy() for n in names}
def snap():
    """moves the IK controls and poles to where the FK hands, feet, elbows and knees are now"""
    r = rig(); p = r.pose.bones; old = {k: r[k] for k in PROPS}; J = (("ik.hand.", "hand.", "pole.elbow.", "uparm.", "fore."), ("ik.foot.", "foot.", "pole.knee.", "thigh.", "shin."))
    for k in PROPS: r[k] = 0.0
    r.update_tag(); M = _mats([x + s for s in "LR" for j in J for x in (j[1], j[3], j[4])]); D = {}
    for s in "LR":
        for (c, end, pole, up, lo) in J:
            a, b, e = (M[x + s].translation for x in (up, lo, end)); ax = (e - a).normalized(); d = (b - a) - ax * ax.dot(b - a); d = d.normalized() if d.length > 1e-4 else (r.data.bones[pole + s].head_local - b).normalized(); D[pole + s] = (a.copy(), ax, d.copy(), b.copy()); p[c + s].matrix = M[end + s]; m = p[pole + s].matrix.copy(); m.translation = b + d * .5; p[pole + s].matrix = m
    for k in PROPS: r[k] = 1.0
    for _ in range(4):                                                                         # the pole turns around the axis until elbow and knee fall on the same place
        r.update_tag(); N = _mats([j[4] + s for s in "LR" for j in J])
        for s in "LR":
            for (c, end, pole, up, lo) in J:
                a, ax, d, b = D[pole + s]; q = N[lo + s].translation - a; q = (q - ax * ax.dot(q)); w = (b - a) - ax * ax.dot(b - a)
                if q.length < 1e-4 or w.length < 1e-4: continue
                an = math.atan2(q.normalized().cross(w.normalized()).dot(ax), q.normalized().dot(w.normalized())); d = Matrix.Rotation(an, 3, ax) @ d; D[pole + s] = (a, ax, d, b); m = p[pole + s].matrix.copy(); m.translation = b + d * .5; p[pole + s].matrix = m
    for k in PROPS: r[k] = old[k]
    r.update_tag(); bpy.context.view_layer.update()
class NEXUS_OT_use(bpy.types.Operator):
    bl_idname, bl_label, name = "nexus.use_action", "Use action", ""
    act: bpy.props.StringProperty()
    def execute(self, c): use(self.act); return {"FINISHED"}
class NEXUS_OT_snap(bpy.types.Operator):
    bl_idname, bl_label = "nexus.snap_ik", "Snap IK controls to the pose"
    def execute(self, c): snap(); return {"FINISHED"}
class NEXUS_PT_panel(bpy.types.Panel):
    bl_label, bl_idname, bl_space_type, bl_region_type, bl_category = "NEXUS", "NEXUS_PT_panel", "VIEW_3D", "UI", "NEXUS"
    def draw(self, c):
        L, r = self.layout, rig(); b = L.box(); b.label(text="FK 0 | 1 IK"); [b.prop(r, f'["{k}"]', slider=True) for k in ("ik_arm_L", "ik_arm_R", "ik_leg_L", "ik_leg_R")]; b.operator("nexus.snap_ik"); b = L.box(); b.label(text="Look target (bone: look)"); [b.prop(r, f'["{k}"]', slider=True) for k in ("look_eyes", "look_head")]
        b = L.box(); b.label(text="Eyes and brows")
        for s in "LR":
            for o in ("eye.", "brow."): [b.prop(k, "value", text=f"{o}{s} {k.name}", slider=True) for k in bpy.data.objects[o + s].data.shape_keys.key_blocks[1:]]
        b = L.box(); b.label(text="Library actions")
        for a in sorted(bpy.data.actions, key=lambda a: a.name):
            if a.name[:2].isdigit(): b.operator("nexus.use_action", text=a.name.replace("_", " ")).act = a.name
if __name__ == "__main__":
    for k in (NEXUS_OT_use, NEXUS_OT_snap, NEXUS_PT_panel): bpy.utils.register_class(k)
