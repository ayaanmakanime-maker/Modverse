"""NEXUS' acting. A performance is a list of intentions ("look there", "open the left hand", "raise a brow") at points in time. Every body part follows them as a
damped spring with its own speed, so movement overlaps, overshoots and settles like a living body; breathing, weight, blinks, small eye jumps and swinging cords are added on top."""
import numpy as np, numba as nb
import skel as S
from cam import nrm, ss, s5, drift, flow
V = S.V; FPS = 30
@nb.njit(cache=True)
def so2(T, X, F, Z, R, n, sub, dt):
    m, d = X.shape; y = X[0].copy(); yd = np.zeros(d); xp = X[0].copy(); out = np.zeros((n, d)); k = 0; h = dt / sub
    for i in range(n):
        out[i] = y
        for s in range(sub):
            t = (i + (s + 1) / sub) * dt
            while k + 1 < m and T[k + 1] <= t: k += 1
            w = 2 * np.pi * F[k]; k1 = Z[k] / (np.pi * F[k]); k2 = max(1 / (w * w), h * h / 2 + h * k1 / 2, h * k1); k3 = R[k] * Z[k] / w
            for j in range(d): xd = (X[k, j] - xp[j]) / h; xp[j] = X[k, j]; y[j] += h * yd[j]; yd[j] += h * (X[k, j] + k3 * xd - y[j] - k1 * yd[j]) / k2
    return out
# ------------------------------------------------------------------ arms: wrist (chest space, metres), fingers point, palm faces, elbow points, shoulder (up, forwards), fingers. Left side; the right one is mirrored.
ARM = {
    "down": ((.305, -.040, .958), (.03, -.22, -1), (-1, .10, 0), (.30, 1, .05), (0, 0), dict(relaxed=1)),
    "hang": ((.312, -.075, .964), (-.06, -.30, -1), (-.85, .50, 0), (.45, 1, .05), (0, 2), dict(relaxed=1)),
    "pocket": ((.222, -.186, 1.128), (-.985, -.05, .02), (.05, 1, -.06), (1, .50, -.25), (3, 4), dict(grip=.75, tuck=.25)),
    "present": ((.235, -.385, 1.190), (.10, -.95, .30), (-.34, .22, .92), (.60, .35, -1), (1, 3), dict(relaxed=.62, open=.38)),
    "offer": ((.385, -.285, 1.285), (.66, -.52, .44), (-.34, -.30, .90), (.70, .30, -1), (3, 2), dict(relaxed=.50, open=.50)),
    "wide": ((.470, -.250, 1.240), (.58, -.72, .34), (-.36, -.30, .88), (.60, .55, -.9), (3, -2), dict(relaxed=.35, open=.65)),
    "frame": ((.210, -.400, 1.300), (.05, -.88, .42), (-.97, .0, .10), (.75, .35, -1), (2, 3), dict(flat=.55, relaxed=.45)),
    "count": ((.220, -.340, 1.420), (.02, -.28, 1), (-.25, -1, -.15), (.80, .10, -1), (2, 2), dict(point=1)),
    "point_side": ((.480, -.280, 1.430), (.80, -.52, .28), (.10, -.35, -.92), (.55, .55, -.8), (4, 2), dict(point=1)),
    "point_up": ((.330, -.280, 1.560), (.22, -.22, 1), (-.20, -1, -.10), (.80, .10, -.8), (7, 1), dict(point=1)),
    "point_cam": ((.120, -.480, 1.420), (-.12, -1, .05), (-.25, .05, -1), (.80, .30, -.8), (2, 6), dict(point=1)),
    "stop": ((.215, -.455, 1.420), (.06, -.22, 1), (.02, -1, -.20), (.80, .20, -.9), (3, 6), dict(open=.8, flat=.2)),
    "chest": ((.050, -.262, 1.345), (-.90, -.05, .42), (.05, 1, .0), (1, .25, -.45), (2, 4), dict(relaxed=.7, flat=.3)),
    "chin": ((.060, -.262, 1.500), (-.22, .02, 1), (.15, 1, .0), (.55, -.25, -1), (3, 6), dict(fist=.55, point=.45)),
    "fold_over": ((-.108, -.280, 1.246), (-.95, .26, .14), (.08, 1, .10), (1, -.05, -.45), (-1, 7), dict(relaxed=.30, grip=.66)),          # rests on the sleeve of the other arm
    "fold_under": ((-.045, -.205, 1.200), (-.96, .24, .22), (-.05, .9, .45), (1, .0, -.5), (-1, 6), dict(fist=.75, relaxed=.25)),          # tucked away, nothing sticks out
    "shrug": ((.410, -.285, 1.255), (.72, -.56, .22), (-.06, -.22, 1), (.50, .60, -1), (13, 4), dict(open=.75, relaxed=.25)),
    "hold": ((.185, -.420, 1.270), (-.18, -.92, .30), (-.95, .10, .10), (.80, .35, -1), (1, 4), dict(claw=1)),
    "reach": ((.260, -.520, 1.440), (.02, -.98, .22), (-.25, .10, -.95), (.80, .35, -.8), (3, 9), dict(open=.5, relaxed=.5)),
    "swipe_in": ((-.060, -.400, 1.340), (-.70, -.66, .22), (.62, -.70, .05), (1, .15, -.6), (2, 8), dict(flat=.6, open=.4)),
    "swipe_out": ((.500, -.240, 1.360), (.90, -.35, .18), (.35, -.90, .05), (.45, .65, -.8), (3, -3), dict(flat=.4, open=.6)),
    "salute": ((.215, -.240, 1.700), (-.62, .00, .72), (-.20, -.90, -.25), (1, -.05, -.35), (9, 2), dict(point=.35, flat=.65)),
    "knee": ((.150, -.400, 1.120), (-.06, -.93, -.36), (.0, .30, -1), (1, .25, .05), (1, 5), dict(relaxed=.9, flat=.1)),
    "lean_knee": ((.060, -.440, 1.085), (-.62, -.60, -.50), (.30, .62, -.60), (1, .10, .02), (1, 9), dict(relaxed=1)),
    "release": ((.300, -.420, 1.480), (.20, -.70, .72), (-.10, -.75, .55), (.75, .25, -.9), (4, 4), dict(open=1))}
