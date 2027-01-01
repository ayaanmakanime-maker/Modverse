"""Step 3 (Blender): puts NEXUS together from the draped clothes, the hands of the base body and hand-built parts, rigs it, adds the materials and saves
character/models/NEXUS_CHARACTER.blend. Everything is editable geometry. usage: python character/build/character.py"""
import sys, os, time; R = os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")); sys.path[:0] = [R + "/engine", R + "/character/build"]
import bpy, bmesh, math, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from mathutils import Vector, Matrix
from blib import *
import skel as S
D = R + "/character/build/"; T0 = time.time()
def log(*a): print(f"[{time.time()-T0:5.0f}s]", *a, flush=True)
RED, DARKRED, BLACK = (.46, .0030, .0085), (.13, .0008, .0022), (.0045, .0048, .0058)
s = reset(1080, 1920, 16, True, 0, 3); col = {n: bpy.data.collections.new(n) for n in ("NEXUS", "NEXUS_rig")}; [s.collection.children.link(c) for c in col.values()]
def put_in(o, c="NEXUS"): [q.objects.unlink(o) for q in list(o.users_collection)]; col[c].objects.link(o); return o
def sel(o): bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
# ================================================================== skeleton
ad = bpy.data.armatures.new("NEXUS_rig"); rig = bpy.data.objects.new("NEXUS_rig", ad); s.collection.objects.link(rig); put_in(rig, "NEXUS_rig"); sel(rig); bpy.ops.object.mode_set(mode="EDIT")
for n, (p, h, t, z, d) in S.B.items():
    b = ad.edit_bones.new(n); b.head, b.tail = h, t; b.align_roll(Vector(z)); b.use_deform = d and not n.startswith("string"); b.parent = ad.edit_bones[p] if p else None
bpy.ops.object.mode_set(mode="OBJECT"); err = max(np.abs(np.array(ad.bones[n].matrix_local.to_3x3()) - S.R0[n]).max() for n in S.NAMES); log("bones", len(ad.bones), "largest difference to the maths", round(err, 5)); ad.display_type = "STICK"
# ================================================================== weights of the body (bone heat), everything else inherits them
def big0(p):
    """hands scaled, then the shoulders broadened (the same steps as for the joints)"""
    w_, e_ = S.WR, S.EL; S.WR, S.EL = S.WR - [S.WIDE, 0, 0], S.EL - [S.WIDE, 0, 0]; p = S.big_hands(p); S.WR, S.EL = w_, e_; return S.widen(p)
b0 = np.load(D + "body_low.npz"); K = 1.88 / 1.690; v0 = b0["v"].copy(); v0[:, 2] -= v0[:, 2].min(); v0 *= K; v0[:, 0] *= 1 + .045 * np.exp(-((v0[:, 2] - 1.50) / .12) ** 2) * np.clip((np.abs(v0[:, 0]) - .08) / .12, 0, 1) ; v0 = S.raise_arms(v0); v0 = big0(v0)
tmp = mesh("tmp_body", v0, b0["f"]); sel(tmp); rig.select_set(True); bpy.context.view_layer.objects.active = rig; bpy.ops.object.parent_set(type="ARMATURE_AUTO"); DB = [n for n in S.NAMES if ad.bones[n].use_deform]; IX = {n: i for i, n in enumerate(DB)}; W0 = np.zeros((len(v0), len(DB))); vg = {g.index: IX.get(g.name) for g in tmp.vertex_groups}
for i, q in enumerate(tmp.data.vertices):
    for g in q.groups:
        if vg.get(g.group) is not None: W0[i, vg[g.group]] = g.weight
bad = W0.sum(1) < .01; log("body weights, vertices without:", int(bad.sum())); W0 /= np.maximum(W0.sum(1, keepdims=True), 1e-6); np.savez_compressed(D + "body_skin.npz", v=v0, f=b0["f"], W=W0.astype(np.float32), names=np.array(DB)); bpy.data.objects.remove(tmp, do_unlink=True)
for b in ad.bones:
    if b.name.startswith("string"): b.use_deform = True                # the cords follow their own bones (they were only left out of the automatic weights)
def kd(p): t = KDTree(len(p)); [t.insert(q, i) for i, q in enumerate(p)]; t.balance(); return t
def inherit(p, src, W, k=6):
    t = kd(src); o = np.zeros((len(p), W.shape[1]))
    for i, q in enumerate(p):
        r = t.find_n(q, k); w = np.array([1 / (x[2] + 1e-4) ** 2 for x in r]); o[i] = (W[[x[1] for x in r]] * w[:, None]).sum(0) / w.sum()
    return o / np.maximum(o.sum(1, keepdims=True), 1e-6)
def edges(f): e = np.concatenate([f[:, [i, (i + 1) % f.shape[1]]] for i in range(f.shape[1])]); e = e[e[:, 0] != e[:, 1]]; return np.unique(np.sort(e, 1), axis=0)
def smooth(a, f, it, lam=.5, keep=None):
    e = edges(f); n = len(a); deg = np.maximum(np.bincount(e.ravel(), minlength=n), 1)[:, None]; a = a.copy()
    for _ in range(it):
        o = np.zeros_like(a)
        for c in range(a.shape[1]):
            if a[:, c].any(): o[:, c] = np.bincount(e[:, 0], a[e[:, 1], c], n) + np.bincount(e[:, 1], a[e[:, 0], c], n)
        b = a + lam * (o / deg - a); a = b if keep is None else a + (b - a) * keep[:, None]
    return a
def bind(o, W, names=None):
    """vertex groups from a weight table (4 strongest per vertex) plus an armature modifier"""
    names = names or DB; W = W.copy(); cut = np.sort(W, 1)[:, -9][:, None] if W.shape[1] > 9 else 0; W[W <= cut] = 0; W /= np.maximum(W.sum(1, keepdims=True), 1e-9)
    for j, n in enumerate(names):
        i = np.where(W[:, j] > .002)[0]
        if len(i):
            g = o.vertex_groups.new(name=n)
            for w in np.unique(np.round(W[i, j], 3)): g.add(i[np.round(W[i, j], 3) == w].tolist(), float(w), "REPLACE")
    m = o.modifiers.new("rig", "ARMATURE"); m.object = rig; m.use_deform_preserve_volume = False; o.parent = rig; put_in(o); return o
def rigid(o, bone): W = np.zeros((len(o.data.vertices), 1)) + 1; return bind(o, np.c_[W, np.zeros((len(W), 5))], [bone] + ["_"] * 5)
def vec_attr(o, name, a): o.data.attributes.new(name, "FLOAT_VECTOR", "POINT").data.foreach_set("vector", np.asarray(a, np.float32).ravel())
# ================================================================== materials
def fleece(name, base, dark, scale=1.0, fuzz=1.0):
    """brushed fleece: matted fibres, darker between them; fuzz at grazing angles catches the coloured rim lights"""
    m = Mat(name, base, 0, .80, spec=.10); r = m.attr("rest").outputs["Vector"]; n1 = m.noise(8 * scale, 3, .6, vec=r); n2 = m.noise(360 * scale, 3, .75, vec=r); n3 = m.noise(1100 * scale, 2, .6, vec=r); t = m.math("ADD", m.math("MULTIPLY", n2, .60), m.math("MULTIPLY", n3, .40)); g = m.ramp(t, .38, .62)
    c = m.mix(g, dark, base); lw = m.node("LayerWeight"); lw.inputs["Blend"].default_value = .5; m.set("Base Color", m.mix(m.ramp(lw.outputs["Facing"], .58, .97, 0, .85), m.mix(m.ramp(n1, .35, .7, 0, .22), c, tuple(x * 1.3 for x in base)), (.40, .16, .40))); i = m.b.inputs; i["Sheen Weight"].default_value = .16 * fuzz; i["Sheen Roughness"].default_value = .20; i["Sheen Tint"].default_value = (.80, .45, .70, 1); m.bump(m.math("ADD", m.math("MULTIPLY", n2, .8), m.math("MULTIPLY", n3, .5)), .55, .0030); return m.m
M_H = fleece("hoodie fleece", RED, DARKRED); M_RIB = fleece("ribbed knit", tuple(x * .92 for x in RED), DARKRED, 1.6); M_ST = Mat("red thread", (.17, .0012, .0032), 0, .6, spec=.3).m
M_CORD = fleece("cord", tuple(x * 1.05 for x in RED), DARKRED, 2.2, .6); M_MET = Mat("dark metal", (.55, .56, .60), 1, .22).m
def skin():
    m = Mat("matte black hands", (.0075, .008, .0095), 0, .58, spec=.42); r = m.attr("rest").outputs["Vector"]; m.bump(m.noise(520, 4, .6, vec=r), .16, .0012); m.set("Roughness", m.ramp(m.noise(40, 4, .6, vec=r), .3, .7, .50, .68)); return m.m
