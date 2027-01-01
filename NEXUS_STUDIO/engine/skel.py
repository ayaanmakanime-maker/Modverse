"""NEXUS' skeleton and its movement maths in plain numpy (no Blender needed), worked out for all frames at once.
World: metres, z up. In the rest pose NEXUS looks towards -y, its left hand is at +x. Every bone's own y axis runs from head to tail, its z axis is 'z0'.
A pose is stored as world rotations D (rest -> now) per bone; local() turns them into the quaternions that Blender's pose bones expect."""
import numpy as np
def V(*a): return np.array(a, float)
def nrm(a): return a / (np.linalg.norm(a, axis=-1, keepdims=True) + 1e-12)
# ------------------------------------------------------------------ joints (measured on the mesh; left side, the right side is mirrored)
SH, EL, WR, HP, KN, AN, BALL, TOE = V(.186, .012, 1.535), V(.324, .004, 1.216), V(.415, -.066, .994), V(.100, -.004, .965), V(.143, .006, .545), V(.190, .056, .098), V(.236, -.072, .032), V(.262, -.142, .030)
FING = dict(index=[V(.4574, -.1427, .9055), V(.4664, -.1680, .8720), V(.4666, -.1793, .8485), V(.4612, -.1895, .8342)], middle=[V(.4703, -.1224, .8918), V(.4792, -.1440, .8510), V(.4801, -.1540, .8237), V(.4739, -.1548, .8083)],
            ring=[V(.4691, -.0987, .8861), V(.4795, -.1105, .8450), V(.4760, -.1190, .8185), V(.4728, -.1179, .8008)], pinky=[V(.4600, -.0750, .8778), V(.4694, -.0695, .8435), V(.4711, -.0698, .8248), V(.4699, -.0669, .8098)],
            thumb=[V(.4110, -.1180, .9600), V(.4085, -.1557, .9351), V(.4109, -.1791, .9133), V(.4071, -.1940, .8998)])
# the rest pose of the rig and of the clothes has the arms raised by another 27 degrees (sleeves and torso stay apart)
RAISE = np.radians(27.0); ARM0 = nrm(EL - SH)
def raise_arms(p):
    """the base body's own pose -> rest pose; works for points on both sides"""
    p = np.array(p, float); g = np.where(p[..., 0] < 0, -1.0, 1.0); q = p.copy(); q[..., 0] *= g; r = q - SH; t = r @ ARM0; out = r @ V(-ARM0[2], 0, ARM0[0]); f = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1)); w = f(-.05, .07, t) * f(-.078, -.056, out) * f(.10, .14, q[..., 0]); a = -RAISE * w; c, s_ = np.cos(a), np.sin(a)
    o = np.stack([r[..., 0] * c + r[..., 2] * s_, r[..., 1], -r[..., 0] * s_ + r[..., 2] * c], -1) + SH; o[..., 0] *= g; return o
EL, WR = raise_arms(EL), raise_arms(WR); FING = {k: [raise_arms(j) for j in v] for k, v in FING.items()}
HAND = 1.10                                                          # hands a little larger than life, so gestures read on a phone
def big_hands(p):
    """scales everything beyond the wrist; works for points on both sides"""
    p = np.array(p, float); g = np.where(p[..., 0] < 0, -1.0, 1.0); q = p.copy(); q[..., 0] *= g; ax = nrm(WR - EL); al = (q - WR) @ ax; u = np.clip((al + .012) / .050, 0, 1); k = 1 + (HAND - 1) * u * u * (3 - 2 * u); o = WR + (q - WR) * k[..., None]; o = np.where((np.linalg.norm(q - WR, axis=-1) < .32)[..., None], o, q); o[..., 0] *= g; return o
FING = {k: [big_hands(j) for j in v] for k, v in FING.items()}
WIDE = .034                                                         # broader shoulders: everything from the collar bones outwards moves out
def widen(p):
    p = np.array(p, float); f = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (b - a), 0, 1)); a = np.abs(p[..., 0]); w = f(.09, .20, a) * np.maximum(f(1.20, 1.36, p[..., 2]), f(.33, .41, a) * f(.98, 1.0, p[..., 2] + .35 * (a - .33))); p[..., 0] = p[..., 0] + np.sign(p[..., 0]) * WIDE * w; return p