FN = list(S.REST)
# ------------------------------------------------------------------ faces: lids (close squint wide angry sad smile) and brows (raise lower angry sad); 'a' is the expressive side, 'b' the other one
LID, BRW = ("close", "squint", "wide", "angry", "sad", "smile"), ("raise", "lower", "angry", "sad")
FACE = {
    "neutral": dict(a=dict(squint=.10), b=dict(squint=.10)), "amused": dict(a=dict(smile=.35, squint=.05, b_raise=.75), b=dict(smile=.45, squint=.22, b_raise=.10)),
    "suspicious": dict(a=dict(squint=.12, b_raise=.85), b=dict(squint=.85, angry=.25, b_lower=.85, b_angry=.25)), "surprised": dict(a=dict(wide=.85, b_raise=1.0), b=dict(wide=.85, b_raise=1.0)),
    "serious": dict(a=dict(squint=.28, angry=.30, b_lower=.45, b_angry=.40), b=dict(squint=.28, angry=.30, b_lower=.45, b_angry=.40)), "intense": dict(a=dict(squint=.45, angry=.60, b_lower=.60, b_angry=.90), b=dict(squint=.45, angry=.60, b_lower=.60, b_angry=.90)),
    "sad": dict(a=dict(sad=.75, squint=.18, b_sad=.95, b_raise=.15), b=dict(sad=.75, squint=.18, b_sad=.95, b_raise=.15)), "soft": dict(a=dict(smile=.30, squint=.06, b_raise=.18), b=dict(smile=.30, squint=.06, b_raise=.12)),
    "sarcastic": dict(a=dict(squint=.42, b_raise=.95), b=dict(squint=.60, b_lower=.35)), "concerned": dict(a=dict(wide=.18, b_sad=.55, b_raise=.35), b=dict(wide=.18, b_sad=.55, b_raise=.35)),
    "happy": dict(a=dict(smile=.85, b_raise=.45), b=dict(smile=.85, b_raise=.35)), "curious": dict(a=dict(wide=.25, b_raise=.80), b=dict(wide=.10, b_raise=.30)), "deadpan": dict(a=dict(squint=.48), b=dict(squint=.48)), "closed": dict(a=dict(close=1), b=dict(close=1))}
def face_vec(name, side="L", k=1.0):
    o = []
    for s_ in "LR": q = FACE[name]["a" if s_ == side else "b"]; o += [q.get(x, 0) for x in LID] + [q.get("b_" + x, 0) for x in BRW]
    return np.array(o) * k + face_vec("neutral", side) * (1 - k) if k != 1 else np.array(o)
