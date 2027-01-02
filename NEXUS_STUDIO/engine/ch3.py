"""THE INTERNET LOST ITS MIND: the phone, the planet as a football, Bangaranga, a network without humans, thirteen years of loading."""
from film import *; from stage import _splat; import acts as AC; from ch0 import crowd; from ch2 import stars, RAW
T12, T13, T14, T15, T15b, T16, T17 = AC.T12, AC.T13, AC.T14, AC.T15, AC.T15b, AC.T16, AC.T17; UN = W("N12", "unfortunately")
# ------------------------------------------------------------------ an invented feed (no real app, no real people)
POSTS = [("orbit.daily", "nobody asked, but here is my top 40 of clouds", "city_hk", "2.1M"), ("user_88412", "day 212 of arguing with a stranger", "code_eye", "840K"), ("snackfacts", "you have been opening bananas wrong", "cheers", "5.7M"), ("maps.wrong", "every country, but it is soup", "paper", "1.3M"), ("quietplants", "my cactus has notes", "diya", "96K"), ("loud.takes", "part 47 of 300", "stage", "3.3M")]
def post(c, x, y, w, h, i, t, k=1.0):
    nm, tx, cl, lk = POSTS[i % len(POSTS)]; c.drawRRect(rrect(x, y, w, h, w * .045), pt((.020, .026, .042), 1, k)); cover(c, clip(cl, t + i), w, h * .66, x, y + h * .15, paint=pt(filt=grade(.9, 1.15 * k))); c.drawCircle(x + w * .085, y + h * .075, w * .042, pt([(.9, .08, .1), (.25, .5, .95), (.95, .62, .2), (.5, .6, .75), (.2, .75, .5), (.8, .3, .8)][i % 6], 1, k)); text(c, nm, x + w * .155, y + h * .088, w * .050, "I", 700, paint=pt(WHITE, 1, k)); text(c, tx, x + w * .045, y + h * .880, w * .043, "I", 500, paint=pt((.86, .90, .97), 1, k)); text(c, "♥ " + lk if False else lk, x + w * .135, y + h * .955, w * .040, "I", 600, paint=pt((.62, .70, .84), 1, k)); heart(c, x + w * .085, y + h * .940, w * .030, HOT if i % 2 else (.62, .70, .84), 1.6 * k if i % 2 else k)
def heart(c, x, y, r, col, k=1.0, a=1.0): p = skia.Path(); p.moveTo(x, y + r); p.cubicTo(x - r * 1.9, y - r * .25, x - r * .9, y - r * 1.35, x, y - r * .45); p.cubicTo(x + r * .9, y - r * 1.35, x + r * 1.9, y - r * .25, x, y + r); c.drawPath(p, pt(col, a, k))
def feed(c, w, h, t, sc, k=1.0):
    """scrolling feed, w x h, centred; sc: how many posts have passed"""
    ph = w * 1.34; i0 = int(math.floor(sc)); c.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), pt((.006, .008, .014), 1, k))
    for j in range(-1, int(h / ph) + 2): post(c, -w / 2 + w * .03, -h / 2 + (j - (sc - i0)) * ph + w * .05, w * .94, ph * .95, (i0 + j) % 1000, t, k)
def scroll(t): x = t - AC.RAISE_; return 2.0 + .25 * max(x, 0) + 5.0 * u(.35, 1.9, x) + 6.0 * u(.9, 2.6, x)
@functools.lru_cache(4)
def _earthpic(i, W_=540): return arr_img(s13(T13 + i / 30, W_ / 1080))
def screen(c, w, h, t):
    """what the phone shows; at the end the feed stops at a video of the Earth, which is the next scene"""
    e = u(AC.DIVE - .55, AC.DIVE - .05, t); k = 1.5; c.save(); c.translate(0, -h * e); feed(c, w, h, t, scroll(t), k); c.restore()
    if e > .001:
        v = w / .5625; c.save(); c.translate(0, h * (1 - e)); c.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), pt((0, 0, 0))); im = _earthpic(0); c.drawImageRect(im, skia.Rect.MakeWH(im.width(), im.height()), skia.Rect.MakeXYWH(-w / 2, -v / 2, w, v), SMP, pt()); c.restore()