M_SK = skin(); mf = Mat("deep black face", (.0004, .0004, .0005), 0, .9, spec=.03); M_FACE = mf.m
def cloth(name, base, sc): m = Mat(name, base, 0, .88, spec=.16); r = m.attr("rest").outputs["Vector"]; n = m.noise(700 * sc, 3, .6, vec=r); m.bump(n, .25, .0012); i = m.b.inputs; i["Sheen Weight"].default_value = .045; i["Sheen Roughness"].default_value = .45; return m.m
M_TR = cloth("black cotton", (.0036, .0038, .0046), 1.0); ms = Mat("sneaker", (.012, .012, .014), 0, .5, spec=.45); a = ms.attr("tint").outputs["Fac"]; hh = ms.attr("sole").outputs["Fac"]; rl = ms.math("MULTIPLY", ms.math("GREATER_THAN", hh, .30), ms.math("LESS_THAN", hh, .47)); cc_ = ms.mix(ms.math("GREATER_THAN", a, 1.5), ms.mix(ms.math("GREATER_THAN", a, .5), (.011, .011, .013), (.50, .010, .018)), (.155, .158, .170)); ms.set("Base Color", ms.mix(rl, cc_, (.55, .010, .018))); ms.set("Roughness", ms.ramp(a, .2, 1.2, .46, .70)); M_SH = ms.m
M_N = Mat("black satin thread", (.004, .004, .005), 0, .52, spec=.28).m
# ================================================================== hoodie
def outward(v, f):
    """flips the faces when they point towards the inside"""
    c = np.array([0, 0, 0.]); q = v[f]; n = np.cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 1]); m = q.mean(1); t = (m[:, 2] > 1.10) & (m[:, 2] < 1.40) & (np.abs(m[:, 0]) < .12) if v[:, 2].max() > 1.3 else np.ones(len(m), bool); s_ = (n * (m * [0, 1, 0] - [0, .02, 0]))[t].sum(); log("outward check", round(float(s_), 4)); return f if s_ > 0 else f[:, ::-1]
d = np.load(D + "hoodie_drape.npz"); gv, gf = d["v"], d["f"]; gf = outward(gv, gf)
def defold(v, f, limit=58, it=26, passes=3):
    for k in range(passes):
        q = v[f]; fn = np.cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 1]); fn /= np.linalg.norm(fn, axis=1)[:, None] + 1e-12; E_ = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 3]], f[:, [3, 0]]]); fi = np.tile(np.arange(len(f)), 4); ok = E_[:, 0] != E_[:, 1]; E_, fi = np.sort(E_[ok], 1), fi[ok]; o = np.lexsort((E_[:, 1], E_[:, 0])); E_, fi = E_[o], fi[o]; same = (E_[1:] == E_[:-1]).all(1); c_ = (fn[fi[1:]] * fn[fi[:-1]]).sum(1); bad = same & (c_ < np.cos(np.radians(limit))); m = np.zeros(len(v)); m[E_[1:][bad].ravel()] = 1
        if k == 0: log("sharp creases:", int(bad.sum()))
        if not m.any(): break
        m = np.clip(smooth(m[:, None], f, 7, .8)[:, 0] * 5, 0, 1); v = smooth(v, f, it, .6, m)
    log("   left over:", int(bad.sum())); return v
# the left half is the cleaner one: the right half becomes its mirror image (the sculpted folds differ from side to side)
rs = d["rest"]; kr = kd(rs); pr_ = [kr.find(Vector((-q[0], q[1], q[2]))) for q in rs]; mi, md = np.array([x[1] for x in pr_]), np.array([x[2] for x in pr_]); log("mirror partners: median distance", float(np.median(md)).__round__(5), "worst", float(md.max()).__round__(4)); mv = gv[mi] * [-1, 1, 1] + (rs - rs[mi] * [-1, 1, 1]); kx = sm(.012, -.012, rs[:, 0])[:, None]; gv = gv * (1 - kx) + mv * kx; gv = smooth(gv, gf, 12, .55, np.exp(-(rs[:, 0] / .02) ** 2) * sm(1.60, 1.55, gv[:, 2]))
gv = S.widen(defold(gv, gf)); e_ = sm(.03, .09, np.minimum.reduce([np.abs(gv[:, 2] - .97), 1.0 - 0 * gv[:, 2]])); gv = smooth(gv, gf, 34, .55, .92 * sm(1.60, 1.50, gv[:, 2]) * sm(.36, .26, np.abs(gv[:, 0])) * e_); gv = smooth(gv, gf, 9, .55, .8 * sm(.20, .30, np.abs(gv[:, 0])) * sm(1.19, 1.24, gv[:, 2] + .0)); gv[:, 2] += .026 * np.exp(-np.abs(gv[:, 0]) / .055) * sm(1.845, 1.935, gv[:, 2]) * sm(.16, .0, gv[:, 1]); gv[:, 1] -= .17 * sm(1.59, 1.70, gv[:, 2]) * np.maximum(gv[:, 1] - .02, 0) * (np.abs(gv[:, 0]) < .24); 
def vnormals(v, f): n = np.zeros_like(v); q = v[f]; fn = np.cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 1]); [np.add.at(n, f[:, j], fn) for j in range(4)]; return n / (np.linalg.norm(n, axis=1)[:, None] + 1e-12)
A1, A2 = S.nrm(S.EL - S.SH), S.nrm(S.WR - S.EL); L1, L2 = np.linalg.norm(S.EL - S.SH), np.linalg.norm(S.WR - S.EL); INN = S.nrm((S.SH + S.WR) / 2 - S.EL)
def sleeve(p):
    """for points of the left sleeve: length along the arm from the shoulder (m), angle around it (0 = inside of the elbow), share of being sleeve"""
    t1, t2 = (p - S.SH) @ A1, (p - S.EL) @ A2; up_ = sm(.04, -.04, t2); l_ = np.where(t2 > 0, L1 + t2, np.minimum(t1, L1)); ax = S.nrm(A1[None] * up_[:, None] + A2[None] * (1 - up_)[:, None]); c0 = np.where((t2 > 0)[:, None], S.EL + np.outer(t2, A2), S.SH + np.outer(np.minimum(t1, L1), A1)); r = p - c0; r -= (r * ax).sum(1)[:, None] * ax; e1 = S.nrm(INN - (ax @ INN)[:, None] * ax); e2 = np.cross(ax, e1); return l_, np.arctan2((r * e2).sum(1), (r * e1).sum(1)), sm(.10, .19, t1 + .06) * sm(.19, .25, p[:, 0])
def roll(x): return np.abs(np.sin(x / 2)) ** .72 - .64                                                    # round backs, narrow valleys
def strokes(p, L):
    """soft ridges along short lines: (points, width, height)"""
    o = np.zeros(len(p))
    for Q_, w, h in L:
        Q_ = resample(np.array(Q_, float), 24, False); Q_ = relax(Q_, 4, False); dd = np.linalg.norm(p[:, None] - Q_[None], axis=2); i = dd.argmin(1); x = dd[np.arange(len(p)), i]; tp = np.sin(np.pi * np.clip((i + .5) / 24, 0, 1)) ** .6; o += h * tp * (np.exp(-(x / w) ** 2) - .50 * np.exp(-((x - 1.65 * w) / (.75 * w)) ** 2))
    return o
def resample(P, n, closed=True):
    P = np.concatenate([P, P[:1]]) if closed else P; q = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; t = np.linspace(0, q[-1], n, endpoint=not closed); return np.stack([np.interp(t, q, P[:, i]) for i in range(3)], 1)
def relax(P, it, closed=True):
    for _ in range(it): q = (np.roll(P, 1, 0) + np.roll(P, -1, 0)) / 2; q = q if closed else np.concatenate([P[:1], q[1:-1], P[-1:]]); P = P * .5 + q * .5
    return P
def side_xyz(p, g): return p * [g, 1, 1]
fold = np.zeros(len(gv)); ELB = {}; LOOSE = {}
for g, sd, ph0 in ((1, "L", .0), (-1, "R", 1.9)):
    q = side_xyz(gv, g); l_, phi, k_ = sleeve(q); k_ = k_ * (q[:, 0] > .15); cu = sm(L1 + L2 - .030, L1 + L2 - .065, l_); wob = 1.9 * np.sin(phi + .7 + ph0) + .70 * np.sin(2 * phi - 1.3 + 2 * ph0) + 1.1 * fbm(np.c_[l_ * 7 + ph0, np.cos(phi) * .8, np.sin(phi) * .8], 2); lam = np.interp(l_, [0, .30, .45, .60], [.092, .078, .066, .046]); psi = 2 * np.pi * np.cumsum(np.ones(1))[0] * (l_ / lam) + wob; amp = np.interp(l_, [.05, .13, .28, .36, .44, .53, .57, .60], [0, .0215, .0235, .0210, .0225, .0230, .0110, 0]); mo = (.66 + .34 * np.cos(phi - 1.2 - 3.5 * l_ - ph0)) * (1 + .55 * np.sin(l_ * 31 + ph0 * 2 + .8 * np.sin(phi))); fold += k_ * cu * amp * mo * roll(psi)
    # elbow: folds on the inside that appear as the arm bends; the outside is pulled smooth
    ee = np.exp(-((l_ - L1) / .105) ** 2); ins = .5 + .5 * np.cos(phi); ELB[sd] = k_ * cu * ee * (ins ** .8 * .024 * roll(2 * np.pi * (l_ - L1) / .046 + .35 * np.sin(2 * phi + ph0)) + .011 * np.sin(phi) ** 2 + .006 * ins)
    LOOSE["uparm." + sd] = k_ * np.exp(-((l_ - .20) / .13) ** 2); LOOSE["fore." + sd] = k_ * cu * np.exp(-((l_ - .47) / .105) ** 2)
