"""THE INTERRUPTION: countdown, frozen second, rewind, the flight into 2026, the title."""
from film import *
YC = .25; ZC = 1.27; RC = 1.25                                                                   # the year clock stands behind him
T1 = W("N01") - .20; T2 = W("N02") - .28; TURN = W("N02", "slightly") + .18; T3 = W("N03") - .30; T4 = W("N04") - .28; HIT = E("N04") + .10; T5 = W("N05") - .32
def sky(s, tc, gain=1.0, frozen=None, dz=0.0, sat=.9, fire=1.0):
    """a real beach crowd, real fireworks at different distances (Mixkit)"""
    backdrop(s, clip("fw_beach", 1.9 + tc), (0, 34, 4.1 + dz), 31, sat=sat, gain=1.15 * gain, mir=False, soft=.14)
    for n, o, p, w, g in (("fw_gold", .8, (-5, 30, 15.5), 24, 1.5), ("fw_palm", 3.2, (7.5, 27, 13.0), 21, 1.25), ("fw_white", 2.0, (-7, 25, 8.6), 15, .85), ("fw_red", 1.0, (4.5, 31, 21), 24, 1.2)): backdrop(s, clip(n, max(o + tc, 0)), (p[0], p[1], p[2] + dz), w, add=True, sat=sat * .95, gain=g * gain * fire, soft=.22)
    return s
@functools.lru_cache(40)
def _sil(i):
    a = cv2.imread(f"{R}/footage/work/crowd_sil/{i:04d}.jpg")[::-1][::-1]; g = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255; al = np.clip((.62 - g) / .34, 0, 1); y = np.linspace(0, 1, a.shape[0])[:, None]; al = al * np.clip((y - .40) / .12, 0, 1); rim = cv2.GaussianBlur(al, (0, 0), 3.5); rim = np.clip(al - rim, 0, 1) * 1.1; return np.dstack([(rim[..., None] * np.array([.55, .10, .06]) * .8 + al[..., None] * np.array([.010, .005, .006])).astype(np.float32), al.astype(np.float32)])
def crowd(s, tc, O=(0, -2.0, .15), w=3.9, a=1.0): im = arr_img(_sil(int(max(tc, 0) * 30) % max(nfr("crowd_sil"), 1))); r, up = turn(0); h = w * im.height() / im.width(); return s.on(O, r, up, lambda c: c.drawImageRect(im, skia.Rect.MakeWH(im.width(), im.height()), skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), SMP, pt(a=a)), mir=False)
def sec_at(t):
    """degrees of the second hand: it jumps with every shout and is caught just before twelve"""
    return -24 + 6 * sum(sp(t - c, 5.5, .50) for c in COUNT[:3]) + 4.6 * sm(2.2, FREEZE, t)
SEC0 = -24 + 18 + 4.6
@shot("S01", 0, T1)
def s01(t, q):
    tt = min(t, FREEZE); z = (u(0, 2.5, t) * .55 + .45 * t / 2.6) if t < 2.6 else 1.0; loc = np.array([.55 - .50 * z, -8.6 + 4.1 * z, 1.05 + .45 * z]); s = stage(loc, (.0, 0, 1.72 + .02 * z), 46, 0, t, q, focus=float(np.linalg.norm(loc - [0, YC, 1.6])), fstop=1.15, bg=(.0010, .0011, .0022)); dr = max(t - FREEZE, 0) * .05; sky(s, tt + dr, gain=1.0); hit = max((math.exp(-(t - c) * 6) if t > c else 0) for c in COUNT); clock(s, (0, YC, ZC), RC, sec=sec_at(tt), lit=1.0 + .5 * hit, back_=.80, pulse=hit, month=11); confetti(s, tt + dr + 1, 300, 3, box=((-2.8, 2.8), (-4.6, 3.2), (0, 4.6)), split=[2.0, 3.6, 5.4, 7.5], size=(.024, .040)); crowd(s, tt + .4, (0, loc[1] + 3.1, .58 + .16 * z), 3.3)
    for i, (c, w) in enumerate(zip(COUNT, ("THREE!", "TWO!", "ONE!"))):
        x = t - c; nxt = COUNT[i + 1] if i < 2 else FREEZE
        if 0 <= x < nxt - c: e = sp(x, 4.2, .42); extrude(s, w, s.c.place(540 * q, 1500 * q, 3.3, 0), .30 * (.35 + .65 * e) * (1 + .22 * x), deep=.05, col=WHITE if i < 2 else HOT, k=1.25 if i < 2 else .95, side=(.16, .02, .03), wdth=112, a=float(1 - ss(nxt - c - .10, nxt - c, x)), bias=-.5, mir=False)
    A = s.render(floor=None); return A * (1 + .22 * hit)
def frozen(t, q, loc, look_, lens, fstop=1.3, f=None, sec=SEC0, hour=0.0, minute=0.0, tc=None, month=11, conf=True, gain=.80, dc=0.0, clk=1.0):
    s = stage(loc, look_, lens, 0, t, q, focus=f or float(np.linalg.norm(np.array(loc) - [.25, -.15, 1.55])), fstop=fstop, bg=(.0010, .0011, .0022)); sky(s, FREEZE if tc is None else tc, gain=gain, sat=.80); clock(s, (0, YC, ZC), RC, sec=sec, hour=hour, minute=minute, back_=.86, month=month, lit=.9 * clk, second=False)
    if conf: confetti(s, FREEZE + 1 + dc, 300, 3, box=((-2.8, 2.8), (-2.6, 3.2), (0, 4.6)), split=[1.2, 2.4, 3.2], size=(.022, .036))
    return s
