"""Recorded human movement for NEXUS. The recordings come from the Open Motion Project (ACCAD, The Ohio State University, CC BY 3.0); this file reads them (BVH) and
carries them over to NEXUS' skeleton: hips, chest, head, wrists, hands and feet keep their paths in space, arms and legs are solved for his own proportions,
hands stay outside his thick hoodie and a standing foot never slides.
usage: mocap.py list | build            -> v2/motion/clips.npz (only the parts that the film needs)
Coordinates like everywhere in this project: metres, z up, he looks towards -y, his left hand is at +x."""
import sys, os, glob, re, numpy as np
H_ = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(os.path.join(H_, "..", "..")); sys.path.insert(0, R + "/engine")
import skel as S
from scipy.ndimage import gaussian_filter1d as gf
RAW = os.environ.get("MOCAP_RAW", R + "/v2/motion/raw"); V = S.V; nrm = S.nrm
M = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)                                           # their axes (y up, facing z) -> ours
def _rot(ax, a):
    c, s = np.cos(a), np.sin(a); o = np.zeros(a.shape + (3, 3)); i, j, k = dict(X=(0, 1, 2), Y=(1, 2, 0), Z=(2, 0, 1))[ax]; o[..., i, i] = 1; o[..., j, j] = o[..., k, k] = c; o[..., j, k] = -s; o[..., k, j] = s; return o
def read(path):
    """-> dict name: (world rotation (n,3,3), place (n,3)) in our axes, metres; frames per second"""
    L = [q.strip() for q in open(path, errors="replace").read().splitlines() if q.strip()]; J, st, cur, i, end = [], [], None, 0, False
    while not L[i].startswith("MOTION"):
        w = L[i].split()
        if w[0] in ("ROOT", "JOINT"): cur = dict(n=w[1], p=st[-1] if st else None, ch=[], off=None); J.append(cur); k = len(J) - 1; end = False
        elif w[0] == "End": cur = dict(n=J[st[-1]]["n"] + "End", p=st[-1], ch=[], off=None); J.append(cur); k = len(J) - 1
        elif w[0] == "{": st.append(k)
        elif w[0] == "}": st.pop()
        elif w[0] == "OFFSET": J[st[-1]]["off"] = np.array(w[1:4], float)
        elif w[0] == "CHANNELS": J[st[-1]]["ch"] = w[2:]
        i += 1
    n = int(re.search(r"(\d+)", L[i + 1]).group(1)); dt = float(L[i + 2].split()[-1]); A = np.array([q.split() for q in L[i + 3:i + 3 + n]], float); k = 0; W = {}
    for j in J:
        r = np.broadcast_to(np.eye(3), (len(A), 3, 3)); t = np.broadcast_to(j["off"], (len(A), 3)).copy()
        for c in j["ch"]:
            if c.endswith("position"): t[:, "XYZ".index(c[0])] = A[:, k]
            else: r = r @ _rot(c[0], np.radians(A[:, k]))
            k += 1
        if j["p"] is None: w = (r, t)
        else: pr, pt = W[J[j["p"]]["n"]]; w = (pr @ r, pt + (pr @ t[..., None])[..., 0])
        W[j["n"]] = w
    return {q: (M @ r @ M.T, (t @ M.T) / 100) for q, (r, t) in W.items()}, 1 / dt
