"""How the big things in the sets move (numpy only): falling year slabs, the money, the rocket, cricket and football, the extra second. Shared by sets, performances, film and sound."""
import numpy as np
from cues import *
V = lambda *a: np.array(a, float); _e = lambda n: np.tile(np.eye(4), (n, 1, 1)); ar = lambda t: np.atleast_1d(np.asarray(t, float))
def T_(p, n=1): M = _e(n); M[:, :3, 3] = p; return M
def rot(ax, deg, c=(0, 0, 0)):
    """(n,4,4) turning around an axis through c"""
    a = np.radians(ar(deg)); x, y, z = np.asarray(ax, float) / np.linalg.norm(ax); K = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]]); R = np.eye(3) + np.sin(a)[:, None, None] * K + (1 - np.cos(a))[:, None, None] * (K @ K); M = _e(len(a)); M[:, :3, :3] = R; c = np.asarray(c, float); M[:, :3, 3] = c - np.einsum("nij,j->ni", R, c); return M
sm = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
# ---------------------------------------------------------------- thirteen years: slabs that push each other over, each one larger than the last
DN = 14; DH = 1.0 * 1.066 ** np.arange(DN); DT = .085 * DH ** .5; DG = .50 * DH; DY = -11.2 + np.r_[0, np.cumsum(DG[:-1])]; DP = T0["S16"] + .36         # heights, thicknesses, gaps, places, the moment his finger pushes
DS = DP + np.r_[0, np.cumsum(.112 * DH[:-1] ** .5)]                                              # when every slab begins to fall
def domino(t):
    """angles (n, 14) in degrees: every slab falls freely, but rests on the next one"""
    t = ar(t); A = np.zeros((len(t), DN))
    for i in range(DN - 1, -1, -1):
        x = np.maximum(t - DS[i], 0); w = 3.3 / DH[i] ** .5; free = np.minimum(np.degrees(.055 * (np.cosh(w * x * 1.55) - 1) + .55 * x), 90); land = np.full(len(t), 90.0)
        if i < DN - 1:
            b = np.radians(A[:, i + 1]); g = DG[i] - DT[i + 1]; lim = np.zeros(len(t))                 # the top edge may not pass the face of the next slab
            for a in np.linspace(0, 90, 121): r = np.radians(a); ok = DH[i] * np.sin(r) * np.cos(b) - DH[i] * np.cos(r) * np.sin(b) <= g * np.cos(b) + 1e-6; lim = np.where(ok, a, lim)
            land = np.maximum(lim, 0)
        A[:, i] = np.minimum(free, land)
    return A
# ---------------------------------------------------------------- the money
VY = 2.4; DROP = [W("N16", "made") - .02, W("N16", "almost") + .02, W("N16", "almost") + .16, W("N16", "four") - .02, W("N16", "four") + .12]; RISE = W("N16", "billion") - .04; DAY = W("N16", "One") - .02; BH = .52
def money(t):
    """offsets of the five signs and of the word below them"""
    t = ar(t); o = {}; u = np.maximum(t - RISE, 0); up = np.where(t < RISE, 0, 1 - np.exp(-7.5 * u) * (np.cos(11 * u) + .6 * np.sin(11 * u))); o["bil"] = T_(np.c_[0 * t, 0 * t, -BH * 1.06 * (1 - up)], len(t))
    for k, h in enumerate(DROP):
        b = h - t; z = np.where(b > 0, np.minimum(15 * b * b + 1.2 * b, 12), 0); v = np.maximum(-b, 0); a = np.where(b > 0, (k - 2) * 7 * b * 2, (-1) ** k * 2.6 * np.exp(-v * 9) * np.sin(v * 34)); hop = np.where(b <= 0, .05 * np.abs(np.sin(v * 17)) * np.exp(-v * 9), 0); M = rot((0, 1, 0), a, (-.9 + .45 * k, VY, BH)); M[:, 2, 3] += z + hop - BH * (1 - up); o[f"d{k}"] = M
    return o
