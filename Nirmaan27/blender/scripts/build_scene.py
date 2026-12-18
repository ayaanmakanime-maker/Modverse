"""
Builds Nirmaan27_Project.blend: a layout / previs scene of the reel's room shots (shots 01-05), generated from
config/nirmaan27.json and blender/scenes/scene_data.json (the camera path and panel transforms exported from the
exact functions the WebGL renderer uses). Geometry, materials, lights, a keyframed 1080x1920 camera and six keyframed
panels with their face textures. The delivered film itself was rendered with the WebGL pipeline (remotion/), not here.

  blender -b -P blender/scripts/build_scene.py -- [--render-frame 240]
"""
import json, math, sys
from pathlib import Path

import bpy
from mathutils import Matrix, Quaternion, Vector

ROOT = Path(__file__).resolve().parents[2]
CFG = json.loads((ROOT / "config/nirmaan27.json").read_text())
DATA = json.loads((ROOT / "blender/scenes/scene_data.json").read_text())
TEX = ROOT / "blender/textures"
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
RENDER = int(args[args.index("--render-frame") + 1]) if "--render-frame" in args else None

C = Quaternion((1, 0, 0), math.radians(90))  # three.js (Y up) -> Blender (Z up)
v = lambda p: Vector((p[0], -p[2], p[1]))
hexc = lambda h, a=1.0: (*(((int(h[i:i + 2], 16) / 255) ** 2.2) for i in (1, 3, 5)), a)
COL = CFG["brand"]["colors"]

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.name = "NIRMAAN27"
sc.render.resolution_x, sc.render.resolution_y = CFG["video"]["width"], CFG["video"]["height"]
sc.render.fps = CFG["video"]["fps"]
sc.frame_start, sc.frame_end = 0, len(DATA["frames"]) - 1
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = 32
sc.cycles.use_denoising = False  # the distro build has no OpenImageDenoise
sc.view_settings.view_transform = "AgX" if "AgX" in [i.identifier for i in sc.view_settings.bl_rna.properties["view_transform"].enum_items] else "Filmic"
world = bpy.data.worlds.new("Night")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = hexc(COL["space"])
world.node_tree.nodes["Background"].inputs[1].default_value = 0.4
sc.world = world


def mat(name, color, rough=0.6, metal=0.0, emit=None, strength=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = hexc(color)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = hexc(emit)
        b.inputs["Emission Strength"].default_value = strength
    return m


def image_mat(name, path, strength=1.0, alpha=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(path))
    nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(tex.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = strength
    b.inputs["Roughness"].default_value = 0.15
    if alpha is not None:
        b.inputs["Alpha"].default_value = alpha
        m.blend_method = "BLEND"
    return m


def box(name, size, pos, material, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=v(pos))
    o = bpy.context.object
    o.name = name
    o.scale = (size[0], size[2], size[1])
    o.rotation_euler = (rot[0], -rot[2], rot[1])
    o.data.materials.append(material)
    return o


def ellipsoid(name, radii, pos, material):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32, radius=1, location=v(pos))
    o = bpy.context.object
    o.name = name
    o.scale = (radii[0], radii[2], radii[1])
    bpy.ops.object.shade_smooth()
    o.data.materials.append(material)
    return o


def capsule(name, a, b, r, material):
    a, b = v(a), v(b)
    d = b - a
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d.length, location=(a + b) / 2)
    o = bpy.context.object
    o.name = name
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = d.to_track_quat("Z", "Y")
    bpy.ops.object.shade_smooth()
    o.data.materials.append(material)
    for p in (a, b):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=p)
        s = bpy.context.object
        s.data.materials.append(material)
        bpy.ops.object.shade_smooth()
        s.parent = o
        s.matrix_parent_inverse = o.matrix_world.inverted()
    return o


M = {
    "wall": mat("Wall", "#0B0912", 0.95), "floor": mat("Floor", "#09070D", 0.5), "wood": mat("Walnut", "#2A1913", 0.42),
    "metal": mat("BlackMetal", "#16141B", 0.35, 1.0), "alu": mat("SpaceGrey", "#3A3844", 0.3, 0.9), "gold": mat("Gold", COL["gold"], 0.25, 1.0),
    "ceramic": mat("Ceramic", "#2B1645", 0.25), "paper": mat("Paper", "#8E877C", 0.9), "fabric": mat("Fabric", "#0E0C13", 0.9),
    "skin": mat("SilhouetteSkin", "#0C0709", 0.7), "cloth": mat("Tee", "#0B0A10", 0.92), "hair": mat("Hair", "#060507", 0.5),
    "bulb": mat("Bulb", "#FFE2B0", 0.5, 0, "#FFE2B0", 12.0),
}

