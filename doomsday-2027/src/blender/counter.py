"""The countdown machine: ten-sided steel drums that slam from digit to digit.   shot=row|sec|zero"""
from lib import *
A = args(); SHOT = A.get("shot", "row"); s = reset(int(A.get("w", 720)), int(A.get("h", 1280)), int(A.get("spp", 12)), bounces=4); F = int(A.get("n", 36)); tt = np.arange(F) / FPS; t0 = time.time()
drum = metal("drum", (.055, .060, .063), .33, 4, .35, .15).m; rib = metal("rib", (.26, .275, .285), .27, 3, .25, .14).m; plate = metal("plate", (.11, .118, .122), .30, 2, .3, .15).m; gold = metal("gold", (.83, .52, .20), .24, 3, .2, .1).m; wh = glow("wh", (.95, 1.0, .93), 1.15).m; gr = glow("gr", (.05, 1, .24), 2.4).m; fnt = bpy.data.fonts.load(ROOT + "/assets/fonts/bebas-neue-400.ttf"); GL = {}
def glyph(ch):
    if ch in GL: return GL[ch]
    c = bpy.data.curves.new("t", "FONT"); c.body = ch; c.font = fnt; c.size = 1; c.extrude = .010; c.bevel_depth = .004; c.align_x = c.align_y = "CENTER"; o = link(bpy.data.objects.new("t", c)); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); v = np.array([q.co for q in me.vertices]); v[:, :2] -= (v[:, :2].max(0) + v[:, :2].min(0)) / 2; GL[ch] = (v, [tuple(p.vertices) for p in me.polygons]); return GL[ch]
def make_drum(x, y, w, R, mat):
    ap = R * math.cos(math.pi / 10); V, Fc, mi = [], [], []; ang = (np.arange(10) + .5) / 10 * 2 * np.pi
    for sx in (-w / 2, w / 2): V += [(sx, R * math.sin(a), R * math.cos(a)) for a in ang]
    for i in range(10): Fc.append((i, (i + 1) % 10, 10 + (i + 1) % 10, 10 + i)); mi.append(0)
    Fc += [tuple(range(10))[::-1], tuple(range(10, 20))]; mi += [0, 0]; H = 2 * R * math.sin(math.pi / 10)
    for d in range(10):
        v, f = glyph(str(d)); k = H * .98 / .70 * .80; sx = min(1, w * .80 / (np.ptp(v[:, 0]) * k)) ; q = v * [k * sx, k, 1]; a = -d / 10 * 2 * math.pi; y0, z0 = q[:, 1], q[:, 2] + ap; b = len(V); V += list(zip(q[:, 0], y0 * math.cos(a) - z0 * math.sin(a), y0 * math.sin(a) + z0 * math.cos(a))); Fc += [tuple(b + i for i in p) for p in f]; mi += [1] * len(f)
    o = mesh("drum", V, Fc, [drum, mat], mat_idx=mi); m = o.modifiers.new("b", "BEVEL"); m.width = .006; m.limit_method = "ANGLE"; m.angle_limit = 1.2 if False else .55; m.segments = 1; o.location = (x, y, 0); return o
