"""Shots of the India chapter: the globe, cricket, the rocket, the trade deal, the group chat."""
from gfx2 import *; import gfx2 as _G
from sh3 import panel
from sh4 import board, stadium_lights, photo, _raw
GO_, GR_ = PL.GL_O, PL.GL_R
def globe_mv(lon, tilt):
    """the globe of the set with the length `lon` in the middle"""
    def f(t): t = np.atleast_1d(t); return dict(globe=np.array([(K.rot((1, 0, 0), tilt, GO_) @ K.rot((0, 0, 1), -float(lon(x)), GO_))[0] for x in t]))
    return f
def front(s, p): """is this place on the side of the globe that the camera sees?""" ; n = nrm(np.asarray(p, float) - GO_); return float(n @ nrm(s.c.loc[0] - np.asarray(p, float)))
# ------------------------------------------------------------------ one in six
IND, ONE6, ALV = W("N17", "India"), W("N17", "One"), W("N17", "alive")
@functools.lru_cache(1)
def outline():
    """the outline of India from the United Nations' point of view is disputed in the north: here only a soft light lies over the country, without a border line"""
    return [(77.2, 28.6, 1.0), (72.8, 19.1, 1.0), (88.4, 22.6, .8), (80.3, 13.1, .8), (77.6, 12.97, .8), (78.5, 17.4, .8), (72.6, 23.0, .8), (73.9, 18.5, .6), (75.8, 26.9, .6), (80.9, 26.8, .6), (85.1, 25.6, .5), (79.1, 21.1, .5), (76.3, 9.9, .5), (91.7, 26.1, .4), (75.3, 31.6, .5), (83.3, 17.7, .4), (85.8, 20.3, .4), (77.4, 23.3, .5)]
def sixpeople(c, t, x0, y0, sz):
    """six people, one of them lit: the share is exact, the figures are signs"""
    for i in range(6):
        d = t - ONE6 + .12 - .05 * i; e = sp(d, 3.2, .55) if d > 0 else 0; hot = i == 2 and t > W("N17", "six") - .08; h = sz * e * (1.12 if hot else 1)
        if e > .01: person(c, x0 + sz * .62 * i, y0, h, HOT if hot else (.62, .70, .86), 1.3 if hot else .85, 1.0)
@shot2("S17", T0["S17"], T1["S17"], set="globe", mv=globe_mv(A2.india, 12), plates=3, acts=["S17"], room=dict(haze=.5))
def _(S, t, q):
    s = room(S, t, q, focus=3.3, fstop=.20, screens=dict(city=city(t, .35, .8))); s.see(); lon = float(A2.india(t)); x = t - IND
    if x > -.05:
        P_ = np.array([GO_ + PL.sph(a, b, GR_ * 1.006, spin=lon, tilt=12) for a, b, _k in outline()]); k = np.array([c for _, _, c in outline()]); light_at(s, P_, .020 + .016 * k, (1, .62, .28), (2.0 + 2.6 * k) * float(ss(0, .3, x))); g = GO_ + PL.sph(79, 22, GR_ * 1.01, spin=lon, tilt=12); nn = nrm(g - GO_); a_ = nrm(np.cross((0, 0, 1), nn)); b_ = np.cross(nn, a_)
        for j in range(2): v = (x * .8 - j * .4); 0 < v < 1 and s.on(g, a_, b_, lambda c, v=v: c.drawCircle(0, 0, .05 + .42 * v, pt(HOT, (1 - v) * .9, 2.6, stroke=.006)), mir=False)
    s.him(); y = ONE6; oi = ONE6 - IND - .05
    if x > -.08 and x < oi + .5: pic = sat(crop(lf("ghat", 1.5 + x, 1280)[262:566], 1180, 280, .5, .5, 1.0 + .05 * x), 1.1, 1.45); hud(s, lambda c: (bed(c, 120, 640, .55 * float(ss(-.08, .2, x) * (1 - ss(oi, oi + .3, x)))), footword(c, "INDIA", 540, 450, 290, x + .08, pic, out=oi), [c.drawRect(skia.Rect.MakeXYWH(85, 486 + 11 * j, 910 * float(expo(.10 + .05 * j, .62 + .05 * j, x) * (1 - ss(oi, oi + .25, x))), 8), pt(col_, 1, 1.3)) for j, col_ in enumerate((SAFFRON, WHITE, GREEN))]))
    hud(s, lambda c: (bed(c, 190, 720, .62 * float(ss(y - .1, y + .2, t))), sixpeople(c, t, 306, 408, 150), text(c, "1 IN 6 HUMANS", 540, 508, 92, "A", 900, 104, al="c", paint=pt(WHITE, float(ss(W("N17", "six") - .1, W("N17", "six") + .1, t)), 1.15)), chip(c, "lives here", 540, 582, 46, float(ss(W("N17", "six") + .1, W("N17", "six") + .38, t)))) if t > y - .15 else None); src(s, "Share of world population: United Nations estimate", t, y + .2); return motes(s, s.render(), 180, k=.45)
# ------------------------------------------------------------------ the ball
@L2.camera("S18")
def _(t):
    h = K.HIT; b = K.crick(min(t, K.CATCH)); w = V(-.95, -12.6, .72), V(.25, 2.0, 1.02); u_ = float(s5(h + .02, h + .75, t)); ch = b + V(1.5 * (1 - .4 * u_), -5.2 + 1.0 * u_, .25 - 1.1 * u_); ch[2] = max(ch[2], .6); loc = w[0] * (1 - u_) + ch * u_; lk = w[1] * (1 - u_) + (b + V(-.2, 2.5, .2)) * u_; j = .045 * math.exp(-max(t - h, 0) * 6) * (t > h); return loc + V(math.sin(t * 77) * j, 0, math.sin(t * 91) * j), lk, 30 - 3 * u_, -3 + 9 * u_