yf = lambda x, z: 0
FR = [([(.165, -.13, 1.40), (.105, -.16, 1.29), (.050, -.17, 1.215)], .017, .0068), ([(.185, -.11, 1.33), (.135, -.15, 1.22), (.095, -.16, 1.165)], .016, .0062), ([(.150, -.13, 1.475), (.118, -.155, 1.40), (.112, -.165, 1.33)], .015, .0048), ([(.190, -.09, 1.25), (.165, -.13, 1.15), (.150, -.13, 1.07)], .016, .0060)]
BK = [([(.170, .13, 1.44), (.100, .16, 1.34), (.030, .17, 1.27)], .020, .0070), ([(.185, .11, 1.36), (.120, .15, 1.24), (.050, .16, 1.16)], .020, .0070), ([(.180, .09, 1.24), (.130, .14, 1.13), (.090, .15, 1.06)], .019, .0062)]
HD = [([(.150, -.03, 1.620), (.170, .04, 1.700), (.140, .12, 1.800)], .018, .0075), ([(.135, -.01, 1.600), (.140, .09, 1.660), (.095, .16, 1.740)], .018, .0078), ([(.172, -.07, 1.700), (.165, .01, 1.800), (.100, .07, 1.885)], .016, .0058), ([(.110, .06, 1.610), (.090, .14, 1.640), (.030, .17, 1.690)], .017, .0065)]
mir = lambda L, dx, dz, kh: [([(-x * (1 + dx), y, z + dz) for x, y, z in Q_], w, h * kh) for Q_, w, h in L]
big = lambda L, kw, kh: [(Q_, w * kw, h * kh) for Q_, w, h in L]; fold += strokes(gv, big(FR + mir(FR, .06, -.022, .92), 1.25, 1.75) + big(BK + mir(BK, -.05, .018, .95), 1.2, 1.6) + big(HD + mir(HD, .02, .012, 1.0), 1.15, 1.5))
th_ = np.arctan2(gv[:, 1], gv[:, 0]); fold += np.where(np.abs(gv[:, 0]) < .30, 1, 0) * sm(1.075, 1.015, gv[:, 2]) * sm(.984, 1.000, gv[:, 2]) * .0042 * np.sin(th_ * 23 + 2.2 * np.sin(3 * th_) + 1.4 * np.sin(5 * th_ + 1))
nn_ = vnormals(gv, gf); gv = gv + nn_ * fold[:, None]; gv = smooth(gv, gf, 2, .4, sm(1.60, 1.5, gv[:, 2])); gpre = gv.copy(); log("folds sculpted", fold.min().round(4), fold.max().round(4))
# ---- the cut of the hoodie: wide, heavy hood whose edge hangs low over the brows, boxy body, full sleeves that roll over the cuffs
def cut(p):
    x, y, z = p.T; g = np.sign(x); a = np.abs(x); q = p * np.c_[np.where(x < 0, -1, 1), np.ones(len(p)), np.ones(len(p))]
    # body: broader, deeper, hanging over the waistband
    dx = np.interp(z, [.97, .992, 1.045, 1.12, 1.30, 1.45, 1.53, 1.60], [.010, .014, .040, .047, .052, .050, .034, .0]) * sm(.02, .17, a); dy = np.interp(z, [.97, .992, 1.05, 1.14, 1.30, 1.45, 1.55], [.004, .006, .022, .020, .010, .004, 0]) * np.where(y < 0, -1, .8) * sm(.0, .06, np.abs(y)) * sm(.30, .20, a); dz = -.010 * np.exp(-((z - 1.03) / .03) ** 2) * sm(.30, .22, a)
    # sleeves: the same round shape, much fuller
    t1, t2 = (q - S.SH) @ A1, (q - S.EL) @ A2; up_ = sm(.05, -.05, t2); l_ = np.where(t2 > 0, L1 + t2, np.minimum(t1, L1)); ax = S.nrm(A1[None] * up_[:, None] + A2[None] * (1 - up_)[:, None]); c0 = np.where((t2 > 0)[:, None], S.EL + np.outer(t2, A2), S.SH + np.outer(np.minimum(t1, L1), A1)); r = q - c0; r -= (r * ax).sum(1)[:, None] * ax; rl = np.linalg.norm(r, axis=1); sl = sm(-.02, .10, t1) * sm(.17, .24, a); on = sl > .9; bins = np.linspace(.0, L1 + L2 + .03, 26); k = np.digitize(l_, bins); md_ = np.array([np.median(rl[on & (k == i)]) if (on & (k == i)).sum() > 12 else np.nan for i in range(len(bins) + 1)]); cb = np.r_[bins[0], (bins[1:] + bins[:-1]) / 2, bins[-1]]; ok = ~np.isnan(md_); med = np.interp(l_, cb[ok], md_[ok]); E_ = np.percentile(l_[on], 99.0); log('sleeve ends at', round(float(E_), 3), 'wrist at', round(float(L1 + L2), 3))
    want = np.interp(l_, [0, .08, .20, L1, L1 + .08, E_ - .085, E_ - .045, E_ - .018, E_ - .004], [.108, .115, .120, .118, .112, .104, .086, .060, .0485]); f = np.clip(want / np.maximum(med, .02), .55, 1.7); rr_ = r * (f - 1)[:, None]; rr_[:, 0] *= np.where(x < 0, -1, 1)
    o = p + np.c_[g * dx, dy, dz] * (1 - sl)[:, None] + rr_ * sl[:, None]
    # hood
    w = sm(1.50, 1.60, z) * sm(.30, .23, a); fr = sm(.07, -.15, y); kx = w * ((.34 + .17 * np.exp(-((z - 1.605) / .038) ** 2) - .05 * np.exp(-((z - 1.70) / .05) ** 2)) * fr + .30 * (1 - fr)) * (1 - .30 * sm(1.80, 1.96, z)); o[:, 0] += x * kx * (1 - sl); o[:, 2] += w * (-fr * np.maximum(z - 1.69, 0) * .47 + .030 * sm(-.06, .07, y) * sm(1.80, 1.93, z)); o[:, 1] += w * .016 * sm(.02, .12, y); return o
gv = cut(gv); gv = smooth(gv, gf, 3, .5); gv = smooth(gv, gf, 60, .6, .97 * np.exp(-((np.abs(gv[:, 0]) - .275) / .060) ** 2) * sm(1.30, 1.50, gv[:, 2])); nn_ = vnormals(gv, gf); log("cut", gv.min(0).round(3), gv.max(0).round(3))
tz = gpre[:, 2]; LOOSE["torso"] = np.exp(-((tz - 1.16) / .13) ** 2) * sm(.30, .22, np.abs(gpre[:, 0])) * sm(.985, 1.03, tz); LOOSE["hood"] = sm(1.62, 1.72, tz) * sm(-.06, .06, gv[:, 1])
MORPH = {f"elbow.{sd}": nn_ * ELB[sd][:, None] for sd in "LR"}; MORPH.update({f"{k}.{ax}": np.outer(w, np.eye(3)[i]) * .01 for k, w in LOOSE.items() for i, ax in enumerate("xyz")})           # loose parts: value 1 = 1 cm
def morphs(o, p=None, Wm=None):
    """gives a part the same moving folds as the cloth below it"""
    if o.data.shape_keys is None: o.shape_key_add(name="Basis")
    base = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", base); base = base.reshape(-1, 3)
    for k, d_ in MORPH.items():
        e = d_ if p is None else (d_[Wm[0]] * Wm[1][..., None]).sum(1)
        if np.abs(e).max() > 2e-4: kk = o.shape_key_add(name=k); kk.slider_min, kk.slider_max = -10, 10; kk.data.foreach_set("co", (base + e).astype(np.float32).ravel())
def carry(p, k=4):
    """carries values from the cloth to points on it: the k nearest cloth points and their shares"""
    I_, W_ = np.zeros((len(p), k), int), np.zeros((len(p), k), np.float32)
    for i, q_ in enumerate(p): r = gkd.find_n(q_, k); w = np.array([1 / (x[2] + 2e-3) ** 2 for x in r]); I_[i], W_[i] = [x[1] for x in r], w / w.sum()
    return I_, W_
a = np.abs(gpre[:, 0]); gw = inherit(gpre, v0, W0); hood = sm(1.555, 1.640, gpre[:, 2]) * sm(.235, .200, a); low = sm(1.49, 1.60, gpre[:, 2]) * sm(.20, .14, a)
for b in ("neck", "head"): gw[:, IX["chest"]] += gw[:, IX[b]] * (1 - low); gw[:, IX[b]] *= low
gw *= (1 - hood)[:, None]; gw[:, IX["head"]] += hood * .86; gw[:, IX["neck"]] += hood * .14; gw = smooth(gw, gf, 26, .6); gw /= gw.sum(1, keepdims=True)
H = mesh("hoodie", gv, gf, M_H, smooth=True); vec_attr(H, "rest", d["rest"]); so = H.modifiers.new("thickness", "SOLIDIFY"); bind(H, gw); so.thickness = .0055; so.offset = -1; H.modifiers.move(0, 1); su = H.modifiers.new("smooth", "SUBSURF"); su.levels = 0; su.render_levels = 1
BV = BVHTree.FromPolygons([tuple(x) for x in gv], [tuple(x) for x in gf]); gkd = kd(gv)
def gweights(p, k=5): return inherit(p, gv, gw, k)
nv = np.empty(len(gv) * 3); H.data.vertices.foreach_get("normal", nv); nv = nv.reshape(-1, 3)
# borders of the garment: face opening, hem, sleeves
def borders(f):
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 3]], f[:, [3, 0]]]); e = e[e[:, 0] != e[:, 1]]; k = np.sort(e, 1); u, i, c = np.unique(k, axis=0, return_index=True, return_counts=True); nx = {}
    for x, y in e[i[c == 1]]: nx[x] = y
    out = []
    while nx:
        x = next(iter(nx)); l = [x]; y = nx.pop(x)
        while y in nx: l.append(y); y = nx.pop(y)
        out.append(np.array(l))
    return out