SH, EL, WR = widen(SH), widen(EL), widen(WR); FING = {k: [widen(j) for j in v] for k, v in FING.items()}
KNUCKLES = FING["pinky"][0] - FING["index"][0]; HDIR = nrm(FING["middle"][0] - WR); DORSAL = nrm(np.cross(HDIR, KNUCKLES)); STR_TOP, NS = V(.053, -.163, 1.545), 6
B = {}                                                              # name: (parent, head, tail, z0, deform)
def bone(n, p, h, t, z, d=True): B[n] = (p, np.array(h, float), np.array(t, float), np.array(z, float), d)
F_ = V(0, -1, 0)
bone("root", None, V(0, 0, 0), V(0, .25, 0), V(0, 0, 1), False); bone("hips", "root", V(0, 0, .965), V(0, .005, 1.060), F_); bone("spine1", "hips", V(0, .005, 1.060), V(0, .012, 1.190), F_); bone("spine2", "spine1", V(0, .012, 1.190), V(0, .010, 1.330), F_); bone("chest", "spine2", V(0, .010, 1.330), V(0, .018, 1.530), F_)
bone("neck", "chest", V(0, .018, 1.545), V(0, -.002, 1.655), F_); bone("head", "neck", V(0, -.002, 1.655), V(0, -.002, 1.900), F_)
for s, m in (("L", V(1, 1, 1)), ("R", V(-1, 1, 1))):
    bone("clav." + s, "chest", V(.025, -.018, 1.512) * m, SH * m + V(0, 0, .008), V(0, 0, 1)); bone("uparm." + s, "clav." + s, SH * m, EL * m, V(0, -1, 0)); bone("fore." + s, "uparm." + s, EL * m, (EL + WR) / 2 * m, V(0, -1, 0)); bone("twist." + s, "fore." + s, (EL + WR) / 2 * m, WR * m, V(0, -1, 0)); bone("hand." + s, "twist." + s, WR * m, FING["middle"][0] * m, DORSAL * m)
    for f, j in FING.items():
        zf = DORSAL if f != "thumb" else nrm(DORSAL * .35 + V(.10, -.75, .55) * .9)
        for i in range(3): bone(f"{f}{i+1}." + s, "hand." + s if i == 0 else f"{f}{i}." + s, j[i] * m, j[i + 1] * m, zf * m)
    bone("thigh." + s, "hips", HP * m, KN * m, V(0, -1, 0)); bone("shin." + s, "thigh." + s, KN * m, AN * m, V(0, -1, 0)); bone("foot." + s, "shin." + s, AN * m, BALL * m, V(0, 0, 1)); bone("toe." + s, "foot." + s, BALL * m, TOE * m, V(0, 0, 1))
    for i in range(NS): bone(f"string{i+1}." + s, "chest" if i == 0 else f"string{i}." + s, STR_TOP * m - V(0, 0, .042 * i) + V(0, -.004 * min(i, 2), 0), STR_TOP * m - V(0, 0, .042 * (i + 1)) + V(0, -.004 * min(i + 1, 2), 0), F_, True)
NAMES = list(B)
def frame_of(h, t, z): y = nrm(t - h); z = nrm(z - (z @ y) * y); return np.stack([np.cross(y, z), y, z], 1)
R0 = {n: frame_of(h, t, z) for n, (p, h, t, z, d) in B.items()}; HEAD = {n: b[1] for n, b in B.items()}; PAR = {n: b[0] for n, b in B.items()}
# ------------------------------------------------------------------ rotations (arrays of shape (frames, 3, 3))
def rot(ax, deg):
    a = np.radians(np.asarray(deg, float)); ax = nrm(np.asarray(ax, float)); c, s = np.cos(a)[..., None, None], np.sin(a)[..., None, None]; x, y, z = ax[..., 0], ax[..., 1], ax[..., 2]; o = np.zeros_like(x); K = np.stack([np.stack([o, -z, y], -1), np.stack([z, o, -x], -1), np.stack([-y, x, o], -1)], -2); return np.eye(3) + s * K + (1 - c) * (K @ K)
