"""Two films that show the character himself: a complete 360 degree turntable (TT) and a 12 second performance test (PT).
usage: showcase.py preview TT|PT       quick contact sheet, previews/work/act_<name>.jpg
       showcase.py export TT|PT        performance + job file for Cycles (then: engine/between.py keys, engine/queue.sh, engine/between.py fill)
       showcase.py stills TT|PT <scale> <t1,t2,..> <out.jpg>
       showcase.py part TT|PT <worker> <workers>   renders its share of the pictures to renders/shots/<name>_<worker>.mkv
       showcase.py join TT|PT          adds sound, writes exports/NEXUS_TURNTABLE.mp4 or exports/NEXUS_PERFORMANCE_TEST.mp4
run with .venv-nx"""
import sys, os; R_ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..")); sys.path[:0] = [R_ + "/engine"]
import acts as AC, film as F; from acts import *; import mesh, ch0 as C0, look as LK, subprocess, time
DUR = dict(TT=13.5, PT=12.0)
_K = [dict(loc=(-1.45, 1.35, 2.55), look=(0, 0, 1.50), size=.5, e=300, col=(.08, .27, 1.0)), dict(loc=(-2.0, .50, 1.35), look=(0, 0, 1.25), size=.35, sy=1.4, e=85, col=(.10, .30, 1.0)), dict(loc=(1.6, 1.35, 2.1), look=(0, 0, 1.4), size=.5, e=150, col=(1, .05, .05)), dict(loc=(-1.25, -1.50, 3.0), look=(0, 0, 1.15), size=.8, e=150, col=(1, .93, .90)), dict(loc=(2.0, -2.3, 1.5), look=(0, 0, 1.0), size=1.6, e=30, col=(1, .82, .78)), dict(loc=(0, -2.4, .7), look=(0, 0, .4), size=1.2, e=14, col=(.75, .85, 1))]
# ------------------------------------------------------------------ the turntable: one calm turn in full materials, then the mesh and the skeleton
S1, S2 = (8.50, 9.50), (10.55, 11.55)                                                              # two scans: materials -> clay, clay -> skeleton
def ang(t):
    """degrees: 45 per second for the first complete turn, then twice as fast"""
    q = lambda x, d: 0 if x <= 0 else .5 * x * x / d if x < d else x - d / 2
    return min(45 * q(t - .25, .5) + 45 * q(t - 8.5, .6) - 90 * q(t - 12.3, .7), 720.0)
CAMS["TT"] = lambda t: (V(0, -5.7, 1.16), V(0, 0, .955), 74)
@act("TT", 0, DUR["TT"], _K, scale=.8, spp=10)
def _(p, L, cam): p.life = .55; p.look(0, V(0, -6, 1.72), .9, .1); p.arm(0, "LR", "hang", off=(.03, 0, .01)); p.face(0, "neutral"); p.blink(1.1, 3.9, 6.9, 9.9)
def spin(D, X, n):
    for i in range(n):
        a = math.radians(ang(i / FPS)); M = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
        for b in D: D[b][i] = M @ D[b][i]; X[b][i] = M @ X[b][i]