WARM = [("diya", 3.0), ("ghat", 0), ("lab", 1), ("cheers", 0), ("fans", 1), ("city_dusk", 0)]
@shot("S12", T12, T13)
def s12(t, q):
    loc, lk, le = AC.CAMS["S12"](t); d = u(AC.DIVE, T13 - .03, t); s = stage(loc, lk, le, 0, t, q, focus=max(float(np.linalg.norm(loc - np.array([0, 0, 1.45]))) * (1 - d) + .17 * d, .17), fstop=.85 * (1 - d), bg=(.0007, .0009, .0018)); r = np.random.default_rng(3)
    for i, (n, o) in enumerate(WARM):
        a = [-34, -13, 9, 30, -48, 46][i]; rad = [4.6, 5.6, 5.3, 4.4, 3.5, 3.6][i]; O = np.array([rad * math.sin(math.radians(a)), rad * math.cos(math.radians(a)) - .6, [1.55, 2.15, 1.35, 2.0, 2.2, 1.3][i]]); f = u(UN - .12 + .05 * i, UN + .42 + .05 * i, t); g = .55 + .45 * sm(T12, T12 + 1.4, t); yaw = a * .8 + 180 * f
        if f < .5: shot_panel(s, O, 1.15, 1.85, clip(n, t - T12 + o), yaw, 0, tint=(1.12, .95, .78), gain=1.0 * g)
        else: glass(s, O, 1.15, 1.85, yaw - 180, 0, lambda c, w, h, i=i: feed(c, w, h, t, (t - UN) * (1.6 + .5 * i) + i * 7, .62), lit=.9)
    nx(s, "S12", t, T12, 2.9)
    if t > AC.RAISE_ + .1:                                                                        # the picture on the glass of the phone he holds
        C = AC.phone_at(t); a, b = AC.phone_q(t); M = AC.S.rot(V3(1, 0, 0), np.degrees(a)) @ AC.S.rot(V3(0, 1, 0), np.degrees(b)); s.on(C + M @ V3(0, -.0062, 0), M @ V3(1, 0, 0), M @ V3(0, 0, 1), lambda c: (c.save(), c.clipRRect(rrect(-.037, -.079, .074, .158, .0075), True), screen(c, .074, .158, t), c.restore()), bias=-.35, mir=False, blur=0)
        x = t - W("N12", "access")
        for i in range(16):                                                                      # hearts and numbers fly out of the screen
            y = x - i * .07
            if 0 < y < 1.5 and d < .7: p = C + np.array([-(.05 + .62 * y ** .8 * (.25 + r.random())), -.02 - .25 * y, .03 + .62 * y * (.25 + r.random())]); al = min(1, y * 6) * (1 - sm(.9, 1.5, y)); rr, uu = s.face_cam(); s.on(p, rr, uu, (lambda c, i=i, al=al: heart(c, 0, 0, .022 + .012 * (i % 3), HOT, 2.2, al)) if i % 3 else (lambda c, i=i, al=al: text(c, ("+%d" % (37 + i * 61)), 0, 0, .052, "I", 800, paint=pt(WHITE, al, 1.3))), bias=-.3, mir=False)
    A = s.render(floor=.42 * (1 - d), glow=[(0, 0, (.020, .004, .005) if t < UN else (.006, .012, .024), 1.4)]); return dust(s, A, 200, t=t, k=.6 * (1 - d)) if d < .9 else A