RIMW, RIMB = (.72, .86, 1.0), (.20, .42, 1.0)
def limb(c, p, q, r1, r2, col, k=1.0, up=(-.55, -.84)):
    """a rounded part of the body between two joints: lit from the floodlights, dark in the middle, a second cooler edge of light"""
    p, q = np.array(p, float), np.array(q, float); d = q - p; L_ = math.hypot(*d) + 1e-6; d /= L_; n = np.array([-d[1], d[0]]); n = n if n @ up > 0 else -n; r = max(r1, r2); a0 = math.atan2(d[1], d[0]); pa = skia.Path()
    for m, (o, rr, b) in enumerate(((q, r2, a0 - math.pi / 2), (p, r1, a0 + math.pi / 2))):
        for i in range(13): v = b + math.pi * i / 12; x, y = o[0] + rr * math.cos(v), o[1] + rr * math.sin(v); pa.lineTo(x, y) if (m or i) else pa.moveTo(x, y)
    pa.close(); e = (p + q) / 2; g = lambda f: tuple(min(x * f, 1.2) for x in col); c.drawPath(pa, pt(shader=grad(tuple(e + n * r), tuple(e - n * r), [(0, RIMW, 1, 2.1 * k), (.10, RIMW, 1, 1.15 * k), (.20, g(1.25), 1, k), (.52, g(.62), 1, k), (.84, g(.26), 1, k), (.95, tuple(.55 * x + .22 * y for x, y in zip(g(.4), RIMB)), 1, k), (1, RIMB, 1, .9 * k)])))
def elbow(a, b, l1, l2, s_=1):
    """the joint between two bones of known length"""
    a, b = np.array(a, float), np.array(b, float); d = b - a; L_ = min(max(math.hypot(*d), 1e-3), (l1 + l2) * .999); d /= math.hypot(*d) + 1e-9; x = (l1 * l1 - l2 * l2 + L_ * L_) / (2 * L_); return a + d * x + np.array([-d[1], d[0]]) * s_ * math.sqrt(max(l1 * l1 - x * x, 0))
JER, TRO, PAD_, GLO, WOOD = (.035, .13, .62), (.022, .070, .34), (.66, .70, .78), (.60, .64, .72), (.74, .50, .27)
def batsman(s, t, O):
    """a batsman drawn for this film (no real person, no team badge), lit by the floodlights; the bat comes through exactly at the moment of the hit"""
    def pose(tt):
        x = tt - K.HIT; w = float(ss(-.34, -.02, x)) ** 1.7; f = float(1 - (1 - np.clip(x / .46, 0, 1)) ** 2.4); a = 212 - 152 * w - 176 * f; H1, H2, H3 = np.array([-.17, -1.25]), np.array([.19, -1.00]), np.array([.17, -1.60]); hand = H1 * (1 - w) + H2 * w + (H3 - H2) * f + np.array([.22, .0]) * math.sin(math.pi * f) * .9 - np.array([0, -.10]) * math.sin(math.pi * w) * .6; m = .6 * w + .4 * f; return dict(a=math.radians(a), hand=hand, hip=np.array([-.02 + .05 * m, -.90 + .02 * w * (1 - f)]), chest=np.array([.05 + .07 * m, -1.28]), neck=np.array([.10 + .08 * m, -1.43]), kn1=np.array([.19 + .07 * m, -.49]), an1=np.array([.33 + .05 * m, -.09]), kn2=np.array([-.17 + .04 * m, -.48]), an2=np.array([-.34 + .06 * m, -.10 - .03 * f]), w=w, f=f)
    def bat(c, p, al=1.0):
        h, a = p["hand"], p["a"]; c.save(); c.translate(*map(float, h)); c.rotate(math.degrees(a)); c.drawRRect(rrect(-.13, -.017, .36, .034, .015), pt((.06, .06, .07), al, 1)); [c.drawRect(skia.Rect.MakeXYWH(-.11 + .035 * i, -.017, .010, .034), pt((.35, .05, .06), al, 1)) for i in range(7)]; b = skia.Path(); [b.lineTo(*z) if i else b.moveTo(*z) for i, z in enumerate(((.20, -.020), (.27, -.052), (.74, -.056), (.79, -.040), (.795, .030), (.75, .052), (.27, .050), (.20, .020)))]; b.close(); c.drawPath(b, pt(shader=grad((0, -.056), (0, .056), [(0, (1, .90, .74), al, 2.0), (.12, WOOD, al, 1.35), (.45, WOOD, al, .95), (.55, tuple(.55 * v for v in WOOD), al, .9), (1, tuple(.30 * v for v in WOOD), al, .8)]))); c.restore()
    def go(c):
        p = pose(t); sh1, sh2 = p["chest"] + [-.16, -.05], p["chest"] + [.17, -.03]; hb, hf = p["hand"] + .06 * np.array([math.cos(p["a"]), math.sin(p["a"])]), p["hand"] - .05 * np.array([math.cos(p["a"]), math.sin(p["a"])]); e1, e2 = elbow(sh1, hb, .30, .29, -1 if p["f"] < .5 else 1), elbow(sh2, hf, .29, .28, -1)
        c.drawOval(skia.Rect.MakeXYWH(-.52, -.035, 1.10, .07), pt((0, 0, 0), .55, blur=.03))
        for kn, an, dk in ((p["kn2"], p["an2"], .72), (p["kn1"], p["an1"], 1.0)):
            limb(c, p["hip"] + ([.07, .02] if dk == 1 else [-.07, .02]), kn, .118, .082, TRO, dk); limb(c, an + [.02, .045], an + [.155, .055], .046, .034, (.70, .72, .78), dk); up_ = (an - kn) / (math.hypot(*(an - kn)) + 1e-6); limb(c, kn - up_ * .10, an + up_ * .02, .104, .080, PAD_, dk); nn = np.array([-up_[1], up_[0]])
            for o in (-.045, 0, .045): a_, b_ = kn - up_ * .05 + nn * o, an - up_ * .03 + nn * o * .8; c.drawLine(*map(float, a_), *map(float, b_), pt((.20, .24, .34), .9 * dk, 1, stroke=.007))
            for z in (.28, .72): m_ = kn * (1 - z) + an * z; c.drawLine(*map(float, m_ - nn * .092), *map(float, m_ + nn * .092), pt((.10, .12, .20), .9, 1, stroke=.020))
        limb(c, sh2, e2, .066, .052, JER, .62); limb(c, e2, hf, .050, .040, (.34, .22, .16), .62)
        limb(c, p["hip"] + [0, .02], p["chest"] + [0, .02], .158, .188, JER); limb(c, p["chest"] + [-.10, -.045], p["chest"] + [.12, -.035], .125, .120, JER, 1.0, (-.3, -.95)); c.drawLine(*map(float, p["hip"] + [-.155, -.02]), *map(float, p["chest"] + [-.185, .03]), pt((1, .36, .04), .95, 1.3, stroke=.022))
        ne = p["neck"]; limb(c, ne + [0, .03], ne + [.01, -.05], .052, .050, (.30, .19, .14), .7); hd = ne + [.035, -.165]; limb(c, hd + [-.012, .01], hd + [.018, -.012], .122, .118, (.03, .09, .42)); c.drawArc(skia.Rect.MakeXYWH(float(hd[0]) - .02, float(hd[1]) - .03, .215, .075), 180, 170, False, pt((.05, .14, .55), 1, 1.3, stroke=.022)); [c.drawLine(float(hd[0]) + .085, float(hd[1]) + .012 + .028 * i, float(hd[0]) + .165 - .012 * i, float(hd[1]) + .016 + .028 * i, pt((.55, .62, .75), .9, 1.1, stroke=.007)) for i in range(4)]
        fast = math.exp(-((t - K.HIT + .01) / .10) ** 2); n = 9 if fast > .15 else 1                       # the quick part of the swing is smeared like on film
        if n > 1: [bat(c, pose(t + (i / (n - 1) - .5) * .030), 1 / (i + 1)) for i in range(n)]
        else: bat(c, p)
        limb(c, sh1, e1, .074, .058, JER); limb(c, e1, hb, .054, .044, (.38, .25, .18)); [limb(c, h_ + [-.012, -.012], h_ + [.014, .012], .055, .052, GLO) for h_ in (hf, hb)]
    arc = [pose(v) for v in np.linspace(max(t - .17, K.HIT - .34), min(t, K.HIT + .46), 22)]; P_ = np.array([V(*O) + V(*(a["hand"] + .74 * np.array([math.cos(a["a"]), math.sin(a["a"])])) * [1, -1], 0)[[0, 2, 1]] for a in arc]); amp = float(math.exp(-max(abs(t - K.HIT) - .05, 0) * 9)); s.on(O, V(1, 0, 0), V(0, 0, 1), go, mir=True); amp > .05 and line3(s, P_, .030, (1, .78, .52), 1.1 * amp, .30 * amp, halo=.7, core=False); return s
