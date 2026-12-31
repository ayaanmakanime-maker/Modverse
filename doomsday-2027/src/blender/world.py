"""THE LAST WORLD: 60-odd slabs of dead worlds (ice, volcano, city, temple, desert, forest, crust, crystal) fall in, tumble, lock, flood and breathe.
Real geometry: every slab is a closed mesh with relief on top, rock below, and buildings or trees standing on it."""
from lib import *
A = args(); PREV = "preview" in A; SUB = int(A.get("sub", 7 if PREV else 9)); N = 74; T = 3.8; F = int(A.get("n", 216)); DUR = F / FPS; rng = np.random.default_rng(2027)
W, H = (540, 960) if PREV else (int(A.get("w", 1080)), int(A.get("h", 1920))); s = reset(W, H, int(A.get("spp", 10 if PREV else 20)))
t0 = time.time()
# ---- sphere and irregular cells
bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=SUB, radius=1); V = np.array([v.co for v in bm.verts]); FC = np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free(); V /= np.linalg.norm(V, axis=1)[:, None]
i = np.arange(N) + .5; ph = np.arccos(1 - 2 * i / N); th = np.pi * (1 + 5 ** .5) * i; S = np.stack([np.cos(th) * np.sin(ph), np.cos(ph), np.sin(th) * np.sin(ph)], 1) + rng.normal(0, .085, (N, 3)); S /= np.linalg.norm(S, axis=1)[:, None]
wob = np.stack([fbm(V * 3.1 + 5 * k, 5) for k in (1, 2, 3)], 1); q = V + wob * .16; q /= np.linalg.norm(q, axis=1)[:, None]; D = q @ S.T; o2 = np.argpartition(-D, 1, axis=1)[:, :2]; d2 = np.take_along_axis(D, o2, 1); sw = d2[:, 0] < d2[:, 1]; o2[sw] = o2[sw][:, ::-1]; d2[sw] = d2[sw][:, ::-1]
cell = o2[:, 0]; edge = np.arccos(np.clip(d2[:, 1], -1, 1)) - np.arccos(np.clip(d2[:, 0], -1, 1)) # 0 on a border
# ---- which slab is which world. The camera ends facing +z, so the best-looking kinds are placed there
kinds = np.array(["ice", "volcano", "city", "temple", "desert", "forest", "crust", "crystal"]); B = rng.permutation(np.resize(np.arange(8), N)); sea = np.zeros(N, bool); sea[np.argsort([fbm(S[k][None] * 1.7 + 3.3, 2)[0] for k in range(N)])[:21]] = True
front = np.argsort(-(S @ np.array([-.12, .22, .97]))); want = [2, 3, 0, 1, 5, 7, 4, 2, 0, 3, 1, 4, 5]; sea[front[[5, 9, 12]]] = True; j = 0
for k in front[:18]:
    if not sea[k] and j < len(want): B[k] = want[j]; j += 1