def ypr(yaw, pitch, roll): return rot(V(0, 0, 1), yaw) @ rot(V(1, 0, 0), pitch) @ rot(V(0, 1, 0), roll)   # yaw: to its left; pitch: forwards; roll: towards its left shoulder
def m2q(R):
    m = R.reshape(-1, 3, 3); t = np.trace(m, axis1=1, axis2=2); q = np.empty((len(m), 4)); c = np.stack([t, m[:, 0, 0], m[:, 1, 1], m[:, 2, 2]], 1).argmax(1)
    for k in range(4):
        i = np.where(c == k)[0]
        if not len(i): continue
        a = m[i]
        if k == 0: s = 2 * np.sqrt(1 + t[i]); q[i] = np.stack([s / 4, (a[:, 2, 1] - a[:, 1, 2]) / s, (a[:, 0, 2] - a[:, 2, 0]) / s, (a[:, 1, 0] - a[:, 0, 1]) / s], 1)
        else: x, y, z = [(0, 1, 2), (1, 2, 0), (2, 0, 1)][k - 1]; s = 2 * np.sqrt(np.maximum(1e-12, 1 + a[:, x, x] - a[:, y, y] - a[:, z, z])); r = np.empty((len(i), 4)); r[:, 0] = (a[:, z, y] - a[:, y, z]) / s; r[:, 1 + x] = s / 4; r[:, 1 + y] = (a[:, y, x] + a[:, x, y]) / s; r[:, 1 + z] = (a[:, z, x] + a[:, x, z]) / s; q[i] = r
    for i in range(1, len(q)):
        if q[i] @ q[i - 1] < 0: q[i] = -q[i]
    return q.reshape(R.shape[:-2] + (4,))
def q2m(q): w, x, y, z = np.moveaxis(nrm(q), -1, 0); return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], -1), np.stack([2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], -1), np.stack([2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1)], -2)
def slerp(A, B_, t):
    a, b = m2q(A), m2q(B_); t = np.asarray(t, float)[..., None] if np.ndim(t) else t; d = (a * b).sum(-1, keepdims=True); b = np.where(d < 0, -b, b); d = np.clip(np.abs(d), 0, 1); th = np.arccos(d); s = np.sin(th); k = s < 1e-5; return q2m(np.where(k, a * (1 - t) + b * t, (np.sin((1 - t) * th) * a + np.sin(t * th) * b) / np.where(k, 1, s)))
def ap(R, v): return (R @ np.asarray(v, float)[..., None])[..., 0]
def frames3(y, n): y = nrm(y); n = nrm(n - (n * y).sum(-1, keepdims=True) * y); return np.stack([y, n, np.cross(y, n)], -1)
# ------------------------------------------------------------------ two-bone limb
def limb(S, W, p0, p1, p2, pole):
    """S start, W wanted end, p0 p1 p2 the rest joints, pole: where the elbow or knee should point. Returns D upper, D lower, middle joint, reached end"""
    l1, l2 = np.linalg.norm(p1 - p0), np.linalg.norm(p2 - p1); a = W - S; L = np.linalg.norm(a, axis=-1, keepdims=True); mx = (l1 + l2) * .9985; L2 = np.clip(L, abs(l1 - l2) * 1.05 + .02, mx); a = a / np.maximum(L, 1e-6); W = S + a * L2
    d = (l1 * l1 - l2 * l2 + L2 * L2) / (2 * L2); h = np.sqrt(np.maximum(l1 * l1 - d * d, 1e-10)); p = nrm(np.broadcast_to(pole, a.shape) - (pole * a).sum(-1, keepdims=True) * a); E = S + a * d + p * h; n = np.cross(E - S, W - E); n = np.where(np.linalg.norm(n, axis=-1, keepdims=True) < 1e-7, np.cross(p, a) * -1, n)
    n0 = np.cross(p1 - p0, p2 - p1); return frames3(E - S, n) @ frames3(p1 - p0, n0).T, frames3(W - E, n) @ frames3(p2 - p1, n0).T, E, W
def twist_about(D, ax):
    """splits D = T(twist about ax) * swing; returns the twist angle in degrees"""
    q = m2q(D); w, v = q[..., 0], (q[..., 1:] * ax).sum(-1); a = np.degrees(2 * np.arctan2(v, w)); return (a + 180) % 360 - 180
def hand_D(fingers, palm, side):
    """world rotation of a hand from where the fingers point and where the palm faces"""
    m = V(1, 1, 1) if side == "L" else V(-1, 1, 1); f0, p0 = HDIR * m, -DORSAL * m; return frames3(np.asarray(fingers, float), np.asarray(palm, float)) @ frames3(f0, p0).T
