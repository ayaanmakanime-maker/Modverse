"""Shots of the last chapter: the quiet stories, the second that was abolished, midnight, and the way back to the countdown."""
from gfx2 import *; import gfx2 as _G; from cam import Cam
from sh1 import clock_room, pieces, readout, wt, cam01, flash, SKY0
from sh3 import bed, spot, panel
from sh4 import photo
borrow("ch5", "ecg", into=globals())
def frame(A_): """a full picture (linear array) as a stage for type""" ; h, w = A_.shape[:2]; s = Stage([0, 0, 0], [0, 1, 0], 50, 0, w, h, 0); s.layer(1e6, arr_img(A_), 0, 0, w, h); return s
def veil(c, y0, y1, a, top=True):
    """the picture gets darker towards its upper or lower edge, so type can be read on real pictures"""
    K_ = [(0, (.003, .004, .009), a, 1), (.55, (.003, .004, .009), a * .8, 1), (1, (.003, .004, .009), 0, 1)]; K_ = K_ if top else [(1 - p, c_, x, k) for p, c_, x, k in reversed(K_)]; c.drawRect(skia.Rect.MakeXYWH(0, y0, 1080, y1 - y0), pt(shader=grad((0, y0), (0, y1), K_)))
# ------------------------------------------------------------------ the quiet ones
BIGG, QUI = W("N21", "biggest"), W("N21", "quiet")
@shot2("S21", T0["S21"], T1["S21"], set="corridor", plates=2, acts=["S21"], room=dict(haze=.5, fog=.014))
def _(S, t, q):
    d = float(ss(BIGG, QUI + .1, t)); s = room(S, t, q, focus=1.45, fstop=.55, screens=months(t * .5, [1 - .86 * d] * 12), gains=dict(fx=1 - .66 * d, prac=1 - .5 * d, amb=1 - .3 * d)); s.see(); s.him()
    return motes(s, s.render(), 320, t=t * .4, k=.75)
# ------------------------------------------------------------------ under two hours
UNDER, HRS, MAR_ = W("N22", "under"), W("N22", "hours"), W("N22", "marathon")
@shot2("S22", T0["S22"], T1["S22"])
def _(S, t, q):
    """the clock stands in the sky behind the runner; he passes over the camera at the moment the time is complete"""
    x = t - T0["S22"]; w, h = int(round(1080 * q)), int(round(1920 * q)); a = lf("runlow", 1.05 + 1.36 * x, min(w, 540) if q < .6 else 1080); a = crop(a, w, h, .5, .5, 1.0 + .05 * x); l = a @ np.float32([.2126, .7152, .0722]); y, X = np.mgrid[0:h, 0:w].astype(np.float32); y, X = y / h, X / w
    m = np.clip((l - .24) / .22, 0, 1) * np.clip((a[..., 2] - a[..., 0] * .93) / .05 + .2, 0, 1) * np.clip((.80 - y) / .05, 0, 1); m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.0 * q + .3); N = np.maximum(a, 0) ** 1.30 * np.float32([.40, .50, .86]) * (.50 + .55 * y[..., None]); red = np.clip((a[..., 0] - 1.7 * np.maximum(a[..., 1], a[..., 2])) / (a[..., 0] + .01), 0, 1)[..., None]; N = N * (1 - red) + a * np.float32([1.25, .5, .5]) * red * .9
    sec = 7000 + 170 * float(expo(T0["S22"] - .25, UNDER + .30, t)); sec = 7170 if t > UNDER + .28 else sec; tx = f"{int(sec // 3600)}:{int(sec % 3600 // 60):02d}:{int(sec % 60):02d}"; hit = math.exp(-max(t - UNDER - .28, 0) * 5) * (t > UNDER + .28); S_ = skia.Surface.MakeRaster(skia.ImageInfo.Make(w, h, _F16, PRE, LIN)); c = S_.getCanvas(); c.clear(0); c.scale(q, q); col = HOT if t > UNDER + .28 else WHITE; z = 1 + .035 * hit
    c.save(); c.translate(540, 690); c.scale(z, z); text(c, tx, 0, 0, fit("1:59:30", 400, 1010, wdth=92), "A", 900, 92, track=-.02, al="c", paint=pt(col, float(ss(0, .2, x)), 1.10 + 1.3 * hit)); c.restore(); T_ = np.asarray(S_.makeImageSnapshot().toarray(colorType=skia.ColorType.kRGBA_F16_ColorType), np.float32); fr = .12 + .88 * float(ss(UNDER + .22, UNDER + .34, t)); mk = np.maximum(m[..., None], fr); al = T_[..., 3:4] * mk; A = N * (1 - al) + T_[..., :3] * mk; s = frame(A); d = float(ss(HRS + .28, T1["S22"] + .03, t)) ** 1.5
    hud(s, lambda c: (veil(c, 0, 470, .80), veil(c, 1240, 1920, .90, False), text(c, "LONDON, 26 APRIL 2026", 540, 300, 62, "A", 900, 106, track=.01, al="c", paint=pt(WHITE, float(ss(.10, .35, x)), 1.1)), text(c, "Sabastian Sawe, first official marathon", 540, 362, 40, "I", 700, al="c", paint=pt(WHITE, float(ss(UNDER - .2, UNDER + .1, t)), 1.05)), text(c, "in less than two hours", 540, 412, 40, "I", 700, al="c", paint=pt(WHITE, float(ss(UNDER - .1, UNDER + .2, t)), 1.05)))); src(s, "Runner shown: stock footage (Mixkit)", t, T0["S22"] + .2); A = s.render() * (1 + .45 * hit); return zoomblur(A, .5 * d, .5, .45, 9, 1 + .6 * d)