land = [k for k in range(N) if not sea[k]]; print("@@ slabs", len(land), "sphere points", len(V), f"{time.time() - t0:.0f} s", flush=True)
C3 = lambda *c: np.array(c, float)
def terrain(k, P, e):
    """relief, colour, glow for points P of slab k; e = distance to the slab's border"""
    b = kinds[B[k]]; o = k * 3.7; inn = sm(0, .07, e); f = fbm(P * 9 + o, 5); r = ridged(P * 7 + o, 6); g = np.zeros((len(P), 3)); lo = lambda a, c, t: a + (c - a) * np.clip(t, 0, 1)[:, None]
    if b == "ice": h = (r - .42) * .115 * inn + fbm(P * 40 + o, 3) * .004 + .010; c = lo(C3(.16, .24, .33), C3(.86, .93, 1.0), sm(.28, .62, r + f * .25)); g = np.clip(.32 - r, 0, 1)[:, None] * C3(.05, .5, .9) * .6
    elif b == "volcano":
        d = np.arccos(np.clip(P @ S[k], -1, 1)); w = .085; cone = np.exp(-(d / w) ** 1.25) * .125; cr = np.exp(-(d / (w * .32)) ** 4) * .070; h = cone - cr + (r - .5) * .03 * inn; crack = sm(.80, .95, ridged(P * 13 + o, 3)); hot = np.clip(np.exp(-(d / (w * .30)) ** 4) * 1.6 + crack * sm(.24, .04, d), 0, 1.6); c = lo(C3(.022, .02, .022), C3(.09, .07, .065), r); g = hot[:, None] * C3(3.4, .62, .07)
    elif b == "city": h = np.full(len(P), .006) + f * .002; c = np.repeat(C3(.05, .062, .07)[None], len(P), 0); a, bb = P @ perp(S[k])[0], P @ perp(S[k])[1]; gr = np.maximum(np.abs(np.modf(a * 26 + 50)[0] - .5), np.abs(np.modf(bb * 26 + 50)[0] - .5)); g = sm(.455, .49, gr)[:, None] * C3(.25, 1.0, .75) * .8 * inn[:, None]
    elif b == "temple": h = f * .012 + .006; c = lo(C3(.40, .29, .17), C3(.66, .52, .32), f + .5)
    elif b == "desert": u = P @ perp(S[k])[0] * 46 + fbm(P * 6 + o, 3) * 6; dn = np.abs(np.sin(u)); h = dn ** .7 * .011 * inn + f * .012 + .004; c = lo(C3(.42, .19, .07), C3(.82, .47, .20), dn * .7 + f * .4)
    elif b == "forest": h = (f + .25) * .035 * inn + .006; c = lo(C3(.018, .055, .022), C3(.07, .15, .045), f + .5)
    elif b == "crust":
        h = (r - .5) * .05 * inn
        for m in range(9): z = P @ norm(S[k] + rng.normal(0, .12, 3)); d = np.arccos(np.clip(z, -1, 1)); R = .018 + .03 * rng.random(); h = h - np.exp(-(d / R) ** 4) * R * .45 + np.exp(-((d - R) / (R * .28)) ** 2) * R * .22
        c = lo(C3(.10, .10, .105), C3(.34, .33, .32), f * .7 + .5)
    else: h = (r - .5) * .035 * inn; c = lo(C3(.02, .05, .045), C3(.10, .24, .20), r); g = np.clip(r - .72, 0, 1)[:, None] * C3(0, 1, .5) * 1.5
    return h, c, g