DEF = dict(hips=(1.3, .95, 0), hips_r=(1.4, .9, 0), chest=(1.8, .74, .1), head=(2.5, .70, .2), chest_l=(1.4, .95, 0), head_l=(2.4, .82, .1), beat=(5.0, .62, 0), clav=(2.4, .8, 0), hand=(2.5, .76, .25), hdir=(2.9, .80, .1), hpalm=(2.9, .80, .1), elbow=(2.0, .95, 0), fing=(4.2, .90, 0), face=(6.0, .74, 0), gaze=(11.0, 1.0, 0), bulge=(3, 1, 0))
class Perf:
    """p = Perf(4.0); p.arm(.5, 'L', 'present'); p.look(.4, 'cam'); D, X = p.solve(cam)"""
    def __init__(s, dur, seed=0, at=(0, 0, 0), yaw=0.0, stance=.125, life=1.0):
        s.n = int(round(dur * FPS)); s.t = np.arange(s.n) / FPS; s.seed, s.at, s.yaw, s.life, s.stance = seed, np.array(at, float), yaw, life, stance; s.k = {}; s.beats, s.blinks, s.locks, s.looks, s.extra, s.noblink = [], [], [], [(0, "cam", .55, .12)], {}, []; s.walkd = None; s.seat = None; s.loose = 1.0; s.turns = []; s.knee = []
        s.set(0, hips=(0, 0, -.012), hips_r=(0, 0, 0), chest=(0, 1.5, 0), head=(0, 0, 0)); s.arm(0, "L", "down"); s.arm(0, "R", "down"); s.face(0, "neutral")
    def key(s, c, t, v, f=None, z=None, r=None): b = c.split(".")[0]; q = DEF.get(b, (2.5, .8, 0)); s.k.setdefault(c, []).append((t, np.atleast_1d(np.asarray(v, float)), f or q[0], z or q[1], q[2] if r is None else r)); return s
    def set(s, t, f=None, z=None, r=None, **kw):
        """hips (right+/left.., back, up) in metres; hips_r, chest, head: (yaw to his left, pitch forwards, roll to his left) in degrees"""
        for c, v in kw.items(): s.key(c, t, v, f, z, r)
        return s
    def arm(s, t, sides, pose, off=(0, 0, 0), f=None, z=None, r=None, fing=None, turn=None):
        for sd in sides:
            m = V(1, 1, 1) if sd == "L" else V(-1, 1, 1); p, d, pa, e, c, fg = ARM[pose]; fg = fing or fg; d = np.array(d, float) if turn is None else np.array(d, float) + np.array(turn, float)
            s.key("hand." + sd, t, (np.array(p) + off) * m, f, z, r); s.key("hdir." + sd, t, nrm(d) * m, f and f * 1.15); s.key("hpalm." + sd, t, nrm(np.array(pa, float)) * m, f and f * 1.15); s.key("elbow." + sd, t, nrm(np.array(e, float)) * m, f and f * .8); s.key("clav." + sd, t, c); s.key("fing." + sd, t, [fg.get(x, 0) for x in FN]); s.key("bulge." + sd, t, [1.0 if pose == "pocket" else 0.0])
        return s
    def fingers(s, t, sides, **mix): [s.key("fing." + q, t, [mix.get(x, 0) for x in FN]) for q in sides]; return s
    def face(s, t, name, side="L", k=1.0, f=None): return s.key("face", t, face_vec(name, side, k), f)
    def look(s, t, target, head=.55, chest=.12):
        if t <= 0: s.looks = [q for q in s.looks if q[0] > 0]
        s.looks.append((t, target, head, chest)); return s
    def beat(s, t, k=1.0, yaw=0.0, roll=0.0): s.beats.append((t, k, yaw, roll)); return s
    def nod(s, t, k=1.0): return s.beat(t, k).beat(t + .26, k * .7)
    def shake(s, t, k=1.0): [s.beats.append((t + i * .17, .1, (9 if i % 2 else -9) * k * (1 - i * .15), 0)) for i in range(4)]; return s
    def blink(s, *ts, slow=1.0): s.blinks += [(t, slow) for t in ts]; return s
    def lock(s, side, t0, t1, pos, hdir, palm, fing=None, ease=.14):
        """keeps a hand on a place in the world from t0 to t1; pos, hdir, palm: constant or (n,3) or a function of time"""
        g = lambda a: np.array([a(t) for t in s.t]) if callable(a) else np.broadcast_to(np.asarray(a, float), (s.n, 3)).copy(); s.locks.append((side, t0, t1, g(pos), g(hdir), g(palm), ease))
        if fing: s.key("fing." + side, 0 if t0 <= .05 else t0 - .05, [fing.get(x, 0) for x in FN], 7)
        return s
    def knees(s, sides, t0=0.0, t1=1e3, fwd=.0, out=0.0, drop=0.0):
        """rests the hands on the knees (the place follows the real knee joint)"""
        s.knee += [(q, t0, t1, fwd, out, drop) for q in sides]; return s
    def turn(s, t0, t1, yaw, lead="R", lean=7):
        """turns on the spot with two real steps; the chest and head lead"""
        s.turns.append((t0, t1, yaw, lead, lean)); return s
    def _turn(s, P):
        t, n = s.t, s.n; Y = np.full(n, float(s.yaw)); fy = {q: np.full(n, float(s.yaw)) for q in "LR"}; up = {q: np.zeros(n) for q in "LR"}; y0 = float(s.yaw); P["foot_world"] = True
        for (a, b, y1, lead, lean) in s.turns:
            d = y1 - y0; T = b - a; Y = np.where(t >= a, y0 + d * s5(a + .02 * T, b - .05 * T, t), Y); other = "L" if lead == "R" else "R"; w = lambda u0, u1: (a + u0 * T, a + u1 * T)
            for q, (u0, u1) in ((lead, w(.10, .55)), (other, w(.45, .95))): x = s5(u0, u1, t); fy[q] = np.where(t >= u0, y0 + d * x, fy[q]); up[q] = np.maximum(up[q], np.sin(np.pi * np.clip((t - u0) / (u1 - u0), 0, 1)) ** 1.3 * .055 * min(1, abs(d) / 60))
            e = np.sin(np.pi * np.clip((t - a) / T, 0, 1)) ** 1.2; sg = np.sign(d); P["chest_r"] = P["chest_r"] + e[:, None] * V(min(abs(d) * .22, 26) * sg, 2, -lean * .5 * sg); P["head_r"] = P["head_r"] + e[:, None] * V(min(abs(d) * .30, 34) * sg, 1, -lean * .4 * sg); P["hips"] = P["hips"] + e[:, None] * V(0, 0, -.022)
            for q, g in (("L", 1), ("R", -1)): dn = P["_down." + q] * e; P["hand." + q] = P["hand." + q] + dn[:, None] * V(g * .055 * min(1, abs(d) / 90), .05 * g * sg, .035)
            y0 = y1
        for q, g in (("L", 1), ("R", -1)):
            st = V(g * s.stance, .048 + .016 * g, S.AN[2]); R_ = S.rot(V(0, 0, 1), fy[q]); P["foot." + q] = P["root"] + S.ap(R_, np.broadcast_to(st, (n, 3))) + up[q][:, None] * V(0, 0, 1); P["foot_r." + q] = np.c_[fy[q] - Y - 3.0 * g, 14 * (up[q] / .055)]
        P["root_yaw"] = Y; return P
    def run(s, c):
        k = sorted(s.k[c], key=lambda q: q[0]); z_ = [i for i, q in enumerate(k) if q[0] <= 0]; k = k[z_[-1]:] if z_ else k; T = np.array([q[0] for q in k], float); T[0] = min(T[0], 0); return so2(T, np.array([q[1] for q in k]), np.array([q[2] for q in k], float), np.array([q[3] for q in k], float), np.array([q[4] for q in k], float), s.n, 8, 1 / FPS)
    # -------------------------------------------------------------- walking: feet stay planted, heels strike, toes push off
    def walk(s, t0, t1, a, b, step=.66, lead="L", curve=None, swing=1.0):
        """walks from a to b (x, y) between t0 and t1"""
        s.walkd = dict(t0=t0, t1=t1, a=np.array([*a, 0.0][:3], float), b=np.array([*b, 0.0][:3], float), step=step, lead=lead, swing=swing); return s
    def _walk(s, P):
        w = s.walkd; n, t = s.n, s.t; L = np.linalg.norm(w["b"] - w["a"]); d = (w["b"] - w["a"]) / L; yaw = np.degrees(np.arctan2(d[0], -d[1])); N = max(2, int(round(L / w["step"]))); st = L / N; T = (w["t1"] - w["t0"]) / N; rt = V(-d[1], d[0], 0) * -1; left = V(np.cos(np.radians(yaw)), np.sin(np.radians(yaw)), 0)          # left: his left hand side while walking
        prog = np.clip((t - w["t0"]) / (w["t1"] - w["t0"]), 0, 1); R_ = S.rot(V(0, 0, 1), yaw); ease = ss(0, 1.1 * T, t - w["t0"]) * (1 - ss(-1.1 * T, 0, t - w["t1"])); pr = np.cumsum(.35 + .65 * ease); pr = np.where((t >= w["t0"]) & (t <= w["t1"]), 1, 0) * (.35 + .65 * ease); pr = np.cumsum(pr); pr = pr / max(pr[-1], 1e-9); root = w["a"] + d * (L * pr - .40 * st * ease)[:, None]; ph = pr * N                              # steps done
        first = w["lead"]; off = {first: 0, ("R" if first == "L" else "L"): 1}; BA, HE = S.BALL - S.AN, V(-.024, .068, -S.AN[2]); out = {}
        for sd in "LR":
            g = 1 if sd == "L" else -1; lat = .088; plants = [0.0 if off[sd] == 0 else 0.0]; land = []                                # places where this foot stands (distance along the path)
            k = np.arange(off[sd] + 1, N + 1, 2); pos = [0.0] + [min(q * st + 0.0, L) for q in k]; pos = pos + ([L] if pos[-1] < L - 1e-6 else []); tk = [(q - 1) for q in k] + ([N - 1 + .0] if len(pos) > len(k) + 1 else [])              # step number at which the foot lifts
            s_ = np.zeros(n); up = np.zeros(n); pit = np.zeros(n); toe = np.zeros(n); q0 = pos[0]; s_[:] = q0
            for i, (u0, a1) in enumerate(zip(tk, pos[1:])):
                a0 = pos[i]; x = np.clip((ph - u0), 0, 1); on = ph >= u0; fl = s5(.02, .98, x); s_ = np.where(on, a0 + (a1 - a0) * fl, s_); big = min(1, abs(a1 - a0) / st); up = np.where(on & (x < 1), np.sin(np.pi * np.clip(x * 1.02, 0, 1)) ** 1.25 * .062 * big, up); pre = np.clip((ph - u0 + .42) / .42, 0, 1); lift = np.where(ph < u0, 42 * pre ** 2.2, 42 * (1 - ss(0, .42, x))) * big; strike = -19 * ss(.52, .93, x) * (1 - ss(0, .17, ph - u0 - 1)) * big; m = (ph > u0 - .42) & (ph < u0 + 1.25); pit = np.where(m, lift + strike, pit); toe = np.where(m, np.minimum(lift, 34), toe)
            p = w["a"] + d * s_[:, None] + left * (lat * g); fyaw = np.radians(yaw - 9 * g); Fd = S.rot(V(0, 0, 1), np.full(n, yaw - 9 * g)) @ S.rot(V(1, 0, 0), pit); ba, he = BA * [g, 1, 1], HE * [g, 1, 1]; flat = S.rot(V(0, 0, 1), yaw - 9 * g); A0 = p + V(0, 0, S.AN[2]); down = np.where(pit > 0, 1.0, 0)[:, None]; Ab = A0 + S.ap(flat, ba) - S.ap(Fd, ba); Ah = A0 + S.ap(flat, he) - S.ap(Fd, he); A = np.where(pit[:, None] > 0, Ab, Ah) + up[:, None] * V(0, 0, 1); P["foot." + sd] = A; P["foot_r." + sd] = np.c_[np.full(n, -9.0 * g), pit]; P["toe." + sd] = toe; out[sd] = A
        P["foot_world"] = True; P["root"] = root; P["root_yaw"] = np.full(n, yaw); e = ease[:, None]; c = ph * np.pi * (1 if first == "L" else 1); sg = 1 if first == "L" else -1          # left foot swings during even steps
        sw = np.cos(c) * sg; bob = np.cos(2 * c); P["hips"] = P["hips"] + e * np.c_[-sg * np.sin(c) * .020, 0 * c, -.016 - .016 * bob]; P["hips_r"] = P["hips_r"] + e * np.c_[sw * 6.5, 2 + 0 * c, sg * np.sin(c) * 3.0]; P["chest_r"] = P["chest_r"] + e * np.c_[-sw * 7, 3.5 + 0 * c, -sg * np.sin(c) * 1.6]; P["head_r"] = P["head_r"] + e * np.c_[0 * c, 1 + .9 * np.cos(2 * c + .6), sg * np.sin(c) * .8]
        for sd in "LR":
            g = 1 if sd == "L" else -1; a = sw * g * w["swing"]; dn = P["_down." + sd]; P["hand." + sd] = P["hand." + sd] + (e[:, 0] * dn)[:, None] * np.c_[g * (.018 + .012 * a), .155 * a, .030 + .045 * np.maximum(-a, 0)]; P["hdir." + sd] = P["hdir." + sd] + (e[:, 0] * dn)[:, None] * np.c_[0 * a, -.25 - .25 * np.maximum(-a, 0) + .18 * np.maximum(a, 0), 0 * a]
        return P
    # -------------------------------------------------------------- everything together
    def solve(s, cam=None):
        n, t, L = s.n, s.t, s.life; W = {c: s.run(c) for c in s.k}; dr = lambda a, f, k: drift(n, s.seed * 31 + k, a * L, f); P = dict(root=np.tile(s.at, (n, 1)), root_yaw=np.broadcast_to(np.asarray(s.yaw, float), (n,)).copy(), hips=W["hips"] + dr(1, .17, 1) * V(.0075, .004, .0015), hips_r=W["hips_r"] + dr(.5, .21, 2), chest_r=W["chest"] + dr(.75, .23, 3), head_r=W["head"] + dr(.85, .33, 4)); P["breath"] = L * np.sin(2 * np.pi * (.27 * t + .13 * s.seed + .012 * np.sin(1.7 * t)))
        for sd, g in (("L", 1), ("R", -1)):
            P["clav." + sd] = W["clav." + sd] + dr(.5, .2, 7 + g)[:, :2]; P["hand." + sd] = W["hand." + sd] + dr(.0042, .42, 9 + g); P["hdir." + sd] = W["hdir." + sd] + dr(.022, .45, 12 + g); P["hpalm." + sd] = W["hpalm." + sd]; P["elbow." + sd] = W["elbow." + sd]; fw = np.clip(W["fing." + sd], 0, None); fw[:, FN.index("relaxed")] += .05; P["fing." + sd] = {x: fw[:, i] for i, x in enumerate(FN)}; kk = s.k["hand." + sd]; zz = np.clip((1.06 - W["hand." + sd][:, 2]) / .08, 0, 1) * (1 - W["bulge." + sd][:, 0]); P["_down." + sd] = np.clip(zz, 0, 1)
            P["foot." + sd] = np.tile(V(g * s.stance, .048 + .016 * g, S.AN[2]), (n, 1)); P["foot_r." + sd] = np.tile(V(-g * 3.0, 0), (n, 1)); P["toe." + sd] = np.zeros(n)
        if s.seat:
            z, fx = s.seat; P["hips"] = P["hips"] + V(0, .0, z - .965 + .085)
            for sd, g in (("L", 1), ("R", -1)): P["foot." + sd] = np.tile(V(g * fx[0], fx[1] + (.07 if g > 0 else -.03), S.AN[2]), (n, 1))
        for k, v in s.extra.items(): P[k] = P[k] + v
        if s.walkd: P = s._walk(P)
        if s.turns: P = s._turn(P)
        # stressed words: a small dip of the head and chest just before the word
        be = np.zeros((n, 3)); 
        if s.beats:
            ks = [(0, np.zeros(3))]
            for (tb, k, y, r) in sorted(s.beats): ks += [(tb - .11, V(0, -1.6 * k, 0)), (tb - .03, V(y, 6.0 * k, r)), (tb + .09, np.zeros(3))]
            be = so2(np.array([q[0] for q in ks], float), np.array([q[1] for q in ks]), np.full(len(ks), 5.0), np.full(len(ks), .62), np.zeros(len(ks)), n, 8, 1 / FPS); P["head_r"] = P["head_r"] + be; P["chest_r"] = P["chest_r"] + be * [.15, .30, .2]
        # where to look: eyes jump first, then head and a little chest follow
        cl = cam.loc if cam is not None else np.tile(s.at + V(0, -2.6, 1.6), (n, 1)); tg = np.zeros((n, 3)); hl, clv = [], []; lk = sorted(s.looks, key=lambda q: q[0]); yw = P["root_yaw"]; hd0 = P["root"] + V(0, 0, 1.76) + P["hips"] * [0, 0, 1]
        for i, (a, q, kh, kc) in enumerate(lk):
            g = cl if isinstance(q, str) and q == "cam" else np.array([q(x) for x in t]) if callable(q) else np.broadcast_to(np.asarray(q, float), (n, 3)); tg = np.where((t >= a)[:, None], g, tg); j = min(n - 1, int(max(a, 0) * FPS) + 3); d = g - hd0; y = (np.degrees(np.arctan2(d[:, 0], -d[:, 1])) - yw + 180) % 360 - 180; p = -np.degrees(np.arctan2(d[:, 2], np.hypot(d[:, 0], d[:, 1]))); e = np.c_[np.clip(y * kh, -62, 62), np.clip(p * kh, -32, 30), np.clip(y * kh * .10, -7, 7)]; hl.append((a, e)); clv.append((a, np.c_[np.clip(y * kc, -30, 30), 0 * y, 0 * y]))
        def follow(ls, f, z, delay):
            x = ls[0][1].copy()
            for a, e in ls[1:]: x = np.where((t >= a + delay)[:, None], e, x)
            return so2(np.arange(n) / FPS, x, np.full(n, f), np.full(n, z), np.zeros(n), n, 8, 1 / FPS)
        P["head_r"] = P["head_r"] + follow(hl, 2.1, .84, .07); P["chest_r"] = P["chest_r"] + follow(clv, 1.3, .95, .14)
        locks = list(s.locks)
        if s.knee:
            D, X = S.solve(P)
            for (sd, a, b, fw, ou, dr_) in s.knee: g = 1 if sd == "L" else -1; K = X["shin." + sd]; H = X["thigh." + sd]; u = nrm(K - H); side = nrm(np.cross(u, V(0, 0, 1))); up_ = nrm(np.cross(side, u)); locks.append((sd, a, b, K - u * (.075 - fw) + up_ * (.168 - dr_) - side * (g * (.012 + ou)), nrm(u * .90 - V(0, 0, 1) * .46), np.broadcast_to(-up_, (n, 3)) + side * (g * .18), .22))
        for (sd, a, b, po, di, pa, ea) in locks:
            w = s5(a - ea, a, t) * (1 - s5(b, b + ea * 1.4, t)); o = P.get("world." + sd)
            if o is None: P["world." + sd], P["hand_w." + sd], P["hdir_w." + sd], P["hpalm_w." + sd] = w, po, di, pa
            else: m = (w > o)[:, None]; P["hand_w." + sd], P["hdir_w." + sd], P["hpalm_w." + sd] = np.where(m, po, P["hand_w." + sd]), np.where(m, di, P["hdir_w." + sd]), np.where(m, pa, P["hpalm_w." + sd]); P["world." + sd] = np.maximum(o, w)
        D, X = S.solve(P); cords(D, X, P, s.seed); D, X = S.solve(P); s.P = P
        # eyes
        r = np.random.default_rng(s.seed + 5); hm = X["head"] + S.ap(D["head"], V(0, -.11, 1.722) - S.HEAD["head"]); d = S.ap(np.swapaxes(D["head"], 1, 2), nrm(tg - hm)); gz = np.c_[np.clip(.036 * d[:, 0], -.0205, .0205), np.clip(.024 * d[:, 2], -.0085, .0085)]; js = [0.0]
        while js[-1] < t[-1] + 1: js.append(js[-1] + r.uniform(.45, 1.7))
        ji = np.searchsorted(js, t, side="right"); jv = np.c_[r.normal(0, .0011, len(js) + 2), r.normal(0, .0006, len(js) + 2)] * L; gz = gz + jv[ji]; gz = so2(np.arange(n) / FPS, gz, np.full(n, 11.0), np.full(n, 1.0), np.zeros(n), n, 8, 1 / FPS); s.gaze = gz
        fc = W["face"].copy(); fc[:, [0, 10]] = np.clip(fc[:, [0, 10]], 0, 1); bl = list(s.blinks); tt = r.uniform(.9, 2.2) if L > 0 else 1e9
        while tt < t[-1] + .3:
            if all(abs(tt - q[0]) > .8 for q in bl) and not any(a <= tt <= b for a, b in s.noblink): bl.append((tt, 1.0))
            tt += r.uniform(2.3, 4.6)
        cb = np.zeros(n)
        for (a, sl) in bl: x = (t - a) / sl; cb = np.maximum(cb, ss(-.085, -.005, x) * (1 - ss(.045, .175, x)))
        for i in (0, 10): fc[:, i] = np.maximum(fc[:, i], cb); fc[:, i + 1:i + 6] *= (1 - cb)[:, None]; fc[:, i + 7] += .18 * cb
        s.shapes = {}
        for j, sd in enumerate("LR"):
            for i, x in enumerate(LID): s.shapes[f"eye.{sd}|{x}"] = s.shapes[f"lids.{sd}|{x}"] = fc[:, j * 10 + i]
            for i, x in enumerate(BRW): s.shapes[f"brow.{sd}|{x}"] = fc[:, j * 10 + 6 + i]
            s.shapes[f"pocket|bulge.{sd}"] = s.shapes[f"stitches|bulge.{sd}"] = np.clip(W["bulge." + sd][:, 0], 0, 1)
        s.shapes.update(s._cloth(D, X)); s.D, s.X = D, X; return D, X
    def _cloth(s, D, X):
        """moving folds: the inside of the elbow folds when the arm bends; loose fabric sags with gravity and lags behind the movement"""
        n = s.n; o = {}; parts = ("hoodie", "pocket", "seams", "stitches"); G = V(0, 0, -1)
        for sd in "LR":
            a, b = nrm(X["fore." + sd] - X["uparm." + sd]), nrm(X["hand." + sd] - X["fore." + sd]); be = np.degrees(np.arccos(np.clip((a * b).sum(1), -1, 1))); r0 = np.degrees(np.arccos(np.clip(nrm(S.EL - S.SH) @ nrm(S.WR - S.EL), -1, 1))); v = np.clip((be - r0) / 75, 0, 1.25)
            for q in parts: o[f"{q}|elbow.{sd}"] = v
        def lag(p, f=2.1, z=.28, k=1.0):
            """offset of a soft thing hanging on a moving point"""
            a = np.zeros_like(p); a[1:-1] = (p[2:] - 2 * p[1:-1] + p[:-2]) * FPS * FPS; a = np.clip(a, -28, 28); w = 2 * np.pi * f; x = np.zeros(3); u = np.zeros(3); r = np.zeros_like(p)
            for i in range(n):
                for _ in range(6): u = u + (-w * w * x - 2 * z * w * u - a[i] * k) / (FPS * 6); x = x + u / (FPS * 6)
                r[i] = x
            return np.clip(r, -.035, .035)
        R_ = {"uparm.L": ("uparm.L", "fore.L", 1), "uparm.R": ("uparm.R", "fore.R", 1), "fore.L": ("fore.L", "hand.L", 1), "fore.R": ("fore.R", "hand.R", 1), "torso": ("spine1", "chest", .8), "hood": ("head", "head", .7)}
        for k, (b0, b1, kk) in R_.items():
            p = (X[b0] + X[b1]) / 2; w = lag(p, 2.4 if k != "hood" else 3.2, .30, kk * s.loose) * 100; ax = nrm(X[b1] - X[b0] + 1e-9) if k not in ("torso", "hood") else None
            if ax is not None: w = w + (G - (ax @ G)[:, None] * ax) * 1.15; w = w - .6 * (w * ax).sum(1)[:, None] * ax
            w = S.ap(np.swapaxes(D[b0], 1, 2), np.clip(w, -3.2, 3.2))
            for i, a in enumerate("xyz"):
                for q in parts: o[f"{q}|{k}.{a}"] = w[:, i]
        return o
    def save(s, path, cam=None, **extra):
        """everything the Blender renderer needs"""
        Q, r, h = S.local(s.D, s.X); o = {"q|" + k: v.astype(np.float32) for k, v in Q.items()}; o.update({"s|" + k: v.astype(np.float32) for k, v in s.shapes.items()}); o.update(root=r, hips=h, gaze=s.gaze, head=s.X["head"])
        if cam is not None: o.update(cam_loc=cam.loc, cam_R=cam.R, cam_lens=cam.lens)
        np.savez_compressed(path, **o, **extra)