def yaw_of(W): l = W["LeftUpLeg"][1] - W["RightUpLeg"][1]; return np.unwrap(np.arctan2(l[:, 1], l[:, 0]))
def Z(a): return S.rot(V(0, 0, 1), np.degrees(a))
def find(name): g = glob.glob(f"{RAW}/**/{name}.bvh", recursive=True); assert g, name; return g[0]
CAL = {}
REF = dict(Female1=("Female1_A01_Stand", 45), Male1=("Male1_A1_Stand", 90), Male2=("Male2_A1_Stand", 60))
def calib(who):
    """the quiet standing pose of the same person: what 'upright, arms down' looks like in the recording"""
    if who in CAL: return CAL[who]
    f, k = REF[who]; W, fps = read(find(f)); a = yaw_of(W)[k]; Y = Z(a); c = dict(yaw=a, rot={}, floor=min(W["LeftToeBase"][1][:, 2].min(), W["RightToeBase"][1][:, 2].min()))
    for j in ("Hips", "Spine1", "Head", "LeftHand", "RightHand", "LeftFoot", "RightFoot"): c["rot"][j] = np.linalg.inv(W[j][0][k]) @ Y if j not in ("LeftHand", "RightHand") else W[j][0][k].T
    for s, n in (("L", "Left"), ("R", "Right")):
        g = 1 if s == "L" else -1; X = lambda q: W[n + q][1][k]; c["leg." + s] = np.linalg.norm(X("UpLeg") - X("Leg")) + np.linalg.norm(X("Leg") - X("Foot")); c["arm." + s] = np.linalg.norm(X("Arm") - X("ForeArm")) + np.linalg.norm(X("ForeArm") - X("Hand")); c["ank." + s] = X("Foot")[2]
        fd = nrm(X("HandEnd") - X("Hand")); pa = Y @ V(-g, .25, 0); pa = nrm(pa - (pa @ fd) * fd); c["hand." + s] = (W[n + "Hand"][0][k].T @ fd, W[n + "Hand"][0][k].T @ pa)
    c["hip"] = (W["LeftUpLeg"][1][k][2] + W["RightUpLeg"][1][k][2]) / 2; CAL[who] = c; return c
LEG = np.linalg.norm(S.HP - S.KN) + np.linalg.norm(S.KN - S.AN); ARM = np.linalg.norm(S.SH - S.EL) + np.linalg.norm(S.EL - S.WR)
def ypr_of(D):
    """D = Rz(yaw) Rx(pitch) Ry(roll), degrees"""
    p = np.arcsin(np.clip(D[:, 2, 1], -1, 1)); y = np.arctan2(-D[:, 0, 1], D[:, 1, 1]); r = np.arctan2(-D[:, 2, 0], D[:, 2, 2]); return np.degrees(np.c_[y, p, r])
def clear(h, el=.060, rx=.262, ry=.196, cy=.012):
    """pushes a wrist (chest space) out of the thick hoodie"""
    h = h.copy(); q = (h[:, :2] - [0, cy]) / [rx + el, ry + el]; r = np.linalg.norm(q, axis=1); z = np.clip((h[:, 2] - .84) / .06, 0, 1) * np.clip((1.50 - h[:, 2]) / .10, 0, 1); k = np.where(r < 1.08, 1 + .5 * np.maximum(1.0 - r, 0) ** 1.0 * 0 + 0, 1.0); t = np.maximum(r, 1.0 + .02 * np.exp(-np.maximum(r - 1, 0) * 20)); f = (t / np.maximum(r, 1e-3) - 1) * z + 1; h[:, :2] = [0, cy] + (h[:, :2] - [0, cy]) * f[:, None]; return h
def plant(X, toe, fps, hz=.045, vz=.20):
    """keeps a standing foot exactly in its place: finds the quiet phases and holds the mean place there"""
    n = len(X); sp = np.linalg.norm(np.gradient(gf(X[:, :2], fps * .03, axis=0), axis=0), axis=1) * fps; low = gf(toe, fps * .02) < hz; on = low & (sp < vz); o = X.copy(); w = np.zeros(n); tgt = X.copy(); i = 0; seg = []
    while i < n:
        if not on[i]: i += 1; continue
        j = i
        while j < n and on[j]: j += 1
        if j - i >= fps * .10: seg.append((i, j))
        i = j
    for i, j in seg: tgt[i:j, :2] = np.median(X[i:j, :2], 0); w[i:j] = 1
    e = max(1, int(fps * .07)); w2 = w.copy()                                                    # short soft entry and exit, outside the quiet phase
    for i, j in seg:
        for k in range(1, e + 1):
            q = 1 - k / (e + 1); q = q * q * (3 - 2 * q)
            if i - k >= 0 and w[i - k] == 0 and q > w2[i - k]: w2[i - k] = q; tgt[i - k, :2] = tgt[i, :2]
            if j - 1 + k < n and w[j - 1 + k] == 0 and q > w2[j - 1 + k]: w2[j - 1 + k] = q; tgt[j - 1 + k, :2] = tgt[j - 1, :2]
    o[:, :2] = X[:, :2] * (1 - w2[:, None]) + tgt[:, :2] * w2[:, None]; return o, w2, seg
