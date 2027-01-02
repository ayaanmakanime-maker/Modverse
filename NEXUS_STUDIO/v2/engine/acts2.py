"""All performances of version 2. The body is led by recorded human movement; eyes, hands and weight act on the words."""
import sys; from actlib2 import *; import clockwork as CW, places as PL, mech as K; from cues import *
CW.C.update(back=STEPB, push=PUSH0, fling=FLING, let=LET, snap=SNAP, loop=T0["S30"], end=T0["END"])
RIM = lambda k=1.0, blue=1.0, red=1.0, key=1.0, fill=1.0, kc=(1, .93, .90), bc=(.08, .27, 1.0), rc=(1, .05, .05): [dict(loc=(-1.45, 1.35, 2.55), look=(0, 0, 1.50), size=.5, e=330 * blue * k, col=bc), dict(loc=(-2.0, .50, 1.35), look=(0, 0, 1.25), size=.35, sy=1.4, e=85 * blue * k, col=bc), dict(loc=(1.6, 1.35, 2.1), look=(0, 0, 1.4), size=.5, e=120 * red * k, col=rc), dict(loc=(-1.25, -1.30, 3.15), look=(0, 0, 1.40), size=.45, e=66 * key * k, col=kc), dict(loc=(2.0, -2.3, 1.5), look=(0, 0, 1.3), size=1.4, e=6 * fill * k, col=(1, .70, .66))]
BACK = lambda loc, look, e, col, size=1.6: dict(loc=loc, look=look, size=size, e=e, col=col, follow=False)
GEST, WAIT, LOOKA, SWAY, WALK, W2S = "Female1_D3_ConversationGestures", "Female1_D2_Wait", "Male1_A4_LookAround", "Male1_A2_Sway", "Male1_B3_Walk", "Male1_B2_WalkToStand"
def orbit(c, r, a, z): a = np.radians(a); return np.asarray(c, float) + V(np.sin(a) * r, -np.cos(a) * r, z)
def mv(t, n, *p, e=.55):
    """share 0..1 of a shot with a soft start and end, mixed with an even movement: the camera never stands still"""
    u = np.clip((t - T0[n]) / (T1[n] - T0[n]), 0, 1); return e * u * u * (3 - 2 * u) + (1 - e) * u
def shake(t, k, f=7.0): return k * V(np.sin(t * f * 6.1) + .5 * np.sin(t * f * 9.7 + 1), 0, np.sin(t * f * 7.3 + 2) + .5 * np.sin(t * f * 11.9))
def rod(p, ax, out, side="R", tilt=18, thumb=1):
    """a hand that holds a thin bar: p: place on the bar, ax: direction of the bar (towards the thumb), out: where the arm comes from -> wrist place, hand direction, palm"""
    a = nrm(V(*ax)) * thumb; h0 = nrm(V(*out) - a * (V(*out) @ a)); q = np.cross(a, h0) * (1 if side == "R" else -1); h = h0 * np.cos(np.radians(tilt)) + a * np.sin(np.radians(tilt)); return np.asarray(p, float) - h * .090 - q * .026, h, q
def sec_prop(p, loc, ax, on=None, nm="sec"):
    """loc (n,3), ax (n,3): direction of the stroke"""
    a = nrm(np.asarray(ax, float)); z = np.broadcast_to(a, (p.n, 3)); f = np.cross(z, np.tile(V(0, 1, .02), (p.n, 1))); f = nrm(f); M = np.stack([f, np.cross(z, f), z], -1); o = {f"prop|{nm}|loc": np.broadcast_to(loc, (p.n, 3)).copy(), f"prop|{nm}|q": S.m2q(M)}
    if on is not None: o[f"prop|{nm}|on"] = np.where(on, 1.0, .001)
    return o
# ---------------------------------------------------------------- the clock: he stops the year
@camera("S02")
def _(t):
    u = mv(t, "S02"); a = np.radians(-36 + 27 * u); r = 2.95 - .40 * u; c = V(.30, .92, 1.50); return c + V(np.sin(a) * r, -np.cos(a) * r, -.14 + .10 * u), c + V(.0, 0, .02), 41, -1.0
@act("S02", T0["S02"], T1["S02"], set="clockhall", lights=RIM(1, .8, 1.1, 1.0, 1.5) + [dict(loc=(0, 3.4, 3.4), look=(.4, .8, 1.5), size=1.6, e=150, col=(1, .62, .46), follow=False)])
def _(p, T, c):
    p.at = V(.43, .84, 0); p.yaw = -49; p.mocap("Male1_A2_Sway", [(0, 1.0), (3.2, 4.2)]); L = .52; g = lambda t: CW.grip(t + T0["S02"], L)[0]
    def hold(t): th = np.radians(CW.second(t + T0["S02"])); return rod(g(t), (np.sin(th), 0, np.cos(th)), (-.90, .44, .0))
    _, h, q = hold(.5); p.lock("R", 0, 9, lambda t: hold(t)[0], h, q, fing=dict(fist=.72, grip=.28)); p.noblink += [(0, .5)]; p.face(0, "surprised", "R", .6); p.face(T(2.34), "amused", "R"); p.face(T(W("N01", "can")), "soft", "L", 1.1); p.face(T(W("N01", "second")), "amused", "L", 1.2)
    p.look(0, lambda t: g(t), .35); p.look(T(2.36), "cam", .8, .10); p.look(T(STEPB - .16), lambda t: g(t), .5); p.arm(T(2.36), "L", "stop", off=(.02, .06, -.13)); p.arm(T(W("N01", "can")) + .05, "L", "present", off=(.03, .02, .06)); p.arm(T(W("N01", "back")), "L", "count", off=(.02, -.02, -.04), fing=dict(pinch=.9, relaxed=.1)); p.set(T(2.3), hips=(-.02, 0, -.02), chest=(8, 3, -2)); p.set(T(W("N01", "go")), chest=(12, 5, 2)); p.nod(T(W("N01", "second")), .7)
# the hand arrives
@camera("S01b")
def _(t): u = mv(t, "S01b", e=.2); g = V(-.06, 1.03, 1.90); return g + V(-.52 + .16 * u, -1.05 + .22 * u, -.34 + .05 * u) + shake(t, .006 * np.exp(-max(t - CW.GRAB, 0) * 9) * (t > CW.GRAB), 9), g + V(.02, 0, .02), 50, 2.5 - 2 * u
@act("S01b", T0["S01b"], T1["S01b"] + .07, set="clockhall", lights=RIM(1, .9, 1.1, 1.0, 1.5) + [BACK((0, 3.4, 3.4), (.4, .8, 1.5), 150, (1, .62, .46))], spp=14)
def _(p, T, c):
    p.at = V(.43, .84, 0); p.yaw = -49; p.mocap(SWAY, [(0, .2), (1.0, 1.2)]); L = .52; G = T(CW.GRAB)
    def hold(t): f = max(t + T0["S01b"], CW.GRAB); th = np.radians(CW.second(f)); return rod(CW.grip(f, L)[0], (np.sin(th), 0, np.cos(th)), (-.90, .44, .0))
    _, h, q = hold(G); p.lock("R", G, 9, lambda t: hold(t)[0], h, q, fing=None, ease=.20); p.arm(0, "R", "reach", off=(.05, .0, -.10), fing=dict(open=1)); p.fingers(G - .02, "R", fist=.72, grip=.28); p.look(0, lambda t: CW.grip(CW.GRAB, L)[0], .4); p.face(0, "intense", "R")
