"""A street of towers under another world's sky: the ground lets go and the buildings rise, roots of rock and all. Sky stays transparent for the compositor."""
from lib import *
A = args(); s = reset(int(A.get("w", 720)), int(A.get("h", 1280)), int(A.get("spp", 10)), bounces=3); F = int(A.get("n", 42)); tt = np.arange(F) / FPS; rng = np.random.default_rng(41); t0 = time.time(); QUAKE = float(A.get("quake", .30))
def fog(m, near=9, far=78, col=(.020, .115, .066), top=.93):
    cd = m.node("CameraData"); f = m.ramp(cd.outputs["View Distance"], near, far, 0, top); e = m.node("Emission"); e.inputs[0].default_value = (*col, 1); mx = m.node("MixShader"); m.l(f, mx.inputs[0]); m.l(m.b.outputs[0], mx.inputs[1]); m.l(e.outputs[0], mx.inputs[2]); m.l(mx.outputs[0], m.out.inputs[0]); return m.m
W = Mat("tower", (.05, .056, .06), .35, .32); at = W.attr("win"); sp = W.node("SeparateXYZ"); W.l(at.outputs["Vector"], sp.inputs[0]); u, v, sd = sp.outputs; fu, fv = W.math("FRACT", u), W.math("FRACT", v); box = lambda f, a, b: W.math("MULTIPLY", W.math("GREATER_THAN", f, a), W.math("LESS_THAN", f, b)); win = W.math("MULTIPLY", box(fu, .16, .84), box(fv, .22, .80)); cb = W.node("CombineXYZ"); W.l(W.math("FLOOR", u), cb.inputs[0]); W.l(W.math("FLOOR", v), cb.inputs[1]); W.l(sd, cb.inputs[2]); wn = W.node("TexWhiteNoise"); wn.noise_dimensions = "3D"; W.l(cb.outputs[0], wn.inputs[0]); r1 = wn.outputs[0]; lit = W.math("GREATER_THAN", r1, .69); W.set("Emission Color", W.mix(W.math("GREATER_THAN", r1, .90), (1.0, .62, .26), (.42, 1.0, .74))); W.l(W.math("MULTIPLY", W.math("MULTIPLY", win, lit), W.math("MULTIPLY", r1, 1.7)), W.b.inputs["Emission Strength"]); tower = fog(W)
R_ = Mat("root", (.075, .062, .052), 0, .95); R_.bump(R_.noise(1.6, 6, .7), .7, .3); root = fog(R_); Gd = Mat("ground", (.022, .025, .026), 0, .17); Gd.bump(Gd.noise(.9, 5, .6), .25, .05); ground = fog(Gd); lamp = glow("lamp", (1, .78, .45), 14).m; edge = glow("edge", (.05, 1, .24), 7).m
def tower_mesh(w, d, h, seed):
    V, Fc, A_ = [], [], []
    def quad(p, uv): b = len(V); V.extend(p); Fc.append((b, b + 1, b + 2, b + 3)); A_.extend([(x, y, seed) for x, y in uv])
    def block(x0, x1, z0, z1, y0, y1):
        for (ax, az), (bx, bz) in (((x0, z1), (x1, z1)), ((x1, z1), (x1, z0)), ((x1, z0), (x0, z0)), ((x0, z0), (x0, z1))): L = math.hypot(bx - ax, bz - az); n = max(2, round(L / .30)); m = max(2, round((y1 - y0) / .36)); quad([(ax, y0, az), (bx, y0, bz), (bx, y1, bz), (ax, y1, az)], [(0, 0), (n, 0), (n, m), (0, m)])
        quad([(x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)], [(0, 0)] * 4)
    x, z, y = w / 2, d / 2, 0
    for k in range(rng.integers(1, 4)): hh = h * (.62 if k == 0 else .25); block(-x, x, -z, z, y, y + hh); y += hh; x *= rng.uniform(.62, .85); z *= rng.uniform(.62, .85)
    block(-.05, .05, -.05, .05, y, y + h * rng.uniform(.05, .22)); return V, Fc, A_
def tear(w, d, dep, seed):
    b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=4, radius=1); v = np.array([q.co for q in b.verts]); f = np.array([[q.index for q in p.verts] for p in b.faces]); b.free(); y = v[:, 1]; n = fbm(v * 2.3 + seed, 5); v = v * (1 + n * .55)[:, None]; v[:, 1] = np.where(y > 0, 0.0 + n * .02, v[:, 1] * dep); return v * np.array([w * .66, 1, d * .66]), f
T = [] # x, z, w, d, h
for sx in (-1, 1):
    z = 3.0
    while z > -62: w, d = rng.uniform(2.0, 3.2), rng.uniform(2.2, 3.6); T.append((sx * (2.5 + w / 2), z - d / 2, w, d, rng.uniform(6, 17))); z -= d + rng.uniform(.25, .8)
    z = -2.0
    while z > -70: w, d = rng.uniform(3, 4.6), rng.uniform(3, 4.6); T.append((sx * (7.0 + w / 2), z - d / 2, w, d, rng.uniform(13, 30))); z -= d + rng.uniform(.4, 1.5)
