"""NEXUS' action library: twenty reusable performances, written with the same acting system as the film (engine/perform.py).
usage: library.py list | preview <names|all> | bake <names|all>        run with .venv-nx
preview: previews/work/lib_<name>.jpg;  bake: character/animations/<name>.npz (bone rotations, face, eyes, cloth), read by character/rig_controls.py"""
import sys, os; R = os.path.abspath(os.path.join(os.path.dirname(__file__), "..")); sys.path.insert(0, R + "/engine")
import numpy as np, math; from perform import Perf; import skel as S; from cam import Cam, nrm
FPS = 30; LIB = {}
def V(*a): return np.array(a, float)
def action(name, dur, note, cam=(V(.10, -4.3, 1.25), V(0, 0, 1.02), 40), **o):
    def go(f): LIB[name] = dict(name=name, dur=dur, note=note, cam=cam, make=f, **o); return f
    return go
WIDE = (V(.15, -4.6, 1.20), V(0, 0, 1.00), 38); MID = (V(-.10, -3.2, 1.50), V(0, 0, 1.38), 44); CLOSE = (V(-.08, -1.9, 1.68), V(0, 0, 1.62), 58)
def s5(a, b, t): x = np.clip((t - a) / (b - a), 0, 1); return x * x * x * (x * (6 * x - 15) + 10)

@action("01_neutral_standing", 4.0, "stands still, looks at the camera; a base pose for everything else", WIDE)
def _(p): p.life = .45; p.look(0, "cam", .9, .1); p.blink(2.1)

@action("02_breathing_idle", 7.0, "alive while nothing happens: breath, a shift of weight, one look to the side", WIDE)
def _(p):
    p.look(0, "cam", .8, .1); p.arm(0, "LR", "hang"); p.set(1.3, hips=(.030, 0, -.018), hips_r=(3, 0, -2.5), chest=(-1, 1, 2), f=.9); p.look(2.4, V(1.6, -2.2, 1.4), .6, .12); p.blink(2.42); p.look(3.9, "cam", .85, .1); p.blink(3.95); p.set(4.5, hips=(-.022, 0, -.014), hips_r=(-2, 0, 2), chest=(1, 2, -1.5), f=.9); p.set(6.0, head=(0, 1, 4), f=1.3); p.blink(5.7, slow=1.3)

@action("03_walk_to_camera", 4.2, "walks from the dark to the camera and stops", (V(.25, -4.2, 1.15), V(0, .1, 1.15), 38))
def _(p): p.walk(0, 3.55, (0, 4.4), (0, 0), .68); p.look(0, V(-.8, -1.5, 1.5), .5, .08); p.look(1.2, "cam", .9, .1); p.arm(3.5, "LR", "hang", f=1.8); p.face(0, "neutral"); p.face(3.3, "curious"); p.blink(1.15, 3.1)

@action("04_walk_sideways", 4.4, "crosses the picture, glances at the camera on the way", (V(0, -5.2, 1.15), V(0, 0, 1.00), 36))
def _(p): p.walk(0, 3.9, (2.15, 0), (-2.15, 0), .67); p.look(0, V(-4, -.4, 1.5), .5, .05); p.look(1.35, "cam", .75, .15); p.look(2.75, V(-4, -.4, 1.5), .5, .05); p.face(1.35, "amused", side="R"); p.face(2.9, "neutral"); p.blink(1.3, 2.7)

@action("05_explain_both_hands", 6.0, "explains: one side, the other side, then the whole idea between both hands", MID)
def _(p):
    p.look(0, "cam", .85, .12); p.arm(.25, "R", "offer", off=(0, 0, -.02), f=2.6); p.beat(.45, 1.0, yaw=-3); p.look(.5, V(-1.3, -1.4, 1.3), .45, .1); p.arm(1.35, "L", "offer", f=2.6); p.beat(1.60, 1.0, yaw=3); p.look(1.6, V(1.3, -1.4, 1.3), .45, .1); p.look(2.35, "cam", .9, .1); p.arm(2.45, "LR", "frame", f=3.0); p.beat(2.65, 1.1); p.face(2.5, "curious"); p.arm(3.35, "LR", "frame", off=(.07, .03, .0), f=2.6); p.beat(3.5, .7)
    p.arm(4.15, "LR", "wide", f=2.3); p.beat(4.35, .9); p.face(4.2, "happy", k=.5); p.arm(5.15, "LR", "hang", f=1.8); p.blink(.55, 2.3, 4.9)