def rest_ratio(who, nm, leg):
    f, k = REF[who]; W, fps = read(find(f)); return float(np.linalg.norm(W[nm + "UpLeg"][1][k] - W[nm + "Foot"][1][k]) / leg)
def ground(A, yp, w, s, fps):
    """puts the sole exactly on the floor while the foot stands, flat, and never below the floor in between"""
    g = V(1 if s == "L" else -1, 1, 1); ba, he = (S.BALL - S.AN) * g, V(-.024, .068, -S.AN[2]) * g; yp = yp.copy(); fl = gf(np.where(np.abs(yp[:, 1]) < 14, w, 0), fps * .035); yp[:, 1] *= 1 - np.clip(fl * 1.15, 0, 1); D = S.rot(V(0, 0, 1), yp[:, 0]) @ S.rot(V(1, 0, 0), yp[:, 1]); low = np.minimum(A[:, 2] + S.ap(D, ba)[:, 2] - S.BALL[2], A[:, 2] + S.ap(D, he)[:, 2]); k = w > .97; t = np.arange(len(A))
    c = np.interp(t, t[k], -low[k]) if k.any() else -low * 0; c = np.where(k, c, gf(c, fps * .03, mode="nearest")); c = np.maximum(c, -low); o = A.copy(); o[:, 2] += c; return o, yp