def _pl(P): p = skia.Path(); p.moveTo(*P[0]); [p.lineTo(*z) for z in P[1:]]; return p
MAR, T20_, WC = W("N18", "March"), W("N18", "T20"), W("N18", "home")
def score18(t, w=1100, h=520):
    def go(c):
        c.drawRect(skia.Rect.MakeWH(w, h), pt((.004, .007, .016))); [c.drawRect(skia.Rect.MakeXYWH(0, z, w, 8), pt(col, 1, 1.4)) for z, col in ((0, SAFFRON), (h - 8, GREEN))]; text(c, "FINAL, 8 MARCH 2026", 60, 88, 52, "I", 700, track=.06, paint=pt((.66, .78, 1), 1, 1.2)); text(c, "INDIA", 60, 230, 128, "A", 900, 104, paint=pt(WHITE, 1, 1.5)); text(c, "255/5", w - 60, 230, 128, "A", 900, 100, al="r", paint=pt(AMBER, 1, 1.6)); text(c, "NEW ZEALAND", 60, 360, 84, "A", 850, 98, paint=pt((.70, .80, 1), 1, 1.1)); text(c, "159", w - 60, 360, 96, "A", 900, 100, al="r", paint=pt((.70, .80, 1), 1, 1.2)); text(c, "India won by 96 runs", 60, 462, 58, "I", 700, paint=pt(WHITE, 1, 1.3))
    return board(w, h, go)
@shot2("S18", T0["S18"], T1["S18"], set="cricket", plates=[0, .2, .36, .46, .58, .7, .85, 1], room=dict(haze=.5, fog=.002))
def _(S, t, q):
    s = room(S, t, q, focus=9 if t < K.HIT + .1 else 6, fstop=.15, screens=dict(board=score18(t))); s.see(); stadium_lights(s, t, k=.9, fl=1.5); b = K.crick(t); x = t - K.HIT
    if t < K.HIT + .9: batsman(s, t, K.CREASE * [1, 1, 0] + V(-.42, -.10, 0))
    if s.depth(b) > .25: R_ = K.rot((1, .4, .1), -t * 1300)[0][:3, :3]; ball(s, b, .075 if x < 0 else .075, R_, "white", rim=(.5, .65, 1), gain=1.15)
    tr = [K.crick(v) for v in np.linspace(max(t - .42, K.HIT - .6), t, 26)]; line3(s, np.array(tr), .016, (1, .80, .60), 1.5, .65, halo=.6, core=False) if t > K.HIT - .5 else None
    if 0 < x < .5: O = K.CREASE; s.on(O, *s.face_cam(), lambda c: (c.drawCircle(0, 0, .12 + 2.2 * x, pt((1, .9, .75), (1 - x / .5) * .9, 3, stroke=.05 * (1 - x / .5) + .004)), c.drawCircle(0, 0, .9, pt(add=True, shader=rgrad((0, 0), .9, [(p_, (1, .88, .66), a_ * math.exp(-x * 13), 5) for p_, a_ in ((0, 1), (.06, .62), (.16, .24), (.34, .075), (.62, .016), (1, 0))])))), blur=0, mir=False)
    if x > .25:                                                                                      # ball tracking: height and distance, measured on the drawn flight
        d = float(np.hypot(*(b - K.CREASE)[:2])); tagline(s, b, f"{d:.0f} M", "drawn flight", x - .25, -150, 70, 64, al="r", r=3, zone=(620, 1250))
    big(s, "8 MARCH", 330, 112, t - MAR + .05, None, out=9, al="l", x=66); big(s, "2026", 432, 112, t - MAR - .07, None, out=9, al="l", x=66, col=HOT); hud(s, lambda c: text(c, "T20 World Cup final, Ahmedabad", 68, 498, 40, "I", 700, paint=pt(WHITE, float(ss(MAR + .25, MAR + .55, t)), 1.1))); src(s, "Reconstruction, not match footage", t, T0["S18"] + .3); A = s.render(); A = A * (1 + .9 * math.exp(-max(x, 0) * 10) * (x > 0)); return motes(s, A, 100, k=.3)