# the second is not enough
@camera("S03")
def _(t): u = mv(t, "S03"); w = max(t - FLING, 0); return V(.95 - .55 * u, -1.72 + .30 * u, .72 + .22 * u) + shake(t, .007 * np.exp(-w * 3) * (w > 0)), V(.16 - .08 * u, 1.0, 1.50 + .05 * u), 33, 3 - 5 * u
@act("S03", T0["S03"], T1["S03"], set="clockhall", lights=RIM(1, .9, 1.2, 1.1, 2.2) + [BACK((0, 3.4, 3.4), (.4, .8, 1.5), 150, (1, .62, .46))])
def _(p, T, c):
    p.at = V(.39, .84, 0); p.yaw = -52; p.mocap(SWAY, [(0, 4.2), (3, 7.0)]); a0 = T0["S03"]; A, B = T(PUSH0), T(FLING)
    def hold(L, sd, out):
        def f(t): u = min(t + a0, FLING); th = np.radians(CW.second(u)); return rod(CW.grip(u, L)[0], (np.sin(th), 0, np.cos(th)), out, sd)
        return f
    R_, L_ = hold(.52, "R", (-.90, .44, 0)), hold(.30, "L", (-.80, .55, -.15)); hd = lambda f: (lambda t: f(t)[1]); _, h, q = R_(.3); _, h2, q2 = R_(B); p.lock("R", 0, B + .01, lambda t: R_(t)[0], h, q, fing=dict(fist=.72, grip=.28), ease=.12)
    _, k, m = L_(A); p.lock("L", A - .14, B + .01, lambda t: L_(t)[0], k, m, fing=dict(fist=.72, grip=.28), ease=.26)
    p.look(0, lambda t: CW.grip(min(t + a0, FLING), .52)[0], .5); p.look(T(W("N02")) + .10, "cam", .75, .08); p.look(A - .24, lambda t: CW.grip(min(t + a0, FLING), .40)[0], .55); p.look(B + .22, "cam", .85); p.face(0, "suspicious", "L"); p.face(T(W("N02")) + .12, "amused", "L"); p.face(A - .1, "intense", "L"); p.face(B + .05, "surprised", "L"); p.face(B + .40, "amused", "L")
    p.set(A - .20, hips=(.05, .02, -.03), chest=(6, 4, 3)); p.set(A + .30, hips=(-.06, .03, -.05), chest=(-12, 8, -4)); p.set(B, hips=(-.15, .05, -.07), chest=(-26, 12, -7)); p.set(B + .30, hips=(-.02, .0, -.02), chest=(-4, 2, 0)); p.arm(B, "R", "release", off=(.10, .0, .02)); p.arm(B, "L", "stop", off=(.10, .05, -.12)); p.nod(T(W("N02")) + .05, .8)
# ---------------------------------------------------------------- the corridor of the year
@camera("S04b")
def _(t): u = t - T0["S04b"]; y = 27.0 - 1.06 * u; return V(-.42 + .22 * u / 2.5, y - 2.15, 1.42 - .05 * u), V(.06, y, 1.50), 44, .6
@act("S04b", T0["S04b"], T1["S04b"], set="corridor", lights=RIM(1, .9, .9, 1.15, 1.6))
def _(p, T, c): p.at = V(.10, 27.0, 0); p.yaw = 15.8; p.mocap(WALK, [(0, 1.0), (1, 1.0 + .98)]); p.look(0, "cam", .8); p.face(0, "sarcastic", "L"); p.arm(T(W("N04", "you've")) - .10, "R", "point_cam", off=(.03, .10, -.14)); p.face(T(W("N04", "forgotten")), "suspicious", "L"); p.free(T(W("N04", "half")) + .05, "R"); p.shake(T(W("N04", "half")), .7)
# ---------------------------------------------------------------- the war room
@camera("S05b")
def _(t): u = mv(t, "S05b"); return V(1.42 - .42 * u, -2.35 + .18 * u, 1.50 + .16 * u), V(.34 - .06 * u, 1.45, 1.47 + .03 * u), 30.5, -2 + 2 * u
@act("S05b", T0["S05b"], T1["S05b"], set="warroom", lights=RIM(1, .9, 1.0, .30, 1.0) + [BACK((0, 0, 2.9), (0, 1.1, 1.3), 120, (1, .84, .68), 1.7), BACK((0, -.1, 1.0), (0, 1.1, 1.5), 16, (.42, .62, 1), 1.6)])
def _(p, T, c):
    d = PL.terrain("caracas").hgt / 2 + .07; p.at = V(0, d + .36, 0); p.yaw = 0; p.mocap(SWAY, [(0, 9.0), (4, 12.0)]); [p.lock(s, 0, 9, V(x * .40, d + .075, PL.TOP + .085), V(x * .30, -.93, -.18), V(0, -.10, -1), fing=dict(grip=.30, relaxed=.70)) for s, x in (("L", 1), ("R", -1))]; p.set(0, hips=(0, -.04, -.05), hips_r=(0, 12, 0), chest=(0, 24, 0)); r = T(W("N05", "fly")); p.look(0, lambda t: V(.0, .15, .96), .7); p.look(r - .10, lambda t: V(.06, .45, 1.05) + V(.0, .5, .55) * float(s5(r, r + 1.3, t)), .75); p.look(r + 1.15, "cam", .7); p.set(r + .9, hips=(0, -.02, -.03), hips_r=(0, 8, 0), chest=(4, 15, 2)); p.face(0, "serious"); p.face(r + 1.2, "concerned", "L")
@camera("S06")
def _(t): u = mv(t, "S06"); return V(.46 - .22 * u, -3.10 + .36 * u, 2.10 - .10 * u), V(-.17 + .06 * u, .0, 1.24), 31, 1 - u
@act("S06", T0["S06"], T1["S06"], set="warroom", lights=RIM(1, 1.1, 1.4, .35, .8) + [BACK((0, 0, 2.9), (-.3, -1.2, 1.3), 120, (1, .84, .68), 1.7)])
def _(p, T, c):
    p.at = V(-.34, -1.34, 0); p.yaw = 176; p.mocap(SWAY, [(0, 5.0), (3, 7.6)]); p.arm(0, "R", "chin", off=(-.06, .0, -.01)); k = T(W("N06a", "strike")); M = PL.terrain("hormuz"); g = M.at(56.3, 27.3, .30); p.arm(0, "L", "hang"); p.arm(k - .25, "R", "point_side", off=(-.10, -.10, -.10)); p.set(k - .3, chest=(6, 9, 0), hips=(0, -.03, -.01)); p.look(0, lambda t: M.at(55.6, 26.9), .7); p.look(k - .3, lambda t: M.at(56.6, 27.2), .8); p.face(0, "serious")
@camera("S06c")
def _(t): u = mv(t, "S06c"); g = PL.terrain("hormuz").at(56.40, 26.45); return g + V(.30 - .20 * u, -.98 - .08 * u, .36 + .08 * u), g + V(-.06, .22, .19 + .05 * u), 36, -2 + 2 * u
@act("S06c", T0["S06c"], T1["S06c"], set="warroom", lights=RIM(1, 1.0, 1.3, .40, 1.2) + [BACK((0, 0, 2.9), (0, .8, 1.3), 120, (1, .84, .68), 1.7), BACK((0, -.4, 1.05), (0, .9, 1.5), 15, (1, .80, .62), 1.2)], spp=14)
def _(p, T, c):
    M = PL.terrain("hormuz"); d = M.hgt / 2 + .07; p.at = V(-.01, d + .28, 0); p.yaw = -4; p.mocap(SWAY, [(0, 2.0), (4, 5.0)]); g = M.at(56.42, 26.52); w = T(W("N06b", "gap")); f = T(W("N06b", "fifth")); up_ = lambda t: .034 * (1 - float(s5(w - .30, w, t))) + .10 * float(s5(f - .1, f + .55, t)); h = nrm(V(.24, -.52, -.82)); q = nrm(V(.40, -.70, .55)); q = nrm(q - h * (q @ h)); p.lock("R", 0, 9, lambda t: g + V(0, 0, .012 + up_(t)) - h * .172 - q * .012, h, q, fing=dict(open=.45, pinch=.55)); p.fingers(w - .25, "R", pinch=1.0)
    p.lock("L", 0, 9, V(.34, d + .075, PL.TOP + .085), V(.2, -.95, -.18), V(0, -.10, -1), fing=dict(grip=.30, relaxed=.70)); p.set(0, hips=(0, -.13, -.09), hips_r=(0, 35, 0), chest=(14, 54, 4)); p.look(0, lambda t: g, .8); p.look(f - .25, "cam", .6); p.face(0, "serious", "L"); p.face(f - .2, "suspicious", "L")