def carry(name, smooth=.02):
    """one recording -> the movement channels of engine/skel.solve, 30 per second, starting at the origin and looking to the viewer"""
    who = name.split("_")[0]; c = calib(who); W, fps = read(find(name)); n = len(W["Hips"][0]); a = yaw_of(W); rb = lambda j: (lambda D: D)(W[j][0] @ c["rot"][j]); k = LEG / ((c["leg.L"] + c["leg.R"]) / 2); fl = c["floor"]
    X = lambda j: (W[j][1] - V(0, 0, 0)) * k; mid = (W["LeftUpLeg"][1] + W["RightUpLeg"][1]) / 2; g0 = mid[0, :2].copy(); a0 = gf(a, fps * .45)[0]; Y0 = Z(-a0)[:2, :2]
    place = lambda p: np.c_[((p[:, :2] - g0) * k) @ Y0.T, p[:, 2] * k]; hip = place(mid); hip[:, 2] += (S.HP[2] - S.AN[2]) - (c["hip"] - (c["ank.L"] + c["ank.R"]) / 2) * k + S.AN[2] - (c["ank.L"] + c["ank.R"]) / 2 * k
    P = dict(fps=fps, yaw=np.degrees(a - a0)); U = lambda D: Z(-a0) @ D; P["D.hips"], P["D.chest"], P["D.head"] = U(rb("Hips")), U(rb("Spine1")), U(rb("Head")); P["hip"] = hip
    for s, nm in (("L", "Left"), ("R", "Right")):
        g = 1 if s == "L" else -1; m = V(g, 1, 1); sh, wr, el = W[nm + "Arm"][1], W[nm + "Hand"][1], W[nm + "ForeArm"][1]; q = ARM / c["arm." + s]; Dc = np.swapaxes(rb("Spine1"), 1, 2); P["hand." + s] = clear(S.ap(Dc, wr - sh) * q * [1, 1, 1] + S.SH * m); ax = nrm(wr - sh); pe = (el - sh) - ((el - sh) * ax).sum(1)[:, None] * ax; bent = np.linalg.norm(pe, axis=1); pe = S.ap(Dc, pe / (bent[:, None] + 1e-9)); wb = np.clip((bent - .02) / .05, 0, 1)[:, None]; P["elbow." + s] = nrm(pe * wb + nrm(V(.45 * g, 1, .0)) * (1 - wb) + V(.18 * g, .05, 0))
        fd, pa = c["hand." + s]; P["hdir." + s] = S.ap(Dc, W[nm + "Hand"][0] @ fd); P["hpalm." + s] = S.ap(Dc, W[nm + "Hand"][0] @ pa); cl = W[nm + "Shoulder"][1]; v = S.ap(Dc, sh - cl); P["clavraw." + s] = v / np.linalg.norm(v, axis=1)[:, None]
        an = place(W[nm + "Foot"][1]); an[:, 2] += S.AN[2] - c["ank." + s] * k; to = W[nm + "ToeBase"][1][:, 2] - fl; fo, w, seg = plant(an, to, fps); D = U(rb(nm + "Foot")); y = ypr_of(D); P["foot." + s] = fo; P["footr." + s] = y[:, :2]; P["lock." + s] = w
        P["foot." + s], P["footr." + s] = ground(P["foot." + s], P["footr." + s], w, s, fps)
        kn = place(W[nm + "Leg"][1]); hj = place(W[nm + "UpLeg"][1]); ax = nrm(an - hj); pk = (kn - hj) - ((kn - hj) * ax).sum(1)[:, None] * ax; P["knee." + s] = nrm(pk + V(0, 0, 0) + 1e-9)
    # the hips get the height at which the standing leg is bent exactly as much as the recorded one
    num, den = np.zeros(n), np.zeros(n) + 1e-4
    for s, nm in (("L", "Left"), ("R", "Right")):
        r = np.linalg.norm(W[nm + "UpLeg"][1] - W[nm + "Foot"][1], axis=1) / c["leg." + s]; r = np.minimum(r / CAL[who].setdefault("rest." + s, rest_ratio(who, nm, c["leg." + s])), 1.0) * .996; hj = place(W[nm + "UpLeg"][1]); hj[:, 2] += hip[:, 2] - place(mid)[:, 2]; d = P["foot." + s] - hj; h2 = (d[:, :2] ** 2).sum(1); need = P["foot." + s][:, 2] + np.sqrt(np.maximum((r * LEG) ** 2 - h2, .25)); w = P["lock." + s] + .02; num += w * (need - hj[:, 2]); den += w
    hip[:, 2] += gf(num / den, fps * .05, mode="nearest"); P["hip"] = hip
    f0 = CAL[who]
    for s in "LR":
        v = P.pop("clavraw." + s); g = 1 if s == "L" else -1; r = np.median(v, 0); up = np.degrees(np.arcsin(np.clip(v[:, 2], -1, 1)) - np.arcsin(np.clip(r[2], -1, 1))); fw = np.degrees(np.arctan2(-v[:, 1], g * v[:, 0]) - np.arctan2(-r[1], g * r[0])); P["clav." + s] = np.c_[up, fw] * .9
    if fps > 31:                                                                                # 120 per second -> 30 per second
        q = int(round(fps / 30)); sg = q * .42
        for key in list(P):
            if key == "fps": continue
            P[key] = gf(P[key], sg, axis=0)[::q]
        P["fps"] = 30.0
    for key in P:
        if key.startswith(("hand.", "clav.", "hdir", "hpalm")) and smooth: P[key] = gf(P[key], smooth * 30, axis=0)
    for key in P:
        if key.startswith("D."): P[key] = S.q2m(S.m2q(P[key]))
    return P
CLIPS = {}
def clip(name):
    """a carried-over clip from the small file of the film, or from the recordings"""
    if not CLIPS and os.path.exists(R + "/v2/motion/clips.npz"):
        z = np.load(R + "/v2/motion/clips.npz")
        for k in z.files: a, b = k.split("|"); CLIPS.setdefault(a, {})[b] = z[k].astype(float)
    if name not in CLIPS: CLIPS[name] = carry(name)
    if "calm" not in CLIPS[name]: calm(CLIPS[name])
    return CLIPS[name]
def calm(C):
    """a wrist that flutters faster than about three times a second looks like trembling on him: the quick part of the turning is taken out where it is more than a few degrees, the gesture itself stays"""
    for s in "LR":
        H = S.hand_D(nrm(C["hdir." + s]), nrm(C["hpalm." + s]), s); n = len(H)
        for k, lo, hi in ((3.6, 2.0, 7.0), (2.2, 2.0, 6.0)):
            U, _, Vt = np.linalg.svd(gf(H.reshape(n, 9), k, axis=0, mode="nearest").reshape(n, 3, 3)); R = U @ Vt; r = np.degrees(np.arccos(np.clip((np.einsum("nij,nij->n", H, R) - 1) / 2, -1, 1))); w = np.clip((gf(r, 3.0, mode="nearest") * 1.5 - lo) / (hi - lo), 0, 1); H = S.slerp(H, R, gf(w, 2.0, mode="nearest"))
        g = S.V(1, 1, 1) if s == "L" else S.V(-1, 1, 1); C["hdir." + s] = S.ap(H, S.HDIR * g); C["hpalm." + s] = S.ap(H, -S.DORSAL * g)
    C["calm"] = np.ones(len(C["hip"]))
