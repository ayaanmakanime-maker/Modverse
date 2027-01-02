"""NEXUS' acting, version 2. The body is led by recorded human movement (mocap.py); on top of it lie the things that belong to this film:
the eyes lead and the head follows, head and hands pulse with the real loudness of the spoken words, he breathes in before a sentence, fingers open and close one after
the other, hands hold real objects, and everything can still be overruled by a keyed pose of the first version (engine/perform.py, imported unchanged).
    a = Act(3.2, seed=4); a.mocap("Female1_D3_ConversationGestures", [(0, 27.9), (1.3, 29.6), (3.2, 31.4)]); a.look(0, "cam"); a.speak(words, loud); D, X = a.solve(cam)"""
import sys, os; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_, os.path.abspath(H_ + "/../../engine")]
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d as gf
import skel2 as S, mocap as MC, perform as PF
from perform import Perf, FN, LID, BRW, so2, cords, FPS, ARM
from cam import nrm, ss, s5, drift
V = S.V; MX = V(-1, 1, 1)
def mirror(o):
    q = {}; M = np.diag(MX)
    for k, v in o.items():
        a, _, sd = k.partition("."); sw = {"L": "R", "R": "L"}.get(sd)
        if a == "D": q[k] = M @ v @ M
        elif k == "yaw": q[k] = -v
        elif k == "hip": q[k] = v * MX
        elif a in ("clav", "lock"): q[f"{a}.{sw}"] = v
        elif a == "footr": q[f"{a}.{sw}"] = v * [-1, 1]
        else: q[f"{a}.{sw}"] = v * MX
    return q
def warp(t, an):
    """film time -> clip time through the given pairs; runs on at the speed of the last piece"""
    a = sorted(an); x, y = np.array([p[0] for p in a], float), np.array([p[1] for p in a], float)
    if len(a) == 1: return y[0] + (t - x[0])
    f = PchipInterpolator(x, y); d0, d1 = (y[1] - y[0]) / (x[1] - x[0]), (y[-1] - y[-2]) / (x[-1] - x[-2]); return np.where(t < x[0], y[0] + (t - x[0]) * d0, np.where(t > x[-1], y[-1] + (t - x[-1]) * d1, f(np.clip(t, x[0], x[-1]))))
def hold_off(kind, side):
    """place of a held thing seen from the wrist, hand at rest"""
    o = S.TIPS if kind == "tips" else S.POINT if kind == "point" else S.HDIR * .098 - S.DORSAL * .050 if kind == "ball" else S.HDIR * .090 - S.DORSAL * .026; return o * (np.array([1, 1, 1.0]) if side == "L" else MX)
def hold_rest(kind):
    """axes of the thing (columns: sideways, between the fingers, outwards), left hand at rest"""
    y, z = (S.TIPL, S.TIPO) if kind != "rod" else (-S.DORSAL, nrm(np.cross(-S.DORSAL, S.HDIR))); y = nrm(y); z = nrm(z - y * (z @ y)); return np.stack([np.cross(y, z), y, z], 1)