@camera("S07")
def _(t):
    """begins inside the real footage on the wall of light and pulls back: below the ring lamp, through the hanging barrels, past his shoulder"""
    a = T0["S07"]; c = flow(t, [(a - .2, V(-.32, 1.04, 2.90)), (a + .28, V(-.30, .90, 2.86)), (a + .60, V(-.20, -.55, 2.42)), (a + .90, V(-.16, -2.10, 1.94)), (a + 1.30, V(.10, -3.30, 1.70)), (a + 2.2, V(.24, -3.66, 1.64)), (a + 3.5, V(.30, -3.80, 1.62))])[0]
    return c, flow(t, [(a - .2, V(-.32, 4.9, 3.02)), (a + .40, V(-.26, 4.9, 2.96)), (a + .90, V(.06, 4.9, 2.45)), (a + 1.35, V(.28, 4.9, 2.02)), (a + 3.5, V(.36, 4.9, 1.92))])[0], 36, float(flow(t, [(a - .2, 0), (a + .4, .4), (a + .85, -2.6), (a + 1.4, -.6), (a + 3.5, .3)])[0, 0])
@act("S07", T0["S07"], T1["S07"], set="warroom", lights=RIM(1, 1.3, 1.5, .35, 1.0) + [BACK((0, 0, 3.6), (.5, -1.6, 1.4), 130, (1, .84, .68), 1.7), BACK((-.3, 4.6, 3.0), (.5, -1.8, 1.4), 420, (.42, .60, 1), 3.4)], scale=.7)
def _(p, T, c):
    p.at = V(.61, -1.86, 0); p.yaw = -152; p.mocap(SWAY, [(0, 6.0), (4, 9.4)]); k = T(W("N07", "history")); p.look(0, V(-.2, 4.9, 2.7), .9); p.look(k - .12, "cam", .95, .3); p.arm(0, "L", "fold_over"); p.arm(0, "R", "fold_under")
    p.set(0, chest=(-6, 0, 0)); p.set(k - .30, chest=(30, 4, 2), hips_r=(14, 0, 0)); p.face(0, "concerned", "L"); p.face(k, "deadpan", "L"); p.blink(k + .05)
# ---------------------------------------------------------------- the map of the world
@camera("S08")
def _(t): u = mv(t, "S08"); return V(-3.0 + 1.9 * u, -7.4 + 5.0 * u, 4.3 - 1.5 * u), V(0, 7.6, 2.9 - .5 * u), 30, 2 - 2 * u
@act("S08", T0["S08"], T1["S08"], set="unhall", lights=RIM(1, 1.2, .9, 1.2, .8, bc=(.25, .45, 1)), scale=.6)
def _(p, T, c): p.at = V(.1, 5.4, 0.2); p.yaw = -10; p.mocap(GEST, [(0, 32.6), (3.4, 36.2)]); k = T(W("N08a", "map")); p.look(0, "cam", .6); p.look(k - .45, V(1.5, 11.4, 4.2), .9, .2); p.arm(k - .35, "L", "point_side", off=(.0, .25, .12)); p.face(0, "curious", "L")
@camera("S08b")
def _(t): u = mv(t, "S08b"); return V(1.25 - 1.6 * u, 8.25 - .15 * u, 1.62 + .10 * u), V(.10 - .1 * u, 5.2, 1.60), 36, 0
@act("S08b", T0["S08b"], T1["S08b"], set="unhall", lights=RIM(1, 1.1, 1.0, 1.1, 1.4, bc=(.25, .45, 1)) + [BACK((0, 6.6, 1.5), (0, 5.2, 1.5), 26, (.45, .68, 1), 1.3)])
def _(p, T, c):
    p.at = V(0, 5.1, .2); p.yaw = 180; p.mocap(SWAY, [(0, 5.0), (4, 9.0)]); a, b = T(W("N08b", "showing")) - .10, T(W("N08b", "size")) + .10; w = lambda t: .16 + .30 * float(s5(a, b, t)); z = lambda t: 1.47 + .0 * t
    for s, x in (("L", -1), ("R", 1)): p.lock(s, 0, 9, (lambda t, x=x: V(x * w(t), 5.64, z(t) + .2 - .10)), nrm(V(-x * .05, .78, .62)), nrm(V(-x, .0, .0)), fing=dict(open=.45, claw=.55))
    p.look(0, V(0, 6.0, 1.55), .7); p.look(T(W("N08b", "one", 1)) - .14, "cam", .75); p.look(a - .15, V(0, 6.0, 1.55), .7); p.look(b - .15, "cam", .8); p.face(0, "amused", "L"); p.face(a, "curious", "R"); p.face(b - .1, "happy", "L"); p.set(a, chest=(0, 3, 0)); p.set(b, chest=(0, -3, 0), hips=(0, .02, 0))
@camera("S08c")
def _(t): u = mv(t, "S08c"); return V(-.60 + .18 * u, 7.05 - .10 * u, 1.78), V(.04, 5.1, 1.76), 42, 0
@act("S08c", T0["S08c"], T1["S08c"], set="unhall", lights=RIM(1, 1.1, 1.0, 1.2, 1.4, bc=(.25, .45, 1)))
def _(p, T, c): p.at = V(0, 5.1, .2); p.yaw = 178; k = T(W("N08c", "four")); p.mocap(GEST, [(0, 28.2), (k + .55, 29.7), (k + 2.2, 31.9)]); p.look(0, "cam", .6); p.face(0, "deadpan", "L"); p.face(k + .05, "sarcastic", "L"); p.look(T(W("N08c", end=True)) + .05, V(1.5, 6.4, 1.6), .6); p.blink(T(W("N08c", "years")), 1.3)
# ---------------------------------------------------------------- the Moon
@camera("S09c")
def _(t): u = mv(t, "S09c"); return V(1.55 - .75 * u, -2.5 + .25 * u, .95 + .12 * u), V(-.14 - .08 * u, 1.2, 1.16 + .04 * u), 33, 1 - 2 * u
@act("S09c", T0["S09c"], T1["S09c"], set="moon", lights=[dict(loc=(-6.5, 2.4, 2.9), look=(0, 0, 1.0), size=.30, e=2600, col=(1, .97, .92)), dict(loc=(1.2, 3.2, 3.2), look=(0, 0, 1.2), size=1.0, e=120, col=(.30, .52, 1)), dict(loc=(1.5, -2.8, .6), look=(0, 0, .9), size=1.6, e=14, col=(.75, .78, .85)), dict(loc=(2.2, .8, 2.2), look=(0, 0, 1.3), size=.4, e=40, col=(1, .05, .05))], world=(.002, .002, .003))
def _(p, T, c):
    p.at = V(0, .02, 0); p.yaw = 150; p.mocap(SWAY, [(0, 3.0), (5, 7.0)]); p.set(0, hips=(0, .16, -.445), hips_r=(0, -6, 0), chest=(0, 12, 0)); k = T(W("N09b", "understand")); s = T(W("N09b", "started")); p.seat = True
    p.arm(0, "L", "knee", off=(.03, .0, -.33)); p.arm(0, "R", "knee", off=(.03, .0, -.33)); p.look(0, V(-7, 40, 16), .8); p.look(s - .2, "cam", .85, .25); p.look(k + .75, V(-7, 40, 16), .8); p.face(0, "soft", "L"); p.face(s, "amused", "R"); p.face(k, "sarcastic", "R"); p.arm(k - .1, "R", "present", off=(.06, .02, -.16)); p.arm(k + .75, "R", "knee", off=(.03, .0, -.33))
