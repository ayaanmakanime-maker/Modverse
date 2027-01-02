"""THE FUTURE ARRIVED EARLY: Artemis II (real launch, real photo), the proof no human has read, and NEXUS is concerned."""
from film import *; from stage import _splat; import acts as AC
T9, T9b, T9c, T10, T10b, T10c, T11, T12 = AC.T9, AC.T9b, AC.T9c, AC.T10, AC.T10b, AC.T10c, AC.T11, AC.T12; FLEW, AROUND = W("N09", "flew") - .10, W("N09", "around") - .06
RAW = R + "/footage/raw/"
@functools.lru_cache(2)
def moon_map(): a = cv2.imread(RAW + "geo/moon_4k.jpg")[..., ::-1]; return look.lin(a.astype(np.float32) / 255)
def moon(s, O, r, spin=0.0, sun=(.6, -.5, .25), gain=1.0, depth=None, blur=None, tilt=0.0):
    """the Moon from the colour map of the Lunar Reconnaissance Orbiter (NASA)"""
    V_, F = ball_mesh(193, 97); W0 = V_ * r + np.asarray(O, float); T_ = moon_map(); n_ = nrm(np.array(sun, float)); cs, sn = math.cos(math.radians(spin)), math.sin(math.radians(spin))
    def shade(at, zb, m, ray):
        n = at[..., :3]; n = n / (np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9); x, y, z = n[..., 0] * cs + n[..., 1] * sn, -n[..., 0] * sn + n[..., 1] * cs, n[..., 2]; h, w = T_.shape[:2]; u_, v_ = (np.arctan2(x, -y) / (2 * np.pi) + .5) * w, (.5 - np.arcsin(np.clip(z, -1, 1)) / np.pi) * h; c = tex(T_, u_, v_); g = cv2.cvtColor(c, cv2.COLOR_RGB2GRAY); rel = (tex(T_, u_ + 3, v_ + 2) - tex(T_, u_ - 3, v_ - 2)).mean(-1); l = np.clip((n * n_).sum(-1) + rel * 1.1, 0, 1); return (c * (l ** .8 * 1.5 * gain)[..., None] + c * .004).astype(np.float32)
    k = draw(s, W0, F, V_, shade)
    if k: s.layer(s.depth(O) if depth is None else depth, arr_img(k[0]), k[1], k[2], blur=blur)
    return s
@functools.lru_cache(2)
def _stars(n=900, seed=5): r = np.random.default_rng(seed); return nrm(r.normal(size=(n, 3))), r.random(n) ** 3
def stars(s, A, k=1.0):
    d, b = _stars(); q, z = s.c.project(s.c.loc[0] + d * 50, 0); m = (z > 1) & (q[:, 0] > 0) & (q[:, 0] < s.W) & (q[:, 1] > 0) & (q[:, 1] < s.H); o = np.zeros_like(A); _splat(o, q[m, 0], q[m, 1], (.55 + .8 * b[m]) * s.H / 1920, np.repeat(np.array([[.8, .88, 1.0]]), m.sum(), 0), b[m] * 1.6 * k); return A + o
# ------------------------------------------------------------------ the flat map rolls up into the Earth; the red line lifts off
@shot("S09a", T9, FLEW)
def s09a(t, q):
    x, d = t - T9, FLEW - T9; c = u(T9 - .10, T9 + .78, t); g = u(T9 + .05, T9 + .80, t); z = u(T9 + .55, FLEW + .10, t); s = stage([.10 - .1 * z, -4.15 + 2.1 * z, 1.95 + .15 * z], [0, 0, 1.68 + .12 * z], 40, 0, t, q, bg=(.0008, .0011, .0022)); world(s, (0, 0, 1.78), 1.30 + .18 * c, 1.0, c, spin=70 * u(T9, T9 + 1.0, t) + 8 * x, tilt=17 * c, real=g, sun=(-.75, -.55, .35), hi=.9 * (1 - g), green=.3 * (1 - g)); p = s.where(-80.6, 28.6); hit = t - W("N09", "April")
    if hit > 0 and c > .6:
        n = nrm(p - np.array([0, 0, 1.78])); dot3(s, p + n * .01, .012, k=5, d=.5); rr = (hit * 1.6) % 1; e1 = nrm(np.cross(n, [0, 0, 1.0])); ring_ = [p + n * .012 + (e1 * math.cos(a) + np.cross(n, e1) * math.sin(a)) * (.02 + .12 * rr) for a in np.linspace(0, 6.283, 40)]; line3(s, ring_, .004, k=3, a=1 - rr, d=.49); up_ = u(T9 + .75, FLEW + .05, t)
        if up_ > 0: P = [p + n * (1.5 * up_ * v) + np.array([.25, -.2, .5]) * (up_ * v) ** 2 for v in np.linspace(0, 1, 30)]; line3(s, P, .009, k=4, d=.45)
    A = s.render(floor=.32 * (1 - z), glow=[(0, 0, (.006, .010, .020), 1.8)]); return stars(s, A, .8 * c)