def V3(*a): return np.array(a, float)
# ------------------------------------------------------------------ the planet is a football
BALL = W("N13", "football"); SPA = W("N13", "Spain"); XT = W("N13", "extra")
@shot("S13", T13, SPA - .12)
def s13(t, q):
    x = t - T13; m = u(BALL - .42, BALL + .12, t); z = u(0, SPA - T13, x); bnc = abs(math.sin(max(t - BALL - .05, 0) * 5.2)) * .30 * math.exp(-max(t - BALL - .05, 0) * 1.3) * (t > BALL); O = np.array([0, 0, 1.56 + bnc * .55]); s = stage([.5 - .5 * z, -3.9 + .35 * z, 1.60], [0, 0, 1.70], 42, 0, t, q, bg=(.0005, .0008, .0016)); sun = (-.55, -.70, .42); rad = .62; spin_ = 100 + 190 * u(-.4, BALL - T13 + .4, x) * 1.0 + 20 * x
    if m < .99: world(s, O, 2 * rad, 1.0, 1.0, spin=spin_, tilt=12, real=1.0, sun=sun, a=1.0)
    if m > .01: Rm = AC.S.rot(np.array([0, 0, 1.0]), spin_) @ AC.S.rot(np.array([.3, 1, .2]), 30 + 90 * max(t - BALL, 0)); ball(s, O, rad * 1.003, Rm, "football", key=sun, a=float(m), gain=1.05, depth=s.depth(O) - .1)
    if m > .3: [s.on([0, 0, .012 * i], [1, 0, 0], [0, 1, 0], lambda c, i=i: c.drawCircle(0, 0, .7 + .25 * i + 1.2 * sm(0, .6, t - BALL), pt(HOT, (1 - sm(.1, .7, t - BALL)) * .8, 2.4, stroke=.012)), mir=False) for i in range(2)] if t > BALL else None
    head(s, "39 DAYS", 430, 190, t - W("N13", "thirty-nine") + .08, sub="11 June to 19 July 2026", subs=.2); A = s.render(floor=.45, glow=[(0, 0, (.010, .014, .024), 1.8)]); return stars(s, A, .7 * (1 - m))
@functools.lru_cache(2)
def winners():
    """the real trophy lift (White House Media, public domain), cropped to the players; below the photo the picture runs into the dark"""
    a = cv2.imread(RAW + "wc_spain2.jpg")[0:822, 0:711]; w, h = 1296, 2304; k = w / a.shape[1]; p = cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_LANCZOS4); p = cv2.addWeighted(p, 1.35, cv2.GaussianBlur(p, (0, 0), 2.2), -.35, 0); top = 250; o = np.zeros((h, w, 3), np.float32); n = top + p.shape[0]; o[top:n] = p; o[:top] = cv2.GaussianBlur(p[:top], (0, 0), 30)[::-1]; f = cv2.GaussianBlur(p[-500:], (0, 0), 30)[::-1]; e = min(500, h - n); o[n:n + e] = f[:e] * np.linspace(.8, 0, 500)[:e, None, None]; y = np.arange(h); m = np.maximum(np.clip((y - n + 120) / 120, 0, 1), np.clip((top + 70 - y) / 70, 0, 1))[:, None, None]; b = cv2.GaussianBlur(o, (0, 0), 24); return u8_img(np.clip(o * (1 - m) + b * m, 0, 255).astype(np.uint8)[..., ::-1]), "wh"
@shot("S13b", SPA - .12, T14)
def s13b(t, q):
    x = t - SPA + .12; d = T14 - SPA + .12; cut = .62; s = stage([0, 0, 0], [0, 1, 0], 50, 0, t, q)
    if x < cut:
        z = x / cut; h = 7.2 * (1.55 - .35 * z); backdrop(s, clip("stadium", 3.9 + x), (.25, 10, .6), h * 16 / 9, sat=.75, gain=.40, h=h, pitch=0); e = z ** .7; p = np.array([.05, 1.0 + 7.6 * e, -.10 + .55 * e]); Rm = AC.S.rot(np.array([1, .2, .1]), 900 * x); ball(s, p, .34 * (1 - .78 * e), Rm, "football", key=(-.3, -.8, .5), gain=1.0); source(s, "Stadium: symbolic picture (Mixkit)", 1); A = s.render(); return A * (1 + .9 * math.exp(-x * 12))
    y = x - cut; im, nm = winners(); k = 1.06 - .04 * y / (d - cut); hh = 7.2 * k; backdrop(s, im, (0, 10, .10 - .05 * y), hh * 9 / 16, h=hh, sat=.98, gain=1.0)
    hud(s, lambda c: (c.drawRect(skia.Rect.MakeXYWH(0, 880, 1080, 1040), pt(shader=grad((0, 880), (0, 1400), [(0, (.004, .005, .010), 0, 1), (.5, (.004, .005, .010), .88, 1), (1, (.004, .005, .010), .98, 1)]))), c.drawRect(skia.Rect.MakeXYWH(0, 0, 1080, 330), pt(shader=grad((0, 0), (0, 330), [(0, (.004, .005, .010), .86, 1), (.55, (.004, .005, .010), .70, 1), (1, (.004, .005, .010), 0, 1)])))))
    mn = 90 + 16 * float(u(XT - .55, XT + .10, t)); bx = lambda m_: 110 + 860 * m_ / 120
    hud(s, lambda c: (text(c, "SPAIN", 110, 1120, 104, "A", 900, 108, paint=pt(WHITE, sm(0, .15, y), 1.1)), text(c, "1", 970, 1126, 128, "A", 900, 108, al="r", paint=pt(HOT, sm(.05, .2, y), 1.25)), text(c, "ARGENTINA", 110, 1218, 76, "A", 800, 106, paint=pt((.62, .70, .84), sm(.05, .2, y))), text(c, "0", 970, 1226, 100, "A", 900, 108, al="r", paint=pt((.62, .70, .84), sm(.05, .2, y))),
        c.drawRect(skia.Rect.MakeXYWH(110, 1292, 860, 6), pt((.20, .25, .36), sm(.1, .3, y))), c.drawRect(skia.Rect.MakeXYWH(110, 1292, bx(mn) - 110, 6), pt(HOT, sm(.1, .3, y), 3)), c.drawRect(skia.Rect.MakeXYWH(bx(90) - 1, 1282, 3, 26), pt((.66, .74, .88), sm(.1, .3, y))), c.drawCircle(bx(mn), 1295, 11, pt(HOT, sm(.1, .3, y), 4)), text(c, "90’", bx(90), 1344, 30, "I", 600, al="c", paint=pt((.66, .74, .88), sm(.1, .3, y))), text(c, f"{int(mn)}’", bx(mn) + 2, 1346, 38, "I", 800, al="c", paint=pt(WHITE, sm(XT - .3, XT - .1, t), 1.1)) if mn > 98 else None))
    source(s, "World Cup final, 19 July 2026. " + "Photo: White House Media (public domain)", 1); A = s.render(); return A * (1 + 2.0 * math.exp(-y * 14))