def cam2(t): z = (t - T1) / (T3 - T1); e = float(s5(0, 1, z * 1.15)); return np.array([-.30 + .62 * z, -3.95 + .75 * e, 1.34 + .10 * e]), np.array([.10 + .06 * e, 0, 1.40 + .07 * e]), 45
@shot("S02", T1, T2)
def s02(t, q): loc, lk, le = cam2(t); s = frozen(t, q, loc, lk, le); nx(s, "S02", t, T1, 3.3); return s.render(floor=.35, glow=[(0, 0, (.04, .006, .004), 1.4)])
def spin(t):
    """how far the year has run backwards: 0 at the push, 360 = one turn of the hour hand = twelve months"""
    x = max(t - TURN, 0); return 360 * (1 - math.exp(-(x / .95) ** 2.2)) if x > 0 else 0.0
@shot("S03", T2, T3)
def s03(t, q):
    loc, lk, le = cam2(t); a = spin(t); m = int((12 - a / 30) - 1e-6) % 12 if a > 1 else 11; dive = u(T3 - .55, T3 + .10, t); loc = loc * (1 - dive) + np.array([0, YC - .35, ZC]) * dive; lk = lk * (1 - dive) + np.array([0, YC + 1, ZC]) * dive; s = frozen(t, q, loc, lk, le - 14 * dive, sec=SEC0, hour=-a, minute=-a * 4, tc=max(FREEZE - a / 170, .0), month=m, dc=-a / 330, fstop=1.3 * (1 - dive), clk=1 + .5 * dive); nx(s, "S03", t, T2, 3.1, a=1 - sm(.25, .6, dive)); A = s.render(floor=.35, glow=[(0, 0, (.04, .006, .004), 1.4)]); return A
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
    x = (t - T3) / (T4 - T3); w = W("N03", "completely"); loc = path(t, [(T3, (0, -17.0, 2.4)), (T3 + 2.6, (.55, -10.2, 2.9)), (T4 + .1, (-.5, -8.2, 2.6))])[0]; s = stage(loc, (0, 0, 2.86), 34, 3 * math.sin(x * 3), t, q, focus=10.0, fstop=.8, bg=(.0007, .0009, .0018)); form = .02 + .98 * u(T3 - .2, W("N03", "December") + .25, t); memories(s, t, form, burst=.9 * u(w + .55, T4 + .35, t) ** 1.4, yaw=-5 + 9 * x)
    Q = np.array([[math.sin(v * 1.3 + .4) * 1.9, -15 + v * 3.1, .55 + .30 * math.sin(v * 2.1)] for v in np.linspace(0, 6.5, 120)]); line3(s, Q[:max(4, int(120 * u(T3, T3 + 2.4, t)))], .016, k=2.6); A = s.render(floor=.42, glow=[(0, -2, (.022, .001, .002), 2.5)]); A = dust(s, A, 420, t=t); return A
# ------------------------------------------------------------------ he walks through hanging footage; half of it goes dark
AISLE = [(-1, n) for n in ("tanker", "fans", "fest", "a2_ignite", "party", "ghat")] + [(1, n) for n in ("a2_splash", "kick", "code", "stadium", "lab", "shibuya")]
def cam5(t): z = (t - T4) / (T5 - T4); return np.array([.14 - .28 * z, -4.3 - .30 * z, 1.22]), np.array([0, 0, 1.42]), 42
@shot("S05", T4, T5)
def s05(t, q):
    loc, lk, le = cam5(t); s = stage(loc, lk, le, 0, t, q, focus=3.3, fstop=1.0, bg=(.0007, .0009, .0017)); f = W("N04", "forgotten"); h = HIT
    for i, (sd, n) in enumerate(AISLE):
        j = i % 6; O = np.array([sd * (1.02 + .10 * (j % 2)), -1.3 + j * 1.25, 1.62 + .16 * ((j * 7) % 3 - 1)]); off = (i * 5) % 2; dim = 1 - .93 * off * sm(f + .05 * j, f + .12 + .05 * j, t); ho = sm(h - .03, h + .12, t); shot_panel(s, O + [sd * .55 * ho, 0, .0], 1.02, 1.62, clip(n, t - T4 + i), -sd * 54, 0, dim=max(dim, .05) * (1 - .62 * ho), lit=.3 + .7 * dim, gain=1.15)
    line3(s, np.array([[.35 * math.sin(v * .8), v, .012] for v in np.linspace(-2.6, 11, 60)]), .012, k=2.4); nx(s, "S05", t, T4, 3.6)
    if t > h - .02:
        x = t - h
        for i, (w_, z, sz, c, k, sd) in enumerate((("2026", 2.52, .60, WHITE, 1.15, (.10, .12, .18)), ("WAS ACTUALLY", 2.115, .165, WHITE, 1.05, (.10, .12, .18)), ("INSANE", 1.80, .47, HOT, .95, (.16, .004, .008)))):
            y = x - (.0, .24, .48)[i]
            if y > 0: e = sp(y, 3.4, .5); extrude(s, w_, (0, .55 - .0 * i - (1 - e) * 1.6, z - .10), sz, yaw=(1 - e) * (24 if i % 2 else -24), deep=.07, col=c, k=k * (1 + 2.2 * math.exp(-y * 9)), side=sd, wdth=112, bias=-.2)
    return s.render(floor=.50, glow=[(0, .2, (.035, .0012, .002), 1.3)])