# --- room (values mirror remotion/components/layout.ts and Room.tsx)
DESK = {"y": 0.75, "z": -0.46, "w": 1.5, "d": 0.72, "t": 0.035}
box("Wall", (10, 4.4, 0.02), (0, 2.2, -2.75), M["wall"])
box("Floor", (10, 0.01, 9), (0, -0.005, -0.5), M["floor"])
box("DeskTop", (DESK["w"], DESK["t"], DESK["d"]), (0, DESK["y"] - DESK["t"] / 2, DESK["z"]), M["wood"])
for sx in (-1, 1):
    for sz in (-1, 1):
        box("DeskLeg", (0.035, DESK["y"] - DESK["t"], 0.035), (sx * (DESK["w"] / 2 - 0.05), (DESK["y"] - DESK["t"]) / 2, DESK["z"] + sz * (DESK["d"] / 2 - 0.05)), M["metal"])
tilt = math.radians(16)
box("LaptopBase", (0.32, 0.016, 0.22), (0, 0.759, -0.4), M["alu"])
hinge = (0, 0.767, -0.51)
lid_c = (0, hinge[1] + 0.105 * math.cos(tilt), hinge[2] - 0.105 * math.sin(tilt))
box("LaptopLid", (0.32, 0.21, 0.007), (lid_c[0], lid_c[1], lid_c[2] - 0.005), M["alu"], rot=(-tilt, 0, 0))
screen_c = (0, hinge[1] + 0.012 + 0.103 * math.cos(tilt), hinge[2] - 0.103 * math.sin(tilt) + 0.001)
scr = box("LaptopScreen", (0.3, 0.19, 0.001), screen_c, image_mat("ScreenUI", TEX / "screen_ui.png", 2.0), rot=(-tilt, 0, 0))
box("Notebook", (0.155, 0.012, 0.215), (0.33, 0.756, -0.26), M["paper"], rot=(0, -0.32, 0))
box("Phone", (0.072, 0.008, 0.15), (-0.27, 0.754, -0.12), M["metal"], rot=(0, 0.18, 0))
bpy.ops.mesh.primitive_cylinder_add(radius=0.04, depth=0.096, location=v((-0.44, 0.798, -0.3)))
bpy.context.object.name = "Mug"
bpy.context.object.data.materials.append(M["ceramic"])
bpy.ops.mesh.primitive_cylinder_add(radius=0.08, depth=0.016, location=v((0.56, 0.758, -0.66)))
bpy.context.object.data.materials.append(M["gold"])
capsule("LampPole", (0.56, 0.75, -0.66), (0.56, 1.17, -0.66), 0.007, M["gold"])
capsule("LampArm", (0.56, 1.17, -0.66), (0.43, 1.11, -0.5), 0.006, M["gold"])
ellipsoid("LampBulb", (0.026, 0.026, 0.026), (0.43, 1.09, -0.5), M["bulb"])
box("ChairSeat", (0.48, 0.07, 0.46), (0, 0.47, 0.12), M["fabric"])
box("ChairBack", (0.46, 0.4, 0.06), (0, 0.78, 0.37), M["fabric"], rot=(-0.12, 0, 0))

# --- the silhouetted student (rear view)
HEAD = (0, 1.215, 0.03)
ellipsoid("Head", (0.077, 0.104, 0.097), HEAD, M["skin"])
ellipsoid("Hair", (0.087, 0.1, 0.106), (0, HEAD[1] + 0.014, HEAD[2] + 0.014), M["hair"])
for s in (-1, 1):
    ellipsoid("Ear", (0.011, 0.026, 0.018), (s * 0.077, HEAD[1] - 0.008, HEAD[2] + 0.006), M["skin"])
ellipsoid("Torso", (0.205, 0.29, 0.11), (0, 0.79, 0.04), M["cloth"])
ellipsoid("Shoulders", (0.215, 0.07, 0.115), (0, 0.98, 0.04), M["cloth"])
capsule("Neck", (0, 1.04, 0.045), (0, 1.15, 0.035), 0.047, M["skin"])
for s in (-1, 1):
    capsule("UpperArm", (s * 0.19, 1.0, 0.035), (s * 0.235, 0.81, -0.1), 0.047, M["cloth"])
    capsule("Forearm", (s * 0.235, 0.81, -0.1), (s * 0.125, 0.79, -0.33), 0.034, M["skin"])
    ellipsoid("Hand", (0.04, 0.018, 0.055), (s * 0.1, 0.778, -0.385), M["skin"])
    # thin gold glasses: lens rims and temples
    bpy.ops.mesh.primitive_torus_add(major_radius=0.022, minor_radius=0.0012, location=v((s * 0.032, 1.236, HEAD[2] - 0.112)), rotation=(0, 0, 0))
    o = bpy.context.object
    o.name = "GlassesRim"
    o.scale = (1.1, 0.8, 1)
    o.rotation_euler = (math.radians(90), 0, 0)
    o.data.materials.append(M["gold"])
    capsule("Temple", (s * 0.059, 1.244, HEAD[2] - 0.108), (s * 0.083, 1.219, HEAD[2] + 0.025), 0.0011, M["gold"])

