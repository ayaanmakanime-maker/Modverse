"""THE FINAL COUNTDOWN: twelve months stand like the hours of a clock, break into their memories, become 2026; the second is given back; midnight; the last look."""
from film import *
from stage import _splat
from scipy.optimize import linear_sum_assignment
import acts as AC, ch0 as C0
T26, T27, LETGO, T28, T29 = AC.T26, AC.T27, AC.LETGO, AC.T28, AC.T29
MON = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split()
SW0 = W("N26") - .14; SW1 = W("N26", "billions") - .10                                           # the red hand sweeps once around
BRK = W("N26", "and") - .15; DONE = W("N26", "still") + .10                                      # the panels break up, the number stands
MID = LETGO + .42; SEVEN = W("N28", 2) + .06
PW, PH, NX_, NY_ = 1.14, 1.92, 4, 8
# ------------------------------------------------------------------ numbers made of small tiles; 2026 and 2027 share the first three digits
@functools.lru_cache(4)
def tiles(cols=52, cell=1.28):
    """centres (x right, z up, height of a digit = 1) of the tiles of 202, 6 and 7; the tiles of the 6 already sorted so that each has the shortest way to its place in the 7"""
    H = 900; o = {}; w0 = text_w("202", H * 1.3, "A", 900, 104, -.02); wl = {k: text_w("202" + k, H * 1.3, "A", 900, 104, -.02) for k in "67"}; cw = wl["6"] / cols; ch = cw / cell
    for k in "67":
        W_ = int(max(wl.values())) + 60; A = np.zeros((H + 200, W_, 4), np.uint8); S = skia.Surface.MakeRasterDirect(skia.ImageInfo.MakeN32Premul(W_, H + 200), A, W_ * 4); c = S.getCanvas(); text(c, "202" + k, 0, H + 60, H * 1.3, "A", 900, 104, -.02, "l", pt()); del c, S; m = A[..., 3] / 255; ys = np.where(m.max(1) > .4)[0]; y0, y1 = ys[0], ys[-1] + 1; h = y1 - y0; P = []
        for j in range(int(h / ch)):
            for i in range(cols + 2):
                x0 = i * cw; f = m[int(y0 + j * ch):int(y0 + (j + 1) * ch), int(x0):int(x0 + cw)]
                if f.size and f.mean() > .5: P.append(((x0 + cw / 2 - wl["6"] / 2) / h, .5 - (j + .5) * ch / h, x0 + cw / 2 > w0))
        o[k] = np.array(P); hh = h
    a = o["6"][o["6"][:, 2] < .5][:, :2]; six = o["6"][o["6"][:, 2] > .5][:, :2]; sev = o["7"][o["7"][:, 2] > .5][:, :2]; n = len(six); sv = sev[np.linspace(0, len(sev) - 1, n).round().astype(int)]
    D = np.linalg.norm(six[:, None] - sv[None], axis=-1); _, j = linear_sum_assignment(D); return a, six, sv[j], cw / hh, ch / hh
def tile(c, im, w, h, k, blank=0.0, col=WHITE, src=None):
    """one small glass tile: a piece of a picture, or blank light"""
    if blank < 1:
        if src is None: small(c, im, w, h, pt(filt=grade(.85, round(k, 2), (1, .96, .98))))
        else: c.drawImageRect(im, src, skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), SMP, pt(filt=grade(.9, round(k, 2))))
    if blank > 0: c.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), pt(col, blank, 1.0))
# ------------------------------------------------------------------ S26
def month_im(i, t): n = "rc_" + MON[i].lower(); return clip(n, t) if nfr(n) > 4 else clip(("fw_gold", "tanker", "stadium", "a2_rise", "stage", "kick", "fans", "lab", "shibuya", "bigben", "code", "city_hk")[i], t + i)
def where(i, t):
    """place and turn of a month panel: 12 o'clock is December"""
    r, turn_, tilt = AC.ring26(t); a = turn_ - 30 * (i + 1); q = math.radians(a); k = math.radians(tilt); h = PH / 2; O = np.array([(r + h * math.sin(-k)) * math.sin(q), -(r + h * math.sin(-k)) * math.cos(q), .16 + h * math.cos(k)]); return O, a + 180, tilt