# ------------------------------------------------------------------ the performance test: walks in, talks, holds the world, lets it go
B1, B2 = W("N11") - .15, W("N12") - 5.30
def w1(w, k=0, end=False): return W("N11", w, k, end) - B1
def w2(w, k=0, end=False): return W("N12", w, k, end) - B2
GC = V(.03, -.44, 1.30); G0, G1, GO_ = w2("tell") - .25, w2("humanity"), w2("unfortunately") + .18     # globe: appears, is looked at, is let go
def grad_(t): return .020 + .115 * sp(t - G0, 2.2, .62) if t < GO_ else 0
def rad(t): return max(.006, .012 + .118 * u(G0, G0 + .55, t) + .012 * math.sin(math.pi * u(G0 + .30, G0 + .85, t))) * (1 - u(GO_, GO_ + .16, t)) + .0005
def turned(t): return 42 * u(G1 + .05, G1 + .70, t) - 58 * u(w2("learned") + .25, w2("lesson") + .15, t) + 16 * u(w2("lesson") + .15, w2("lesson") + .6, t)
@camera("PT")
def _(t): e = u(-.6, 4.4, t); f = u(w2("internet") - .55, 12.1, t); return V(.50 - .62 * e + .10 * f, -3.55 + .42 * e + .52 * f, 1.20 + .28 * e + .14 * f), V(.02, 0, 1.06 + .19 * e + .24 * f), 39.5 + 1.5 * e + 9 * f
@act("PT", 0, DUR["PT"], _K[:3] + [dict(loc=(-1.25, -1.30, 3.15), look=(0, 0, 1.40), size=.45, e=74, col=(1, .93, .90)), dict(loc=(2.0, -2.3, 1.5), look=(0, 0, 1.3), size=1.4, e=8, col=(1, .70, .66)), dict(kind="point", loc=tuple(GC), e=5, col=(.55, .75, 1.0), size=.10, follow=False, keys=[(0, 0), (G0 * 30, 0), (G0 * 30 + 14, 5), (GO_ * 30, 5), (GO_ * 30 + 5, 0)])], scale=.75, spp=10, props={"globe": dict(kind="ball", size=(2, 2, 2), holdout=True)})
def _(p, L, cam):
    stop = 3.20; p.at[:] = V(0, 0, 0); p.walk(-.75, stop, (.10, 3.55), (.0, .0), .68); p.face(0, "neutral"); p.look(0, V(1.5, 1.0, 1.7), .55, .08); p.look(w1("even") - .1, "cam", .88, .1); p.beat(w1("even"), .6)
    a = w1("technically"); p.arm(a - .22, "R", "offer", off=(-.02, 0, -.04), f=2.6); p.beat(a, .9); p.face(a, "amused", side="L"); b = w1("inside"); p.look(b - .25, V(-1.9, -.6, 2.1), .62, .16); p.arm(b - .15, "R", "wide", off=(-.02, -.02, -.06), f=2.4); p.arm(w1("computer", end=True), "R", "hang", f=1.9); p.look(w1("computer", end=True) - .22, "cam", .92, .12)
    c = w1("concerning"); p.face(w1("find"), "suspicious", side="L"); p.set(w1("find") - .05, head=(3, 2, 9), chest=(1, 4, 1), f=1.8); p.beat(c, 1.0); p.blink(.55, b - .28, w1("computer", end=True) - .2)
    p.face(w2("love") - .1, "soft"); p.set(w2("love") - .1, head=(0, 0, 0), chest=(0, 1, 0)); p.look(G0 - .02, GC, .70, .10); p.face(G1, "curious", k=.7); p.look(w2("its"), "cam", .85, .10); p.face(w2("its") - .05, "sad", k=.6)
    for sd, g in (("L", 1), ("R", -1)):
        def pos(t, g=g): a = math.radians(turned(t)); d = V(g * math.cos(a), g * math.sin(a), .10); return GC + d * (max(rad(t), .060) + .030) - V(-g * .30, -.78, .42) * .085
        p.lock(sd, G0 - .05, GO_ - .02, pos, lambda t, g=g: nrm(V(-g * .30, -.86, .42)), lambda t, g=g: nrm(V(-g, .10 + g * .5 * math.sin(math.radians(turned(t))), .0)), fing=dict(claw=.8, open=.2), ease=.45)
    o = GO_; p.arm(o + .02, "LR", "wide", off=(-.03, .0, .02), f=3.8, fing=dict(open=1)); p.look(o, V(.05, -1.2, 2.5), .55, .12); p.face(o, "surprised", k=.5, f=6); h = w2("have"); p.look(h - .30, "cam", .94, .1); p.face(h - .25, "deadpan"); p.arm(h - .12, "LR", "shrug", off=(0, 0, -.03), f=2.7); p.beat(w2("access"), .9)
    i = w2("internet"); p.arm(i - .22, "R", "fold_under", f=2.5); p.arm(i - .10, "L", "fold_over", f=2.3); p.set(i - .1, chest=(0, -2, 0), head=(0, 0, 6), f=1.8); p.beat(i + .05, .8); p.face(i + .42, "sarcastic", side="L", f=5); p.blink(G0 - .1, w2("its") - .1, h - .32); p.noblink.append((h, 12.2))
    n = p.n; r = np.array([rad(t) if G0 - .03 < t < GO_ + .17 else .0005 for t in p.film]); y = np.radians([turned(t) for t in p.film]) / 2; return {"prop|globe|loc": np.tile(GC, (n, 1)), "prop|globe|q": np.c_[np.cos(y), 0 * y, 0 * y, np.sin(y)], "prop|globe|on": r}