# ------------------------------------------------------------------ cords: six links each, gravity, chest as an obstacle
@nb.njit(cache=True)
def verlet(A, B0, Cx, Cr, Sf, g, n, NS, ln, sub, dt):
    """A: anchor places (n,3); Cx, Cr: chest place and rotation; Sf: front of the cloth in chest space per frame, x and z; returns points in the world"""
    p = B0.copy(); q = B0.copy(); out = np.zeros((n, NS + 1, 3)); h = dt / sub
    for i in range(n):
        a0 = A[max(i - 1, 0)]; c0 = Cx[max(i - 1, 0)]
        for s in range(sub):
            u = (s + 1) / sub; a = a0 + (A[i] - a0) * u; cx = c0 + (Cx[i] - c0) * u
            for k in range(NS + 1):
                v = (p[k] - q[k]) * .958; q[k] = p[k].copy(); p[k] = p[k] + v
                for j in range(3): p[k, j] += g[j] * h * h * (1.0 if k < NS else 1.5)
            for it in range(7):
                p[0] = a
                for k in range(NS):
                    d = p[k + 1] - p[k]; l = np.sqrt((d ** 2).sum()) + 1e-9; e = (l - ln) / l
                    if k == 0: p[1] = p[1] - d * e
                    else: p[k] = p[k] + d * e * .5; p[k + 1] = p[k + 1] - d * e * .5
                for k in range(1, NS + 1):                                        # stay in front of the chest: a smooth curved shield in chest space
                    w = p[k] - cx; x = w[0] * Cr[i, 0, 0] + w[1] * Cr[i, 1, 0] + w[2] * Cr[i, 2, 0]; y = w[0] * Cr[i, 0, 1] + w[1] * Cr[i, 1, 1] + w[2] * Cr[i, 2, 1]; z = w[0] * Cr[i, 0, 2] + w[1] * Cr[i, 1, 2] + w[2] * Cr[i, 2, 2]
                    fx = min(max((x + .11) / .0275, 0.0), 7.999); fz = min(max((z + .11) / .0275, 0.0), 11.999); ix, iz = int(fx), int(fz); fx -= ix; fz -= iz; lim = ((Sf[i, ix, iz] * (1 - fz) + Sf[i, ix, iz + 1] * fz) * (1 - fx) + (Sf[i, ix + 1, iz] * (1 - fz) + Sf[i, ix + 1, iz + 1] * fz) * fx) - .0085
                    if y > lim:
                        for j in range(3): p[k, j] += Cr[i, j, 1] * (lim - y)
        for k in range(NS + 1): out[i, k] = p[k]
    return out