def norm(v): return v / np.linalg.norm(v)
def perp(n): a = norm(np.cross(n, [0.31, .9, .1])); return a, np.cross(n, a)
def things(k, P, h, e):
    """buildings, pyramids, columns, trees, crystals standing on the slab"""
    b = kinds[B[k]]; ok = np.where(e > .03)[0]; out = []
    if not len(ok): return out
    def pick(n): i = rng.choice(ok, min(n, len(ok)), replace=False); n_ = P[i]; ax = np.cross(n_, [0.31, .9, .1]); ax /= np.linalg.norm(ax, axis=1)[:, None]; return i, n_ * (1 + h[i] - .003)[:, None], ax, np.cross(n_, ax), n_, len(i)
    def add(v, f, col, gl=(0, 0, 0)): out.append((v, f, {"Col": np.broadcast_to(np.asarray(col, float), (len(v), 3)).copy(), "Emi": np.broadcast_to(np.asarray(gl, float), (len(v), 3)).copy(), "seam": np.zeros(len(v))}))
    if b == "city":
        i, o, ax, ay, az, n = pick(620); d = np.arccos(np.clip(az @ S[k], -1, 1)); sz = rng.uniform(.005, .011, n); hh = rng.uniform(.006, .026, n) + .070 * np.exp(-(d / .06) ** 2) * rng.random(n) ** 1.6; v, f = boxes(o, ax, ay, az, sz, sz * rng.uniform(.7, 1.3, n), hh); lit = np.repeat(rng.random(n) ** 3, 8); top = np.tile([0, 0, 0, 0, 1, 1, 1, 1], n); gc = np.where(np.repeat(rng.random(n) < .3, 8)[:, None], C3(1, .75, .4), C3(.35, 1, .8)); add(v, f, np.repeat(rng.uniform(.05, .22, n), 8)[:, None] * C3(.9, 1, 1.05), gc * (lit * (.35 + .9 * top))[:, None] * 2.2)
        i, o, ax, ay, az, n = pick(26); v, f = cones(o, ax, ay, az, np.full(n, .0045), rng.uniform(.04, .095, n), 5); add(v, f, (.3, .34, .36), (0, .3, .16))
    if b == "temple":
        i, o, ax, ay, az, n = pick(7); v, f = cones(o, ax, ay, az, rng.uniform(.028, .062, n), rng.uniform(.035, .07, n), 4); add(v, f, (.74, .56, .31))
        i, o, ax, ay, az, n = pick(5); L = []
        for m in range(n):
            for sx in (-1, 1):
                for u in np.linspace(-1, 1, 6): L.append(o[m] + ax[m] * sx * .012 + ay[m] * u * .032)
            v, f = boxes((o[m] + az[m] * .026)[None], ax[m][None], ay[m][None], az[m][None], C3(.034), C3(.074), C3(.006)); add(v, f, (.8, .68, .48))
        L = np.array(L); r = np.repeat(np.arange(n), 12); v, f = boxes(L, ax[r], ay[r], az[r], np.full(len(L), .0055), np.full(len(L), .0055), np.where(rng.random(len(L)) < .2, .012, .027)); add(v, f, (.8, .68, .48))
        i, o, ax, ay, az, n = pick(60); v, f = boxes(o, ax, ay, az, rng.uniform(.006, .014, n), rng.uniform(.006, .014, n), rng.uniform(.004, .012, n)); add(v, f, (.6, .46, .28))
    if b == "forest":
        i, o, ax, ay, az, n = pick(1500); v, f = cones(o, ax, ay, az, rng.uniform(.003, .0065, n), rng.uniform(.010, .024, n), 5); sh = np.repeat(rng.uniform(.5, 1.3, n), 6)[:, None]; add(v, f, sh * C3(.025, .10, .035))
    if b == "crystal":
        i, o, ax, ay, az, n = pick(70); az = az + rng.normal(0, .35, az.shape); az /= np.linalg.norm(az, axis=1)[:, None]; hh = rng.uniform(.015, .075, n) * rng.random(n) + .010; v, f = cones(o, ax, ay, az, hh * .16 + .002, hh, 6); t = np.tile([0, 0, 0, 0, 0, 0, 1], n); add(v, f, (.10, .34, .27), t[:, None] * C3(.04, .8, .36))
    if b == "ice":
        i, o, ax, ay, az, n = pick(40); hh = rng.uniform(.01, .05, n); v, f = cones(o, ax, ay, az, hh * .35, hh, 5); add(v, f, (.8, .9, 1))
    if b == "crust":
        i, o, ax, ay, az, n = pick(90); z = rng.uniform(.004, .016, n); v, f = boxes(o, ax, ay, az, z, z, z); add(v, f, (.22, .22, .22))
    return out