@shot2("S18b", T0["S18b"], T1["S18b"], set="cricket", plates=3, acts=["S18b"], room=dict(haze=.45, fog=.002))
def _(S, t, q):
    s = room(S, t, q, focus=2.3, fstop=.30, screens=dict(board=score18(t))); s.see(); stadium_lights(s, t, k=.9); s.him(); b = K.crick(t); x = t - K.CATCH
    if x < 0: ball(s, b, .036, np.eye(3), "white", rim=(.5, .65, 1)); tr = [K.crick(v) for v in np.linspace(max(t - .2, K.HIT), t, 20)]; line3(s, np.array(tr), .010, (1, .85, .7), 1.5, .6, halo=.6, core=False)
    elif x < .4: s.on(K.HANDS, *s.face_cam(), lambda c: c.drawCircle(0, 0, .05 + .9 * x, pt((1, .9, .8), (1 - x / .4) * .8, 2.5, stroke=.010)), blur=0, mir=False)
    big(s, "NO HOST HAD DONE IT", 440, 84, t - W("N18", "host") + .05, "first team ever to win it at home", bed=.72, subs=42, subc=WHITE); return motes(s, s.render(), 120, k=.3)
THR = W("N18", "three")
@shot2("S18c", T0["S18c"], T1["S18c"], set="cricket", plates=3, acts=["S18c"], room=dict(haze=.45, fog=.002))
def _(S, t, q):
    s = room(S, t, q, focus=2.1, fstop=.32, screens=dict(board=score18(t))); s.see(); stadium_lights(s, t, k=1.0, fl=1.5); s.him(); a = T0["S18c"]
    def go(c):
        bed(c, 200, 740, .70 * float(ss(a + .1, a + .4, t)))
        for i, y in enumerate((2007, 2024, 2026)): d = t - (a + .25 + .32 * i if i < 2 else THR - .05); e = sp(d, 3.0, .5) if d > 0 else 0; X = 200 + 340 * i; e > .01 and (c.save(), c.translate(X, 400), c.scale(e, e), star(c, 0, -40, 62, (1, .72, .28), 1.6 if i == 2 else 1.1), (chip if i == 2 else text)(c, str(y), 0, 92, 78, *((1.0,) if i == 2 else ("A", 900, 104)), **({} if i == 2 else dict(al="c", paint=pt(WHITE, 1, 1.25)))), c.restore())
        text(c, "THREE TITLES, A RECORD", 540, 590, 54, "A", 850, 106, track=.02, al="c", paint=pt(WHITE, float(ss(THR - .1, THR + .15, t)), 1.1))
    hud(s, go); t > THR - .1 and confetti2(s, t - THR + 2, 320, 8, ((-4, 4), (56, 66), (0, 6)), size=(.022, .04), cols=[SAFFRON, WHITE, GREEN], burst=(V(0, 61, 1), 6.0, 2.0), near=.35); return motes(s, s.render(), 120, k=.3)
# ------------------------------------------------------------------ the rocket
JUL, HYD, ORB, VER = W("N19", "July"), W("N19", "Hyderabad"), W("N19", "orbit"), W("N19", "very")
@shot2("S19", T0["S19"], T1["S19"], set="launch", mv=K.rocket, plates=[0, .3, .6, .8, 1], acts=["S19"], room=dict(haze=.6))
def _(S, t, q):
    x = t - K.IGN; f = float(ss(-.02, .10, x)) * (1 + .18 * math.sin(t * 47) * math.sin(t * 31)); s = room(S, t, q, focus=3.2, fstop=.18, gains=dict(fx=2.6 * f + .02), lampk=dict(fire=f)); s.see(); s.him(); O = K.RK + K.rocket(t)["rocket"][0][:3, 3]; rr, up = s.face_cam()
    if x > 0:
        for i in range(7): L_ = (.35 + 1.5 * min(x * 1.5, 1)) * (1 - .10 * i); w = .16 - .017 * i; s.on(O + V(0, 0, -.10), rr, V(0, 0, 1), lambda c, L_=L_, w=w, i=i: c.drawPath(_flame(w, L_, t * 31 + i), pt(add=True, shader=grad((0, 0), (0, L_), [(0, (1, .92, .75), .5, 5), (.25, (1, .62, .22), .42, 4), (1, (1, .18, .03), 0, 1)]))), mir=False)
    A = s.render(); A = smoke(s, A, t, x) if x > 0 else A; 0 < x < 1.6 and None
    if x > 0: A = bust(s, A, K.RK * [1, 1, 0] + V(0, -.1, .42), min(x, 1.1), n=150, sp=3.4, life=1.1, col=(1, .62, .26), k=6)
    Z = Stage(s.c.loc[0], V(0, 1, 0), 25, 0, s.W, s.H, t); big(Z, "18 JULY", 340, 116, t - JUL + .05, None, out=9, al="l", x=66); big(Z, "2026", 446, 116, t - JUL - .07, None, out=9, al="l", x=66, col=HOT); hud(Z, lambda c: [text(c, w_, 68, 512 + 50 * i, 40, "I", 700, paint=pt(WHITE, float(ss(JUL + .25 + .12 * i, JUL + .55 + .12 * i, t)), 1.1)) for i, w_ in enumerate(("Skyroot, a startup", "from Hyderabad"))]); src(Z, "Own model of Vikram-1, simplified", t, T0["S19"] + .3); Z.layer(1e6, arr_img(A), 0, 0, A.shape[1], A.shape[0]); return motes(s, Z.render(), 160, k=.5)