for i in range(16): T.append((rng.uniform(-17, 17), rng.uniform(-92, -72), rng.uniform(3.5, 6), rng.uniform(3.5, 6), rng.uniform(14, 44)))
for i, (x, z, w, d, h) in enumerate(T):
    V, Fc, A_ = tower_mesh(w, d, h, i * 1.37); o = mesh(f"tw{i}", V, Fc, tower); a = o.data.attributes.new("win", "FLOAT_VECTOR", "POINT"); a.data.foreach_set("vector", np.array(A_, np.float32).ravel()); v, f = tear(w, d, rng.uniform(1.2, 2.6), i); ro = mesh(f"rt{i}", v, f, root, smooth=False); ro.parent = o
    st = QUAKE + rng.uniform(0, .42) + max(0, (-z - 20)) * .006; acc = rng.uniform(1.6, 9.5) * (1 if z < 1 else .5); q = np.clip(tt - st, 0, None); up = acc * q ** 1.7; ax = rng.normal(size=3) * np.array([1, .25, 1]); ax /= np.linalg.norm(ax); drift = np.array([-np.sign(x) * rng.uniform(-.2, .9), 0, rng.uniform(-.4, .4)]); anim(o, loc=np.array([x, 0, z]) + np.stack([drift[0] * q ** 1.6, up, drift[2] * q ** 1.6], 1), quat=qaxis(ax, rng.uniform(.10, .34) * q ** 1.4))
mesh("ground", [(-60, 0, 20), (60, 0, 20), (60, 0, -130), (-60, 0, -130)], np.array([[0, 1, 2, 3]]), ground); n = 22; zz = np.linspace(2, -60, n); P = np.concatenate([np.stack([np.full(n, sx * 2.05), np.full(n, 1.15), zz], 1) for sx in (-1, 1)]); m = len(P); v, f = boxes(P, np.repeat([[1., 0, 0]], m, 0), np.repeat([[0, 0, 1.]], m, 0), np.repeat([[0, 1., 0]], m, 0), np.full(m, .11), np.full(m, .11), np.full(m, .07)); mesh("lamps", v, f, lamp)
# glowing cracks across the road, slabs and dust going up
cr = []; 
for k in range(9):
    z = rng.uniform(-26, 1.5); x = -2.4; pts = []
    while x < 2.4: pts.append((x, z)); x += rng.uniform(.15, .45); z += rng.normal(0, .28)
    cr += [(np.array([[p[0], .004, p[1]]]), np.array([[q[0] - p[0], 0, q[1] - p[1]]])) for p, q in zip(pts[:-1], pts[1:])]
O = np.concatenate([c[0] + c[1] / 2 for c in cr]); D_ = np.concatenate([c[1] for c in cr]); L = np.linalg.norm(D_, axis=1); D_ /= L[:, None]; m = len(O); up = np.repeat([[0, 1., 0]], m, 0); v, f = boxes(O, D_, np.cross(up, D_), up, L * 1.1, rng.uniform(.02, .07, m), np.full(m, .01)); c = mesh("cracks", v, f, edge); anim(c, loc=np.stack([0 * tt, np.where(tt < QUAKE, -.1, 0), 0 * tt], 1))
b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=2, radius=1); v = np.array([q.co for q in b.verts]); f = np.array([[q.index for q in p.verts] for p in b.faces]); b.free(); ch = mesh("ch", v * (1 + .6 * noise(v * 1.7))[:, None] * np.array([1, .5, .8]), f, root); me = ch.data; bpy.data.objects.remove(ch)
for i in range(330):
    o = link(bpy.data.objects.new(f"c{i}", me)); p = np.array([rng.uniform(-2.6, 2.6), 0, rng.uniform(-34, 4.5)]); st = QUAKE + rng.uniform(-.02, .7); q = np.clip(tt - st, 0, None); r = rng.uniform(.03, .16) * (1 + (i % 23 == 0) * 2.5); anim(o, loc=p + np.stack([rng.normal(0, .5) * q, rng.uniform(1.2, 8) * q ** 1.4 - .3 * (q <= 0), rng.normal(0, .4) * q], 1), quat=qaxis((.5, .3, .8), q * rng.uniform(1, 7) + i), scale=np.full(F, r))
world_env(ROOT + "/assets/textures/env_dark.exr", .55); sun((.18, .62, -.74), 1.9, (.62, 1.0, .80), 6); area((-9, 16, 6), (0, 4, -14), 8, 380, (.8, .95, 1)); k = tt / tt[-1]; cam = camera(lens=25); anim_cam(cam, np.stack([.35 - .5 * k, .55 + .35 * k ** 2, 6.4 - 1.3 * k], 1), np.stack([0 * k, 8.4 + 1.8 * k, -16 + 0 * k], 1), np.repeat([[.04, 1, 0]], F, 0))
print("@@ ready", len(T), f"{time.time() - t0:.0f} s", flush=True); fr = [int(q) for q in A["f"].split(",")] if "f" in A else range(int(A.get("a", 0)), int(A.get("b", F)), int(A.get("step", 1))); render(A.get("out", "city"), fr)
