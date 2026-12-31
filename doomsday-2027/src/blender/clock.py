"""The Last Clock: a colossal dial with open gears and blade hands. Original design; radius 1, facing +z.
shot=front|macro|gears|wide|close   look=steel|gold|ice|lava|marble"""
from lib import *
import json
A = args(); SHOT = A.get("shot", "front"); LOOK = A.get("look", "steel"); s = reset(int(A.get("w", 720)), int(A.get("h", 1280)), int(A.get("spp", 14)), bounces=5); F = int(A.get("n", 60)); tt = np.arange(F) / FPS; t0 = time.time(); rng = np.random.default_rng(12)
P = {"steel": ((.30, .32, .33), (.030, .034, .036), (.86, .55, .22), (.55, .57, .58)), "gold": ((.86, .58, .24), (.10, .055, .018), (.95, .74, .40), (.90, .64, .30)), "ice": ((.62, .84, 1.0), (.10, .24, .38), (.9, .97, 1), (.75, .92, 1)), "lava": ((.05, .042, .04), (.018, .014, .013), (.10, .05, .03), (.07, .055, .05)), "marble": ((.93, .92, .89), (.72, .70, .66), (.86, .60, .26), (.88, .62, .28))}[LOOK]
mt = 0.0 if LOOK in ("ice", "marble", "lava") else 1.0; GL = {"steel": (.05, 1, .24), "gold": (1, .72, .30), "ice": (.25, .75, 1), "lava": (1, .20, .02), "marble": (.05, 1, .24)}[LOOK]; es = {"steel": 6, "gold": 3, "ice": 4, "lava": 11, "marble": 3}[LOOK] * (.45 if SHOT in ("macro", "close", "gears") else 1)
def M_(n, c, r, sc=5, scr=.2):
    m = metal(n, c, r, sc, scr, .14); m.b.inputs["Metallic"].default_value = mt
    if LOOK == "ice": m.b.inputs["Transmission Weight"].default_value = .25; m.b.inputs["Roughness"].default_value = .1
    if LOOK == "lava" and n in ("dark", "gold"): v = m.math("ABSOLUTE", m.math("SUBTRACT", m.noise(2.6, 5, .6), .5)); m.set("Emission Color", m.mix(m.ramp(v, .0, .020), (1.0, .22, .02), (0, 0, 0))); m.b.inputs["Emission Strength"].default_value = 5
    return m.m
steel, dark, gold, hand = M_("steel", P[0], .27), M_("dark", P[1], .36, 9, .35), M_("gold", P[2], .22), M_("hand", P[3], .20, 3, .12); em = glow("em", GL, es).m; emd = glow("emd", GL, es * .35).m
def lathe(prof, mat, n=192, z=0, smooth=False, xy=(0, 0)): p = np.array(prof, float); a = np.arange(n) / n * 2 * np.pi; m = len(p); v = np.stack([np.outer(np.cos(a), p[:, 0]) + xy[0], np.outer(np.sin(a), p[:, 0]) + xy[1], np.repeat(p[None, :, 1], n, 0) + z], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(n), np.arange(m), indexing="ij"); q = lambda i, j: (i % n) * m + j % m; f = np.stack([q(i, j), q(i + 1, j), q(i + 1, j + 1), q(i, j + 1)], -1).reshape(-1, 4); return mesh("lathe", v, f, mat, smooth=smooth)
def bars(r0, r1, w, z0, z1, ang, mat):
    ang = np.asarray(ang, float); n = len(ang); d = np.stack([np.sin(ang), np.cos(ang), 0 * ang], 1); t = np.stack([np.cos(ang), -np.sin(ang), 0 * ang], 1); o = d * ((r0 + r1) / 2) + np.array([0, 0, z0]); v, f = boxes(o, t, d, np.repeat([[0, 0, 1.]], n, 0), np.broadcast_to(w, n).astype(float), np.full(n, r1 - r0), np.full(n, z1 - z0)); return mesh("bars", v, f, mat)