@shot("S09b", FLEW, AROUND)
def s09b(t, q):
    """the real launch (NASA, 1 April 2026)"""
    x = t - FLEW; s = stage([0, 0, 0], [0, 1, 0], 50, 0, t, q); n = "a2_rise"; k = 1.07 + .05 * x; h = 36 / 50 * 10 * k; backdrop(s, clip(n, 8.9 + 2.4 * x, loop=False), (0, 10, .12 - .25 * x), h * 16 / 9, sat=.95, gain=1.12, h=h); hud(s, lambda c: c.drawRect(skia.Rect.MakeXYWH(0, 0, 1080, 760), pt(shader=grad((0, 0), (0, 760), [(0, (.004, .008, .018), .80, 1), (1, (.004, .008, .018), 0, 1)])))); head(s, "ARTEMIS II", 392, 150, x + .16, sub="lift-off, 1 April 2026", subs=.24); source(s, "Footage: NASA", 1); A = s.render(); return A * (1 + 3.5 * math.exp(-x * 14))
# ------------------------------------------------------------------ around the far side: the line bends around the Moon and runs home
ME, EE = np.array([0, 0, 1.55]), np.array([-.55, 13.0, 4.3])
@functools.lru_cache(1)
def lunar(n=400): return flow(np.linspace(0, 1, n), [(0, EE), (.24, (2.7, 6.0, 2.9)), (.42, (1.42, .5, 1.70)), (.50, (.62, -1.05, 1.62)), (.56, (-.45, -1.12, 1.60)), (.66, (-1.40, .35, 1.72)), (.82, (-2.3, 6.0, 2.9)), (1, EE)])
@shot("S09c", AROUND, T9b)
def s09c(t, q):
    x, d = t - AROUND, T9b - AROUND; z = u(0, d + .15, x); s = stage([1.55 - 1.5 * z, -4.5 + .9 * z, 1.45 + .75 * z], np.array([.15, 0, 1.75]) * (1 - z) + np.array([-.1, 2.0, 2.55]) * z, 36 + 16 * z, 5 - 7 * z, t, q, focus=4.3, fstop=.35, bg=(.0003, .0004, .0008)); moon(s, ME, 1.0, 190 + 16 * z, sun=(.80, -.30, .26), gain=.50); world(s, EE, 1.5, 1.0, 1.0, spin=100, tilt=10, real=1.0, sun=(.62, -.42, .30)); L = lunar(); v = .26 + .36 * (x / d) ** .9; n = int(v * 399); far = L[:, 1] > .2; line3(s, L[max(0, n - 260):n + 1], .011, k=3.3); dot3(s, L[n], .024, k=7, d=s.depth(L[n]) - .05); head(s, "ORION", 392, 150, x + .12, sub="four people on board", subs=.24); A = s.render(); return stars(s, A, .9)
