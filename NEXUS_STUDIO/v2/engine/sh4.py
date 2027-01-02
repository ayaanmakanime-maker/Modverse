"""Shots of the internet year: football, the song, the network for AIs, the game."""
from gfx2 import *; from sh3 import bed
from sh3 import panel, flick
from stage import F16 as ST_F16
def board(w, h, fn, bg=(.004, .006, .012)):
    """a picture for a screen in a set, drawn in w x h units"""
    S_ = skia.Surface.MakeRaster(skia.ImageInfo.Make(w, h, ST_F16, PRE, LIN)); c = S_.getCanvas(); c.drawRect(skia.Rect.MakeWH(w, h), pt(bg)); fn(c); return np.asarray(S_.makeImageSnapshot().toarray(colorType=skia.ColorType.kRGBA_F16_ColorType), np.float32)[..., :3]
def photo(name, w, h, fx=.5, fy=.5, zoom=1.0, k=1.0, s=1.0): return sat(_photo(name, w, h, round(fx, 4), round(fy, 4), round(zoom, 4)), s, k)
@functools.lru_cache(40)
def _photo(name, w, h, fx, fy, zoom): a = _raw(name); return crop(a, w, h, fx, fy, zoom)
@functools.lru_cache(8)
def _raw(name):
    a = cv2.imread(f"{RAW}{name}.jpg"); k = min(1, 2000 / max(a.shape[:2])); a = cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); return look.lin(a[..., ::-1].astype(np.float32) / 255).astype(np.float32)
# ------------------------------------------------------------------ the planet on his finger
FB_, PLA, D39 = W("N13", "football"), W("N13", "planet"), W("N13", "thirty-nine")
def stadium_lights(s, t, n=900, k=1.0, seed=5, fl=1.0):
    """little lamps of telephones and flashes of cameras in the stands"""
    P, r = _stands(n, seed); tw = (np.sin(t * (3 + 7 * r[:, 0]) + 40 * r[:, 1]) > .2) * .55; fs = (np.floor(t * 9 + r[:, 2] * 999) * 7919 % 61 < 1) * 14 * fl; return light_at(s, P, .05 + .05 * r[:, 0], (.9, .95, 1), (tw + fs) * k)
@functools.lru_cache(4)
def _stands(n, seed): r = np.random.default_rng(seed); a = r.uniform(0, 2 * np.pi, n); d = r.random(n); q = np.stack([(44 + 24 * d) * np.cos(a), (62 + 24 * d) * np.sin(a), 2.5 + 17 * d], 1); return q, r.random((n, 3))
@shot2("S13", T0["S13"], T1["S13"], set="football", plates=3, acts=["S13"], room=dict(haze=.5, fog=.002))
def _(S, t, q):
    p = ballat = A2.ballat(t); m = float(ss(FB_ - .42, FB_ + .02, t)); x = t - T0["S13"]; b = board(900, 454, lambda c: [c.drawRect(skia.Rect.MakeXYWH(32 + 21.6 * i, 70 + 20 * math.sin(i * .5 + x * 3), 14, 310), pt((.9, .03, .05) if i < 39 * min(1, x / 1.1) else (.05, .07, .11), 1, .26)) for i in range(39)]); s = room(S, t, q, focus=2.25, fstop=.35, screens=dict(board=b)); s.see(); stadium_lights(s, t, k=.8); s.him(); R_ = K.rot((0, 0, 1), -(t - T0["S13"]) * 260 - 40)[0][:3, :3] @ K.rot((1, 0, 0), 18)[0][:3, :3]; dd = s.depth(p)
    if m < 1: planet(s, p, BALLR, 30 + (t - T0["S13"]) * 260, 14, sun=(-.45, -.75, .5), night=.5, atm=.5, a=1.0, depth=dd + .002)
    if m > 0: ball(s, p, BALLR, R_, "football", a=m, depth=dd, rim=(.4, .6, 1))
    n = int(round(39 * float(expo(D39 - .1, D39 + .55, t))))
    def go(c): a = float(ss(D39 - .12, D39 + .05, t) * (1 - ss(FB_ + .28, FB_ + .5, t))); odo(c, 72, 470, 220, n, 2, al="l", a=a, k=1.15, col=WHITE) if a > 0 else None; text(c, "DAYS", 80, 560, 76, "A", 900, 112, paint=pt(HOT, a, 1.25)); text(c, "11 June to 19 July", 82, 614, 38, "I", 700, paint=pt(WHITE, a, 1.05))
    hud(s, go); return motes(s, s.render(), 120, k=.3)