def lit_at(i): return SW0 + (SW1 - SW0) * (i + 1) / 12
NUM26 = dict(O=np.array([1.11, 4.46, 3.16]), yaw=-14.0, h=1.16)
@shot("S26", T26, T27)
def s26(t, q):
    loc, lk, le = AC.CAMS["S26"](t); d0 = float(np.linalg.norm(loc - lk)); s = stage(loc, lk, le, 0, t, q, focus=d0, fstop=.5 + .5 * u(T26 + 2, T26 + 5, t), bg=(.0006, .0008, .0016)); r, tr, tilt = AC.ring26(t); gone = sm(BRK, BRK + .6, t)
    # the glowing line: a hand that sweeps over the floor and draws the ring
    f = float(np.clip((t - SW0) / (SW1 - SW0), 0, 1)); f = f + .012 * math.sin(f * 24 * math.pi) if 0 < f < 1 else f; an = [math.radians(tr - 360 * v) for v in np.linspace(0, max(f, .002), max(2, int(90 * f)))]; R0 = r - .10; la = (1 - sm(BRK + .2, BRK + 1.0, t))
    if la > 0: line3(s, np.array([[R0 * math.sin(a), -R0 * math.cos(a), .012] for a in an]), .018, k=2.8, a=la)
    ha = sm(T26 + .1, SW0, t) * (1 - sm(SW1, SW1 + .5, t))
    if ha > 0: a = an[-1]; line3(s, np.array([[v * math.sin(a), -v * math.cos(a), .012] for v in np.linspace(.40, R0, 14)]), .026, k=3.2, a=ha)
    a_, six, sev, cw, ch = tiles(); N = np.r_[a_, six]; n = len(N); rnd = np.random.default_rng(4); J = rnd.random((n, 4)); home = np.argsort(np.argsort(N[:, 0] * 3 + N[:, 1] + J[:, 0] * .8))                       # which memory goes where
    for i in range(12):
        x = t - lit_at(i); on = sm(-.02, .05, x); O, ya, ti = where(i, t); al = 1 - sm(BRK + .02 * i, BRK + .02 * i + .22, t); fl = 1.6 * math.exp(-max(x, 0) * 7) * on
        if al <= 0: continue
        def over(c, w, h, i=i, on=on): text(c, MON[i], -w / 2 + .09, h / 2 - .12, .30, "A", 900, 108, -.01, paint=pt(WHITE, .25 + .75 * on, 1.0))
        shot_panel(s, O, PW, PH, month_im(i, max(t - lit_at(i), 0)), ya, ti, dim=.06 + .94 * on + fl, lit=.25 + .75 * on + fl, gain=1.05, a=al, over=over, sat=.95)
    if t > BRK - .05:
        H = .90; rr, uu = s.face_cam(); O26 = s.c.place((540 + 26 * (T27 - t)) * q, 330 * q, 7.2, 0); nn_ = np.cross(rr, uu); yw = math.radians(-7 + 5 * (T27 - t)); rr = rr * math.cos(yw) + nn_ * math.sin(yw)
        for m in range(n):
            pn = m % 12; k = m // 12; gx, gy = k % NX_, (k // NX_) % NY_; st = BRK + .02 * pn + .50 * J[m, 1]; e = float(s5(0, 1, np.clip((t - st) / (DONE - BRK - .55), 0, 1))); al = sm(st - .12, st - .02, t)
            if al <= 0: continue
            O, ya, ti = where(pn, t); r1, u1 = turn(ya, ti); w1, h1 = PW / NX_, PH / NY_; p0 = O + r1 * ((gx + .5) * w1 - PW / 2) + u1 * (PH / 2 - (gy + .5) * h1); g = N[home[m]]; p1 = O26 + rr * g[0] * H + uu * g[1] * H; lift = math.sin(math.pi * e); p = p0 * (1 - e) + p1 * e + np.array([(J[m, 2] - .5) * 1.6, (J[m, 3] - .5) * 1.4, .55 + .8 * J[m, 0]]) * lift * .8; d = s.depth(p)
            if d < .3: continue
            w, h = w1 * (1 - e) + cw * H * .93 * e, h1 * (1 - e) + ch * H * .92 * e; R_ = r1 * (1 - e) + rr * e; U_ = u1 * (1 - e) + uu * e; sp_ = (J[m, 2] - .5) * 9 * lift; R_ = R_ / (np.linalg.norm(R_) + 1e-6); U_ = U_ - R_ * (U_ @ R_); nn = np.linalg.norm(U_); U_ = U_ / nn if nn > 1e-3 else np.array([0, 0, 1.0]); nr = np.cross(R_, U_); R_ = R_ * math.cos(sp_) + nr * math.sin(sp_); im = month_im(pn, max(t - lit_at(pn), 0)); iw, ih = im.width(), im.height(); sc = min(iw / PW, ih / PH); sx, sy = iw / 2 + ((gx) * w1 - PW / 2) * sc, ih / 2 + (gy * h1 - PH / 2) * sc; src = skia.Rect.MakeXYWH(sx, sy, w1 * sc, h1 * sc); gl = 1.05 + 1.0 * e
            s.on(p, R_, U_, lambda c, im=im, w=w, h=h, k=gl, src=src, al=al: tile(c, im, w, h, k, .30 * e, (.75, .82, 1.0), src), bias=-.01)
    nx(s, "S26", t, T26, d0); A = s.render(floor=.40, glow=[(0, 0, (.030, .0012, .002), 1.5)]); return dust(s, A, 360, t=t)
