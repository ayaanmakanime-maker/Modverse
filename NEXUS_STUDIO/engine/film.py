"""Time and tools shared by all shots of an episode: cues from the spoken words, presenter layers, shot registry, transitions, captions."""
import json
from elements import *
FPS = 30; T = json.load(open(os.environ.get("TIMING", R + "/scripts/timing.json"))); LN = {l["id"]: l for l in T["lines"]}; END = T["end"]
def _n(w): return "".join(c for c in w.lower() if c.isalnum())
def W(line, word=None, k=0, end=False):
    """film time at which a word starts (or ends); word: text or index"""
    l = LN[line]
    if word is None: return l["t1"] if end else l["t0"]
    if isinstance(word, int): w = l["words"][word]; return w[2] if end else w[1]
    m = [w for w in l["words"] if _n(w[0]) == _n(word)] or [w for w in l["words"] if _n(w[0]).startswith(_n(word))]
    if len(m) <= k: raise KeyError(f"{line}: {word}")
    return m[k][2] if end else m[k][1]
def E(line): return LN[line]["t1"]
FREEZE = 2.62; COUNT = (.30, 1.06, 1.82)
SHOTS = []
def shot(name, a, b):
    """registers a picture function f(t, s) that is used from a to b (film seconds)"""
    def go(f): SHOTS.append((name, a, b, f)); return f
    return go
NXDIR = os.environ.get("NXDIR", R + "/renders/nexus")
def stage(loc, look_, lens=50, roll=0.0, t=0.0, q=1.0, **k): return Stage(loc, look_, lens, roll, int(round(1080 * q)), int(round(1920 * q)), t, **k)
def onshot(t, a): return int(round((t - a) * FPS))
def u(a, b, t): return float(s5(a, b, t))
def sm(a, b, t): return float(ss(a, b, t))
def sp(t, f=2.6, z=.55): return float(spring(t, f, z)) if t > 0 else 0.0
def nx(s, name, t, start, depth, **k):
    """NEXUS in a shot: frame number counts from the start time a of his performance"""
    i = onshot(t, start); d = f"{NXDIR}/{name}"
    if not os.path.isdir(d): return s
    have = _have(d)
    if not have: return s
    if i not in have and 0 <= i < max(have) and os.environ.get("NXSTRICT"): raise RuntimeError(f"{name}: picture {i} of NEXUS is missing")     # the final film never leaves him out silently
    j = min(have, key=lambda x: abs(x - i)) if i not in have else i
    return nexus(s, d, j, depth, **k) if abs(j - i) <= int(os.environ.get("NXTOL", 1)) else s
@functools.lru_cache(64)
def _have(d): return frozenset(int(f[:-4]) for f in os.listdir(d) if f.endswith(".exr") and f[:-4].isdigit())
# ------------------------------------------------------------------ labels that always stay inside the calm area of the picture (64 .. 1016 px)
def pin(s, p, head, sub=None, size=54, dx=60, dy=-70, t=9.0, a=1.0, col=WHITE, al="l", lead=True, k=1.0, subc=(.68, .76, .90), red=True, bed=0.0):
    """a label tied to a place in space by a thin line; its text is always sharp and never leaves the picture"""
    e = float(expo(0, .55, t))
    if a * e <= .004: return s
    q = 1080 / s.W; x0, y0, z = s.xy(p)
    if z < .05: return s
    x0, y0 = x0 * q, y0 * q; w = max(text_w(head, size, "A", 800, 106), text_w(sub, size * .46, "I", 500, track=.01) if sub else 0) + size * .42; x = x0 + dx - (w if al == "r" else 0); x = min(max(x, 68), 1012 - w); y = y0 + dy; h = size * (.80 + (.66 if sub else 0)); a = a * (1 - float(ss(4, 40, min(y + h, 1540) - max(y, 1386))))          # a label that drifts into the place of the captions fades away
    if a <= .004: return s
    def go(c):
        ex = x if x > x0 else x + w if x + w < x0 else min(max(x0, x), x + w); ey = y + h * .5 if ex in (x, x + w) else (y + h if y + h < y0 else y)
        if lead: c.drawLine(x0, y0, x0 + (ex - x0) * e, y0 + (ey - y0) * e, pt((.75, .84, 1), .75 * a, 1.0, stroke=2)); c.drawCircle(x0, y0, 5, pt((1, 1, 1), a, 1.4))
        if bed: c.drawRRect(rrect(x - size * .26, y - size * .24, w + size * .46, h + size * .46, 10), pt((.004, .006, .012), bed * a * e))      # dark plate for bright backgrounds
        if red: c.drawRect(skia.Rect.MakeXYWH(x, y, size * .13, h * e), pt(HOT, a, 2.4))
        text(c, head, x + size * .36, y + size * .72, size, "A", 800, 106, 0, "l", pt(col, a, 1.12 * k), lambda i, n: (0, (1 - float(expo(0, .5, t - i * .014))) * size * .5, 1, 0, float(ss(0, .18, t - i * .014))))
        if sub: text(c, sub, x + size * .36, y + size * 1.34, size * .46, "I", 500, track=.01, paint=pt(subc, a * float(ss(.12, .45, t)), 1.0))
    return hud(s, go)
def head(s, txt, y, size, t=9.0, x=540, al="c", col=WHITE, k=1.0, a=1.0, wght=900, wdth=106, track=-.01, fam="A", gap=.02, sub=None, subs=.34):
    """big type in front of the picture; the letters arrive one after the other"""
    if t <= 0 or a <= .004: return s
    room = 952 if al == "c" else 1020 - x if al == "l" else x - 60; w_ = text_w(txt, size, fam, wght, wdth, track); size = size * min(1, room / w_)                       # never wider than the calm part of the picture
    def go(c):
        text(c, txt, x, y, size, fam, wght, wdth, track, al, pt(col, a, k), lambda i, n: (0, (1 - float(spring(t - i * gap, 2.9, .62)) if t > i * gap else 1) * size * .55, 1, 0, float(ss(0, .10, t - i * gap))))
        if sub: text(c, sub, x, y + size * subs * 1.45, size * subs, "I", 600, track=.01, al=al, paint=pt((.68, .76, .90), a * float(ss(.15, .5, t))))
    return hud(s, go)