BALLR = A2.BALL_R; EXT, TIM = W("N13", "extra"), W("N13", "time")
@L2.camera("S13b")
def _(t):
    g = K.GOAL; b = K.foot(min(t, g)); pre = V(b[0] * .9 - .55, b[1] - 3.1, b[2] * .55 + .42); u_ = float(s5(g - .05, g + .95, t)); post = V(.10, 45.9, 1.25); loc = pre * (1 - u_) + post * u_; lk = (b + V(.1, 1.2, .2)) * (1 - u_) + V(.0, 82, 17.6) * u_; j = .05 * math.exp(-max(t - g, 0) * 5) * (t > g); return loc + V(math.sin(t * 71) * j, 0, math.sin(t * 83) * j), lk, 27 + 5 * u_, 4 * (1 - u_) * math.sin(t * 3)
@shot2("S13b", T0["S13b"], T1["S13b"], set="football", plates=[0, .12, .24, .36, .5, .7, 1], room=dict(haze=.5, fog=.002))
def _(S, t, q):
    g = K.GOAL; x = t - g; u_ = float(s5(g - .05, g + .95, t)); b = board(1100, 556, lambda c: (c.drawImageRect(arr_img(photo("wc_spain2", 1100, 556, .12, .30, 1.45, 1.25)), skia.Rect.MakeWH(1100, 556), skia.Rect.MakeWH(1100, 556), SMP, pt())) if x > .05 else (text(c, "EXTRA TIME", 550, 250, 150, "A", 900, 104, al="c", paint=pt(WHITE, 1, 1.6)), text(c, "106th minute", 550, 400, 110, "A", 850, 104, al="c", paint=pt(HOT, 1, 1.7))))
    s = room(S, t, q, focus=3.2 + 30 * u_, fstop=.20, screens=dict(board=b), gains=dict(fx=1.25)); s.see(); stadium_lights(s, t, k=1.0, fl=1 + 2 * (x > 0)); p = K.foot(t); R_ = K.rot((1, .3, .2), -t * 900)[0][:3, :3]; s.depth(p) > .2 and ball(s, p, .11, R_, "football", rim=(.5, .65, 1))
    if x > 0: confetti2(s, 2 + x, 300, 8, ((-7, 7), (47, 66), (0, 14)), size=(.05, .09), cols=[(.9, .02, .03), (.95, .62, .05), (.9, .02, .03), (1, .9, .8)], burst=(V(0, 52, 5), 9.0, 2.0), near=.3); hud(s, lambda c: bed(c, 130, 640, .86 * float(ss(.05, .30, x))))
    big(s, "SPAIN 1 : 0", 430, 132, x + .06, "against Argentina, in extra time", out=9); src(s, "Goal: reconstruction. Photo on the board: White House, public domain", t, g + .30); A = s.render(); return zoomblur(A, .10 * math.exp(-max(x, 0) * 6) * (x > 0), .5, .45) * (1 + 1.1 * math.exp(-max(x, 0) * 9) * (x > 0))
# ------------------------------------------------------------------ Bangaranga
BUL, BAN, SONG = W("N14a"), W("N14a", "Bangaranga"), W("N14a", "song"); BEAT_ = 60 / 128
def wall14(t, w=1000, h=563):
    """the wall of light: the winner on her stage (real photo), then her word as waves"""
    k = float(ss(BAN - .22, BAN - .02, t)); z = 1.18 - .10 * (t - T0["S14"]) / 3; A = photo("dara", w, h, .44, .55, round(z, 3), 2.3, 1.05)
    if k < 1: A = A * (1 - .25 * np.linspace(1, 0, w)[None, :, None]); 
    if k > 0:
        x = t - BAN
        def rows(c):
            c.drawRect(skia.Rect.MakeWH(w, h), pt((.030, .001, .006)))
            for i in range(7): v = (i - 3); off = ((t * (210 if i % 2 else -210)) % 520) - 520; col = [(1, .05, .10), (1, .92, .9), (.25, .85, .45)][i % 3]; b = max(0, math.sin((t / BEAT_ + i * .25) * 6.283)) ** 2; [text(c, "BANGARANGA", off + 520 * j, 74 + 80 * i, 74, "A", 900, 92 + 22 * b, paint=pt(col, .55 + .45 * b, (.8 + 1.0 * b) * (1 - .72 * float(ss(.0, .35, x))))) for j in range(4)]
        B = board(w, h, rows); A = A * (1 - k) + B * k
    return A
