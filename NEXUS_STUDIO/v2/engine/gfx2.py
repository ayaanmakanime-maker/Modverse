"""Picture tools of version 2: pictures for the windows and screens inside the sets, confetti that flutters like paper, frozen time, counters, type and labels that stand in the room.
Functions of version 1 that are still good are borrowed from its source files (borrow), so version 1 stays untouched."""
import ast
from film2 import *
import places as PL, clockwork as CW, mech as K, acts2 as A2
from mesh import marble, world, ball, draw as mdraw, put, tex, grid as mgrid, sphere, world_tex, equal_earth, mercator
from cues import T0, T1, PUSH0, FLING, STEPB, LET, SNAP
V = lambda *a: np.array(a, float); G = R + "/assets/geo/"; RAW = R + "/footage/raw/"; MON = PL.MON
from stage import _splat, BINS as LENS_BINS
def borrow(file, *names, into=None):
    """takes single functions or tables out of a chapter of version 1"""
    src = open(f"{R}/engine/{file}.py", encoding="utf8").read(); want = set(names)
    for n in ast.parse(src).body:
        ids = {n.name} if isinstance(n, (ast.FunctionDef, ast.ClassDef)) else {e.id for t in n.targets for e in (t.elts if isinstance(t, ast.Tuple) else [t]) if isinstance(e, ast.Name)} if isinstance(n, ast.Assign) else set()
        if ids & want: exec(compile(ast.Module([n], []), f"{file}.py", "exec"), globals() if into is None else into); want -= ids
    assert not want, want
borrow("ch0", "ripple", "drain"); borrow("ch2", "moon_map", "_stars", "zeta", "KEYW", "codepage"); borrow("ch3", "POSTS", "post", "heart", "feed", "AI", "wrap", "avatar", "aifeed", "eye_icon"); borrow("ch4", "SEA", "sea", "ypage", "sign", "CHAT", "chat", "person", "star")
def has(n): return os.path.isdir(f"{R}/footage/work/{n}") and len(os.listdir(f"{R}/footage/work/{n}")) > 8
def first(*n): return next((x for x in n if has(x)), n[-1])
# ------------------------------------------------------------------ footage as light
@functools.lru_cache(90)
def _lf(name, i, w): a = cv2.imread(f"{R}/footage/work/{name}/{i:04d}.jpg"); h = int(round(a.shape[0] * w / a.shape[1])); return look.lin(cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA if w < a.shape[1] else cv2.INTER_CUBIC)[..., ::-1].astype(np.float32) / 255)
@functools.lru_cache(100)
def _cnt(name): return len(glob.glob(f"{R}/footage/work/{name}/*.jpg"))
def lf(name, t, w=640):
    """frame of a real clip at t seconds as linear light, w pixels wide; plays there and back when it is too short"""
    n = _cnt(name); i = int(math.floor(t * 30 + 1e-6)) % max(2 * n - 2, 1); return _lf(name, 2 * n - 2 - i if i >= n else i, w)