# ------------------------------------------------------------------ export: like acts.export, the turntable turns the whole body
import actlib as AL; _build = AL.build
def build(name):
    A, p, c, D, X, x = _build(name)
    if name == "TT": spin(D, X, p.n); p.D, p.X = D, X
    return A, p, c, D, X, x
AL.build = build
# ------------------------------------------------------------------ pictures
_S = {}
def sc(name):
    """geometry of a performance at full size"""
    if name not in _S: import between as B; _S[name] = s = B.Scene(name); s.cam = Cam(s.cam.loc, s.cam.loc + s.cam.R[:, 2], s.d["cam_lens"], 0.0, 1080, 1920); s.cam.R = s.d["cam_R"]; s.N = None
    return _S[name]
def clay(i, q):
    """colour of the bare mesh, world height of every pixel, and how flat the surface is to the eye"""
    import between as B; s = sc("TT"); W_, H_ = int(round(1080 * q)), int(round(1920 * q)); D, X = s.bones; v = s.q.skin(D, X, i, {a: w[i] for a, w in s.sh.items()}).astype(np.float64); f = s.q.f; P, Z = s.cam.project(v, i); P = P * q; fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); n = np.zeros_like(v); [np.add.at(n, f[:, k], fn) for k in range(3)]; n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    z, at, g = B.raster(P.astype(np.float32), Z.astype(np.float32), f.astype(np.int64), np.c_[n, v].astype(np.float32), W_, H_, s.q.part[f[:, 0]].astype(np.int16)); m = g >= 0; n = at[..., :3]; n = n / (np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9); w = at[..., 3:6]; e = s.cam.loc[i] - w; e = e / (np.linalg.norm(e, axis=-1, keepdims=True) + 1e-9); fl = (n * e).sum(-1, keepdims=True); n = np.where(fl < 0, -n, n); return m, w, n, np.abs(fl[..., 0]), g
def shade(n, nv, g, w):
    """grey clay with the blue and the red edge light of the film"""
    l = lambda d: np.clip((n * nrm(V(*d))).sum(-1), 0, 1)[..., None]; sky = (.5 + .5 * n[..., 2:3]); o = np.array([.40, .42, .47]) * (.10 * sky + .62 * l((-.5, -.9, .9)) + .16 * l((.9, -.8, .2))) + np.array([.05, .17, .62]) * l((-1.1, .75, .55)) * 1.5 + np.array([.75, .04, .04]) * l((1.2, .75, .35)) * 1.1; eye = (g >= 200); o = o * (.55 + .45 * np.clip(nv[..., None] * 1.6, 0, 1)); c = np.abs((w[..., 2] / .03) % 1 - .5) * 2; return o * (1 - .30 * np.clip((c - .93) / .05, 0, 1)[..., None])
BONES = [b for b in S.NAMES if b not in ("root",) and not b.startswith("string")]
def skeleton(s, i, a):
    d = sc("TT"); D, X = d.bones
    for b in BONES:
        r, h, t_ = b, S.B[b][1], S.B[b][2]; p0 = X[b][i]; p1 = X[b][i] + D[b][i] @ (np.asarray(t_, float) - np.asarray(h, float)); fine = any(b.startswith(x) for x in ("index", "middle", "ring", "pinky", "thumb")); k = .0045 if fine else .011; line3(s, [p0, p0 * .8 + p1 * .2, p1], k, k=2.4 * a + .01, d=2.0); dot3(s, p0, .006 if fine else .016, (1, .88, .88), 2.4 * a + .01, a, .10 if fine else .22)
    return s
