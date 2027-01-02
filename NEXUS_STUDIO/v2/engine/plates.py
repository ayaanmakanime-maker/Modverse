"""Renders plates of a set with Cycles: one picture per light group plus distance, denoised, for some camera places of a shot; and the geometry of the set for the film.
usage (Blender Python): plates.py job.json     job: {set, args, cam (npz: loc, R, lens per picture), mv (npz with (n,4,4) per moving part, may be missing), frames, out, scale, spp, threads, over, geo (npz to write), only_geo}"""
import sys, os, json, time
from kit import *
import kit, sets, sets2
def compositor(s, out):
    """every light group is denoised with the surface colours and directions and written as half floats"""
    t = bpy.data.node_groups.new("plates", "CompositorNodeTree"); s.compositing_node_group = t; N, L = t.nodes, t.links; rl = N.new("CompositorNodeRLayers"); fo = N.new("CompositorNodeOutputFile"); fo.directory = out; fo.file_name = ""; fo.format.media_type = "MULTI_LAYER_IMAGE" if hasattr(fo.format, "media_type") else fo.format.media_type; fo.format.file_format = "OPEN_EXR_MULTILAYER"; fo.format.color_depth = "16"; fo.format.exr_codec = "DWAA"
    return t, N, L, rl, fo
def mean_colour(n):
    """mean colour (linear) of a picture node"""
    im = n.image; a = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(a); a = a.reshape(-1, im.channels)[::97, :3]
    return (np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4) if im.colorspace_settings.name == "sRGB" else a).mean(0)
def quick_bounces():
    """light that arrives after a diffuse bounce sees one plain surface of the mean colour instead of pictures, noise and bumps. Nobody can see the difference, and a closed room is computed much faster; the camera and mirrors always see the full material"""
    k = 0
    for m in list(kit._M.values()):
        N, L = m.node_tree.nodes, m.node_tree.links; b = N.get("Principled BSDF"); out = N.get("Material Output")
        if b is None or out is None or b.inputs["Emission Strength"].default_value > 0 and b.inputs["Emission Strength"].links or b.inputs["Emission Strength"].default_value > 0: continue
        if not any(x.bl_idname in ("ShaderNodeTexImage", "ShaderNodeTexNoise") for x in N): continue
        def val(sock, dep=0):
            """mean colour that arrives at a socket: pictures are averaged, multiplied with what is laid over them"""
            if not sock.links: v = sock.default_value; return np.array(v)[:3] if hasattr(v, "__len__") else np.full(3, float(v))
            n = sock.links[0].from_node
            if n.bl_idname == "ShaderNodeTexImage": return mean_colour(n)
            if n.bl_idname == "ShaderNodeRGB": return np.array(n.outputs[0].default_value)[:3]
            if n.bl_idname == "ShaderNodeMix": return val(n.inputs[6]) * val(n.inputs[7])
            if n.bl_idname == "ShaderNodeCombineColor": return val(n.inputs[0])
            if n.bl_idname == "ShaderNodeMapRange": return np.full(3, (n.inputs[3].default_value + n.inputs[4].default_value) / 2)
            return np.full(3, .5)
        col = val(b.inputs["Base Color"]); lp = N.new("ShaderNodeLightPath"); d = N.new("ShaderNodeBsdfDiffuse"); d.inputs["Color"].default_value = (*[float(min(max(v, 0), 1)) for v in col], 1); x = N.new("ShaderNodeMixShader"); full = out.inputs["Surface"].links[0].from_socket
        L.new(lp.outputs["Is Diffuse Ray"], x.inputs[0]); L.new(full, x.inputs[1]); L.new(d.outputs[0], x.inputs[2]); L.new(x.outputs[0], out.inputs["Surface"]); k += 1
    return k
