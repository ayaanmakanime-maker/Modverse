"""THE INTERRUPTION: countdown, frozen second, rewind, the flight into 2026, the title."""
from film import *
import acts as AC
YC, ZC, RC = AC.YC, AC.ZC, AC.RC; T1, T2, T3, T4, T5, TG, PUSH, LET, HIT, SEC0 = AC.T1, AC.T2, AC.T3, AC.T4, AC.T5, AC.TG, AC.PUSH, AC.LET, AC.HIT, AC.SEC0; TURN = PUSH + .10   # the year clock stands behind him; all cues come from his acting
def sky(s, tc, gain=1.0, frozen=None, dz=0.0, sat=.9, fire=1.0):
    """a real beach crowd, real fireworks at different distances (Mixkit)"""
    backdrop(s, clip("fw_beach", 1.9 + tc), (0, 34, 4.1 + dz), 31, sat=sat, gain=1.15 * gain, mir=False, soft=(.62, .14, .14))
    for n, o, p, w, g in (("fw_gold", .8, (-5, 30, 15.8), 33, 1.75), ("fw_palm", 3.2, (7.5, 27, 13.4), 29, 1.45), ("fw_white", 2.0, (-7, 25, 9.2), 21, .95), ("fw_red", 1.0, (4.5, 31, 21), 34, 1.45)): backdrop(s, clip(n, max(o + tc, 0)), (p[0], p[1], p[2] + dz), w, add=True, sat=sat * .95, gain=g * gain * fire, oval=True)
    return s
@functools.lru_cache(40)
def _sil(i):
    a = cv2.imread(f"{R}/footage/work/crowd_sil/{i:04d}.jpg")[::-1][::-1]; g = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255; al = np.clip((.62 - g) / .34, 0, 1); y = np.linspace(0, 1, a.shape[0])[:, None]; al = al * np.clip((y - .40) / .12, 0, 1); rim = cv2.GaussianBlur(al, (0, 0), 3.5); rim = np.clip(al - rim, 0, 1) * 1.1; return np.dstack([(rim[..., None] * np.array([.55, .10, .06]) * .8 + al[..., None] * np.array([.010, .005, .006])).astype(np.float32), al.astype(np.float32)])
def crowd(s, tc, O=(0, -2.0, .15), w=3.9, a=1.0): im = arr_img(_sil(int(max(tc, 0) * 30) % max(nfr("crowd_sil"), 1))); r, up = turn(0); h = w * im.height() / im.width(); return s.on(O, r, up, lambda c: c.drawImageRect(im, skia.Rect.MakeWH(im.width(), im.height()), skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), SMP, pt(a=a)), mir=False)
sec_at = AC.sec_at
@shot("S01", 0, TG)
def s01(t, q, clean=False):
    z = u(0, 2.5, t) * .55 + .45 * t / 2.6; loc = np.array([.55 - .50 * z, -8.6 + 4.1 * z, 1.05 + .45 * z]); s = stage(loc, (.0, 0, 1.72 + .02 * z), 46, 0, t, q, focus=float(np.linalg.norm(loc - [0, YC, 1.6])), fstop=1.15, bg=(.0010, .0011, .0022)); sky(s, t, gain=1.0); hit = max((math.exp(-(t - c) * 6) if t > c else 0) for c in COUNT); clock(s, (0, YC, ZC), RC, sec=sec_at(t), lit=1.0 + .5 * hit, back_=.80, pulse=hit, month=11); confetti(s, t + 1, 300, 3, box=((-2.8, 2.8), (-4.6, 3.2), (0, 4.6)), split=[2.0, 3.6, 5.4, 7.5], size=(.024, .040)); crowd(s, t + .4, (0, loc[1] + 3.1, .58 + .16 * z), 3.3); shout(s, t, q); return s.render(floor=None) * (1 + .22 * hit)
def shout(s, t, q, d=3.3):
    """the crowd's THREE, TWO, ONE as solid letters in the air"""
    for i, (c, w) in enumerate(zip(COUNT, ("THREE!", "TWO!", "ONE!"))):
        x = t - c; nxt = COUNT[i + 1] if i < 2 else FREEZE
        if 0 <= x < nxt - c: e = sp(x, 4.2, .42); extrude(s, w, s.c.place(540 * q, 1500 * q, d, 0), d / 3.3 * (.25, .31, .31)[i] * (.35 + .65 * e) * (1 + .22 * x), deep=.05 * d / 3.3, col=WHITE if i < 2 else HOT, k=1.25 if i < 2 else .95, side=(.16, .02, .03), wdth=112, a=float(1 - ss(nxt - c - .10, nxt - c, x)), blur=0, bias=-.5, mir=False)
