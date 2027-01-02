"""All performances of version 2. The body is led by recorded human movement; eyes, hands and weight act on the words."""
import sys; from actlib2 import *; import clockwork as CW, places as PL; from cues import *
CW.C.update(back=STEPB, push=PUSH0, fling=FLING, let=LET, snap=SNAP, loop=T0["S30"], end=T0["END"])
RIM = lambda k=1.0, blue=1.0, red=1.0, key=1.0, fill=1.0, kc=(1, .93, .90), bc=(.08, .27, 1.0), rc=(1, .05, .05): [dict(loc=(-1.45, 1.35, 2.55), look=(0, 0, 1.50), size=.5, e=330 * blue * k, col=bc), dict(loc=(-2.0, .50, 1.35), look=(0, 0, 1.25), size=.35, sy=1.4, e=85 * blue * k, col=bc), dict(loc=(1.6, 1.35, 2.1), look=(0, 0, 1.4), size=.5, e=120 * red * k, col=rc), dict(loc=(-1.25, -1.30, 3.15), look=(0, 0, 1.40), size=.45, e=66 * key * k, col=kc), dict(loc=(2.0, -2.3, 1.5), look=(0, 0, 1.3), size=1.4, e=6 * fill * k, col=(1, .70, .66))]
BACK = lambda loc, look, e, col, size=1.6: dict(loc=loc, look=look, size=size, e=e, col=col, follow=False)
CLIPS = set(f[:-4] for f in os.listdir(V2 + "/motion/raw")) if os.path.isdir(V2 + "/motion/raw") else set()
GEST, WAIT, LOOKA, SWAY, WALK, W2S = "Female1_D3_ConversationGestures", "Female1_D2_Wait", "Male1_A4_LookAround", "Male1_A2_Sway", "Male1_B3_Walk", "Male1_B2_WalkToStand"
def orbit(c, r, a, z): a = np.radians(a); return np.asarray(c, float) + V(np.sin(a) * r, -np.cos(a) * r, z)
def mv(t, n, *p, e=.55):
    """share 0..1 of a shot with a soft start and end, mixed with an even movement: the camera never stands still"""
    u = np.clip((t - T0[n]) / (T1[n] - T0[n]), 0, 1); return e * u * u * (3 - 2 * u) + (1 - e) * u
def shake(t, k, f=7.0): return k * V(np.sin(t * f * 6.1) + .5 * np.sin(t * f * 9.7 + 1), 0, np.sin(t * f * 7.3 + 2) + .5 * np.sin(t * f * 11.9))
def rod(p, ax, out, side="R", tilt=18, thumb=1):
    """a hand that holds a thin bar: p: place on the bar, ax: direction of the bar (towards the thumb), out: where the arm comes from -> wrist place, hand direction, palm"""
    a = nrm(V(*ax)) * thumb; h0 = nrm(V(*out) - a * (V(*out) @ a)); q = np.cross(a, h0) * (1 if side == "R" else -1); h = h0 * np.cos(np.radians(tilt)) + a * np.sin(np.radians(tilt)); return np.asarray(p, float) - h * .090 - q * .026, h, q
# ---------------------------------------------------------------- the clock: he stops the year
@camera("S02")
def _(t):
    u = mv(t, "S02"); a = np.radians(-36 + 27 * u); r = 2.95 - .40 * u; c = V(.30, .92, 1.50); return c + V(np.sin(a) * r, -np.cos(a) * r, -.14 + .10 * u), c + V(.0, 0, .02), 41, -1.0