@action("06_point_at_graphic", 4.2, "shows a graphic beside him: eyes first, then the finger, then back to the viewer", MID)
def _(p):
    G = V(1.25, -.55, 1.75); p.look(0, "cam", .85, .1); p.look(.35, G, .8, .22); p.arm(.55, "L", "point_side", off=(0, 0, .06), f=3.0); p.beat(.78, 1.0, yaw=4); p.face(.4, "curious"); p.arm(1.55, "L", "point_side", off=(.03, 0, -.05), f=3.0); p.beat(1.75, .6); p.look(2.2, "cam", .9, .12); p.beat(2.45, .8); p.arm(2.9, "L", "offer", f=2.2); p.arm(3.55, "L", "down", f=1.9); p.blink(.33, 2.18)

@action("07_raise_eyebrow", 3.0, "only the face: one brow goes up, the other eye narrows a little", CLOSE)
def _(p): p.look(0, "cam", .95, .05); p.face(0, "deadpan"); p.face(.75, "sarcastic", side="L", f=5.0); p.set(.80, head=(0, 2, 6), f=2.4); p.face(2.35, "neutral"); p.set(2.3, head=(0, 0, 0)); p.blink(.35); p.noblink.append((.6, 2.2))

@action("08_suspicious_head_tilt", 3.6, "one eye narrows, the head tilts, a slow look up and down", CLOSE)
def _(p): p.look(0, "cam", .9, .1); p.face(.45, "suspicious", side="L"); p.set(.55, head=(5, 4, 13), chest=(2, 3, 3), f=1.5); p.look(1.35, V(.0, -1.9, 1.25), .25, .02); p.look(2.05, "cam", .9, .1); p.set(2.5, head=(-2, 3, 8), f=1.4); p.face(2.95, "neutral"); p.blink(.38); p.noblink.append((.5, 2.8))

@action("09_fold_arms", 4.0, "folds the arms, leans back a little and waits", MID)
def _(p): p.look(0, "cam", .85, .1); p.arm(.35, "R", "fold_under", f=2.3); p.arm(.50, "L", "fold_over", f=2.1); p.set(.55, chest=(0, -3, 0), hips=(.018, .012, -.014), hips_r=(3, 0, -2)); p.face(.9, "deadpan"); p.set(1.5, head=(0, -3, 5), f=1.6); p.blink(1.9, slow=1.5); p.beat(2.9, .5)

@action("10_hands_in_pockets", 4.2, "both hands slide into the pocket of the hoodie, shoulders drop", MID)
def _(p): p.look(0, "cam", .85, .1); p.arm(0, "LR", "hang"); p.look(.3, V(0, -.6, .9), .25, .05); p.arm(.4, "LR", "pocket", f=1.9); p.look(1.1, "cam", .9, .1); p.set(1.1, chest=(0, 4, 0), hips=(-.02, 0, -.016), hips_r=(-3, 0, 2), f=1.2); p.face(1.3, "amused", side="R"); p.set(2.3, head=(0, 2, -6), f=1.5); p.blink(1.05, 3.1)

@action("11_look_into_camera", 3.4, "comes back from somewhere else and finds the viewer", CLOSE)
def _(p): p.look(0, V(1.5, -.9, 1.25), .85, .15); p.set(0, head=(0, 5, 0)); p.face(0, "neutral"); p.look(.95, "cam", .97, .1); p.set(.95, head=(0, 0, 0), f=1.8); p.face(1.15, "curious", k=.6); p.beat(1.45, .5); p.blink(.92); p.noblink.append((1.1, 3.0))

@action("12_lean_to_audience", 4.2, "leans in as if he shares a secret, then goes back", (V(-.05, -2.5, 1.55), V(0, 0, 1.45), 48))
def _(p): p.look(0, "cam", .9, .1); p.arm(0, "LR", "hang"); p.set(.45, hips=(0, .055, -.045), hips_r=(0, 9, 0), chest=(4, 17, 0), head=(0, -10, 5), f=1.5); p.arm(.55, "R", "present", off=(-.02, -.05, .02), f=2.2); p.face(.6, "sarcastic", side="L"); p.beat(1.2, .7); p.beat(1.95, .8); p.set(3.0, hips=(0, 0, -.012), hips_r=(0, 0, 0), chest=(0, 1, 0), head=(0, 0, 0), f=1.5); p.arm(3.0, "R", "hang", f=1.9); p.face(3.0, "amused", side="L"); p.blink(.4, 2.95)