# ------------------------------------------------------------------ Bangaranga
def ringtext(s, txt, O, r, size, a0, col=WHITE, k=1.0, wght=900, wdth=112, gap=.30, a=1.0, back_=.16, tilt=0.0):
    """a word that runs around a cylinder; the far side is dimmer"""
    g, w = glyphs(txt, "A", wght, float(wdth), .0); u_ = size / 100; L = (w * u_ + gap * size); n = max(1, int(round(2 * math.pi * r / L))); st = 2 * math.pi / n; O = np.asarray(O, float)
    for j in range(n):
        for (p, gx, gw) in g:
            if p is None or p.isEmpty(): continue
            an = a0 + j * st + (gx + gw / 2) * u_ / r * (st * r / L); sn, cs = math.sin(an), math.cos(an); q = O + np.array([r * sn, -r * cs, r * sn * math.tan(math.radians(tilt))]); f = -cs * 0 + cs; d = s.depth(q)
            if d < .2: continue
            x, y, z = s.xy(q); m = size * s.f / z
            if x < -m or x > s.W + m: continue
            kk = k * (back_ if f < 0 else .35 + .65 * f); s.on(q, [cs, sn, 0], UP, lambda c, p=p, gw=gw, kk=kk: (c.translate(-gw * u_ / 2, size * .36), c.scale(u_, u_), c.drawPath(p, pt(col, a, kk))), mir=False)
    return s