LO = borders(gf); ce = [gv[l].mean(0) for l in LO]; log("borders", [(len(l), c.round(2).tolist()) for l, c in zip(LO, ce)]); big = [l for l in LO if len(l) > 20]; rim = max(big, key=lambda l: gv[l].mean(0)[2]); zv = gv[rim][:, 2].min(); gv[:, 2] -= .026 * np.exp(-np.abs(gv[:, 0]) / .034) * np.exp(-((gv[:, 2] - zv) / .070) ** 2) * (gv[:, 1] < 0); H.data.vertices.foreach_set("co", gv.astype(np.float32).ravel()); H.data.update(); morphs(H); BV = BVHTree.FromPolygons([tuple(x) for x in gv], [tuple(x) for x in gf]); gkd = kd(gv); hem = min((l for l in big if abs(gv[l].mean(0)[0]) < .1), key=lambda l: gv[l].mean(0)[2]); slv = {k: max((l for l in big if g * gv[l].mean(0)[0] > .2), key=len) for k, g in (("L", 1), ("R", -1))}
def sweep(P, N, prof, closed=True, mod=None):
    """profile [(along N, along B)] swept along P; N: outward normals; mod(i, j) scales the profile"""
    n, m = len(P), len(prof); T = np.roll(P, -1, 0) - np.roll(P, 1, 0) if closed else np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N = N - (N * T).sum(1)[:, None] * T; N /= np.linalg.norm(N, axis=1)[:, None]; Bn = np.cross(T, N); pr = np.asarray(prof, float); k = np.ones((n, m)) if mod is None else mod
    v = (P[:, None] + (pr[None, :, :1] * k[..., None]) * N[:, None] + (pr[None, :, 1:] * k[..., None]) * Bn[:, None]).reshape(-1, 3); i, j = np.meshgrid(np.arange(n if closed else n - 1), np.arange(m), indexing="ij"); A = i * m + j; B_ = i * m + (j + 1) % m; C = ((i + 1) % n) * m + (j + 1) % m; E = ((i + 1) % n) * m + j; return v, np.stack([A, B_, C, E], -1).reshape(-1, 4)
# ---- rolled hem of the hood: one thick fold whose ends cross at the throat
P = relax(resample(gv[rim], 220), 5); c = P.mean(0); k = np.argmin(P[:, 2]); P = np.roll(P, -k, 0); P = P if P[10, 0] > 0 else np.roll(P[::-1], 1, 0); N = P - (c + [0, .05, 0]); N /= np.linalg.norm(N, axis=1)[:, None]; n = len(P); t = np.arange(n) / n; near = np.minimum(t, 1 - t)
def front(x, z): r = BV.ray_cast(Vector((x, -1, z)), Vector((0, 1, 0))); return r[0].y if r[0] else -.14
Vp = P[0].copy(); q_ = np.linspace(0, 1, 9)[1:]
def tail(g, sink): return np.array([(Vp[0] + g * .036 * u, front(Vp[0] + g * .036 * u, Vp[2] - .006 - .036 * u) - .0085 + sink * u ** 1.4, Vp[2] - .036 * u) for u in q_])
top, und = tail(1, .030), tail(-1, .026); P2 = np.concatenate([und[::-1], P[2:-2], top]); P2[-26:-8, 1] -= np.linspace(0, .011, 18); P2[-8:, 1] -= np.linspace(.011, .002, 8); P2 = relax(P2, 4, False); N2 = P2 - (c + [0, .06, 0]); N2[:10] = N2[:10] * .3 + [0, -.16, -.03]; N2[-10:] = N2[-10:] * .3 + [0, -.16, -.03]; N2 /= np.linalg.norm(N2, axis=1)[:, None]; N2 = relax(N2, 12, False); N2 /= np.linalg.norm(N2, axis=1)[:, None]
[log('rim near', x_, P2[np.abs(P2[:, 2] - z_) < .012][:4].round(3).tolist()) for x_, z_ in ((0, 1.50), (1, 1.52), (2, 1.54), (3, 1.56))]; ang = np.linspace(0, 2 * np.pi, 24, endpoint=False); sz = np.ones(len(P2)); sz[:4] = [.35, .62, .82, .94]; sz[-4:] = [.94, .82, .62, .35]; ca, sa = np.cos(ang), np.sin(ang); rv, rf = sweep(P2, N2, np.c_[.0120 * np.sign(ca) * np.abs(ca) ** .8, .0215 * np.sign(sa) * np.abs(sa) ** .9], False, sz[:, None] * np.ones((1, 24))); ro = mesh("hood hem", rv, rf, M_H, smooth=True); vec_attr(ro, "rest", rv); rw = gweights(rv); bind(ro, rw); q = ro.modifiers.new("smooth", "SUBSURF"); q.levels = 0; q.render_levels = 1
# ---- ribbed cuffs and waistband
def ribbed(name, rings, cen, e1, e2, ribs, depth, rest_scale=1.0):
    """rings: [(centre, r1 array or float, r2, lift)], angular resolution 4 per rib"""
    m = ribs * 4; th = np.arange(m) / m * 2 * np.pi; rb = np.cos(th * ribs); V_ = []
    for (c_, r1, r2, w) in rings: V_.append(c_ + np.outer(np.cos(th) * (r1 + depth * rb * w), e1) + np.outer(np.sin(th) * (r2 + depth * rb * w), e2))
    n_ = len(rings); i, j = np.meshgrid(np.arange(n_ - 1), np.arange(m), indexing="ij"); f = np.stack([i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j], -1).reshape(-1, 4); return np.concatenate(V_), f
for k_, g in (("L", 1), ("R", -1)):
    w_, e_ = S.WR * [g, 1, 1], S.EL * [g, 1, 1]; ax = (w_ - e_) / np.linalg.norm(w_ - e_); rg = gv[slv[k_]]; al0 = ((rg - w_) @ ax).mean(); e1 = np.cross(ax, [0, 1, 0]); e1 /= np.linalg.norm(e1); e2 = np.cross(ax, e1); off = ((rg - w_) - np.outer((rg - w_) @ ax, ax)).mean(0); L = [(x, r * 1.13, q_) for x, r, q_ in [(-.018, .0475, 0), (-.010, .0490, .4), (-.002, .0478, 1), (.012, .0462, 1), (.028, .0452, 1), (.044, .0446, 1), (.058, .0450, 1), (.067, .0452, .9), (.072, .0440, .5), (.0735, .0420, .2), (.072, .0402, 0), (.060, .0395, 0), (.040, .0395, 0)]]
    cv, cf = ribbed("cuff", [(w_ + off * max(0, 1 - i / 7) + ax * (al0 + x), r, r, q_) for i, (x, r, q_) in enumerate(L)], None, e1, e2, 52, .00125); co = mesh("cuff." + k_, cv, cf if g > 0 else cf[:, ::-1], M_RIB, smooth=True); vec_attr(co, "rest", cv); cw = np.zeros((len(cv), len(DB))); al = (cv - w_) @ ax; h_ = sm(.0, .05, al) * .45; cw[:, IX["twist." + k_]] = 1 - h_; cw[:, IX["hand." + k_]] = h_; bind(co, cw)
hv_ = gv[hem]; tv0 = np.load(D + "trousers_drape.npz"); th = np.linspace(0, 2 * np.pi, 560, endpoint=False); cy = hv_[:, 1].mean(); rr = np.interp(th, np.sort(np.arctan2(hv_[:, 1] - cy, hv_[:, 0]) % (2 * np.pi)), np.hypot(hv_[:, 0], hv_[:, 1] - cy)[np.argsort(np.arctan2(hv_[:, 1] - cy, hv_[:, 0]) % (2 * np.pi))], period=2 * np.pi); rr = np.convolve(np.r_[rr[-40:], rr, rr[:40]], np.ones(41) / 41, "same")[40:-40]
tb = BVHTree.FromPolygons([tuple(x) for x in tv0["v"]], [tuple(x) for x in tv0["f"]]); zt = hv_[:, 2].mean(); rt = []
for z_ in (zt - .005, zt - .03, zt - .06):
    q = np.array([(lambda r: np.hypot(r[0].x, r[0].y - cy) if r[0] else .15)(tb.ray_cast(Vector((np.cos(x) * .6, cy + np.sin(x) * .6, z_)), Vector((-np.cos(x), -np.sin(x), 0)))) for x in th]); rt.append(np.convolve(np.r_[q[-40:], q, q[:40]], np.ones(41) / 41, "same")[40:-40] + .006)
ho = np.argsort(np.arctan2(hv_[:, 1] - cy, hv_[:, 0]) % (2 * np.pi)); hz = np.interp(th, (np.arctan2(hv_[:, 1] - cy, hv_[:, 0]) % (2 * np.pi))[ho], hv_[ho, 2], period=2 * np.pi); hz = np.convolve(np.r_[hz[-60:], hz, hz[:60]], np.ones(61) / 61, "same")[60:-60]; hz = np.maximum(hz, zt - .004)
bz = [(.050, -.012, 0), (.030, -.008, 0), (.014, -.002, .2), (.005, .0035, .5), (-.004, .0038, 1), (-.020, .0024, 1), (-.036, .0014, 1), (-.050, .0012, 1), (-.058, .001, .8), (-.0625, -.001, .4), (-.0635, -.004, .1), (-.061, -.0065, 0), (-.045, -.007, 0)]; rows = []
for dz, lift, rb in bz: base = np.maximum(rr * (1 - .03 * np.clip(-dz / .06, 0, 1)), (rt[0] if dz > -.018 else rt[1] if dz > -.045 else rt[2])); r_ = base + lift + .0013 * rb * np.cos(th * 140); rows.append(np.c_[np.cos(th) * r_, cy + np.sin(th) * r_, zt + dz + (hz - zt) * np.clip(1 + dz / .0635, 0, 1)])
i, j = np.meshgrid(np.arange(len(bz) - 1), np.arange(560), indexing="ij"); wf = np.stack([i * 560 + j, (i + 1) * 560 + j, (i + 1) * 560 + (j + 1) % 560, i * 560 + (j + 1) % 560], -1).reshape(-1, 4); wv = np.concatenate(rows); wo = mesh("waistband", wv, wf, M_RIB, smooth=True); vec_attr(wo, "rest", wv); ww = inherit(wv, v0, W0); ww = smooth(ww, wf, 30, .6)
for sd in "LR": ww[:, IX["hips"]] += ww[:, IX["thigh." + sd]] * .92; ww[:, IX["thigh." + sd]] *= .08
bind(wo, ww); log("cuffs, hem")
# ---- kangaroo pocket
ZT, ZB, ZS = 1.172, zt + .004, 1.040; HWT, HWB = .134, .196; nu, nz = 88, 46; U = np.linspace(-1, 1, nu); ZZ = np.linspace(ZB, ZT, nz); px, pz = [], []
hw = np.where(ZZ > ZS, HWB + (HWT - HWB) * ((ZZ - ZS) / (ZT - ZS)) ** .92, HWB); X_ = U[None] * hw[:, None]; Z_ = np.repeat(ZZ[:, None], nu, 1); Y_ = np.array([[(lambda r: r[0].y if r[0] and r[0].y < .02 else np.nan)(BV.ray_cast(Vector((X_[i, j], -1, Z_[i, j])), Vector((0, 1, 0)))) for j in range(nu)] for i in range(nz)]); Y_ = np.array([np.interp(np.arange(nu), np.where(~np.isnan(r))[0], r[~np.isnan(r)]) for r in Y_])
def blur2(a, k):
    for _ in range(k): p = np.pad(a, 1, "edge"); a = (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:] + 2 * a) / 6
    return a