# ------------------------------------------------------------------ from a description to all bones
REST = {"fist": dict(index=(62, 88, 48), middle=(66, 92, 50), ring=(68, 92, 50), pinky=(66, 88, 46), thumb=(18, 30, 38), spread=-.6), "open": dict(index=(-16, -22, -10), middle=(-14, -22, -12), ring=(-16, -24, -12), pinky=(-20, -22, -10), thumb=(-14, -10, -12), spread=1.0),
        "relaxed": dict(index=(2, 4, 2), middle=(8, 9, 5), ring=(12, 13, 7), pinky=(14, 14, 8), thumb=(2, 4, 4), spread=0.0), "point": dict(index=(-14, -22, -10), middle=(58, 84, 46), ring=(64, 88, 48), pinky=(62, 84, 44), thumb=(22, 26, 30), spread=-.4),
        "grip": dict(index=(34, 52, 28), middle=(38, 56, 30), ring=(42, 58, 30), pinky=(44, 56, 28), thumb=(24, 18, 22), spread=-.3), "pinch": dict(index=(36, 34, 16), middle=(18, 24, 12), ring=(10, 16, 10), pinky=(4, 12, 8), thumb=(30, 14, 16), spread=.3), "flat": dict(index=(-14, -24, -12), middle=(-12, -24, -14), ring=(-12, -26, -14), pinky=(-14, -24, -12), thumb=(-4, -6, -8), spread=-.5),
        "pocket": dict(index=(20, 22, 10), middle=(22, 24, 12), ring=(24, 26, 12), pinky=(26, 26, 12), thumb=(-10, -6, -4), spread=-.3), "claw": dict(index=(4, 34, 22), middle=(6, 36, 24), ring=(6, 38, 24), pinky=(2, 36, 22), thumb=(6, 16, 18), spread=.9), "tuck": dict(index=(-6, -12, -6), middle=(-4, -12, -6), ring=(-2, -10, -6), pinky=(0, -8, -4), thumb=(-6, 0, 0), spread=-.5)}
SPREAD = dict(index=-9, middle=-2, ring=5, pinky=12, thumb=-16)
def finger_angles(mix):
    """mix: {pose: weight array}; weights are normalised"""
    tot = sum(np.maximum(w, 0) for w in mix.values()) + 1e-9; out = {}
    for f in FING: out[f] = [sum(np.maximum(w, 0) * REST[k][f][i] for k, w in mix.items()) / tot for i in range(3)]
    return out, sum(np.maximum(w, 0) * REST[k]["spread"] for k, w in mix.items()) / tot