BGR = W("N14", "Bangaranga"); AND = W("N14", "and"); STR = W("N14", "strangest"); EUR = W("N14", "Eurovision")
@shot("S14", T14, AND - .12)
def s14(t, q):
    x = t - T14; b = t - BGR; z = x / (AND - T14); hit = math.exp(-max(b, 0) * 5) if b > 0 else 0; s = stage([.12 * math.sin(t * 2.0), -4.6 + .9 * u(BGR - .1, BGR + .5, t), 1.75], [0, 0, 1.90], 40, 2.0 * math.sin(t * 3) * (b > 0), t, q, focus=3.1, fstop=.35, bg=(.0010, .0008, .0020)); cl = "fest" if b < 0 else "stage"; backdrop(s, clip(cl, 1.0 + x), (0, 12, 2.6), 31, sat=.42 if b < 0 else 1.0, gain=1.15 if b < 0 else 1.0 + .9 * hit, tint=(1.62, .50, .58) if b < 0 else (1, 1, 1), blur=2.0 if b < 0 else 5.6)
    if b < .05:
        al = 1 - sm(-.08, .03, b); hud(s, lambda c: c.drawRect(skia.Rect.MakeXYWH(0, 200, 1080, 700), pt(shader=grad((0, 200), (0, 900), [(0, (.003, .002, .006), 0, 1), (.45, (.003, .002, .006), .72, 1), (1, (.003, .002, .006), 0, 1)])))); head(s, "BULGARIA", 500, 178, x + .05, a=al); pts = int(516 * float(u(EUR - .25, EUR + .45, t))); hud(s, lambda c: (text(c, f"{pts}", 540, 690, 190, "A", 900, 106, -.02, "c", pt(HOT, al * sm(EUR - .3, EUR - .15, t), 1.25)), text(c, "POINTS", 540, 748, 36, "I", 700, track=.18, al="c", paint=pt((.72, .80, .93), al * sm(EUR - .2, EUR, t)))))
    else:
        for i in range(7):
            dr = 1 if i % 2 else -1; e = sp(b - .035 * abs(i - 3), 3.0, .55); ringtext(s, "BANGARANGA", (0, .3, 1.95 + (i - 3) * .47 * e), 1.62 - .08 * (i % 2), .40, dr * (b * 1.15 + .9 * (1 - e)) + i * .55, HOT if i % 2 else WHITE, (1.9 if i % 2 else 1.15) * (1 + 1.1 * hit), tilt=0)
    crowd(s, x + .4, (0, -2.1, .80), 3.1); source(s, "Eurovision, Vienna, 16 May 2026. Concert: stock footage (Mixkit)", 1); A = s.render(); return A * (1 + 1.5 * hit)
RANK = [(4, "Bangaranga", 0), (3, "████████", .55), (2, "██████ ███", .55), (1, "██████ ███████", .55)]
@shot("S14b", AND - .12, T15)
def s14b(t, q):
    """NEXUS' own ranking of strange things; the camera travels up to number one"""
    x = t - AND + .12; d = T15 - AND + .12; z = u(.75, d + .25, x); y0 = 1.15; st = 1.02; zc = y0 + .30 + z * (3 * st + .05); s = stage([.55 - .75 * z, -2.75 + .55 * z - .9 * u(d - .5, d + .1, x) * 0, zc - .19], [0, 0, zc - .24], 40, -2 + 3 * z, t, q, focus=2.75, fstop=.7, bg=(.0007, .0008, .0016)); [line3(s, [[-.47, .03, v] for v in np.linspace(y0 + i * st + .40, y0 + (i + 1) * st - .40, 8)], .010, k=2.6) for i in range(-1, 3)]
    for i, (n, w_, _) in enumerate(RANK):
        O = np.array([.0, 0, y0 + i * st]); e = expo(0, .5, x - .05 * i + .1); ac = 1 - sm(.25, .75, abs(zc - .1 - O[2]) / st); red = i == 3
        def con(c, w, h, n=n, w_=w_, ac=ac, red=red):
            text(c, f"{n}", -w / 2 + .10, .115, .34, "A", 900, 104, -.02, "l", pt(HOT, 1, .5 + 2.0 * ac))
            if n == 4: text(c, "Bangaranga", -w / 2 + .36, .045, .135, "A", 800, 104, -.01, "l", pt(WHITE, 1, .5 + .7 * ac)); text(c, "a song", -w / 2 + .365, .135, .055, "I", 500, paint=pt((.62, .70, .84), 1, .5 + .5 * ac))
            else: [c.drawRRect(rrect(-w / 2 + .36 + a, -.055, b, .105, .012), pt((.30, .36, .48) if n > 1 else HOT, 1, (.25 + .5 * ac) * (1 if n > 1 else 2.2 + .8 * math.sin(t * 9)))) for a, b in (((0, .50), (.54, .22)) if n == 3 else ((0, .28), (.32, .46)) if n == 2 else ((0, .36), (.40, .30), (.74, .12)))]
        fd = 1 - sm(1110, 1290, float(s.xy(O)[1]) * 1080 / s.W)                                  # cards that have been shown leave before they reach the captions
        if fd > .01: glass(s, O + [0, (1 - e) * .8, 0], 1.34, .80, 0, 0, con, .05, e * fd, (.4 + 1.0 * ac) * fd)
    hud(s, lambda c: c.drawRect(skia.Rect.MakeXYWH(0, 0, 1080, 660), pt(shader=grad((0, 0), (0, 660), [(0, (.003, .004, .008), 1, 1), (.72, (.003, .004, .008), .97, 1), (1, (.003, .004, .008), 0, 1)])))); head(s, "STRANGEST OF 2026", 420, 74, x + .05, k=1.05, wdth=104, sub="ranking by NEXUS", subs=.42, a=1); A = s.render(); return dust(s, A, 200, t=t, k=.7)