from stage import F16 as _F16
# ------------------------------------------------------------------ the pill, and what it does inside the cell
DBL, SURV, PILLW = W("N23", "doubled"), W("N23", "survival"), W("N23", "pill")
def cell_mv(t):
    """the drug first takes hold of cyclophilin, then the two together close on KRAS"""
    t = np.atleast_1d(np.asarray(t, float)); u_ = s5(DBL - .55, DBL + .42, t); o = dict(ras=[], cyp=[], drug=[]); C_ = V(0, 0, 1.5)
    for x, v in zip(t, u_): w = 1 - v; sw = 3.0 * math.sin(x * 1.1); R0 = K.rot((.3, .2, 1), sw, C_)[0]; J = np.eye(4); J[:3, 3] = V(1.55, -.35, .95) * w + V(.02, .0, .012) * math.sin(x * 2.3); R1 = K.rot((.2, 1, .3), 46 * w, C_)[0]; B = J @ R1 @ R0; o["ras"].append(K.T_(V(-.10 * w, 0, -.05 * w) + V(0, 0, .010 * math.sin(x * 1.7)))[0] @ R0); o["cyp"].append(B); o["drug"].append(B)
    return {k: np.array(v) for k, v in o.items()}
@shot2("S23", T0["S23"], T1["S23"], set="cell", mv=cell_mv, plates=[0], acts=["S23"], room=dict(haze=.6, fog=.02))
def _(S, t, q):
    x = t - T0["S23"]; k = float(ss(.05, .40, x)); s = room(S, t, q, focus=.62 + .62 * (1 - k), fstop=.55); s.see(); s.him(); d = float(np.clip((t - T1["S23"] + .17) / .17, 0, 1)) ** 2; P = s.xy(V(-.030, -1.92, 1.552)); A = motes(s, s.render(), 220, k=.5); return zoomblur(A, .75 * d, P[0] / s.W, P[1] / s.H, 11, 1 + 2.2 * d) * (1 + .9 * d)
@L2.camera("S23b")
def _(t): u_ = float(np.clip((t - T0["S23b"]) / (T1["S23b"] - T0["S23b"]), 0, 1)); e = float(s5(-.15, 1.1, u_)); a = math.radians(-34 + 50 * e); d = 2.35 + 1.55 * e; return V(math.sin(a) * d, -math.cos(a) * d, 1.66 + .22 * e), V(.06 - .06 * e, 0, 1.60 + .44 * e), 29, 4 - 5 * e
def oval(c, w, h): p = skia.Path(); [(p.moveTo if i == 0 else p.lineTo)(w / 2 * math.copysign(abs(math.cos(a)) ** .86, math.cos(a)), h / 2 * math.copysign(abs(math.sin(a)) ** .86, math.sin(a))) for i, a in enumerate(np.linspace(0, 2 * math.pi, 72, endpoint=False))]; p.close(); return p
def tablet(c, x, y, w, h, col, k, a=1.0):
    """an oval film-coated tablet seen from the front: domed, lit from the upper left"""
    lo, hi = tuple(v * .30 for v in col), tuple(min(v * 1.25 + .10, 1) for v in col); p = oval(c, w, h); c.save(); c.translate(x, y); c.drawPath(p, pt(a=a, shader=rgrad((-w * .16, -h * .20), h * .72, [(0, hi, 1, k), (.42, col, 1, k), (1, lo, 1, k)]))); c.save(); c.clipPath(p, doAntiAlias=True); c.drawPath(p, pt(tuple(v * .22 for v in col), .55 * a, k, stroke=w * .13, blur=w * .05)); c.restore()
    c.save(); c.rotate(7); c.drawOval(skia.Rect.MakeXYWH(-w * .27, -h * .36, w * .20, h * .34), pt((1, 1, 1), .50 * a, k, blur=w * .050)); c.restore(); c.restore()
def months_row(c, y, n, val, name, hot, t, t0, dt):
    """one tablet symbol is one month; both rows use the same scale"""
    X0, st, w, h = 78, 66.5, 54, 112; g = float(ss(t0 - .25, t0 + .05, t)); text(c, name, X0 - 2, y - h / 2 - 20, 42, "I", 700, paint=pt(WHITE if hot else (.76, .84, .98), g, 1.05))
    for i in range(14 if hot else 7):
        f = min(max(n - i, 0), 1); e = float(np.clip((t - t0 - i * dt) / .14, 0, 1)); x0 = X0 + i * st + w / 2
        if f <= 0: continue
        c.save(); c.translate(x0, y); c.drawPath(oval(c, w, h), pt((.40, .48, .66), .50 * g, .7, stroke=2.4)); c.restore()
        if e > 0: c.save(); c.clipRect(skia.Rect.MakeXYWH(x0 - w, y + h / 2 - h * f, 2 * w, h * f + 4)); tablet(c, x0, y, w, h, (.050, .230, .950) if hot else (.34, .36, .41), (1.05 + 1.6 * math.exp(-max(t - t0 - i * dt, 0) * 6)) * (1.15 if hot else .80), e); c.restore()
    v = float(ss(t0 + n * dt - .1, t0 + n * dt + .18, t)); text(c, val, 1006, y - h / 2 - 20, 62 if hot else 50, "A", 900, 102, al="r", paint=pt(HOT if hot else (.80, .87, 1), v, 1.25 if hot else 1.0))