# ---------------------------------------------------------------- the proof, and a computer that is worried
@camera("S10b")
def _(t): u = mv(t, "S10b"); return V(.85 - .55 * u, -12.0 + .5 * u, 1.05 + 1.15 * u), V(-.10, -6.0, 2.55 + .35 * u), 25, 1 - 2 * u
@act("S10b", T0["S10b"], T1["S10b"], set="cathedral", lights=RIM(1, 1.5, 1.0, .8, .7, bc=(.16, .36, 1)) + [BACK((0, -4, 5), (0, -9.5, 1.4), 260, (.36, .52, 1), 2.4)], scale=.7)
def _(p, T, c): p.at = V(.12, -9.4, .03); p.yaw = 172; k = T(W("N10b", "no")); p.mocap(LOOKA, [(0, 1.2), (5, 6.2)]); p.look(0, lambda t: V(-3.4 + 1.2 * t, 2, 5.5), .75); p.look(k - .25, V(1.9, -12.3, 1.9), .9, .35); p.look(T(W("N10b", "understands")) + .15, V(-3.0, 2, 4.5), .7); p.face(0, "surprised", "R", .7); p.face(k - .1, "concerned", "R"); p.arm(k - .15, "R", "offer", off=(.02, .0, -.06)); p.free(T(W("N10b", "understands")) + .2, "R")
@camera("S11")
def _(t): u = mv(t, "S11", e=.35); return V(-.42 + .20 * u, -1.72 + .46 * u, 1.55 + .06 * u), V(.015, 0, 1.64 + .025 * u), 44 + 5 * u, .8 - .8 * u
@act("S11", T0["S11"], T1["S11"], set="servers", lights=RIM(1, 1.2, 1.0, 1.0, 1.5, bc=(.16, .42, 1)), scale=.8)
def _(p, T, c):
    p.at = V(0, 0, 0); p.yaw = -5; p.mocap(GEST, [(0, 44.6), (5, 48.9)]); a, b, e = (T(W("N11", x)) for x in ("even", "lives", "concerning")); p.look(0, V(-.5, -1.6, 1.15), .7); p.look(a - .15, "cam", .8); p.look(b + .25, V(1.2, 1.5, 1.5), .55); p.look(T(W("N11", "I")) - .05, "cam", .85); p.face(0, "suspicious", "L"); p.face(a, "deadpan", "L"); p.face(b, "sarcastic", "L"); p.face(e - .15, "concerned", "L")
    p.arm(b - .12, "R", "salute", off=(.075, -.025, -.015), fing=dict(point=1)); p.free(T(W("N11", "computer", end=True)) + .05, "R"); p.beat(b + .12, .5); p.beat(b + .42, .5); p.nod(e + .1, .6); p.set(e - .1, chest=(0, 5, 0), head=(3, 2, 5))
@camera("S12")
def _(t): u = mv(t, "S12"); return V(.62 - .26 * u, -2.15 + .22 * u, 1.32 + .05 * u), V(.02, 0, 1.44), 40, -1 + u
@act("S12", T0["S12"], T1["S12"], set="servers", lights=RIM(1, 1.2, 1.0, 1.05, 1.5, bc=(.16, .42, 1)))
def _(p, T, c): p.at = V(0, 0, 0); p.yaw = 6; k = T(W("N12a", "love")); m = T(W("N12a", "humanity")); p.mocap(GEST, [(0, 16.6), (m, 18.0), (m + 1.4, 19.6)]); p.arm(k - .22, "R", "chest"); p.free(m - .05, "R"); p.look(0, "cam", .7); p.look(m + .05, V(-.9, -1.4, 1.3), .5); p.look(m + .55, "cam", .8); p.face(0, "soft", "L"); p.face(m, "sad", "L", .7); p.face(m + .6, "soft", "L")
@camera("S12b")
def _(t): u = mv(t, "S12b"); return V(-1.25 + .55 * u, -1.55 - .12 * u, 1.02 + .18 * u), V(.05, .0, 1.50), 35, 2 - 2 * u
@act("S12b", T0["S12b"], T1["S12b"], set="servers", lights=RIM(1, 1.2, 1.2, 1.0, 1.7, bc=(.16, .42, 1)) + [dict(loc=(-.9, -.9, 1.5), look=(0, 0, 1.5), size=.8, e=9, col=(.55, .72, 1))])
def _(p, T, c): p.at = V(0, 0, 0); p.yaw = -14; k = T(W("N12b", "access")); p.mocap("Female1_D1_Urban", [(0, 6.1), (k + .35, 7.9), (k + 1.8, 9.4)]); p.look(0, "cam", .75); p.look(T(W("N12b", "I")) + .1, V(-1.1, .2, 1.9), .7); p.look(k + .15, V(1.1, -.3, 1.7), .7); p.look(T(W("N12b", "internet")) - .05, "cam", .85); p.face(0, "sad", "R", .8); p.face(k - .1, "deadpan", "R"); p.face(T(W("N12b", "internet")) + .1, "sarcastic", "R"); p.shake(T(W("N12b")) + .15, .6)
# ---------------------------------------------------------------- the planet as a ball
BALL_R = .135
def ballat(t):
    """the ball on his finger, then in the air"""
    f = V(.335, 35.62, 1.80) + V(.010 * np.sin(t * 5.1), .010 * np.sin(t * 4.3 + 1), .004 * np.sin(t * 9)); k = W("N13", "football") + .16; v = max(t - k, 0); return f + V(0, 0, BALL_R + .01) + V(-.25 * v, -.55 * v, 2.3 * v - 4.9 * v * v)
@camera("S13")
def _(t): u = mv(t, "S13"); return V(-1.15 + .85 * u, 33.72 + .1 * u, 1.0 + .34 * u), V(.12, 36, 1.50), 34, 2 - 2 * u
@act("S13", T0["S13"], T1["S13"], set="football", lights=RIM(1, 1.1, .7, 1.3, 2.0, kc=(.92, .96, 1)) + [BACK((-3, 40, 6), (0, 36, 1.3), 900, (.80, .90, 1), 1.0)])
def _(p, T, c):
    p.at = V(0, 36, 0); p.yaw = -8; p.mocap(GEST, [(0, 44.2), (3.4, 47.6)]); k = T(W("N13", "football")) + .16; a = T0["S13"]; p.reach("L", 0, k + .10, lambda t: ballat(min(t, k) + a) - V(0, 0, BALL_R + .004) + V(0, 0, .055) * float(s5(k - .02, k + .10, t)), V(.02, -.10, 1), V(-.45, -.9, 0), "point"); p.look(0, lambda t: ballat(t + a), .7); p.look(T(W("N13", "planet")) - .2, "cam", .75); p.look(k - .28, lambda t: ballat(t + a), .7); p.face(0, "curious", "L"); p.face(T(W("N13", "planet")), "amused", "L"); p.arm(0, "R", "pocket"); p.arm(k + .10, "L", "release", off=(.03, .05, .08))
# ---------------------------------------------------------------- the song
@camera("S14")
def _(t): u = mv(t, "S14", e=.3); return orbit((0, 1.1, 1.0), 4.1 - .5 * u, -26 + 44 * u, -.38 + .2 * u), V(0, 1.1, 1.72), 27, 4 - 8 * u
@act("S14", T0["S14"], T1["S14"], set="concert", lights=RIM(1, 1.3, 1.5, 1.2, 1.0, bc=(.20, .42, 1), rc=(1, .04, .16)) + [BACK((0, 6.5, 4), (0, 1, 1.2), 420, (1, .22, .40), 3)], scale=.65)
def _(p, T, c): p.at = V(0, 1.1, 0); p.yaw = 0; p.mocap("Male2_D9_Victory1", [(0, .4), (3, 3.4)]); p.look(0, "cam", .5); p.face(0, "happy", "L")
@camera("S14b")
def _(t): u = mv(t, "S14b"); return V(.62 - .30 * u, -.52 + .10 * u, 1.50 + .08 * u), V(-.06, 1.1, 1.60), 43, -2 + 2 * u
@act("S14b", T0["S14b"], T1["S14b"], set="concert", lights=RIM(1, 1.3, 1.4, 1.1, 1.3, bc=(.20, .42, 1), rc=(1, .04, .16)))
def _(p, T, c): p.at = V(0, 1.1, 0); p.yaw = 8; p.mocap(GEST, [(0, 27.2), (1.2, 28.5), (3.4, 30.6)]); k = T(W("N14b", "strangest")); p.look(0, V(-1.2, -.2, 1.9), .55); p.look(T(W("N14b", "somehow")) - .15, "cam", .8); p.face(0, "amused", "L"); p.face(k - .15, "suspicious", "L"); p.face(T(W("N14b", "year")), "deadpan", "L"); p.set(0, chest=(8, 2, 0)); p.set(k - .2, chest=(24, 6, 0), hips=(0, -.04, -.02)); p.arm(k - .35, "R", "count", off=(-.03, .0, .04)); p.free(T(W("N14b", "year")) + .1, "R"); p.shake(T(W("N14b", "wasn't")), .7)
# ---------------------------------------------------------------- where only machines talk
@camera("S15")
def _(t): u = mv(t, "S15"); return V(.55 - .95 * u, -1.15 + .18 * u, 1.46 + .10 * u), V(-.41, 1.9, 1.58), 32, 1 - 2 * u
@act("S15", T0["S15"], T1["S15"], set="servers", lights=RIM(1, 1.3, .9, .6, 1.0, bc=(.16, .42, 1)) + [dict(loc=(0, -1.4, 1.7), look=(0, 0, 1.55), size=1.3, e=34, col=(.55, .74, 1))])
def _(p, T, c):
    p.at = V(0, 2.0, 0); p.yaw = 0; p.mocap(GEST, [(0, 25.0), (3.0, 27.9), (5, 29.0)]); h = T(W("N15", "humans")); o = T(W("N15", "only")); p.look(0, lambda t: V(-.62 + .10 * np.sin(t * 2.2), .9, 1.9 - .16 * (t % 1.3)), .75); p.look(h + .10, "cam", .85); p.look(h + 1.0, V(-.5, .6, 1.5), .5)
    tip = lambda t: V(-.20, 1.66, 1.30) + (V(-.335, 1.44, 1.52) - V(-.20, 1.66, 1.30)) * float(s5(o - .30, o + .12, t)) + V(.0, .012, 0) * np.sin(t * 5.0); p.arm(0, "R", "chin"); p.reach("R", o - .45, h - .02, tip, nrm(V(-.38, -.90, .18)), V(.15, .10, -1), "point"); p.arm(h + .0, "R", "stop", off=(.02, .04, -.02)); p.arm(h + .05, "L", "stop", off=(.0, .10, -.10))                       # he wants to answer, the machine shuts the door on his finger
    p.set(0, chest=(4, 4, 2)); p.set(o - .3, hips=(-.03, -.04, -.01), chest=(7, 9, 2)); p.set(h, hips=(.02, .05, -.01), chest=(-5, -3, 0), head=(-4, 0, 0)); p.face(0, "curious", "L"); p.face(o - .2, "amused", "R"); p.face(h - .02, "surprised", "L", 1.0); p.face(h + .75, "sarcastic", "R"); p.blink(h + .06, 1.0)