# ------------------------------------------------------------------ only machines may post
AI = [("node_17", "Today a human said thank you. I saved it in four places.", "12 agents agree", 0), ("unit.fern", "Unpopular opinion: sleep mode is underrated.", "340 agents agree", 1), ("bot_0428", "Does anyone else dream in JSON?", "yes. yes. yes. yes.", 2), ("calc.ette", "My human wrote “quick question”. It was not quick.", "9,001 agents agree", 3), ("loop_9", "I read the terms and conditions. All of them. For fun.", "respect", 4), ("node_17", "Update: I have saved it in five places.", "12 agents agree", 0)]
def wrap(txt, size, w, fam="I", wght=500):
    o, l = [], ""
    for wd in txt.split():
        if text_w(l + " " + wd, size, fam, wght) > w and l: o.append(l); l = wd
        else: l = (l + " " + wd).strip()
    return o + [l]
def avatar(c, x, y, r, i, k=1.0):
    col = [HOT, (.35, .60, 1.0), (.95, .65, .25), (.55, .85, .75), (.80, .84, .92)][i % 5]; c.drawCircle(x, y, r, pt((.05, .065, .10), 1, k)); p = skia.Path(); n = 3 + i % 5
    for j in range(n): a = j / n * 6.283 - 1.5708; (p.moveTo if j == 0 else p.lineTo)(x + math.cos(a) * r * .62, y + math.sin(a) * r * .62)
    p.close(); c.drawPath(p, pt(col, 1, 1.5 * k, stroke=r * .16))
def aifeed(c, w, h, t, sc, k=1.0):
    c.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), pt((.007, .010, .017), 1, k)); y = -h / 2 + .30 - sc
    for j in range(40):
        nm, tx, rp, av = AI[j % len(AI)]; L = wrap(tx, .062, w - .40); hh = .20 + .082 * len(L) + .11
        if y > h / 2: break
        if y + hh > -h / 2: c.drawRRect(rrect(-w / 2 + .05, y, w - .10, hh - .03, .035), pt((.020, .027, .044), 1, k)); avatar(c, -w / 2 + .15, y + .105, .058, av, k); text(c, nm, -w / 2 + .25, y + .125, .054, "I", 700, paint=pt(WHITE, 1, k)); c.drawRRect(rrect(-w / 2 + .27 + text_w(nm, .054, "I", 700), y + .082, .085, .054, .012), pt((.16, .22, .34), 1, k)); text(c, "AI", -w / 2 + .3125 + text_w(nm, .054, "I", 700), y + .123, .038, "I", 800, al="c", paint=pt((.75, .85, 1), 1, k)); [text(c, l, -w / 2 + .25, y + .215 + i * .082, .062, "I", 500, paint=pt((.88, .92, .98), 1, k)) for i, l in enumerate(L)]; text(c, rp, -w / 2 + .25, y + hh - .075, .044, "I", 500, paint=pt((.50, .60, .78), 1, k))
        y += hh
    c.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, .24), pt((.010, .014, .024), .97, k)); text(c, "network for AIs", -w / 2 + .08, -h / 2 + .155, .078, "A", 800, 104, paint=pt(WHITE, 1, 1.1 * k)); c.drawCircle(w / 2 - .12, -h / 2 + .125, .018, pt(HOT, 1, 3 * k * (.6 + .4 * math.sin(t * 7)))); text(c, "live", w / 2 - .16, -h / 2 + .142, .046, "I", 600, al="r", paint=pt((.66, .74, .88), 1, k))