@action("13_sit_casually", 5.0, "sits on an edge (.50 m high), elbows loose, looks around and back", (V(-1.0, -3.4, 1.05), V(0, 0, .92), 42))
def _(p): p.seat = (.50, (.16, -.50)); p.yaw = -5; p.set(0, chest=(0, 12, 0), head=(0, 3, 0)); p.knees("LR"); p.look(0, V(1.8, -1.5, 1.0), .7, .15); p.look(1.3, "cam", .85, .12); p.set(1.4, chest=(-4, 9, 0), head=(0, 0, 5), f=1.2); p.face(1.35, "soft"); p.beat(2.0, .6); p.look(3.1, V(-1.6, -2.0, 2.2), .6, .1); p.look(4.1, "cam", .85, .1); p.blink(1.25, 3.05, 4.05)

@action("14_manipulate_hologram", 6.0, "holds a floating globe (centre 0.03, -0.44, 1.33 m), turns it, pulls it bigger, throws it away", MID)
def _(p):
    C = V(.03, -.44, 1.33); p.look(0, "cam", .6, .1); p.look(.3, C, .7, .1); p.arm(0, "LR", "hang"); p.face(.3, "curious")
    def rad(t): return .115 + .085 * s5(3.05, 3.65, t)
    def ang(t): return 36 * s5(1.05, 1.75, t) - 62 * s5(1.95, 2.75, t) + 26 * s5(2.9, 3.3, t)
    for sd, g in (("L", 1), ("R", -1)):
        def pos(t, g=g): a = math.radians(ang(t)); d = V(g * math.cos(a), g * math.sin(a), .10); return C + d * (rad(t) + .030) - V(-g * .30, -.78, .42) * .085
        p.lock(sd, .75, 4.35, pos, lambda t, g=g: nrm(V(-g * .30, -.86, .42)), lambda t, g=g: nrm(V(-g, .10 + g * .5 * math.sin(math.radians(ang(t))), .0)), fing=dict(claw=.8, open=.2), ease=.45)
    p.arm(4.45, "LR", "wide", off=(.02, -.02, .10), f=3.6, fing=dict(open=1)); p.look(4.45, V(0, -1.4, 2.9), .7, .2); p.look(5.0, "cam", .9, .1); p.face(4.5, "amused", side="L"); p.arm(5.2, "LR", "hang", f=2.0); p.blink(.28, 4.95)

@action("15_turn_dramatically", 3.8, "stands with his back to us, then turns around in two steps; the eyes arrive first", WIDE)
def _(p): p.yaw = 178; p.look(0, V(0, 4, 1.9), .7, .1); p.arm(0, "LR", "hang"); p.turn(.90, 1.95, 2, lead="L", lean=10); p.look(1.15, "cam", .95, .25); p.face(1.2, "serious"); p.set(1.95, chest=(0, 3, 0), head=(0, 5, 0), f=1.6); p.face(2.9, "amused", side="L"); p.blink(1.25)

@action("16_sarcastic_reaction", 4.0, "a shrug, a slow shake of the head, one brow up", MID)
def _(p): p.look(0, "cam", .9, .1); p.face(.25, "sarcastic", side="L"); p.arm(.45, "LR", "shrug", f=3.0); p.set(.5, head=(0, 1, 8), f=2.6); p.beat(.62, .8); p.shake(1.45, .55); p.look(1.3, V(1.3, -1.8, 1.9), .3, .05); p.look(2.1, "cam", .9, .1); p.arm(2.35, "LR", "hang", f=1.9); p.set(2.5, head=(0, 0, 0)); p.face(3.1, "deadpan"); p.blink(2.05)

@action("17_surprised_reaction", 3.4, "eyes wide, the body goes back, one hand comes up", MID)
def _(p): p.look(0, V(.9, -1.2, 1.5), .6, .1); p.arm(0, "LR", "hang"); p.face(.55, "surprised", f=7.5); p.set(.58, hips=(0, .05, -.03), chest=(0, -9, 0), head=(0, -7, 0), f=3.2, z=.6); p.arm(.60, "R", "stop", off=(-.03, .10, -.04), f=3.4); p.arm(.66, "L", "wide", off=(-.10, .06, -.06), f=3.0); p.look(1.55, "cam", .9, .1); p.set(1.75, hips=(0, 0, -.014), chest=(0, 2, 0), head=(0, 1, 4), f=1.6); p.arm(1.9, "LR", "hang", f=1.9); p.face(1.7, "concerned"); p.noblink.append((.4, 1.5)); p.blink(1.52)