Ys = blur2(Y_, 60); edge = np.minimum.reduce([(1 - np.abs(U))[None] * hw[:, None], Z_ - ZB + .004, ZT - Z_ + 0 * Z_]); puff = .0085 + .010 * sm(0, .05, edge); kq = sm(.002, .030, edge); Yp = (Y_ - .0062) * (1 - kq) + np.minimum(Ys - puff, Y_ - .0045) * kq; Yp = blur2(Yp, 2); Yp = np.minimum(Yp, Y_ - .0052)
pv = np.stack([X_, Yp, Z_], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(nz - 1), np.arange(nu - 1), indexing="ij"); pf = np.stack([i * nu + j, i * nu + j + 1, (i + 1) * nu + j + 1, (i + 1) * nu + j], -1).reshape(-1, 4); po = mesh("pocket", pv, pf, M_H, smooth=True); vec_attr(po, "rest", pv + [0, .05, 0]); pw = gweights(pv, 8); pw = smooth(pw, pf, 20, .5)
po.shape_key_add(name="Basis")
for nm, g in (("bulge.L", 1), ("bulge.R", -1)): k_ = po.shape_key_add(name=nm); x_ = pv[:, 0] * g; f_ = np.exp(-((x_ - .145) / .080) ** 2 - ((pv[:, 2] - 1.068) / .078) ** 2) * sm(-.02, .04, x_); q = pv.copy(); q[:, 1] -= .058 * f_; q[:, 0] += g * .010 * f_; k_.data.foreach_set("co", q.astype(np.float32).ravel())
so = po.modifiers.new("thickness", "SOLIDIFY"); so.thickness = .0050; so.offset = 1; morphs(po, pv, carry(pv)); bind(po, pw); po.modifiers.move(0, 1); q = po.modifiers.new("smooth", "SUBSURF"); q.levels = 0; q.render_levels = 1
# ---- seams and stitches
SV, SF, SN = [], [], [0]
def capsule_row(P, Nn, step, ln, r):
    """a row of stitches lying on the cloth along P"""
    q = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    if q[-1] < step * 2: return
    t = np.arange(step / 2, q[-1], step); C = np.stack([np.interp(t, q, P[:, i]) for i in range(3)], 1); T = np.stack([np.interp(t + step * .3, q, P[:, i]) - np.interp(t - step * .3, q, P[:, i]) for i in range(3)], 1); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; N_ = np.stack([np.interp(t, q, Nn[:, i]) for i in range(3)], 1); N_ -= (N_ * T).sum(1)[:, None] * T; N_ /= np.linalg.norm(N_, axis=1)[:, None] + 1e-9; B_ = np.cross(T, N_)
    cs = [(-ln / 2, .25), (-ln * .28, 1), (ln * .28, 1), (ln / 2, .25)]; an = np.array([0, 60, 120, 180, 270]) * np.pi / 180
    for c_, t_, n_, b_ in zip(C, T, N_, B_):
        v = np.array([c_ + t_ * x + r * k * (np.cos(a) * b_ + np.sin(a) * n_ * .9) for x, k in cs for a in an]); f = [(i * 5 + j, i * 5 + (j + 1) % 5, (i + 1) * 5 + (j + 1) % 5, (i + 1) * 5 + j) for i in range(3) for j in range(5)]; SV.append(v); SF.append(np.array(f) + SN[0]); SN[0] += len(v)
def snap(P, bv=BV, lift=.0008):
    o, n_ = [], []
    for p in P: l, nn, i, di = bv.find_nearest(Vector(p)); nn = nn if (nn.dot(Vector(p) - Vector((0, 0, p[2]))) >= 0) else -nn; o.append(np.array(l) + np.array(nn) * lift); n_.append(np.array(nn))
    return np.array(o), np.array(n_)
RV, RF, RN = [], [], [0]
def ridge(P, N_, r, closed=False, name=""): L_ = np.linalg.norm(np.diff(P, axis=0), axis=1); log("  ridge", name, len(P), "longest step", L_.max().round(4), "at", P[L_.argmax()].round(2).tolist()); an = np.linspace(0, 2 * np.pi, 7, endpoint=False); v, f = sweep(P, N_, np.c_[r * .8 * np.cos(an), r * np.sin(an)], closed); RV.append(v); RF.append(f + RN[0]); RN[0] += len(v)
def cut_line(pt, nrm_, cond):
    """curve where a plane cuts the garment"""
    dist = (gv - pt) @ nrm_; e = edges(gf); m = (dist[e[:, 0]] * dist[e[:, 1]] < 0); e = e[m]; t_ = dist[e[:, 0]] / (dist[e[:, 0]] - dist[e[:, 1]]); Q = gv[e[:, 0]] + (gv[e[:, 1]] - gv[e[:, 0]]) * t_[:, None]; Q = Q[cond(Q)]
    if len(Q) < 8: return None
    c_ = Q.mean(0); ax1 = np.cross(nrm_, [0, 1, .3]); ax1 /= np.linalg.norm(ax1); ax2 = np.cross(nrm_, ax1); an = np.arctan2((Q - c_) @ ax2, (Q - c_) @ ax1); return Q[np.argsort(an)]
for g in (1, -1):                                                     # dropped shoulder seam, running around the sleeve
    sh, el = S.SH * [g, 1, 1], S.EL * [g, 1, 1]; nn = np.array([g * 1.0, 0, .10]); nn /= np.linalg.norm(nn); Q = cut_line(sh + np.array([g * .100, 0, 0]), nn, lambda q: (q[:, 0] * g > .20) & (q[:, 2] > 1.20) & (q[:, 2] < 1.66))
    if Q is not None: Q = relax(resample(Q, 160), 6); Q, N_ = snap(Q, lift=.0002); ridge(Q, N_, .0021, True); [capsule_row(*(lambda A: (np.concatenate([A[0], A[0][:1]]), np.concatenate([A[1], A[1][:1]])))(snap(Q + nn * o_)), .0080, .0062, .00105) for o_ in (-.0075, -.0120)]
Q = cut_line(np.array([0, 0, 0.]), np.array([1., 0, 0]), lambda q: (q[:, 2] > 1.60) & ((q[:, 1] > .0) | (q[:, 2] > 1.84)))   # middle seam of the hood
if Q is not None: Q = Q[np.argsort(np.arctan2(Q[:, 2] - 1.74, -Q[:, 1]) % (2 * np.pi))]; Q = relax(resample(Q, 120, False), 6, False); Q, N_ = snap(Q, lift=.0002); ridge(Q, N_, .0020); [capsule_row(*snap(Q + [o_, 0, 0]), .0080, .0062, .00105) for o_ in (-.007, .007)]
Q = []
for t_ in np.linspace(-np.pi / 2 + .34, 3 * np.pi / 2 - .34, 160):
    c_, s_ = np.cos(t_), np.sin(t_); z_ = 1.600 - .075 * max(0, -s_) ** 1.6 - .012 * max(0, s_) ** 2; r = BV.ray_cast(Vector((c_ * .60, .012 + s_ * .60, z_ + .02)), Vector((-c_, -s_, -.033))); Q.append(np.array(r[0]) if r[0] else Q[-1])
Q = relax(np.array(Q), 8, False); Q, N_ = snap(Q, lift=.0004); ridge(Q, N_, .0028, False, "collar"); capsule_row(*snap(Q - [0, 0, .0095]), .0080, .0062, .00105)
Q = relax(resample(gv[rim], 200), 14); cc_ = Q.mean(0)
for b_ in (.0250, .0290): Qb, Nb = snap(Q + np.c_[np.zeros(200), np.full(200, b_), np.zeros(200)]); z_ok = Qb[:, 2] > 1.60; k0 = np.argmin(z_ok) if not z_ok.all() else 0; Qb, Nb, z_ok = np.roll(Qb, -k0, 0), np.roll(Nb, -k0, 0), np.roll(z_ok, -k0); capsule_row(Qb[z_ok], Nb[z_ok], .0080, .0062, .00105)
PB = BVHTree.FromPolygons([tuple(x) for x in pv], [tuple(x) for x in pf]); zz = np.linspace(ZB + .006, ZT - .006, 40)
for g in (1, -1):
    for o_ in (.0065, .0115): x_ = (np.where(zz > ZS, HWB + (HWT - HWB) * np.clip((zz - ZS) / (ZT - ZS), 0, 1) ** .92, HWB) - o_) * g; q = np.array([(lambda r: np.array(r[0]) if r[0] else np.array([a_, -.16, b_]))(PB.ray_cast(Vector((a_, -1, b_)), Vector((0, 1, 0)))) for a_, b_ in zip(x_, zz)]); capsule_row(q + [0, -.0056, 0], np.tile([0., -1, 0], (40, 1)), .0080, .0062, .00105)