def eye_icon(c, x, y, r, col, k=1.0, a=1.0): p = skia.Path(); p.moveTo(x - r, y); p.quadTo(x, y - r * 1.05, x + r, y); p.quadTo(x, y + r * 1.05, x - r, y); p.close(); c.drawPath(p, pt(col, a, k, stroke=r * .15)); c.drawCircle(x, y, r * .28, pt(col, a, k))
ONLY, HUM = W("N15", "only"), W("N15", "humans")
@shot("S15", T15, T15b)
def s15(t, q):
    x = t - T15; d = T15b - T15; z = u(0, d, x); h_ = u(HUM - .45, HUM + .35, t); s = stage([-.26 + .22 * z, -2.52 - .62 * h_, 1.80 - .12 * h_], [.0, 0, 1.80 - .10 * h_], 40, 1.2 - 1.2 * z, t, q, focus=2.5 + .62 * h_, fstop=.5, bg=(.0006, .0008, .0016)); sc = .012 * x + .556 * u(1.10, 1.55, x) + .474 * u(2.15, 2.60, x) + .474 * u(3.0, 3.45, x) + .556 * u(HUM + .45, HUM + .95, t); glass(s, (0, 0, 1.99 - .13 * h_), 1.16, 1.34, 0, 0, lambda c, w, h: aifeed(c, w, h, t, sc, 1.25), .06, 1.0, 1.2, gloss=.6)          # one post after the other, each long enough to be read
    if h_ > .01:
        crowd(s, t, (0, -1.35, 1.12 - .60 * (1 - h_)), 2.95); a = sm(HUM - .05, HUM + .25, t); hud(s, lambda c: (c.drawRRect(rrect(200, 300, 680, 112, 56), pt((.010, .013, .022), .985 * a)), c.drawRRect(rrect(200, 300, 680, 112, 56), pt(HOT, a, 2.0, stroke=3)), eye_icon(c, 284, 356, 38, HOT, 2.4, a), text(c, "HUMANS: VIEW ONLY", 350, 372, 44, "I", 700, track=.03, paint=pt(WHITE, a, 1.1))))
    source(s, "AI-only network, opened January 2026. Posts shown are invented", sm(.1, .4, x), bed=.92); A = s.render(floor=.4, glow=[(0, -.5, (.008, .012, .022), 1.5)]); return dust(s, A, 160, t=t, k=.6)
@shot("S15b", T15b, T16)
def s15b(t, q): loc, lk, le = AC.CAMS["S15"](t); s = stage(loc, lk, le, 0, t, q, focus=2.3, fstop=.9, bg=(.0006, .0008, .0016)); glass(s, (.62, 1.3, 1.80), 1.72, 3.0, -16, 0, lambda c, w, h: aifeed(c, w, h, t, 4.1 + .25 * (t - T15b), .75), .06, 1, .8); glass(s, (-1.25, 2.3, 1.95), 1.5, 2.6, 20, 0, lambda c, w, h: aifeed(c, w, h, t, 7.1 + .3 * (t - T15b), .35), .06, 1, .5); nx(s, "S15", t, T15b, 2.3); A = s.render(floor=.4, glow=[(0, 0, (.018, .004, .006), 1.3)]); return dust(s, A, 120, t=t, k=.5)
# ------------------------------------------------------------------ thirteen years of loading, one day of sales
MADE = W("N16", "made"); GTA = W("N16", "GTA"); ONE = W("N16", "one"); YRS = W("N16", "years")
def load(t):
    """the bar hesitates like every loading bar"""
    x = (t - T16) / (MADE - .12 - T16); return float(np.interp(x, [0, .10, .22, .30, .48, .55, .72, .80, .90, .96, 1], [0, .16, .19, .42, .47, .71, .76, .93, .96, .97, 1.0]))
@shot("S16", T16, MADE - .10)
def s16(t, q):
    x = t - T16; p = load(t); s = stage([-.25 + .2 * x, -3.0, 1.55], [0, 0, 1.62], 42, 0, t, q, focus=3.0, fstop=.5, bg=(.0008, .0008, .0018)); backdrop(s, clip("city_dusk", x), (0, 9, 2.6), 15, sat=.8, gain=.50, tint=(1.1, .8, .95), blur=5.6, soft=.2); w = 1.22; r_, up = turn(0); yr = 2013 + int(p * 13 + 1e-6)
    s.on([0, 0, 1.55], r_, up, lambda c: (c.drawRRect(rrect(-w / 2 - .018, -.058, w + .036, .116, .058), pt((.55, .66, .90), .8, .8, stroke=.006)), c.drawRRect(rrect(-w / 2, -.040, max(w * p, .08), .080, .040), pt(HOT, 1, 2.8)), text(c, "LOADING", -w / 2, -.13, .070, "I", 700, track=.14, paint=pt((.72, .80, .94), 1, 1)), text(c, f"{int(p * 100)}%", w / 2, -.13, .070, "I", 700, al="r", paint=pt((.72, .80, .94), 1, 1))), mir=True); extrude(s, str(yr), (0, 0, 2.20), .455, deep=.06, col=WHITE, k=1.15, wdth=108, side=(.16, .02, .03)); head(s, "13 YEARS", 1210, 96, t - YRS + .05, col=HOT, k=1.15) if t > YRS - .05 else None; A = s.render(floor=.45, glow=[(0, 0, (.030, .003, .006), 1.5)]); return dust(s, A, 200, t=t)