@act("S02", T0["S02"], T1["S02"], set="clockhall", lights=RIM(1, .8, 1.1, 1.0, 1.5) + [dict(loc=(0, 3.4, 3.4), look=(.4, .8, 1.5), size=1.6, e=150, col=(1, .62, .46), follow=False)])
def _(p, T, c):
    p.at = V(.47, .84, 0); p.yaw = -48; p.mocap("Male1_A2_Sway", [(0, 1.0), (3.2, 4.2)]); L = .52; g = lambda t: CW.grip(t + T0["S02"], L)[0]
    def hold(t): th = np.radians(CW.second(t + T0["S02"])); return rod(g(t), (np.sin(th), 0, np.cos(th)), (-.90, .44, .0))
    _, h, q = hold(.5); p.lock("R", 0, 9, lambda t: hold(t)[0], h, q, fing=dict(fist=.72, grip=.28)); p.noblink += [(0, .5)]; p.face(0, "surprised", "R", .6); p.face(T(2.34), "amused", "R"); p.face(T(W("N01", "can")), "soft", "L", 1.1); p.face(T(W("N01", "second")), "amused", "L", 1.2)
    p.look(0, lambda t: g(t), .35); p.look(T(2.36), "cam", .8, .10); p.look(T(STEPB - .16), lambda t: g(t), .5); p.arm(T(2.36), "L", "stop", off=(.02, .06, -.13)); p.arm(T(W("N01", "can")) + .05, "L", "present", off=(.03, .02, .06)); p.arm(T(W("N01", "back")), "L", "count", off=(.02, -.02, -.04), fing=dict(pinch=.9, relaxed=.1)); p.set(T(2.3), hips=(-.02, 0, -.02), chest=(8, 3, -2)); p.set(T(W("N01", "go")), chest=(12, 5, 2)); p.nod(T(W("N01", "second")), .7)
# the hand arrives
@camera("S01b")
def _(t): u = mv(t, "S01b", e=.2); g = V(-.06, 1.03, 1.90); return g + V(-.52 + .16 * u, -1.05 + .22 * u, -.34 + .05 * u) + shake(t, .006 * np.exp(-max(t - CW.GRAB, 0) * 9) * (t > CW.GRAB), 9), g + V(.02, 0, .02), 50, 2.5 - 2 * u
@act("S01b", T0["S01b"], T1["S01b"] + .07, set="clockhall", lights=RIM(1, .9, 1.1, 1.0, 1.5) + [BACK((0, 3.4, 3.4), (.4, .8, 1.5), 150, (1, .62, .46))], spp=14)
def _(p, T, c):
    p.at = V(.47, .84, 0); p.yaw = -48; p.mocap(SWAY, [(0, .2), (1.0, 1.2)]); L = .52; G = T(CW.GRAB)
    def hold(t): f = max(t + T0["S01b"], CW.GRAB); th = np.radians(CW.second(f)); return rod(CW.grip(f, L)[0], (np.sin(th), 0, np.cos(th)), (-.90, .44, .0))
    _, h, q = hold(G); p.lock("R", G, 9, lambda t: hold(t)[0], h, q, fing=None, ease=.20); p.arm(0, "R", "reach", off=(.05, .0, -.10), fing=dict(open=1)); p.fingers(G - .02, "R", fist=.72, grip=.28); p.look(0, lambda t: CW.grip(CW.GRAB, L)[0], .4); p.face(0, "intense", "R")
# the second is not enough
@camera("S03")
def _(t): u = mv(t, "S03"); w = max(t - FLING, 0); return V(.95 - .55 * u, -1.72 + .30 * u, .72 + .22 * u) + shake(t, .007 * np.exp(-w * 3) * (w > 0)), V(.16 - .08 * u, 1.0, 1.50 + .05 * u), 33, 3 - 5 * u
@act("S03", T0["S03"], T1["S03"], set="clockhall", lights=RIM(1, .9, 1.2, 1.1, 2.2) + [BACK((0, 3.4, 3.4), (.4, .8, 1.5), 150, (1, .62, .46))])
def _(p, T, c):
    p.at = V(.47, .84, 0); p.yaw = -44; p.mocap(SWAY, [(0, 4.2), (3, 7.0)]); a0 = T0["S03"]; A, B = T(PUSH0), T(FLING)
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
def _(t): u = mv(t, "S05b"); return V(.92 - .55 * u, -2.35 + .15 * u, 1.72 + .34 * u), V(.02, .30, 1.06 + .10 * u), 33, -1.5 + 1.5 * u
@act("S05b", T0["S05b"], T1["S05b"], set="warroom", lights=RIM(1, .9, 1.0, .30, 1.0) + [BACK((0, 0, 2.9), (0, 1.1, 1.3), 120, (1, .84, .68), 1.7), BACK((0, -.1, 1.0), (0, 1.1, 1.5), 16, (.42, .62, 1), 1.6)])
def _(p, T, c):
    d = PL.terrain("caracas").hgt / 2 + .07; p.at = V(0, d + .36, 0); p.yaw = 0; p.mocap(SWAY, [(0, 9.0), (4, 12.0)]); [p.lock(s, 0, 9, V(x * .40, d + .075, PL.TOP + .085), V(x * .30, -.93, -.18), V(0, -.10, -1), fing=dict(grip=.30, relaxed=.70)) for s, x in (("L", 1), ("R", -1))]; p.set(0, hips=(0, -.04, -.05), hips_r=(0, 12, 0), chest=(0, 24, 0)); r = T(W("N05", "fly")); p.look(0, lambda t: V(.0, .15, .96), .7); p.look(r - .10, lambda t: V(.06, .45, 1.05) + V(.0, .5, .55) * float(s5(r, r + 1.3, t)), .75); p.look(r + 1.15, "cam", .7); p.set(r + .9, hips=(0, -.02, -.03), hips_r=(0, 8, 0), chest=(4, 15, 2)); p.face(0, "serious"); p.face(r + 1.2, "concerned", "L")