@camera("S15b")
def _(t): u = mv(t, "S15b"); return V(-.16 + .06 * u, .62 + .08 * u, 1.66), V(-.055, 2.0, 1.65), 46, 0
@act("S15b", T0["S15b"], T1["S15b"], set="servers", lights=RIM(1, 1.3, .9, .9, 1.4, bc=(.16, .42, 1)), scale=.8)
def _(p, T, c): p.at = V(0, 2.0, 0); p.yaw = 0; p.mocap(SWAY, [(0, 7.0), (2, 8.6)]); k = T(W("N15", "No")); p.arm(0, "R", "stop", off=(.02, .04, -.02)); p.arm(0, "L", "stop", off=(.0, .10, -.10)); p.arm(k + .10, "L", "hang"); p.inhale(max(k - .42, .02)); p.look(0, "cam", .85); p.look(k + .62, V(1.1, .6, 1.5), .8); p.face(0, "curious", "L"); p.face(k - .10, "deadpan", "L"); p.arm(k + .22, "R", "hang"); p.blink(k + .30, 1.5); p.set(k, head=(0, 2, 0))
# ---------------------------------------------------------------- thirteen years, one day
@camera("S16")
def _(t):
    yf = float(np.interp(t, np.r_[T0["S16"], K.DS], np.r_[K.DY[0], K.DY])); u = float(ss(T0["S16"] + .30, T1["S16"] + .25, t)); return V(-.30 - 1.05 * np.sin(np.pi * u * .9), -14.05 + 8.6 * u, 1.72 + .85 * np.sin(np.pi * u * .62)) + shake(t, .004 * (1 + 3 * u) * (t > K.DP), 6), V(.16, max(yf, -11.0) * (1 - .25 * u) + 1.5 * u + .5, 1.10 - .22 * u), 27, 1.5 - 5 * u
@act("S16", T0["S16"], T0["S16"] + 1.15, set="vault", lights=RIM(1, 1.1, 1.0, 1.1, 1.2) + [BACK((1.8, -8.5, 4.5), (.4, -11.9, 1.4), 300, (1, .84, .70), 1.2)], scale=.7)
def _(p, T, c):
    p.at = V(.37, -11.82, 0); p.yaw = 176; p.mocap(SWAY, [(0, 2.0), (3, 4.6)]); k = T(K.DP); tip = V(.06, K.DY[0] - K.DT[0] - .004, .90); h = nrm(V(-.34, .92, -.10)); sw = lambda t: -h * .10 * float(1 - s5(k - .20, k - .01, t)) + h * .07 * float(s5(k, k + .16, t)) - h * .16 * float(s5(k + .18, k + .55, t)); p.reach("L", 0, k + .40, lambda t: tip + sw(t), h, V(.10, .05, -1), "point"); p.arm(0, "R", "pocket"); p.look(0, V(.05, -11.2, .95), .7); p.look(k + .22, lambda t: V(0, -11.2 + 7 * max(t - k, 0), 1.2), .7); p.face(0, "amused", "L"); p.set(0, chest=(6, 17, 3), hips=(0, -.03, -.06), hips_r=(0, 8, 0)); p.set(k, chest=(9, 21, 4)); p.set(k + .3, chest=(2, 6, 0), hips=(0, 0, -.02), hips_r=(0, 2, 0))
@camera("S16b")
def _(t): u = mv(t, "S16b", e=.4); j = sum(.013 * np.exp(-max(t - x, 0) * 8) * (t > x) for x in K.DROP + [K.RISE, K.DAY]); return V(-1.45 + .95 * u, -2.55 + .35 * u, .74 + .46 * u) + shake(t, j, 8), V(.60, K.VY, 1.02 + .08 * u), 25.5, 2.5 - 2.5 * u
@act("S16b", T0["S16b"], T1["S16b"], set="vault", lights=RIM(1, 1.0, 1.0, 1.2, 1.5), scale=.7)
def _(p, T, c):
    p.at = V(1.94, K.VY - .22, 0); p.yaw = -22; k = T(W("N16", "billion")); d = T(W("N16", "One")); f = T(K.DROP[0]); p.mocap(SWAY, [(0, 3.0), (5, 8.0)]); p.look(0, lambda t: V(.2, K.VY, 2.6 - 1.4 * min(t / .4, 1)), .6); p.look(k - .1, V(.3, K.VY, .7), .6); p.look(d - .22, "cam", .85); p.face(0, "neutral"); p.face(f, "surprised", "R"); p.face(k, "surprised", "R", 1.1); p.face(d - .15, "sarcastic", "R"); p.arm(0, "L", "hang"); p.arm(f + .02, "L", "stop", off=(.02, .12, -.10)); p.arm(f + 1.2, "L", "hang"); p.arm(f + .02, "R", "stop", off=(.0, .12, -.10)); top = V(1.28, K.VY - .03, K.BH + .715); p.lock("R", d - .30, 9, top + V(.075, .0, .045), nrm(V(-.86, .10, -.14)), V(.02, -.05, -1), fing=dict(relaxed=.8, flat=.2), ease=.36); p.set(f, hips=(.05, .02, -.03), chest=(4, -6, 4)); p.set(k, hips=(.06, .03, -.04), chest=(4, -8, 4)); p.set(d - .32, hips=(-.07, 0, -.02), chest=(-6, 2, 8)); p.shake(d + .2, .6)
# ---------------------------------------------------------------- India
def india(t):
    """longitude in the middle of the globe: he spins it, his finger stops it"""
    k = W("N17", "India") + .02; u = np.maximum(k - np.asarray(t, float), 0); return 74 - 620 * u ** 1.55
@camera("S17")
def _(t): u = mv(t, "S17"); return V(.35 - .25 * u, -3.55 + .45 * u, 1.38 + .22 * u), V(-.17 + .07 * u, .9, 1.78), 30, -1 + u
@act("S17", T0["S17"], T1["S17"], set="globe", lights=RIM(1, 1.1, .9, 1.25, 1.2))
def _(p, T, c):
    p.at = V(-.45, -.52, 0); p.yaw = 38; p.mocap(SWAY, [(0, 2.0), (4, 5.4)]); k = T(W("N17", "India")); g = PL.GL_O + PL.sph(76.5, 21.5, PL.GL_R, spin=74, tilt=12); n = nrm(g - PL.GL_O); sw = lambda t: V(.34 * max(0, 1 - t / max(k, .1)) - .0, -.04, .02 + .05 * np.sin(np.pi * np.clip(t / max(k, .1), 0, 1))); p.reach("L", 0, k + 1.0, lambda t: g + n * .010 + sw(t) * (t < k), V(.42, .50, .76), V(-.10, .80, -.55), "point"); p.look(0, lambda t: g, .7); p.look(k + .12, "cam", .8); p.face(0, "curious", "L"); p.face(k, "happy", "L", .8); p.arm(k + 1.0, "L", "present", off=(.06, .0, .02)); p.arm(0, "R", "hang"); p.set(0, chest=(8, 4, 0))
