"""Thumbnail and its three concepts: three stills that are posed and lit for a small screen, not frames cut out of the film.
usage: thumbs.py preview <out.jpg>            quick figure, small
       thumbs.py export                       writes the jobs; then .venv-bpy/bin/python engine/nexus_render.py renders/perf/TH_A.json (also TH_B, TH_C)
       thumbs.py make                         exports/NEXUS_THUMBNAIL.png and exports/posting/thumbnail_*.jpg        run with .venv-nx
Text stays inside the middle 1080 x 1350 pixels, because the profile grid cuts the cover there."""
import sys, os; R_ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..")); sys.path[:0] = [R_ + "/engine"]
import acts as AC; from acts import *; import mesh, ch0 as C0, look as LK, json
D_ = 2.0; I_ = int(D_ * FPS)                                                                        # two seconds to settle into the pose; only the last picture is rendered
CX = [dict(loc=(-1.45, 1.35, 2.55), look=(0, 0, 1.50), size=.5, e=430, col=(.08, .27, 1.0)), dict(loc=(-2.0, .50, 1.35), look=(0, 0, 1.25), size=.35, sy=1.4, e=120, col=(.10, .30, 1.0)), dict(loc=(1.6, 1.35, 2.1), look=(0, 0, 1.4), size=.5, e=260, col=(1, .05, .05)), dict(loc=(-1.05, -1.55, 2.75), look=(0, 0, 1.40), size=.6, e=128, col=(1, .93, .90)), dict(loc=(1.9, -2.2, 1.5), look=(0, 0, 1.2), size=1.4, e=26, col=(1, .74, .70))]
# ------------------------------------------------------------------ A: he holds the second
HD, PS, EL = (-.55, -.83, .10), -1.0, (.50, -.20, -1)                                                 # direction of the hand, side of the palm, where the elbow points
BT, BC = 17.0, V(-.32, -.46, 1.44)                                                                  # the red hand of the clock: angle and the point that he holds
CAMS["TH_A"] = lambda t: (V(-.06, -2.72, 1.44), V(-.055, 0, 1.425), 55)
@act("TH_A", 0, D_, CX, scale=1.0, spp=36, props={"bar": dict(AC.BAR["bar"], size=(.026, .014, 1.9), center=(0, 0, .30))})
def _(p, L, cam):
    p.at[:] = V(.10, .0, 0); p.yaw = -5; p.arm(0, "L", "pocket"); p.key("elbow.R", 0, nrm(V(*EL))); p.set(0, hips=(.012, 0, -.014), hips_r=(3, 0, -2), chest=(6, 4, 3), head=(4, 3, 11)); rad = V(math.sin(math.radians(BT)), 0, math.cos(math.radians(BT))); w = V(*HD); hd = nrm(w - rad * (w @ rad)); pn = nrm(np.cross(hd, rad)) * PS                    # the hand continues the line of the forearm, so the wrist stays straight and the cuff closed
    p.lock("R", -1, 99, lambda t: AC.hand_on(BC, hd, pn), hd, pn, fing=dict(grip=.52, fist=.48)); p.look(0, "cam", .95, .1); p.face(0, "suspicious", side="L", k=1.0); p.noblink.append((0, 9)); a = math.radians(BT) / 2; n = p.n
    return {"prop|bar|loc": np.tile(BC, (n, 1)), "prop|bar|q": np.tile([math.cos(a), 0, math.sin(a), 0], (n, 1))}