@camera("S06")
def _(t): u = mv(t, "S06"); return V(.42 - .20 * u, -3.05 + .35 * u, 2.12 - .12 * u), V(-.10, .0, 1.02), 32, 1 - u
@act("S06", T0["S06"], T1["S06"], set="warroom", lights=RIM(1, 1.1, 1.4, .35, .8) + [BACK((0, 0, 2.9), (-.3, -1.2, 1.3), 120, (1, .84, .68), 1.7)])
def _(p, T, c):
    p.at = V(-.34, -1.34, 0); p.yaw = 176; p.mocap(GEST, [(0, 21.6), (3, 24.4)]); k = T(W("N06a", "strike")); M = PL.terrain("hormuz"); g = M.at(56.3, 27.3, .30); p.arm(0, "L", "hang"); p.arm(k - .25, "R", "point_side", off=(-.10, -.10, -.10)); p.set(k - .3, chest=(6, 9, 0), hips=(0, -.03, -.01)); p.look(0, lambda t: M.at(55.6, 26.9), .7); p.look(k - .3, lambda t: M.at(56.6, 27.2), .8); p.face(0, "serious")
@camera("S06c")
def _(t): u = mv(t, "S06c"); g = PL.terrain("hormuz").at(56.40, 26.45); return g + V(.30 - .20 * u, -.98 - .08 * u, .36 + .08 * u), g + V(-.06, .22, .19 + .05 * u), 36, -2 + 2 * u
@act("S06c", T0["S06c"], T1["S06c"], set="warroom", lights=RIM(1, 1.0, 1.3, .40, 1.2) + [BACK((0, 0, 2.9), (0, .8, 1.3), 120, (1, .84, .68), 1.7), BACK((0, -.4, 1.05), (0, .9, 1.5), 15, (1, .80, .62), 1.2)], spp=14)
def _(p, T, c):
    M = PL.terrain("hormuz"); d = M.hgt / 2 + .07; p.at = V(-.14, d + .32, 0); p.yaw = -4; p.mocap(SWAY, [(0, 2.0), (4, 5.0)]); g = M.at(56.42, 26.52); w = T(W("N06b", "gap")); f = T(W("N06b", "fifth")); up_ = lambda t: .034 * (1 - float(s5(w - .30, w, t))) + .10 * float(s5(f - .1, f + .55, t)); h = nrm(V(.24, -.52, -.82)); q = nrm(V(.40, -.70, .55)); q = nrm(q - h * (q @ h)); p.lock("R", 0, 9, lambda t: g + V(0, 0, .012 + up_(t)) - h * .172 - q * .012, h, q, fing=dict(open=.45, pinch=.55)); p.fingers(w - .25, "R", pinch=1.0)
    p.lock("L", 0, 9, V(.34, d + .075, PL.TOP + .085), V(.2, -.95, -.18), V(0, -.10, -1), fing=dict(grip=.30, relaxed=.70)); p.set(0, hips=(0, -.06, -.06), hips_r=(0, 32, 0), chest=(14, 46, 4)); p.look(0, lambda t: g, .8); p.look(f - .25, "cam", .6); p.face(0, "serious", "L"); p.face(f - .2, "suspicious", "L")