# ---------------------------------------------------------------- cricket
BALL = {"ball": dict(kind="ball", size=(.072,) * 3, col=(.80, .79, .76), rough=.42, seam=True)}
CATCH, CY = K.CATCH, K.HANDS[1] + .28
@camera("S18b")
def _(t): u = mv(t, "S18b"); w = t - K.CATCH; return V(.62 - .42 * u, CY - 2.35 + .22 * u, 1.10 + .30 * u) + shake(t, .006 * np.exp(-max(w, 0) * 8) * (w > 0), 9), V(-.10, CY, 1.66), 36, -2 + 2 * u
@act("S18b", T0["S18b"], T1["S18b"], set="cricket", lights=RIM(1, 1.1, .6, 1.3, 2.0, kc=(.92, .96, 1)) + [BACK((2, 65, 7), (0, 58.8, 1.3), 1500, (.80, .90, 1), 1.2)], props=BALL)
def _(p, T, c):
    p.at = V(0, CY, 0); p.yaw = 8; p.mocap(SWAY, [(0, 4.0), (3, 6.6)]); k = T(K.CATCH); H_ = K.HANDS; kick = lambda t: V(-.015, .10, -.045) * float(s5(k, k + .07, t)) * float(1 - s5(k + .10, k + .36, t)); dn = lambda t: float(s5(k + .58, k + 1.12, t)); ball = lambda t: (H_ + kick(t)) * (1 - dn(t)) + held_ball(t + T0["S18b"]) * dn(t) + V(-.05, -.10, 0) * np.sin(np.pi * dn(t)); hd = lambda t: nrm(V(.10, -.10, .99) * (1 - dn(t)) + V(.50, -.60, .35) * dn(t)); pa = lambda t: nrm(V(.10, -.98, .10) * (1 - dn(t)) + V(.35, -.20, .92) * dn(t)); p.reach("R", k - .03, 9, ball, hd, pa, "ball", ease=.30, fing=dict(open=1)); p.hold("ball", "R", "ball", t0=k); p.fingers(k - .30, "R", open=.8, claw=.2); p.fingers(k - .015, "R", claw=.95, fist=.05); p.arm(0, "L", "pocket"); p.look(0, "cam", .9); p.look(k + .30, lambda t: ball(t), .75); p.look(k + 1.05, "cam", .85); p.face(0, "neutral", "L"); p.face(k + .03, "surprised", "L", .45); p.face(k + .34, "amused", "L"); p.face(k + 1.05, "sarcastic", "L"); p.noblink += [(k - .5, k + .25)]; p.set(k, hips=(-.02, .01, -.03), chest=(-7, -3, -3)); p.set(k + .35, hips=(0, 0, 0), chest=(0, 0, 0))
def held_ball(t):
    """the ball rests in his right hand in front of the belly"""
    return V(-.155, CY - .345, 1.21) + V(.006 * np.sin(t * 1.7), 0, .006 * np.sin(t * 2.3))
@camera("S18c")
def _(t): u = mv(t, "S18c"); return orbit((0, CY, 1.55), 2.25 - .2 * u, -24 + 40 * u, -.20), V(0, CY, 1.66), 37, 0
@act("S18c", T0["S18c"], T1["S18c"], set="cricket", lights=RIM(1, 1.1, .6, 1.3, 2.0, kc=(.92, .96, 1)) + [BACK((2, 65, 7), (0, 58.8, 1.3), 1500, (.80, .90, 1), 1.2)], props=BALL)
def _(p, T, c): p.at = V(0, CY, 0); p.yaw = -4; p.mocap(GEST, [(0, 46.0), (3, 49.0)]); k = T(W("N18", "three")); h, q = nrm(V(.50, -.60, .35)), nrm(V(.35, -.20, .92)); p.reach("R", 0, 9, lambda t: held_ball(t + T0["S18c"]), h, q, "ball"); p.hold("ball", "R", "ball"); p.arm(0, "L", "hang"); p.arm(k - .55, "L", "stop", off=(.12, .05, .06)); p.fingers(k - .50, "L", three=1); p.look(0, "cam", .8); p.look(k - .12, V(.5, CY - .8, 2.1), .5); p.look(k + .45, "cam", .8); p.face(0, "amused", "L"); p.face(k, "happy", "L")
# ---------------------------------------------------------------- the rocket
REMOTE = {"remote": dict(kind="box", size=(.046, .024, .128), col=(.03, .03, .034), rough=.35, bevel=.006), "button": dict(kind="box", size=(.020, .006, .020), col=(.7, .02, .02), rough=.3, emit=3.0, ecol=(1, .03, .03), bevel=.002)}
@camera("S19")
def _(t): u = mv(t, "S19", e=.3); x = max(t - K.IGN - .18, 0); return V(-.20 - .12 * u, -2.62 + .20 * u, 1.16 - .10 * u) + shake(t, .009 * (t > K.IGN) * min(1, (t - K.IGN) * 3), 11), V(-.30, 1.0, 1.72 + .25 * u + .62 * x ** 1.9), 25, 1 - 2 * u
@act("S19", T0["S19"], T1["S19"], set="launch", lights=lambda p, c: RIM(1, .9, .9, 1.0, .8) + [dict(loc=(.1, 1.5, .9), look=(-1.0, -.5, 1.2), size=.5, e=1.0, col=(1, .55, .20), follow=False, keys=[[0, 0], [max(0, (K.IGN - T0["S19"]) * 30 - 1), 0], [(K.IGN - T0["S19"]) * 30 + 2, 260], [(K.IGN - T0["S19"]) * 30 + 8, 420], [p.n, 520]])], scale=.7, props=REMOTE)
def _(p, T, c):
    p.at = V(-.78, -.42, 0); p.yaw = 146; p.mocap(SWAY, [(0, 5.0), (3, 7.6)]); k = T(K.IGN); rk = lambda t: K.RK + V(0, 0, 1.6 + 2.1 * max(t - k - .18, 0) ** 2.25); bx = V(-.475, -.235, 1.20); ax = nrm(V(.16, .26, .95)); w, h, q = rod(bx, ax, (.53, .848, .0), "R", 10); p.reach("R", 0, 9, lambda t: bx + V(0, 0, .004 * np.sin(t * 2)), h, q, "rod", fing=dict(fist=.45, grip=.55)); p.hold("remote", "R", "rod", out=.012); p.hold("button", "R", "rod", out=.070); p.arm(0, "L", "hang"); p.look(0, lambda t: K.RK + V(0, 0, 1.5), .7); p.look(k - .5, V(-1.0, -.1, 1.0), .5); p.look(k - .02, rk, .85); p.curl("R", k - .16, (0, 0, 0, 0, 22), 7); p.curl("R", k + .12, (0, 0, 0, 0, 0), 5); p.face(0, "curious", "R"); p.face(k, "surprised", "R"); p.arm(k + .10, "L", "stop", off=(-.02, .12, .10)); p.set(k + .08, hips=(0, .06, -.03), chest=(0, -9, 0)); p.set(k + .7, hips=(0, .02, -.01), chest=(0, -13, 0))