_AN = {}
def anchor(D, X, sd):
    """place where a cord leaves the hood hem, carried by the same bones as the hem"""
    if "names" not in _AN: d = np.load(S.__file__.rsplit("/", 2)[0] + "/character/build/anchors.npz"); _AN.update({k: d[k] for k in d.files})
    h0 = S.HEAD["string1." + sd]; return sum(w * (X[str(b)] + S.ap(D[str(b)], h0 - S.HEAD[str(b)])) for b, w in zip(_AN["names"], _AN[sd]) if w > 1e-3)
def cloth_front(D, X):
    """how far forward the hoodie reaches in front of the chest: (frames, 9 places across, 13 places up), in chest space"""
    if "cv" not in _AN:
        d = np.load(S.__file__.rsplit("/", 2)[0] + "/character/models/skin.npz"); v = d["v"]; m = (d["part"] == 0) & (v[:, 1] < -.08) & (np.abs(v[:, 0]) < .13) & (v[:, 2] > 1.20) & (v[:, 2] < 1.57); _AN.update(cv=v[m].astype(float), ci=d["i"][m], cw=d["w"][m], cn=[str(x) for x in d["bones"]] if "bones" in d.files else None)
    v, I_, W_ = _AN["cv"], _AN["ci"], _AN["cw"]; names = _AN["cn"] or S.NAMES; n = len(X["chest"]); o = np.zeros((n, len(v), 3))
    for b in np.unique(I_[W_ > 1e-3]):
        w = np.where(I_ == b, W_, 0).sum(1); k = w > 1e-3; nm = names[b]; o[:, k] += w[k][None, :, None] * (np.einsum("nij,mj->nmi", D[nm], v[k] - S.HEAD[nm]) + X[nm][:, None])
    q = np.einsum("nji,nmj->nmi", D["chest"], o - X["chest"][:, None]); r0 = v - S.HEAD["chest"]; G_ = np.full((n, 9, 13), np.nan)
    for a in range(9):
        for b in range(13):
            k = (np.abs(r0[:, 0] + .11 - a * .0275) < .020) & (np.abs(r0[:, 2] + .11 - b * .0275) < .020)
            if k.any(): G_[:, a, b] = q[:, k, 1].min(1)
    for b in range(13):
        for a in range(9):
            if np.isnan(G_[0, a, b]): G_[:, a, b] = -.17
    return G_
