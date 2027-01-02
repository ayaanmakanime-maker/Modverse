"""Any episode from a script: every spoken line names one or more scenes; this file turns them into moving 3D shots and into NEXUS' performances.
Needs the variables EPISODE (script.json) and TIMING (timing.json); generate_episode.py sets them.
usage: episode.py plan | preview <names|all> | export <names|all>          (shots: make.py with CHAPTERS=episode)
Scene types: presenter, title, number, chart, globe, footage, document, feed, typing, years. Every type is described in exports/NEXUS_EPISODE_TEMPLATE.json."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from actlib import *; import mesh
EP = json.load(open(os.environ["EPISODE"])); TAG = EP.get("tag", "E" + str(EP.get("episode", "000"))); LEAD = .28; FACT = {f["id"]: f for f in EP.get("facts", [])}
CLIPS = EP.get("archive_clips") or ["server", "city_dusk", "code", "lab", "crowd_sil", "paper", "city_hk", "glasses_c", "shibuya", "phone", "city_top", "code_eye"]
def _spans():
    """(name, line, scene, start, end) for the whole episode: a scene starts a little before its first word"""
    o = []
    for l in EP["lines"]:
        S_ = l.get("scenes") or [l.get("scene", {"type": "presenter"})]
        for k, sc in enumerate(S_):
            a = LN[l["id"]]["t0"] - LEAD if k == 0 else (W(l["id"], sc["at"]) - .12 if isinstance(sc.get("at"), str) else LN[l["id"]]["t0"] + float(sc["at"])); o.append([f"{TAG}_{l['id']}{'abcdef'[k]}", l, sc, a])
    o[0][3] = 0.0; return [dict(name=n, line=l, sc=s, a=a, b=(o[i + 1][3] if i + 1 < len(o) else END)) for i, (n, l, s, a) in enumerate(o)]
SP = _spans()
def strong(sp):
    """times of the words that are marked with * * in the text, inside this scene"""
    o = []; w = LN[sp["line"]["id"]]["words"]; red = False; i = 0
    for tok in sp["line"]["text"].split():
        on = red or tok.startswith("*") or tok.strip(".,!?;:").startswith("*")
        if tok.count("*") % 2: red = not red
        if any(c.isalnum() for c in tok):
            if on and i < len(w) and sp["a"] <= w[i][1] < sp["b"]: o.append(w[i][1])
            i += 1
    return [t for k, t in enumerate(o) if k == 0 or t - o[k - 1] > .55]
def says(sp): w = [x for x in LN[sp["line"]["id"]]["words"] if sp["a"] <= x[1] < sp["b"]]; return (w[0][1], w[-1][2]) if w else (sp["a"] + .3, sp["b"] - .3)
def src(s, sp, t, bed=0.0):
    """source line at the top: written by hand in the scene, or taken from the first fact of the line"""
    x = sp["sc"].get("source") or next((f"{FACT[f]['publisher']}, {FACT[f]['published']}" for f in sp["line"].get("facts", []) if f in FACT and FACT[f].get("publisher")), None); return source(s, x, sm(sp["a"] + .25, sp["a"] + .5, t) * (1 - sm(sp["b"] - .15, sp["b"], t)), bed=bed) if x else s
# ------------------------------------------------------------------ NEXUS: recipes that place gestures on the strong words
def talk(p, L, sp, em, a, b):
    last = -9
    for i, e in enumerate(em or [a + .35 * (b - a)]): p.arm(e - .24, "RL"[i % 2], ("offer", "present")[i // 2 % 2], off=(.02 * (-1) ** i, 0, -.02 + .03 * (i % 3)), f=2.6); p.beat(e, .9); p.arm(e + .95, "RL"[i % 2], "hang", f=1.9); last = e
def both(p, L, sp, em, a, b): e = (em or [a + .4 * (b - a)]); p.arm(e[0] - .25, "LR", "frame", f=2.8); p.beat(e[0], 1.0); [(p.arm(x - .2, "LR", "wide", off=(-.03, 0, -.02), f=2.5), p.beat(x, .9)) for x in e[1:2]]; p.arm(b - .1, "LR", "hang", f=1.8)
def point(p, L, sp, em, a, b):
    G = V(.47, .10, 1.95); e = (em or [a + .35 * (b - a)])[0]; p.look(e - .55, G, .8, .2); p.arm(e - .28, "L", "point_side", off=(-.10, .02, .20), f=3.0); p.beat(e, 1.0, yaw=3); p.look(e + .9, "cam", .9, .1); p.arm(e + 1.5, "L", "hang", f=1.9)
def fold(p, L, sp, em, a, b): p.arm(a - .1, "R", "fold_under", f=2.3); p.arm(a + .02, "L", "fold_over", f=2.1); p.set(a, chest=(0, -3, 0), head=(0, 0, 5), f=1.7); [p.beat(e, .7) for e in em]; p.face(b + .05, "sarcastic", side="L", f=5)
def pocket(p, L, sp, em, a, b): p.arm(0, "LR", "pocket", f=1.9); p.set(0, chest=(0, 4, 0), hips=(-.02, 0, -.016), hips_r=(-3, 0, 2)); [p.beat(e, .8) for e in em]
def chin(p, L, sp, em, a, b): p.arm(0, "L", "chin", f=2.2); p.arm(0, "R", "fold_under", f=2.0); p.set(0, chest=(-3, 6, 0), head=(0, 4, -4)); [p.beat(e, .7) for e in em]
def lean(p, L, sp, em, a, b): p.set(a - .1, hips=(0, .055, -.045), hips_r=(0, 9, 0), chest=(4, 17, 0), head=(0, -10, 5), f=1.5); p.arm(a, "R", "present", off=(-.02, -.05, .02), f=2.2); [p.beat(e, .8) for e in em]; p.set(b + .1, hips=(0, 0, -.012), hips_r=(0, 0, 0), chest=(0, 1, 0), head=(0, 0, 0), f=1.5); p.arm(b + .1, "R", "hang", f=1.9)
def shrug(p, L, sp, em, a, b): e = (em or [a + .5 * (b - a)])[-1]; p.arm(e - .25, "LR", "shrug", f=3.0); p.set(e - .2, head=(0, 1, 8), f=2.4); p.beat(e, .9); p.arm(e + 1.1, "LR", "hang", f=1.9)
def walk(p, L, sp, em, a, b): d = min(3.4, .95 * (b - a) + .6); p.walk(-.6, min(b - .1, L(sp["b"]) - .4), (.05, d), (0, 0), .68); [p.beat(e, .7) for e in em]
def sit(p, L, sp, em, a, b): p.seat = (.50, (.16, -.50)); p.yaw = -6; p.set(0, chest=(0, 12, 0), head=(0, 3, 0)); p.knees("LR"); [p.beat(e, .6) for e in em]
def turn_(p, L, sp, em, a, b): p.yaw = 175; p.turn(max(a - .35, .05), max(a + .7, 1.1), 2, lead="L", lean=10); p.look(a - .1, "cam", .95, .25); [p.beat(e, .8) for e in em]
def salute(p, L, sp, em, a, b): e = max([*em, b - .15, .45]); p.arm(e - .35, "R", "salute", f=2.8); p.beat(e, .7); p.arm(e + .50, "R", "release", off=(-.05, .05, .10), f=3.0); p.arm(e + 1.5, "R", "hang", f=1.8); p.face(e + .55, "suspicious", side="L"); p.face(e + 1.3, "amused", side="L")
DO = dict(talk=talk, both=both, point=point, fold=fold, pocket=pocket, chin=chin, lean=lean, shrug=shrug, walk=walk, sit=sit, turn=turn_, salute=salute)
CAMP = dict(wide=((.35, -4.3, 1.15), (0, 0, 1.06), 38), mid=((-.22, -3.0, 1.52), (.02, 0, 1.38), 44), close=((-.14, -1.95, 1.68), (.01, 0, 1.63), 60), low=((.45, -3.4, .75), (0, 0, 1.30), 36))
def presenter(sp):
    n, sc, a, b = sp["name"], sp["sc"], sp["a"], sp["b"]; loc, lk, le = CAMP[sc.get("camera", "mid")]; loc = (loc[0], loc[1] * (1.17 if sc.get("do") in ("point", "both", "shrug") and sc.get("camera", "mid") == "mid" else 1), loc[2])
    if sc.get("do") == "salute" and sc.get("camera") == "close": loc, lk, le = (-.10, -2.45, 1.64), (-.05, 0, 1.55), 50                                                          # his hand must be in the picture
    g = 1 if sum(map(ord, n)) % 2 else -1
    @camera(n)
    def _(t): z = zt(t, a, b); e = float(s5(0, 1, z)); return V(loc[0] * g * (1 - 1.5 * e), loc[1] * (1 - .09 * z), loc[2] + .03 * z), V(*lk), le * (1 + .03 * z)
    @act(n, a, b, sc.get("light", "close" if sc.get("camera") == "close" else "film"), scale=.8 if sc.get("camera") == "close" else .75, spp=10)
    def _(p, L, cam): p.at[:] = V(-.27 if sc.get("do") == "point" else 0, 0, 0); x, y = (L(v) for v in says(sp)); p.look(0, "cam", .9, .1); p.face(0, sc.get("face0", "neutral")); p.face(x - .05, sc.get("face", "curious"), side="L"); p.arm(0, "LR", "hang"); DO[sc.get("do", "talk")](p, L, sp, [max(L(e), .40) for e in strong(sp)], x, y)                       # a gesture needs a moment before its word; one that started before the scene would be lost
    def f(t, q):
        c = CAMS[n](t); d = float(np.linalg.norm(c[0] - V(0, 0, 1.4))); s = stage(*c, 0, t, q, focus=d, fstop=.9, bg=(.0008, .0010, .0019)); pn = sc.get("panel"); rows(s, t, skip=pn)
        if pn: e = sp_in(t, a + .15); shot_panel(s, V(.47 + .6 * (1 - e), .34, 2.02), .72, .94, picture(pn, t - a), -14, 0, gain=1.25, lit=1.0, a=min(1, e * 2), tag=sc.get("tag"))
        if sc.get("do") == "sit": s.on(V(.0, .18, .25), (1, 0, 0), UP, lambda c: c.drawRRect(rrect(-.42, -.25, .84, .50, .03), pt((.02, .022, .03))))
        line3(s, np.array([[.28 * math.sin(v * .8 + t * .05), v, .012] for v in np.linspace(-2.6, 12, 60)]), .011, k=2.3); nx(s, n, t, a, d); src(s, sp, t); title_hud(s, sp, t); A = s.render(floor=.50, glow=[(0, .2, (.035, .0012, .002), 1.3)]); return dust(s, A, 240, t=t, k=.7)
    return f
def sp_in(t, a, f=2.6, z=.6): return sp(t - a, f, z)
TOP, LOW = 480, 1330                                                                             # the calm area between heading and captions (pixels of 1920)
def ppu(s, P): return s.px(s.xy(P)[2]) * 1080 / s.W                                              # pixels per metre at a point
def lift(s, P, y): return V(*P) + V(0, 0, (s.xy(V(*P))[1] * 1080 / s.W - y) / ppu(s, V(*P)))      # the same point, moved up or down until it stands at the height y in the picture
def ground(s, a=.80): return hud(s, lambda c: c.drawRect(skia.Rect.MakeXYWH(-20, 940, 1120, 1000), pt(shader=grad((0, 940), (0, 1480), [(i / 9, (.002, .003, .006), a * (i / 9) ** 2 * (3 - 2 * i / 9), 1) for i in range(10)]))))      # calm dark place for the captions on bright pictures
def behind(s, sp, t, q, gain=.22):
    """optional dark moving picture far behind a graphic: field 'clip'"""
    if sp["sc"].get("clip"): backdrop(s, picture(sp["sc"]["clip"], t - sp["a"]), (0, 7, 2.0), 13, sat=.3, gain=gain, tint=(.8, .9, 1.1), blur=14 * q, soft=.25)
def picture(n, t):
    """a cut clip or a photo by name"""
    return clip(n, t) if os.path.isdir(f"{R}/footage/work/{n}") or os.path.exists(f"{R}/footage/work/{n}.npy") or _has(n) else still(n)
def _has(n):
    try: return clip(n, 0) is not None
    except Exception: return False
def rows(s, t, skip=None, far=0.0):
    """the archive: two rows of hanging glass pictures"""
    for i, n in enumerate(CLIPS):
        sd = -1 if i % 2 == 0 else 1; j = i // 2
        if skip and sd > 0 and j == 0: continue
        shot_panel(s, V(sd * (1.14 + .10 * (j % 2)), 1.0 + far + j * 1.15, 1.64 + .14 * ((j * 2 + i) % 3 - 1)), 1.02, 1.62, clip(n, t * .9 + i), -sd * 52, 0, sat=.75, gain=.95, lit=.7, dim=.85)
def title_hud(s, sp, t, y=430, size=92):
    h = sp["sc"].get("head")
    if h: at = sp["sc"].get("head_at"); t0 = W(sp["line"]["id"], at) - .1 if at else sp["a"] + .15; head(s, h, y, size, t - t0, col=HOT if sp["sc"].get("red") else WHITE, k=1.15 if sp["sc"].get("red") else 1, a=1 - sm(sp["b"] - .15, sp["b"], t), sub=sp["sc"].get("sub"))
    return s
# ------------------------------------------------------------------ scenes without him
def drift(sp, t, loc, lk, le, mv=(.5, .5, .1)):
    """a calm camera that arrives with a little too much speed and settles"""
    z = zt(t, sp["a"], sp["b"]); x = t - sp["a"]; k = math.exp(-x * 7); return V(*loc) + V(mv[0] * (z - .5), mv[1] * z, mv[2] * z) + V(-.9 * k, -1.1 * k, .1 * k), V(*lk) + V(-.5 * k, 0, 0), le
def title(sp):
    ws = sp["sc"]["text"].split("/"); g = np.random.default_rng(4); P_ = np.c_[g.uniform(-3, 3, 90), g.uniform(-1.5, 9, 90), g.uniform(-.6, 4.6, 90)]; near = P_[:, 1] < .9; P_[near, 0] = np.sign(P_[near, 0]) * (1.55 + .45 * abs(P_[near, 0]))      # no photo flies in front of the words
    def f(t, q):
        x = t - sp["a"]; s = stage(*drift(sp, t, (.7, -6.2, 1.55), (0, 0, 2.0), 40, (-1.4, .8, .2)), 0, t, q, focus=6.2, fstop=.6, bg=(.0007, .0009, .0017))
        for i, p in enumerate(P_): y = p + V(0, 0, .10 * math.sin(t + i)); r, u_ = turn(20 * math.sin(i) + 8 * t); s.on(y, r, u_, lambda c, i=i: small(c, thumb(CLIPS[i % len(CLIPS)], t + i * .4), .34, .46, pt(filt=grade(.6, .55))))
        SZ = [min(.62, 2.35 / max(text_w(w.strip("*"), 1, "A", 900, 110, -.02), .1)) for w in ws]; k_ = min(1, 860 / (sum(SZ) * 1.12 * ppu(s, V(0, .3, 2)))); z = lift(s, (0, .3, 2.0), 850)[2] + sum(SZ) * k_ * .56       # the block always stands between the top and the captions
        for i, w in enumerate(ws): e = sp_in(t, sp["a"] + .10 + .18 * i, 3.2, .52); red = w.startswith("*"); w = w.strip("*"); sz = SZ[i] * k_; z -= sz * .5; (extrude(s, w, (0, .3 - 1.5 * (1 - e), z), sz, yaw=(1 - e) * (25 if i % 2 else -25), deep=.07, col=HOT if red else WHITE, k=(.95 if red else 1.1) * (1 + 2 * math.exp(-max(x - .10 - .18 * i, 0) * 8)), side=(.16, .004, .008) if red else (.10, .12, .18)) if e > .02 else None); z -= sz * .62
        A = s.render(floor=.45, glow=[(0, 0, (.035, .0012, .002), 1.4)]); return dust(s, A, 260, t=t)
    return f
def number(sp):
    sc = sp["sc"]; em = strong(sp) or [says(sp)[0]]; v0, v1 = float(sc.get("from", 0)), float(sc["value"]); dec = int(sc.get("decimals", 0)); hit = em[0] + .55
    def f(t, q):
        s = stage(*drift(sp, t, (.3, -4.6, 1.5), (0, 0, 1.62), 40, (-.6, .6, .1)), 0, t, q, focus=4.6, fstop=.6, bg=(.0008, .0010, .0019)); lead = .42 * sm(.6, 2.2, em[0] - sp["a"]) * np.clip((t - sp["a"] - .2) / max(em[0] - .35 - sp["a"] - .2, .1), 0, 1) ** .85; e = float(lead + (1 - lead) * u(em[0] - .35, hit, t)); v = v0 + (v1 - v0) * e; n = 72
        behind(s, sp, t, q, .24)
        yc = 935 if sc.get("sub") else 905; C_ = V(0, .4, 1.62); X_ = s.xy(C_); px = s.px(X_[2]) * 1080 / s.W; C_ = C_ + V((540 - X_[0] * 1080 / s.W) / px, 0, (X_[1] * 1080 / s.W - yc) / px); R_ = (338 if sc.get("sub") else 372) / px                                     # the ring always stays between the heading and the captions
        for i in range(n): a = 2 * math.pi * i / n; on = i / n <= e; d = V(math.sin(a), 0, math.cos(a)); line3(s, [C_ + d * R_, C_ + d * R_ * (1.08 + .05 * (i % 6 == 0))], .007, HOT if on else (.35, .42, .55), 2.8 if on else .6, halo=1.0 if on else .2)
        k = 1 + 1.4 * math.exp(-max(t - hit, 0) * 6) * (t > hit); txt = (sc.get("prefix", "") + f"{v:,.{dec}f}" + sc.get("suffix", "")); sz = min(230, 620 / max(text_w(txt, 1, "A", 900, 104, -.02), .1)); us = min(58, 520 / max(text_w(sc.get("unit", "") or "x", 1, "A", 750, 100, 0), .1)); hud(s, lambda c: (text(c, txt, 540, yc + sz * .1, sz, "A", 900, 104, -.02, "c", pt(HOT, 1, 1.1 * k)), text(c, sc.get("unit", ""), 540, yc + 85 + sz * .1, us, "A", 750, 100, 0, "c", pt(WHITE, sm(sp["a"] + .2, sp["a"] + .5, t))))); src(s, sp, t); title_hud(s, sp, t); A = s.render(floor=.4, glow=[(0, .2, (.05, .002, .003), 1.2)]); return dust(s, A, 240, t=t)
    return f
def chart(sp):
    sc = sp["sc"]; B_ = sc["bars"]; m = max(float(b[1]) for b in B_); a, b_ = says(sp); em = strong(sp); n = len(B_); w = min(.46, 1.75 / n)
    def f(t, q):
        s = stage(*drift(sp, t, (.9, -4.9, 1.75), (0, 0, 1.28), 41, (-1.6, .5, .0)), 0, t, q, focus=4.9, fstop=.5, bg=(.0008, .0010, .0019))
        behind(s, sp, t, q); P0 = lift(s, (0, 0, .6), 1262); z0 = float(P0[2]); H_ = (1262 - (590 if sc.get("head") else 470)) / ppu(s, P0)
        for i, b in enumerate(B_):
            t0 = em[i] - .2 if i < len(em) else sp["a"] + .35 + (b_ - a) * .55 * i / max(n - 1, 1); e = sp_in(t, t0, 1.9, .72); full = H_ * float(b[1]) / m; h = max(full * e, .004); red = len(b) > 2 and b[2]; x = (i - (n - 1) / 2) * w * 1.28; col = HOT if red else (.62, .72, .90); g = sm(sp["a"] + .05 * i, sp["a"] + .35 + .05 * i, t)
            s.on(V(x, -.01, z0 + full * g / 2), (1, 0, 0), UP, lambda c, full=full, g=g, col=col: c.drawRRect(rrect(-w / 2, -full * g / 2, w, full * g, .012), pt(col, .34 * g, .8, stroke=.006)))      # thin outline of what is coming
            if e > .01:
                for y in np.linspace(.20, 0, 7): s.on(V(x, y, z0 + h / 2), (1, 0, 0), UP, lambda c, y=y, h=h, col=col, red=red, t0=t0: c.drawRRect(rrect(-w / 2, -h / 2, w, h, .012), pt(col, 1, (.10 if y > 0 else (.62 if red else .42)) * (1 + 1.5 * math.exp(-max(t - t0, 0) * 5)))))
            pin_(s, V(x, -.02, z0 + h), f"{float(b[1]) * min(max(e, 0), 1):,.{int(sc.get('decimals', 0))}f}" + sc.get("unit", ""), 52, sm(t0, t0 + .2, t), HOT if red else WHITE, -18); pin_(s, V(x, -.02, z0), b[0], min(32, w * 1.20 * ppu(s, V(x, 0, z0)) / max(text_w(b[0], 1, "I", 600), .1)), g * (.55 + .45 * sm(t0 - .2, t0, t)), (.75, .82, .94), 46, "I", 600)
        src(s, sp, t); title_hud(s, sp, t, 400, 78); A = s.render(floor=.45, glow=[(0, 0, (.03, .002, .003), 1.2)]); return dust(s, A, 200, t=t)
    return f
def pin_(s, P, txt, size, a, col, dy, fam="A", wg=850): x, y = s.xy(P)[:2]; k = 1080 / s.W; hud(s, lambda c: text(c, txt, x * k, y * k + dy, size, fam, wg, 100, 0, "c", pt(col, a))) if a > 0 else None
def globe(sp):
    sc = sp["sc"]; P_ = sc.get("points", []); RT = sc.get("route"); em = strong(sp); cen = RT or [p[1:3] for p in P_] or [[78, 20]]; lon0 = float(np.mean([c[0] for c in cen])); lat0 = float(np.mean([c[1] for c in cen]))
    def f(t, q):
        z = zt(t, sp["a"], sp["b"]); s = stage(*drift(sp, t, (0, -4.9, 1.55), (0, 0, 1.55), 42, (.2, .9, .1)), 0, t, q, focus=4.0, fstop=.4, bg=(.0006, .0008, .0016)); C_ = lift(s, (0, 0, 1.55), 905); mesh.world(s, C_, 1.46, 1.0, 1.0, spin=-lon0 + 16 * (1 - z), tilt=min(max(lat0, -35), 50) * .8, real=1.0, sun=(-.6, -.75, .4), night=1.2); at = lambda lo, la, h=1.0: C_ + (np.asarray(s.where(lo, la)) - C_) * h
        if RT:
            e = u(sp["a"] + .4, says(sp)[1] - .1, t); k = np.linspace(0, e, 50); (A0, A1) = (nrm(at(*r) - C_) for r in (RT[0], RT[-1])); om = math.acos(float(np.clip(A0 @ A1, -1, 1))) + 1e-6; L_ = [C_ + .73 * (A0 * math.sin((1 - v) * om) + A1 * math.sin(v * om)) / math.sin(om) * (1.01 + .22 * math.sin(math.pi * v) * min(om, 1)) for v in k]; (line3(s, L_, .012, k=3.0, d=3.0), dot3(s, L_[-1], .03, k=5, d=3.0)) if e > .01 else None
        for i, p in enumerate(P_): t0 = em[i] - .1 if i < len(em) else sp["a"] + .5 + .3 * i; a = sm(t0, t0 + .2, t); (dot3(s, at(p[1], p[2], 1.01), .026, k=5, a=a, d=3.0), pin(s, at(p[1], p[2], 1.02), p[0], p[3] if len(p) > 3 else None, t=t - t0, a=a, bed=.72, size=46, dx=70 if s.xy(at(p[1], p[2], 1.02))[0] * 1080 / s.W < 620 else 20, dy=-120)) if a > 0 else None
        src(s, sp, t); title_hud(s, sp, t); A = s.render(); return dust(s, A, 220, t=t)
    return f
def footage(sp):
    sc = sp["sc"]; N_ = sc["clips"] if "clips" in sc else [sc["clip"]]; n = len(N_); d = sp["b"] - sp["a"]
    def f(t, q):
        x = (t - sp["a"]) / d * n; k = min(int(x), n - 1); fr = x - k; m = k + (float(s5(.72, 1.12, fr)) if k < n - 1 else 0); s = stage(V(.45 * math.sin(m * 1.9) + .10 * math.sin(t * .6), -2.55 + 3.2 * m + .28 * fr, 1.6), V(.30 * math.sin(m * 1.9 + .8), 3.2 * m, 1.62), 40, 1.5 * math.sin(m * 2), t, q, focus=2.5, fstop=.7, bg=(.0008, .0010, .0019))
        for i, c in enumerate(N_):
            if i < m - .62: continue
            shot_panel(s, V(.62 * math.sin(i * 1.9 + .4) * (i > 0), 3.2 * i, 1.64), 1.62, 2.5, picture(c, max(t - sp["a"] - i * d / n, 0) + i), 12 * math.sin(i * 1.9), 0, gain=1.15, lit=.9, tag=None)
        ground(s, .62); src(s, sp, t, .55); tg = (sc.get("tags") or [None] * n)[k]; al = sm(.02, .12, fr) * (1 - sm(.84, .96, fr) * (k < n - 1)); hud(s, lambda c: (c.drawRRect(rrect(48, 222, 40 + text_w(tg, 40, "A", 800, 104), 64, 12), pt((.004, .005, .010), .55 * al)), text(c, tg, 68, 268, 40, "A", 800, 104, paint=pt(WHITE, al, 1.05)))) if tg and al > .01 else None; title_hud(s, sp, t); A = s.render(floor=.4, glow=[(0, 0, (.03, .002, .003), 1.2)]); return dust(s, A, 220, t=t)
    return f
def wrap(txt, size, w, fam="I", wg=600):
    o, l = [], ""
    for x in txt.split():
        if l and text_w(l + " " + x, size, fam, wg) > w: o.append(l); l = x
        else: l = (l + " " + x).strip()
    return o + [l]
def even(txt, size, w, fam="I", wg=600):
    """like wrap, but lines of similar length: no single word is left alone"""
    o = wrap(txt, size, w, fam, wg); k = w
    while len(o) > 1 and len(wrap(txt, size, k * .96, fam, wg)) == len(o): k *= .96
    return wrap(txt, size, k, fam, wg)
def document(sp):
    sc = sp["sc"]; em = strong(sp) or [says(sp)[0] + .4]; mk = sc.get("underline", "")
    def f(t, q):
        z = zt(t, sp["a"], sp["b"]); e = sp_in(t, sp["a"] + .05, 2.0, .7); s = stage(*drift(sp, t, (.25, -3.75, 1.66), (.02, 0, 1.60), 44, (-.5, .5, .0)), 1.2 - 2.4 * z, t, q, focus=2.6, fstop=.6, bg=(.0008, .0010, .0019)); r, up = turn(-9 + 10 * z, 8 * (1 - e))
        def page(c):
            c.drawRRect(rrect(-.72, -.98, 1.44, 1.96, .02), pt((.80, .80, .78), 1, .50)); text(c, sc.get("paper", ""), -.60, -.80, .046, "I", 650, paint=pt((.05, .05, .06), 1, .6)); c.drawRect(skia.Rect.MakeXYWH(-.60, -.765, 1.2, .004), pt((.05, .05, .06), 1, .6)); y = -.60
            for l in wrap(sc.get("heading", ""), .115, 1.2, "A", 850): text(c, l, -.60, y, .115, "A", 850, paint=pt((.03, .03, .04))); y += .13
            y += .05; L_ = wrap("\u201c" + sc["quote"] + "\u201d", .078, 1.2)
            for l in L_:
                text(c, l, -.60, y, .078, "I", 600, paint=pt((.05, .05, .06)))
                for w in [w for w in (mk.split("/") if mk else []) if w in l]: x0 = -.60 + text_w(l[:l.index(w)], .078, "I", 600); g = u(em[0] - .1, em[0] + .55, t); c.drawRect(skia.Rect.MakeXYWH(x0, y + .018, text_w(w, .078, "I", 600) * g, .012), pt(HOT, 1, 1.5))
                y += .108
            for k in range(9): c.drawRRect(rrect(-.60, y + .05 + k * .062, 1.2 - .25 * ((k * 7) % 3 == 0), .018, .006), pt((.45, .45, .46), .6))
        s.on(lift(s, (0, (1 - e) * 1.2, 1.60), 880), r, up, page); ground(s, .88); (None if sc.get("paper") else src(s, sp, t, .55)); A = s.render(); return dust(s, A, 200, t=t)
    return f
def feed(sp):
    sc = sp["sc"]; P_ = sc["posts"]; n = len(P_); d = sp["b"] - sp["a"]
    def f(t, q):
        s = stage(*drift(sp, t, (.5, -3.5, 1.5), (0, 0, 1.62), 42, (-1.0, .5, .0)), 0, t, q, focus=3.4, fstop=.6, bg=(.0008, .0010, .0019)); rows(s, t, far=2.4); H_, G_ = .41, .455; came = [u(sp["a"] + d * i / n - .40, sp["a"] + d * i / n + .05, t) if i else 1.0 for i in range(n)]; m = sum(came); mid = lift(s, (0, 0, 1.8), 850)[2]; top = mid + G_ / 2 * min(m - 1, 2) + G_ * max(m - 3, 0); lim = lift(s, (0, 0, 1.8), 395)[2]
        for i, (who, tx) in enumerate(P_):
            z = top - i * G_; e = sp_in(t, sp["a"] + (d * i / n - .15 if i else .02), 2.4, .65); k = int(len(tx) * u(sp["a"] + d * i / n + .05, sp["a"] + d * (i + .72) / n, t)); a = float(np.clip((lim - z) / .16, 0, 1)) * min(1, max(e, 0) * 1.5) * float(np.clip(1 - (mid - G_ - z) / (.22 * G_), 0, 1)); full = wrap(tx, .060, 1.30 - .12, "I", 500); part = []      # the others make room first, so a new post never crosses the captions
            for l in full: part.append(l[:max(k, 0)]); k -= len(l) + 1                              # the line breaks are fixed beforehand, so no word jumps while it is being typed
            def con(c, w, h, who=who, part=part): c.drawCircle(-w / 2 + .11, -h / 2 + .10, .050, pt(HOT, 1, .8)); text(c, who, -w / 2 + .19, -h / 2 + .118, .050, "I", 700, paint=pt(WHITE)); [text(c, l, -w / 2 + .06, -h / 2 + .235 + .082 * j, .060, "I", 500, paint=pt(WHITE)) for j, l in enumerate(part)]
            if a > .01: glass(s, V(0, (1 - e) * .8, z - .05 * (1 - e)), 1.30, H_, 5 * math.sin(i), 0, con, .04, a, 1.0, fill=.90)
        src(s, sp, t); title_hud(s, sp, t); A = s.render(floor=.4, glow=[(0, 0, (.03, .002, .003), 1.2)]); return dust(s, A, 200, t=t)
    return f
def typing(sp):
    sc = sp["sc"]; a, b = says(sp); SZ, LD, WD = .062, .088, 1.02; lines = wrap(sc["text"], SZ, WD - .17, "I", 500) or [""]
    def f(t, q):
        s = stage(*drift(sp, t, (.35, -3.2, 1.6), (0, 0, 1.62), 44, (-.7, .6, .0)), 0, t, q, focus=3.0, fstop=.6, bg=(.0008, .0010, .0019)); k = int(len(sc["text"]) * zt(t, a - .1, a + .74 * (b - a))); rows(s, t, far=1.0); typed = []
        for l in lines:                                                                              # the line breaks are fixed beforehand, so no word jumps while it is being typed
            if k <= 0 and typed: break
            typed.append(l[:max(k, 0)]); k -= len(l) + 1
        def con(c, w, h):
            text(c, sc.get("label", "prompt"), -w / 2 + .07, -h / 2 + .10, .040, "I", 650, paint=pt(HOT, 1, 1.1))
            for j, l in enumerate(typed): text(c, l, -w / 2 + .07, -h / 2 + .21 + LD * j, SZ, "I", 500, paint=pt(WHITE))
            if (t * 2.2) % 1 < .6: c.drawRect(skia.Rect.MakeXYWH(-w / 2 + .08 + text_w(typed[-1], SZ, "I", 500), -h / 2 + .155 + LD * (len(typed) - 1), .009, .068), pt(HOT, 1, 2.0))
        glass(s, V(0, -.1, 1.66), WD, max(.62, .34 + LD * len(lines)), -6 + 10 * zt(t, sp["a"], sp["b"]), 0, con, .05, min(1, sp_in(t, sp["a"]) * 1.4), 1.2, fill=.90); src(s, sp, t); title_hud(s, sp, t); A = s.render(floor=.45, glow=[(0, 0, (.03, .002, .003), 1.2)]); return dust(s, A, 200, t=t)
    return f
def years(sp):
    sc = sp["sc"]; E_ = sc["events"]; n = len(E_); d = sp["b"] - sp["a"]; em = strong(sp); at = [em[i] - .15 if i < len(em) else sp["a"] + .3 + d * .8 * i / n for i in range(n)]; at[0] = min(at[0], sp["a"] + .15)
    def f(t, q):
        m = sum(u(v - .25, v + .30, t) for v in at[1:]); s = stage(V(1.5 * m - .55, -3.3, 1.75), V(1.5 * m + .05, 0, 1.55), 42, 0, t, q, focus=3.3, fstop=.6, bg=(.0008, .0010, .0019)); behind(s, sp, t, q); line3(s, [V(x, 0, 1.25) for x in np.linspace(-3, 1.5 * m + .35 + .9 * u(sp["a"], sp["a"] + .5, t), 40)], .012, k=3.0)
        for i, ev in enumerate(E_): a = sm(at[i] - .1, at[i] + .12, t); (dot3(s, V(1.5 * i, 0, 1.25), .035, k=5, a=a), extrude(s, str(ev[0]), (1.5 * i, 0, 1.62), .34, deep=.05, k=1.0 + 1.5 * math.exp(-max(t - at[i], 0) * 7), a=a), [s.on(V(1.5 * i, 0, 1.08 - .095 * j), (1, 0, 0), UP, lambda c, l=l, a=a: text(c, l, 0, 0, .072, "I", 600, al="c", paint=pt((.78, .85, .95), a))) for j, l in enumerate(even(ev[1], .072, 1.15))]) if a > 0 else None
        src(s, sp, t); title_hud(s, sp, t); A = s.render(floor=.45, glow=[(1.5 * m, 0, (.03, .002, .003), 1.2)]); return dust(s, A, 200, t=t)
    return f
KIND = dict(presenter=presenter, title=title, number=number, chart=chart, globe=globe, footage=footage, document=document, feed=feed, typing=typing, years=years)
for _s in SP: shot(_s["name"], _s["a"], _s["b"])(KIND[_s["sc"].get("type", "presenter")](_s))
def cues():
    """what the sound department needs to know: (time, kind, strength)"""
    o = []
    for i, s in enumerate(SP):
        k = s["sc"].get("type", "presenter"); o.append((s["a"], "cut", .7 if i else 0)); em = strong(s)
        if k == "title": o += [(s["a"] + .18 + .2 * j, "hit", 1) for j in range(len(s["sc"]["text"].split("/")))]
        if k == "number": o += [((em or [says(s)[0]])[0] - .35, "count", .9), ((em or [says(s)[0]])[0] + .55, "hit", .8)]
        if k in ("chart", "years", "globe"): o += [(e - .15, "rise" if k == "chart" else "ping", .7) for e in em]
        if k in ("feed", "typing"): o.append((says(s)[0], "typing", (says(s)[1] - says(s)[0]) * (.74 if k == "typing" else .9)))
        if k == "document": o.append(((em or [says(s)[0] + .4])[0], "line", .6))
        if k == "presenter": o += [(e - .2, "cloth", .5) for e in em]
        if s["sc"].get("do") == "walk": x = s["a"]; o += [(x + .46 * j, "step", .8) for j in range(1, int((s["b"] - s["a"] - .4) / .46))]
    return sorted(o)
if __name__ == "__main__":
    if sys.argv[1] == "plan": [print(f"{s['name']:14s} {s['a']:7.2f} {s['b']:7.2f}  {s['sc'].get('type', 'presenter'):10s} {s['line']['text'][:70]}") for s in SP]
    else: main(sys.argv)