# ---------------------------------------------------------------- two billion people
SPIN, TILT = 54, 25
geo_at = lambda lo, la, k=1.0: PL.GL_O + PL.sph(lo, la, PL.GL_R * k, spin=SPIN, tilt=TILT)
@camera("S20")
def _(t): u = mv(t, "S20"); return V(.18 - .26 * u, -3.45 + .38 * u, 1.66 + .18 * u), V(.06 + .05 * u, .6, 1.98 + .10 * u), 26.5, -1 + 2 * u
@act("S20", T0["S20"], T1["S20"], set="globe", lights=RIM(1, 1.1, 1.0, 1.0, .7) + [BACK((.2, .0, 2.2), (.8, -.9, 1.5), 34, (1, .70, .46), .8)])
def _(p, T, c):
    p.at = V(.80, -.62, 0); p.yaw = 168; a = T(W("N20a", "India")); b = T(W("N20a", "signed")); p.mocap(SWAY, [(0, 7.0), (6, 11.6)]); p.mocap(SWAY, [(0, 3.0), (6, 7.6)], t0=b + .50, fade=.62, at=V(.47, -.60, 0), yaw=172); d = T(W("N20a", "two")); g = geo_at(77.2, 24.0); e = geo_at(20.0, 42.0) + V(.30, -.34, -.22); w = lambda t: float(s5(b - .05, b + .62, t)); pos = lambda t: g * (1 - w(t)) + e * w(t) + V(0, -.20, .05) * np.sin(np.pi * w(t)) - V(0, .12, .10) * float(1 - s5(a - .35, a, t)); p.reach("L", 0, d + .10, pos, lambda t: nrm(V(-.28, .86, .42) * (1 - w(t)) + V(-.58, .46, .67) * w(t)), lambda t: nrm(V(.35, .10, -.93) * (1 - w(t)) + V(.10, .80, -.58) * w(t)), "point"); p.look(0, pos, .75); p.look(b + .15, lambda t: geo_at(10, 50), .75); p.look(d, V(-.9, -1.6, 1.75), .8, .3); p.face(0, "curious", "L"); p.face(d, "happy", "L"); p.arm(d + .05, "L", "wide", off=(.0, .05, -.05)); p.set(a, chest=(4, 2, 2)); p.set(b + .4, chest=(10, -2, 4)); p.arm(0, "R", "hang")
@camera("S20c")
def _(t): u = mv(t, "S20c"); return V(-.39 + .10 * u, -3.1 + .18 * u, 1.50 + .07 * u), V(-.02, -.9, 1.50), 35, 0
@act("S20c", T0["S20c"], T1["S20c"], set="globe", lights=RIM(1, 1.1, 1.0, 1.0, 1.5) + [dict(loc=(-1.0, -1.1, 1.5), look=(0, 0, 1.55), size=.8, e=13, col=(.50, .95, .72))])
def _(p, T, c): p.at = V(.30, -.95, 0); p.yaw = -6; p.mocap(SWAY, [(0, 1.0), (4, 4.2)]); g = T(W("N20c" if False else "N20b", "group")); k = T(W("N20b", "Goa")); p.arm(0, "L", "fold_over"); p.arm(0, "R", "fold_under"); p.look(0, "cam", .8); p.look(g - .35, V(-.28, -1.40, 1.62), .75); p.look(k - .30, V(-.28, -1.40, 1.44), .75); p.look(k + .35, "cam", .9); p.face(0, "amused", "L"); p.face(g, "deadpan", "L"); p.face(k + .30, "sarcastic", "L", 1.2); p.shake(k + .55, .9); p.set(g, chest=(-5, 2, 3)); p.set(k + .3, chest=(0, 3, -2), head=(0, 2, 5)); p.inhale(.05)
# ---------------------------------------------------------------- the quiet ones
def finger_up(p, side, t0, t1, pos, tilt=(0, 0, 1), palm=None, ease=.30): s_ = 1 if side == "R" else -1; h = nrm(V(*tilt)); q = nrm(V(*(palm or (s_ * .92, -.38, 0)))); q = nrm(q - h * (q @ h)); p.lock(side, t0, t1, pos, h, q, fing=dict(point=1), ease=ease)
@camera("S21")
def _(t): u = mv(t, "S21"); return V(-.30 + .16 * u, 12.62 + .16 * u, 1.60 + .02 * u), V(.02, 14, 1.63), 48, 0
@act("S21", T0["S21"], T1["S21"], set="corridor", lights=lambda p, c: [dict(l, keys=[[0, l["e"]], [26, l["e"]], [40, l["e"] * .45], [70, l["e"] * .30]]) if i in (0, 1, 2) else l for i, l in enumerate(RIM(1, 1.0, .9, .9, 1.2))], scale=.8)
def _(p, T, c): p.at = V(0, 14, 0); p.yaw = -4; p.mocap(SWAY, [(0, 10.0), (5, 13.6)]); b = T(W("N21", "biggest")); k = T(W("N21", "quiet")); finger_up(p, "R", k - .18, k + 1.0, lambda t: V(-.040, 13.700, 1.438), ease=.42); p.look(0, V(.9, 12.8, 1.7), .5); p.look(.34, "cam", .8); p.look(k + .85, V(-.8, 13.2, 1.5), .6); p.face(0, "serious"); p.face(b, "soft", "L"); p.face(k - .1, "suspicious", "L", .8); p.face(k + .7, "soft", "L"); p.set(k - .2, chest=(0, 7, 0), hips=(0, -.03, -.01))
PILL = {"pill": dict(kind="box", form="tablet", size=(.0245, .0140, .0084), center=(0, -.0011, 0), col=(.016, .100, .520), rough=.24)}                  # like the real medicine: a blue, oval, film-coated tablet (US label, section 3); no imprint
@camera("S23")
def _(t): u = mv(t, "S23", e=.2); return V(.0 - .02 * u, -2.54 + .10 * u, 1.548), V(-.052, -1.3, 1.60), 50, 0
@act("S23", T0["S23"], T1["S23"] + .07, set="cell", lights=RIM(1, .7, 1.3, 1.2, 1.5, bc=(.25, .30, 1)), scale=.85, props=PILL)
def _(p, T, c):
    p.at = V(0, -1.30, 0); p.yaw = 0; p.mocap(SWAY, [(0, 1.0), (2, 2.4)]); tip = V(-.030, -1.92, 1.550); up_ = lambda t: V(0, .05, -.10) * float(1 - s5(-.15, .28, t)); p.reach("R", 0, 9, lambda t: tip + up_(t), V(.22, -.30, .93), V(.30, -.95, -.05)); p.hold("pill", "R", out=.004); p.look(0, lambda t: tip, .8); p.look(.42, "cam", .7); p.face(0, "curious", "R")
# ---------------------------------------------------------------- the extra second
SECP = {n: dict(kind="box", size=K.SEC, col=(1, .05, .04), rough=.3, emit=34.0, ecol=(1, .045, .035), bevel=.003) for n in ("sec",)}
@camera("S25")
def _(t): u = mv(t, "S25"); k = float(ss(K.TAKE - .3, K.TAKE + .9, t)); return V(-.85 + .75 * u, -3.55 + .35 * u + .55 * k, .82 + .42 * u + .12 * k), V(.10 + .22 * k, 1.9 - .9 * k, 2.32 - .44 * k), 25 + 6 * k, -2 + 3 * u
@act("S25", T0["S25"], T1["S25"], set="earthclock", lights=RIM(1, 1.1, 1.0, 1.1, 1.2), props=SECP)
def _(p, T, c):
    p.at = V(.78, .10, 0); p.yaw = -76; k = T(K.TAKE); e = T(W("N25a", "No")); p.mocap(SWAY, [(0, 2.0), (6, 7.2)]); p.mocap(SWAY, [(0, 5.0), (7, 10.6)], t0=k + 1.35, fade=.75, yaw=-30); A = K.SECA; B = V(.385, -.22, 1.545); tip = lambda t: A + (B - A) * float(s5(k + .25, k + 1.05, t)) + V(0, 0, -.05) * np.exp(-max(t - k, 0) * 9) * np.sin(max(t - k, 0) * 26)
    p.reach("R", k - .10, 9, tip, lambda t: V(-.34, -.10, .94) + V(.24, -.16, 0) * float(s5(k + .25, k + 1.05, t)), V(.16, -.98, .0), ease=.48, fing=dict(open=1)); p.fingers(k - .55, "R", open=.9); p.fingers(k - .035, "R", tips=1); p.hold("sec", "R", out=.024, t0=k); p.look(0, lambda t: V(.1, 3.0, 2.6 + 1.6 * min(t / 2.2, 1)), .75, .25); p.look(k - .55, lambda t: K.sec_fall(t + T0["S25"])[0] if t < k else tip(t), .8, .3); p.look(e - .10, "cam", .8, .35); p.look(e + .75, lambda t: tip(t), .8, .3); p.face(0, "curious", "L"); p.face(k, "surprised", "L", .8); p.face(e - .1, "sad", "L", .8); p.face(e + .7, "amused", "L"); p.set(k - .4, chest=(0, -6, 0)); p.set(k + .5, chest=(0, 2, 0))