def cords(D, X, P, seed):
    n = len(X["chest"]); c, R = X["chest"], D["chest"]; Sf = cloth_front(D, X); S40 = np.concatenate([np.repeat(Sf[:1], 40, 0), Sf])
    for sd, g in (("L", 1), ("R", -1)):
        h0 = S.HEAD["string1." + sd]; A = anchor(D, X, sd); P["anchor." + sd] = A; b0 = np.array([A[0] + R[0] @ V(g * .004 * k, -.004 * min(k, 2), -.042 * k) for k in range(S.NS + 1)]); o = verlet(A, b0, c, R, Sf, V(0, 0, -9.81), n, S.NS, .0422, 6, 1 / FPS); o = verlet(np.concatenate([np.repeat(A[:1], 40, 0), A]), o[0], np.concatenate([np.repeat(c[:1], 40, 0), c]), np.concatenate([np.repeat(R[:1], 40, 0), R]), S40, V(0, 0, -9.81), n + 40, S.NS, .0422, 6, 1 / FPS)[40:]
        d = nrm(np.diff(o, axis=1)); St = np.empty((n, S.NS, 3, 3))
        for k in range(S.NS): y0 = nrm(S.B[f"string{k+1}." + sd][2] - S.B[f"string{k+1}." + sd][1]); St[:, k] = S.frames3(d[:, k], S.ap(R, V(0, -1, 0))) @ S.frames3(y0, V(0, -1, 0)).T
        P["str." + sd] = St