# ------------------------------------------------------------------ B: he holds the world
GB, GR = V(.0, -.50, 1.20), .150
CAMS["TH_B"] = lambda t: (V(.0, -2.30, 1.42), V(0, 0, 1.30), 46)
@act("TH_B", 0, D_, CX[:3] + [dict(CX[3], e=70), dict(CX[4], e=8), dict(kind="point", loc=tuple(GB), e=9, col=(.50, .72, 1.0), size=.12, follow=False)], scale=1.0, spp=36, props={"globe": dict(kind="ball", size=(2, 2, 2), holdout=True)})
def _(p, L, cam):
    p.set(0, chest=(0, 7, 0), head=(0, 6, -5)); p.look(0, "cam", .95, .1); p.face(0, "amused"); p.noblink.append((0, 9)); n = p.n
    for sd, g in (("L", 1), ("R", -1)): hd = nrm(V(-g * .30, -.80, .46)); p.lock(sd, -1, 99, GB + V(g, 0, .06) * (GR + .030) - hd * .085, hd, nrm(V(-g, .10, 0)), fing=dict(claw=.85, open=.15))
    return {"prop|globe|loc": np.tile(GB, (n, 1)), "prop|globe|q": np.tile([1, 0, 0, 0], (n, 1)), "prop|globe|on": np.full(n, GR)}
# ------------------------------------------------------------------ C: in his eye
CAMS["TH_C"] = lambda t: (V(-.20, -1.55, 1.60), V(.012, 0, 1.655), 78)
@act("TH_C", 0, D_, CX[:3] + [dict(CX[3], e=92), dict(CX[4], e=14)], scale=1.0, spp=40)
def _(p, L, cam): p.set(0, chest=(0, 5, 0), head=(5, 8, 9)); p.look(0, "cam", .9, .15); p.face(0, "sarcastic", side="L", k=1.0); p.noblink.append((0, 9))
# ------------------------------------------------------------------ pictures
def lines(s, L, y, t=9): [head(s, tx, y + dy, sz, 9, col=HOT if red else WHITE, k=1.22 if red else 1.05, wdth=108) for tx, dy, sz, red in L]; return s
def shade_(A, y0, y1, k):
    """darkens a soft band behind the words"""
    h = A.shape[0]; y = np.arange(h) / h * 1920; m = np.clip((y - y0) / (y1 - y0), 0, 1); m = m * m * (3 - 2 * m); return A * (1 - k * m)[:, None, None]
def thA(q):
    t = D_; loc, lk, le = CAMS["TH_A"](t); s = stage(loc, lk, le, 0, t, q, focus=2.62, fstop=1.1, bg=(.0010, .0011, .0022)); C0.sky(s, FREEZE, gain=.85, sat=.9); clock(s, (0.0, .55, 1.50), 1.10, sec=-300, hour=0, minute=0, back_=.90, month=11, lit=1.0, second=False); confetti(s, FREEZE + 1, 260, 3, box=((-2.2, 2.2), (-1.5, 3.0), (.2, 3.6)), split=[1.0, 2.0, 2.6], size=(.018, .032), avoid=[((.10, -.10, 1.68), .36), ((.06, -.12, 1.25), .30), (tuple(BC), .25)]); nx(s, "TH_A", t, 0, 2.62)
    A = s.render(floor=None); A = shade_(A, 1020, 1330, .90); y = np.arange(A.shape[0]) / A.shape[0] * 1920; A = A * (1 - .90 * np.clip((y - 1400) / 70, 0, 1) * np.clip((1690 - y) / 60, 0, 1))[:, None, None]                      # the names of the months must not shine through behind the last word
    s2 = stage(loc, lk, le, 0, t, q, bg=(0, 0, 0)); lines(s2, (("2026 WAS", 1270, 150, False), ("ACTUALLY", 1412, 150, False), ("INSANE", 1612, 235, True)), 0); T = s2.render(floor=None); return A * (1 - np.clip(T.max(-1, keepdims=True), 0, 1)) + T
