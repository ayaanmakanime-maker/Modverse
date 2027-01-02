"""Version 2 of the skeleton solver: same bones and same character as engine/skel.py (imported, not copied), with
knees that follow the recorded leg, shoulders that rise with a lifted arm, toes that stay on the floor and wrists that never bend further than a real one."""
import sys, os; sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "engine")))
import numpy as np
from scipy.ndimage import gaussian_filter1d as gf
from skel import *
import skel as _S
# a true fingertip pinch for small things, and a light hold; measured on his own hand so that thumb and first finger stay 1 cm apart
REST["tips"] = dict(index=(40, 42, 20), middle=(24, 28, 15), ring=(27, 31, 16), pinky=(28, 31, 16), thumb=(27, 18, 10), spread=.0)
REST["three"] = dict(index=(-14, -22, -10), middle=(-12, -22, -12), ring=(-12, -22, -12), pinky=(64, 86, 44), thumb=(30, 34, 34), spread=.55)                       # three fingers up, thumb and little finger folded
TIPS, TIPL = V(.0321, -.0973, -.1310), V(-.994, .014, .104)                                       # left hand at rest: from the wrist to the place between the fingertips; line from first finger to thumb
TIPO = nrm(TIPS - TIPL * (TIPS @ TIPL)); POINT = V(.1625, -.1248, -.1035)                          # direction in which a held thing sticks out; tip of the pointing finger
def limit(H, A, side, flex=72, dev=32):
    """keeps the angle between forearm axis A and hand H inside the human range (fingers direction only); returns a corrected rotation"""
    m = V(1, 1, 1) if side == "L" else V(-1, 1, 1); f = ap(H, HDIR * m); c = np.clip((f * A).sum(-1), -1, 1); an = np.degrees(np.arccos(c)); ex = np.maximum(an - flex, 0); ax = np.cross(f, A); l = np.linalg.norm(ax, axis=-1, keepdims=True); ax = np.where(l > 1e-6, ax / np.maximum(l, 1e-6), V(0, 0, 1)); return rot(ax, ex) @ H
SOFT, SOFTA = (.970, .018), (.930, .035); ARMLEN = float(np.linalg.norm(HEAD["fore.L"] - HEAD["uparm.L"]) + np.linalg.norm(HEAD["hand.L"] - HEAD["fore.L"]))
def soft(H, A, L, a=SOFT[0], b=SOFT[1]):
    """a leg never snaps straight: close to its full length it only approaches it, so the knee keeps a soft bend. H hip, A wanted ankle, L length of the stretched leg"""
    d = A - H; r = np.linalg.norm(d, axis=1) / L; q = np.where(r > a, a + b * (1 - np.exp(-np.maximum(r - a, 0) / b)), r); return H + d * (q / np.maximum(r, 1e-6))[:, None]
def hipdrop(P):
    """lowers the hips by what a standing leg would need to stay softly bent with its foot exactly on the floor (upper envelope, smoothed); returns the drop in metres per picture"""
    from scipy.ndimage import gaussian_filter1d as gf, maximum_filter1d as mf
    n = len(P["root"]); Rt = rot(V(0, 0, 1), P["root_yaw"]); a = P["hips_r"]; hp = Rt @ ypr(a[:, 0], a[:, 1], a[:, 2]); X0 = P["root"] + ap(Rt, HEAD["hips"] + P["hips"]); dz = np.zeros(n)
    for s in "LR":
        th, fb = "thigh." + s, "foot." + s; H = X0 + ap(hp, HEAD[th] - HEAD["hips"]); A = P["root"] + ap(Rt, P["foot." + s]) if not P.get("foot_world") else P["foot." + s]; L = np.linalg.norm(HEAD["shin." + s] - HEAD[th]) + np.linalg.norm(HEAD[fb] - HEAD["shin." + s]); d = A - H; h2 = (d[:, :2] ** 2).sum(1); flat = np.clip((.112 - A[:, 2]) / .012, 0, 1); lim = SOFT[0] * L; dz = np.maximum(dz, flat * np.maximum(-d[:, 2] - np.sqrt(np.maximum(lim * lim - h2, .04)), 0))
    return gf(mf(dz, 5, mode="nearest"), 2.4, mode="nearest")