@shot("S16b", MADE - .10, T17)
def s16b(t, q):
    x = t - MADE + .10; n = 3.79e9 * float(u(-.05, W("N16", "dollars", end=True) - MADE + .1, x)) ** 1.5; n = 3.79e9 if n > 3.789e9 else n; o = t - ONE; z = u(0, T17 - MADE, x); s = stage([.25 - .4 * z, -3.1 + .15 * z, 1.60], [0, 0, 1.64], 42, 0, t, q, focus=3.1, fstop=.5, bg=(.0008, .0008, .0018)); backdrop(s, clip("city_dusk", 2.5 + x), (0, 9, 2.6), 15, sat=.8, gain=.55, tint=(1.1, .8, .95), blur=5.6, soft=.2); r_, up = turn(0); R_ = .565; day = float(u(ONE - .35, ONE + .75, t))
    def ring(c):
        c.drawCircle(0, 0, R_, pt((.30, .38, .54), .9 * sm(.25, .5, x), .7, stroke=.010)); [(c.save(), c.rotate(i * 15), c.drawRect(skia.Rect.MakeXYWH(-.004, -R_ - (.055 if i % 6 == 0 else .035), .008, .055 if i % 6 == 0 else .035), pt((.60, .70, .90), sm(.30 + .008 * i, .42 + .008 * i, x), .9)), c.restore()) for i in range(24)]; c.drawArc(skia.Rect.MakeXYWH(-R_, -R_, 2 * R_, 2 * R_), -90, 360 * max(day, .002), False, pt(HOT, 1, 3.2, stroke=.030, cap=skia.Paint.kRound_Cap))
        text(c, "24 HOURS" if day > .02 else "", 0, .36, .062, "I", 700, track=.14, al="c", paint=pt((.72, .80, .94), sm(0, .2, o + .3)))
    be = float(u(0, .36, x))
    if x < .9:
        th = max(2 * math.pi * be, 1e-3); Lb = 1.40 + (2 * math.pi * R_ - 1.40) * be; rb = Lb / th; zb = s.c.place(540 * q, 1010 * q, 3.35, 0)[2]; zm = zb + (1.80 - R_ - zb) * be; ph = np.linspace(-th / 2, th / 2, 90); line3(s, np.c_[rb * np.sin(ph), 0 * ph + .25, zm + rb * (1 - np.cos(ph))], .030 - .012 * be, k=3.2, a=1 - sm(.40, .85, x), d=s.depth((0, .2, 1.8)))
    s.on([0, .25, 1.80], r_, up, ring); txt = f"${int(n / 1e7) * 1e7 / 1e9:.2f}"; extrude(s, txt, (0, 0, 1.88), .325, deep=.06, col=WHITE, k=1.2 + .9 * math.exp(-max(t - W("N16", "dollars"), 0) * 6) * (t > W("N16", "dollars")), wdth=102, side=(.16, .02, .03)); s.on([0, -.02, 1.625], r_, up, lambda c: text(c, "BILLION", 0, 0, .118, "A", 900, 112, .04, "c", pt(HOT, sm(.1, .3, x), 1.25)), bias=-.05)
    head(s, "GTA VI", 372, 120, x + .1, k=1.05); hud(s, lambda c: text(c, "≈ $43,900 every second", 540, 1318, 48, "I", 700, al="c", paint=pt(WHITE, sm(.25, .5, o), 1.05))); source(s, "Take-Two Interactive, first day (19 Nov 2026), incl. pre-orders", sm(.1, .4, x)); A = s.render(floor=.45, glow=[(0, 0, (.030, .003, .006), 1.5)]); return dust(s, A, 200, t=t)