# ------------------------------------------------------------------ S27: the second goes back
@shot("S27", T27, T28)
def s27(t, q):
    loc, lk, le = AC.CAMS["S27"](t); go = max(t - MID, 0); hit = math.exp(-go * 7) if t > MID else 0; s = C0.frozen(t, q, loc, lk, le, fstop=1.3, tc=FREEZE + go * 1.0, dc=go, clk=1 + 1.2 * hit, gain=.80 + .5 * sm(0, .2, go), yr=sm(LETGO - .15, LETGO + .10, t), hand=True); nx(s, "S27", t, T27, s.depth((.46, -.12, 1.45))); A = s.render(floor=.35, glow=[(0, 0, (.04, .006, .004), 1.4)]); return A * (1 + .35 * hit)
# ------------------------------------------------------------------ S28: midnight
NUM27 = dict(O=np.array([-.98, 9.0, 6.45]), yaw=0.0, h=1.88)
@shot("S28", T28, T29)
def s28(t, q):
    loc, lk, le = AC.CAMS["S28"](t); x = t - T28; s = stage(loc, lk, le, 0, t, q, focus=4.0, fstop=.55, bg=(.0010, .0011, .0022)); C0.sky(s, FREEZE + (t - MID), gain=.40, dz=-1.5, sat=.8); a_, six, sev, cw, ch = tiles(); H = NUM27["h"]; O = NUM27["O"]; rr, uu = turn(0); rnd = np.random.default_rng(8); J = rnd.random((len(a_) + len(six), 5)); hit = math.exp(-max(t - SEVEN, 0) * 5) if t > SEVEN else 0
    for m, g in enumerate(a_):
        fl = T28 + .30 + (g[0] + 1.4) * .22 + .10 * J[m, 0]; e = u(fl, fl + .34, t); an = math.pi * e; w, h = cw * H * .93, ch * H * .92; R_ = rr * math.cos(an) + np.array([0, 1, 0]) * math.sin(an); n_ = C0.NAMES[m % len(C0.NAMES)]
        s.on(O + rr * g[0] * H + uu * g[1] * H, R_, uu, lambda c, n_=n_, w=w, h=h, e=e, m=m: tile(c, thumb(n_, t + m * .37), w, h, 2.3, float(e > .5), (1.25, 1.28, 1.36)))
    for m in range(len(six)):
        k = len(a_) + m; st = T28 + .34 + .30 * J[k, 0]; e = float(s5(0, 1, np.clip((t - st) / (SEVEN - st), 0, 1))); g = six[m] * (1 - e) + sev[m] * e; lift = math.sin(math.pi * e); p = O + rr * g[0] * H + uu * g[1] * H + np.array([(J[k, 1] - .35) * 2.4, -2.2 * J[k, 2], (J[k, 3] - .5) * 2.0]) * lift; an = (J[k, 4] - .5) * 14 * lift + math.pi * e; w, h = cw * H * .93, ch * H * .92; R_ = rr * math.cos(an) + np.array([0, 1, 0]) * math.sin(an); red = float(e > .5)
        s.on(p, R_, uu, lambda c, w=w, h=h, red=red, m=m: tile(c, thumb(C0.NAMES[m % len(C0.NAMES)], t + m * .37), w, h, 2.3, red, tuple(v * (1.55 + 1.6 * hit) for v in HOT)))
    confetti(s, FREEZE + 1 + x + .3, 420, 5, box=((-3.0, 3.0), (-2.9, 5.0), (0, 6.2)), split=[1.6, 3.0, 4.4, 7.0], size=(.022, .038), k=1.1, avoid=[((0, 0, 1.68), .34), ((0, 0, 1.25), .30)]); nx(s, "S28", t, T28, 3.9); A = s.render(floor=.50, glow=[(0, .5, (.05, .004, .004), 1.6)]); A = sparks(s, A, (1.3, 8.6, 6.4), t - SEVEN, n=260, seed=4, sp=5.0, life=1.1, col=(1, .30, .16), k=5.0, size=.014); return A * (1 + .20 * hit + .5 * math.exp(-x * 9))
# ------------------------------------------------------------------ S29: the last look, and into his eye
@shot("S29", T29, END)
def s29(t, q):
    loc, lk, le = AC.CAMS["S29"](t); dv = u(END - .42, END + .02, t); s = stage(loc, lk, le, 0, t, q, focus=1.75, fstop=1.5 * (1 - .8 * dv), bg=(.0010, .0011, .0022)); C0.sky(s, FREEZE + 3.2 + (t - T29), gain=.42, dz=-3.0); confetti(s, FREEZE + 5 + t - T29, 260, 9, box=((-2.4, 2.4), (-1.2, 4.0), (0, 3.6)), split=[1.2, 2.0, 3.2], size=(.016, .030), avoid=[((0, 0, 1.66), .34)]); nx(s, "S29", t, T29, 1.75); A = s.render(floor=None); return C0.loop_in(A, t - END, q)