# ------------------------------------------------------------------ the real photograph: Earth goes down behind the Moon
@functools.lru_cache(2)
def earthset(w=1620):
    """cuts the crew's photo along the edge of the Moon, so Earth and Moon can move at different distances; nothing is painted in"""
    a = cv2.imread(RAW + "nasa_art002e021278.jpg"); H, W_ = a.shape[:2]; cw = int(H * 9 / 16 * 1.12); x0 = int(W_ * .475 - cw / 2); a = a[:, x0:x0 + cw]; k = w / cw; a = cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); h = a.shape[0]; g = cv2.GaussianBlur(a, (0, 0), 2).astype(np.float32).max(-1); xs = np.arange(0, w, 6); top = np.array([np.argmax(g[int(h * .3):, i] > 26) + int(h * .3) for i in xs]); ex = (xs < w * .18) | (xs > w * .80); p = np.polyfit(xs[ex], top[ex], 2); y = np.polyval(p, np.arange(w)) + 5; yy = np.arange(h)[:, None]; m = np.clip((yy - y[None]) / 2.2 + .5, 0, 1).astype(np.float32); l = look.lin(a[..., ::-1].astype(np.float32) / 255); fg = np.dstack([l * m[..., None], m]); return arr_img(l), arr_img(fg), h / w, float(y[w // 2] / h)
@shot("S09d", T9b, T9c)
def s09d(t, q):
    x, d = t - T9b, T9c - T9b; z = x / d; im, fg, ar, lim = earthset(); s = stage([0, 0, 0], [0, 1, 0], 50, 0, t, q, bg=(0, 0, 0)); w = 1080 * 1.12; k = 1.06 - .05 * z; f0 = W("N09", "farther"); cnt = 384400 + (406771 - 384400) * float(u(f0 - .1, f0 + 1.25, t)) if t > f0 - .1 else 384400
    def pic(im_, dy, kk, gain): return lambda c: (c.save(), c.translate(540, 960 + dy), c.scale(kk, kk), c.drawImageRect(im_, skia.Rect.MakeWH(im_.width(), im_.height()), skia.Rect.MakeXYWH(-w / 2, -w * ar / 2, w, w * ar), SMP, pt(filt=grade(1.06, gain))), c.restore())
    hud(s, pic(im, 96 + 24 * z, k, 1.45)); hud(s, pic(fg, 96 - 40 * z, k + .05 * z, 1.45)); ap = W("N09", "human")
    hud(s, lambda c: (text(c, f"{int(round(cnt)):,}", 540, 486, 168, "A", 900, 106, -.02, "c", pt(WHITE, sm(0, .12, x), 1.15)), text(c, "KM FROM HOME", 540, 562, 40, "I", 700, track=.16, al="c", paint=pt(HOT, sm(.1, .3, x), 1.25)), text(c, "252,756 miles", 540, 616, 32, "I", 500, track=.02, al="c", paint=pt((.66, .74, .88), sm(f0 + 1.0, f0 + 1.3, t))))); source(s, "Real photo: Artemis II crew, 6 April 2026 (NASA)", sm(.1, .4, x)); A = s.render(); return A * (1 + 2.0 * math.exp(-x * 12))
# ------------------------------------------------------------------ NEXUS under the Earth
@shot("S09e", T9c, T10)
def s09e(t, q):
    loc, lk, le = AC.CAMS["S09"](t); x = t - T9c; s = stage(loc, lk, le, 0, t, q, focus=3.45, fstop=.5, bg=(.0002, .0003, .0007)); im = still("nasa_art002e023175", 2600); backdrop(s, im, (-3.2 + .5 * x, 31, 7.6), 56, sat=.98, gain=1.0, blur=2.0, mir=True); nx(s, "S09", t, T9c, 3.4); P = np.array([[-7 + 14 * v, 3.2 + .8 * math.sin(v * 5), .02] for v in np.linspace(0, 1, 60)]); line3(s, P, .012, k=2.2, a=.9); source(s, "Real photo: Artemis II crew (NASA)", sm(.1, .4, x)); A = s.render(floor=.62, rough=3.0, glow=[(0, .1, (.006, .012, .026), 1.6)]); return dust(s, A, 160, t=t, k=.5)
# ------------------------------------------------------------------ the proof: the zeta function on its critical line, as the red line
@functools.lru_cache(1)
def zeta(): d = np.load(G + "zeta.npz"); return d["t"], np.stack([d["re"], 0 * d["re"], d["im"]], 1), d["zeros"]
@shot("S10a", T10, T10b)
def s10a(t, q):
    x, d = t - T10, T10b - T10; z = x / d; tt, Z, zr = zeta(); pr = W("N10", "proof"); hu = W("N10", "humanity"); YR = W("N10", "hundred"); SY = .34; pos = 3.0 + 40.0 * (.12 * z + .88 * u(-.3, d + .2, x)); cy = pos * SY; a = .6 + 1.5 * z; s = stage([1.55 * math.sin(a), cy - 4.6, 1.75 + .95 * math.cos(a * .8)], [0, cy + .6, 2.02], 38, 6 * math.sin(a), t, q, focus=5.0, fstop=.45, bg=(.0006, .0008, .0017)); O = np.array([0, 0, 1.6]); i0, i1 = int(max(0, (pos - 12)) * 100), int(min(80, pos + 2.2 + 3.5 * z) * 100); P = np.stack([Z[:, 0] * .42, tt * SY, Z[:, 2] * .42], 1) + O
    ax_ = [O + [0, v * SY, 0] for v in np.linspace(max(pos - 12, 0), pos + 26, 60)]; line3(s, ax_, .004, (.45, .58, .80), .9, .8, halo=0, core=False)
    for v in np.arange(math.floor(max(pos - 10, 0) / 5) * 5, pos + 26, 5): s.on(O + [0, v * SY, 0], [1, 0, 0], UP, lambda c, v=v: c.drawCircle(0, 0, .42, pt((.40, .52, .74), .30, .55, stroke=.0035)), mir=False)
    line3(s, P[i0:i1:4], .017, k=3.4); dot3(s, P[i1 - 1], .034, k=7)
    for g_ in zr:
        if g_ < pos + 2.2 + 3.5 * z and g_ > pos - 12: dot3(s, O + [0, g_ * SY, 0], .020, (.75, .88, 1.0), 4.5, 1.0, .7)
    yr = 1859 + 167 * float(u(pr + .15, W("N10", "years") + .15, t)); hud(s, lambda c: c.drawRect(skia.Rect.MakeXYWH(0, 0, 1080, 760), pt(shader=grad((0, 0), (0, 760), [(0, (.0006, .0008, .0017), 0, 1), (.30, (.0006, .0008, .0017), .90, 1), (.68, (.0006, .0008, .0017), .86, 1), (1, (.0006, .0008, .0017), 0, 1)])))); head(s, "1859" if yr < 1859.5 else str(int(round(yr))), 486, 190, x - .15, sub="Riemann hypothesis: open question" if yr < 2025.5 else "computer-checked proof, 20 November", subs=.185, col=WHITE if yr < 2025.5 else HOT, k=1 if yr < 2025.5 else 1.15); source(s, "Levent Alpöge, with an AI; not yet reviewed by a journal", sm(pr - .2, pr + .1, t)); A = s.render(); return dust(s, A, 240, t=t, k=.8)
# ------------------------------------------------------------------ seventeen million lines
KEYW = {"theorem", "lemma", "by", "have", "fun", "simp", "rw", "exact", "def", "variable", "open", "namespace", "end", "refine", "apply", "obtain", "instance", "section", "intro", "using", "at", "from", "with", "calc", "import", "public", "noncomputable", "only"}
@functools.lru_cache(8)
def codepage(j, w=1500, h=2000, n=50, FB=skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf") if os.path.exists("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf") else None):
    """a page of authentic Lean 4 code from Mathlib (Apache 2.0)"""
    L = []
    for f in sorted(glob.glob(R + "/assets/lean/*.lean")): L += [l.rstrip().replace("\t", "  ") for l in open(f, encoding="utf8").read().split("\n")[14:] if l.strip()]
    L = L[(j * 173) % (len(L) - n):][:n]; A = np.zeros((h, w, 4), np.uint8); S_ = skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(w, h, skia.ColorType.kRGBA_8888_ColorType, PRE, SRGB), A, w * 4); c = S_.getCanvas(); f = font(25, "I", 500); fb = skia.Font(FB, 23) if FB else f; has = functools.lru_cache(None)(lambda ch: f.unicharToGlyph(ord(ch)) != 0)
    def put_(wd, x, y, p):
        """letters that Inter does not have (ℝ, ⌊, ∑ ...) come from DejaVu, like in any code editor"""
        if all(map(has, wd)): c.drawString(wd, x, y, f, p); return f.measureText(wd)
        x0 = x
        for ch in wd: g_ = f if has(ch) else fb; c.drawString(ch, x, y, g_, p); x += g_.measureText(ch)
        return x - x0
    for i, l in enumerate(L):
        y = (i + .8) * h / n; x = 16 + 13 * (len(l) - len(l.lstrip())); c.drawString(str(400 + i + j * n), 6, y, font(15, "I", 400), pt((.20, .26, .38)))
        for wd in l.split():
            b = wd.strip("()[]{}⟨⟩:,;."); col = (1, .12, .12) if b in KEYW else (.95, .72, .42) if b[:1].isdigit() else (.34, .43, .56) if l.lstrip().startswith(("--", "/-", "!")) else (.62, .74, .96); x += put_(wd, 46 + x, y, pt(col)) + 9
            if x > w - 60: break
    del c, S_; return skia.Image.fromarray(A.copy(), skia.ColorType.kRGBA_8888_ColorType, PRE, SRGB)
WY, TWc, THc = 3.6, 1.5, 2.0                                                                    # the wall stands at y = 3.6
def wall(s, t, gain=1.0, light=(.6, 2.2, 3.0), x0=-7, x1=7, z1=17, blur=None, mir=True, scroll=0.0, far=(1.0, 1.0, 1.0)):
    """a wall of code; light: x, z and radius of the lit part"""
    r, up = turn(0); a = s.c.loc[0]
    for i in range(int(math.floor(x0 / TWc)), int(math.ceil(x1 / TWc))):
        for j in range(0, int(math.ceil(z1 / THc))):
            O = np.array([(i + .5) * TWc, WY, ((j + 1.0) * THc + scroll) % (math.ceil(z1 / THc) * THc) - THc / 2]); px_, py_, pz = s.xy(O)
            if pz < .1: continue
            m = 1.3 * s.f / pz
            if px_ < -m or px_ > s.W + m or py_ < -m or py_ > s.H + m: continue
            e = math.hypot(O[0] - light[0], O[2] - light[1]); k = gain * (.16 + 1.25 * math.exp(-(e / light[2]) ** 2)); im = codepage((i * 5 + j * 11) % 9); s.on(O, r, up, lambda c, im=im, k=k, z=O[2]: (c.save(), c.clipRect(skia.Rect.MakeXYWH(-TWc, -THc, 2 * TWc, THc + min(z, THc))), c.drawImageRect(im, skia.Rect.MakeWH(im.width(), im.height()), skia.Rect.MakeXYWH(-TWc / 2 * .97, -THc / 2, TWc * .97, THc), SMP, pt(filt=grade(1.0, round(k, 2), far))), c.restore()), blur=blur, mir=mir)
    return s
@shot("S10b", T10b, T10c)
def s10b(t, q):
    x, d = t - T10b, T10c - T10b; z = float(u(-.2, d + .1, x)); dist = .62 * math.exp(2.75 * z ** 1.15); rl = 1 - u(.0, .8 * d, x); s = stage([.55 + .55 * rl, WY - dist, 2.55 - .9 * z + .25 * rl], [.55 - .5 * z, WY, 2.60 + 1.9 * z ** 2], 34, -7 * (1 - z), t, q, focus=dist, fstop=.28, bg=(.0006, .0008, .0016)); wall(s, t, 1.1, (.55, 3.0, 1.6 + 4.5 * z), scroll=-.9 * x); cx, cz = .55 - .2 * z, 2.55; n = 17e6 * float(u(W("N10", "seventeen") - .05, W("N10", "lines") + .30, t)) ** 1.6
    hud(s, lambda c: (c.drawRect(skia.Rect.MakeXYWH(0, 0, 1080, 840), pt(shader=grad((0, 0), (0, 840), [(0, (.003, .004, .008), .96, 1), (.70, (.003, .004, .008), .975, 1), (1, (.003, .004, .008), 0, 1)]), a=sm(-.05, .25, x))), text(c, ("≈ " if n > 16.99e6 else "") + f"{int(n / 1000) * 1000:,}", 540, 520, 134, "A", 900, 104, -.02, "c", pt(WHITE, sm(0, .15, x), 1.2)), text(c, "LINES OF CODE", 540, 586, 34, "I", 700, track=.16, al="c", paint=pt(HOT, sm(.1, .4, x), 1.25)))); source(s, "Code shown: Mathlib for Lean 4 (Apache 2.0)", sm(.2, .5, x)); return s.render(floor=.4, glow=[(.3, 2.6, (.010, .014, .024), 1.8)])
@shot("S10c", T10c, T11)
def s10c(t, q):
    loc, lk, le = AC.CAMS["S10"](t); s = stage(loc, lk, le, 0, t, q, focus=3.5, fstop=.55, bg=(.0005, .0007, .0014)); wall(s, t, .85, (.3, 2.4, 3.4), scroll=-.25 * (t - T10c) - 1.1); P = np.array([[-7 + 14 * v, 1.15, .012] for v in np.linspace(0, 1, 30)]); line3(s, P, .012, k=2.4); nx(s, "S10", t, T10c, 3.5); A = s.render(floor=.55, glow=[(.1, 1.8, (.014, .018, .030), 1.6)]); return dust(s, A, 200, t=t, k=.7)
@shot("S11", T11, T12)
def s11(t, q):
    loc, lk, le = AC.CAMS["S11"](t); s = stage(loc, lk, le, 0, t, q, focus=1.62, fstop=1.2, bg=(.0006, .0008, .0016)); backdrop(s, clip("server", (t - T11) * .6), (0, 6.5, 1.7), 10.5, sat=.75, gain=.42, tint=(.75, .9, 1.15), blur=15); r = np.random.default_rng(8)
    for i in range(26): p = np.array([r.uniform(-1.7, 1.7), r.uniform(2.5, 5.5), r.uniform(.4, 3.2)]); dot3(s, p, .012 + .012 * r.random(), HOT if i % 3 else (.45, .65, 1.0), 2.6 * (.6 + .4 * math.sin(t * (1 + r.random() * 2) + i)), 1, 0, blur=15)
    nx(s, "S11", t, T11, 1.62); A = s.render(); return dust(s, A, 130, t=t, k=.5, box=(3, 3, 3.2))