# --- lights: laptop screen key, violet rim, lavender fill, warm lamp
def light(name, kind, pos, color, energy, target=None, size=None, spot=None):
    ld = bpy.data.lights.new(name, kind)
    ld.color = hexc(color)[:3]
    ld.energy = energy
    if size and kind == "AREA":
        ld.shape, ld.size, ld.size_y = "RECTANGLE", size[0], size[1]
    if spot:
        ld.spot_size, ld.spot_blend = spot
    o = bpy.data.objects.new(name, ld)
    sc.collection.objects.link(o)
    o.location = v(pos)
    if target:
        o.rotation_mode = "QUATERNION"
        o.rotation_quaternion = (v(target) - v(pos)).to_track_quat("-Z", "Y")
    return o

light("ScreenKey", "AREA", (0, 0.9, -0.42), "#CDBDFF", 6, target=(0, 1.15, 0.03), size=(0.3, 0.19))
light("VioletRim", "SPOT", (-0.95, 1.85, -1.25), COL["violet"], 180, target=(0, 1.1, 0.05), spot=(1.1, 0.7))
light("LavenderRim", "SPOT", (0.9, 1.7, -1.1), COL["lavender"], 60, target=(0, 1.1, 0.05), spot=(1.0, 0.8))
light("DeskLamp", "POINT", (0.43, 1.07, -0.5), "#FFC77A", 25)

# --- six panels, keyframed from the exported choreography
W, H = CFG["orbit"]["panelSize"]
for i, p in enumerate(CFG["panels"]):
    verts = [C @ Vector((x, y, 0)) for x, y in ((-W / 2, -H / 2), (W / 2, -H / 2), (W / 2, H / 2), (-W / 2, H / 2))]
    me = bpy.data.meshes.new(f"Panel_{p['id']}")
    me.from_pydata([tuple(q) for q in verts], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for k, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[k].uv = c
    me.materials.append(image_mat(f"PanelFace_{p['id']}", TEX / f"panel_{i}_{p['id']}.png", 1.2, alpha=0.92))
    o = bpy.data.objects.new(f"Panel_{i + 1}_{p['id']}", me)
    sc.collection.objects.link(o)
    o.rotation_mode = "QUATERNION"
    for fr in DATA["frames"]:
        st = fr["panels"][i]
        o.location = v(st["pos"])
        qx, qy, qz, qw = st["quat"]
        o.rotation_quaternion = C @ Quaternion((qw, qx, qy, qz)) @ C.inverted()
        s = max(st["scale"], 0.001) if st["visible"] else 0.0
        o.scale = (s, s, s)
        o.keyframe_insert("location", frame=fr["f"])
        o.keyframe_insert("rotation_quaternion", frame=fr["f"])
        o.keyframe_insert("scale", frame=fr["f"])

# --- camera keyframed per frame (portrait, vertical sensor fit)
cd = bpy.data.cameras.new("FilmCamera")
cd.sensor_fit = "VERTICAL"
cd.sensor_height = 36
cd.dof.use_dof = True
cam = bpy.data.objects.new("FilmCamera", cd)
sc.collection.objects.link(cam)
sc.camera = cam
cam.rotation_mode = "QUATERNION"
for fr in DATA["frames"]:
    k = fr["cam"]
    pos, at = v(k["pos"]), v(k["at"])
    q = (at - pos).to_track_quat("-Z", "Y")
    q = q @ Quaternion((0, 0, 1), -k["roll"])
    cam.location = pos
    cam.rotation_quaternion = q
    cd.angle_y = math.radians(k["fov"])
    cd.dof.focus_distance = k["focus"]
    cam.keyframe_insert("location", frame=fr["f"])
    cam.keyframe_insert("rotation_quaternion", frame=fr["f"])
    cd.keyframe_insert("lens", frame=fr["f"])
    cd.keyframe_insert("dof.focus_distance", frame=fr["f"])
cd.dof.aperture_fstop = 2.0

for img in bpy.data.images:
    img.pack()
out = ROOT / "blender/scenes/Nirmaan27_Project.blend"
bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True)
print("saved", out)
if RENDER is not None:
    sc.frame_set(RENDER)
    sc.render.resolution_percentage = 50
    sc.render.filepath = str(ROOT / f"blender/renders/previs_f{RENDER:04d}.png")
    bpy.ops.render.render(write_still=True)
    print("rendered", sc.render.filepath)