@shot2("S23b", T0["S23b"], T1["S23b"], set="cell", mv=cell_mv, plates=[0, .2, .4, .65, 1], room=dict(haze=.6, fog=.02))
def _(S, t, q):
    x = t - T0["S23b"]; s = room(S, t, q, focus=float(np.linalg.norm(L2.CAMS["S23b"](t)[0] - V(0, -.25, 1.5))), fstop=.14, gains=dict(prac=1.25 + 1.2 * math.exp(-max(t - DBL - .36, 0) * 4) * (t > DBL + .36))); s.see(); g = t - DBL - .36
    if 0 < g < .7: s.on(V(0, -.2, 1.5), *s.face_cam(), lambda c: c.drawCircle(0, 0, .25 + 2.2 * g, pt((1, .78, .45), (1 - g / .7) * .8, 2.5, stroke=.014)), blur=0, mir=False)
    def go(c): a = float(ss(DBL - .25, DBL + .05, t)); bed(c, 120, 1010, .72 * a); text(c, "MEDIAN SURVIVAL", 76, 318, 74, "A", 900, 104, paint=pt(WHITE, a, 1.1)); months_row(c, 520, 6.7, "6.7 months", "Chemotherapy", False, t, DBL + .02, .050); months_row(c, 770, 13.2, "13.2 months", "The pill: daraxonrasib", True, t, DBL + .34, .068); text(c, "one symbol = one month", 76, 888, 36, "I", 600, paint=pt((.76, .84, .98), float(ss(SURV, SURV + .3, t))))
    hud(s, go); tagline(s, V(.13, -.33, 1.43), "THE DRUG", "blocks the KRAS protein", t - SURV - .15, -130, 60, 46, al="r", zone=(1020, 1360)); src(s, "500 patients, pancreatic cancer treated before. Molecule: PDB 9AX6", t, DBL + .2); A = motes(s, s.render(), 200, k=.5); return A * (1 + 1.6 * math.exp(-x * 12))
# ------------------------------------------------------------------ Voyager 1
Y77, WENT, EVEN, LIG, REACH = W("N24", "1977"), W("N24", "went"), W("N24", "even"), W("N24", "light"), W("N24", "reach")
@functools.lru_cache(2)
def _launch77(w, h):
    """the real launch photo; the sky above it is continued, and the rocket with its cloud is separated from the sky"""
    a = _raw77(); k = w * 1.16 / a.shape[1]; b = cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC); H_ = int(h * 1.12); W_ = b.shape[1]; top = H_ - b.shape[0]; row = cv2.GaussianBlur(b[int(.02 * b.shape[0]):int(.05 * b.shape[0])].mean(0, keepdims=True), (0, 0), W_ * .06); A = np.zeros((H_, W_, 3), np.float32); A[max(top, 0):] = b[max(-top, 0):]
    if top > 0: v = np.linspace(.50, 1, top)[:, None, None]; A[:top] = row * v; f = int(.05 * h); z = np.linspace(0, 1, f)[:, None, None]; A[top:top + f] = A[top:top + f] * z + row * (1 - z)
    bg = np.median(A[:, [int(W_ * .10), int(W_ * .14), int(W_ * .84), int(W_ * .90)]], 1, keepdims=True); bg = cv2.GaussianBlur(bg, (1, 0), 1, sigmaY=h * .01) if False else cv2.blur(bg, (1, max(int(h * .02), 3))); df = np.abs(A - bg).sum(-1) / (bg.sum(-1) + .02); m = np.clip((df - .20) / .22, 0, 1); yy = np.linspace(0, 1, H_)[:, None]; m = np.maximum(m * (np.abs(np.linspace(-1, 1, W_)[None] + .0) < .97), np.clip((yy - .80) / .03, 0, 1)); m = cv2.GaussianBlur(cv2.morphologyEx(m.astype(np.float32), cv2.MORPH_CLOSE, np.ones((5, 5))), (0, 0), max(.0012 * h, .6)); return A, m