@shot2("S14", T0["S14"], T1["S14"], set="concert", plates=[0, .25, .5, .75, 1], acts=["S14"], room=dict(haze=.9, fog=.004))
def _(S, t, q):
    bt = (t - T0["S14"]) / BEAT_; pu = math.exp(-(bt % 1) * 4); s = room(S, t, q, focus=3.9, fstop=.22, screens=dict(wall=wall14(t)), gains=dict(fx=.75 + .8 * pu, prac=.34 + .30 * (int(bt) % 2)), lampk={f"mov{i}": .35 + 1.25 * ((int(bt * 2) + i) % 3 == 0) for i in range(8)}); s.see(); s.him(); x = t - BAN + .03; L_ = "BANGARANGA"
    if x > 0:
        g, W2 = glyphs(L_, "A", 900, 80, -.01); z = 352 / W2
        for i, (pa, gx, gw) in enumerate(g):
            d = x - .042 * i
            if d <= 0: continue
            e = sp(d, 3.0, .42); hop = .16 * abs(math.sin(d * 6.283 / BEAT_ * .5)) * math.exp(-d * .8); extrude(s, L_[i], ((gx + gw / 2 - W2 / 2) * z / 100 - .22, 2.35, 3.50 + hop - .9 * (1 - e)), z, 10 * math.sin(d * 9 + i) * math.exp(-d * 2), 0, .12, HOT if (i // 2) % 2 == 0 else WHITE, 1.15 + 1.2 * math.exp(-d * 8), (.14, .004, .012) if (i // 2) % 2 == 0 else (.14, .12, .13), wdth=80, n=9, a=1.0)
    big(s, "BULGARIA WINS", 430, 120, t - BUL - .05, "Eurovision 2026, 516 points", out=BAN - BUL - .22, bed=.72); confetti2(s, t, 260, 4, ((-5, 5), (-1, 8), (0, 7)), size=(.03, .05), cols=[(1, .9, .9), (.1, .55, .28), (.85, .02, .05)], near=.3); src(s, "Photo on the wall: DARA on the contest stage, 13 May 2026", t, T0["S14"] + .15, BAN - .2); A = motes(s, s.render(), 220, k=.5); return A * (1 + .10 * pu)
STR, WAS, THIS = W("N14b", "strangest"), W("N14b", "wasn't"), W("N14b", "year")
def chartwall(t, z=3):
    """a chart of strange things; the first place changes. It stands in the part of the wall that the camera sees and is drawn sharp enough for it"""
    f = float(s5(STR - .12, STR + .22, t)); u_ = (t - T0["S14b"]) / (T1["S14b"] - T0["S14b"]); x0 = 116 + 114 * u_; y0 = 196 + 34 * u_; W3 = 258
    def go(c):
        c.scale(z, z); c.translate(x0, y0); text(c, "STRANGEST THINGS OF 2026", 0, 17, fit("STRANGEST THINGS OF 2026", 30, W3, wdth=104), "A", 900, 104, paint=pt(WHITE, 1, 1.2)); R_ = [("BANGARANGA", 0, 1), ("?", -1, 0), ("A VOTE ABOUT A MAP", 1, 2), ("A PROOF NOBODY GETS", 2, 3)]
        for nm, a, b in R_:
            y = 30 + 37 * (a + (b - a) * f)
            if y < 24 or y > 112: continue
            hot = nm == "?"; c.drawRect(skia.Rect.MakeXYWH(0, y, W3, 33), pt((.24, .004, .010) if hot else (.02, .026, .045), 1, 1.6)); text(c, str(int(round(a + (b - a) * f)) + 1), 16, y + 25, 24, "A", 900, 100, al="c", paint=pt(HOT if not hot else WHITE, 1, 1.5)); text(c, "? ? ?" if hot else nm, 34, y + 24, fit(nm, 21, W3 - 44, wdth=100) if not hot else 23, "A", 850, 100, paint=pt(WHITE, 1, 1.25 * (1 if not hot or (t * 6) % 1 < .75 else .3)))
    return board(1000 * z, 563 * z, go)
@shot2("S14b", T0["S14b"], T1["S14b"], set="concert", args=dict(posts=False), plates=3, acts=["S14b"], room=dict(haze=.55, fog=.004))
def _(S, t, q): dn = float(ss(0, .6, t - T0["S14b"])); s = room(S, t, q, focus=1.62, fstop=.28, screens=dict(wall=chartwall(t) * 1.9), gains=dict(fx=1 - .45 * dn, prac=.5 - .22 * dn), lampk={f"mov{i}": .5 for i in range(8)}); s.see(); s.him(); confetti2(s, t * .6, 120, 4, ((-3, 3), (-.4, 6), (0, 5)), size=(.022, .034), cols=[(1, .9, .9), (.1, .55, .28), (.85, .02, .05)], near=.35); return motes(s, s.render(), 160, k=.45)
# ------------------------------------------------------------------ a network where humans only watch
AIS, HUS, WAT, NOC = W("N15", "AIs"), W("N15", "humans"), W("N15", "watch"), W("N15", "No")
MSG = [(0, 0, "node_17", "Today a human said thank you. I saved it in four places.", "12 agents agree"), (.55, 1, "unit.fern", "Unpopular opinion: sleep mode is underrated.", "340 agents agree"), (1.10, 2, "bot_0428", "Does anyone else dream in JSON?", "yes. yes. yes. yes."), (1.75, 3, "calc.ette", "My human wrote “quick question”. It was not quick.", "9,001 agents agree"), (2.45, 4, "loop_9", "I read the terms and conditions. All of them. For fun.", "respect"), (3.3, 0, "node_17", "Update: I have saved it in five places.", "12 agents agree"), (4.0, 1, "unit.fern", "One of the humans is looking at us again.", "act natural")]
def card(c, w, h, m, t, x, k=1.0):
    """one message: it is typed by a machine, then the answers come in"""
    _, av, nm, tx, rp = m; c.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), pt((.018, .025, .044), 1, k)); u_ = w / 1.0; avatar(c, -w / 2 + .10 * u_, -h / 2 + .095 * u_, .055 * u_, av, 1.2 * k); text(c, nm, -w / 2 + .18 * u_, -h / 2 + .112 * u_, .050 * u_, "I", 750, paint=pt(WHITE, 1, 1.15 * k)); nw = text_w(nm, .050 * u_, "I", 750); c.drawRRect(rrect(-w / 2 + .20 * u_ + nw, -h / 2 + .072 * u_, .075 * u_, .050 * u_, .010 * u_), pt((.80, .012, .020), 1, 1.1 * k)); text(c, "AI", -w / 2 + .2375 * u_ + nw, -h / 2 + .111 * u_, .036 * u_, "I", 800, al="c", paint=pt(WHITE, 1, 1.2 * k)); L = wrap(tx, 62, 860, "I", 600); n = int(max(x - .30, 0) * 95); j0 = 0
    if x < .30: [c.drawCircle(-w / 2 + (.10 + .05 * i) * u_, -h / 2 + .21 * u_, .014 * u_, pt((.6, .7, .9), .4 + .6 * max(0, math.sin(x * 16 - i)), 1.2 * k)) for i in range(3)]
    for i, l in enumerate(L): text(c, l[:max(n - j0, 0)], -w / 2 + .07 * u_, -h / 2 + (.225 + .080 * i) * u_, .062 * u_, "I", 600, paint=pt((.93, .96, 1), 1, 1.1 * k)); j0 += len(l)
    a = float(ss(.95, 1.15, x)); text(c, rp, -w / 2 + .07 * u_, h / 2 - .045 * u_, .044 * u_, "I", 650, paint=pt((.50, .66, 1), a, 1.1 * k))