for o_ in (.0055, .0100): x_ = np.linspace(-HWT + .006, HWT - .006, 50); q = np.array([(lambda r: np.array(r[0]) if r[0] else np.array([a_, -.16, ZT - o_]))(PB.ray_cast(Vector((a_, -1, ZT - o_)), Vector((0, 1, 0)))) for a_ in x_]); capsule_row(q + [0, -.0056, 0], np.tile([0., -1, 0], (50, 1)), .0080, .0062, .00105)
sv, sf = np.concatenate(SV), np.concatenate(SF); so_ = mesh("stitches", sv, sf, M_ST, smooth=True); stw = gweights(sv, 4); bind(so_, stw); so_.shape_key_add(name="Basis")
for nm, g in (("bulge.L", 1), ("bulge.R", -1)): k_ = so_.shape_key_add(name=nm); x_ = sv[:, 0] * g; on = (sv[:, 1] < -.10) & (sv[:, 2] < 1.187) & (sv[:, 2] > .97); f_ = np.exp(-((x_ - .145) / .080) ** 2 - ((sv[:, 2] - 1.068) / .078) ** 2) * sm(-.02, .04, x_) * on; q = sv.copy(); q[:, 1] -= .058 * f_; q[:, 0] += g * .010 * f_; k_.data.foreach_set("co", q.astype(np.float32).ravel())
ev, ef = np.concatenate(RV), np.concatenate(RF); eo = mesh("seams", ev, ef, M_H, smooth=True); vec_attr(eo, "rest", ev); morphs(eo, ev, carry(ev)); bind(eo, gweights(ev, 4)); log("pocket, seams:", len(SV), "stitches")
# ---- the N on the chest
G_ = [[(0.00, -.10), (.13, .06), (.43, .97), (.26, 1.0)], [(.26, 1.0), (.44, 1.0), (.74, .03), (.58, 0.0)], [(.58, 0.0), (.73, 0.0), (1.06, 1.14), (.88, .93)]]; nv_, nf_ = [], []; w_n = .054
def chest_y(x, z): r = BV.ray_cast(Vector((x, -1, z)), Vector((0, 1, 0))); return r[0].y if r[0] else -.14
for q_ in G_:
    q_ = np.array(q_); g_ = []; 
    for i in range(13):
        for j in range(4): A_ = q_[0] * (1 - i / 12) + q_[3] * i / 12 if True else 0; B_ = q_[1] * (1 - i / 12) + q_[2] * i / 12; p_ = A_ * (1 - j / 3) + B_ * j / 3; x, z = .096 + p_[0] * w_n, 1.372 + p_[1] * w_n * 1.02; g_.append((x, chest_y(x, z) - .0006 - .0019 * (j in (1, 2)) * (0 < i < 12), z))
    b = len(nv_); nv_ += g_; nf_ += [(b + i * 4 + j, b + i * 4 + j + 1, b + (i + 1) * 4 + j + 1, b + (i + 1) * 4 + j) for i in range(12) for j in range(3)]
nv_ = np.array(nv_); no = mesh("N insignia", nv_, np.array(nf_), M_N, smooth=True); bind(no, gweights(nv_, 5))
# ---- cords with metal tips
for k_, g in (("L", 1), ("R", -1)):
    pts = [S.HEAD[f"string{i+1}.{k_}"] for i in range(S.NS)] + [S.B[f"string{S.NS}.{k_}"][2]]; Pc = relax(resample(np.array(pts), 50, False), 3, False); an = np.linspace(0, 2 * np.pi, 10, endpoint=False); v, f = sweep(Pc, np.tile([0., -1, 0], (50, 1)), np.c_[.0062 * np.cos(an), .0062 * np.sin(an)], False); o = mesh("cord." + k_, v, f, M_CORD, smooth=True); vec_attr(o, "rest", v); W = np.zeros((len(v), S.NS)); t = (pts[0][2] - v[:, 2]) / .042; i = np.clip(t - .5, 0, S.NS - 1); lo = np.floor(i).astype(int); fr = i - lo; W[np.arange(len(v)), lo] = 1 - fr; W[np.arange(len(v)), np.minimum(lo + 1, S.NS - 1)] += fr; bind(o, np.c_[W, np.zeros((len(v), 1))], [f"string{i+1}.{k_}" for i in range(S.NS)] + ["_"])
    e_, d_ = pts[-1], (pts[-1] - pts[-2]) / .042; tp = np.array([e_ + d_ * x for x in (-.019, -.018, .018, .0192, .0196)]); rad = np.array([.0058, .0070, .0070, .0058, .0006]) / .0070; v, f = sweep(tp, np.tile([0., -1, 0], (5, 1)), np.c_[.0070 * np.cos(an), .0070 * np.sin(an)], False, rad[:, None] * np.ones((1, 10))); o = mesh("cord tip." + k_, v, f, M_MET, smooth=True); rigid(o, f"string{S.NS}.{k_}")
    th = np.linspace(0, 2 * np.pi, 20, endpoint=False); ct = pts[0] + np.array([0, .003, .002]); Pg = ct + np.c_[.0078 * np.cos(th), np.zeros(20), .0086 * np.sin(th)]; v, f = sweep(Pg, np.c_[np.cos(th), np.zeros(20), np.sin(th)], np.c_[.0022 * np.cos(an), .0022 * np.sin(an)]); o = mesh("eyelet." + k_, v, f, M_ST, smooth=True); aw = gweights(np.array([pts[0]]), 8); bind(o, np.repeat(aw, len(v), 0)); ANCH = dict(globals().get("ANCH", {}), **{k_: aw[0]})
np.savez(D + "anchors.npz", names=np.array(DB), **ANCH); 
for o_ in (so_,):
    idx = np.arange(0, len(sv), 20); nb_ = carry(np.array([sv[k:k + 20].mean(0) for k in idx])); morphs(o_, sv, tuple(np.repeat(x, 20, 0)[:len(sv)] for x in nb_))
log("insignia, cords")
# ================================================================== trousers, pockets, sneakers
tv, tf = tv0["v"].copy(), tv0["f"]; k_ = sm(.90, .945, tv[:, 2])[:, None]; tv[:, :2] = tv[:, :2] * (1 - k_) + (np.array([0, cy]) + (tv[:, :2] - [0, cy]) * np.array([.90, .86])) * k_; tpre = tv.copy(); gl = np.where(tv[:, 0] < 0, -1, 1); cx_ = np.interp(tv[:, 2], [S.AN[2], S.KN[2], S.HP[2]], [S.AN[0], S.KN[0], S.HP[0]]); cy_ = np.interp(tv[:, 2], [S.AN[2], S.KN[2], S.HP[2]], [S.AN[1], S.KN[1], S.HP[1]]); kf = np.interp(tv[:, 2], [.03, .12, .30, .60, .80, .90], [1.03, 1.10, 1.16, 1.15, 1.08, 1.0]); tv[:, 0] = gl * np.maximum((cx_ + (tv[:, 0] * gl - cx_) * kf), np.minimum(tv[:, 0] * gl, .004)); tv[:, 1] = cy_ + (tv[:, 1] - cy_) * kf; ke = sm(.232, .212, tv[:, 2])[:, None]; rr_ = tv[:, :2] - np.c_[gl * .1835, np.full(len(tv), .060)]; tv[:, :2] -= rr_ * ke * np.clip(1 - .88 / np.maximum(np.hypot(rr_[:, 0] / .0705, rr_[:, 1] / .0805), .3), 0, 1)[:, None]; tw = smooth(inherit(tpre, v0, W0), tf, 24, .6); tw /= tw.sum(1, keepdims=True); to = mesh("cargo trousers", tv, tf, M_TR, smooth=True); vec_attr(to, "rest", tv0["rest"]); tk_ = sm(.86, .94, tv[:, 2]); [tw.__setitem__((slice(None), IX["hips"]), tw[:, IX["hips"]] + tw[:, IX["thigh." + sd]] * tk_) or tw.__setitem__((slice(None), IX["thigh." + sd]), tw[:, IX["thigh." + sd]] * (1 - tk_)) for sd in "LR"]; bind(to, tw); q = to.modifiers.new("smooth", "SUBSURF"); q.levels = 0; q.render_levels = 1; TB = BVHTree.FromPolygons([tuple(x) for x in tv], [tuple(x) for x in tf])
for k_, g in (("L", 1), ("R", -1)):
    for nm, z0, z1, y0, y1, lift in (("cargo pocket.", .585, .765, -.072, .092, .013), ("cargo flap.", .722, .782, -.077, .097, .019)):
        ny, nz_ = 26, 24; yy, zz_ = np.linspace(y0, y1, ny), np.linspace(z0, z1, nz_); q = np.array([[(lambda r: r[0].x if r[0] else g * .2)(TB.ray_cast(Vector((g * 1.0, y, z)), Vector((-g, 0, 0)))) for y in yy] for z in zz_]) * g; q = blur2(q, 20); ed = np.minimum.outer(np.minimum(np.arange(nz_), np.arange(nz_)[::-1]), np.minimum(np.arange(ny), np.arange(ny)[::-1])); q = q + np.where(ed == 0, -.002, lift); v = np.stack([q * g, np.repeat(yy[None], nz_, 0), np.repeat(zz_[:, None], ny, 1)], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(nz_ - 1), np.arange(ny - 1), indexing="ij"); f = np.stack([i * ny + j, i * ny + j + 1, (i + 1) * ny + j + 1, (i + 1) * ny + j], -1).reshape(-1, 4); o = mesh(nm + k_, v, f if g > 0 else f[:, ::-1], M_TR, smooth=True); vec_attr(o, "rest", v); bind(o, smooth(inherit(v, tv, tw, 5), f, 10)); q = o.modifiers.new("bevel", "SUBSURF"); q.levels = 0; q.render_levels = 1