# ---- material: colour, glow and border light come from the mesh; a fine bump adds rock grain
M = Mat("slab", rough=.8, spec=.35); col = M.attr("Col"); M.set("Base Color", col.outputs[0]); em = M.attr("Emi"); se = M.attr("seam"); ob = M.node("ObjectInfo"); mul = M.node("VectorMath", operation="SCALE"); M.l(ob.outputs["Color"], mul.inputs[0]); M.l(M.math("MULTIPLY", se.outputs["Fac"] if "Fac" in se.outputs else se.outputs[2], 5.0), mul.inputs[3]); ad = M.node("VectorMath", operation="ADD"); M.l(em.outputs[0], ad.inputs[0]); M.l(mul.outputs[0], ad.inputs[1]); M.set("Emission Color", ad.outputs[0]); M.b.inputs["Emission Strength"].default_value = 1.0
# ---- build slabs
slabs = []; fc = cell[FC]; own = fc[:, 0]; tris = 0
for k in land:
    ff = FC[own == k]; u, inv = np.unique(ff, return_inverse=True); ff = inv.reshape(-1, 3); P = V[u]; e = np.where(cell[u] == k, edge[u], 0); h, c, g = terrain(k, P, e); h = h * sm(0, .02, e + .004); top = P * (1 + h)[:, None]; n = len(u); cen = norm(P.mean(0)) * .93
    seam = (1 - sm(.004, .020, e)) * .9
    be = np.concatenate([ff[:, [0, 1]], ff[:, [1, 2]], ff[:, [2, 0]]]); key = be[:, 0] * (n + 1) + be[:, 1]; rk = be[:, 1] * (n + 1) + be[:, 0]; be = be[~np.isin(key, rk)]; lv, vs, cs, ss_, fs = [1, .965, .915, .85, .79], [top], [c], [seam], [ff]; base = 0; m = n
    for a, r in enumerate(lv[1:]): # rock sides, narrowing downwards like a torn-out root
        nz = fbm(P * 11 + a * 5 + k, 3)[:, None]; w = P * (r + nz * .02) ; q = cen + (w - cen) * (1 - .10 * (a + 1) - nz * .10) if a < 3 else cen * .86 + (P * r - cen * .86) * .46; vs.append(q); st = .5 + .5 * np.sin(r * 160 + nz[:, 0] * 5); cs.append((.035 + .055 * st)[:, None] * C3(1.0, .86, .74)); ss_.append(np.full(n, [.34, .07, .03, .05][a])); x, y = be[:, 0], be[:, 1]; fs.append(np.concatenate([np.stack([x + base, x + m, y + base], 1), np.stack([y + base, x + m, y + m], 1)])); base = m; m += n
    fs.append(ff[:, ::-1] + base); at = {"Col": np.concatenate(cs), "Emi": np.concatenate([g] + [np.zeros((n, 3))] * 4), "seam": np.concatenate(ss_)}; v, f, a = join_np([(np.concatenate(vs), np.concatenate(fs), at)] + things(k, P, h, e)); used = np.unique(f); re = np.full(len(v), -1); re[used] = np.arange(len(used)); v, f = v[used], re[f]; a = {z: q[used] for z, q in a.items()}
    ob_ = mesh(f"slab{k}", v - cen, f, M.m, a, loc=cen); slabs.append((k, ob_, cen)); tris += len(f)
print("@@ built", tris, "triangles", f"{time.time() - t0:.0f} s", flush=True)
# ---- choreography (seconds from the first point of light)
tt = np.arange(F) / FPS; hub = link(bpy.data.objects.new("hub", None)); spin = qaxis((0, 1, 0), -.55 + .105 * tt); anim(hub, quat=spin)
order = sorted(range(len(slabs)), key=lambda z: slabs[z][2] @ np.array([-.1, .1, 1.0]) + rng.normal(0, .55)); hits = np.concatenate([[1.05, 1.35, 1.65, 1.8, 1.95, 2.1], np.linspace(2.18, 3.72, len(slabs) - 6)]); lock = np.zeros(len(slabs)); lock[order] = hits; json_hits = sorted(hits.tolist())
for z, (k, o, cen) in enumerate(slabs):
    L = lock[z]; st = L - rng.uniform(1.5, 2.6); s1 = np.clip((tt - st) / (L - st), 0, 1); D0 = rng.uniform(1.6, 4.2); far = D0 * (1 - s1 ** 2.6); aft = np.clip(tt - L, 0, None); far = far - np.where(tt >= L, .030 * np.exp(-aft * 11) * np.cos(aft * 38), 0); far = np.where(tt < st, D0 + (st - tt) * .28, far); ax = norm(np.array([rng.normal(0, .35), 1, rng.normal(0, .35)])); ang = rng.uniform(1.2, 2.6) * (1 - s1 ** 1.5) + np.where(tt < st, (st - tt) * .5, 0); p = qrot(qaxis(ax, ang), np.broadcast_to(cen, (F, 3))) * (1 + far)[:, None]
    tum = qaxis(norm(rng.normal(size=3)), (rng.uniform(2.5, 6.5) * (1 - s1) ** 1.1) + np.where(tt < st, (st - tt) * 1.1, 0)); fl = np.where(tt >= L, 5.5 * np.exp(-aft * 6.5), .16 + .5 * s1 ** 6); fin = .13 + .30 * np.exp(-((((tt - 3.95) * 1.6 - (cen[1] + 1) * .8)) / .22) ** 2) * 6 * (tt > 3.7); inten = np.where(tt > 3.7, np.maximum(fl, fin * sm(3.6, 4.0, tt)), fl); g = sm(4.3, 5.3, tt)[:, None]; colr = np.array(EMERALD) * (1 - g * .72) + np.array(GOLD) * g * .72
    o.parent = hub; anim(o, loc=p, quat=tum, color=np.concatenate([colr * inten[:, None], np.ones((F, 1))], 1))