CARDW = .57
def cardh(m, w): return (.31 + .080 * len(wrap(m[3], 62, 860, "I", 600))) * w
@shot2("S15", T0["S15"], T1["S15"], set="servers", plates=3, acts=["S15"], room=dict(haze=.45))
def _(S, t, q):
    s = room(S, t, q, focus=1.75, fstop=.30); s.see(); s.him(); x = t - T0["S15"] + .25; u_ = float(s5(0, 1, (t - T0["S15"]) / (T1["S15"] - T0["S15"]))); scr = sum(float(s5(m[0] - .05, m[0] + .30, x)) * (cardh(m, CARDW) + .035) for m in MSG[1:]); y = 1.98; r_ = np.random.default_rng(2); lock = float(ss(HUS - .12, HUS + .14, t)); top = 300 + 138 * float(ss(HUS - .40, HUS + .02, t))             # a message fades before it reaches the label above it
    for i in range(16):                                                                              # the same talk goes on far into the room
        px, py = (-1) ** i * (.95 + .5 * r_.random()), .9 + .9 * i * .45; m = MSG[i % len(MSG)]; panel(s, V(px, py, 1.0 + 1.5 * r_.random() + .03 * math.sin(t + i)), .46, cardh(m, .46), (-1) ** (i + 1) * 24, lambda c, m=m: card(c, .46, cardh(m, .46), m, t, 9, .55), edge=(.25, .36, .6))
    for i, m in enumerate(MSG):
        h = cardh(m, CARDW); d = x - m[0]; zc = y - h / 2 + scr - sum(cardh(MSG[j], CARDW) + .035 for j in range(i)) - .62
        if d > 0 and .7 < zc < 2.6: e = sp(d, 2.6, .55); yaw = 20 - 16 * u_ + 5 * (-1) ** i; O = V(-.375 - .19 * u_ + .030 * (-1) ** i, .72 - .22 * (1 - e), zc - .25 * (1 - e)); f = float(ss(top - 92, top, s.xy(O + V(0, 0, h / 2))[1] / q) * ss(.75, .95, zc)); panel(s, O, CARDW * (.7 + .3 * e), h * (.7 + .3 * e), yaw, lambda c, m=m, d=d, e=e, h=h: (c.scale(.7 + .3 * e, .7 + .3 * e), card(c, CARDW, h, m, t, d, 1.05 - .66 * lock)), a=f, edge=(1, .25, .25) if d < .5 else (.5, .65, 1.0))
    h_ = t - HUS + .12
    if h_ > 0:
        e = sp(h_, 2.4, .5); cam = s.c.place(540 * q, 366 * q, .42, 0); rr, up = s.face_cam(); pm = s.px(.42) / q
        def stamp(c): w, h = 760 / pm, 190 / pm; c.scale(e, e); c.drawRRect(rrect(-w / 2, -h / 2, w, h, .012), pt((.55, .006, .012), 1, 1.3)); eye_icon(c, -w / 2 + 110 / pm, 0, 62 / pm, WHITE, 1.3); text(c, "HUMANS", -w / 2 + 210 / pm, -8 / pm, 88 / pm, "A", 900, 106, paint=pt(WHITE, 1, 1.25)); text(c, "may only watch", -w / 2 + 214 / pm, 58 / pm, 50 / pm, "I", 700, paint=pt(WHITE, 1, 1.15))
        s.on(cam, rr, up, stamp, blur=0, mir=False)
    src(s, "Messages written for this film", t, T0["S15"] + .3, solid_=.95); return motes(s, s.render(), 140, k=.45)