def run(j):
    t0 = time.time(); s = start(scale=j.get("scale", 1.0), spp=j.get("spp", 48), over=j.get("over", .04), threads=j.get("threads", 4)); sets.SETS[j["set"]](**j.get("args", {})); bpy.context.view_layer.update(); d = np.load(j["cam"]); mv = np.load(j["mv"]) if j.get("mv") else None; ob = [o for o in bpy.context.scene.objects if o.type == "MESH"]; print("plain second looks:", quick_bounces() if os.environ.get("PQ", "1") == "1" else 0, flush=True); rest = {o.name: o.matrix_world.copy() for o in ob if "mv" in o}
    if j.get("geo"): geometry(ob, j["geo"])
    if j.get("only_geo"): print("geometry", f"{time.time()-t0:.1f} s", flush=True); return
    c = bpy.data.cameras.new("cam"); o = bpy.data.objects.new("cam", c); s.collection.objects.link(o); s.camera = o; c.sensor_fit = "VERTICAL"; c.sensor_height = 36 * (1 + 2 * j.get("over", .04)); c.clip_start = .03; c.clip_end = 500; os.makedirs(j["out"], exist_ok=True); t, N, L, rl, fo = compositor(s, j["out"]); i_ = s.render.image_settings; print("built", f"{time.time()-t0:.1f} s", len(ob), "parts", flush=True)
    G = [g.name for g in s.view_layers[0].lightgroups]; items = fo.file_output_items; items.clear()
    for g in G:
        dn = N.new("CompositorNodeDenoise"); dn.inputs["Prefilter"].default_value = os.environ.get("PD", "Fast"); L.new(rl.outputs["Combined_" + g], dn.inputs["Image"]); L.new(rl.outputs["Denoising Normal"], dn.inputs["Normal"]); L.new(rl.outputs["Denoising Albedo"], dn.inputs["Albedo"])
        items.new("RGBA", g); L.new(dn.outputs[0], fo.inputs[g])
    items.new("FLOAT", "wet"); L.new(rl.outputs["wet"], fo.inputs["wet"]); items.new("FLOAT", "Z"); L.new(rl.outputs["Depth"], fo.inputs["Z"]); s.render.use_compositing = True; done = 0
    for f in j["frames"]:
        p = f"{j['out']}/{f:05d}.exr"
        if os.path.exists(p): continue
        t1 = time.time(); R_ = d["R"][f]; o.matrix_world = Matrix(np.vstack([np.c_[np.stack([R_[0], R_[1], -R_[2]], 1), d["loc"][f]], [0, 0, 0, 1]]).tolist()); c.lens = float(d["lens"][f])
        if mv is not None:
            for n, m0 in rest.items():
                k = bpy.data.objects[n]["mv"]
                if k in mv.files: bpy.data.objects[n].matrix_world = Matrix(mv[k][f].tolist()) @ m0
        fo.file_name = f"part{f:05d}"; s.frame_set(f); bpy.ops.render.render(write_still=False); q = [x for x in os.listdir(j["out"]) if x.startswith(f"part{f:05d}")]; os.replace(f"{j['out']}/{q[0]}", p); done += 1; print(j.get("tag", ""), "plate", f, f"{time.time()-t1:.1f} s", flush=True)
def geometry(ob, path):
    """all surfaces in world space (rest pose) with the number of their object: the film's own picture of the set for distances, shadows and reflections"""
    dg = bpy.context.evaluated_depsgraph_get(); Vs, Fs, Ob, Uv, nv = [], [], [], [], 0; names, mv, scr, cast, flo = [], [], [], [], []
    for o in ob:
        if not o.visible_camera: continue
        me = o.evaluated_get(dg).to_mesh(); me.calc_loop_triangles(); n, m = len(me.vertices), len(me.loop_triangles)
        if not m: continue
        v = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", v); M = np.array(o.matrix_world); v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; f = np.empty(m * 3, np.int32); me.loop_triangles.foreach_get("vertices", f); uv = np.zeros((m * 3, 2), np.float32)
        if "screen" in o and me.uv_layers: l = np.empty(m * 3, np.int32); me.loop_triangles.foreach_get("loops", l); a = np.empty(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get("uv", a); uv = a.reshape(-1, 2)[l]
        Vs.append(v.astype(np.float32)); Fs.append(f.reshape(-1, 3) + nv); Ob.append(np.full(m, len(names), np.int32)); Uv.append(uv.reshape(-1, 3, 2)); nv += n; names.append(o.name); mv.append(o.get("mv", "")); scr.append(o.get("screen", "")); cast.append(o.get("cast", 1)); flo.append(o.get("floor", 0.0)); o.evaluated_get(dg).to_mesh_clear()
    os.makedirs(os.path.dirname(path), exist_ok=True); np.savez_compressed(path, v=np.concatenate(Vs), f=np.concatenate(Fs), ob=np.concatenate(Ob), uv=np.concatenate(Uv), names=np.array(names), mv=np.array(mv), screen=np.array(scr), cast=np.array(cast), floor=np.array(flo), lamps=json.dumps(kit.LAMPS)); print("geometry", nv, "points", sum(map(len, Fs)), "triangles", flush=True)
if __name__ == "__main__":
    J = json.load(open(sys.argv[1])); J = J if isinstance(J, list) else [J]
    import traceback
    for j in J:
        kit._M.clear(); kit.LAMPS.clear()
        try: run(j)
        except Exception:
            traceback.print_exc()
            if len(J) == 1: sys.exit(1)