@camera("S07")
def _(t): u = mv(t, "S07"); return V(-1.55 + .35 * u, -2.9 + .2 * u, .86 + .12 * u), V(.34, .2, 1.62), 27, -3 + 2 * u
@act("S07", T0["S07"], T1["S07"], set="warroom", lights=RIM(1, .8, 1.6, .40, 1.2) + [BACK((0, 0, 2.9), (.9, .9, 1.3), 110, (1, .84, .68), 1.7)], scale=.7)
def _(p, T, c): p.at = V(1.22, .30, 0); p.yaw = -52; p.mocap(SWAY, [(0, 6.0), (4, 9.4)]); p.arm(0, "L", "fold_over"); p.arm(0, "R", "fold_under"); p.look(0, V(0, 0, 2.0), .8); k = T(W("N07", "history")); p.look(k + .1, "cam", .8); p.face(0, "concerned", "L"); p.face(k + .1, "deadpan", "L")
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
    p.look(0, V(0, 6.0, 1.55), .7); p.look(T(W("N08b", "one")) - .1, "cam", .75); p.look(a - .15, V(0, 6.0, 1.55), .7); p.look(b - .15, "cam", .8); p.face(0, "amused", "L"); p.face(a, "curious", "R"); p.face(b - .1, "happy", "L"); p.set(a, chest=(0, 3, 0)); p.set(b, chest=(0, -3, 0), hips=(0, .02, 0))
@camera("S08c")
def _(t): u = mv(t, "S08c"); return V(-.60 + .18 * u, 7.05 - .10 * u, 1.78), V(.04, 5.1, 1.76), 42, 0
@act("S08c", T0["S08c"], T1["S08c"], set="unhall", lights=RIM(1, 1.1, 1.0, 1.2, 1.4, bc=(.25, .45, 1)))
def _(p, T, c): p.at = V(0, 5.1, .2); p.yaw = 178; k = T(W("N08c", "four")); p.mocap(GEST, [(0, 28.2), (k + .55, 29.7), (k + 2.2, 31.9)]); p.look(0, "cam", .6); p.face(0, "deadpan", "L"); p.face(k + .05, "sarcastic", "L"); p.look(T(W("N08c", end=True)) + .05, V(1.5, 6.4, 1.6), .6); p.blink(T(W("N08c", "years")), 1.3)
# ---------------------------------------------------------------- the Moon
@camera("S09c")
def _(t): u = mv(t, "S09c"); return V(1.55 - .75 * u, -2.5 + .25 * u, .95 + .12 * u), V(.02 - .1 * u, 1.2, 1.16 + .04 * u), 33, 1 - 2 * u
@act("S09c", T0["S09c"], T1["S09c"], set="moon", lights=[dict(loc=(-6.5, 2.4, 2.9), look=(0, 0, 1.0), size=.30, e=2600, col=(1, .97, .92)), dict(loc=(1.2, 3.2, 3.2), look=(0, 0, 1.2), size=1.0, e=120, col=(.30, .52, 1)), dict(loc=(1.5, -2.8, .6), look=(0, 0, .9), size=1.6, e=14, col=(.75, .78, .85)), dict(loc=(2.2, .8, 2.2), look=(0, 0, 1.3), size=.4, e=40, col=(1, .05, .05))], world=(.002, .002, .003))
def _(p, T, c):
    p.at = V(0, .02, 0); p.yaw = 150; p.mocap(SWAY, [(0, 3.0), (5, 7.0)]); p.set(0, hips=(0, .16, -.445), hips_r=(0, -6, 0), chest=(0, 12, 0)); k = T(W("N09b", "understand")); s = T(W("N09b", "started")); p.seat = True
    p.arm(0, "L", "knee", off=(.03, .0, -.33)); p.arm(0, "R", "knee", off=(.03, .0, -.33)); p.look(0, V(-7, 40, 16), .8); p.look(s - .2, "cam", .85, .25); p.look(k + .75, V(-7, 40, 16), .8); p.face(0, "soft", "L"); p.face(s, "amused", "R"); p.face(k, "sarcastic", "R"); p.arm(k - .1, "R", "present", off=(.06, .02, -.16)); p.arm(k + .75, "R", "knee", off=(.03, .0, -.33))