def sample(name, t):
    """the movement at the clip times t (seconds), smooth between the recorded pictures"""
    C = clip(name); n = len(C["hip"]); x = np.clip(np.asarray(t, float) * float(C["fps"]), 0, n - 1.001); i = x.astype(int); u = x - i; o = {}
    for k, v in C.items():
        if k in ("fps", "calm"): continue
        if v.ndim == 3: o[k] = S.slerp(v[i], v[i + 1], u)
        else:
            a, b, c, d = v[np.maximum(i - 1, 0)], v[i], v[i + 1], v[np.minimum(i + 2, n - 1)]; w = u.reshape((-1,) + (1,) * (v.ndim - 1)); o[k] = b + .5 * w * (c - a + w * (2 * a - 5 * b + 4 * c - d + w * (3 * (b - c) + d - a)))
            if k.split(".")[0] in ("hdir", "hpalm", "elbow", "knee"): o[k] = nrm(o[k])
    return o
def to_P(o, at=(0, 0, 0), yaw=0.0, hold_yaw=None):
    """recorded movement -> description for skel.solve; at, yaw: where it starts and which way it looks"""
    n = len(o["hip"]); Y = S.rot(V(0, 0, 1), np.full(n, float(yaw))); at = np.array(at, float); ry = gf(o["yaw"], 12, mode="nearest") if hold_yaw is None else np.full(n, hold_yaw); P = {}; gp = np.c_[gf(o["hip"][:, :2], 12, axis=0, mode="nearest"), np.zeros(n)]; w = lambda p: at + S.ap(Y, p); P["root"] = w(gp); P["root_yaw"] = yaw + ry; Ri = S.rot(V(0, 0, 1), -P["root_yaw"]); ho = V(0, 0, S.HP[2]) - S.HEAD["hips"]
    for a, b in (("D.hips", "hips_r"), ("D.chest", "chest_r"), ("D.head", "head_r")): P[b] = ypr_of(Ri @ Y @ o[a])
    hj = w(o["hip"]); P["hips"] = S.ap(Ri, hj - P["root"] - S.ap(Y @ o["D.hips"], np.broadcast_to(V(0, S.HP[1], S.HP[2]) - S.HEAD["hips"], (n, 3)))) - S.HEAD["hips"]
    for s in "LR":
        for k in ("hand", "hdir", "hpalm", "elbow", "clav"): P[f"{k}.{s}"] = o[f"{k}.{s}"].copy()
        P["foot." + s] = w(o["foot." + s]); P["foot_r." + s] = np.c_[yaw + o["footr." + s][:, 0] - P["root_yaw"], o["footr." + s][:, 1]]; P["toe." + s] = np.clip(o["footr." + s][:, 1] - 4, 0, 34) * np.clip((.19 - o["foot." + s][:, 2]) / .08, 0, 1); P["kneedir." + s] = S.ap(Y, o["knee." + s]); P["fing." + s] = dict(relaxed=np.ones(n)); P["lockfoot." + s] = o["lock." + s]
    P["foot_world"] = True; P["breath"] = np.zeros(n); return P
if __name__ == "__main__":
    if sys.argv[1] == "list":
        for p in sorted(glob.glob(RAW + "/**/*.bvh", recursive=True)): print(os.path.basename(p)[:-4])
    elif sys.argv[1] == "build":
        T = open(H_ + "/acts2.py").read(); N = sorted({q for q in re.findall(r'"((?:Female1|Male1|Male2)_\w+)"', T)}); o = {}
        for q in N:
            for k, v in carry(q).items(): o[f"{q}|{k}"] = np.asarray(v, np.float32)
        np.savez_compressed(R + "/v2/motion/clips.npz", **o); print(len(N), "clips:", " ".join(N), round(os.path.getsize(R + "/v2/motion/clips.npz") / 1e6, 1), "MB")