sh = np.load(D + "shoe.npz")
for k_, g in (("L", 1), ("R", -1)):                                     # ribbed ankle cuffs; the trousers roll over them
    L = [(.246, .070, .080, 0), (.238, .0735, .0835, .3), (.230, .0745, .0845, 1), (.215, .0740, .0840, 1), (.200, .0725, .0825, 1), (.186, .0715, .0815, 1), (.172, .0705, .0805, 1), (.160, .0700, .0800, .9), (.153, .0690, .0790, .5), (.150, .0665, .0765, .1), (.152, .0640, .0740, 0), (.170, .0630, .0730, 0)]
    av, af = ribbed("ankle", [(np.array([.1835 * g, .0600, z_]), a_, b_, q_) for z_, a_, b_, q_ in L], None, np.array([1., 0, 0]), np.array([0, 1., 0]), 64, .0012); ao = mesh("ankle cuff." + k_, av, af[:, ::-1], M_TR, smooth=True); vec_attr(ao, "rest", av); aw = np.zeros((len(av), len(DB))); q = sm(.25, .15, av[:, 2]) * .40; aw[:, IX["shin." + k_]] = 1 - q; aw[:, IX["foot." + k_]] = q; bind(ao, aw)
for k_, g in (("L", 1), ("R", -1)):
    v = sh["v"] * [g, 1, 1]; o = mesh("sneaker." + k_, v, sh["t"] if g > 0 else sh["t"][:, ::-1], M_SH, attrs=dict(tint=sh["tint"], sole=sh["sole"]), smooth=True); fw = np.array([.342 * g, -.940, 0]); u = (v - S.AN * [g, 1, 0]) @ fw; W = np.zeros((len(v), 6)); t = sm(.115, .165, u) * sm(.11, .07, v[:, 2]); up_ = sm(.14, .215, v[:, 2]) * .55; W[:, 0] = (1 - t) * (1 - up_); W[:, 1] = t; W[:, 2] = (1 - t) * up_; bind(o, W, ["foot." + k_, "toe." + k_, "shin." + k_, "_", "_", "_"])
log("trousers, sneakers")
# ================================================================== hands (from the base body) and neck
b1 = np.load(D + "body.npz"); bv, bf = big0(b1["v"]), b1["f"]
for k_, g in (("L", 1), ("R", -1)):
    w_, e_ = S.WR * [g, 1, 1], S.EL * [g, 1, 1]; ax = (w_ - e_) / np.linalg.norm(w_ - e_); al = (bv - w_) @ ax; m = (bv[:, 0] * g > .28) & (al > -.085) & (bv[:, 2] < 1.2); ff = bf[m[bf].all(1)]; u, inv = np.unique(ff, return_inverse=True); v = bv[u]; f = inv.reshape(-1, 4); W = inherit(v, v0, W0, 4); W = smooth(W, f, 2, .4); v2 = smooth(v, f, 2, .35)
    o = mesh("hand." + k_, v2, f, M_SK, smooth=True); vec_attr(o, "rest", v2); bind(o, W); q = o.modifiers.new("smooth", "SUBSURF"); q.levels = 0; q.render_levels = 1
nz_ = np.linspace(1.43, 1.575, 12); nr_ = np.interp(nz_, [1.43, 1.50, 1.54, 1.575], [.080, .062, .052, .044]); na = np.linspace(0, 2 * np.pi, 48, endpoint=False); v = np.stack([np.cos(na)[None] * nr_[:, None], .018 - .06 * (nz_[:, None] - 1.5) + np.sin(na)[None] * nr_[:, None] * .95, np.repeat(nz_[:, None], 48, 1)], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(11), np.arange(48), indexing="ij"); nf = np.stack([i * 48 + j, i * 48 + (j + 1) % 48, (i + 1) * 48 + (j + 1) % 48, (i + 1) * 48 + j], -1).reshape(-1, 4); o = mesh("neck", v, nf, M_FACE, smooth=True); bind(o, inherit(v, v0, W0, 4)); log("hands")
# ================================================================== face, eyes, brows
# the face is a smooth black shield that fills the hood and runs to a point at the throat: (height, half width, front)
FP = np.array([[1.515, .006, -.098], [1.545, .036, -.100], [1.580, .076, -.103], [1.620, .112, -.106], [1.660, .137, -.108], [1.700, .149, -.109], [1.735, .152, -.108], [1.770, .146, -.103], [1.800, .128, -.092], [1.825, .096, -.074], [1.843, .040, -.050]])
def face_w(z): return np.interp(z, FP[:, 0], FP[:, 1])
def on_face(x, z, lift=0.0):
    x, z = np.asarray(x, float), np.asarray(z, float); w = np.maximum(face_w(z), .004); u = np.clip(np.abs(x) / w, 0, 1); y = np.interp(z, FP[:, 0], FP[:, 2]) + .085 * (1 - (1 - u ** 2.4) ** .5) + .0035 * np.exp(-((np.abs(x) - .063) / .036) ** 2 - ((z - 1.722) / .024) ** 2); return np.stack([x, y - lift, z], -1)
zf = np.linspace(1.516, 1.842, 70); uf = np.sin(np.linspace(-np.pi / 2, np.pi / 2, 81)); gx = uf[None] * face_w(zf)[:, None]; fv = on_face(gx, np.repeat(zf[:, None], 81, 1)); back = fv.copy(); back[:, :, 1] = np.maximum(fv[:, :, 1], .02); fv = np.concatenate([fv, back[:, [-1]] + [0, .06, 0], back[:, [0]] + [0, .06, 0]], 1); nc = fv.shape[1]; i, j = np.meshgrid(np.arange(69), np.arange(nc), indexing="ij"); ff = np.stack([i * nc + j, i * nc + (j + 1) % nc, (i + 1) * nc + (j + 1) % nc, (i + 1) * nc + j], -1).reshape(-1, 4); o = mesh("face", fv.reshape(-1, 3), ff, M_FACE, smooth=True); rigid(o, "head")
EX, EZ = .0640, 1.722; EW = .0420; ns, nt = 49, 17; sg_ = np.linspace(-1, 1, ns)
def lids(up=1.0, lo=1.0, tilt_u=0.0, tilt_l=0.0, join=0.0):
    """upper and lower lid line over s = -1 (towards the nose) .. 1"""
    bow = np.clip(1 - np.abs(sg_) ** 2.3, 0, 1) ** .85; mid = -.0118 + .0225 * (sg_ + 1) / 2; u = mid + .0188 * up * bow * (1 - .10 * sg_) + tilt_u * bow * (-sg_ * .55 + .25); l = mid - .0122 * lo * bow * (1 + .16 * sg_) + tilt_l * bow; c = mid - .0040 * bow; return u * (1 - join) + (c + .0005 * bow) * join, l * (1 - join) + (c - .0005 * bow) * join
SHAPES = {"Basis": {}, "close": dict(join=1.0), "squint": dict(up=.50, lo=.42), "wide": dict(up=1.38, lo=1.22), "angry": dict(up=.80, tilt_u=-.0120), "sad": dict(up=.80, tilt_u=.0090), "smile": dict(up=.86, lo=-.10)}
def eye_geo(g, sh, kind):
    u, l = lids(**sh); w = EW * sg_; x = (EX + w); t = np.linspace(0, 1, nt)
    if kind == "glow": zz = EZ + l[:, None] + (u - l)[:, None] * t[None]; xx = np.repeat(x[:, None], nt, 1); lift = .0010 + .0016 * np.sin(np.pi * t)[None] * np.clip(1 - np.abs(sg_) ** 2, 0, 1)[:, None]; return on_face(xx * g, zz, lift).reshape(-1, 3)
    pu, pl = np.c_[x, EZ + u], np.c_[x, EZ + l]; out = []
    for nm, p, up_ in (("u", pu, 1), ("l", pl, -1)):
        for a_, (dn, lf) in enumerate(((-.0006, .0006), (-.0002, .0026), (.0014, .0032), (.0034, .0018), (.0060, .0000))): out.append(on_face(p[:, 0] * g, p[:, 1] + up_ * dn, lf * (1 if up_ > 0 else .7)))
    return np.stack(out).reshape(-1, 3)
i, j = np.meshgrid(np.arange(ns - 1), np.arange(nt - 1), indexing="ij"); EF = np.stack([i * nt + j, (i + 1) * nt + j, (i + 1) * nt + j + 1, i * nt + j + 1], -1).reshape(-1, 4); LF = []
for b_ in (0, 5):
    for r_ in range(4):
        for q_ in range(ns - 1): a_ = (b_ + r_) * ns + q_; LF.append((a_, a_ + 1, a_ + ns + 1, a_ + ns) if b_ == 0 else (a_, a_ + ns, a_ + ns + 1, a_ + 1))