def tt(t, q):
    i = min(int(round(t * FPS)), sc("TT").n - 1); loc, lk, le = CAMS["TT"](t); s = stage(loc, lk, le, 0, t, q, focus=5.7, bg=(.0016, .0019, .0032)); top, z1, z2 = 1.98, None, None; r = .66; a = math.radians(ang(t)); e0 = 1.0
    for k in range(72): b = a + k * math.pi / 36; ln = .085 if k % 18 == 0 else .05 if k % 6 == 0 else .026; d = V(math.sin(b), -math.cos(b), 0); line3(s, [d * (r + .045) + V(0, 0, .004), d * (r + .045 + ln) + V(0, 0, .004)], .0042, HOT if k % 18 == 0 else (.45, .52, .66), (2.4 if k % 18 == 0 else .8), halo=.4, core=False)
    line3(s, [V(r * math.cos(b), r * math.sin(b), .004) for b in np.linspace(0, 2 * math.pi, 140)], .0055, k=2.4); scan1, scan2 = u(*S1, t), u(*S2, t); H1 = top * (1 - scan1); H2 = top * scan2 - .02
    if t < S1[1]: nx(s, "TT", t, 0, 5.7)
    A = s.render(floor=.42, glow=[(0, .1, (.030, .034, .050), 1.5), (0, -.2, (.022, .003, .004), .8)])
    if t > S1[0]:
        m, w, n, nv, g = clay(i, q); z = w[..., 2]; C = shade(n, nv, g, w); px = 1 / (719 * q)
        s0 = stage(loc, lk, le, 0, t, q, focus=5.7, bg=(.0016, .0019, .0032)); skeleton(s0, i, 1.0); s0.bg = (0, 0, 0); XR = s0.render() if t > S2[0] else None
        if XR is not None: fr = np.clip(1 - nv, 0, 1)[..., None]; base = A * .55 + np.array([.10, .22, .62]) * fr ** 2.2 * .75 + np.array([.012, .018, .035]); XR = base + XR
        L = np.where((z > H1)[..., None], C, A) if t < S1[1] else C
        if XR is not None: L = np.where((z < H2)[..., None], XR, L)
        A = np.where(m[..., None], L, A); ed = cv2.GaussianBlur(m.astype(np.float32), (0, 0), .7)
        for v, on in ((H1, t < S1[1] + .05), (H2, S2[0] < t < S2[1] + .05)):
            if on: b = np.exp(-((z - v) / .006) ** 2) * m; A = A + b[..., None] * np.array([5.5, .9, .8]) + np.exp(-((z - v) / .05) ** 2)[..., None] * m[..., None] * np.array([.55, .03, .03])
    LAB = (("FULL MATERIALS", "complete turn, Cycles render", .25, S1[0] + .45), ("MESH", "99,928 vertices, height lines every 3 cm", S1[0] + .45, S2[0] + .5), ("SKELETON", f"{len(S.NAMES)} bones, IK and FK", S2[0] + .5, 99)); H = stage(loc, lk, le, 0, t, q); ov = np.zeros_like(A)
    def hud_(c):
        text(c, "NEXUS", 72, 196, 62, "A", 900, 112, -.01, "l", pt(HOT, 1, 1.15)); text(c, f"{int(ang(t)) % 360:03d}°", 1008, 196, 62, "A", 800, 100, 0, "r", pt(WHITE, 1, .95))
        for n_, d_, a_, b_ in LAB:
            o = min(sm(a_, a_ + .18, t), 1 - sm(b_ - .12, b_, t))
            if o > 0: text(c, n_, 72, 1800, 50, "A", 850, 108, .0, "l", pt(WHITE, o)); text(c, d_, 72, 1850, 32, "I", 500, paint=pt((.66, .74, .88), o, 1.0))
    h = np.zeros((A.shape[0], A.shape[1], 4), np.float32); k = q; sf_ = skia.Surface(A.shape[1], A.shape[0]); c = sf_.getCanvas(); c.clear(0); c.scale(k, k); hud_(c); im = np.array(sf_.makeImageSnapshot().convert(colorType=skia.kRGBA_F32_ColorType, alphaType=skia.kPremul_AlphaType)).astype(np.float32); al = im[..., 3:]; col = np.where(al > 1e-3, im[..., :3] / np.maximum(al, 1e-3), 0); return A * (1 - al) + LK.lin(col) * al