def bevelled(o, w=.004): m = o.modifiers.new("bev", "BEVEL"); m.width = w; m.segments = 2; m.limit_method = "ANGLE"; return o
def gear(R, teeth, th, mat, xy, z, spokes=5):
    n = teeth * 4; a = np.arange(n) / n * 2 * np.pi; ro = np.where((np.arange(n) % 4) < 2, R, R * .90); ri = R * .74; v = []
    for zz in (0, th): v += [np.stack([np.cos(a) * ro, np.sin(a) * ro, np.full(n, zz)], 1), np.stack([np.cos(a) * ri, np.sin(a) * ri, np.full(n, zz)], 1)]
    v = np.concatenate(v); i = np.arange(n); j = (i + 1) % n; q = lambda k, i: k * n + i; f = np.concatenate([np.stack([q(2, i), q(2, j), q(3, j), q(3, i)], 1), np.stack([q(0, j), q(0, i), q(1, i), q(1, j)], 1), np.stack([q(0, i), q(0, j), q(2, j), q(2, i)], 1), np.stack([q(1, j), q(1, i), q(3, i), q(3, j)], 1)]); o = mesh("gear", v, f, mat); bevelled(o, .003)
    sp = bars(R * .10, R * .78, R * .11, th * .15, th * .85, np.arange(spokes) / spokes * 2 * np.pi, mat); sp.parent = o; h = lathe([(.001, 0), (R * .20, 0), (R * .20, th * 1.5), (R * .10, th * 1.7), (.001, th * 1.7)], gold, 32); h.parent = o; o.location = (*xy, z); return o
def blade(L, w, z, tail, mat, ridge=.018):
    t = np.array([-tail, -tail * .5, 0, L * .12, L * .42, L * .86, L]); hw = np.array([.25, .55, .75, 1.0, .82, .42, .0]) * w; v = []; n = len(t)
    for x, h in zip(t, hw): v += [(-h, x, 0), (0, x, ridge if h > 0 else 0), (h, x, 0), (0, x, -.006)]
    f = [];
    for i in range(n - 1):
        a, b = i * 4, i * 4 + 4; f += [(a, a + 1, b + 1, b), (a + 1, a + 2, b + 2, b + 1), (a + 2, a + 3, b + 3, b + 2), (a + 3, a, b, b + 3)]
    f += [(3, 2, 1, 0)]; o = mesh("blade", v, [list(q)[::-1] for q in f], mat); o.location = (0, 0, z); return o
# ---- dial
lathe([(.001, 0), (1.02, 0), (1.02, .02), (.001, .02)], dark); lathe([(.62, .02), (.62, .14), (.64, .15), (.985, .15), (1.0, .14), (1.0, .02)], dark, 256)
for r in (.665, .672, .945, .952): lathe([(r, .149), (r + .003, .156), (r + .006, .149)], steel, 256)
lathe([(.600, .06), (.600, .175), (.612, .185), (.632, .185), (.644, .175), (.644, .06)], gold, 256, smooth=False)
lathe([(1.0, 0), (1.0, .20), (1.03, .255), (1.07, .27), (1.11, .255), (1.14, .20), (1.14, 0)], steel, 256); bevelled(bars(1.115, 1.155, .030, .02, .185, np.arange(90) / 90 * 2 * np.pi, dark), .004)
h12 = np.arange(1, 12) / 12 * 2 * np.pi; bevelled(bars(.695, .925, .060, .15, .205, h12, steel), .006); bars(.715, .905, .013, .20, .2085, h12, em); off = .046
for sx in (-1, 1): o = bevelled(bars(.695, .925, .060, .15, .215, [0], steel), .006); o.location.x = sx * off; o = bars(.715, .905, .013, .21, .2185, [0], em); o.location.x = sx * off
mi = np.array([i for i in range(60) if i % 5]) / 60 * 2 * np.pi; bars(.885, .935, .010, .15, .168, mi, steel); lathe([(.955, .150), (.955, .1535), (.962, .1535), (.962, .150)], emd, 256)
gs = [gear(.300, 44, .035, gold, (0, 0), .115, 6), gear(.205, 30, .030, steel, (.345, .235), .075, 5), gear(.225, 34, .030, steel, (-.335, .20), .060, 5), gear(.190, 28, .030, gold, (-.20, -.375), .085, 4), gear(.215, 32, .028, steel, (.25, -.345), .055, 5), gear(.105, 18, .030, dark, (.49, -.07), .10, 3), gear(.115, 18, .030, dark, (-.50, -.11), .10, 3), gear(.150, 24, .026, dark, (.02, .47), .045, 4)]
ratio = [1, -44 / 30, -44 / 34, -44 / 28, -44 / 32, 1.9, 1.8, 1.6]
# ---- hands. TICK = seconds between ticks in the shot, FIRST = when the first one lands, START = clock seconds at the start
TICK, FIRST, START = float(A.get("tick", .6)), float(A.get("first", .3)), float(A.get("start", 57)); steps = np.zeros(F); vel = np.zeros(F)
for k in range(12):
    q = tt - FIRST - k * TICK
    if START + k + 1 > 60: break
    steps += np.where(q > 0, 1 - np.exp(-q * 26) * np.cos(q * 62), 0)