def ripple(A, x, cx, cy, q):
    """time stops: a ring of bent light runs outwards from the hand and takes the colour with it"""
    if x < 0 or x > 1.1: return A
    A = A.astype(np.float32); cx, cy = float(cx), float(cy)
    H, W_ = A.shape[:2]; r0 = (60 + 2300 * (1 - (1 - min(x / .75, 1)) ** 2.2)) * q; y, xx = np.mgrid[0:H, 0:W_].astype(np.float32); dx, dy = xx - cx, y - cy; r = np.sqrt(dx * dx + dy * dy) + 1e-3; w = (46 + 150 * x) * q; g = np.exp(-((r - r0) / w) ** 2) * (1 - float(ss(.55, 1.1, x))); k = 1 - .085 * g; B = cv2.remap(A, (cx + dx * k).astype(np.float32), (cy + dy * k).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); return B * (1 + 1.1 * g[..., None] * np.array([.9, 1.0, 1.25], np.float32))
def drain(A, x, cx, cy, q, keep=.30):
    """colour goes out of everything the ring has passed; only red stays"""
    if x <= 0: return A
    H, W_ = A.shape[:2]; r0 = (60 + 2300 * (1 - (1 - min(x / .75, 1)) ** 2.2)) * q; y, xx = np.mgrid[0:H, 0:W_].astype(np.float32); m = np.clip((r0 - np.hypot(xx - cx, y - cy)) / (70 * q) + .5, 0, 1)[..., None]; l = (A @ np.array([.2126, .7152, .0722], np.float32))[..., None]; red = np.clip((A[..., :1] - 1.8 * np.maximum(A[..., 1:2], A[..., 2:3])) / (A[..., :1] + .004), 0, 1); k = keep + (1 - keep) * red; return A * (1 - m) + (l * (1 - k) * np.array([.90, .97, 1.12], np.float32) + A * k) * m
def frozen(t, q, loc, look_, lens, fstop=1.3, f=None, sec=SEC0, hour=0.0, minute=0.0, tc=None, month=11, conf=True, gain=.80, dc=0.0, clk=1.0, second=False, yr=1.0, hand=False):
    s = stage(loc, look_, lens, 0, t, q, focus=f or float(np.linalg.norm(np.array(loc) - [.25, -.15, 1.55])), fstop=fstop, bg=(.0010, .0011, .0022)); sky(s, FREEZE if tc is None else tc, gain=gain, sat=.80); clock(s, (0, YC, ZC), RC, sec=sec, hour=hour, minute=minute, back_=.86, month=month, lit=.9 * clk, second=second, yr=yr)
    if conf: confetti(s, FREEZE + 1 + dc, 300, 3, box=((-2.8, 2.8), (-2.6, 3.2), (0, 4.6)), split=[1.2, 2.4, 3.2], size=(.022, .036), avoid=[((.46, -.10, 1.68), .36), ((.40, -.12, 1.30), .22)] + ([(AC.on_bar(sec) - [0, .05, 0], .15)] if hand else []))          # hand: nothing flies in front of his fingers
    return s
@shot("S01b", TG, T1)
def s01b(t, q):
    """a black hand closes around the second hand; time stops"""
    loc, lk, le = AC.CAMS["S01b"](t); x = t - FREEZE; tt = min(t, FREEZE); s = frozen(t, q, loc, lk, le, fstop=.9, f=1.02, tc=tt, dc=tt - FREEZE + max(x, 0) * .03, clk=1.15, gain=.95); shout(s, t, q, .78); nx(s, "S01b", t, TG, 1.0); A = s.render(floor=None); P = s.xy(AC.on_bar(SEC0, .60)); A = drain(A, x, P[0], P[1], q); return ripple(A, x, P[0], P[1], q) * (1 + .5 * math.exp(-max(x, 0) * 10) * (x > 0))
@shot("S02", T1, T2)
def s02(t, q): loc, lk, le = AC.CAMS["S02"](t); s = frozen(t, q, loc, lk, le, dc=(t - FREEZE) * .03); nx(s, "S02", t, T1, 3.2); A = s.render(floor=.35, glow=[(0, 0, (.04, .006, .004), 1.4)]); return drain(A, 9, 0, 0, q, .42 + .0 * t)
def spin(t):
    """how far the year has run backwards: 0 at the push, 360 = one turn of the hour hand = twelve months"""
    x = max(t - TURN, 0); return 360 * (1 - math.exp(-(x / .95) ** 2.2)) if x > 0 else 0.0