# ---------------------------------------------------------------- the proof, and a computer that is worried
@camera("S10b")
def _(t): u = mv(t, "S10b"); return V(.85 - .55 * u, -12.0 + .5 * u, 1.05 + 1.15 * u), V(-.10, -6.0, 2.55 + .35 * u), 25, 1 - 2 * u
@act("S10b", T0["S10b"], T1["S10b"], set="cathedral", lights=RIM(1, 1.5, 1.0, .8, .7, bc=(.16, .36, 1)) + [BACK((0, -4, 5), (0, -9.5, 1.4), 260, (.36, .52, 1), 2.4)], scale=.7)
def _(p, T, c): p.at = V(-.22, -9.4, .03); p.yaw = 172; k = T(W("N10b", "no")); p.mocap(LOOKA, [(0, 1.2), (5, 6.2)]); p.look(0, lambda t: V(-3.4 + 1.2 * t, 2, 5.5), .75); p.look(k - .25, V(1.9, -12.3, 1.9), .9, .35); p.look(T(W("N10b", "understands")) + .15, V(-3.0, 2, 4.5), .7); p.face(0, "surprised", "R", .7); p.face(k - .1, "concerned", "R"); p.arm(k - .15, "R", "offer", off=(.02, .0, -.06)); p.free(T(W("N10b", "understands")) + .2, "R")
@camera("S11")
def _(t): u = mv(t, "S11", e=.35); return V(-.42 + .20 * u, -1.72 + .46 * u, 1.55 + .06 * u), V(.015, 0, 1.64 + .025 * u), 44 + 5 * u, .8 - .8 * u
@act("S11", T0["S11"], T1["S11"], set="servers", lights=RIM(1, 1.2, 1.0, 1.0, 1.5, bc=(.16, .42, 1)), scale=.8)
def _(p, T, c):
    p.at = V(0, 0, 0); p.yaw = -5; p.mocap(GEST, [(0, 44.6), (5, 48.9)]); a, b, e = (T(W("N11", x)) for x in ("even", "lives", "concerning")); p.look(0, V(-.5, -1.6, 1.15), .7); p.look(a - .15, "cam", .8); p.look(b + .25, V(1.2, 1.5, 1.5), .55); p.look(T(W("N11", "I")) - .05, "cam", .85); p.face(0, "suspicious", "L"); p.face(a, "deadpan", "L"); p.face(b, "sarcastic", "L"); p.face(e - .15, "concerned", "L")
    p.arm(b - .12, "R", "salute", off=(.02, -.04, -.035), fing=dict(point=1)); p.free(T(W("N11", "computer", end=True)) + .05, "R"); p.beat(b + .12, .5); p.beat(b + .42, .5); p.nod(e + .1, .6); p.set(e - .1, chest=(0, 5, 0), head=(3, 2, 5))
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
    p.at = V(0, 36, 0); p.yaw = -8; p.mocap(GEST, [(0, 44.2), (3.4, 47.6)]); k = T(W("N13", "football")) + .16; a = T0["S13"]; h = nrm(V(.02, -.10, 1)); q = nrm(V(-.45, -.9, 0)); q = nrm(q - h * (q @ h)); p.lock("L", 0, k + .10, lambda t: ballat(t + a) - V(0, 0, BALL_R + .012) - h * .190 if t < k else ballat(k + a) - V(0, 0, BALL_R + .012) - h * (.190 - .06 * float(s5(k, k + .12, t))), h, q, fing=dict(point=1)); p.look(0, lambda t: ballat(t + a), .7); p.look(T(W("N13", "planet")) - .2, "cam", .75); p.look(k - .28, lambda t: ballat(t + a), .7); p.face(0, "curious", "L"); p.face(T(W("N13", "planet")), "amused", "L"); p.arm(0, "R", "pocket"); p.arm(k + .10, "L", "release", off=(.03, .05, .08))