MON = "jan feb mar apr may jun jul aug sep oct nov dec".split()
def pt_(t, q):
    loc, lk, le = CAMS["PT"](t); s = stage(loc, lk, le, 0, t, q, focus=float(np.linalg.norm(loc - V(0, 0, 1.4))), fstop=.9, bg=(.0008, .0010, .0019))
    for i, m in enumerate(MON): sd = -1 if i % 2 == 0 else 1; j = i // 2; O = V(sd * (1.12 + .10 * (j % 2)), 1.0 + j * 1.15, 1.64 + .14 * ((j * 2 + i) % 3 - 1)); shot_panel(s, O, 1.02, 1.62, clip("rc_" + m, t * .9 + .4), -sd * 52, 0, sat=.8, gain=1.05, lit=.8, dim=.92)
    line3(s, np.array([[.28 * math.sin(v * .8), v, .012] for v in np.linspace(-2.6, 12, 60)]), .011, k=2.3); d = float(np.linalg.norm(V(0, 0, 1.3) - loc)); nx(s, "PT", t, 0, d)
    if G0 - .03 < t < GO_ + .17:
        r = rad(t); mesh.world(s, GC, 2 * r, 1.0, 1.0, spin=-78 + turned(t), tilt=12, real=1.0, sun=(-.6, -.75, .45), night=1.2, depth=d + .05); P, _ = s.c.project(GC[None], 0); hl = 1 - u(GO_ - .02, GO_ + .15, t)
        s.add(d + .06, lambda c: c.drawCircle(float(P[0][0]), float(P[0][1]), 2.3 * r * s.px(d - .44), pt(shader=rgrad((float(P[0][0]), float(P[0][1])), 2.3 * r * s.px(d - .44), [(0, (.35, .55, 1.0), .42 * hl, 1), (.45, (.30, .50, 1.0), .22 * hl, 1), (1, (.2, .4, 1.0), 0, 1)]))), 0, False)
    A = s.render(floor=.50, glow=[(0, .2, (.035, .0012, .002), 1.3)])
    if t > GO_ + .03: A = sparks(s, A, tuple(GC), t - GO_ - .03, n=260, seed=7, sp=2.6, life=1.0, col=(.45, .70, 1.0), k=3.2, size=.0055)
    return dust(s, A, 260, t=t, k=.7)
PIC = dict(TT=tt, PT=pt_)
def part(name, w, ws, q=1.0):
    n = int(round(DUR[name] * FPS)); os.makedirs(R_ + "/renders/shots", exist_ok=True); a, b = n * w // ws, n * (w + 1) // ws; p = f"{R_}/renders/shots/{name}_{w}.mkv"; x = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{int(1080 * q)}x{int(1920 * q)}", "-r", "30", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "9", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", p], stdin=subprocess.PIPE); c0 = time.time()
    for i in range(a, b): x.stdin.write(np.ascontiguousarray(finish(PIC[name](i / FPS, q), i)).tobytes())
    x.stdin.close(); assert x.wait() == 0; print(name, w, b - a, "pictures", f"{(time.time() - c0) / (b - a):.2f} s each", flush=True)
# ------------------------------------------------------------------ sound and delivery file
def landings():
    """moments when a foot lands, read from the finished performance"""
    D, X = sc("PT").bones; o = []
    for k, sd in enumerate("LR"):
        z = X["toe." + sd][:, 2]; lo = z.min() + .012; up = False
        for i in range(1, len(z)):
            if z[i] > lo + .03: up = True
            if up and z[i] < lo + .006: o.append((i / FPS, k)); up = False
    return sorted(o)