def solve(P):
    """like skel.solve; new channels: kneedir.L/.R (n,3) world direction of the knee, clavauto (strength of the automatic shoulder)"""
    n = len(P["root"]); D, X = {}, {}; Rt = rot(V(0, 0, 1), P["root_yaw"]); D["root"], X["root"] = Rt, P["root"]; br = P.get("breath", np.zeros(n))
    def child(b, Db): p = PAR[b]; X[b] = X[p] + ap(D[p], HEAD[b] - HEAD[p]); D[b] = Db
    def e(k): a = P[k]; return Rt @ ypr(a[:, 0], a[:, 1], a[:, 2])
    hp = e("hips_r"); cr = P["chest_r"].copy(); cr[:, 1] = cr[:, 1] - 1.25 * br; ch = Rt @ ypr(cr[:, 0], cr[:, 1], cr[:, 2]); hd = e("head_r"); D["hips"] = hp; X["hips"] = P["root"] + ap(Rt, HEAD["hips"] + P["hips"])
    child("spine1", slerp(hp, ch, .27)); child("spine2", slerp(hp, ch, .64)); child("chest", ch); child("neck", slerp(ch, hd, .45)); child("head", hd)
    for s, sg in (("L", 1.0), ("R", -1.0)):
        c = P["clav." + s]; w = P.get("world." + s); T = X["chest"] + ap(ch, P["hand." + s] - HEAD["chest"]); Hd = ch @ hand_D(P["hdir." + s], P["hpalm." + s], s); pole = ap(ch, P["elbow." + s])
        if w is not None:
            k = np.asarray(w)[:, None]; T = T * (1 - k) + P["hand_w." + s] * k; Hd = slerp(Hd, hand_D(P["hdir_w." + s], P["hpalm_w." + s], s), np.asarray(w))
            if "elbow_w." + s in P: pole = nrm(pole * (1 - k) + P["elbow_w." + s] * k)
        # a lifted or far-reaching arm takes the shoulder with it
        r0 = np.swapaxes(ch, 1, 2); rel = ap(r0, T - X["chest"]) - (HEAD["uparm." + s] - HEAD["chest"]); L = np.linalg.norm(rel, axis=1); el = rel[:, 2] / np.maximum(L, .2); far = np.clip((L - .46) / .10, 0, 1); q = P.get("clavauto", 1.0); up = c[:, 0] + 1.5 * br + q * (13 * np.clip(el + .15, 0, 1.1) ** 1.3 + 2.5 * far * np.clip(el + .5, 0, 1)); fw = c[:, 1] + q * 9 * far * np.clip(-rel[:, 1] / np.maximum(L, .2), -.3, 1)
        child("clav." + s, ch @ rot(V(0, 1, 0), -sg * up) @ rot(V(0, 0, 1), -sg * fw)); ua = "uparm." + s; A0 = X["clav." + s] + ap(D["clav." + s], HEAD[ua] - HEAD["clav." + s])
        T = soft(A0, T, ARMLEN, *SOFTA)
        if n > 5: ar = nrm(T - A0); pole = gf(pole - (pole * ar).sum(1)[:, None] * ar, 2.6, axis=0, mode="nearest"); pole = nrm(pole + 1e-9)                     # the elbow never jumps to the other side
        Du, Df, E, W = limb(A0, T, HEAD[ua], HEAD["fore." + s], HEAD["hand." + s], pole); Hd = limit(Hd, nrm(W - E), s); D[ua], X[ua] = Du, A0; D["fore." + s], X["fore." + s] = Df, E; ax = nrm(HEAD["hand." + s] - HEAD["fore." + s]); rel = np.swapaxes(Df, 1, 2) @ Hd; tw = twist_about(rel, ax); tw = np.unwrap(np.radians(tw)) if n > 1 else np.radians(tw); tw = np.degrees(tw)
        D["fore." + s] = Df @ rot(ax, tw * .22); X["twist." + s] = X["fore." + s] + ap(Df, HEAD["twist." + s] - HEAD["fore." + s]); D["twist." + s] = Df @ rot(ax, tw * .72); X["hand." + s] = W; D["hand." + s] = Hd
        an, sp = finger_angles(P["fing." + s]); ex = P.get("curl." + s)                            # curl: extra bend per finger (n, 5) in degrees: index middle ring pinky thumb
        for j, f in enumerate(FING):
            for i in range(3):
                b = f"{f}{i+1}." + s; x_, y_, z_ = R0[b].T; Q = rot(x_, -(an[f][i] + (ex[:, j] * (1.0, 1.1, .7)[i] if ex is not None else 0)))
                if i == 0: Q = rot(z_, sg * sp * SPREAD[f]) @ Q
                child(b, D[PAR[b]] @ Q)
        fb = "foot." + s; th = "thigh." + s; H_ = X["hips"] + ap(hp, HEAD[th] - HEAD["hips"]); fr = P["foot_r." + s]; Fd = Rt @ rot(V(0, 0, 1), fr[:, 0]) @ rot(V(1, 0, 0), fr[:, 1]); A = P["root"] + ap(Rt, P["foot." + s]) if not P.get("foot_world") else P["foot." + s]
        kp = P["kneedir." + s] if "kneedir." + s in P else ap(Rt @ rot(V(0, 0, 1), fr[:, 0] * .6 + P.get("knee." + s, np.zeros(n))), V(.12 * sg, -1, .10))
        A = soft(H_, A, np.linalg.norm(HEAD["shin." + s] - HEAD[th]) + np.linalg.norm(HEAD[fb] - HEAD["shin." + s]))
        Dt, Ds, K, A = limb(H_, A, HEAD[th], HEAD["shin." + s], HEAD[fb], kp); D[th], X[th] = Dt, H_; D["shin." + s], X["shin." + s] = Ds, K; D[fb], X[fb] = Fd, A; child("toe." + s, Fd @ rot(V(1, 0, 0), -P.get("toe." + s, np.zeros(n))))
        for i in range(NS): b = f"string{i+1}." + s; child(b, P["str." + s][:, i] if "str." + s in P else D[PAR[b]]); X[b] = P["anchor." + s] if i == 0 and "anchor." + s in P else X[b]
    return D, X