# ---------------------------------------------------------------- the song
@camera("S14")
def _(t): u = mv(t, "S14", e=.3); return orbit((0, 1.1, 1.0), 4.1 - .5 * u, -26 + 44 * u, -.38 + .2 * u), V(0, 1.1, 1.72), 27, 4 - 8 * u
@act("S14", T0["S14"], T1["S14"], set="concert", lights=RIM(1, 1.3, 1.5, 1.2, 1.0, bc=(.20, .42, 1), rc=(1, .04, .16)) + [BACK((0, 6.5, 4), (0, 1, 1.2), 420, (1, .22, .40), 3)], scale=.65)
def _(p, T, c): p.at = V(0, 1.1, 0); p.yaw = 0; p.mocap("Male2_D9_Victory" if "Male2_D9_Victory" in CLIPS else GEST, [(0, .4), (3, 3.4)]); p.look(0, "cam", .5); p.face(0, "happy", "L")
@camera("S14b")
def _(t): u = mv(t, "S14b"); return V(.62 - .30 * u, -.52 + .10 * u, 1.50 + .08 * u), V(.02, 1.1, 1.60), 46, -2 + 2 * u
@act("S14b", T0["S14b"], T1["S14b"], set="concert", lights=RIM(1, 1.3, 1.4, 1.1, 1.3, bc=(.20, .42, 1), rc=(1, .04, .16)))
def _(p, T, c): p.at = V(0, 1.1, 0); p.yaw = 8; p.mocap(GEST, [(0, 20.6), (1.2, 21.9), (3.4, 24.3)]); k = T(W("N14b", "strangest")); p.look(0, V(-1.2, -.2, 1.9), .55); p.look(T(W("N14b", "somehow")) - .15, "cam", .8); p.face(0, "amused", "L"); p.face(k - .15, "suspicious", "L"); p.face(T(W("N14b", "year")), "deadpan", "L"); p.set(k - .2, chest=(0, 9, 0), hips=(0, -.05, -.02)); p.arm(k - .35, "R", "count", off=(-.02, .02, .02)); p.free(T(W("N14b", "year")) + .1, "R"); p.shake(T(W("N14b", "wasn't")), .7)
# ---------------------------------------------------------------- where only machines talk
@camera("S15")
def _(t): u = mv(t, "S15"); return V(.55 - .95 * u, -1.15 + .18 * u, 1.46 + .10 * u), V(-.02, 1.9, 1.58), 32, 1 - 2 * u
@act("S15", T0["S15"], T1["S15"], set="servers", lights=RIM(1, 1.3, .9, .6, 1.0, bc=(.16, .42, 1)) + [dict(loc=(0, -1.4, 1.7), look=(0, 0, 1.55), size=1.3, e=34, col=(.55, .74, 1))])
def _(p, T, c): p.at = V(0, 2.0, 0); p.yaw = 0; p.mocap(GEST, [(0, 25.0), (3.0, 27.9), (5, 29.0)]); h = T(W("N15", "humans")); p.look(0, lambda t: V(-.5 + .25 * np.sin(t * 2.2), .6, 1.9 - .16 * (t % 1.3)), .7); p.look(h - .1, "cam", .8); p.look(h + .9, V(.5, .5, 1.5), .6); p.face(0, "curious", "L"); p.face(T(W("N15", "AIs")), "suspicious", "R"); p.face(h, "surprised", "L", .6)
@camera("S15b")
def _(t): u = mv(t, "S15b"); return V(-.16 + .06 * u, .62 + .08 * u, 1.66), V(.0, 2.0, 1.66), 50, 0
@act("S15b", T0["S15b"], T1["S15b"], set="servers", lights=RIM(1, 1.3, .9, .9, 1.4, bc=(.16, .42, 1)), scale=.8)
def _(p, T, c): p.at = V(0, 2.0, 0); p.yaw = 0; p.mocap(SWAY, [(0, 7.0), (2, 8.6)]); k = T(W("N15", "No")); p.arm(0, "R", "count", off=(.0, -.01, .0)); p.inhale(max(k - .42, .02)); p.look(0, "cam", .85); p.look(k + .62, V(1.1, .6, 1.5), .8); p.face(0, "curious", "L"); p.face(k - .10, "deadpan", "L"); p.arm(k + .22, "R", "hang"); p.blink(k + .30, 1.5); p.set(k, head=(0, 2, 0))
# ---------------------------------------------------------------- four billion dollars
@camera("S16")
def _(t): u = mv(t, "S16", e=.4); j = sum(.011 * np.exp(-max(t - x, 0) * 8) * (t > x) for x in DROP); return V(-1.25 + .85 * u, -4.05 + .55 * u, .78 + .55 * u) + shake(t, j, 8), V(.18, .2, 1.16 + .06 * u), 26, 2.5 - 2.5 * u
DROP = [W("N16", "GTA") - .05 + i * .20 for i in range(3)] + [W("N16", "four") - .02, W("N16", "billion") - .02, W("N16", "dollars") - .02, W("N16", "One") + .0]
@act("S16", T0["S16"], T1["S16"], set="vault", lights=RIM(1, 1.0, 1.0, 1.2, 1.5), scale=.7)
def _(p, T, c):
    p.at = V(1.36, .05, 0); p.yaw = -26; k = T(W("N16", "billion")); d = T(W("N16", "One")); p.mocap(SWAY, [(0, 3.0), (5, 8.0)]); p.look(0, "cam", .6); [p.look(T(x) + .02, V(-.5 + .25 * i, 0, 1.2), .6) for i, x in enumerate(DROP[:1])]; p.look(k - .2, V(.1, 0, 1.0), .6); p.look(d - .15, "cam", .85); p.face(0, "neutral"); p.face(T(DROP[0]), "surprised", "R"); p.face(k, "surprised", "R"); p.face(d, "sarcastic", "R"); p.arm(0, "L", "hang"); p.arm(T(DROP[0]), "LR", "stop", off=(-.02, .12, -.10)); p.arm(T(DROP[0]) + .9, "LR", "hang"); p.lock("R", d - .55, 9, V(.93, -.02, 1.415), nrm(V(-.75, -.60, -.12)), V(.05, -.05, -1), fing=dict(relaxed=.8, flat=.2), ease=.35); p.set(d - .5, hips=(-.06, 0, -.02), chest=(-6, 2, 8))