class Act(Perf):
    def __init__(s, dur, seed=0, at=(0, 0, 0), yaw=0.0, stance=.125, life=1.0):
        super().__init__(dur, seed, at, yaw, stance, life); s.caps = []; s.mixk = {"L": [(0, 0.0)], "R": [(0, 0.0)]}; s.words = []; s.loud = None; s.breaths = []; s.talk = (1.0, 1.0); s.auto = True; s.turnw = None; s.curl_ = {}; s.wink = []; s.holds = []; s.vmax = (4.0, 3.0); s.fg = {"L": [], "R": []}
    def mocap(s, clip, an, t0=0.0, fade=.40, mirror=False, yaw=None, at=None, stay=False):
        """clip: recording; an: pairs (film time, clip time); t0: from when on (blends over `fade`); mirror: left and right swapped; stay: the place on the floor is kept (no travelling)"""
        s.caps.append(dict(clip=clip, an=an, t0=t0, fade=fade, mirror=mirror, yaw=yaw, at=at, stay=stay)); return s
    def arm(s, t, sides, pose, *a, mix=1.0, **k):
        """every move gets a duration that fits its distance (a long way needs more time), and two arms never move in the same instant"""
        for j, q in enumerate(sides):
            kw = dict(k); tq = t + (.055 * j if t > 0 else 0); h = s.k.get("hand." + q)
            if h and t > 0 and not kw.get("f"):
                last = max((x for x in h if x[0] <= t), key=lambda x: x[0], default=h[0])[1]; to = (np.array(PF.ARM[pose][0]) + np.asarray(kw.get("off", a[0] if a else (0, 0, 0)), float)) * (V(1, 1, 1) if q == "L" else V(-1, 1, 1)); d = float(np.linalg.norm(to - last)); f = float(np.clip(1.18 / max(d, .05), 1.45, 2.5)); kw["f"] = f; tq -= .16 * (1 / f - 1 / 2.5)
            Perf.arm(s, tq, q, pose, *a, **kw)
        if hasattr(s, "mixk") and t > 0 or hasattr(s, "mixk") and pose != "down": [s.mixk[q].append((t, mix)) for q in sides]
        return s
    def fingers(s, t, sides, **mix): Perf.fingers(s, t, sides, **mix); [s.fg[q].append((t, 1.0)) for q in sides]; return s
    def lock(s, side, t0, t1, pos, hdir, palm, fing=None, ease=.14):
        Perf.lock(s, side, t0, t1, pos, hdir, palm, fing, ease)
        if fing: s.fg[side] += [(t0 - .05, 1.0), (t1, 0.0)]
        return s
    def reach(s, side, t0, t1, target, h, q, kind="tips", ease=.14, fing=None):
        """the fingertips (kind tips: thumb and first finger, point: first finger, ball, rod) are exactly at `target`; h: direction of the fingers, q: of the palm; all may be functions of t"""
        f = lambda x: x if callable(x) else (lambda t, x=np.asarray(x, float): x); T, H_, Q_ = f(target), f(h), f(q)
        def hq(t): a = nrm(H_(t)); b = nrm(Q_(t)); return a, nrm(b - a * (b @ a))
        def pos(t): a, b = hq(t); return T(t) - S.hand_D(a[None], b[None], side)[0] @ hold_off(kind, side)
        return s.lock(side, t0, t1, pos, lambda t: hq(t)[0], lambda t: hq(t)[1], fing=fing or {"tips": dict(tips=1), "point": dict(point=1), "ball": dict(claw=.95, fist=.05), "rod": dict(fist=.72, grip=.28)}[kind], ease=ease)
    def hold(s, name, side, kind="tips", out=0.0, t0=-1.0, t1=1e9, turn=0.0):
        """a thing (prop) that moves with the hand; out: how far it sticks out of the fingertips (rod: along the thumb)"""
        s.holds.append((name, side, kind, out, t0, t1, turn)); return s
    def held(s):
        o = {}
        for (nm, sd, kind, out, t0, t1, turn) in s.holds: m = np.array([1 if sd == "L" else -1, 1, 1.0]); c, M = hold_off(kind, sd), hold_rest(kind) * m[:, None]; c = c + M[:, 2] * out; M = M * np.array([1, 1, 1.0]) if sd == "L" else M @ np.diag([-1.0, 1, 1]); H = s.D["hand." + sd]; w = H @ (M @ S.rot(V(0, 1, 0), turn)); o[f"prop|{nm}|loc"] = s.X["hand." + sd] + S.ap(H, np.broadcast_to(c, (s.n, 3))); o[f"prop|{nm}|q"] = S.m2q(w); o[f"prop|{nm}|on"] = np.where((s.t >= t0) & (s.t < t1), 1.0, .001)
        return o
    def free(s, t, sides="LR"): [s.mixk[q].append((t, 0.0)) for q in sides]; return s
    def speak(s, words, loud=None, head=1.0, hands=1.0):
        """words: (word, start, end) in the time of this performance; loud: loudness 0..1 per picture"""
        s.words = list(words); s.loud = loud; s.talk = (head, hands); return s
    def inhale(s, *t): s.breaths += list(t); return s
    def curl(s, side, t, v, f=5.0): s.curl_.setdefault(side, []).append((t, np.array(v, float), f)); return s
    # ---------------------------------------------------------------- recorded movement
    def _body(s):
        t, P = s.t, None
        for c in s.caps:
            o = MC.sample(c["clip"], warp(t, c["an"])); o = mirror(o) if c["mirror"] else o; i0 = int(round(max(0, c["t0"] - (c["fade"] if P is not None else 0)) * FPS)); i0 = min(i0, s.n - 1); y = s.yaw if c["yaw"] is None else c["yaw"]; h0 = o["hip"][i0, :2].copy(); q0 = S.rot(V(0, 0, 1), -o["yaw"][i0]); f = lambda p: S.ap(np.broadcast_to(q0, (s.n, 3, 3)), p - V(h0[0], h0[1], 0)); o2 = dict(o)
            for k in ("hip", "foot.L", "foot.R"): o2[k] = f(o[k])                                   # starts at the origin and looks straight ahead at its first picture
            for k in ("knee.L", "knee.R"): o2[k] = S.ap(np.broadcast_to(q0, (s.n, 3, 3)), o[k])
            for k in ("D.hips", "D.chest", "D.head"): o2[k] = q0 @ o[k]
            for k in ("footr.L", "footr.R"): o2[k] = o[k] - np.c_[np.full(s.n, o["yaw"][i0]), np.zeros(s.n)]
            o2["yaw"] = o["yaw"] - o["yaw"][i0]
            if P is None: P = MC.to_P(o2, s.at if c["at"] is None else c["at"], y); continue
            at = P["root"][i0] if c["at"] is None else np.array(c["at"], float); y = P["root_yaw"][i0] if c["yaw"] is None else c["yaw"]; B = MC.to_P(o2, at, y); w = s5(c["t0"] - c["fade"], c["t0"], t); W = w[:, None]; Q = {}; dy = (B["root_yaw"] - P["root_yaw"] + 180) % 360 - 180; Q["root_yaw"] = P["root_yaw"] + dy * w
            for k in P:
                if k in ("foot_world", "root_yaw") or k.startswith(("foot", "toe", "kneedir", "fing")): continue
                Q[k] = P[k] + (B[k] - P[k]) * (W if P[k].ndim == 2 else w)
            for q, (u0, u1) in (("L", (0, .62)), ("R", (.38, 1))):                                   # the feet change their place one after the other with a small real step
                a, b = c["t0"] - c["fade"] * 1.15, c["t0"] + c["fade"] * .25; x = s5(a + (b - a) * u0, a + (b - a) * u1, t); d = np.linalg.norm((B["foot." + q] - P["foot." + q])[:, :2], axis=1); up = np.sin(np.pi * np.clip(x, 0, 1)) ** 1.1 * np.clip(d * .22, 0, .05); Q["foot." + q] = P["foot." + q] + (B["foot." + q] - P["foot." + q]) * x[:, None] + up[:, None] * V(0, 0, 1)
                fa, fb = P["foot_r." + q][:, 0] + P["root_yaw"], B["foot_r." + q][:, 0] + B["root_yaw"]; df = (fb - fa + 180) % 360 - 180; Q["foot_r." + q] = np.c_[fa + df * x - Q["root_yaw"], P["foot_r." + q][:, 1] * (1 - x) + B["foot_r." + q][:, 1] * x + 10 * up / .05]; Q["toe." + q] = P["toe." + q] * (1 - x) + B["toe." + q] * x; Q["kneedir." + q] = nrm(P["kneedir." + q] * (1 - x[:, None]) + B["kneedir." + q] * x[:, None]); Q["fing." + q] = P["fing." + q]
            Q["foot_world"] = True; P = Q
        if s.caps[-1]["stay"]: P["root"][:, :2] += 0
        return P
    def _mix(s, sd):
        k = sorted(s.mixk[sd]); z_ = [i for i, q in enumerate(k) if q[0] <= 0]; k = k[z_[-1]:] if z_ else k; x = np.full(s.n, k[0][1])
        for a, v in k[1:]: x = np.where(s.t >= a - .02, v, x)
        return np.clip(so2(np.arange(s.n) / FPS, x[:, None], np.full(s.n, 2.3), np.full(s.n, .95), np.zeros(s.n), s.n, 8, 1 / FPS)[:, 0], 0, 1)
    def _speech(s):
        """loudness pulses of the words: (slow, quick), both 0..1, one value per picture"""
        n, t = s.n, s.t; e = np.zeros(n)
        if s.loud is not None: e = np.interp(np.arange(n), np.arange(len(s.loud)), s.loud, right=0)
        else:
            for w, a, b in s.words: k = min(1, .35 + .09 * sum(c.isalpha() for c in w)); e = np.maximum(e, k * ss(a - .05, a + .05, t) * (1 - ss(b - .06, b + .04, t)))
        return gf(e, 4.5), gf(e, 1.6)
    # ---------------------------------------------------------------- everything together
    def solve(s, cam=None):
        if not s.caps: return s._old(cam)
        s._settle(); n, t, L = s.n, s.t, s.life; W = {c: s.run(c) for c in s.k}; dr = lambda a, f, k: drift(n, s.seed * 31 + k, a * L, f); P = s._body(); slow, quick = s._speech(); r = np.random.default_rng(s.seed + 5); kh_, kg_ = s.talk
        # keyed body movement on top of the recording
        P["hips"] = P["hips"] + W["hips"] - V(0, 0, -.012); P["hips_r"] = P["hips_r"] + W["hips_r"]; P["chest_r"] = P["chest_r"] + W["chest"] - V(0, 1.5, 0); add_head = W["head"]
        # breathing: a slow wave, and a deeper breath before every sentence
        br = .9 * np.sin(2 * np.pi * (.25 * t + .13 * s.seed + .012 * np.sin(1.7 * t))); st = [a for (w, a, b), p in zip(s.words, [None] + s.words[:-1]) if p is None or a - p[2] > .28]; speaking = gf((slow > .08).astype(float), 5); br = br * (1 - .6 * speaking)
        for a in st + s.breaths: br = br + 1.5 * np.where(t < a, np.exp(-((t - a + .04) / .22) ** 2), np.exp(-np.maximum(t - a + .04, 0) / .75))
        P["breath"] = L * br
        # arms: recorded, or keyed where a pose was asked for
        pal = {}
        for sd, g in (("L", 1), ("R", -1)):
            m = s._mix(sd)[:, None]; h0 = P["hand." + sd].copy(); lid = 1.43 + .9 * np.maximum(np.abs(h0[:, 0]) - .17, 0); h0[:, 2] = np.where(h0[:, 2] > lid - .10, lid - .10 + .12 * np.tanh((h0[:, 2] - lid + .10) / .12), h0[:, 2]); h0 = gf(h0, 1.25, axis=0, mode="nearest"); P["elbow." + sd] = nrm(gf(P["elbow." + sd], 3.0, axis=0, mode="nearest")); h1 = W["hand." + sd] + dr(.0042, .42, 9 + g); h = h0 * (1 - m) + h1 * m; raised = np.clip((h[:, 2] - 1.02) / .12, 0, 1); pulse = (quick - slow) * raised * kg_ * L; h = h + pulse[:, None] * V(.012 * g, -.016, -.060)                          # the hand beats the stressed syllables
            P["hand." + sd] = np.where(m > .999, h, MC.clear(h)); hd = nrm(P["hdir." + sd] * (1 - m) + (W["hdir." + sd] + dr(.022, .45, 12 + g)) * m); P["hdir." + sd] = nrm(hd + pulse[:, None] * V(0, 0, -.35)); P["hpalm." + sd] = nrm(P["hpalm." + sd] * (1 - m) + W["hpalm." + sd] * m + 1e-6); P["elbow." + sd] = nrm(P["elbow." + sd] * (1 - m) + W["elbow." + sd] * m); P["clav." + sd] = P["clav." + sd] * (1 - m) + W["clav." + sd] * m + dr(.5, .2, 7 + g)[:, :2]
            # fingers: relaxed, opening with the movement of the hand, one after the other
            v = np.gradient(gf(P["hand." + sd], 1.5, axis=0), axis=0) * FPS; sp = gf(np.linalg.norm(v, axis=1), 3); up = np.clip(P["hpalm." + sd][:, 2], 0, 1) * raised; op = np.clip(.16 * sp + .42 * up + .10 * raised, 0, .85) if s.auto else 0 * t; kf = np.clip(W["fing." + sd], 0, None); fk = {x: kf[:, i] for i, x in enumerate(FN)}; mm = m[:, 0]; own = 1 - np.maximum(mm, s._given(sd)); F = {x: fk[x] * (1 - own) for x in FN}; F["relaxed"] = F["relaxed"] + own * (1 - op) + .002; F["open"] = F["open"] + own * op; P["fing." + sd] = F
            q = np.zeros((n, 5)); vn = gf((v * P["hpalm." + sd]).sum(1), 1.2)
            for j, dl in enumerate((1.0, 1.8, 2.7, 3.7, .4)): q[:, j] = np.interp(np.arange(n) - dl, np.arange(n), vn) * 13 + (1 - raised) * 4 * np.sin(2 * np.pi * (.11 * t + .17 * j + .31 * s.seed)) + drift(n, s.seed * 17 + j * 3 + g, 3.2 * L, .35)[:, 0] + j * 1.6 * (j < 4)
            if sd in s.curl_: k = sorted([(0, np.zeros(5), 5.0)] + s.curl_[sd], key=lambda z: z[0]); q = q + so2(np.array([z[0] for z in k], float), np.array([z[1] for z in k]), np.array([z[2] for z in k]), np.full(len(k), .8), np.zeros(len(k)), n, 8, 1 / FPS)
            P["curl." + sd] = np.clip(q, -16, 34) * (1 - .75 * np.clip(F["fist"] + F["grip"] + F["point"] + F["pinch"] + F["tips"], 0, 1))[:, None]; pal[sd] = raised
        for k, v in s.extra.items(): P[k] = P[k] + v
        if s.turns: P["_down.L"] = P["_down.R"] = np.zeros(n); P = s._turn(P)
        # where he looks: the eyes jump first, the head follows, then a little of the chest; a target None leaves the head to the recording
        cl = cam.loc if cam is not None else np.tile(s.at + V(0, -2.6, 1.6), (n, 1)); lk = sorted(s.looks, key=lambda q: q[0]); yw = P["root_yaw"]; hd0 = P["root"] + V(0, 0, 1.76) + P["hips"] * [0, 0, 1]; tg = np.zeros((n, 3)); own = np.zeros(n); TA = np.zeros((n, 3)); TC = np.zeros((n, 3)); WT = np.zeros(n); mh = P["head_r"]; lowp = gf(mh, 14, axis=0, mode="nearest"); first = True
        for (a, q, kh, kc) in lk:
            on = t >= a; late = on if first else t >= a + .07
            if q is None: own = np.where(on, 1, own); WT = np.where(late, 0, WT); TC = np.where(late[:, None], 0, TC); first = False; continue
            g = cl if isinstance(q, str) and q == "cam" else np.array([q(x) for x in t]) if callable(q) else np.broadcast_to(np.asarray(q, float), (n, 3)); d = g - hd0; y = (np.degrees(np.arctan2(d[:, 0], -d[:, 1])) - yw + 180) % 360 - 180; p = -np.degrees(np.arctan2(d[:, 2], np.hypot(d[:, 0], d[:, 1]))); tg = np.where(on[:, None], g, tg); own = np.where(on, 0, own); c0 = P["chest_r"][:, 0]; TA = np.where(late[:, None], np.c_[np.clip(y, c0 - 66, c0 + 66), np.clip(p, -32, 32), np.clip(y * .08, -6, 6)], TA); WT = np.where(late, kh + .25, WT); TC = np.where(late[:, None], np.c_[np.clip(y * kc, -28, 28), 0 * y, 0 * y], TC); first = False
        sp2 = lambda x, f, z: so2(np.arange(n) / FPS, x, np.full(n, f), np.full(n, z), np.zeros(n), n, 8, 1 / FPS); WT = np.clip(WT, 0, .92); w = sp2(WT[:, None], 2.2, .9); ta = sp2(TA, 2.3, .82); P["head_r"] = mh * (1 - w) + ta * w + (mh - lowp) * w * .85 + add_head + dr(.85, .33, 4); P["chest_r"] = P["chest_r"] + sp2(TC, 1.3, .95) + dr(.5, .23, 3)
        # the head speaks along: dips on loud syllables, small turns and tilts from phrase to phrase
        hp = (quick - .55 * slow) * 7.5 * kh_ * L; ph = np.zeros((n, 3)); kk = [(0, np.zeros(3))]
        for a in st: kk.append((a - .05, np.r_[r.uniform(-4.5, 4.5), r.uniform(-2.0, 1.2), r.uniform(-4.2, 4.2)] * kh_ * L))
        if len(kk) > 1: ph = so2(np.array([max(q[0], 0) for q in kk], float), np.array([q[1] for q in kk]), np.full(len(kk), 1.5), np.full(len(kk), .9), np.zeros(len(kk)), n, 8, 1 / FPS)
        P["head_r"] = P["head_r"] + np.c_[0 * t, hp, 0 * t] + ph; P["chest_r"] = P["chest_r"] + np.c_[0 * t, hp * .22, 0 * t] + ph * [.25, .2, .2]
        if s.beats:
            ks = [(0, np.zeros(3))]
            for (tb, k, y, rr) in sorted(s.beats): ks += [(tb - .11, V(0, -1.6 * k, 0)), (tb - .03, V(y, 6.0 * k, rr)), (tb + .09, np.zeros(3))]
            be = so2(np.array([max(q[0], 0) for q in ks], float), np.array([q[1] for q in ks]), np.full(len(ks), 5.0), np.full(len(ks), .62), np.zeros(len(ks)), n, 8, 1 / FPS); P["head_r"] = P["head_r"] + be; P["chest_r"] = P["chest_r"] + be * [.15, .30, .2]
        s._locks(P); s.drop = S.hipdrop(P); P["hips"] = P["hips"] - s.drop[:, None] * V(0, 0, 1); D, X = S.solve(P); cords(D, X, P, s.seed); D, X = S.solve(P); s.P = P; return s._eyes(D, X, W, tg, own, speaking)
    def _given(s, sd):
        """share of the hand-written finger poses"""
        k = sorted(s.fg[sd])
        if not k: return np.zeros(s.n)
        x = np.zeros(s.n)
        for a, v in k: x = np.where(s.t >= a, v, x)
        return np.clip(so2(np.arange(s.n) / FPS, x[:, None], np.full(s.n, 4.0), np.full(s.n, 1.0), np.zeros(s.n), s.n, 8, 1 / FPS)[:, 0], 0, 1)
    def _settle(s):
        """the pose that follows a touch is taken up while the hand is still on the thing, so the arm goes there in one sweep instead of dropping first"""
        for (sd, a, b, *_) in s.locks:
            early = lambda t: max(b - .62, a + .02, .001) if b - .40 < t < b + .34 else t
            for c in ("hand.", "hdir.", "hpalm.", "elbow.", "clav."): s.k[c + sd] = [(early(q[0]), *q[1:]) for q in s.k.get(c + sd, [])]
            s.mixk[sd] = [(early(q[0]), q[1]) for q in s.mixk[sd]]
    def _locks(s, P):
        """hands on things: the way there and the way back last as long as the distance needs, run in a small arc, and the elbow hangs as it does on a person"""
        if not s.locks: return
        t, n = s.t, s.n; D0, X0 = S.solve(P); C = D0["chest"]; acc = {}
        for (sd, a, b, po, di, pa, ea) in s.locks:
            g = 1 if sd == "L" else -1; f = X0["hand." + sd]; ia, ib = (int(np.clip(round(x * FPS), 0, n - 1)) for x in (a, b)); ta = float(np.clip(1.875 * np.linalg.norm(po[ia] - f[max(ia - 8, 0)]) / s.vmax[0], ea, .58)); tb = float(np.clip(1.875 * np.linalg.norm(po[ib] - f[min(ib + 11, n - 1)]) / s.vmax[1], ea * 1.4, .70))
            u = s5(a - ta, a, t) if a > 0 else np.ones(n); v = 1 - s5(b, b + tb, t); w = u * v; arc = (np.sin(np.pi * u) * (u < 1) + np.sin(np.pi * v) * (v < 1)) * .055; po = po + arc[:, None] * S.ap(C, np.broadcast_to(V(.8 * g, -.6, 0), (n, 3))); acc.setdefault(sd, []).append((w, po, di, pa))
        for sd, L in acc.items():
            g = 1 if sd == "L" else -1; w = np.array([x[0] for x in L]) + 1e-9; q = (w / w.sum(0))[:, :, None]; P["world." + sd] = 1 - np.prod(1 - np.clip(w, 0, 1), 0); P["hand_w." + sd] = sum(q[i] * L[i][1] for i in range(len(L))); P["hdir_w." + sd] = nrm(sum(q[i] * L[i][2] for i in range(len(L)))); P["hpalm_w." + sd] = nrm(sum(q[i] * L[i][3] for i in range(len(L))))
            ax = nrm(S.ap(np.swapaxes(C, 1, 2), P["hand_w." + sd] - X0["uparm." + sd])); x = np.abs(ax[:, :1]); po = np.c_[0 * ax[:, 0], -ax[:, 2], ax[:, 1]] + x * V(0, .30, -1) + (1 - x) * V(.62 * g, 0, 0); P["elbow_w." + sd] = S.ap(C, nrm(po))
        # where the arm would have to be stretched stiff, the hips go with it: he leans in, as people do
        lean = np.zeros((n, 3)); Ri = np.swapaxes(D0["root"], 1, 2); h0 = P["hips"].copy()
        for _ in range(3):
            X1 = S.solve(P)[1]; lean += sum(gf((P["hand_w." + sd] - X1["hand." + sd]) * (P["world." + sd] ** 2)[:, None], 3.0, axis=0, mode="nearest") for sd in acc); lean *= np.minimum(1, .11 / np.maximum(np.linalg.norm(lean, axis=1, keepdims=True), 1e-6)); P["hips"] = h0 + S.ap(Ri, lean * V(1, 1, .6))
        s.goal = {sd: (P["world." + sd], P["hand_w." + sd]) for sd in acc}
    def touch(s):
        """how far a hand that holds or touches something is from its place, in millimetres (largest value while it is there)"""
        return max([0.0] + [float((np.linalg.norm(s.X["hand." + sd] - g, axis=1) * (w > .995)).max() * 1000) for sd, (w, g) in getattr(s, "goal", {}).items()])
    def _eyes(s, D, X, W, tg, own, speaking):
        n, t, L = s.n, s.t, s.life; r = np.random.default_rng(s.seed + 5); hm = X["head"] + S.ap(D["head"], V(0, -.11, 1.722) - S.HEAD["head"]); fw = hm + S.ap(D["head"], np.broadcast_to(V(0, -3, 0), (n, 3))); tg = tg * (1 - own[:, None]) + fw * own[:, None]; d = S.ap(np.swapaxes(D["head"], 1, 2), nrm(tg - hm)); gz = np.c_[np.clip(.036 * d[:, 0], -.0205, .0205), np.clip(.024 * d[:, 2], -.0085, .0085)]; js = [0.0]
        while js[-1] < t[-1] + 1: js.append(js[-1] + r.uniform(.30, 1.25))
        ji = np.searchsorted(js, t, side="right"); jv = np.c_[r.normal(0, .0016, len(js) + 2), r.normal(0, .0008, len(js) + 2)] * L; gz = gz + jv[ji]; gz = so2(np.arange(n) / FPS, gz, np.full(n, 13.0), np.full(n, 1.0), np.zeros(n), n, 8, 1 / FPS); s.gaze = gz
        fc = W["face"].copy(); dr = drift(n, s.seed * 7 + 2, .05 * L, .8); fc[:, [6, 16]] += dr[:, [0, 1]] + (speaking * .10)[:, None] * np.sin(2 * np.pi * (.9 * t[:, None] + [0, .13])); fc[:, [1, 11]] += .5 * dr[:, [1, 2]]; fc[:, [6, 16, 1, 11]] = np.clip(fc[:, [6, 16, 1, 11]], -.1, 1.15); fc[:, [0, 10]] = np.clip(fc[:, [0, 10]], 0, 1); bl = list(s.blinks); tt = r.uniform(.7, 1.9) if L > 0 else 1e9
        for (a, q, kh, kc) in s.looks:
            if a > .15 and r.random() < .6: bl.append((a + .03, 1.0))                               # people blink when they turn their eyes away
        while tt < t[-1] + .3:
            if all(abs(tt - q[0]) > .7 for q in bl) and not any(a <= tt <= b for a, b in s.noblink): bl.append((tt, r.uniform(.9, 1.15)))
            tt += r.uniform(1.7, 4.0)
        cb = np.zeros(n)
        for (a, sl) in bl:
            if any(x <= a <= y for x, y in s.noblink): continue
            x = (t - a) / sl; cb = np.maximum(cb, ss(-.085, -.005, x) * (1 - ss(.045, .190, x)))
        for i in (0, 10):
            w = cb
            for (a, sd) in s.wink:                                                                  # one eye only
                if (sd == "L") == (i == 0): x = t - a; w = np.maximum(w, ss(-.10, .0, x) * (1 - ss(.20, .36, x)))
            fc[:, i] = np.maximum(fc[:, i], w); fc[:, i + 1:i + 6] *= (1 - w)[:, None]; fc[:, i + 7] += .18 * w
        s.shapes = {}
        for j, sd in enumerate("LR"):
            for i, x in enumerate(LID): s.shapes[f"eye.{sd}|{x}"] = s.shapes[f"lids.{sd}|{x}"] = fc[:, j * 10 + i]
            for i, x in enumerate(BRW): s.shapes[f"brow.{sd}|{x}"] = fc[:, j * 10 + 6 + i]
            s.shapes[f"pocket|bulge.{sd}"] = s.shapes[f"stitches|bulge.{sd}"] = np.clip(W["bulge." + sd][:, 0], 0, 1)
        s.shapes.update(s._cloth(D, X)); s.D, s.X = D, X; return D, X
    def _old(s, cam): PF.S.solve, keep = S.solve, PF.S.solve; r = Perf.solve(s, cam); PF.S.solve = keep; return r
    def slide(s):
        """largest movement (mm per picture) of a foot that stands on the floor"""
        o = []
        for q in "LR":
            b = s.X["toe." + q]; low = (b[:, 2] < .045) & (s.X["foot." + q][:, 2] < .115); v = np.linalg.norm(np.diff(b[:, :2], axis=0), axis=1) * 1000; k = low[1:] & low[:-1]; o.append(v[k].max() if k.any() else 0)
        return max(o)
def still(path, clip="Female1_D3_ConversationGestures"): pass