LF = np.array(LF)
def eye_mat(side, gaze):
    m = Mat("glowing eye." + side, (0, 0, 0), 0, .5, spec=.0); tc = m.node("TexCoord"); tc.object = gaze; sp = m.node("SeparateXYZ"); m.l(tc.outputs["Object"], sp.inputs[0]); x, z = sp.outputs[0], sp.outputs[2]; r = m.math("SQRT", m.math("ADD", m.math("MULTIPLY", x, x), m.math("MULTIPLY", z, z))); q = m.math("DIVIDE", r, .0168); an = m.math("ARCTAN2", z, x); cb = m.node("CombineXYZ"); m.l(m.math("MULTIPLY", an, 5.0), cb.inputs[0]); m.l(m.math("MULTIPLY", q, .7), cb.inputs[1]); st = m.noise(2.2, 4, .7, vec=cb.outputs[0]); st = m.ramp(st, .34, .66)
    iris = m.mix(st, (.34, .003, .002), (1.0, .062, .010)); iris = m.mix(m.ramp(q, .46, .72, .80, 0), iris, (1.0, .200, .035)); iris = m.mix(m.ramp(q, .82, 1.0), iris, (.11, .001, .001)); iris = m.mix(m.ramp(q, .38, .47, 1, 0), iris, (.006, .0003, .0003)); hx = m.math("SUBTRACT", x, -.0040); hz = m.math("SUBTRACT", z, .0046); hr = m.math("SQRT", m.math("ADD", m.math("MULTIPLY", hx, hx), m.math("MULTIPLY", hz, hz))); iris = m.mix(m.ramp(hr, .0016, .0026, 1, 0), iris, (1.0, .62, .50))
    at = m.attr("st").outputs["Vector"]; s2 = m.node("SeparateXYZ"); m.l(at, s2.inputs[0]); ed = m.math("ABSOLUTE", s2.outputs[0]); tv_ = m.math("ABSOLUTE", m.math("SUBTRACT", s2.outputs[1], .5)); bd = m.math("MAXIMUM", m.math("MULTIPLY", ed, .98), m.math("MULTIPLY", tv_, 1.9)); scl = m.mix(m.ramp(bd, .30, .95), (1.0, .33, .27), (.60, .004, .005)); scl = m.mix(m.ramp(q, 1.0, 1.42, .9, 0), scl, (.85, .035, .028)); c = m.mix(m.ramp(q, .97, 1.03, 1, 0), scl, iris); m.set("Emission Color", c); v_ = m.node("Value"); v_.name = v_.label = "glow"; v_.outputs[0].default_value = 1.35; m.set("Emission Strength", v_.outputs[0]); m.m.cycles.emission_sampling = "NONE"; return m.m
ml = Mat("lids", (.0016, .0016, .002), 0, .42, spec=.4); ml.set("Emission Color", (.55, .004, .006, 1)); ml.set("Emission Strength", ml.attr("edge").outputs["Fac"]); ml.m.cycles.emission_sampling = "NONE"; M_LID = ml.m; mb = Mat("brow", (.42, .006, .008), 0, .5, (.95, .010, .012), .34); mb.m.cycles.emission_sampling = "NONE"; ng = 29; sb = np.linspace(-1, 1, ng)
def brow_geo(g, lift=0.0, inner=0.0, outer=0.0, arch=1.0):
    x = EX + .0010 + .0405 * sb; base = EZ + .0325 + .0075 * sb + lift + .0080 * arch * (1 - (sb - .25) ** 2) + inner * np.clip(-sb, 0, 1) ** 1.1 + outer * np.clip(sb, 0, 1) ** 1.1 - .0040 * np.clip(sb, 0, 1) ** 2; tk = .0038 * np.clip(np.sin(np.pi * ((sb + 1) / 2) ** .80), 0, 1) ** .75 * (1 - .30 * np.clip(sb, 0, 1)) + .0006; out = []
    for a_ in np.linspace(0, 2 * np.pi, 8, endpoint=False): out.append(on_face(x * g, base + tk * np.sin(a_), .0014 + .0024 * np.cos(a_) * (tk / .0046)))
    return np.stack(out, 1).reshape(-1, 3)
i, j = np.meshgrid(np.arange(ng - 1), np.arange(8), indexing="ij"); BF = np.stack([i * 8 + j, (i + 1) * 8 + j, (i + 1) * 8 + (j + 1) % 8, i * 8 + (j + 1) % 8], -1).reshape(-1, 4); BROW = {"Basis": {}, "raise": dict(lift=.0135, arch=2.0), "lower": dict(lift=-.0115, arch=.25), "angry": dict(inner=-.0145, outer=.0040, arch=.5), "sad": dict(inner=.0135, outer=-.0070, arch=.7)}
st = np.stack([np.repeat(sg_[:, None], nt, 1), np.repeat(np.linspace(0, 1, nt)[None], ns, 0), np.zeros((ns, nt))], -1).reshape(-1, 3)
for k_, g in (("L", 1), ("R", -1)):
    gz = bpy.data.objects.new("gaze." + k_, None); gz.empty_display_size = .01; s.collection.objects.link(gz); put_in(gz, "NEXUS_rig"); gz.parent = rig; gz.parent_type = "BONE"; gz.parent_bone = "head"; bpy.context.view_layer.update(); gz.matrix_world = Matrix.Translation(Vector((EX * g, -.1, EZ + .0016)))
    o = mesh("eye." + k_, eye_geo(g, {}, "glow"), EF if g < 0 else EF[:, ::-1], eye_mat(k_, gz), smooth=True); vec_attr(o, "st", st); li = mesh("lids." + k_, eye_geo(g, {}, "lid"), LF if g > 0 else LF[:, ::-1], M_LID, attrs=dict(edge=np.repeat([1, .8, 0, 0, 0, 1, .5, 0, 0, 0], ns)), smooth=True); br = mesh("brow." + k_, brow_geo(g), BF if g > 0 else BF[:, ::-1], mb.m, smooth=True)
    for nm, q in SHAPES.items():
        for ob, kind in ((o, "glow"), (li, "lid")): kk = ob.shape_key_add(name=nm); kk.data.foreach_set("co", eye_geo(g, q, kind).astype(np.float32).ravel()); kk.slider_min = -1; kk.slider_max = 2
    for nm, q in BROW.items(): kk = br.shape_key_add(name=nm); kk.data.foreach_set("co", brow_geo(g, **q).astype(np.float32).ravel()); kk.slider_min = -1; kk.slider_max = 2
    for ob in (o, li, br): rigid(ob, "head")
log("face"); tot = sum(len(o.data.polygons) for o in col["NEXUS"].objects if o.type == "MESH")
for o in col["NEXUS"].objects:
    q = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", q); q = q.reshape(-1, 3); e = np.empty(len(o.data.edges) * 2, int); o.data.edges.foreach_get("vertices", e); e = e.reshape(-1, 2); L_ = np.linalg.norm(q[e[:, 0]] - q[e[:, 1]], axis=1)
    if L_.max() > .05 or not np.isfinite(L_).all(): log("LONG EDGE", o.name, L_.max().round(3), "at", q[e[L_.argmax()]].round(2).tolist(), "count", int((L_ > .05).sum()))
log("polygons", tot, "objects", len(col["NEXUS"].objects))
for o in bpy.data.objects:
    if o.type == "MESH" and o.data.shape_keys:
        for k in o.data.shape_keys.key_blocks: k.value = 0.0
# clean names of unused groups, save
for o in col["NEXUS"].objects:
    for g in [g for g in o.vertex_groups if g.name == "_"]: o.vertex_groups.remove(g)
# skin data for the fast preview: every part with its four strongest bones, colour and face shapes
COL = {"hoodie fleece": (.62, .05, .07), "ribbed knit": (.52, .04, .06), "red thread": (.5, .03, .05), "cord": (.7, .06, .08), "dark metal": (.6, .6, .65), "matte black hands": (.07, .07, .08), "deep black face": (.0, .0, .0), "black cotton": (.085, .088, .10), "sneaker": (.10, .10, .115), "black satin thread": (.02, .02, .02), "lids": (.05, 0, 0), "brow": (1.6, .12, .10), "glowing eye.L": (2.0, .7, .55), "glowing eye.R": (2.0, .7, .55)}
Vx, Fx, Cx, Ix, Wx, Px, NM, SK, n0, NI = [], [], [], [], [], [], [], {}, 0, {n: i for i, n in enumerate(S.NAMES)}
for k, o in enumerate(col["NEXUS"].objects):
    if o.name == "stitches": continue
    me = o.data; v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3); me.calc_loop_triangles(); f = np.empty(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", f); gi = {g.index: NI[g.name] for g in o.vertex_groups if g.name in NI}; ii = np.zeros((len(v), 8), int); ww = np.zeros((len(v), 8))
    for q in me.vertices:
        g = sorted(((x.weight, gi[x.group]) for x in q.groups if x.group in gi), reverse=True)[:8]
        for j, (w, b) in enumerate(g): ii[q.index, j], ww[q.index, j] = b, w
    ww /= np.maximum(ww.sum(1, keepdims=True), 1e-9)
    if me.shape_keys:
        for kb in me.shape_keys.key_blocks:
            if kb.name != "Basis": q = np.empty(len(v) * 3); kb.data.foreach_get("co", q); SK[f"{o.name}|{kb.name}"] = (q.reshape(-1, 3) - v).astype(np.float32)
    Vx.append(v); Fx.append(f.reshape(-1, 3) + n0); Cx.append(np.tile(COL.get(me.materials[0].name, (.5, .5, .5)), (len(v), 1))); Ix.append(ii); Wx.append(ww); Px.append(np.full(len(v), len(NM))); NM.append(o.name); n0 += len(v)
np.savez_compressed(R + "/character/models/skin.npz", v=np.concatenate(Vx).astype(np.float32), f=np.concatenate(Fx).astype(np.int32), c=np.concatenate(Cx).astype(np.float32), i=np.concatenate(Ix).astype(np.int16), w=np.concatenate(Wx).astype(np.float32), part=np.concatenate(Px).astype(np.int16), names=np.array(NM), **{"SK|" + k: q for k, q in SK.items()}); log("skin data", n0)
bpy.data.orphans_purge(do_recursive=True); os.makedirs(R + "/character/models", exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=R + "/character/models/NEXUS_CHARACTER.blend", compress=True); log("saved", os.path.getsize(R + "/character/models/NEXUS_CHARACTER.blend") // 1024, "KB")