def solve(P):
    """P: root (n,3), root_yaw; hips (n,3) offset, hips_r (n,3: yaw pitch roll); chest_r; head_r (relative to the root); clav.L/.R (n,2: up, forwards in degrees); hand.L/.R (n,3) in chest space, hdir/hpalm.L/.R, elbow.L/.R pole; world.L/.R (n,) share of a fixed place in the world;
    foot.L/.R (n,3) ankle places, foot_r (n,2: yaw, pitch), toe; fing.L/.R mix dicts; breath (n,). Returns D, head positions, hips location"""
    n = len(P["root"]); I = np.broadcast_to(np.eye(3), (n, 3, 3)); D, X = {}, {}; Rt = rot(V(0, 0, 1), P["root_yaw"]); D["root"], X["root"] = Rt, P["root"]; br = P.get("breath", np.zeros(n))
    def child(b, Db): p = PAR[b]; X[b] = X[p] + ap(D[p], HEAD[b] - HEAD[p]); D[b] = Db
    def e(k): a = P[k]; return Rt @ ypr(a[:, 0], a[:, 1], a[:, 2])
    hp = e("hips_r"); cr = P["chest_r"].copy(); cr[:, 1] = cr[:, 1] - 1.1 * br; P = dict(P, chest_r=cr); ch = e("chest_r"); hd = e("head_r"); D["hips"] = hp; X["hips"] = P["root"] + ap(Rt, HEAD["hips"] + P["hips"])
    child("spine1", slerp(hp, ch, .30)); child("spine2", slerp(hp, ch, .66)); child("chest", ch); child("neck", slerp(ch, hd, .42)); child("head", hd)
    for s, sg in (("L", 1.0), ("R", -1.0)):
        m = V(sg, 1, 1); c = P["clav." + s]; up = c[:, 0] + 1.3 * br; child("clav." + s, ch @ rot(V(0, 1, 0), -sg * up) @ rot(V(0, 0, 1), -sg * c[:, 1])); ua = "uparm." + s; S = X["clav." + s] + ap(D["clav." + s], HEAD[ua] - HEAD["clav." + s])
        w = P.get("world." + s); T = X["chest"] + ap(ch, P["hand." + s] - HEAD["chest"]); Hd = ch @ hand_D(P["hdir." + s], P["hpalm." + s], s); pole = ap(ch, P["elbow." + s])
        if w is not None: k = np.asarray(w)[:, None]; T = T * (1 - k) + P["hand_w." + s] * k; Hd = slerp(Hd, hand_D(P["hdir_w." + s], P["hpalm_w." + s], s), np.asarray(w))
        Du, Df, E, W = limb(S, T, HEAD[ua], HEAD["fore." + s], HEAD["hand." + s], pole); D[ua], X[ua] = Du, S; D["fore." + s], X["fore." + s] = Df, E; ax = nrm(HEAD["hand." + s] - HEAD["fore." + s]); rel = np.swapaxes(Df, 1, 2) @ Hd; tw = twist_about(rel, ax); tw = np.unwrap(np.radians(tw)) if n > 1 else np.radians(tw); tw = np.degrees(tw)
        D["fore." + s] = Df @ rot(ax, tw * .22); X["twist." + s] = X["fore." + s] + ap(Df, HEAD["twist." + s] - HEAD["fore." + s]); D["twist." + s] = Df @ rot(ax, tw * .72); X["hand." + s] = W; D["hand." + s] = Hd
        an, sp = finger_angles(P["fing." + s]);
        for f in FING:
            for i in range(3):
                b = f"{f}{i+1}." + s; x_, y_, z_ = R0[b].T; Q = rot(x_, -an[f][i])
                if i == 0: Q = rot(z_, sg * sp * SPREAD[f] * (1 if f != "thumb" else 1)) @ Q
                child(b, D[PAR[b]] @ Q)
        fb = "foot." + s; th = "thigh." + s; H_ = X["hips"] + ap(hp, HEAD[th] - HEAD["hips"]); fr = P["foot_r." + s]; Fd = Rt @ rot(V(0, 0, 1), fr[:, 0]) @ rot(V(1, 0, 0), fr[:, 1]); A = P["root"] + ap(Rt, P["foot." + s]) if not P.get("foot_world") else P["foot." + s]; kp = ap(Rt @ rot(V(0, 0, 1), fr[:, 0] * .6 + P.get("knee." + s, np.zeros(n))), V(.12 * sg, -1, .10))
        Dt, Ds, K, A = limb(H_, A, HEAD[th], HEAD["shin." + s], HEAD[fb], kp); D[th], X[th] = Dt, H_; D["shin." + s], X["shin." + s] = Ds, K; D[fb], X[fb] = Fd, A; child("toe." + s, Fd @ rot(V(1, 0, 0), -P.get("toe." + s, np.zeros(n))))
        for i in range(NS): b = f"string{i+1}." + s; child(b, P["str." + s][:, i] if "str." + s in P else D[PAR[b]]); X[b] = P["anchor." + s] if i == 0 and "anchor." + s in P else X[b]
    return D, X
def local(D, X):
    """quaternions for Blender (rest space of each bone) and the location channel of the hips and the root"""
    Q = {}
    for b in NAMES:
        p = PAR[b]
        if p is None: Q[b] = m2q(R0[b].T @ D[b] @ R0[b]); continue
        Wp = D[p] @ R0[p]; Wb = D[b] @ R0[b]; base = Wp @ (R0[p].T @ R0[b]); Q[b] = m2q(np.swapaxes(base, 1, 2) @ Wb)
    for sd in "LR": b = "string1." + sd; M = np.swapaxes(D["chest"] @ R0[b], 1, 2); Q["loc|" + b] = ap(M, X[b] - X["chest"] - ap(D["chest"], HEAD[b] - HEAD["chest"]))
    r = ap(R0["root"].T, X["root"]); base = X["root"] + ap(D["root"], HEAD["hips"]); M = np.swapaxes(D["root"] @ R0["hips"], 1, 2); return Q, r, ap(M, X["hips"] - base)