@shot("S03", T2, T3)
def s03(t, q):
    loc, lk, le = AC.CAMS["S03"](t); a = spin(t); m = int((12 - a / 30) - 1e-6) % 12 if a > 1 else 11; dive = u(T3 - .55, T3 + .10, t); free = t > LET + .02; s = frozen(t, q, loc, lk, le, sec=AC.bar(t) - a * 3.0 * (t > LET), hour=-a, minute=-a * 4, tc=max(FREEZE - a / 170, .0), month=m, dc=(T2 - FREEZE) * .03 - a / 330, fstop=1.3 * (1 - dive), clk=1 + .5 * dive, second=free, yr=1 - sm(T2 + .02, T2 + .30, t) + sm(T3 - .62, T3 - .40, t)); nx(s, "S03", t, T2, max(.10, s.depth((.46, -.12, 1.45))), a=1 - sm(.80, .95, dive)); A = s.render(floor=.35, glow=[(0, 0, (.04, .006, .004), 1.4)]); k = sm(TURN, TURN + .7, t); return drain(A, 9, 0, 0, q, .42 + .58 * k)
def loop_in(A, x, q, d=.36):
    """the last look: inside the pupil waits the first picture of the film; at the end it fills the frame, so the film can start again without a cut"""
    if x < -d: return A
    H, W_ = A.shape[:2]; e = float(ss(-d, 0, x)) ** 1.5; B = s01(0.0, q); k = .42 + .58 * e; M = np.float32([[k, 0, W_ / 2 * (1 - k)], [0, k, H / 2 * (1 - k)]]); B = cv2.warpAffine(B, M, (W_, H), flags=cv2.INTER_AREA if k < .8 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); y, xx = np.mgrid[0:H, 0:W_].astype(np.float32); dx, dy = xx - W_ / 2, y - H / 2; r = np.hypot(dx, dy); R0 = 1180 * q * e ** 1.15; th = np.arctan2(dy, dx); f = .5 + .5 * np.sin(th * 61 + 2.3 * np.sin(th * 17)) * np.sin(th * 23 + 1.1); w = (70 + 260 * e) * q; m = np.clip((R0 - r) / (16 * q + 10 * e) + .5, 0, 1)[..., None]; rim = np.exp(-np.maximum(r - R0, 0) / w) * (r > R0 - 6 * q) * (.35 + 1.3 * f ** 2) * min(1, e * 6); return A * (1 - m) * (1 - .6 * e) + B * m + (rim * (1 - e ** 3) * 1.5)[..., None] * np.array([1.0, .10, .05], np.float32)
# ------------------------------------------------------------------ 2026, built from hundreds of living memories
NAMES = [n for n in "party party2 tanker tanker_top pump fans kick stadium dribble ghat diya city_hk city_top shibuya cheers code server fest stage lab scope a2_ignite a2_rise a2_splash a2_chutes fw_white fw_gold fw_sea paper phone code_eye gigphone marathon blockade".split() if nfr(n) > 20]
def memories(s, t, form, Z=6.4, O=(0, 0, 2.9), burst=0.0, cols=22, gain=1.9, dark=0.0, yaw=0.0, seed=2, lag=.9, sz=1.0):
    """form 0: a cloud of floating pictures; 1: the digits 2026; burst: flies apart"""
    C, cw, ch = digit_cells(cols=cols); n = len(C); r = np.random.default_rng(seed); j = r.random((n, 4)); g = r.normal(size=(n, 3)); O = np.asarray(O, float); tg = np.c_[C[:, 0] * Z, (j[:, 0] - .5) * .34, C[:, 1] * Z]; a = j[:, 1] * 6.283; cl = np.c_[np.sin(a) * (1.6 + 4.2 * j[:, 2]), -7 + 15 * j[:, 3], np.cos(a) * (1.3 + 4.6 * j[:, 2])] + .25 * np.sin(t * .8 + 6 * j[:, 1:4]); cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); order = np.argsort(np.argsort(j[:, 2]))
    for i in range(n):
        e = float(s5(0, 1, np.clip(form * (1 + lag) - lag * order[i] / n, 0, 1))); p = cl[i] * (1 - e) + tg[i] * e
        if burst > 0: p = p + np.array([g[i, 0] * 1.5, -abs(g[i, 1]) * 5.5 - 1.2, g[i, 2] * 1.5]) * burst ** 1.5
        p = np.array([p[0] * cy - p[1] * sy, p[0] * sy + p[1] * cy, p[2]]) + O; d = s.depth(p)
        if d < .25 or d > 40: continue
        big = (1 + 1.2 * (1 - e)) * sz; w, h = cw * Z * .96 * big, ch * Z * .95 * big; x, y, z = s.xy(p); m = w * s.f / max(z, .05)
        if x < -m or x > s.W + m or y < -m or y > s.H + m: continue
        ya, pi_ = (g[i, 0] * 46 * (1 - e) + yaw + g[i, 0] * 160 * burst), (g[i, 1] * 26 * (1 - e) + g[i, 1] * 120 * burst); rr, uu = turn(ya, pi_); k = gain * (.75 + .7 * j[i, 1]) * (1 - dark * (order[i] < n * .5)) * min(1, d / 1.2); nm = NAMES[i % len(NAMES)]; im = clip(nm, t + i * .37) if m > 150 * s.W / 1080 and m < 4000 else thumb(nm, t + i * .37)
        def go(c, im=im, w=w, h=h, k=k): small(c, im, w, h, pt(filt=grade(.80, round(k, 2), (1.0, .95, .97)))); c.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), pt((.6, .72, 1), .30, .30 * k, stroke=max(.004, 1.0 * max(z, .1) / s.f)))
        s.on(p, rr, uu, go)
    return s