@action("18_serious_investigative", 5.6, "a hand at the chin, the eyes read something in front of him, then a hard look at us", MID)
def _(p): p.look(0, V(-.55, -1.2, 1.10), .7, .12); p.arm(.1, "L", "chin", f=2.2); p.arm(.1, "R", "fold_under", f=2.0); p.set(.2, chest=(-3, 7, 0), head=(0, 5, -4)); p.face(.1, "serious"); p.look(1.35, V(.55, -1.2, 1.10), .7, .12); p.look(2.35, V(.1, -1.2, .95), .6, .1); p.beat(2.6, .6); p.set(3.1, head=(2, 2, 6), f=1.5); p.look(3.3, "cam", .9, .1); p.face(3.35, "intense"); p.beat(3.6, .8); p.blink(1.30, 3.25); p.noblink.append((3.4, 5.4))

@action("19_reflective", 6.0, "looks down, a hand on the chest, breathes out, comes back gently", MID)
def _(p): p.life = .8; p.look(0, V(.2, -1.1, .5), .55, .08); p.set(0, head=(0, 7, 0), chest=(0, 5, 0)); p.face(0, "sad", k=.55); p.arm(.7, "L", "chest", f=1.5); p.blink(1.1, slow=2.0); p.set(1.9, chest=(0, 2, 2), head=(0, 3, 4), f=.9); p.look(2.5, V(-1.4, -2.2, 1.9), .55, .08); p.look(3.7, "cam", .9, .1); p.face(3.6, "soft"); p.beat(4.3, .6); p.arm(4.8, "L", "hang", f=1.3); p.blink(3.6, slow=1.4)

@action("20_signature_closing", 4.2, "the farewell: two fingers from the brow, the hand opens, both eyes narrow with a smile", MID)
def _(p): p.look(0, "cam", .92, .1); p.arm(0, "LR", "hang"); p.face(0, "soft"); p.set(.3, head=(-2, 4, 6), f=1.8); p.arm(.55, "R", "salute", f=2.8); p.face(.7, "amused", side="L"); p.beat(1.0, .7); p.arm(1.35, "R", "release", off=(.10, 0, .05), f=3.0); p.face(1.5, "suspicious", side="L"); p.arm(2.5, "R", "hang", f=1.8); p.face(2.7, "amused", side="L"); p.set(2.6, head=(0, 2, 3)); p.blink(1.15); p.noblink.append((1.4, 3.8))

def build(name):
    A = LIB[name]; n = int(round(A["dur"] * FPS)); loc, look, lens = A["cam"]; one = lambda v: np.tile(np.asarray(v, float), (n, 1)); c = Cam(one(loc), one(look), np.full(n, float(lens)), 0.0, 1080, 1920); p = Perf(A["dur"], seed=int(name[:2])); A["make"](p); D, X = p.solve(c); return p, c, D, X
def preview(names, cols=8, hh=430):
    from quick import Quick; import cv2; q = Quick(); os.makedirs(R + "/previews/work", exist_ok=True)
    for nm in names:
        p, c, D, X = build(nm); w = hh * 1080 // 1920; A = LIB[nm]["cam"]; one = lambda v: np.tile(np.asarray(v, float), (p.n, 1)); c2 = Cam(one(A[0]), one(A[1]), np.full(p.n, float(A[2])), 0.0, w, hh); o = []
        for i in np.linspace(3, p.n - 3, cols).astype(int): im = q.draw(q.skin(D, X, i, {a: s[i] for a, s in p.shapes.items()}), c2, i)[0].copy(); cv2.putText(im, f"{nm[:2]} {i / FPS:.1f}", (4, 14), 0, .42, (160, 160, 160), 1); o.append(im)
        cv2.imwrite(f"{R}/previews/work/lib_{nm}.jpg", np.hstack(o)[..., ::-1], [1, 88]); print(nm, p.n, flush=True)
def bake(names):
    os.makedirs(R + "/character/animations", exist_ok=True)
    for nm in names: p, c, D, X = build(nm); f = f"{R}/character/animations/{nm}.npz"; p.save(f, None, note=np.array(LIB[nm]["note"])); print(nm, p.n, "frames", os.path.getsize(f) // 1024, "kB", flush=True)
if __name__ == "__main__":
    m = sys.argv[1]; N = list(LIB) if len(sys.argv) < 3 or sys.argv[2] == "all" else [k for k in LIB if any(k.startswith(x) for x in sys.argv[2].split(","))]
    [print(k, v["dur"], v["note"]) for k, v in LIB.items()] if m == "list" else preview(N) if m == "preview" else bake(N)