@functools.lru_cache(1)
def _raw77(): a = cv2.imread(f"{RAW}nasa_PIA21747.jpg")[28:-28, 28:-28]; k = 1500 / a.shape[1]; return look.lin(cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)[..., ::-1].astype(np.float32) / 255).astype(np.float32)
@functools.lru_cache(1)
def _dot(): return skia.Image.fromarray(np.dstack([cv2.resize(cv2.imread(f"{RAW}nasa_PIA23645.jpg"), (3600, 3562), interpolation=cv2.INTER_AREA), np.full((3562, 3600), 255, np.uint8)]), skia.ColorType.kBGRA_8888_ColorType)
@shot2("S24", T0["S24"], T1["S24"])
def _(S, t, q):
    x = t - T0["S24"]; w, h = int(round(1080 * q)), int(round(1920 * q)); cut = WENT - .05
    if t < cut:
        A, m = _launch77(w, h); z = x / (cut - T0["S24"]); k = 1 + .07 * z; dx, dy = (A.shape[1] - w) / 2, (A.shape[0] - h) * (.9 - .3 * z); M = np.float32([[1 / k, 0, dx + w / 2 * (1 - 1 / k)], [0, 1 / k, dy + h / 2 * (1 - 1 / k)]]); g = lambda a: cv2.warpAffine(a, M, (w, h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE); A, m = g(A), g(m)[..., None]; S_ = skia.Surface.MakeRaster(skia.ImageInfo.Make(w, h, _F16, PRE, LIN)); c = S_.getCanvas(); c.clear(0); c.scale(q, q); mask_type(c, "1977", 540, 650, 380, x - .22, wdth=100, gap=.05, k=1.1); T_ = np.asarray(S_.makeImageSnapshot().toarray(colorType=skia.ColorType.kRGBA_F16_ColorType), np.float32); al = T_[..., 3:4] * (1 - m); A = sat(A, .80, .92) * (1 - al) + T_[..., :3] * (1 - m); s = frame(A)
        hud(s, lambda c: (veil(c, 0, 330, .55), veil(c, 1260, 1920, .72, False), text(c, "VOYAGER 1 LEAVES EARTH", 540, 312, 58, "A", 850, 106, al="c", paint=pt(WHITE, float(ss(.15, .4, x)), 1.1)))); src(s, "Real photo: NASA/JPL-Caltech/KSC, 5 September 1977", t, T0["S24"] + .15); A = s.render(); d = float(np.clip((t - cut + .22) / .22, 0, 1)) ** 2; return zoomblur(A, .6 * d, .5, .34, 9, 1 + 1.2 * d) * (1 + 3 * d)
    y = t - cut; d = T1["S24"] - cut; z = float(s5(-.12, 1.25, y / d)); s = Stage([0, 0, 0], [0, 1, 0], 50, 0, w, h, t, bg=(.002, .003, .006)); im = _dot(); sc = math.exp(math.log(17.0) * (1 - z) + math.log(7.4) * z); W2 = 1080 * sc; H2 = W2 * im.height() / im.width(); fx, fy = .5955, .5195; cx, cy = 540, 820 + 60 * z; X0, Y0 = cx - fx * W2, cy - fy * H2
    hud(s, lambda c: (c.drawImageRect(im, skia.Rect.MakeWH(im.width(), im.height()), skia.Rect.MakeXYWH(X0, Y0, W2, H2), SMP, pt(filt=grade(1.15, .92))), c.drawRect(skia.Rect.MakeWH(1080, 1920), pt(shader=rgrad((cx, cy), 1250, [(0, (0, 0, 0), 0, 1), (.35, (0, 0, 0), .12, 1), (1, (.001, .001, .004), .88, 1)]))), veil(c, 0, 520, .35), veil(c, 1260, 1920, .6, False), c.drawCircle(cx, cy, 150 - 70 * z, pt(HOT, float(ss(.05, .25, y)), 1.6, stroke=5)), text(c, "EARTH", 540, cy - 232 + 70 * z, 84, "A", 900, 108, al="c", paint=pt(WHITE, float(ss(.08, .28, y)), 1.1)), text(c, "seen by Voyager 1", 540, cy - 180 + 70 * z, 42, "I", 700, al="c", paint=pt(WHITE, float(ss(.16, .36, y)))))); src(s, "Real photo: Pale Blue Dot, 1990, NASA/JPL-Caltech", t, cut + .05); A = s.render(); f = math.exp(-y * 9); return zoomblur(A, .35 * f, .5, .45, 9, 1 + .3 * f) * (1 + 3 * f)
TA24, TB24 = T0["S24b"] + .16, REACH + .18
hour24 = lambda t: 24 * float(np.clip((t - TA24) / (TB24 - TA24), 0, 1))
def y24(h): """the way of the light: 24 hours are 46.6 metres in front of the dish""" ; return -1.45 - 46.6 * (1 - h / 24)
@L2.camera("S24b")
def _(t):
    h = hour24(t); y = y24(h); e = float(s5(TB24 - .85, TB24 + .95, t)); g = float(s5(T0["S24b"] - .1, T0["S24b"] + .7, t)); A_ = V(.62 - .10 * g, y - 2.9, .34), V(.0, y + 4.0, .06); B = V(3.6, -7.4, 1.5), V(.25, -.3, .05); return A_[0] * (1 - e) + B[0] * e, A_[1] * (1 - e) + B[1] * e, 30 - 4 * e, 7 - 10 * e
voy_mv = lambda t: dict(voy=np.array([K.rot((.2, 1, .1), 9 * (x - T0["S24b"]) + 12, (0, 0, 0))[0] for x in np.atleast_1d(t)]))
GATE24 = [(4.16, "NEPTUNE", "4 hours"), (16.8, "LAST OF THE SOLAR WIND", "17 hours")]
@shot2("S24b", T0["S24b"], T1["S24b"], set="voyager", mv=voy_mv, plates=[0, .4, .55, .65, .72, .80, .9, 1], room=dict(haze=0, sig=0, fog=0, shine=0, mirror=False))
def _(S, t, q):
    h = hour24(t); y = y24(h); got = t - TB24; s = room(S, t, q, focus=3.2 if got < -.4 else 6.5, fstop=.10, sky=stars_at(.9), gains=dict(key=.34 + .55 * math.exp(-max(got, 0) * 2.5) * (got > 0), amb=.8)); s.see(); O = V(0, y, 0); tail = np.stack([0 * np.linspace(0, 1, 60), np.linspace(y - min(7 * (h > 0), 46), y, 60) if got < 0 else np.linspace(-7, -1.45, 60), 0 * np.linspace(0, 1, 60)], 1)
    line3(s, tail, .016, HOT, 3.4, 1 if got < 0 else math.exp(-got * 2.2)); got < .5 and light_at(s, O[None], .11, (1, .74, .66), 9 * (1 if got < 0 else math.exp(-got * 4))); rr, up = turn(0)
    for i in range(1, 24):                                                                           # one ring for every hour of the way, at its true distance
        z = y24(i) - s.c.loc[0][1]
        if .6 < z < 34: s.on(V(0, y24(i), 0), rr, up, lambda c, i=i, z=z: c.drawCircle(0, 0, 1.25, pt((.42, .58, 1.0) if i > h else HOT, .75 * min(1, z / 2.5) * min(1, (34 - z) / 10), 1.0 if i > h else 1.5, stroke=.014)), mir=False)
    for hh, nm, sb in GATE24:
        z = y24(hh) - s.c.loc[0][1]
        if 1.2 < z < 15: a = float(ss(15, 11, z) * ss(1.2, 2.4, z)); s.on(V(0, y24(hh), 0), rr, up, lambda c, nm=nm, sb=sb, a=a: (c.drawCircle(0, 0, 1.45, pt(WHITE, a * .9, 1.4, stroke=.022)), text(c, nm, 0, 1.86, .30, "A", 900, 104, al="c", paint=pt(WHITE, a, 1.2)), text(c, sb, 0, 2.18, .26, "I", 750, al="c", paint=pt(HOT, a, 1.5))), mir=False)
    if 0 < got < .8: s.on(V(0, -.30, 0), rr, up, lambda c: c.drawCircle(0, 0, .25 + 2.6 * got, pt((1, .6, .5), (1 - got / .8), 2.6, stroke=.03)), mir=False)
    done = got > 0; mi = int(round(h * 60)); tx = f"{mi // 60:02d}:{mi % 60:02d}"; hit = math.exp(-max(got, 0) * 5) * done
    hud(s, lambda c: (bed(c, 190, 640, .50), text(c, "VOYAGER 1", 540, 294, 46, "A", 850, 108, track=.05, al="c", paint=pt(WHITE, float(ss(.0, .25, got)), 1.1)), text(c, tx, 540, 480, 220, "A", 900, 102, track=-.02, al="c", paint=pt(HOT if done else WHITE, float(ss(.02, .2, t - T0["S24b"])), 1.1 + 1.2 * hit)), text(c, "HOURS AT THE SPEED OF LIGHT" if not done else "25.9 BILLION KILOMETRES", 540, 556, 46, "A", 850, 104, track=.02, al="c", paint=pt(WHITE, float(ss(.1, .3, t - T0["S24b"])), 1.1)))); src(s, "Light from Earth, distances to scale. NASA/JPL, 18 November 2026", t, T0["S24b"] + .25); return motes(s, s.render(), 260, t=t * 1.0, k=.5) * (1 + .5 * hit)
# ------------------------------------------------------------------ the second that is taken away
OCT, TK, VOT, LEAP, NOM, EXT = W("N25a", "October"), W("N25a", "timekeepers"), W("N25a", "voted"), W("N25a", "leap"), W("N25a", "No"), W("N25a", "extra")
ECC = V(0, 3.2, 2.0); ECG = dict(e0=(-3.3, -2.5, .35, -1), e1=(3.55, -1.95, .45, 1), e2=(3.5, 2.55, .40, -1), e3=(-3.65, 2.3, .5, 1), e4=(0, 0, .9, .4))
def ec_mv(t):
    """the Earth turns, the wheels turn with it; when the second is taken away the works stop for a moment and run on"""
    t = np.atleast_1d(np.asarray(t, float)); x = t - T0["S25"]; h = np.clip(t - K.TAKE, 0, None); ph = x - .34 * (1 - np.exp(-h * 9)) * (t > K.TAKE); o = dict(earth=np.array([K.rot((1, 0, 0), 14, ECC)[0] @ K.rot((0, 0, 1), 20 * p - 60, ECC)[0] for p in ph]))
    for n, (a, b, c_, k) in ECG.items(): o[n] = np.array([K.rot((0, 1, 0), 26 * k * p, ECC + V(a, c_, b))[0] for p in ph])
    return o
def secmark(s, P, ang, k=1.0, a=1.0, size=1.0, trail=None):
    """the stroke of light that stands for one second"""
    r_, up = s.face_cam(); an = math.radians(ang); U = up * math.cos(an) + r_ * math.sin(an); R_ = r_ * math.cos(an) - up * math.sin(an); w, h = .0125 * size, .078 * size
    if trail is not None and len(trail) > 2: line3(s, np.array(trail), .010 * size, HOT, 2.6 * k, .8 * a, halo=.8, core=False)
    return s.on(P, R_, U, lambda c: (c.drawRRect(rrect(-w / 2, -h / 2, w, h, w * .3), pt(HOT, .9 * a, 2.2 * k, blur=w * 1.6, add=True)), c.drawRRect(rrect(-w / 2, -h / 2, w, h, w * .3), pt((1, .30, .24), a, 3.0 * k)), c.drawRRect(rrect(-w * .22, -h * .42, w * .44, h * .84, w * .2), pt((1, .86, .80), a, 3.4 * k))), blur=None, mir=True)
@shot2("S25", T0["S25"], T1["S25"], set="earthclock", mv=ec_mv, plates=[0, .2, .4, .55, .75, 1], acts=["S25"], room=dict(haze=.5, fog=.010))
def _(S, t, q):
    x = t - K.TAKE; hit = math.exp(-max(x, 0) * 6) * (x > 0); s = room(S, t, q, focus=3.3 if x < -.3 else 2.6, fstop=.20, gains=dict(key=1 - .35 * hit, prac=1 + .8 * hit)); s.see()
    if x < 0: p, an = K.sec_fall(t); secmark(s, p, an, 1.3, size=1 + 2.2 * float(1 - ss(-.62, 0, x)), trail=[K.sec_fall(v)[0] for v in np.linspace(max(t - .14, K.TAKE - .62), t, 12)] if x > -.6 else None)
    s.him(); a1 = T0["S25"]
    def go(c):
        a = float(ss(TK - .05, TK + .2, t) * (1 - ss(NOM - .30, NOM - .05, t))); y = 420
        if a <= 0: return
        bed(c, 190, 640, .55 * a); z = 196; w = text_w("23:59:60", z, "A", 900, 92); x0 = 540 - w / 2; text(c, "23:59:", x0, y, z, "A", 900, 92, paint=pt(WHITE, a, 1.1)); x6 = x0 + text_w("23:59:", z, "A", 900, 92); sh = float(ss(VOT, K.TAKE, t)) * (x < 0); d = max(x - .02, 0)
        if x < .02: c.save(); c.translate(7 * sh * math.sin(t * 95), 5 * sh * math.sin(t * 77)); text(c, "60", x6, y, z, "A", 900, 92, paint=pt(HOT, a, 1.35 + .8 * sh)); c.restore()
        elif d < .9: c.save(); c.translate(x6 + 100 + 60 * d, y - 60 + 1500 * d * d); c.rotate(70 * d); text(c, "60", -100, 60, z, "A", 900, 92, paint=pt(HOT, a * float(1 - ss(.45, .85, d)), 1.5)); c.restore()
        text(c, "THE LEAP SECOND" if x < .02 else "ABOLISHED", 540, y + 78, 50, "A", 900, 108, track=.06, al="c", paint=pt(WHITE if x < .02 else HOT, a * float(ss(TK + .1, TK + .35, t)), 1.2))
    hud(s, go); big(s, "15 OCTOBER 2026", 420, 104, t - OCT + .06, "the keepers of world time vote in Versailles", out=TK - OCT - .15, bed=.4); big(s, "NO MORE LEAP SECONDS", 400, 90, t - NOM + .02, "in force from 20 May 2027", bed=.45); src(s, "Clockwork: illustration", t, a1 + .3); A = motes(s, s.render(), 260, k=.55); return A
# ------------------------------------------------------------------ he still has one
TECH, EVN, ONE_ = W("N25b", "technically"), W("N25b", "even"), W("N25b", "one")
def hall(S, t, q, **k): """the hall of the clock in the ending: it stands still until midnight""" ; return clock_room(S, t, q, **k)
@shot2("S25b", T0["S25b"], T1["S25b"], set="clockhall", mv=CW.moves, plates=2, acts=["S25b"], room=dict(haze=.26))
def _(S, t, q):
    s = hall(S, t, q, focus=1.30, fstop=.60); s.see(); s.him(); pieces(s, t, 380, near=.30, avoid=[(V(.16, .5, 1.72), .26)]); tip = propat("S25b", "sec", t); tagline(s, tip, "SECOND NO. 61", "officially abolished", t - TECH + .1, 60, -760, 50, zone=(250, 700)); A = motes(s, s.render(), 260, t=GR_ + t * .05, k=.7); return drain(A, 9, 0, 0, q, .46)
GR_ = CW.GRAB
# ------------------------------------------------------------------ still here
TWE, BILS, AND_, SOM, STILL, HERE = W("N26"), W("N26", "Billions"), W("N26", "And"), W("N26", "somehow"), W("N26", "still"), W("N26", "here")
@functools.lru_cache(1)
def _stories(n=2600): r = np.random.default_rng(15); return r.integers(0, 12, n), r.random((n, 7))
def stories(t):
    """every light is a story: they come out of the twelve months and run together towards the end of the hall"""
    i, r = _stories(); t0 = BILS - .15 + .9 * r[:, 0]; x = np.maximum(t - t0, 0); sd = np.where(i % 2 == 0, -1, 1); u_ = 1 - np.exp(-x * (1.0 + 1.2 * r[:, 1])); a = 6.283 * r[:, 2] + x * (1.1 + r[:, 3]) * np.where(r[:, 4] > .5, 1, -1); R_ = .35 + 1.0 * r[:, 5]; X = sd * 2.2 * (1 - u_) + np.cos(a) * R_ * u_; Z = (.6 + 2.8 * r[:, 6]) * (1 - u_) + (2.35 + np.sin(a) * R_ * .8) * u_; Y = 5.2 * i + (r[:, 5] - .5) * 2.2 * (1 - u_) + x ** 1.35 * (2.0 + 3.0 * r[:, 1]); return np.stack([X, Y, Z], 1), np.clip(x * 3, 0, 1) * (.55 + .45 * np.sin(t * 5 + 40 * r[:, 2])), r
@shot2("S26", T0["S26"], T1["S26"], set="corridor", plates=[0, .125, .25, .375, .5, .625, .75, .875, 1], acts=["S26"], room=dict(haze=.55, fog=.014))
def _(S, t, q):
    dim = [float(ss(TWE - .15 + .115 * i, TWE + .15 + .115 * i, t)) * .94 + .06 for i in range(12)]; g = float(np.mean(dim)); up_ = float(ss(STILL - .2, HERE + .4, t)); s = room(S, t, q, focus=2.9, fstop=.32, screens=months(t, dim, glowk=1.0 + .5 * up_), gains=dict(fx=.30 + .80 * g + .5 * up_, prac=.6 + .4 * g), dims=dict(mon3=float(1 - ss(BILS - .4, BILS - .05, t)))); s.see(); P, k, r = stories(t); m = k > .01; w = r[:, 3:4]; light_at(s, P[m], (.010 + .016 * r[:, 1])[m], (1, .80, .62) if False else (1, .78, .60), (k * (1.2 + 3.0 * r[:, 4] ** 3))[m] * (1 + .6 * up_)); s.him()
    n = int(round(12 * float(ss(TWE - .15, TWE + 1.5, t)))); hud(s, lambda c: (bed(c, 190, 620, .55 * float(ss(TWE, TWE + .3, t))), text(c, "12 MONTHS", 540, 420, 128, "A", 900, 106, al="c", paint=pt(WHITE, float(ss(TWE, TWE + .25, t) * (1 - ss(BILS - .25, BILS - .02, t))), 1.1)), text(c, "BILLIONS", 540, 400, 150, "A", 900, 108, al="c", paint=pt(WHITE, float(ss(BILS, BILS + .2, t) * (1 - ss(SOM - .3, SOM - .05, t))), 1.1)), text(c, "of stories", 540, 486, 66, "I", 750, al="c", paint=pt(HOT, float(ss(BILS + .35, BILS + .6, t) * (1 - ss(SOM - .3, SOM - .05, t))), 1.3)), text(c, "STILL HERE", 540, 420, 132, "A", 900, 106, al="c", paint=pt(WHITE, float(ss(STILL - .05, STILL + .2, t)), 1.15)))); return motes(s, s.render(), 300, k=.6)
# ------------------------------------------------------------------ the second goes back
NUM_Z, NUM_S = 4.52, 1.56
def yearsign(s, t):
    """the year stands on top of the clock; at midnight its last digit turns over"""
    x = t - SNAP; lit = float(ss(-.02, .12, x)); hit = math.exp(-max(x, 0) * 4) * (x > 0); g, W2 = glyphs("2027", "A", 900, 112, -.01); W2 *= NUM_S / 100; O = V(0, 1.45, NUM_Z); stl, ink_ = (.62, .68, .80), (.05, .055, .07)
    for i, (pa, gx, gw) in enumerate(g):
        X = (gx + gw / 2) * NUM_S / 100 - W2 / 2; P = O + V(X, 0, 0)
        if i < 3: extrude(s, "202"[i], P, NUM_S, 0, 0, .22, tuple(a * (1 - lit) + b * lit for a, b in zip(stl, WHITE)), .42 + .75 * lit + 1.6 * hit, (.06, .065, .08), wdth=112, n=10); continue
        u_ = float(sp(x + .03, 2.3, .48)) if x > -.03 else 0.0
        if u_ < .5: extrude(s, "6", P + V(0, 0, 0), NUM_S, 0, -180 * u_, .22, stl, .42, (.06, .065, .08), wdth=112, n=10)
        else: extrude(s, "7", P, NUM_S, 0, 180 * (1 - u_), .22, HOT, 1.15 + 2.2 * hit, (.20, .004, .010), wdth=112, n=10)
    return s
YOUB, BACKW = W("N27", "You"), W("N27", "back")
@shot2("S27", T0["S27"], T1["S27"], set="clockhall", mv=CW.moves, plates=[0, .4, .7, .85, 1], acts=["S27"], room=dict(haze=.28))
def _(S, t, q):
    fly = t > K.FLICK; u_ = float(ss(K.FLICK, LET, t)); s = hall(S, t, q, focus=1.42 * (1 - u_) + 2.6 * u_, fstop=.52 - .2 * u_); s.see(); yearsign(s, t); slot = K.sec_slot(); r_, up = turn(0); an = math.radians(K.SLOT); U = up * math.cos(an) + r_ * math.sin(an); R_ = r_ * math.cos(an) - up * math.sin(an); g = float(ss(K.FLICK - .25, K.FLICK + .2, t))
    if t < LET and g > 0: s.on(slot, R_, U, lambda c: c.drawRRect(rrect(-.017, -.062, .034, .124, .008), pt(HOT, .9 * g, 1.2 + .8 * math.sin(t * 16), stroke=.005)), blur=0)
    s.him(); pieces(s, t, 400, near=.30, avoid=[(V(.30, .72, 1.72), .26), (V(-.13, .24, 1.55), .16)])
    if fly:
        P = K.sec_fly(t); dn = t - LET; secmark(s, P, K.sec_ang(t), 1.4 + 3 * math.exp(-max(dn, 0) * 9) * (dn > 0), size=1.0 + .5 * u_, trail=[K.sec_fly(v) for v in np.linspace(max(t - .16, K.FLICK), t, 14)] if dn < .1 else None)
        if dn > 0: s.on(slot, *s.face_cam(), lambda c: c.drawCircle(0, 0, .04 + 2.2 * dn, pt(HOT, max(0, 1 - dn / .25) * .9, 3, stroke=.010)), blur=0, mir=False)
    A = motes(s, s.render(), 260, t=GR_ + t * .05, k=.7); return drain(A, 9, 0, 0, q, .46)
# ------------------------------------------------------------------ midnight
def release(s, t, n=900, **k):
    """everything that hung in the air is let go, and more: paper shot up from the foot of the clock"""
    x = wt(t) - GR_ - .01; return confetti2(s, 2 + x, n, 21, ((-4.2, 4.2), (-3.0, 7.0), (0, 7.2)), size=(.020, .034), fall=.85, burst=(V(0, 1.1, 1.4), 8.5, 2.0), cols=[(1, .93, .90), (.88, .02, .04), (1, .70, .32), (.88, .02, .04), (.80, .86, 1)], a=float(ss(0, .10, x)), **k) if x > .01 else s
def fireworks(t): x = max(t - SNAP, 0) * (1 - float(CW.back(t))); return 1 + 1.15 * float(ss(0, .25, x))
@shot2("S28", T0["S28"], T1["S28"], set="clockhall", mv=CW.moves, plates=3, acts=["S28"], room=dict(haze=.22))
def _(S, t, q):
    x = t - SNAP; hit = math.exp(-max(x, 0) * 5) * (x > 0); s = hall(S, t, q, fire=fireworks(t), win=1.15, focus=4.2, fstop=.16, gains=dict(key=1 + 1.6 * hit, prac=1.1 + 2.4 * hit)); s.see(); yearsign(s, t); secmark(s, K.sec_slot(), K.SLOT, 1.2 + 3 * hit, size=1.5); r_, up = turn(0)
    if 0 < x < 1.1: [s.on(CW.CC + V(0, -.12, 0), r_, up, lambda c, j=j, y=y: c.drawCircle(0, 0, .3 + 5.5 * (1 - math.exp(-y * 2.2)), pt(HOT if j % 2 == 0 else (1, .85, .7), max(0, 1 - y / .9) * .9, 3, stroke=.05 * max(0, 1 - y) + .006)), blur=0, mir=False) for j in range(3) for y in [x - .10 * j] if y > 0]
    av = [(V(.62, .28, 1.70), .30)]; s.him(); pieces(s, t, 420, near=.30, avoid=av); release(s, t, near=.34, avoid=av); A = s.render()
    if 0 < x < 1.3: A = bust(s, A, CW.CC + V(0, -.2, 1.9), x, n=260, sp=4.6, life=1.25, col=(1, .66, .30), k=9); A = bust(s, A, CW.CC + V(0, -.2, .2), x, n=160, sp=5.2, life=1.1, seed=5, col=(1, .30, .20), k=8)
    A = motes(s, A, 300, t=wt(t), k=.8); k_ = .46 + .54 * float(ss(-.01, .30, x)); A = drain(A, 9, 0, 0, q, k_) if k_ < .995 else A; P = s.xy(CW.CC + V(0, 0, 1.2)); return zoomblur(A, .16 * hit, P[0] / s.W, P[1] / s.H, 9, 1 + .05 * hit) * (1 + 2.6 * math.exp(-max(x, 0) * 11) * (x > 0))
# ------------------------------------------------------------------ the last look
ENDW = E("N29")
@shot2("S29", T0["S29"], T1["S29"], set="clockhall", mv=CW.moves, plates=2, acts=["S29"], room=dict(haze=.24))
def _(S, t, q):
    s = hall(S, t, q, fire=fireworks(t), win=1.15, focus=float(1.02 - .30 * ss(T0["S29"], T1["S29"], t)), fstop=.95, gains=dict(prac=1.25)); s.see(); yearsign(s, t); s.him(); pieces(s, t, 420, near=.24, avoid=[(V(.21, .30, 1.68), .22)]); release(s, t, near=.24, avoid=[(V(.21, .30, 1.68), .22)]); A = motes(s, s.render(), 260, t=wt(t), k=.7); d = float(np.clip((t - T1["S29"] + .20) / .20, 0, 1)) ** 2.2; P = s.xy(V(.245, .20, 1.665)); return zoomblur(A, .60 * d, P[0] / s.W, P[1] / s.H, 11, 1 + 1.8 * d) * (1 + 1.2 * d)
# ------------------------------------------------------------------ the time is turned back once more: the last picture is the one before the first
def _herm(a, b, va, vb, u_, D): h1 = u_ * u_ * (3 - 2 * u_); h2 = u_ - 2 * u_ ** 2 + u_ ** 3; h3 = u_ ** 3 - u_ ** 2; return a * (1 - h1) + b * h1 + va * D * h2 + vb * D * h3
@L2.camera("S30")
def _(t):
    D = T1["S30"] - T0["S30"]; u_ = float(np.clip((t - T0["S30"]) / D, 0, 1)); p0, p1, pa = cam01(0.0), cam01(.01), cam01(-.01); v = [(np.asarray(p1[i], float) - np.asarray(pa[i], float)) / .02 for i in range(4)]; A_ = (V(.12, -1.30, 1.72), V(.02, 1.3, 1.50), 27.0, -5.0); return tuple(_herm(np.asarray(A_[i], float), np.asarray(p0[i], float), (np.asarray(p0[i], float) - np.asarray(A_[i], float)) / D * 2.2, v[i], u_, D) for i in range(4))
@shot2("S30", T0["S30"], T1["S30"], set="clockhall", mv=CW.moves, plates=[0, .2, .45, 1], room=dict(haze=.22))
def _(S, t, q):
    b = float(CW.back(t)); s = clock_room(S, t, q, focus=5.4 * b + 2.6 * (1 - b), fstop=.30, fire=1 + (fireworks(t) - 1) * (1 - b), gains=dict(key=1.0, prac=1.0)); s.see(); b < .97 and yearsign_back(s, t, b); pieces(s, t, 360); b < .9 and release(s, t, near=.34); readout(s, t, float(ss(.30, .46, t - T0["S30"]))); A = motes(s, s.render(), 240, t=wt(t), k=.5); x = t - T0["S30"]; d = math.exp(-x * 10) * (1 - b); return zoomblur(A, .55 * d, .5, .40, 11, 1 + .5 * d) * (1 + 1.0 * d)
def yearsign_back(s, t, b):
    """the year sinks back into the dark above the clock"""
    return extrude(s, "2026" if b > .35 else "2027", V(0, 1.45 + 1.2 * b, NUM_Z + 2.6 * b * b), NUM_S, 0, 50 * b, .22, WHITE, 1.1 * (1 - b) ** 1.5, (.06, .065, .08), wdth=112, n=8, a=float(1 - ss(.55, .95, b)))