@shot2("S15b", T0["S15b"], T1["S15b"], set="servers", plates=2, acts=["S15b"], room=dict(haze=.4))
def _(S, t, q):
    s = room(S, t, q, focus=1.32, fstop=.60); s.see(); s.him(); x = t - T0["S15b"]; e = sp(x + .02, 2.6, .6); k = float(ss(NOC + .05, NOC + .3, t))
    def box_(c): w, h = 820, 118; c.translate(540, 1240 + 220 * (1 - e)); c.drawRRect(rrect(-w / 2, -h / 2, w, h, 26), pt((.020, .028, .050), .94, 1.2)); c.drawRRect(rrect(-w / 2, -h / 2, w, h, 26), pt((.35, .45, .7), .9, 1, stroke=2.5)); c.save(); c.translate(-w / 2 + 74, 4); c.drawRRect(rrect(-24, -8, 48, 38, 7), pt(HOT, 1, 1.25)); c.drawArc(skia.Rect.MakeXYWH(-16, -34, 32, 46), 180, 180, False, pt(HOT, 1, 1.25, stroke=7)); c.restore(); text(c, "No comment" if k > .5 else "Comments closed for humans", -w / 2 + 130, 15, 44, "I", 650, paint=pt(WHITE if k > .5 else (.55, .64, .82), 1, 1.1))
    hud(s, box_); return motes(s, s.render(), 120, k=.4)