def _flame(w, L_, ph): p = skia.Path(); n = 14; P = [(w * (1 - i / n) ** .7 * (1 + .18 * math.sin(ph + i * 1.3)), L_ * i / n) for i in range(n + 1)]; p.moveTo(-P[0][0], 0); [p.lineTo(a, b) for a, b in P]; [p.lineTo(-a, b) for a, b in reversed(P)]; p.close(); return p
def smoke(s, A, t, x, n=90):
    """clouds roll out from the pad over the floor, lit by the flame"""
    r = np.random.default_rng(6); a = r.uniform(0, 2 * np.pi, n); v = r.uniform(.5, 1.5, n); b = r.random(n) * min(x, 1.2) * .9; d = np.maximum(x - b, 0); R_ = .25 + 1.55 * v * (1 - np.exp(-d * 1.6)); P = np.stack([K.RK[0] + R_ * np.cos(a), K.RK[1] + R_ * np.sin(a) * .8, .10 + .30 * d * r.random(n) + .05], 1); sz = .10 + .42 * (1 - np.exp(-d * 2.2)) * (.6 + .6 * r.random(n)); q_, z = s.c.project(P, 0); M = np.zeros((s.H // 4 + 1, s.W // 4 + 1, 4), np.float32); o = np.argsort(-z)
    L = np.zeros(M.shape[:2], np.float32); T_ = np.ones(M.shape[:2], np.float32); Zq = cv2.resize(s.Z.astype(np.float32), (M.shape[1], M.shape[0]), interpolation=cv2.INTER_NEAREST); C = np.zeros((*L.shape, 3), np.float32)
    for i in o:
        if d[i] <= 0 or z[i] < .5: continue
        R2 = sz[i] * s.f / z[i] / 4; X, Y = q_[i] / 4; x0, x1, y0, y1 = int(max(X - R2, 0)), int(min(X + R2 + 1, L.shape[1])), int(max(Y - R2, 0)), int(min(Y + R2 + 1, L.shape[0]))
        if x1 <= x0 or y1 <= y0: continue
        yy, xx = np.mgrid[y0:y1, x0:x1]; g = np.clip(1 - ((xx - X) ** 2 + (yy - Y) ** 2) / (R2 * R2 + 1e-6), 0, 1) ** 1.5; n2 = .7 + .3 * np.sin(xx * .31 + i * 3) * np.sin(yy * .27 + i * 1.7); al = g * n2 * .34 * min(d[i] * 4, 1) * np.clip((Zq[y0:y1, x0:x1] - z[i]) / .35 + .6, 0, 1); near = math.exp(-R_[i] * 1.5); col = np.float32([.34, .36, .44]) * .16 + np.float32([1.5, .72, .26]) * near * 1.1 * math.exp(-max(x - .9, 0) * .6); up_ = np.clip((Y - yy) / (R2 + 1e-6) * .5 + .6, .2, 1)[..., None]; C[y0:y1, x0:x1] = C[y0:y1, x0:x1] * (1 - al[..., None]) + col * al[..., None] * up_; T_[y0:y1, x0:x1] *= 1 - al
    C = cv2.resize(cv2.GaussianBlur(C, (0, 0), 1.6), (A.shape[1], A.shape[0]), interpolation=cv2.INTER_CUBIC); T_ = cv2.resize(cv2.GaussianBlur(T_, (0, 0), 1.6), (A.shape[1], A.shape[0]), interpolation=cv2.INTER_CUBIC)[..., None]; him = s.actmask() if hasattr(s, "actmask") else None; o_ = A * T_ + np.maximum(C, 0); return o_ if him is None else o_ * (1 - him) + A * him
@functools.lru_cache(1)
def _bob(): return cv2.imread(f"{R}/v2/assets/maps/bengal_20260718.jpg")[..., ::-1].copy(), cv2.imread(f"{R}/v2/assets/maps/bengal_hi.jpg")[..., ::-1].copy()
LUT_ = (look.lin(np.arange(256, dtype=np.float32) / 255)).astype(np.float32)
def lowearth(lo, la, az, h=450.0):
    """the Earth seen from `h` kilometres above (lo, la), looking along the compass direction az: every ray is followed to the ground, where NASA's satellite picture of the launch day lies; the air glows at the edge"""
    def f(D, s):
        lo_, la_, a = map(math.radians, (lo, la, az)); U = V(math.cos(la_) * math.cos(lo_), math.cos(la_) * math.sin(lo_), math.sin(la_)); E_ = V(-math.sin(lo_), math.cos(lo_), 0); N_ = np.cross(U, E_); F = N_ * math.cos(a) + E_ * math.sin(a); R_ = np.cross(F, U); D = D.astype(np.float64); d = D[:, :1] * R_ + D[:, 1:2] * F + D[:, 2:3] * U; P = U * (1 + h / 6371.0); b = d @ P; c_ = P @ P - 1; q_ = b * b - c_; hit = (b < 0) & (q_ > 0); o = np.zeros((len(D), 3), np.float32)
        X = P + (-b[hit] - np.sqrt(q_[hit]))[:, None] * d[hit]; lat, lon = np.degrees(np.arcsin(np.clip(X[:, 2], -1, 1))), np.degrees(np.arctan2(X[:, 1], X[:, 0])); A, H_ = _bob()
        c1 = _sample(A, lon, lat, BOB); inn = (lon > BOBH[0] + .3) & (lon < BOBH[1] - .3) & (lat < BOBH[2] - .3) & (lat > BOBH[3] + .3)
        if inn.any(): lo2, la2 = lon[inn], lat[inn]; c2 = _sample(H_, lo2, la2, BOBH); w = np.clip(np.minimum.reduce([lo2 - BOBH[0], BOBH[1] - lo2, BOBH[2] - la2, la2 - BOBH[3]]) - .3, 0, 1)[:, None]; c1[inn] = c1[inn] * (1 - w) + c2 * w
        mu = np.clip(-(d[hit] * X).sum(1), .015, 1); tau = .055 / mu; T = np.exp(-tau[:, None] * np.float32([.55, 1.0, 2.1])); o[hit] = (np.maximum(c1 - .010, 0) ** 1.14 * .80 * T + np.float32([.30, .52, .98]) * .82 * (1 - T)).astype(np.float32)
        m = (~hit) & (b < 0); hh = (np.sqrt(np.maximum(P @ P - b[m] ** 2, 0)) - 1) * 6371; o[m] = (np.exp(-np.maximum(hh, 0) / 7.5)[:, None] * np.float32([.42, .66, 1.05]) * 1.25 + np.exp(-np.maximum(hh, 0) / 24)[:, None] * np.float32([.07, .24, .85]) * .60).astype(np.float32); return o
    return f
BOB, BOBH = (58.5, 112.5, 36.0, -9.0), (74.25, 99.0, 22.5, 4.5)
def _sample(M, lon, lat, B_):
    """colours of a map at many places (in slices, because the picture tools only take 32,000 lines at once)"""
    h, w = M.shape[:2]; x = ((lon - B_[0]) / (B_[1] - B_[0]) * w - .5).astype(np.float32); y = ((B_[2] - lat) / (B_[2] - B_[3]) * h - .5).astype(np.float32); n = len(x); k = 30000; p = -n % k; x, y = np.pad(x, (0, p), "edge").reshape(-1, k), np.pad(y, (0, p), "edge").reshape(-1, k); return LUT_[cv2.remap(M, x, y, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).reshape(-1, 3)[:n]]
def sat_mv(t):
    """the satellite drifts away from the stage and opens its wings"""
    t = np.atleast_1d(t); C = V(1.14, 0, 0); o = {k: [] for k in ("sat", "w0", "w1")}
    for x in t:
        d = float(np.clip((x - T0["S19b"] - .15) / 2.2, 0, 2)); M = np.eye(4); M[:3, 3] = V(.62 * d ** 1.15, 0, .07 * d); S_ = M @ K.rot((1, .15, 0), 16 * d, C)[0] if True else M; f = float(sp(x - T0["S19b"] - .35, 1.1, .75)) if x > T0["S19b"] + .35 else 0.0; o["sat"].append(S_)
        for i, sg in enumerate((-1, 1)): o[f"w{i}"].append(S_ @ K.rot((1, 0, 0), sg * 88 * (1 - min(f, 1.08)), C + V(0, sg * .30, 0))[0])
    return {k: np.array(v) for k, v in o.items()}
@L2.camera("S19b")
def _(t): u_ = (t - T0["S19b"]) / (T1["S19b"] - T0["S19b"]); return V(-1.75 + 1.35 * u_, -5.0 + .55 * u_, .62 + .16 * u_), V(.62 + .10 * u_, 0, -.62 + .06 * u_), 25.5, 7 - 6 * u_
@shot2("S19b", T0["S19b"], T1["S19b"], set="orbit", mv=sat_mv, plates=[0, .2, .4, .65, 1], room=dict(haze=0, sig=0, fog=0, shine=0, mirror=False))
def _(S, t, q):
    x = t - T0["S19b"]; s = room(S, t, q, focus=5.0, fstop=.05, sky=lowearth(86.9 - .30 * x, 5.2 + .75 * x, -8)); s.see(); n = int(round(450 * float(expo(ORB - .25, ORB + .55, t))))
    hud(s, lambda c: (odo(c, 380, 440, 200, n, 3, a=float(ss(ORB - .25, ORB - .05, t)), k=1.15, col=WHITE), text(c, "KM UP", 620, 440, 78, "A", 900, 104, paint=pt(HOT, float(ss(ORB - .25, ORB - .05, t)), 1.25)), text(c, "orbit on the very first try", 540, 520, 44, "I", 700, al="c", paint=pt(WHITE, float(ss(VER - .1, VER + .15, t)))))); src(s, "Vehicle: illustration. Earth: NASA satellite picture of that day", t, T0["S19b"] + .2); return s.render() * (1 + 2.0 * math.exp(-x * 11))
# ------------------------------------------------------------------ India and Europe
DEC, SGN, BILL, NIN, BEG = W("N20a", "December"), W("N20a", "signed"), W("N20a", "billion"), W("N20a", "nineteen"), W("N20a", "began")
CAP = [(77.2, 28.6, "NEW DELHI"), (4.35, 50.85, "BRUSSELS")]
SEA_ = [(72.8, 18.9), (66, 16.8), (58, 14.2), (51.5, 12.6), (45, 12.0), (43.3, 12.7), (41.5, 15.5), (38.3, 20.5), (35.2, 25.5), (33.0, 28.8), (32.5, 31.3), (29, 32.8), (23.5, 34.2), (17, 35.6), (11.3, 37.4), (5.5, 38.0), (-1, 36.3), (-5.6, 35.95), (-9.4, 36.9), (-9.9, 40), (-9.8, 43.6), (-6, 46.5), (-5.6, 48.7), (-2.5, 49.7), (1.3, 50.9), (3.2, 51.6)]
@functools.lru_cache(1)
def seaway(n=260): P = np.array(SEA_, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; return flow(np.linspace(0, d[-1], n), [(a, tuple(p)) for a, p in zip(d, P)])
def on_globe(s, P, k=1.006): return np.array([A2.geo_at(a, b, k) for a, b in P])
@functools.lru_cache(1)
def crowd20():
    """one point for every five million people in India (1.48 billion) and in the European Union (0.45 billion), scattered around the big towns; the number of points is exact"""
    r = np.random.default_rng(5); IN = np.array([(a, b) for a, b, _ in outline()]); w = np.array([c for _, _, c in outline()]); w /= w.sum(); EU = np.array([(2.35, 48.85), (13.4, 52.5), (9.99, 53.55), (11.58, 48.13), (6.96, 50.94), (-3.7, 40.4), (2.17, 41.39), (12.5, 41.9), (9.19, 45.46), (14.27, 40.85), (21.0, 52.2), (19.94, 50.06), (26.1, 44.43), (19.04, 47.5), (16.37, 48.2), (14.42, 50.09), (18.07, 59.33), (12.57, 55.68), (24.94, 60.17), (23.73, 37.98), (23.32, 42.7), (-9.14, 38.72), (-6.26, 53.35), (4.9, 52.37), (4.35, 50.85), (24.1, 56.95)]); i = r.choice(len(IN), 296, p=w); j = r.integers(0, len(EU), 90); return np.vstack([IN[i] + r.normal(size=(296, 2)) * [1.25, 1.25], EU[j] + r.normal(size=(90, 2)) * [1.0, .7]]), r.random(386)
@shot2("S20", T0["S20"], T1["S20"], set="globe", mv=globe_mv(lambda x: 54, 25), plates=3, acts=["S20"], room=dict(haze=.45))
def _(S, t, q):
    s = room(S, t, q, focus=2.9, fstop=.16, screens=dict(city=city(t, .2, .7))); s.see(); a = W("N20a", "India"); v = float(s5(SGN - .05, SGN + .62, t)); L = seaway(); P = on_globe(s, L); n = max(int(v * 259), 1); pr = float(ss(BILL - .55, BILL + .15, t))
    C, r = crowd20(); CP = on_globe(s, C, 1.008); light_at(s, CP, .0085 + .006 * r, (1, .70, .36), (2.2 + 2.0 * r) * np.clip(pr * 2.2 - r, 0, 1))
    if v > .01: line3(s, P[:n + 1], .0075, HOT, 3.2, d=None); light_at(s, P[n][None], .030, (1, .6, .5), 9 * (1 - float(ss(SGN + .6, SGN + 1.0, t)) * .6))
    for i in range(12):                                                                              # ships in both directions as soon as the deal is signed
        f = (i / 12 + (1 if i % 2 else -1) * .055 * (t - SGN)) % 1
        if t > SGN + .6: g = on_globe(s, [L[int(f * 259)]], 1.010); light_at(s, g, .010, (.95, .97, 1), 5.5 * float(ss(SGN + .6, SGN + 1.0, t)))
    s.him()
    for (lo, la, nm), t0, dx, dy in zip(CAP, (a - .05, SGN + .45), (70, -330), (-165, -170)): tagline(s, A2.geo_at(lo, la, 1.01), nm, None, t - t0, dx, dy, 44, out=NIN - t0 - .1, zone=(604, 1330))
    big(s, "16 DECEMBER 2026", 420, 96, t - DEC + .05, "India and the EU sign their trade deal", out=BILL - DEC - .25, bed=.62, subs=42, subc=WHITE)
    if t > BILL - .25:
        m = 1.93 * float(expo(BILL - .25, BILL + .40, t)); k_ = float(ss(BILL - .25, BILL - .05, t)); hud(s, lambda c: (bed(c, 215, 640, .62 * k_), text(c, "2 BILLION PEOPLE", 540, 420, 96, "A", 900, 102, al="c", paint=pt(WHITE, k_, 1.15)), text(c, "one point is five million people", 540, 492, 44, "I", 700, al="c", paint=pt((1, .80, .52), k_, 1.25))))
    src(s, "Sea route and lights schematic. The EU Parliament still has to agree", t, SGN + .3); return motes(s, s.render(), 160, k=.4)
@L2.camera("S20b")
def _(t): a, b = T0["S20b"], T1["S20b"]; u_ = (t - a) / (b - a); return V(.95 - .70 * u_, -3.15 + .25 * u_, 1.56 + .08 * u_), V(.03, -.95, 1.66), 31, 3 - 3 * u_
@shot2("S20b", T0["S20b"], T1["S20b"], set="globe", mv=globe_mv(lambda x: 54, 25), plates=2, room=dict(haze=.45))
def _(S, t, q):
    """nineteen years of talks as pages that flip over, faster and faster"""
    x = t - NIN + .12; n = 19; w, h = .80, .95; O = V(0, -.95, 1.60); r_, up = turn(0); D = max(BEG - NIN - .16, .5); s = room(S, t, q, focus=2.15, fstop=.55, screens=dict(city=city(t, .2, .7)), gains=dict(key=.7)); s.see(); s.on(O + V(0, .02, 0), r_, up, lambda c: ypage(c, w, h, 2026, .78, True), blur=0)
    for i in range(n - 1, -1, -1):
        y = x - D * (i / n) ** .86; f = float(np.clip(y / .17, 0, 1)); a = math.radians(176 * f ** 1.2); top = O + up * h / 2
        if f >= 1: continue
        U = up * math.cos(a) + V(0, -1, 0) * -math.sin(a) * 1.0; C_ = top - U * h / 2 + V(0, -.0016 * (n - i), 0); s.on(C_, r_, U, (lambda c, i=i, a=a: ypage(c, w, h, 2007 + i, .78 - .35 * math.sin(a), yr=i)) if a < math.pi / 2 else (lambda c: c.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), pt((.40, .41, .44), 1, .5))), bias=-.001 * (n - i) - .04 * (f > 0), blur=1.6 * math.sin(a) * q * (0 < f < 1), mir=False)
    big(s, "19 YEARS", 440, 150, x - D - .02, "from the first talks to the signature", bed=.66, subs=42, subc=WHITE); return motes(s, s.render(), 140, k=.4)
GOA, GRPW, PLN = W("N20b", "Goa"), W("N20b", "group"), W("N20b", "planning")
CHAT2 = [(GRPW - .55, "sys", "Group created in 2011"), (GRPW - .22, "Rohan", "Goa this year. Final."), (GRPW + .08, "Aisha", "100% in"), (PLN - .22, "Dev", "dates??"), (PLN + .16, "Priya", "next month, pakka"), (GOA - .42, "sys", "15 years later"), (GOA - .12, "Rohan", "so… Goa?"), (GOA + .42, "sys", "Seen by everyone")]
@shot2("S20c", T0["S20c"], T1["S20c"], set="globe", mv=globe_mv(lambda x: 54, 25), plates=3, acts=["S20c"], room=dict(haze=.45))
def _(S, t, q):
    s = room(S, t, q, focus=2.0, fstop=.45, screens=dict(city=city(t, .2, .7))); s.see(); s.him(); e = sp(t - CHAT2[0][0] + .32, 2.0, .62) if t > CHAT2[0][0] - .32 else 0; w, h, B_ = .98, 1.52, .545
    if e: panel(s, V(-.272 + .014 * float(s5(T0["S20c"], T1["S20c"], t)) - .8 * (1 - e), -1.27, 1.665 + .006 * math.sin(t * 2.1)), B_, B_ * h / w, 10 - 46 * (1 - e), lambda c: (c.scale(B_ / w, B_ / w), goa_chat(c, w, h, t, 1.1)), edge=(.35, .9, .6), r=.035)
    return motes(s, s.render(), 140, k=.4)
def goa_chat(c, w, h, t, k):
    """the group chat, .98 wide, large type; new messages push the old ones up under the head line"""
    cols = dict(Aisha=(.45, .80, 1.0), Dev=(.55, .95, .60), Priya=(1.0, .75, .30)); HH = lambda who: .104 if who == "sys" else .150 if who == "Rohan" else .196; M = [(a, who, tx, HH(who)) for a, who, tx in CHAT2 if t >= a]; top = -h / 2 + .225; ends = top + sum(hh * min(1.0, float(s5(0, .22, t - a))) for a, _, _, hh in M); y = top - max(0, ends - (h / 2 - .030))
    c.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), pt((.008, .012, .020), .96, k))
    for a, who, tx, hh in M:
        e = sp(t - a, 4.0, .6); e1 = min(e, 1)
        if who == "sys": ww = text_w(tx, .048, "I", 650) + .08; c.drawRRect(rrect(-ww / 2, y + .010, ww, .076, .038), pt((.055, .072, .115), e1, k)); text(c, tx, 0, y + .065, .048, "I", 650, al="c", paint=pt((.80, .87, 1), e1, 1.1 * k)); y += hh; continue
        me = who == "Rohan"; ww = max(text_w(tx, .068, "I", 600), text_w(who, .044, "I", 750) if not me else 0) + .085; b = hh - .026; x0 = w / 2 - .045 - ww if me else -w / 2 + .045; ax = x0 + (ww if me else 0); c.save(); c.translate(ax, y + b); c.scale(.6 + .4 * e, .6 + .4 * e); c.translate(-ax, -(y + b)); c.drawRRect(rrect(x0, y, ww, b, .034), pt((.42, .020, .030) if me else (.046, .062, .100), e1, k))
        if not me: text(c, who, x0 + .040, y + .054, .044, "I", 750, paint=pt(cols[who], e1, 1.15 * k))
        text(c, tx, x0 + .040, y + b - .038, .068, "I", 600, paint=pt(WHITE, e1, 1.1 * k)); c.restore(); y += hh
    c.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, .188), pt((.020, .030, .050), 1, k)); c.drawCircle(-w / 2 + .100, -h / 2 + .094, .060, pt(SAFFRON, 1, .9 * k)); text(c, "G", -w / 2 + .100, -h / 2 + .122, .080, "A", 900, al="c", paint=pt((.05, .02, 0), 1)); text(c, "GOA TRIP", -w / 2 + .190, -h / 2 + .088, .070, "A", 850, 104, paint=pt(WHITE, 1, 1.1 * k)); text(c, "11 members, 0 trips", -w / 2 + .190, -h / 2 + .148, .047, "I", 600, paint=pt((.68, .78, .95), 1, 1.05 * k))
def ypage(c, w, h, y, k=1.0, last=False, yr=None):
    """one leaf of the calendar of the talks"""
    c.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), pt(shader=grad((0, -h / 2), (0, h / 2), [(0, (.74, .75, .78), 1, k), (1, (.50, .52, .57), 1, k)]))); c.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h * .19), pt(RED, 1, 1.15 * k)); text(c, "TALKS BEGIN" if y == 2007 else "SIGNED" if last else f"TALKS, YEAR {yr}", 0, -h * .375, h * .083, "A", 850, 104, .02, "c", pt(WHITE, 1, 1.15 * k)); text(c, str(y), 0, h * .14, h * .33, "A", 900, 100, -.03, "c", pt((.012, .014, .022), 1)); [c.drawCircle(a * w, -h * .47, w * .014, pt((.01, .01, .015))) for a in (-.3, 0, .3)]
    if last: text(c, "16 December", 0, h * .265, h * .088, "I", 750, al="c", paint=pt((.05, .06, .09), 1))