sec = START + steps; aS = -(sec / 60) * 2 * np.pi; aM = -((59 + sec / 60) / 60) * 2 * np.pi; aH = -((23 % 12 + (59 + sec / 60) / 60) / 12) * 2 * np.pi
hH, hM, hS = blade(.50, .070, .245, .10, hand, .026), blade(.845, .050, .290, .13, hand, .022), blade(.90, .014, .335, .20, em, .010); hc = lathe([(.0, 0), (.040, 0), (.040, .014), (.022, .014), (.022, 0)], em, 48); hc.parent = hS; hc.location = (0, -.215, 0)
for o, a in ((hH, aH), (hM, aM), (hS, aS)): anim(o, quat=qaxis((0, 0, 1), a))
for g, r in zip(gs, ratio): anim(g, quat=qaxis((0, 0, 1), (steps * .30 + tt * .16) * r))
lathe([(.001, .20), (.072, .20), (.072, .36), (.050, .385), (.001, .385)], hand, 64); lens = Mat("lens", (.004, .007, .006), 0, .03, spec=.8).m; dome = [(.062 * math.sin(q), .372 + .030 * math.cos(q)) for q in np.linspace(math.pi / 2, .001, 12)]; lathe(dome, lens, 96, smooth=True); lathe([(.062, .372), (.063, .392), (.067, .396), (.072, .390), (.072, .36)], gold, 96); lathe([(.0725, .372), (.0725, .378), (.0765, .378), (.0765, .372)], emd, 96)  # the lens at the hub: the compositor puts the coming world inside it
# ---- light
world_env(ROOT + "/assets/textures/env_dark.exr", .8 if LOOK != "marble" else .5); area((-2.6, 2.4, 2.6), (0, 0, 0), 1.0, 90, (.92, .97, 1), 3.2); area((2.8, -1.2, 1.0), (0, 0, 0), .8, 60, GL if LOOK != "lava" else (1, .4, .15), 2.6); area((.4, 3.0, .7), (0, .2, .1), 2.4, 60, (1, .97, .92), .3); g_ = point((0, 0, .045), 2.4 if LOOK != "marble" else .8, GL, .2)
k = tt / tt[-1]; sm_ = lambda x: x * x * (3 - 2 * x); cam = None
if SHOT == "front": d = 6.05; cam = camera((0, 0, d), (0, 0, 0), 50)
if SHOT == "pull": e = k * k * k * (k * (k * 6 - 15) + 10); d = .150 * (5.65 / .150) ** e; cam = camera(lens=50); cam.data.clip_start = .02; anim_cam(cam, np.stack([0 * k, 0 * k, .40 + d], 1), np.zeros((F, 3))); json.dump(dict(d=d.tolist(), lens=.062, z=.40, fps=FPS), open(ROOT + "/data/pull.json", "w"))
if SHOT == "macro": cam = camera(lens=58, fstop=5.0, focus=.60); L = np.stack([-.60 + .13 * k, .50 + .10 * k, .62 - .05 * k], 1); anim_cam(cam, L, np.repeat([[-.13, .84, .20]], F, 0), np.repeat([[.45, .6, .7]], F, 0))
if SHOT == "gears": cam = camera(lens=40, fstop=5.0, focus=.72); L = np.stack([.74 - .34 * k, -.20 + .16 * k, .62 - .06 * k], 1); anim_cam(cam, L, np.stack([.27 - .10 * k, .20 + .02 * k, .08 + 0 * k], 1), np.repeat([[-.35, 1, 0]], F, 0))
if SHOT == "wide": cam = camera(lens=46); a = -.98 + .56 * sm_(k); d = 5.9 - .95 * k; anim_cam(cam, np.stack([d * np.sin(a), -1.5 + .9 * k, d * np.cos(a)], 1), np.repeat([[0, .02, .1]], F, 0), np.repeat([[-.18, 1, 0]], F, 0))
if SHOT == "close": cam = camera(lens=50, fstop=4.0, focus=.98); L = np.stack([-.34 + .20 * k, .05 + .10 * k, 1.05 - .12 * k], 1); anim_cam(cam, L, np.repeat([[-.02, .70, .22]], F, 0), np.repeat([[.10, 1, 0]], F, 0))
print("@@ ready", f"{time.time() - t0:.0f} s", flush=True)
fr = [int(q) for q in A["f"].split(",")] if "f" in A else range(int(A.get("a", 0)), int(A.get("b", F)), int(A.get("step", 1))); render(A.get("out", f"clock_{SHOT}" + ("" if LOOK == "steel" else "_" + LOOK)), fr)