# ---------------------------------------------------------------- India
def india(t):
    """longitude in the middle of the globe: he spins it, his finger stops it"""
    k = W("N17", "India") + .02; u = np.maximum(k - np.asarray(t, float), 0); return 74 - 620 * u ** 1.55
@camera("S17")
def _(t): u = mv(t, "S17"); return V(.35 - .25 * u, -3.55 + .45 * u, 1.38 + .22 * u), V(-.18 + .08 * u, .9, 1.78), 32, -1 + u
@act("S17", T0["S17"], T1["S17"], set="globe", lights=RIM(1, 1.1, .9, 1.25, 1.2))
def _(p, T, c):
    p.at = V(-.92, -.34, 0); p.yaw = 38; p.mocap(SWAY, [(0, 2.0), (4, 5.4)]); k = T(W("N17", "India")); g = PL.GL_O + PL.sph(76.5, 21.5, PL.GL_R, spin=74, tilt=12); n = nrm(g - PL.GL_O); h = nrm(V(.80, .46, .10)); q = nrm(V(-.15, .30, -.95)); q = nrm(q - h * (q @ h)); sw = lambda t: V(.34 * max(0, 1 - t / max(k, .1)) - .0, -.04, .02 + .05 * np.sin(np.pi * np.clip(t / max(k, .1), 0, 1))); p.lock("L", 0, k + 1.0, lambda t: g + n * .006 - h * .178 + sw(t) * (t < k), h, q, fing=dict(point=1)); p.look(0, lambda t: g, .7); p.look(k + .12, "cam", .8); p.face(0, "curious", "L"); p.face(k, "happy", "L", .8); p.arm(k + 1.0, "L", "present", off=(.06, .0, .02)); p.arm(0, "R", "hang"); p.set(0, chest=(8, 4, 0))