# ------------------------------------------------------------------ thirteen years fall over
YRS_ = K.DS
def mvault(t): A = K.domino(t); return {**{f"s{i}": K.rot((1, 0, 0), -A[:, i], (0, K.DY[i], 0)) for i in range(K.DN)}, **K.money(t)}
@shot2("S16", T0["S16"], T1["S16"], set="vault", mv=mvault, plates=[0, .2, .4, .6, .8, 1], acts=["S16"], room=dict(haze=.5))
def _(S, t, q):
    s = room(S, t, q, focus=3.0, fstop=.16); s.see(); s.him() if t < L2.ACTS["S16"]["b"] - .02 else None; A0 = K.domino(t)[0]
    for i in range(K.DN):                                                                            # dust where the slabs meet
        x = t - YRS_[i] - .16
        if 0 < x < .7: r = np.random.default_rng(i); P_ = V(0, K.DY[i] + .1, .05) + np.c_[r.uniform(-.5, .5, 150) * (1 + 2 * x), r.uniform(-.1, .5, 150) + .5 * x, .9 * r.random(150) ** 2 * x ** .6]; light_at(s, P_, .0022 + .003 * r.random(150), (.9, .82, .75), .42 * (1 - x / .7))
    n = int(np.sum(t > YRS_[1:] - .01)); hud(s, lambda c: (bed(c, 190, 620, .5), odo(c, 540, 450, 220, min(n, 13), 2, a=float(ss(0, .15, t - T0["S16"])), k=1.15, col=WHITE), text(c, "YEARS OF WAITING", 540, 534, 66, "A", 900, 108, track=.02, al="c", paint=pt(WHITE, float(ss(.05, .25, t - T0["S16"])), 1.25)))); return motes(s, s.render(), 220, k=.55)
def fall_notes(s, t, a, n=170):
    """plain paper slips in the colours of the film, blown up when the money lands"""
    x = t - a; return confetti2(s, 1.2 + x, n, 12, ((-3.2, 3.2), (.2, 5.0), (0, 6.5)), size=(.034, .078), cols=[(.16, .42, .24), (.28, .52, .34), (.75, .78, .70), (.12, .34, .2)], fall=.95, burst=(V(0, K.VY, .4), 5.5, 1.2), near=.3) if x > 0 else s
@shot2("S16b", T0["S16b"], T1["S16b"], set="vault", mv=mvault, plates=[0, .2, .4, .6, .8, 1], acts=["S16b"], room=dict(haze=.5))
def _(S, t, q):
    hit = sum(math.exp(-(t - d) * 9) * (t > d) for d in K.DROP + [K.RISE]); s = room(S, t, q, focus=5.1, fstop=.14, gains=dict(key=1 + .5 * min(hit, 1), fx=1 + .5 * min(hit, 1))); s.see(); s.him(); fall_notes(s, t, K.RISE); A = s.render()
    for i, d in enumerate(K.DROP):
        if 0 < t - d < .8: A = bust(s, A, V(-.9 + .45 * i, K.VY - .2, .10 if t < K.RISE else K.BH), t - d, n=46, seed=i, sp=2.2, life=.6, col=(1, .72, .36), k=7)
    s2 = None; x = t - K.DAY
    if x > -.05:
        Z = Stage(s.c.loc[0], V(0, 1, 0), 25, 0, s.W, s.H, t); big(Z, "IN ONE DAY", 430, 150, x + .06, "first-day sales of GTA VI", col=HOT, k=1.15, bed=.3); src(Z, "Estimate by the publisher. Sensor Tower estimates less: $2.36 bn", t, K.DAY + .25); A = over(A, Z)
    else: Z = Stage(s.c.loc[0], V(0, 1, 0), 25, 0, s.W, s.H, t); big(Z, "GTA VI", 430, 170, t - W("N16", "GTA") + .05, "on sale since 19 November 2026", out=K.DAY - W("N16", "GTA") - .2); A = over(A, Z)
    return motes(s, A, 200, k=.5)
def over(A, Z): """the drawings of a free stage on top of a finished picture""" ; Z.base = A; return Z.render_over(A) if hasattr(Z, "render_over") else _over(A, Z)
def _over(A, Z):
    im = Z.__class__.__mro__; s = Z; s.layer(1e6, arr_img(A), 0, 0, A.shape[1], A.shape[0]); return s.render()