# ---- small debris: a dozen rock shapes, linked
rm = Mat("rock", (.075, .07, .066), 0, .85); rm.bump(rm.noise(6, 5, .7), .5, .05); rocks = []
for a in range(12):
    b_ = bmesh.new(); bmesh.ops.create_icosphere(b_, subdivisions=2, radius=1); v = np.array([q.co for q in b_.verts]); f = np.array([[q.index for q in p.verts] for p in b_.faces]); b_.free(); v = v * (1 + .55 * noise(v * 1.4 + a * 7))[:, None] * rng.uniform(.5, 1.2, 3); ro = mesh(f"rock{a}", v, f, rm.m); rocks.append(ro.data); bpy.data.objects.remove(ro)
ND = 180 if PREV else 520
for a in range(ND):
    o = link(bpy.data.objects.new(f"d{a}", rocks[a % 12])); L = rng.uniform(1.2, 4.1); st = -1.5; s1 = np.clip((tt - st) / (L - st), 0, 1); R0 = rng.uniform(1.9, 6.5); R = R0 + (.80 - R0) * s1 ** 2.4; ax = norm(np.array([rng.normal(0, .3), 1, rng.normal(0, .3)])); p0 = norm(np.array([rng.normal(), rng.normal(0, .38), rng.normal()])); an = rng.uniform(2, 5) * (1 - (1 - s1) ** .8) + rng.uniform(0, 6); z = np.where(tt < L, 1, 0) * rng.uniform(.008, .045) * (1 + (a % 17 == 0) * 1.6); anim(o, loc=qrot(qaxis(ax, an), np.broadcast_to(p0, (F, 3))) * R[:, None], quat=qaxis(norm(rng.normal(size=3)), tt * rng.uniform(1, 7)), scale=z)