def sound(name):
    sys.path[:0] = [R_ + "/audio"]; import bus as BU, soundfile as sf, json; I_ = BU; SR = BU.SR; d = DUR[name]; BU.END = d; BU.TOT = int(round(d * SR)) + 2 * BU.PAD + SR * 4; n = int(round(d * SR)); out = f"{R_}/renders/showcase/{name}"; os.makedirs(out, exist_ok=True); B_ = {k: BU.Bus() for k in ("drums", "bass", "harmony", "melody", "fx", "amb")}; DR, BA, HA, ME, FX, AM = B_.values(); H = BU.H
    AM.add(BU.fade(BU.tonebed(55, d, .25), .5, .8), 0, .13)
    if name == "PT":
        go, g0 = GO_, G0
        for i, (t, k) in enumerate(landings()): FX.add(I_.step(1, k), t - .01, .40, p=.12 * (-1) ** k, hall=.35); FX.add(I_.cloth(.3), t - .30, .09)
        FX.add(I_.cloth(.4), w1("technically") - .30, .16); FX.add(I_.cloth(.35), w1("inside") - .2, .14); FX.add(I_.cloth(.4), w2("internet") - .25, .22); FX.add(I_.thud(1, 64), w2("internet") + .12, .20)
        bt = 60 / 84
        for i in range(int(d / bt) + 1):                                                          # the clock of NEXUS; it stops when he lets the world go
            t = i * bt
            if t < go - .05 or t > w2("internet") + .5: DR.add(I_.tick(1, i % 2 == 1, 1), t, .10, p=.1 * (-1) ** i, hall=.25)
        for t, c, r, l in ((.0, ("D3", "F3", "A3"), "D2", 2.9), (2.86, ("D3", "F3", "Bb3"), "Bb1", 2.9), (5.70, ("C3", "F3", "A3"), "F2", 1.65), (7.30, ("C3", "E3", "Bb3"), "C2", go - 7.30), (w2("internet") + .05, ("D3", "A3", "E4"), "D2", 1.3)): HA.add(BU.pad([H(x) for x in c], l + .25, 240, 1300, .5, .35, .35), t, .20, hall=.35); BA.add(BU.sub(H(r), l * .9, .8, .05, .2), t, .20)
        for t, m in ((4.95, "D4"), (5.13, "A4"), (5.31, "F4"), (5.49, "E4"), (w2("internet") + .62, "D4"), (w2("internet") + .62, "D3")): ME.add(BU.piano(H(m), 2.2, .6), t, .24, hall=.4)
        FX.add(I_.whoosh(.55, 300, 6000, .7, (-.2, .2)), g0 - .42, .22, hall=.2); FX.add(I_.glassy(1.4, 60), g0 - .02, .20, hall=.4); FX.add(I_.ping(1180, 1.4, 1), g0 + .06, .14, hall=.4); FX.add(I_.whoosh(.8, 160, 1500, .5, (-.6, .6)), G1, .12, hall=.2); FX.add(I_.whoosh(.8, 160, 1500, .5, (.6, -.6)), w2("learned") + .2, .11, hall=.2)
        FX.add(I_.boom(1.6, 42), go, .34, hall=.25); FX.add(I_.glassy(1.0, 90, 1800, 9000, .10), go, .26, hall=.35); FX.add(I_.crackle(.9, 90), go + .04, .10, hall=.2)
        x = np.zeros(n); L = []
        for l, b in (("N11", B1), ("N12", B2)): y, r = sf.read(f"{R_}/narration/clean/{l}.wav"); j = F.LN[l]; a = j["t0"] - b; i = int(a * SR); y = y[:n - i]; x[i:i + len(y)] += y; L.append(dict(id=l, t0=a, t1=j["t1"] - b, words=[[w[0], w[1] - b, w[2] - b] for w in j["words"]]))
        sf.write(out + "/narration.wav", x, SR, subtype="PCM_24"); json.dump(dict(end=d, lines=L), open(out + "/timing.json", "w"))
    else:
        bt = 60 / 96; go = S1[0]
        for i in range(int(d / (bt / 2))):
            t = i * bt / 2
            if t < d - .9: DR.add(I_.hat(1, .04), t, .030 if i % 2 else .055, p=.25 * (-1) ** i); DR.add(I_.kick(1), t, .30) if i % 4 == 0 and t > 1.2 else None; DR.add(I_.clap(1), t, .12, hall=.15) if i % 8 == 4 and t > S1[1] - .1 else None
        for i, (c, r) in enumerate(((("D3", "F3", "A3"), "D2"), (("D3", "F3", "Bb3"), "Bb1"), (("C3", "F3", "A3"), "F2"), (("C3", "E3", "G3"), "C2"), (("D3", "F3", "A3"), "D2"), (("D3", "A3", "E4"), "D2"))):
            t = i * 4 * bt
            if t < d - .5: l = min(4 * bt, d - t - .1); HA.add(BU.pad([H(x) for x in c], l + .2, 260, 1500, .5, .3, .5), t, .22, hall=.35); [BA.add(BU.bass(H(r), bt * .40, .6, 1100, 220), t + k * bt / 2, .15) for k in range(8) if t + k * bt / 2 < d - 1.0 and t > 1]
        for i, m in enumerate(("D4", "F4", "A4", "G4") * 3): t = .25 + i * bt * 2; ME.add(BU.piano(H(m), 2.0, .6), t, .17, hall=.4) if t < d - 1.2 else None
        for a, b in (S1, S2): FX.add(I_.riser(b - a, 180, 2.0), a, .16); FX.add(I_.whoosh(b - a + .2, 200, 7000, .8, (0, 0)), a - .1, .22, hall=.2); FX.add(I_.servo(b - a), a, .05); FX.add(I_.thud(1, 60), b, .34, hall=.15); FX.add(I_.glassy(.9, 60), b - .03, .20, hall=.35)
        for a in np.arange(45, 361, 45): t = next(t for t in np.arange(0, 9, 1 / 120) if ang(t) >= a - 1e-6); FX.add(I_.tick(1, a % 90 != 0, 1), t, .15 if a % 90 == 0 else .07, hall=.25)
        FX.add(I_.boom(1.4, 40), 13.0, .36, hall=.3); FX.add(I_.ping(1180, .5, 1), 13.0, .14, hall=.3)
    for k, b in B_.items(): sf.write(f"{out}/{k}.wav", b.out()[BU.PAD:BU.PAD + n], SR, subtype="FLOAT")
    w = f"{out}/master.wav"
    if name == "PT": subprocess.run([sys.executable, R_ + "/audio/mix.py", w], env=dict(os.environ, TIMING=out + "/timing.json", STEMS=out, NARRATION=out + "/narration.wav"), check=True)
    else:
        import pyloudnorm as pl; y = sum(sf.read(f"{out}/{k}.wav")[0] for k in B_); e = int(.6 * SR); y[-e:] *= (np.cos(np.linspace(0, np.pi, e))[:, None] + 1) / 2; M_ = pl.Meter(SR); g = 1.0
        for _ in range(8): z = np.tanh(y * g * .9) / .9; l = M_.integrated_loudness(z); g *= 10 ** ((-16 - l) / 20)
        z *= min(1, .82 / np.abs(BU.resample_poly(z, 4, 1, axis=0)).max()); sf.write(w, z, SR, subtype="PCM_24"); print("TT sound", round(M_.integrated_loudness(z), 1), "LUFS")
    return w