# ---------------------------------------------------------------- the rocket
RK = V(.10, 1.5, .62); RS = 1.42; IGN = W("N19", "Hyderabad") - .10
def rocket(t): t = ar(t); x = np.maximum(t - IGN - .18, 0); return dict(rocket=T_(np.c_[.012 * np.sin(t * 31) * (t > IGN), 0 * t, 2.1 * x ** 2.25 + .05 * x], len(t)))
# ---------------------------------------------------------------- cricket: bowled, hit for six, caught by NEXUS behind the rope
HIT = T0["S18"] + 1.02; CATCH = W("N18", "No") + .30; HANDS = V(-.36, 58.50, 1.99); CREASE = V(.12, -9.0, .62)
def crick(t):
    """place of the ball at film time t"""
    t = float(t)
    if t < HIT:
        x = np.clip(1 - (HIT - t) / .62, 0, 1); b = .70; y = 9.4 - 18.4 * x                      # leaves the hand, touches the ground once, rises to the bat
        z = 2.1 + (.036 - 2.1) * (x / b) + 1.1 * (x / b) * (1 - x / b) * b if x < b else .036 + (.62 - .036) * ((x - b) / (1 - b)) + .5 * ((x - b) / (1 - b)) * (1 - (x - b) / (1 - b)); return V(.42 - .30 * x, y, z)
    u = np.clip((t - HIT) / (CATCH - HIT), 0, 1); p = CREASE + (HANDS - CREASE) * u; p[0] += 9.0 * np.sin(np.pi * u) * .5; p[2] += 4 * 21.0 * u * (1 - u); return p
# ---------------------------------------------------------------- football: the goal of the final
GOAL = W("N13", "won") + .02
def foot(t):
    t = float(t); u = (t - GOAL); a, b = V(-5.2, 41.5, .11), V(1.9, 50.1, 1.62)
    if u < 0: q = np.clip(1 + u / .42, 0, 1); p = a + (b - a) * q; p[0] += -1.15 * np.sin(np.pi * q); p[2] += .55 * np.sin(np.pi * q); return p
    v = 1 - np.exp(-u * 7); p = b + V(.10, 1.05, -.1) * v; p[2] = max(.11, p[2] - 4.9 * max(u - .18, 0) ** 2); return p
# ---------------------------------------------------------------- the borrowed second: a small red stroke of light
SEC = (.0125, .0100, .078); TAKE = W("N25a", "abolish") + .10; FLICK = W("N27", "back") - .02; SLOT = -3.0                   # size; when he catches it; when he flicks it back; its place on the dial (degrees)
SECA = V(.40, .04, 1.98)                                                                         # where he catches it
def sec_fall(t):
    """the sixty-first mark: it hangs on the ring of S25, comes off and falls into his fingers -> place, angle in degrees"""
    f = float(np.clip((t - (TAKE - .62)) / .62, 0, 1)); top = V(.15, 3.05, 4.84); return top + (SECA - top) * f ** 1.7 + V(-.35, -.2, .35) * np.sin(np.pi * f), 3 + 540 * f ** 1.2 * (f > 0)
def sec_slot(): a = np.radians(SLOT); return V(np.sin(a) * 1.845, 1.30 - .15, 1.36 + np.cos(a) * 1.845)
def sec_fly(t):
    """the flight of the second from his thumb to its place in the dial"""
    u = float(np.clip((t - FLICK) / (LET - FLICK), 0, 1)); a, b = V(-.13, .24, 1.55), sec_slot(); p = a + (b - a) * (1 - (1 - u) ** 1.7); p[1] -= .30 * np.sin(np.pi * u) ** 1.0; return p
def sec_ang(t): u = float(np.clip((t - FLICK) / (LET - FLICK), 0, 1)); return SLOT + 360 * 4 * (1 - u) ** 1.35