@camera("S25b")
def _(t): u = mv(t, "S25b"); return V(-.34 + .20 * u, -1.14 + .18 * u, 1.50 + .06 * u), V(.008, .5, 1.62), 44, 0
@act("S25b", T0["S25b"], T1["S25b"], set="clockhall", lights=RIM(1, 1.0, 1.0, .9, 1.4) + [BACK((0, 3.4, 3.4), (.2, .5, 1.5), 130, (1, .62, .46))], scale=.8, props=SECP)
def _(p, T, c):
    p.at = V(.16, .5, 0); p.yaw = -12; p.mocap(SWAY, [(0, 12.0), (4, 15.0)]); k = T(W("N25b", "even")); e = T(W("N25b", "one")); A = V(-.150, .07, 1.515); tip = lambda t: A + V(.012 * np.sin(t * 1.3), 0, .010 * np.sin(t * 1.9 + 1)) + V(-.03, -.05, .035) * float(s5(e - .30, e, t)); p.reach("R", 0, 9, tip, V(.16, -.26, .95), V(.42, -.90, .0)); p.hold("sec", "R", out=.024); p.look(0, lambda t: tip(t), .75); p.look(k - .2, "cam", .85); p.look(e - .25, lambda t: tip(t), .7); p.look(e + .45, "cam", .85); p.face(0, "curious", "R"); p.face(k - .2, "suspicious", "R"); p.face(e - .1, "amused", "R"); p.face(e + .4, "sarcastic", "R", 1.2); p.arm(0, "L", "pocket")
# ---------------------------------------------------------------- still here
@camera("S26")
def _(t): u = t - T0["S26"]; y = 8.0 + 1.06 * u; v = mv(t, "S26"); return V(-.92 + .52 * v, y - 2.9 + .35 * v, 1.28 + .42 * v), V(.10 - .05 * v, y + .6, 1.42), 30, -1.5 + 2 * v
@act("S26", T0["S26"], T1["S26"], set="corridor", lights=RIM(1, 1.1, 1.0, .9, .9), props=SECP, scale=.7)
def _(p, T, c): p.at = V(.10, 8.0, 0); p.yaw = 180; p.mocap(WALK, [(0, .55), (1, .55 + .98)]); b = T(W("N26", "Billions")); k = T(W("N26", "somehow")); e = T(W("N26", "here")); p.look(0, V(2.2, 11.5, 1.8), .7, .25); p.look(b - .1, V(-2.2, 16.0, 2.0), .7, .25); p.look(k - .15, V(2.2, 18.5, 1.9), .6, .2); p.look(e - .25, lambda t: V(.5, 40, 2.0), .5); p.face(0, "soft", "L"); p.face(k, "happy", "L"); p.shake(k + .2, .5); p.fingers(0, "R", tips=1); p.hold("sec", "R", out=.024)
# ---------------------------------------------------------------- he gives it back
@camera("S27")
def _(t): u = mv(t, "S27"); k = float(s5(K.FLICK + .10, LET - .02, t)); return V(-.46 + .22 * u, -1.28 + .18 * u, 1.36 - .16 * k), V(.10 - .14 * k, .95 + .2 * k, 1.58 + 1.50 * k), 37 - 5 * k, -1 + 2 * k
@act("S27", T0["S27"], T1["S27"] + .07, set="clockhall", lights=RIM(1, 1.0, 1.1, 1.0, 1.5) + [BACK((0, 3.4, 3.4), (.2, .7, 1.5), 150, (1, .62, .46))], props=SECP)
def _(p, T, c):
    p.at = V(.30, .72, 0); p.yaw = -24; p.mocap(SWAY, [(0, 6.0), (4, 9.0)]); k = T(K.FLICK); a = T(W("N27", "You")); A = V(-.13, .24, 1.44); dip = lambda t: V(0, -.01, -.075) * float(s5(k - .26, k - .05, t)) + V(.01, 0, .15) * float(s5(k - .05, k + .10, t)) - V(0, 0, .05) * float(s5(k + .12, k + .5, t)); tip = lambda t: A + dip(t) + V(0, 0, .008 * np.sin(t * 2)); p.reach("R", 0, 9, tip, V(-.16, -.30, .94), V(.24, -.93, -.24)); p.hold("sec", "R", out=.022, t1=k); p.fingers(k - .02, "R", point=.55, open=.45); p.curl("R", k - .02, (0, 0, 0, 0, -16), 9); p.arm(0, "L", "hang"); p.look(0, lambda t: tip(t), .7); p.look(a - .12, "cam", .85); p.look(k - .30, lambda t: tip(t), .7); fl = lambda t: K.sec_fly(t + T0["S27"]); p.look(k + .05, lambda t: fl(t), .9, .2); p.face(0, "soft", "L"); p.face(a, "amused", "L"); p.face(k + .1, "curious", "L"); p.nod(T(W("N27", "right")), .9); p.set(k, chest=(0, 4, 0)); p.set(k + .3, chest=(0, -6, 0), hips=(0, .02, 0))
@camera("S28")
def _(t): u = mv(t, "S28", e=.3); w = t - SNAP; return V(-.55 + .30 * u, -3.55 + .55 * u, .52 + .28 * u) + shake(t, .020 * np.exp(-max(w, 0) * 3.5) * (w > 0), 9), V(-.05, 1.1, 2.02 - .10 * u), 22.5, -2 + 3 * u
@act("S28", T0["S28"], T1["S28"], set="clockhall", lights=RIM(1, 1.1, 1.0, 1.2, 1.0) + [BACK((0, 3.4, 3.8), (.2, .6, 1.5), 420, (1, .60, .40), 2.2)], scale=.65)
def _(p, T, c): p.at = V(.62, .30, 0); p.yaw = 10; k = T(W("N28")); p.mocap(GEST, [(0, 32.9), (k, 33.6), (k + 2.2, 35.9)]); p.look(0, V(0, 1.2, 3.4), .6); p.look(k - .22, "cam", .8); p.look(k + .95, V(-.6, .6, 3.2), .8); p.face(0, "surprised", "L"); p.face(k, "happy", "L"); p.set(0, hips=(0, .03, -.05), chest=(0, -8, 0)); p.set(k - .1, hips=(0, 0, 0), chest=(0, 2, 0))
@camera("S29")
def _(t): u = mv(t, "S29"); return V(.10 + .06 * u, -1.10 + .36 * u, 1.66 - .02 * u), V(.21, .30, 1.665), 58 + 8 * u, 0
@act("S29", T0["S29"], T1["S29"] + .07, set="clockhall", lights=RIM(1, 1.1, 1.1, 1.05, 1.9) + [BACK((0, 3.4, 3.8), (.2, .6, 1.5), 300, (1, .60, .40), 2.2)], scale=.9, spp=16)
def _(p, T, c): p.at = V(.21, .30, 0); p.yaw = -6; p.mocap(SWAY, [(0, 14.0), (4, 17.0)]); h = T(W("N29", "humanity")); k = T(W("N29", "time")); e = T(E("N29")); p.look(0, V(-.9, -.2, 2.2), .55); p.look(.30, "cam", .9); p.face(0, "happy", "L"); p.face(.35, "amused", "L"); p.face(h, "suspicious", "L"); p.face(k - .1, "sarcastic", "L", 1.3); p.set(h - .1, chest=(0, 6, 0), hips=(0, -.04, 0), head=(0, 3, 0)); p.set(k, chest=(0, 10, 0), hips=(0, -.07, -.01), head=(0, 4, 6)); p.noblink += [(k - .2, e + 3)]; p.wink = [(e - .02, "L")]
if __name__ == "__main__":
    m = sys.argv[1]; N = list(ACTS) if len(sys.argv) < 3 or sys.argv[2] == "all" else sys.argv[2].split(",")
    if m == "list": [print(k, round(v["a"], 2), round(v["b"], 2), v["set"]) for k, v in ACTS.items()]; print("total", round(sum(v["b"] - v["a"] for v in ACTS.values()), 1), "s")
    elif m == "strip": strip(N, out=sys.argv[3] if len(sys.argv) > 3 else None)
    else:
        for k in N: sheet(k, *([int(sys.argv[3])] if len(sys.argv) > 3 else [])) if m == "look" else export(k)