FILE = dict(TT="NEXUS_TURNTABLE.mp4", PT="NEXUS_PERFORMANCE_TEST.mp4")
def join(name):
    p = [f"{R_}/renders/shots/{name}_{w}.mkv" for w in range(9) if os.path.exists(f"{R_}/renders/shots/{name}_{w}.mkv")]; l = f"{R_}/renders/shots/{name}.txt"; open(l, "w").write("".join(f"file '{x}'\n" for x in p)); o = f"{R_}/exports/{FILE[name]}"; w = sound(name)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", l, "-i", w, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-maxrate", "18M", "-bufsize", "30M", "-profile:v", "high", "-pix_fmt", "yuv420p", "-r", "30", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-c:a", "aac", "-b:a", "256k", "-t", str(DUR[name]), "-movflags", "+faststart", o], check=True); print(o, os.path.getsize(o) // 1000000, "MB")
if __name__ == "__main__":
    m, N = sys.argv[1], sys.argv[2].split(",")
    for nm in N:
        if m == "preview": AL.preview(nm, cols=10, every=max(1, int(DUR[nm] * 30 / 30)))
        elif m == "export": AL.export(nm)
        elif m == "stills": q = float(sys.argv[3]); o = [finish(PIC[nm](float(t), q), 0) for t in sys.argv[4].split(",")]; cv2.imwrite(sys.argv[5], np.hstack(o)[..., ::-1], [1, 92])
        elif m == "part": part(nm, int(sys.argv[3]), int(sys.argv[4]))
        elif m == "sound": sound(nm)
        elif m == "join": join(nm)