def spring(q, w=30, d=13): return np.where(q > 0, 1 - np.exp(-q * d) * np.cos(q * w), 0)
def row(txt0, txt1, times, y, w, R, act):
    """txt0 -> txt1: digits whose value changes roll at times[i]"""
    X = 0; pos = []; 
    for c in txt0: g = w if c.isdigit() else w * .42; pos.append(X + g / 2); X += g + .035 * w
    for i, (c, p) in enumerate(zip(txt0, pos)):
        x = p - X / 2
        if not c.isdigit():
            for dy in ((-.16, .16) if c == ":" else (-.24,)): b = mesh("dot", *boxes(np.array([[x, y + dy * R * 1.1, R * .90]]), np.array([[1., 0, 0]]), np.array([[0, 1., 0]]), np.array([[0, 0, 1.]]), np.array([w * .16]), np.array([w * .16]), np.array([.03])), gr if act else wh)
            continue
        o = make_drum(x, y, w, R, gr if act and i >= len(txt0) - 2 else wh); a0 = int(c); st = (int(txt1[i]) - a0) % 10; ang = np.full(F, float(a0))
        if st:
            t = times.get(i, times["*"] + .03 * (len(txt0) - i)); n = max(1, st)
            if n == 1: ang += spring(tt - t)
            else: du = .10 + .035 * n; u = np.clip((tt - t) / du, 0, 1); ang += np.where(u < 1, (n - .0) * u ** 1.25, n) - np.where(tt > t + du, .22 * np.exp(-(tt - t - du) * 14) * np.sin((tt - t - du) * 40), 0)
        anim(o, quat=qaxis((1, 0, 0), ang / 10 * 2 * np.pi)); o.rotation_mode = "QUATERNION"
        for sx in (-1, 1): r_ = mesh("rib", *boxes(np.array([[x + sx * (w * .5 + .014 * w), y, -R]]), np.array([[1., 0, 0]]), np.array([[0, 1., 0]]), np.array([[0, 0, 1.]]), np.array([w * .024]), np.array([R * 1.9]), np.array([R * 1.93])), rib)
    H = R * .72
    for sy in (-1, 1): # heavy beams above and below the window
        for a, (yy, zz, hh, th, m_) in enumerate(((R * .62, R * .52, R * .50, R * .62, plate), (R * .405, R * .90, .030, .10, gold))): b = mesh("beam", *boxes(np.array([[0, y + sy * (yy + (0 if a else hh * .18)), zz - .1]]), np.array([[1., 0, 0]]), np.array([[0, 1., 0]]), np.array([[0, 0, 1.]]), np.array([X + w * .5]), np.array([hh]), np.array([th])), m_); m = b.modifiers.new("b", "BEVEL"); m.width = .012; m.segments = 2
        n = 9; bx = np.linspace(-X / 2, X / 2, n); v, f = cones(np.stack([bx, np.full(n, y + sy * R * .74), np.full(n, R * 1.03)], 1), np.repeat([[1., 0, 0]], n, 0), np.repeat([[0, 1., 0]], n, 0), np.repeat([[0, 0, 1.]], n, 0), np.full(n, .035), np.full(n, .03), 8); mesh("bolt", v, f, rib)
    for sx in (-1, 1): b = mesh("end", *boxes(np.array([[sx * (X / 2 + w * .16), y, -R]]), np.array([[1., 0, 0]]), np.array([[0, 1., 0]]), np.array([[0, 0, 1.]]), np.array([w * .20]), np.array([R * 1.9]), np.array([R * 2.02])), plate); m = b.modifiers.new("b", "BEVEL"); m.width = .015; m.segments = 2
    return X
world_env(ROOT + "/assets/textures/env_dark.exr", .55); area((-2.4, 2.6, 3.4), (0, 0, .5), .8, 120, (.92, .97, 1), 3); area((2.8, -2.0, 2.2), (0, 0, .5), .8, 60, (.05, 1, .3), 2.6); area((0, 3.2, 1.2), (0, 0, .6), 3.6, 90, (1, .97, .92), .25)
k = tt / ((float(A["kn"]) - 1) / 30 if "kn" in A else tt[-1]); cam = camera(lens=50); fr0 = A.get("from", "23:59:57"); to = A.get("to", "23:59:58"); TK = float(A.get("tick", .5))
if SHOT == "row":
    row(fr0, to, {"*": TK, 7: TK}, 0, .56, .95, True); row("31.12.2026", "31.12.2026", {"*": 9}, 1.30, .36, .62, False); d = 10.6 - .9 * k; anim_cam(cam, np.stack([-.9 + .5 * k, -1.1 + .5 * k, d], 1), np.repeat([[0, .52, .5]], F, 0), np.repeat([[-.05, 1, 0]], F, 0))
if SHOT == "sec": X = row(fr0[-2:], to[-2:], {"*": TK, 1: TK}, 0, .74, 1.12, True); hitp = np.exp(-np.clip(tt - TK, 0, None) * 12) * (tt >= TK); d = 5.6 - .5 * k - .16 * hitp; anim_cam(cam, np.stack([.50 - .42 * k, -.42 + .30 * k, d], 1), np.repeat([[0, 0, .9]], F, 0), np.stack([.05 - .02 * hitp, np.ones(F), 0 * k], 1))
if SHOT == "zero": row("23:59:59", "00:00:00", {"*": TK}, 0, .56, .95, True); row("31.12.2026", "01.01.2027", {"*": TK + .22}, 1.30, .36, .62, False); d = 9.9 + .25 * k; anim_cam(cam, np.stack([0 * k, .52 + 0 * k, d], 1), np.repeat([[0, .52, .5]], F, 0))
print("@@ ready", f"{time.time() - t0:.0f} s", flush=True)
fr = [int(q) for q in A["f"].split(",")] if "f" in A else range(int(A.get("a", 0)), int(A.get("b", F)), int(A.get("step", 1))); render(A.get("out", f"counter_{SHOT}"), fr)