# ---------------------------------------------------------------- cricket
CATCH = W("N18", "No") + .30
def crick(t):
    """the ball comes down into his hands"""
    u = float(t) - CATCH; return V(.06, -38.38, 2.02) + (V(.25, 4.2, 3.9) * max(-u, 0) + V(0, 0, 4.9) * max(-u, 0) ** 2 * -.9 if u < 0 else V(0, 0, 0))
@camera("S18b")
def _(t): u = mv(t, "S18b"); return V(-.95 + .55 * u, -40.55 + .15 * u, .92 + .42 * u), V(.02, -38.0, 1.60), 32, -2 + 2 * u
@act("S18b", T0["S18b"], T1["S18b"], set="cricket", lights=RIM(1, 1.1, .6, 1.3, 2.0, kc=(.92, .96, 1)) + [BACK((2, -30, 7), (0, -38, 1.3), 1500, (.80, .90, 1), 1.2)])
def _(p, T, c):
    p.at = V(0, -38.1, 0); p.yaw = 6; p.mocap(SWAY, [(0, 4.0), (3, 6.6)]); k = T(CATCH); a = T0["S18b"]; f = lambda s: (lambda t: V(s * .050, -38.38, 2.02 - .075) + V(s * .01, .02, .0) + V(0, -.02, -.42) * float(s5(k, k + .34, t)) + V(0, -.10, 0) * float(s5(k + .3, k + .8, t)) - V(s * .10, .03, .10))
    for s, x in (("L", 1), ("R", -1)): p.lock(s, 0, 9, f(x), nrm(V(-x * .30, -.35, .88)), nrm(V(-x * .55, -.30, .55)), fing=dict(claw=.6, open=.4))
    p.look(0, lambda t: crick(t + a), .85); p.look(k + .35, "cam", .85); p.face(0, "intense", "L", .7); p.face(k + .05, "surprised", "L"); p.face(k + .42, "happy", "L"); p.set(k, hips=(0, 0, -.06), chest=(0, 6, 0)); p.set(k + .35, hips=(0, 0, 0), chest=(0, 1, 0))
@camera("S18c")
def _(t): u = mv(t, "S18c"); return orbit((0, -38.1, 1.55), 2.25 - .2 * u, 24 - 40 * u, -.20), V(0, -38.1, 1.66), 37, 0
@act("S18c", T0["S18c"], T1["S18c"], set="cricket", lights=RIM(1, 1.1, .6, 1.3, 2.0, kc=(.92, .96, 1)) + [BACK((2, -30, 7), (0, -38, 1.3), 1500, (.80, .90, 1), 1.2)])
def _(p, T, c): p.at = V(0, -38.1, 0); p.yaw = 4; p.mocap(GEST, [(0, 46.0), (3, 49.0)]); k = T(W("N18", "three")); p.arm(0, "L", "hold", off=(.05, .10, -.12)); p.arm(k - .55, "R", "stop", off=(.02, .07, .10)); p.fingers(k - .55, "R", open=.9); p.curl("R", k - .55, (0, 0, 0, 78, 46), 6); p.look(0, "cam", .8); p.look(k - .05, V(-.45, -38.9, 2.1), .5); p.look(k + .45, "cam", .8); p.face(0, "amused", "R"); p.face(k, "happy", "R")
if __name__ == "__main__":
    m = sys.argv[1]; N = list(ACTS) if len(sys.argv) < 3 or sys.argv[2] == "all" else sys.argv[2].split(",")
    if m == "list": [print(k, round(v["a"], 2), round(v["b"], 2), v["set"]) for k, v in ACTS.items()]; print("total", round(sum(v["b"] - v["a"] for v in ACTS.values()), 1), "s")
    elif m == "strip": strip(N, out=sys.argv[3] if len(sys.argv) > 3 else None)
    else:
        for k in N: sheet(k, *([int(sys.argv[3])] if len(sys.argv) > 3 else [])) if m == "look" else export(k)