def crop(a, w, h, fx=.5, fy=.5, zoom=1.0):
    """cuts a w x h picture out of a larger one, keeping its shape"""
    H, W_ = a.shape[:2]; k = max(w / W_, h / H) * zoom; sw, sh = w / k, h / k; x, y = (W_ - sw) * fx, (H - sh) * fy; M = np.float32([[1 / k, 0, x + .5 / k - .5], [0, 1 / k, y + .5 / k - .5]]); return cv2.warpAffine(a, M, (w, h), flags=(cv2.INTER_AREA if k < .7 else cv2.INTER_LINEAR) | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
def sat(a, s=.8, gain=1.0, tint=(1, 1, 1)): l = (a @ np.float32([.2126, .7152, .0722]))[..., None]; return ((l + (a - l) * s) * np.float32(tint) * gain).clip(0)
@functools.lru_cache(40)
def _oval(h, w, p=2.0): y, x = np.mgrid[0:h, 0:w].astype(np.float32); return (1 - np.clip(np.hypot((x - w / 2) / (w / 2), (y - h / 2) / (h / 2)), 0, 1) ** p)[..., None]
def addpic(A, a, x, y, gain=1.0, oval=True):
    """adds a picture to another one; x, y: its middle in pixels"""
    h, w = a.shape[:2]; X, Y = int(round(x - w / 2)), int(round(y - h / 2)); x0, y0, x1, y1 = max(X, 0), max(Y, 0), min(X + w, A.shape[1]), min(Y + h, A.shape[0])
    if x1 <= x0 or y1 <= y0: return A
    q = a[y0 - Y:y1 - Y, x0 - X:x1 - X]; m = _oval(h, w)[y0 - Y:y1 - Y, x0 - X:x1 - X] if oval else 1; A[y0:y1, x0:x1] += q * m * gain; return A
FIRE = [("fw_gold", .8, 0, 13.6, 17, 1.5), ("fw_palm", 3.0, 7.5, 15.4, 15, 1.5), ("fw_white", 2.0, -8.0, 11.2, 13, 1.0), ("fw_red", 1.0, 3.2, 9.6, 12, 1.2), ("fw_rise", 1.5, -11.5, 16.2, 13, 1.1), ("fw_gold", 4.1, 12.5, 10.6, 14, 1.2), ("fw_palm", 5.6, -4.0, 17.4, 14, 1.3)]
@functools.lru_cache(6)
def _city(i, fire, w, town):
    """46 x 27 m picture behind the round window: the night city and real fireworks"""
    t = i / 30; m = w / 46; h = int(27 * m); A = np.zeros((h, w, 3), np.float32); y = np.linspace(20.7, -6.3, h)[:, None, None]; A += np.float32([.010, .013, .030]) * np.exp(-np.maximum(y - 3, 0) / 9) + np.float32([.0016, .0024, .007])
    c = sat(lf("city_hk", t * .5, int(47 * m)), .8, 1.25, (1.0, .96, 1.05))[:, :w]; ch, cw = c.shape[:2]; y0 = int((20.7 - 9.6) * m); q = np.clip(np.linspace(0, 1, ch) / .42, 0, 1)[:, None, None] ** 1.4; e = min(ch, h - y0); x0 = (w - cw) // 2; A[y0:y0 + e, x0:x0 + cw] = A[y0:y0 + e, x0:x0 + cw] * (1 - q[:e]) + c[:e] * q[:e] * town
    if fire > 0: [addpic(A, sat(lf(n, max(o + t, 0), int(p * m)), .95, 1, (1, .95, .92)), (x + 23) * m, (20.7 - z) * m, g * fire) for n, o, x, z, p, g in FIRE if has(n)]
    return A
def city(t, fire=1.0, gain=1.0, w=1100, town=1.0): return _city(int(round(max(t, 0) * 30)), round(fire, 2), w, town) * gain
# ------------------------------------------------------------------ the sky where a set has no walls
@functools.lru_cache(2)
def _startex(w=4096, seed=4):
    """a fictional star field for backgrounds (equirectangular)"""
    h = w // 2; A = np.zeros((h, w, 3), np.float32); r = np.random.default_rng(seed); n = 9000; d = nrm(r.normal(size=(n, 3))); band = nrm(np.array([.35, .5, .8])); g = r.normal(size=(9000, 3)); g = nrm(g - (g @ band)[:, None] * band * (1 - .16 * np.abs(r.normal(size=(9000, 1))))); D = np.concatenate([d, g]); b = np.r_[r.random(n) ** 7 * 7 + .10, r.random(9000) ** 9 * 3 + .05]; u = ((np.arctan2(D[:, 0], D[:, 1]) / (2 * np.pi) + .5) * w).astype(int) % w; v = ((np.arccos(D[:, 2]) / np.pi) * h).astype(int).clip(1, h - 2); c = np.stack([.82 + .3 * r.random(len(D)), .86 + .08 * r.random(len(D)), .84 + .35 * r.random(len(D))], 1); np.add.at(A, (v, u), c * b[:, None]); big = b > 2.2; [np.add.at(A, (v[big] + dy, (u[big] + dx) % w), c[big] * b[big, None] * .30) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]; return cv2.GaussianBlur(A, (0, 0), .55) * 1.6
def stars_at(k=1.0, seed=4):
    def f(D, s): T = _startex(seed=seed); h, w = T.shape[:2]; return SV.rmap(T, ((np.arctan2(D[:, 0], D[:, 1]) / (2 * np.pi) + .5) * w).astype(np.float32), (np.arccos(np.clip(D[:, 2], -1, 1)) / np.pi * h).astype(np.float32), cv2.BORDER_WRAP) * k
    return f
def planet(s, O, r, lon=0.0, tilt=0.0, sun=(.8, -.4, .3), night=1.0, gain=1.0, real=1.0, blur=None, depth=None, a=1.0, atm=1.0):
    """the real Earth (NASA Blue and Black Marble) with its thin shining air, as a ball in space; returns place(lon, lat, k)"""
    O = np.asarray(O, float); world(s, O, 2 * r, 1.0, 1.0, spin=-lon, tilt=tilt, real=real, sun=sun, night=night, blur=blur, depth=depth, ss_=1, a=a); w0 = s.where; x, y, z = s.xy(O); q = s.f / z * r; S_ = nrm(np.array(sun, float)); e = s.c.R[0]; dx, dy = float(S_ @ e[0]), float(S_ @ e[1])
    if atm: s.add((depth or s.depth(O)) + r * .2, lambda c: c.drawCircle(x, y, q * 1.16, pt(add=True, shader=rgrad((x + dx * q * .10, y - dy * q * .10), q * 1.16, [(0, (.25, .5, 1), .0, 1), (.84, (.25, .52, 1), .50 * a, .9 * atm), (.92, (.20, .45, 1), .13 * a, .7 * atm), (1, (.2, .4, 1), 0, 1)]))), blur, False)
    return lambda lo, la, k=1.006: O + (np.asarray(w0(lo, la)) - O) * k
# ------------------------------------------------------------------ confetti: thin paper tumbles, slips sideways and sinks; one clock (tau) can stop it or run it backwards
CF = np.array([(.92, .030, .045), (.90, .88, .86), (.95, .62, .20), (.30, .46, .95), (.55, .012, .02), (.80, .82, .88)])
@functools.lru_cache(8)
def _paper(n, seed): r = np.random.default_rng(seed); return r.random((n, 3)), r.random((n, 8)), nrm(r.normal(size=(n, 3)) * [1, 1, .25])
def paper(n, seed, tau, box, fall=.62, burst=None):
    """places (n,3) and the two edge directions of every piece at time tau; burst: (place, speed, start) blown out of a point"""
    p, q, ax = _paper(n, seed); b = np.array(box, float); L = b[:, 1] - b[:, 0]; w = 2 * np.pi * (.45 + 1.15 * q[:, 0]); ph = 6.283 * q[:, 1]; v = fall * (.62 + .76 * q[:, 2]); a = w * tau + ph; slip = .42 * v / w; z = (p[:, 2] * L[2] - v * tau - .30 * v / w * np.sin(2 * a)) % L[2]; dirx, diry = np.cos(6.283 * q[:, 3]), np.sin(6.283 * q[:, 3])
    P = np.stack([b[0, 0] + p[:, 0] * L[0] - 2.2 * slip * np.cos(a) * dirx + .05 * np.sin(.7 * tau + ph), b[1, 0] + p[:, 1] * L[1] - 2.2 * slip * np.cos(a) * diry, b[2, 0] + z], 1)
    if burst is not None:
        O, sp, t0 = burst; x = max(tau - t0, 0); d = nrm(ax + [0, 0, .55]) * (sp * (.35 + .9 * q[:, 4:5])); dr = 1.7 + 1.2 * q[:, 5:6]; P = np.asarray(O, float) + d * (1 - np.exp(-dr * x)) / dr + np.stack([0 * v, 0 * v, -v * np.maximum(x - .35, 0) - .25 * v / w * np.sin(2 * a)], 1) + np.stack([slip * np.cos(a) * dirx, slip * np.cos(a) * diry, 0 * v], 1); P[:, 2] = np.maximum(P[:, 2], .006)
    e = np.stack([-diry, dirx, .25 * (q[:, 6] - .5)], 1); e = nrm(e); u0 = nrm(np.cross(e, [0, 0, 1.0])); U2 = u0 * np.cos(a)[:, None] + np.cross(e, u0) * np.sin(a)[:, None]; return P, e, U2, q
def confetti2(s, tau, n=260, seed=3, box=((-3, 3), (-3.5, 4.5), (0, 5.2)), size=(.016, .026), k=1.0, key=(-.35, -.45, .82), dt=1 / 60, fall=.62, burst=None, a=1.0, cols=None, near=.30, avoid=()):
    """paper in the room, hidden by the set, blurred by the lens and by its own movement (dt: how long the shutter is open in paper time)"""
    C_ = CF if cols is None else np.array(cols); cp = 5 if abs(dt) > 1e-4 else 1                        # five moments while the shutter is open; between them every piece is drawn as often as its own way needs
    J = [paper(n, seed, tau + d, box, fall, burst) for d in (np.linspace(-dt / 2, dt / 2, cp) if cp > 1 else (0,))]; P0, e, U2, q = J[len(J) // 2]; kl = nrm(np.array(key, float)); N = np.cross(e, U2); l = np.abs(N @ kl); col = C_[(q[:, 7] * len(C_)).astype(int)] * (.10 + .95 * l[:, None]) * k; h = nrm(kl - nrm(P0 - s.c.loc[0])); col = col + (np.clip(np.abs((N * h).sum(-1)), 0, 1) ** 60)[:, None] * 5 * k; sz = (.7 + .6 * q[:, 5])[:, None]; Q = []
    for P, e_, U_, _ in J: E1, E2 = e_ * size[0] * sz, U_ * size[1] * sz; c4_ = np.stack([P - E1 - E2, P + E1 - E2, P + E1 + E2, P - E1 + E2], 1); x, z = s.c.project(c4_, 0); Q.append((x, z))
    x0, z0 = Q[len(Q) // 2]; d = z0.mean(1); cx, cy = x0[..., 0].mean(1), x0[..., 1].mean(1); ok = (z0.min(1) > near) & (cx > -60) & (cx < s.W + 60) & (cy > -60) & (cy < s.H + 60); al = np.full(n, a)
    if hasattr(s, "Z") and not isinstance(s.Z, type(None)): X, Y = np.clip(cx.astype(int), 0, s.W - 1), np.clip(cy.astype(int), 0, s.H - 1); ok &= s.Z[Y, X] > d - .03
    for c_, r_ in avoid: qx, qy, qz = s.xy(c_); g = np.hypot(cx - qx, cy - qy) / (s.px(qz) * r_); al = np.where(d < qz, al * np.clip((g - 1) / .5, 0, 1), al)
    QX = np.stack([x for x, _ in Q]); way_ = np.hypot(*np.moveaxis(np.diff(QX, axis=0), -1, 0)).max(-1).sum(0) if len(Q) > 1 else np.zeros(n); mvp = np.hypot(*(Q[-1][0].mean(1) - Q[0][0].mean(1)).T) if len(Q) > 1 else np.zeros(n); ext = np.maximum(s.f / np.maximum(d, .05) * size[1] * 1.4, .6); w = al / (1 + .55 * np.maximum(mvp / ext - .4, 0)); idx = np.where(ok & (w > .01))[0]; idx = idx[np.argsort(-d[idx])]
    cb = np.array([0 if (c_ := s.coc(float(v))) < 1.3 else 1 + int(np.argmin([abs(math.log(b_ / c_)) for b_ in LENS_BINS[1:]])) for v in d[idx]]); cut = [k_ for k_ in range(1, len(idx)) if cb[k_] != cb[k_ - 1]]       # every piece gets the blur of its own distance
    for bn in (g_ for G_ in np.split(idx, cut) for g_ in np.array_split(G_, max(1, len(G_) // 40))) if len(idx) else ():
        def go(c, bn=bn):
            for i in bn:
                if way_[i] > 130:                                                                   # very fast: the whole area the piece sweeps over, as one shape
                    p_ = skia.Path(); [p_.addPoly([skia.Point(float(u_), float(v_)) for u_, v_ in cv2.convexHull(np.concatenate([QX[j, i], QX[j + 1, i]]).astype(np.float32))[:, 0]], True) for j in range(len(Q) - 1)]; c.drawPath(p_, pt(tuple(col[i]), float(w[i]))); continue
                m = int(np.clip(way_[i] / 1.6, 1, 90)); u = np.linspace(0, len(Q) - 1, m) if m > 1 else np.array([(len(Q) - 1) / 2]); j = np.minimum(u.astype(int), max(len(Q) - 2, 0)); g = (u - j)[:, None, None]; X_ = QX[j, i] * (1 - g) + QX[np.minimum(j + 1, len(Q) - 1), i] * g; pp = pt(tuple(col[i]), float(1 - (1 - min(w[i], .995)) ** (1 / m) if m > 1 else w[i]))
                for x in X_: p_ = skia.Path(); p_.addPoly([skia.Point(float(u_), float(v_)) for u_, v_ in x], True); c.drawPath(p_, pp)
        s.add(float(np.median(d[bn])), go, None, False)
    return s
# ------------------------------------------------------------------ type
def mask_type(c, txt, x, y, size, t, fam="A", wght=900, wdth=108, track=-.015, al="c", col=WHITE, k=1.0, a=1.0, gap=.026, d=.46, out=9e9, rise_=1.06, shade=None, ghost=.0):
    """letters come up out of an invisible edge, each a little later, and leave upwards; the line is always complete and still while it is read"""
    g, w = glyphs(txt, fam, int(wght), round(float(wdth), 1), round(track, 4)); z = size / 100; w *= z; x0 = x - (w / 2 if al == "c" else w if al == "r" else 0); n = len(g)
    for i, (p, gx, gw) in enumerate(g):
        if p is None or p.isEmpty(): continue
        u_ = t - i * gap; v = t - out - i * gap * .5
        if u_ <= 0 or v > d * .8: continue
        e = 1 - 2 ** (-10 * min(u_ / d, 1)) * (1 - min(u_ / d, 1)); f = max(v, 0) / (d * .8); dy = size * rise_ * ((1 - e) - f * f); rot = (1 - e) * 7 - f * f * 5; c.save(); c.clipRect(skia.Rect.MakeXYWH(x0 + gx * z - size * .25, y - size * .98, gw * z + size * .5, size * 1.24)); c.translate(x0 + gx * z, y + dy); c.rotate(rot); c.scale(z, z)
        if ghost: c.drawPath(p, pt(col, a * ghost, k, stroke=3.2))
        else: c.drawPath(p, pt(col, a, k * (1 + 1.6 * math.exp(-u_ * 11))) if shade is None else pt(a=a, shader=shade))
        c.restore()
    return w
def footword(c, txt, x, y, size, t, pic, out=9e9, wdth=106, gap=.045, d=.50, k=1.0, zoom=1.0):
    """a word whose letters are windows into a real film clip; pic: linear picture as wide as the word needs (w : h about 4.6)"""
    g, w = glyphs(txt, "A", 900, round(float(wdth), 1), -.01); z = size / 100; w *= z; x0 = x - w / 2; im = arr_img(pic); hh = size * .78; W_ = max(w * 1.04, hh * im.width() / im.height()) * zoom; H_ = W_ * im.height() / im.width(); box = skia.Rect.MakeXYWH(x - W_ / 2, y - hh / 2 + size * .03 - H_ / 2, W_, H_)
    for i, (p, gx, gw) in enumerate(g):
        u_ = t - i * gap; v = max(t - out - i * .02, 0)
        if u_ <= 0 or v > d * .8 or p is None: continue
        e = 1 - 2 ** (-10 * min(u_ / d, 1)) * (1 - min(u_ / d, 1)); f = v / (d * .8); q = skia.Path(p); M = skia.Matrix(); M.postScale(z, z); M.postRotate((1 - e) * 7); M.postTranslate(x0 + gx * z, y + size * 1.06 * ((1 - e) - f * f)); q.transform(M); c.save(); c.clipRect(skia.Rect.MakeXYWH(x0 + gx * z - size * .25, y - size * .98, gw * z + size * .5, size * 1.24)); c.save(); c.clipPath(q, skia.ClipOp.kIntersect, True); c.drawRect(box, pt((.35, .35, .36), 1, 1)); c.drawImageRect(im, skia.Rect.MakeWH(im.width(), im.height()), box, SMP, pt(filt=grade(1.0, k * (1 + 1.4 * math.exp(-u_ * 9))))); c.restore(); c.drawPath(q, pt(WHITE, .85, 1.2, stroke=size * .010)); c.restore()
    return w
def fit(txt, size, wmax, fam="A", wght=900, wdth=108, track=-.015): w = text_w(txt, size, fam, wght, wdth, track); return size if w <= wmax else size * wmax / w
def big(s, txt, y, size, t, sub=None, col=WHITE, k=1.0, out=9e9, al="c", x=540, a=1.0, wdth=108, subs=34, bed=0.0, subc=(.80, .86, .96), rule=True, subk=1.0):
    """headline on the glass of the lens: letters out of an edge, a red line that draws itself, a clear second line"""
    if t <= 0 or t > out + .6: return s
    size = fit(txt, size, 930, wdth=wdth)
    def go(c):
        f = float(1 - ss(out, out + .30, t)); w = text_w(txt, size, "A", 900, wdth, -.015); x0 = x - (w / 2 if al == "c" else w if al == "r" else 0)
        if bed: c.drawRect(skia.Rect.MakeXYWH(0, y - size * 2.1, 1080, size * 1.9 + subs * 4.5), pt((.002, .003, .006), 1, 1, shader=grad((0, y - size * 2.1), (0, y - size * .2 + subs * 4.5), [(0, (.002, .003, .006), 0, 1), (.36, (.002, .003, .006), bed * f * a, 1), (.72, (.002, .003, .006), bed * f * a, 1), (1, (.002, .003, .006), 0, 1)])))
        mask_type(c, txt, x0, y, size, t, al="l", col=col, k=k, a=a, out=out, wdth=wdth)
        if sub:
            e = float(expo(.16, .75, t)); yy = y + size * .18
            if rule: c.drawRect(skia.Rect.MakeXYWH(x0 if al != "r" else x0 + w * (1 - e), yy, w * e * f, max(4, size * .035)), pt(HOT, a, 2.0))
            b = float(ss(.20, .55, t)); text(c, sub, x, yy + subs * (1.62 if rule else 1.15), subs, "I", 650, track=.012 + .05 * (1 - b), al=al, paint=pt(subc, a * b * f, subk))
    hud(s, go); return s
def bed(c, y0, y1, a):
    """a soft dark ground behind type, full width, no edge"""
    c.drawRect(skia.Rect.MakeXYWH(0, y0, 1080, y1 - y0), pt(shader=grad((0, y0), (0, y1), [(0, (.002, .003, .008), 0, 1), (.32, (.002, .003, .008), a, 1), (.72, (.002, .003, .008), a, 1), (1, (.002, .003, .008), 0, 1)])))
def chip(c, txt, x, y, size, a=1.0, col=(.72, .008, .016)):
    """white words on a red strip: readable on any picture"""
    if a <= .01: return
    w = text_w(txt, size, "I", 750); c.save(); c.clipRect(skia.Rect.MakeXYWH(x - w / 2 - size, y - size * 1.4, (w + size * 2) * min(a * 1.15, 1), size * 2.4)); c.drawRRect(rrect(x - w / 2 - size * .42, y - size * .98, w + size * .84, size * 1.38, size * .20), pt(col, 1, 1.15)); text(c, txt, x, y, size, "I", 750, al="c", paint=pt(WHITE, 1, 1.15)); c.restore()
def ribbon(s, P, w0, w1, col, k=1.5, a=1.0, halo=.6):
    """the way of a flying thing as ONE smooth band: its width follows the depth without steps and it fades towards its old end; w0, w1: width in metres at the old and at the new end"""
    P = np.asarray(P, float); q = P @ s.P[[0, 1, 3], :3].T + s.P[[0, 1, 3], 3]; bad = np.where(q[:, 2] <= .25)[0]; j = bad[-1] + 1 if len(bad) else 0; P, q = P[j:], q[j:]; n = len(P)
    if n < 4: return s
    def go(c):
        z = q[:, 2]; X = np.stack([q[:, 0] / z, q[:, 1] / z], 1); d = np.gradient(X, axis=0); L = np.hypot(*d.T); N = np.stack([-d[:, 1], d[:, 0]], 1) / np.maximum(L, 1e-6)[:, None]; w = np.maximum(np.linspace(w0, w1, n) * s.f / z, .9); al = np.linspace(0, 1, n) ** .8; A_, B_ = tuple(map(float, X[0])), tuple(map(float, X[-1]))
        def band(m, a_, k_, blur): e = (w * m / 2)[:, None]; pts = np.concatenate([X + N * e, (X - N * e)[::-1]]); p = skia.Path(); p.addPoly([skia.Point(float(u), float(v)) for u, v in pts], True); p.addCircle(*B_, float(w[-1] * m / 2)); p.setFillType(skia.PathFillType.kWinding); c.drawPath(p, pt(a=a * a_, blur=blur, add=blur > 0, shader=grad(A_, B_, [(0, col, 0, k_), (.35, col, .62, k_), (1, col, 1, k_)])))
        wd = float(np.median(w)); band(4.2, .16 * halo, k, wd * 2.6); band(1.9, .22 * halo, k, wd * .7); band(1.0, 1, k, 0)
    return s.add(float(s.depth(P[-1])) + .02, go, 0) or s
def src(s, txt, t, t0=0.0, t1=9e9, y=176, solid_=.74):
    """source or explanation, large enough for a phone, above the picture's important part and below the app's own buttons"""
    a = float(ss(t0, t0 + .30, t) * (1 - ss(t1 - .25, t1, t)))
    if a <= .01: return s
    def go(c):
        sz = 27; L = [txt] if text_w(txt, sz, "I", 600) < 890 else wrap(txt, sz, 890, "I", 600); w = max(text_w(l, sz, "I", 600) for l in L); h = 20 + 36 * len(L); c.drawRRect(rrect(64, y, w + 52, h, 14), pt((.006, .008, .014), solid_ * a)); c.drawRect(skia.Rect.MakeXYWH(64, y + 10, 5, h - 20), pt(HOT, a, 1.8)); [text(c, l, 88, y + 37 + 36 * i, sz, "I", 600, paint=pt((.90, .93, .99), a)) for i, l in enumerate(L)]
    return hud(s, go) or s
def odo(c, x, y, size, val, places=6, al="c", col=WHITE, k=1.0, a=1.0, sep=",", wdth=104, pre="", post="", lead=False, roll=1.0):
    """a mechanical counter: every digit is a wheel in its own window; when the value stands still, the wheels stand exactly on it"""
    f = lambda q: text_w(q, size, "A", 900, wdth); dw = max(f(d) for d in "0123456789") * .985; sw = f(sep) if sep else 0; val = max(float(val), 0); n = places; D = []
    for p in range(n):
        v = val / 10 ** p; fr = v - math.floor(v) if p == 0 else max(0.0, ((val / 10 ** (p - 1)) % 10 - 9)) if p == 1 or True else 0; D.append((int(math.floor(v + 1e-9)) % 10, fr * roll if p else fr * roll, v >= 1 or p == 0 or lead))
    show = [p for p in range(n) if D[p][2]]; n1 = max(show) + 1; W_ = f(pre) + f(post) + n1 * dw + ((n1 - 1) // 3 * sw if sep else 0); x0 = x - (W_ / 2 if al == "c" else W_ if al == "r" else 0)
    if pre: text(c, pre, x0, y, size, "A", 900, wdth, paint=pt(col, a, k)); x0 += f(pre)
    for p in range(n1 - 1, -1, -1):
        d, fr, _ = D[p]; c.save(); c.clipRect(skia.Rect.MakeXYWH(x0 - 2, y - size * .86, dw + 4, size * 1.02)); h = size * 1.02; text(c, str(d), x0 + dw / 2, y - fr * h, size, "A", 900, wdth, al="c", paint=pt(col, a, k))
        if fr > .002: text(c, str((d + 1) % 10), x0 + dw / 2, y + (1 - fr) * h, size, "A", 900, wdth, al="c", paint=pt(col, a, k))
        c.restore(); x0 += dw
        if sep and p and p % 3 == 0: text(c, sep, x0, y, size, "A", 900, wdth, paint=pt(col, a, k)); x0 += sw
    if post: text(c, post, x0, y, size, "A", 900, wdth, paint=pt(col, a, k))
    return W_
def run_to(a, b, n, t): """a counter that runs between a and b and stands still on n from b on""" ; return n if t >= b else n * float(expo(a, b, t)) if t > a else 0.0
def solid(s, txt, O, size, t=9.0, yaw=0.0, pitch=0.0, deep=.06, col=WHITE, k=1.1, side=(.10, .12, .17), gap=.045, f=2.6, z=.55, turn_=70, al="c", a=1.0, wdth=110, out=9e9, drop=.0, mir=True, bias=0.0, n=9, track=-.02):
    """solid letters in the room: each swings up into its place like a sign on a hinge"""
    if t <= 0 or t > out + .5: return s
    def per(i, m): u_ = t - i * gap; e = sp(u_, f, z) if u_ > 0 else 0.0; v = max(t - out - i * .02, 0); return (0, size * (.55 * (1 - e) - drop * v * v * 9), .25 + .75 * e if u_ > 0 else 0, (1 - e) * turn_ * .25, min(1, max(u_, 0) * 9) * max(0, 1 - v * 3))
    return extrude(s, txt, O, size, yaw, pitch, deep, col, k * (1 + 1.5 * math.exp(-max(t - gap * len(txt), 0) * 7)), side, 900, wdth, track, al, a, n, per=per, mir=mir, bias=bias)
def tagline(s, p, head_, sub=None, t=9.0, dx=70, dy=-120, size=46, col=WHITE, subc=(.80, .86, .97), al="l", a=1.0, out=9e9, k=1.0, r=7, zone=(250, 1330)):
    """a label on the lens, tied to a place in the room by a line that draws itself; the text never leaves the calm part of the picture"""
    if t <= 0 or t > out + .35: return s
    X, Y, Z_ = s.xy(p)
    if Z_ < .05: return s
    q = s.W / 1080; X, Y = X / q, Y / q; w = max(text_w(head_, size, "A", 850, 104), text_w(sub, size * .58, "I", 600) if sub else 0) + 10; x = X + dx; x = min(max(x, 70), 1010 - w) if al == "l" else min(max(x, 70 + w), 1010); y = min(max(Y + dy, zone[0] + size), zone[1] - (size * .9 if sub else 0)); f = a * float(1 - ss(out, out + .25, t)); e = float(expo(0, .38, t)); g = float(ss(.16, .42, t)); ex = x - 16 if al == "l" else x + 16; ey = y - size * .34
    xl = x if al == "l" else x - w; top, bot = y - size * .98, y + size * .32 + (size * .84 if sub else 0); over = xl - 30 < X < xl + w + 30 and not top - 12 < Y < bot + 12                # the text stands above (or below) its place: the line meets the edge of the plate and never crosses the words
    if over: ex, ey = min(max(X, xl + 20), xl + w - 20), (bot if Y > bot else top)
    def go(c):
        c.drawCircle(X, Y, r * (1 + 2.5 * math.exp(-t * 7)), pt(HOT, f * min(1, t * 9), 3)); c.drawCircle(X, Y, r * 2.4, pt(HOT, .55 * f * e, 2, stroke=2.2)); pa = skia.Path(); pa.moveTo(X, Y); mx, my = (ex, ey) if over else (X + (ex - X) * .55, ey); L1 = math.hypot(mx - X, my - Y); L2 = abs(ex - mx); d_ = e * (L1 + L2); u1 = min(d_ / max(L1, 1), 1); pa.lineTo(X + (mx - X) * u1, Y + (my - Y) * u1)
        if d_ > L1: pa.lineTo(mx + (ex - mx) * (d_ - L1) / max(L2, 1), my)
        c.drawPath(pa, pt((1, .30, .28), f * .95, 1.5, stroke=3.0, cap=skia.Paint.kRound_Cap)); x1 = x if al == "l" else x - w; c.drawRRect(rrect(x1 - 14, y - size * .98, w + 28, size * 1.30 + (size * .84 if sub else 0), 12), pt((.004, .006, .011), .58 * f * g)); c.save(); c.translate((1 - g) * (26 if al == "r" else -26), 0); text(c, head_, x, y, size, "A", 850, 104, al=al, paint=pt(col, f * g, k)); sub and text(c, sub, x, y + size * .80, size * .58, "I", 600, al=al, paint=pt(subc, f * g)); c.restore()
    hud(s, go); return s
# ------------------------------------------------------------------ whole-picture effects
def zoomblur(A, k, cx=.5, cy=.46, n=9, scale=1.0):
    """light pulled towards a point; k: share of the distance; scale: enlarges at the same time. Drawn in two rounds (a fine one, then a wide one), so that no single copies can be seen"""
    if abs(k) < .002 and abs(scale - 1) < .002: return A
    H, W_ = A.shape[:2]; X, Y = cx * W_, cy * H; far = abs(k) * max(X, W_ - X, Y, H - Y); n = m = int(np.clip(math.ceil(math.sqrt(far / 1.8)), 2, 17)); w = math.log((1 + k / 2) / (1 - k / 2))     # equal ratios, so that the two rounds join without gaps
    def go(P, c, b, r): o = np.zeros_like(P, np.float32); [cv2.accumulate(cv2.warpAffine(P, np.float32([[q, 0, X * (1 - q)], [0, q, Y * (1 - q)]]), (W_, H), flags=cv2.INTER_LINEAR, borderMode=b), o) for q in r]; return o / len(r)
    A = A.astype(np.float32); A = go(A, 0, cv2.BORDER_REFLECT, [math.exp(w / n * ((i + .5) / m - .5)) for i in range(m)]) if m > 1 else A
    return go(A, 0, cv2.BORDER_REFLECT, [scale * math.exp(w * ((i + .5) / n - .5)) * math.sqrt(1 - k * k / 4) for i in range(n)])
def whip(A, d, ang=0.0, shift=0.0, n=13):
    """a fast swing of the camera: the picture is smeared along one direction; d, shift: share of the picture's width. Two rounds as above"""
    if abs(d) < .003 and abs(shift) < .002: return A
    H, W_ = A.shape[:2]; cx, cy = math.cos(math.radians(ang)) * W_, math.sin(math.radians(ang)) * W_; far = abs(d) * W_; n = m = int(np.clip(math.ceil(math.sqrt(far / 1.8)), 2, 17))
    def go(P, r): o = np.zeros_like(P, np.float32); [cv2.accumulate(cv2.warpAffine(P, np.float32([[1, 0, q * cx], [0, 1, q * cy]]), (W_, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT), o) for q in r]; return o / len(r)
    A = A.astype(np.float32); A = go(A, [d / n * ((i + .5) / m - .5) for i in range(m)]) if m > 1 else A
    return go(A, [shift + d * ((i + .5) / n - .5) for i in range(n)])
def split_rgb(A, k): """lens error at the edge: red and blue part a little""" ; H, W_ = A.shape[:2]; f = lambda c, q: cv2.warpAffine(c, np.float32([[q, 0, W_ / 2 * (1 - q)], [0, q, H / 2 * (1 - q)]]), (W_, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); return np.dstack([f(A[..., 0], 1 + k), A[..., 1], f(A[..., 2], 1 - k)]) if k > 1e-4 else A
def mix(A, B, k): return A * (1 - k) + B * k
def motes(s, A, n=260, t=None, k=.6, col=(.75, .82, 1.0)): return dust(s, A, n, t=s.t if t is None else t, k=k, col=col)
def bust(s, A, O, t, **k): """sparks at a place, t seconds after their start""" ; return sparks(s, A, O, t, **k)
HALO = [(u, .30 * (1 - u) ** 3 / (1 + 62 * u * u)) for u in (0, .05, .10, .16, .24, .34, .46, .60, .76, .88, 1)]          # brightness around a light: runs out to nothing without an edge (kept in the colour, because faint shares of the opacity are rounded)
def light_at(s, P, size, col, k, a=1.0, d=None, blur=None):
    """many glowing points that the set can hide: P (n,3)"""
    P = np.asarray(P, float); q, z = s.c.project(P, 0); m = (z > .08) & (q[:, 0] > -40) & (q[:, 0] < s.W + 40) & (q[:, 1] > -40) & (q[:, 1] < s.H + 40)
    if hasattr(s, "Z"): X, Y = np.clip(q[:, 0], 0, s.W - 1).astype(int), np.clip(q[:, 1], 0, s.H - 1).astype(int); m &= s.Z[Y, X] > z - .05
    col = np.broadcast_to(np.asarray(col, float), (len(P), 3)); k = np.broadcast_to(np.asarray(k, float), (len(P),)); size = np.broadcast_to(np.asarray(size, float), (len(P),)); i_ = np.where(m & (k > .01))[0]
    if not len(i_): return s
    def go(c):
        for i in i_: r = max(size[i] * s.f / z[i], .8); x, y = map(float, q[i]); c.drawCircle(x, y, r * 6, pt(add=True, shader=rgrad((x, y), r * 6, [(u, tuple(col[i]), a, float(k[i]) * g) for u, g in HALO]))); c.drawCircle(x, y, r, pt(tuple(col[i]), a, float(k[i]), add=True))
    s.add(float(np.median(z[i_])) if d is None else d, go, blur, False); return s
# ------------------------------------------------------------------ pictures of the twelve months
def _rep(n, alt): return n if has(n) else alt
MPIC = [("city_dusk", "city_hk", 1.1), ("tanker", "strait", 1.0), ("tiranga", "fans", 1.0), ("a2_ignite", "a2_rise", 1.0), ("stage", "gig", 1.0), ("kick", "dribble", 1.15), ("stadium", "fans", 1.0), ("lab", "scope", 1.15), ("city_hk", "shibuya", 1.2), ("bigben", "bigben", .9), ("code_eye", "code", 1.15), ("fw_gold", "fw_palm", 1.3)]
def month_pic(i, t, h=620):
    n, alt, g = MPIC[i]; n = _rep(n, alt); w = int(h * 2.56 / 3.55); return sat(crop(lf(n, t, int(h * 1.25 * (16 / 9 if True else 1)) // 2 * 2 if h < 700 else 1280), w, h, .5, .45), .88, 1.5 * g)
def months(t, dim=None, rate=1.0, h=520, glowk=1.0):
    """screens for the twelve portals; dim[i]: 0 dark .. 1 alive"""
    o = {}
    for i in range(12):
        d = 1.0 if dim is None else float(dim[i])
        if d < .02: a = np.zeros((8, 6, 3), np.float32) + np.float32([.0035, .0045, .008])
        else: a = month_pic(i, t * rate + i * .7, h) * d * glowk + np.float32([.0035, .0045, .008]) * (1 - d)
        o[f"m{i}"] = a
    return o