# ---- the light inside, the sea, the clouds
core = Mat("core", (0, 0, 0), 0, 1, (1, 1, 1), 1); nz = core.noise(5, 6, .65); n2_ = core.noise(13, 5, .6); vn = core.math("ABSOLUTE", core.math("SUBTRACT", nz, .5)); v2 = core.math("ABSOLUTE", core.math("SUBTRACT", n2_, .5)); hot = core.math("ADD", core.math("SUBTRACT", 1.0, core.ramp(vn, .0, .075)), core.math("MULTIPLY", core.math("SUBTRACT", 1.0, core.ramp(v2, .0, .05)), .45), True); core.set("Emission Color", core.mix(hot, (.002, .050, .018), (.80, 1.0, .74))); v = V[:]; co = mesh("core", V * .74, FC, core.m, smooth=True) if SUB <= 7 else None
if co is None: bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=6, radius=.74); me = bpy.data.meshes.new("core"); bm.to_mesh(me); bm.free(); co = link(bpy.data.objects.new("core", me)); me.materials.append(core.m); me.shade_smooth()
sc = np.interp(tt, [0, .5, 1.0, 1.9, 2.6], [.010, .016, .07, .55, 1.0]); anim(co, scale=sc); es = core.b.inputs["Emission Strength"]; ke = np.interp(tt, [0, .5, 1.2, 2.2, 3.2, 3.9], [70, 60, 22, 4.2, 2.4, 1.0])
for f_ in range(F): es.default_value = ke[f_]; es.keyframe_insert("default_value", frame=f_)
pl = point((0, 0, 0), 1, (.78, 1, .9), .06); channel(pl.data, "energy", np.interp(tt, [0, .4, 1.0, 1.9, 2.8, 3.6], [5, 12, 70, 170, 90, 0]))
sea_ = Mat("sea", (.004, .030, .036), 0, .16, spec=.6); sea_.bump(sea_.noise(30, 2, .6), .10, .01); sc_ = sea_.attr("Col"); sea_.set("Base Color", sc_.outputs[0]); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=7, radius=1); me = bpy.data.meshes.new("sea"); bm.to_mesh(me); bm.free(); sv = np.array([q.co for q in me.vertices]); sf = np.array([[q for q in p.vertices] for p in me.polygons]); dp = sm(-.25, .35, fbm(sv * 2.6, 6))[:, None]; so = mesh("sea", sv, sf, sea_.m, {"Col": np.array([.002, .018, .030]) * (1 - dp) + np.array([.006, .070, .066]) * dp}, smooth=True); so.parent = hub; anim(so, scale=np.where(tt < 2.95, .02, np.interp(tt, [2.95, 4.15, 4.5], [.755, .990, .994])))
cl = Mat("cloud", (.95, .97, 1), 0, 1, spec=0); vis = cl.node("ObjectInfo"); ca = cl.attr("dens"); cl.set("Alpha", cl.math("MULTIPLY", ca.outputs["Fac"] if "Fac" in ca.outputs else ca.outputs[2], vis.outputs["Alpha"])); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=8, radius=1); cv = np.array([q.co for q in bm.verts]); cf = np.array([[q.index for q in p.verts] for p in bm.faces]); bm.free()
wp = np.stack([fbm(cv * 1.6 + 7 * k, 4) for k in (1, 2, 3)], 1); dn = fbm(cv * 2.1 + wp * 1.3, 7, g=.58) + .35 * fbm(cv * np.array([5, 11, 5]) + wp * 3, 5); clo = mesh("cloud", cv, cf, cl.m, {"dens": sm(.10, .46, dn) * .95}, smooth=True); anim(clo, quat=qaxis((.1, .99, 0), -.5 + .15 * tt), scale=np.full(F, 1.050), color=np.stack([np.ones(F)] * 3 + [sm(3.7, 5.0, tt)], 1)); clo.visible_shadow = "shadow" in A
for o_, t_ in ((clo, 3.7), (so, 2.93)):
    for f_ in (0, int(t_ * FPS)): o_.hide_render = f_ == 0; o_.keyframe_insert("hide_render", frame=f_)
# ---- light and camera
sun((-.80, .62, .42), 5.2, (1, .965, .90)); sun((.9, -.1, -.75), 1.4, (.25, 1, .62)); world_env(ROOT + "/assets/textures/env_dark.exr", .22)
key = np.array([0, .55, 1.4, 2.4, 3.3, 4.2, 5.2, 7.2]); dist = np.interp(tt, key, [7.6, 6.0, 4.1, 3.35, 3.45, 4.15, 4.85, 5.35]); az = np.interp(tt, key, [-.75, -.62, -.40, -.12, .10, .10, .04, 0]); el = np.interp(tt, key, [-.10, -.05, .16, .30, .26, .20, .16, .14])
ker = np.ones(13) / 13; pad = lambda a: np.convolve(np.pad(a, 6, "edge"), ker, "valid"); dist, az, el = pad(pad(dist)), pad(pad(az)), pad(pad(el)); ly = pad(pad(np.interp(tt, key, [0, 0, 0, 0, .04, .16, .34, .38])))
loc = np.stack([dist * np.sin(az) * np.cos(el), dist * np.sin(el), dist * np.cos(az) * np.cos(el)], 1); look = np.stack([np.zeros(F), ly, np.zeros(F)], 1); roll = pad(pad(np.interp(tt, key, [.30, .26, .16, .05, -.03, -.02, 0, 0]))); ups = np.stack([np.sin(roll), np.cos(roll), np.zeros(F)], 1); cam = camera(lens=44); anim_cam(cam, loc, look, ups)
import json; json.dump({"locks": json_hits, "cam": loc.tolist(), "look": look.tolist(), "up": ups.tolist(), "lens": 44}, open(ROOT + "/data/world_motion.json", "w"))
print("@@ scene ready", f"{time.time() - t0:.0f} s", flush=True)
fr = [int(q) for q in A["f"].split(",")] if "f" in A else range(int(A.get("a", 0)), int(A.get("b", F)), int(A.get("step", 1))); render(A.get("out", "world_prev" if PREV else "world"), fr)