def thB(q):
    t = D_; loc, lk, le = CAMS["TH_B"](t); s = stage(loc, lk, le, 0, t, q, focus=2.25, fstop=1.0, bg=(.0008, .0010, .0019)); M = "jan feb mar apr may jun jul aug sep oct nov dec".split()
    for i, m in enumerate(M): sd = -1 if i % 2 == 0 else 1; j = i // 2; shot_panel(s, V(sd * (.98 + .10 * (j % 2)), .9 + j * 1.0, 1.50 + .14 * ((j * 2 + i) % 3 - 1)), .96, 1.5, clip("rc_" + m, 1.2), -sd * 50, 0, sat=.85, gain=1.1, lit=.8, dim=.9)
    nx(s, "TH_B", t, 0, 2.25); d = float(np.linalg.norm(loc - GB)); mesh.world(s, GB, 2 * GR, 1.0, 1.0, spin=-78, tilt=12, real=1.0, sun=(-.6, -.75, .45), night=1.3, depth=d + .05); P, _ = s.c.project(GB[None], 0); r_ = 1.9 * GR * s.px(d)
    s.add(d + .06, lambda c: c.drawCircle(float(P[0][0]), float(P[0][1]), r_, pt(shader=rgrad((float(P[0][0]), float(P[0][1])), r_, [(0, (.35, .55, 1.0), .15, 1), (.52, (.32, .52, 1.0), .14, 1), (.64, (.28, .48, 1.0), .075, 1), (.80, (.24, .44, 1.0), .022, 1), (1, (.2, .4, 1.0), 0, 1)]))), 0, False)
    A = s.render(floor=None); A = shade_(A, 1250, 1430, .88); s2 = stage(loc, lk, le, 0, t, q, bg=(0, 0, 0)); lines(s2, (("YOU FORGOT", 1470, 150, False), ("HALF OF IT", 1622, 165, True)), 0); T = s2.render(floor=None); return A * (1 - np.clip(T.max(-1, keepdims=True), 0, 1)) + T
def thC(q):
    t = D_; loc, lk, le = CAMS["TH_C"](t); s = stage(loc, lk, le, 0, t, q, focus=1.45, fstop=1.3, bg=(.0010, .0011, .0022)); C0.sky(s, FREEZE + 3.2, gain=.35, dz=-3.0); confetti(s, FREEZE + 5, 200, 9, box=((-2.0, 2.0), (-.9, 4.0), (.4, 3.2)), split=[1.0, 2.0, 3.2], size=(.014, .026), avoid=[((0, 0, 1.66), .34)]); nx(s, "TH_C", t, 0, 1.45)
    A = s.render(floor=None); A = shade_(A, 1130, 1420, .88); s2 = stage(loc, lk, le, 0, t, q, bg=(0, 0, 0)); lines(s2, (("ONE SECOND", 1440, 150, False), ("LEFT", 1612, 200, True)), 0); T = s2.render(floor=None); return A * (1 - np.clip(T.max(-1, keepdims=True), 0, 1)) + T
PICS = dict(TH_A=thA, TH_B=thB, TH_C=thC)
if __name__ == "__main__":
    m = sys.argv[1]
    if m == "export":
        import actlib as AL
        for n in PICS: AL.export(n); f = f"{R_}/renders/perf/{n}.json"; j = json.load(open(f)); j["frames"] = [I_]; j["blur"] = 0; json.dump(j, open(f, "w"), indent=1)
    elif m == "preview": q = .40; cv2.imwrite(sys.argv[2], np.hstack([finish(PICS[n](q), 0) for n in PICS])[..., ::-1], [1, 92])
    elif m == "make":
        os.makedirs(R_ + "/exports/posting", exist_ok=True)
        for n, f in (("TH_A", "thumbnail_A_stolen_second"), ("TH_B", "thumbnail_B_the_world"), ("TH_C", "thumbnail_C_in_his_eye")):
            im = finish(PICS[n](1.0), 0, grain=.008)[..., ::-1]; cv2.imwrite(f"{R_}/exports/posting/{f}.jpg", im, [1, 93]); (cv2.imwrite(R_ + "/exports/NEXUS_THUMBNAIL.png", im, [cv2.IMWRITE_PNG_COMPRESSION, 9]) if n == "TH_A" else None); print(f, im.shape)
