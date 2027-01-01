"""Everything NEXUS does in episode 001: one short scene per entry, with its own camera, written against the spoken words.
usage: acts.py list | preview <name|all> | export <name|all> [scale] [spp]
preview: contact sheet (previews/work/act_<name>.jpg); export: renders/perf/<name>.npz + job file for nexus_render.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from film import *; from perform import Perf; import skel as S
from cam import Cam, nrm
def V(*a): return np.array(a, float)
ACTS = {}
def act(name, a, b, rig="film", scale=.75, spp=12, **o):
    def go(c): ACTS[name] = dict(name=name, a=a, b=b, rig=rig, scale=scale, spp=spp, make=c, **o); return c
    return go
CAMS = {}
def camera(name):
    def go(f): CAMS[name] = f; return f
    return go
def mix(a, b, e): return np.asarray(a, float) * (1 - e) + np.asarray(b, float) * e
def zt(t, a, b): return float(np.clip((t - a) / (b - a), 0, 1))
def hand_on(p, hdir, palm, along=.098, out=.030):
    """wrist place so that the middle of the closed hand is at p"""
    h, q = nrm(V(*hdir)), nrm(V(*palm)); q = nrm(q - h * (q @ h)); return np.asarray(p, float) - h * along - q * out
# ------------------------------------------------------------------ the year clock and its second hand
YC, ZC, RC = .25, 1.27, 1.25; BY = YC - .091 * RC; RHO = .50
T1 = W("N01") - .20; T2 = W("N02") - .28; PUSH = W("N02", "slightly") + .05; LET = PUSH + .46; T3 = W("N03") - .30; T4 = W("N04") - .28; HIT = E("N04") + .06; T5 = W("N05") - .32; TG = FREEZE - .44
def sec_at(t): return -24 + 6 * sum(sp(t - c, 5.5, .50) for c in COUNT[:3]) + 1.0 * sm(2.2, FREEZE, t)
SEC0 = -24 + 18 + 1.0
def bar(t):
    """angle of the red second hand in the opening: ticks, is caught, is pushed backwards"""
    if t < FREEZE: return sec_at(t)
    x = t - FREEZE; r = -1.5 * math.exp(-x * 9) * math.sin(x * 38); return SEC0 + r - 46 * u(PUSH, LET + .10, t)
def on_bar(an, rho=RHO): a = math.radians(an); return V(rho * math.sin(a), BY, ZC + rho * math.cos(a))
def bar_prop(p, an):
    """the red hand as a solid object: loc and rotation for every frame"""
    n = len(an); a = np.radians(an) / 2; return {"prop|bar|loc": np.tile(V(0, BY, ZC), (n, 1)), "prop|bar|q": np.c_[np.cos(a), 0 * a, np.sin(a), 0 * a]}
BAR = {"bar": dict(kind="box", size=(.022, .012, 1.40), center=(0, 0, .425), col=(.8, .01, .015), emit=2.3, ecol=(1, .012, .020), bevel=.003)}
def grip(p, side, an, t0=-1, t1=99, ease=.14, rho=RHO, fing=None):
    """the hand holds the second hand: thumb up, fingers around it"""
    f = an if callable(an) else (lambda t: an); rad = lambda t: V(math.sin(math.radians(f(t))), 0, math.cos(math.radians(f(t)))); g = 1 if side == "L" else -1
    hd = lambda t: nrm(V(g, .12, .12) + rad(t) * .0 - rad(t) * (V(g, .12, .12) @ rad(t)) * .7); pa = lambda t: V(.0, -1, -.10)
    return p.lock(side, t0, t1, lambda t: hand_on(on_bar(f(t), rho), hd(t), pa(t)), hd, pa, fing=fing or dict(grip=.52, fist=.48), ease=ease)
@camera("S01b")
def _(t): z = zt(t, TG, T1); B = on_bar(SEC0, .60); return B + V(-.42 + .10 * z, -1.02 + .12 * z, .05), B + V(.05, 0, -.03), 52
@act("S01b", TG, T1, "clock", props=BAR)
def _(p, L, cam):
    """a black hand closes around the second hand"""
    p.at[:] = V(.44, .02, 0); p.yaw = -6; g = L(FREEZE); p.arm(0, "R", "reach", off=(.02, .05, .10)); p.key("elbow.R", 0, nrm(V(.55, -.55, -1))); p.arm(0, "L", "down"); hd = nrm(V(-1, .12, .10)); pa = V(0, -1, -.1); far = lambda t: hand_on(on_bar(SEC0, .60), hd, pa) + V(.30, -.10, -.06) * (1 - u(0, g - .03, t)) ** 1.0 + V(.008, 0, 0) * math.exp(-max(t - g, 0) * 12) * (t > g)
    p.lock("R", -1, 99, far, hd, pa); p.fingers(0, "R", open=1); p.key("fing.R", g - .10, [dict(grip=.45, fist=.55).get(x, 0) for x in S.REST], 9.0, .8); p.look(0, on_bar(SEC0, .6)); return bar_prop(p, np.array([bar(t) for t in p.film]))
@camera("S02")
def _(t): z = zt(t, T1, T3); e = float(s5(0, 1, z * 1.15)); return V(-.34 + .62 * z, -3.55 + .55 * e, 1.40 + .10 * e), V(.14 + .05 * e, 0, 1.43 + .06 * e), 45
CAMS["S03"] = lambda t: (lambda c, d: (mix(c[0], V(0, YC - .35, ZC), d), mix(c[1], V(0, YC + 1, ZC), d), c[2] - 14 * d))(CAMS["S02"](t), u(T3 - .55, T3 + .10, t))
def _hold(p): p.at[:] = V(.46, .0, 0); p.yaw = -7; p.arm(0, "L", "pocket"); p.set(0, hips=(.012, 0, -.014), hips_r=(3, 0, -2), chest=(5, 2, 2))
@act("S02", T1, T2, "clock", props=BAR)
def _(p, L, cam):
    _hold(p); grip(p, "R", lambda t: bar(t + T1)); a = L(W("N01")); p.look(0, lambda t: on_bar(SEC0) + V(.15, 0, .1), .5, .1); p.look(a - .10, "cam", .80, .15); p.face(0, "neutral"); p.face(a - .02, "deadpan"); p.beat(a + .05, .8); p.face(L(W("N01", "go")), "suspicious", side="L"); p.set(L(W("N01", "can")), head=(3, 2, 9)); p.beat(L(W("N01", "back")), .7); p.blink(a - .12); return bar_prop(p, np.array([bar(t) for t in p.film]))
@act("S03", T2, T3 - .18, "clock", props=BAR)
def _(p, L, cam):
    _hold(p); g, l = L(PUSH), L(LET); grip(p, "R", lambda t: bar(t + T2), -1, l, .10); a = L(W("N02")); p.look(0, "cam", .8, .15); p.set(0, head=(3, 2, 9)); p.face(0, "suspicious", side="L"); p.look(a + .08, lambda t: on_bar(bar(t + T2)), .75, .2); p.face(a + .05, "curious"); p.beat(a + .10, .9); p.set(g - .22, chest=(-4, 2, 3)); p.set(g, chest=(18, 4, -5), hips_r=(8, 0, 2), f=3.0); p.arm(l + .02, "R", "swipe_out", off=(.05, .0, .12), f=3.6); p.arm(l + .62, "R", "offer", off=(0, 0, -.02)); p.set(l + .30, chest=(4, 0, 2), hips_r=(2, 0, -2)); p.look(l + .28, "cam", .85, .2); p.face(l + .30, "amused", side="L"); p.beat(L(W("N02", "second")), .8); p.blink(l + .25)
    on = np.array([t < LET + .02 for t in p.film], float); return {**bar_prop(p, np.array([bar(t) for t in p.film])), "prop|bar|on": np.maximum(on, .001)}
# ------------------------------------------------------------------ the walk through the year
@camera("S05")
def _(t): z = zt(t, T4, T5); return V(.16 - .30 * z, -4.45 - .15 * z, 1.18), V(0, 0, 1.56), 42
@act("S05", T4, T5, "walk")
def _(p, L, cam):
    f, h = L(W("N04", "forgotten")), L(HIT); stop = h - .25; p.at[:] = V(0, 0, 0); p.walk(-.9, stop, (.0, 4.15), (.02, .02), .70); p.look(0, lambda t: V(-1.4, 1.6, 1.7), .6, .10); p.look(L(W("N04", "chances")), "cam", .85, .10); p.face(0, "neutral"); p.face(L(W("N04", "chances")), "curious"); p.face(f - .05, "amused", side="R"); p.beat(L(W("N04", "already")), .8)
    p.arm(f - .30, "L", "swipe_in", off=(.05, 0, .04), f=3.4); p.arm(f + .04, "L", "swipe_out", off=(.02, 0, .02), f=4.0); p.arm(f + .55, "L", "down", f=2.2); p.beat(f + .05, 1.0); p.arm(h - .05, "LR", "wide", off=(-.02, 0, -.10), f=3.0); p.set(h - .05, chest=(0, -3, 0), head=(0, -3, 0)); p.face(h, "amused", side="L"); p.arm(h + .95, "LR", "hang", f=1.8); p.set(h + .9, chest=(0, 1, 0), head=(0, 1, 4)); p.blink(h + .5)
# ------------------------------------------------------------------ the strait of Hormuz on the table
T6 = W("N06") - .40; T6b = W("N06", "one") - .30; T7 = W("N07") - .25; T8 = W("N08") - .40; T8b = W("N08", "it") - .28; T9 = W("N09") - .30
TABLE = V(0, -.50, .90); TW = 1.40; GAPP = V(-.043, -.459, .922)
@camera("S07")
def _(t): z = zt(t, T6b, T7); return V(.34 - .46 * z, -2.75 + .16 * z, 1.92 - .04 * z), V(-.01, -.22, 1.255), 42
@act("S07", T6b, T7, "table", props={"table": dict(kind="box", size=(1.46, 1.02, .04), center=(0, 0, -.028), holdout=True)})
def _(p, L, cam):
    n, f, e = L(W("N06", "narrow")), L(W("N06", "fifth")), L(W("N06", "world")); p.at[:] = V(.04, .17, 0); p.stance = .17; p.set(0, hips=(0, .05, -.03), chest=(2, 17, 0), head=(0, 4, 0)); d = nrm(V(.30, -.50, -.82)); pa = nrm(V(.80, .30, .10)); tip = GAPP + V(-.015, 0, .012)
    p.lock("R", -1, f + .10, lambda t: tip + V(-.035, .03, .055) * (1 - u(n - .25, n + .05, t)) - d * .205 - pa * .012, d, pa); p.fingers(0, "R", claw=1); p.key("fing.R", n - .10, [dict(pinch=1).get(x, 0) for x in S.REST], 5.0, .8); hd = nrm(V(.05, -.86, -.10)); p.lock("L", -1, 99, V(.42, -.27, .945), hd, V(0, 0, -1)); p.fingers(0, "L", flat=.7, open=.3); p.look(0, GAPP, .75, .05); p.face(0, "serious"); p.beat(n + .02, 1.0)
    p.look(f - .12, "cam", .8, .10); p.set(f - .10, chest=(3, 10, 0), head=(0, 2, 0)); p.arm(f + .08, "R", "offer", off=(-.03, -.02, .02), f=2.8); p.beat(f + .05, 1.0); p.beat(e, .6); p.face(f, "intense"); p.blink(f - .15); z = np.tile(TABLE, (p.n, 1)); return {"prop|table|loc": z, "prop|table|q": np.tile(V(1, 0, 0, 0), (p.n, 1))}
@camera("S08")
def _(t): z = zt(t, T8b, T9); return V(-.30 + .10 * z, -2.45 + .14 * z, 1.60), V(.0, 0, 1.50), 50
@act("S08", T8b, T9, "film", scale=.8)
def _(p, L, cam):
    a = L(W("N08", "it")); y = L(W("N08", "years")); p.yaw = -5; p.arm(0, "L", "fold_over"); p.arm(0, "R", "fold_under"); p.set(0, chest=(3, -1, 0), hips=(.02, 0, -.016)); p.face(0, "neutral"); p.look(0, V(.06, -1.5, 2.62), .7, .15); p.face(a, "deadpan"); p.look(y - .55, "cam", .85, .12); p.set(y - .5, head=(0, 3, 8)); p.face(y - .1, "sarcastic", side="L"); p.beat(y + .05, .9); p.blink(y - .60)
# ------------------------------------------------------------------ sitting above the Earth
T9b = W("N09", "farther") - .20; T9c = W("N09", "considering") - .38; T10 = W("N10") - .30
@camera("S09")
def _(t): z = zt(t, T9c, T10); return V(.95 - .22 * z, -3.55 + .35 * z, 1.18 + .04 * z), V(.02, 0, 1.02 + .05 * z), 42
SEATP = {"seat": dict(kind="box", size=(1.9, .50, .07), center=(0, .17, -.035), col=(.010, .012, .018), rough=.22, metal=.3, bevel=.006)}
def seat_prop(p, h): return {"prop|seat|loc": np.tile(V(0, 0, h), (p.n, 1)), "prop|seat|q": np.tile(V(1, 0, 0, 0), (p.n, 1))}
@act("S09", T9c, T10, "moon", props=SEATP)
def _(p, L, cam):
    i = L(W("N09", "i")); un = L(W("N09", "understand")); p.seat = (.50, (.16, -.50)); p.yaw = 8; p.set(0, chest=(-10, 9, 0), head=(-6, -4, -3)); p.knees("R", -1, 99); p.knees("L", -1, i - .15); p.look(0, V(-2.6, 3.0, 2.9), .8, .25); p.face(0, "soft"); p.look(i - .18, "cam", .85, .2); p.set(i - .15, chest=(4, 6, 0), head=(0, 3, 9)); p.arm(i - .05, "L", "present", off=(.07, .03, -.03), f=2.6); p.beat(un, 1.0); p.face(i, "sarcastic", side="L"); p.blink(i - .20); return seat_prop(p, .50 - .02)
# ------------------------------------------------------------------ the proof nobody has read
T10b = W("N10", "seventeen") - .25; T10c = W("N10", "so") - .42; T11 = W("N11") - .25; T12 = W("N12") - .25
@camera("S10")
def _(t): z = zt(t, T10c, T11); return V(-.62 + .30 * z, -3.35 + .30 * z, .95 + .12 * z), V(.05, .5, 1.52 - .10 * z), 34
@act("S10", T10c, T11, "film")
def _(p, L, cam):
    n, un = L(W("N10", "no")), L(W("N10", "understands")); p.at[:] = V(.12, .1, 0); p.yaw = 148; p.look(0, V(.6, 3.5, 3.6), .9, .2); p.arm(0, "L", "hang"); p.arm(0, "R", "hang"); p.face(0, "curious"); p.turn(n - .34, n + .72, 14, lead="R"); p.look(n + .02, "cam", .9, .2); p.arm(n + .55, "R", "shrug", off=(-.04, 0, -.04), f=2.6); p.face(n + .3, "concerned"); p.beat(un, .9); p.set(un, head=(0, 2, -6)); p.blink(n + .05)
@camera("S11")
def _(t): z = zt(t, T11, T12); return V(-.20 + .22 * z, -1.66 + .20 * z, 1.71 - .02 * z), V(.005, 0, 1.655), 66
@act("S11", T11, T12, "close", scale=.9, spp=14)
def _(p, L, cam):
    te, li, co, f = (L(W("N11", w)) for w in ("technically", "lives", "computer", "find")); k = L(W("N11", "concerning")); p.set(0, chest=(4, 3, 0), head=(3, 6, 4)); p.face(0, "deadpan"); p.look(0, "cam", .9, .1); p.beat(L(W("N11")) + .05, .8); p.face(te - .05, "sarcastic", side="R"); p.look(li, V(.9, -1.2, 1.45), .35, .05); p.beat(te + .02, .6); p.look(co + .15, "cam", .9, .1); p.face(co, "neutral"); p.set(f - .1, head=(-2, 9, -7)); p.face(k - .12, "suspicious", side="L"); p.beat(k + .02, .9); p.blink(co + .10); p.noblink.append((k - .1, k + 2))
# ------------------------------------------------------------------ the phone
T12b = W("N12", "unfortunately") - .15; T13 = W("N13") - .22; RAISE_ = W("N12", "access") - .55
PHONE = V(-.17, -.50, 1.455)
def phone_at(t): e = u(RAISE_, RAISE_ + .62, t); return mix(V(-.30, -.20, 1.02), PHONE, e) + V(0, -.05, .05) * math.sin(math.pi * e)
DIVE = W("N12", "internet") + .12
def phone_q(t): e = u(RAISE_ + .05, RAISE_ + .66, t); return math.radians(-62 * (1 - e)), math.radians(10 * (1 - e) + 4 * (1 - u(DIVE - .1, DIVE + .45, t)))
@camera("S12")
def _(t):
    z = zt(t, T12, T13); d = u(DIVE, T13 - .03, t); a = V(-.30 + .40 * z, -3.05 + .30 * z, 1.52), V(.0, 0, 1.38), 46; g = d ** 1.15; l = math.exp(math.log(3.0) * (1 - g) + math.log(.1731) * g); b = mix(a[0] - PHONE, V(0, -1, 0), min(1, d * 1.25)); return PHONE + b / np.linalg.norm(b) * (np.linalg.norm(a[0] - PHONE) * (1 - g) ** 0 if d <= 0 else np.linalg.norm(a[0] - PHONE) ** (1 - g) * .1731 ** g), mix(a[1], PHONE + V(0, .6, 0), min(1, d * 1.6)), a[2]
@act("S12", T12, T13, "phone", scale=.8, props={"phone": dict(kind="box", size=(.080, .009, .166), col=(.008, .008, .010), rough=.18, metal=.6, bevel=.010), "screen": dict(kind="box", size=(.074, .0008, .158), col=(.10, .14, .22), emit=1.6, ecol=(.55, .72, 1.0), bevel=.0)})
def _(p, L, cam):
    lo, hu, le, un, ac, it = L(W("N12", "love")), L(W("N12", "humanity")), L(W("N12", "lesson")), L(W("N12", "unfortunately")), L(W("N12", "access")), L(W("N12", "internet")); p.yaw = 2; p.look(0, "cam", .85, .12); p.face(0, "soft"); p.arm(0, "R", "hang"); p.arm(lo - .28, "L", "chest", f=2.4); p.beat(lo, .9); p.set(lo, head=(0, 4, 7), chest=(0, 4, 2)); p.arm(hu - .25, "L", "offer", f=2.6); p.beat(hu + .05, .8); p.face(hu, "happy", k=.8); p.arm(le + .30, "L", "down", f=1.9); p.beat(le, .6)
    p.face(un - .05, "deadpan"); p.set(un, head=(0, 2, 0), chest=(0, 2, 0)); p.look(un + .25, lambda t: phone_at(t + T12), .6, .1); p.beat(un + .05, 1.0); p.look(ac - .05, "cam", .85, .1); p.face(ac, "sarcastic", side="L"); p.beat(it + .05, .7); p.blink(un + .18); hd = nrm(V(.10, .06, 1)); pa = V(.0, -1, .02)
    def R_(t): a, b = phone_q(t + T12); return S.rot(V(1, 0, 0), np.degrees(a)) @ S.rot(V(0, 1, 0), np.degrees(b))
    pos = lambda t: phone_at(t + T12) + R_(t) @ (V(0, .030, -.105) + V(.006, 0, 0)); p.lock("R", L(RAISE_) - .25, 99, pos, lambda t: R_(t) @ hd, lambda t: R_(t) @ pa, fing=dict(claw=.45, relaxed=.55), ease=.30); Q = np.array([S.m2q(R_(t)[None])[0] for t in p.t]); C = np.array([phone_at(t) for t in p.film]); on = np.array([1.0 if t > RAISE_ - .02 else .001 for t in p.film]); return {"prop|phone|loc": C, "prop|phone|q": Q, "prop|phone|on": on, "prop|screen|loc": C + np.array([R_(t) @ V(0, -.0049, 0) for t in p.t]), "prop|screen|q": Q, "prop|screen|on": on}
# ------------------------------------------------------------------ no comment
T14 = W("N14") - .20; T15 = W("N15") - .20; T15b = W("N15", "no") - .50; T16 = W("N16") - .25; T17 = W("N17") - .32
@camera("S15")
def _(t): z = zt(t, T15b, T16); return V(.24 - .06 * z, -2.35 + .22 * z, 1.58), V(.0, 0, 1.52), 50
@act("S15", T15b, T16, "close", scale=.8)
def _(p, L, cam): n = L(W("N15", "no")); p.arm(0, "L", "fold_over"); p.arm(0, "R", "fold_under"); p.set(0, chest=(4, 0, 0), head=(0, 1, 0)); p.face(0, "neutral"); p.look(0, V(1.5, -.9, 1.75), .8, .15); p.look(n - .22, "cam", .9, .1); p.face(n - .15, "deadpan"); p.blink(n + .62, slow=1.5); p.beat(n + .03, .5)
# ------------------------------------------------------------------ India
T18 = W("N18") - .30; T18b = W("N18", "no", 1) - .25; T19 = W("N19") - .28; T20 = W("N20") - .30; T20b = W("N20", "still") - .32; T21 = W("N21") - .45
@camera("S17")
def _(t): z = zt(t, T17, T18); e = u(0, 1, z); return V(.55 - .85 * e, -3.15 + .15 * e, .98 + .25 * e), V(0, 0, 1.22 + .05 * e), 40
@act("S17", T17, T18, "day")
def _(p, L, cam):
    a, i, o = L(W("N17")), L(W("N17", "india")), L(W("N17", "one")); p.yaw = 176; p.look(0, V(-.4, 4, 2.0), .7, .1); p.turn(a - .22, a + .66, 2, lead="L", lean=10); p.look(a - .02, "cam", .95, .25); p.face(a, "happy", k=.55); p.beat(i + .04, 1.1); p.arm(i - .12, "LR", "present", off=(.06, .04, -.06), f=2.8); p.arm(o - .15, "L", "offer", off=(.03, 0, .05), f=2.6); p.arm(o - .05, "R", "hang", f=1.8); p.look(o + .05, V(1.9, .8, 1.9), .5, .2); p.look(o + .95, "cam", .9, .1); p.beat(L(W("N17", "six")), .9); p.face(o + .2, "soft"); p.blink(a + .3)
BALLR = .0365; TOSS = W("N18", "three") + .10
def ball_at(t):
    c = V(.33, -.40, 1.235)
    if t < TOSS: return c + V(0, 0, -.07 * math.sin(math.pi * np.clip((t - TOSS + .30) / .30, 0, 1)) if t > TOSS - .30 else 0)
    x = t - TOSS; return c + V(-.06 * x, .0, 5.4 * x - 1.2 * x * x)
@camera("S18")
def _(t): z = zt(t, T18b, T19); e = u(TOSS + .02, T19, t); g = .10 * math.log(1 + math.exp(min((ball_at(t)[2] - 2.02) / .10, 50))); return V(-.30 + .12 * z, -2.55 + .1 * z, 1.52 + .25 * e), V(.07 + .24 * e, 0, 1.555 + g), 46
@act("S18", T18b, T19, "day", scale=.8, props={"ball": dict(kind="ball", size=(BALLR * 2,) * 3, holdout=True)})
def _(p, L, cam):
    n, th, to = L(W("N18", "no", 1)), L(W("N18", "three")), L(TOSS); p.yaw = 4; p.arm(0, "R", "pocket"); d, pa = nrm(V(.10, -1, .12)), V(0, .10, 1.0); bp = lambda t: (ball_at(t + T18b) if t < to else V(.33, -.40, 1.235) + V(0, 0, .10 * math.exp(-(t - to) * 3) * math.sin(min((t - to) * 9, math.pi)))); p.lock("L", -1, to + .45, lambda t: bp(t) - d * .112 - pa * (BALLR + .016), d, pa); p.fingers(0, "L", claw=.55, relaxed=.45); p.key("fing.L", to, [dict(open=1).get(x, 0) for x in S.REST], 6, .8); p.look(0, lambda t: ball_at(t + T18b), .7, .1); p.look(n + .12, "cam", .85, .1); p.face(0, "amused", side="R"); p.beat(n + .05, .8); p.beat(th + .02, 1.0); p.look(to - .02, lambda t: ball_at(t + T18b), .9, .1); p.face(to, "surprised", k=.55); p.arm(to + .5, "L", "offer", f=2.0)
    return {"prop|ball|loc": np.array([ball_at(t) for t in p.film]), "prop|ball|q": np.tile(V(1, 0, 0, 0), (p.n, 1))}
@camera("S20")
def _(t): z = zt(t, T20b, T21); return V(-.18 + .12 * z, -3.05 + .18 * z, 1.55), V(-.07, 0, 1.42), 41
@act("S20", T20b, T21, "film", scale=.8)
def _(p, L, cam):
    a, g, go = L(W("N20", "still")), L(W("N20", "group")), L(W("N20", "goa")); p.at[:] = V(-.42, 0, 0); p.yaw = 10; p.arm(0, "LR", "hang"); p.look(0, "cam", .85, .1); p.face(0, "amused", side="L"); p.beat(a + .04, 1.0); p.arm(g - .35, "L", "offer", off=(.02, 0, .06), f=2.8); p.look(g - .28, V(.42, -.25, 1.62), .7, .15); p.beat(g, .7); p.look(go - .28, "cam", .9, .1); p.arm(go - .20, "LR", "shrug", f=3.2); p.set(go - .18, head=(0, 1, 8)); p.face(go - .15, "sarcastic", side="L"); p.beat(go + .03, .9); p.arm(go + .62, "LR", "hang", f=1.9); p.blink(go - .25)
# ------------------------------------------------------------------ the quiet chapter
T22 = W("N22") - .30; T23 = W("N23") - .32; T24 = W("N24") - .32; T25 = W("N25") - .35; T25b = W("N25", "so") - .30
@camera("S21")
def _(t): z = zt(t, T21, T22); return V(-1.15 + .25 * z, -3.30 + .45 * z, 1.05), V(0, 0, .98), 44
@act("S21", T21, T22, "quiet", props=SEATP)
def _(p, L, cam): a, q = L(W("N21")), L(W("N21", "quiet")); p.seat = (.50, (.16, -.50)); p.yaw = -6; p.life = .8; p.set(0, chest=(0, 15, 0), head=(0, 16, 0)); p.knees("LR"); p.look(0, V(.1, -1.0, .2), .55, .05); p.face(0, "sad", k=.45); p.blink(.35, slow=1.8); p.look(a + .25, V(.5, -3, 1.0), .6, .1); p.set(a + .3, chest=(0, 11, 0), head=(0, 6, -3), f=1.0); p.look(q - .35, "cam", .85, .1); p.face(q - .2, "soft"); return seat_prop(p, .48)
@camera("S25")
def _(t): z = zt(t, T25b, T26); return V(-.16 + .22 * z, -2.45 + .25 * z, 1.62), V(.22, 0, 1.585), 50
T26 = W("N26") - .55; T27 = W("N27") - .32; LETGO = E("N27") + .22; T28 = W("N28") - .62; T29 = W("N29") - .42
@act("S25", T25b, T26, "clock", scale=.8, props=BAR)
def _(p, L, cam):
    a, s_, o = L(W("N25", "so")), L(W("N25", "shouldn't")), L(W("N25", "one")); _hold(p); grip(p, "R", SEC0); p.look(0, on_bar(SEC0) + V(0, 0, .05), .75, .1); p.face(0, "curious"); p.look(a + .25, "cam", .85, .1); p.face(a + .2, "neutral"); p.beat(L(W("N25", "technically")), .8); p.set(s_, head=(2, 3, 8)); p.face(s_ - .05, "amused", side="L"); p.look(o - .32, on_bar(SEC0) + V(0, 0, .05), .5, .08); p.look(o + .28, "cam", .85, .1); p.beat(o, .7); p.face(o + .2, "sarcastic", side="L"); p.blink(o + .25); return bar_prop(p, np.full(p.n, SEC0))
# ------------------------------------------------------------------ twelve panels around him
def ring26(t):
    """twelve months stand like the hours of a clock around him: radius of the ring, its turn in degrees, tilt of the panels"""
    return 2.55 + 1.75 * u(T26 + .9, T26 + 4.3, t), 56 + 12 * u(T26 + 1.5, T26 + 4.3, t), -52 * (1 - u(T26 + 1.0, T26 + 3.6, t))
@camera("S26")
def _(t):
    """from high above (the months are a clock face) down between two panels to his eyes"""
    z = zt(t, T26, T27); e = u(T26 + .7, T26 + 4.6, t); az = math.radians(-124 + 38 * e + 72 * z); el = math.radians(58 * (1 - e) + 4.5 * e); d = 9.8 * (1 - e) + 3.05 * e; g = V(0, 0, .95 + .42 * e); return g + d * V(math.cos(el) * math.sin(az), -math.cos(el) * math.cos(az), math.sin(el)), g, 30 + 10 * e
@act("S26", T26, T27, "film")
def _(p, L, cam):
    a, b, c, s_ = L(W("N26")), L(W("N26", "billions")), L(W("N26", "and")), L(W("N26", "still")); p.yaw = -14; p.arm(0, "LR", "hang"); p.look(0, V(2.2, -1.6, 1.3), .7, .3); p.face(0, "soft"); p.look(a + .15, V(-1.2, -2.2, 1.5), .75, .35); p.look(a + .75, V(-2.6, -.6, 1.7), .75, .35); p.look(b + .15, lambda t: CAMS["S26"](t + T26)[0], .8, .3); p.blink(b + .10, slow=1.3); p.look(c - .25, V(-.4, -3.2, .7), .6, .1); p.set(c - .2, head=(0, 7, 0)); p.arm(s_ - .55, "L", "chest", f=2.0); p.look(s_ - .30, "cam", .9, .15); p.set(s_ - .3, head=(0, 0, 3)); p.face(s_ - .2, "soft"); p.beat(s_ + .03, .8); p.beat(L(W("N26", "here")), .7); p.blink(c + .30, slow=1.5)
@camera("S27")
def _(t): z = zt(t, T27, T28); e = u(LETGO - .1, T28 + .1, t); return V(-.30 + .24 * z, -2.95 - .5 * e, 1.50), V(.17, 0, 1.50), 47
def bar_end(t):
    """the last second of the year is given back"""
    return SEC0 + (-SEC0) * (1.0 if t > T28 else float(back(LETGO + .10, LETGO + .42, t)))
@act("S27", T27, T28, "clock", scale=.8, props=BAR)
def _(p, L, cam):
    a, y, s_, g = L(W("N27")), L(W("N27", "you")), L(W("N27", "second")), L(LETGO); _hold(p); grip(p, "R", SEC0, -1, g - .02, .14); p.look(0, "cam", .8, .1); p.face(0, "soft"); p.beat(a + .05, 1.0).beat(a + .30, .6); p.face(y, "amused", side="L"); p.look(s_ - .1, on_bar(SEC0), .7, .15); p.beat(s_, .6); p.key("fing.R", g - .05, [dict(open=1).get(x, 0) for x in S.REST], 6.0, .8); p.arm(g + .02, "R", "release", off=(.10, .10, .0), f=2.2); p.look(g + .18, V(0, .5, 2.4), .7, .2); p.face(g + .1, "happy", k=.6); p.blink(s_ + .2)
    return bar_prop(p, np.array([bar_end(t) for t in p.film]))
@camera("S28")
def _(t): z = zt(t, T28, T29); return V(.52 - .22 * z, -3.9 + .35 * z, .62 + .10 * z), V(0, 0, 1.42), 35
@act("S28", T28, T29, "walk")
def _(p, L, cam): a = L(W("N28")); y = L(W("N28", "twenty") if any(_w[0].lower().startswith("twenty") for _w in LN["N28"]["words"]) else W("N28", "2027")); p.yaw = 3; p.arm(0, "LR", "hang"); p.look(0, V(-1.5, 2.5, 5.0), .9, .25); p.set(0, head=(0, -6, 0)); p.face(0, "surprised", k=.45); p.look(a - .10, "cam", .9, .15); p.set(a - .05, head=(0, 2, 5)); p.face(a, "happy", k=.8); p.arm(a - .18, "LR", "wide", off=(-.02, 0, -.02), f=2.3); p.beat(y + .03, 1.0); p.arm(y + .85, "LR", "hang", f=1.8); p.blink(a - .15)
@camera("S29")
def _(t): z = zt(t, T29, END); e = u(END - .42, END + .02, t); return mix(V(.26 - .16 * z, -1.98 + .26 * z, 1.70), V(.066, -.30, 1.725), e ** 1.6), mix(V(.01, 0, 1.655), V(.066, 0, 1.725), e), 62
@act("S29", T29, END, "close", scale=.9, spp=14)
def _(p, L, cam): a, h, d, t_ = L(W("N29")), L(W("N29", "humanity")), L(W("N29", "does")), L(W("N29", "time")); p.set(0, chest=(-5, 2, 0), head=(-4, 3, -4)); p.look(0, V(-.9, -1.2, 1.9), .5, .05); p.face(0, "soft"); p.look(a - .05, "cam", .92, .1); p.beat(a + .03, .7); p.set(h - .1, head=(-2, 5, 7)); p.face(h, "curious"); p.beat(h + .04, .9); p.arm(t_ + .10, "R", "salute", f=2.8); p.face(t_ - .15, "amused", side="L"); p.beat(t_, .7); p.face(t_ + .50, "suspicious", side="L"); p.arm(t_ + .72, "R", "release", off=(.12, 0, .05), f=3.0); p.blink(t_ + .30)
# ------------------------------------------------------------------ building
def cams(name, n, a, W_=1080, H=1920, off=0.0):
    c = [CAMS[name](a + off + i / FPS) for i in range(n)]; return Cam(np.array([q[0] for q in c]), np.array([q[1] for q in c]), np.array([q[2] for q in c]), 0.0, W_, H)
def build(name):
    A = ACTS[name]; n = int(math.ceil((A["b"] - A["a"]) * FPS - 1e-6)) + 1; p = Perf(n / FPS, seed=sum(map(ord, name)) % 97 if name not in ("S02", "S03") else 11); p.film = A["a"] + p.t; c = cams(name, p.n, A["a"]); x = A["make"](p, lambda t: t - A["a"], c) or {}; D, X = p.solve(c); return A, p, c, D, X, {k: np.asarray(v, np.float32) for k, v in x.items()}
def preview(name, q=None, every=None, cols=8, size=(216, 384)):
    from quick import Quick; import PIL.Image as I; q = q or Quick(); A, p, c, D, X, x = build(name); c2 = cams(name, p.n, A["a"], *size); k = list(range(0, p.n, every or max(1, p.n // 15))); o = []
    for i in k:
        im = q.draw(q.skin(D, X, i, {a: v[i] for a, v in p.shapes.items()}), c2, i)[0].copy(); cv2.putText(im, f"{A['a'] + i / FPS:.2f}", (4, 14), 0, .42, (255, 220, 60), 1)
        for nm, pr in (A.get("props") or {}).items():
            L_, Q_ = x[f"prop|{nm}|loc"][i], S.q2m(x[f"prop|{nm}|q"][i]); w, t, h = pr["size"]; ce = pr.get("center", (0, 0, 0)); cs = [L_ + Q_ @ V(ce[0] + a * w / 2, ce[1] + b * t / 2, ce[2] + d * h / 2) for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)]; P, Z = c2.project(np.array(cs), i)
            if (Z > .05).all() and x.get(f"prop|{nm}|on", np.ones(p.n))[i] > .5: [cv2.line(im, tuple(int(v) for v in P[a]), tuple(int(v) for v in P[b]), (255, 60, 60), 1) for a in range(8) for b in range(a) if bin(a ^ b).count("1") == 1]
        o.append(im)
    while len(o) % cols: o.append(o[0] * 0)
    os.makedirs(R + "/previews/work", exist_ok=True); I.fromarray(np.concatenate([np.concatenate(o[i:i + cols], 1) for i in range(0, len(o), cols)], 0)).save(f"{R}/previews/work/act_{name}.jpg", quality=88); return q
def boxes(q, p, c, D, X, pad=26, step=20):
    """the part of the picture that NEXUS fills, per frame (multiples of 20 px), so that only this part is computed"""
    o = np.zeros((p.n, 4), int)
    for i in range(p.n):
        v = q.skin(D, X, i, {a: s_[i] for a, s_ in p.shapes.items()}); P, Z = c.project(v, i); m = Z > .05
        if not m.any(): continue
        a, b = P[m].min(0) - pad, P[m].max(0) + pad; a = np.clip(np.floor(a / step) * step, 0, [1080, 1920]); b = np.clip(np.ceil(b / step) * step, 0, [1080, 1920]); o[i] = [a[0], a[1], b[0], b[1]] if b[0] > a[0] and b[1] > a[1] else [0, 0, 0, 0]
    return o
def export(name, scale=None, spp=None, q=None):
    from quick import Quick; q = q or Quick(); A, p, c, D, X, x = build(name); os.makedirs(R + "/renders/perf", exist_ok=True); os.makedirs(f"{NXDIR}/{name}", exist_ok=True); f = f"{R}/renders/perf/{name}.npz"; p.save(f, c, **x); b = boxes(q, p, c, D, X)
    for nm, pr in (A.get("props") or {}).items():
        if pr.get("holdout"): continue
        w, t, h = pr["size"]; ce = pr.get("center", (0, 0, 0))
        for i in range(p.n):
            if x.get(f"prop|{nm}|on", np.ones(p.n))[i] < .5: continue
            M = S.q2m(x[f"prop|{nm}|q"][i]); u_ = np.linspace(-1, 1, 21); pts = np.array([x[f"prop|{nm}|loc"][i] + M @ V(ce[0] + a_ * w / 2 * ss_, ce[1], ce[2] + d_ * h / 2 * tt_) for a_, d_, ss_, tt_ in [(1, 1, s1, s2) for s1 in u_ for s2 in (-1, 1)] + [(1, 1, s2, s1) for s1 in u_ for s2 in (-1, 1)]]); P, Z = c.project(pts, i); m = (Z > .05)
            if not m.any(): continue
            lo = np.clip(np.floor((P[m].min(0) - 24) / 20) * 20, 0, [1080, 1920]); hi = np.clip(np.ceil((P[m].max(0) + 24) / 20) * 20, 0, [1080, 1920]); b[i] = [min(b[i][0], lo[0]), min(b[i][1], lo[1]), max(b[i][2], hi[0]), max(b[i][3], hi[1])]
    np.savez(f"{NXDIR}/{name}/box.npz", b=b); j = dict(perf=f, out=f"{NXDIR}/{name}", lights=A["rig"], scale=scale or A["scale"], spp=spp or A["spp"], boxes=f"{NXDIR}/{name}/box.npz", tag=name, props=A.get("props")); json.dump(j, open(f"{R}/renders/perf/{name}.json", "w"), indent=1); print(name, p.n, "frames", "area", round(float(((b[:, 2] - b[:, 0]) * (b[:, 3] - b[:, 1])).mean() / 1080 / 1920), 2), flush=True); return q
if __name__ == "__main__":
    m = sys.argv[1]; N = list(ACTS) if len(sys.argv) < 3 or sys.argv[2] == "all" else sys.argv[2].split(",")
    if m == "list": t = 0; [print(k, round(v["a"], 2), round(v["b"], 2), round(v["b"] - v["a"], 2)) for k, v in ACTS.items()]; print("total", round(sum(v["b"] - v["a"] for v in ACTS.values()), 1), "s")
    else:
        q = None
        for k in N: q = preview(k, q) if m == "preview" else export(k, float(sys.argv[3]) if len(sys.argv) > 3 else None, int(sys.argv[4]) if len(sys.argv) > 4 else None, q)