@shot("S04", T3, T4)
def s04(t, q):
    x = (t - T3) / (T4 - T3); w = W("N03", "completely"); loc = path(t, [(T3, (0, -17.0, 2.4)), (T3 + 2.6, (.55, -10.2, 2.9)), (T4 + .1, (-.5, -8.2, 2.6))])[0]; s = stage(loc, (0, 0, 2.36 - .26 * x), 31.5, 3 * math.sin(x * 3), t, q, focus=10.0, fstop=.8, bg=(.0007, .0009, .0018)); form = .02 + .98 * u(T3 - .2, W("N03", "December") + .25, t); memories(s, t, form, burst=.9 * u(w + .55, T4 + .35, t) ** 1.4, yaw=-5 + 9 * x)
    Q = np.array([[math.sin(v * 1.3 + .4) * 1.9, -15 + v * 3.1, .55 + .30 * math.sin(v * 2.1)] for v in np.linspace(0, 6.5, 120)]); line3(s, Q[:max(4, int(120 * u(T3, T3 + 2.4, t)))], .016, k=2.6); A = s.render(floor=.42, glow=[(0, -2, (.022, .001, .002), 2.5)]); A = dust(s, A, 420, t=t); return A
# ------------------------------------------------------------------ he walks through hanging footage; half of it goes dark
AISLE = [(-1, n) for n in ("tanker", "fans", "fest", "a2_ignite", "party", "ghat")] + [(1, n) for n in ("a2_splash", "kick", "code", "stadium", "lab", "shibuya")]
@shot("S05", T4, T5)
def s05(t, q):
    loc, lk, le = AC.CAMS["S05"](t); s = stage(loc, lk, le, 0, t, q, focus=4.4, fstop=1.0, bg=(.0007, .0009, .0017)); f = W("N04", "forgotten"); h = HIT
    for i, (sd, n) in enumerate(AISLE):
        j = i % 6; O = np.array([sd * (1.02 + .10 * (j % 2)), -1.3 + j * 1.25, 1.62 + .16 * ((j * 7) % 3 - 1)]); off = (i * 5) % 2; dim = 1 - .93 * off * sm(f + .05 * j, f + .12 + .05 * j, t); ho = sm(h - .03, h + .12, t); shot_panel(s, O + [sd * .55 * ho, 0, .0], 1.02, 1.62, clip(n, t - T4 + i), -sd * 54, 0, dim=max(dim, .05) * (1 - .62 * ho), lit=.3 + .7 * dim, gain=1.15)
    line3(s, np.array([[.35 * math.sin(v * .8), v, .012] for v in np.linspace(-2.6, 11, 60)]), .012, k=2.4); nx(s, "S05", t, T4, 3.6)
    if t > h - .02:
        x = t - h
        for i, (w_, z, sz, c, k, sd) in enumerate((("2026", 2.86, .60, WHITE, 1.15, (.10, .12, .18)), ("WAS ACTUALLY", 2.515, .165, WHITE, 1.05, (.10, .12, .18)), ("INSANE", 2.19, .445, HOT, .95, (.16, .004, .008)))):
            y = x - (.0, .24, .48)[i]
            if y > 0: e = sp(y, 3.4, .5); extrude(s, w_, (0, .55 - .0 * i - (1 - e) * 1.6, z), sz, yaw=(1 - e) * (24 if i % 2 else -24), deep=.07, col=c, k=k * (1 + 2.2 * math.exp(-y * 9)), side=sd, wdth=112, bias=-.2)
    return s.render(floor=.50, glow=[(0, .2, (.035, .0012, .002), 1.3)])
