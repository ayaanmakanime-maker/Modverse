"""The clock of the year: where its parts are and how they move (numpy only; used by the sets in Blender, by the performances and by the film)."""
import numpy as np
V = lambda *a: np.array(a, float)
CC, CR = V(0, 1.30, 1.36), 2.22                                                                  # centre and radius; its lower part stands in a slot of the floor
GEARS = [("g0", (0, .34, 0), .62, 30, .07, "brass", 1.0), ("g1", (.98, .42, .22), .40, 18, .06, "iron", -30 / 18), ("g2", (-.86, .40, .52), .40, 20, .06, "steel", -1.5), ("g3", (-1.02, .50, -.52), .68, 34, .06, "brass", 20 / 34 * 1.5), ("g4", (.72, .54, 1.02), .46, 22, .05, "brass", 18 / 22 * 30 / 18), ("g5", (.55, .58, -.96), .58, 28, .06, "iron", -18 / 28 * 30 / 18), ("g6", (-.16, .62, 1.32), .36, 16, .05, "steel", -22 / 16 * 18 / 22 * 30 / 18), ("g7", (0, .22, 0), .24, 12, .05, "brass", 6.0)]
def rotT(c, deg):
    """turning around the y axis, clockwise for the viewer; (n,4,4)"""
    a = np.radians(np.atleast_1d(np.asarray(deg, float))); M = np.tile(np.eye(4), (len(a), 1, 1)); M[:, 0, 0] = np.cos(a); M[:, 0, 2] = np.sin(a); M[:, 2, 0] = -np.sin(a); M[:, 2, 2] = np.cos(a); c = np.asarray(c, float); M[:, :3, 3] = c - np.einsum("nij,j->ni", M[:, :3, :3], c); return M
COUNT, GRAB = (.10, .80, 1.50), 1.86                                                             # three, two, one; his hand arrives: the year stops
C = dict(back=4.44, push=5.78, fling=6.90, let=158.9, snap=159.05, loop=165.0, end=166.0)         # set from the spoken words by acts2.py
TRY = (2.34, 3.02, 3.70)                                                                          # the mechanism wants to go on and jerks at his arm
def tick(t, t0, a=6.0, f=7.5, z=.28):
    """one step of the hand: a hard push that rings out"""
    x = np.maximum(np.asarray(t, float) - t0, 0); w = 2 * np.pi * f; wd = w * np.sqrt(1 - z * z); return np.where(x > 0, a * (1 - np.exp(-z * w * x) * (np.cos(wd * x) + z * w / wd * np.sin(wd * x))), 0.0)
def sm(u): u = np.clip(u, 0, 1); return u * u * (3 - 2 * u)
def back(t):
    """0 .. 1: how far the time has been turned back in the last shot; it ends exactly where the film begins"""
    q = np.clip((np.asarray(t, float) - C["loop"]) / (C["end"] - C["loop"]), 0, 1); return 1 - (1 - q) ** 2.3
def second(t):
    """angle of the red hand in degrees at film time t (0 = midnight)"""
    t = np.asarray(t, float); a = -24 + tick(t, COUNT[0]) + tick(t, COUNT[1]) + tick(t, COUNT[2]); r = np.maximum(t - GRAB, 0); a = np.where(t > GRAB, -6.0 + .9 * np.exp(-r * 9) * np.sin(70 * r), a)
    for x in TRY: u = np.maximum(t - x, 0); a = a + np.where(t > x, 1.15 * np.exp(-u * 11) * np.sin(u * 46) + .5 * np.exp(-u * 5), 0)
    b = C["back"]; a = a - 6.0 * sm((t - b) / .16) - np.where(t > b + .16, .5 * np.exp(-np.maximum(t - b - .16, 0) * 12) * np.sin(60 * (t - b - .16)), 0)
    L = C["fling"] - C["push"]; u = np.clip((t - C["push"]) / L, 0, 1); a = a - 50 * u ** 2.3; v = np.maximum(t - C["fling"], 0); a = a - 2.3 * 50 / L * v - 1500 * v ** 2.1
    hold = -6.0 + .35 * np.sin(t * 2.1) * np.sin(t * .7 + 1); w = np.maximum(t - C["let"], 0); end = np.where(t < C["let"], hold, np.where(t < C["snap"], -6 + 6 * np.clip(w / (C["snap"] - C["let"]), 0, 1) ** 2.4, 0.0)); k = np.maximum(t - C["snap"], 0); run = np.floor(k / .5) * 6 + tick(k % .5, 0) * (k > 0); end = np.where(t > C["snap"], run, end)
    q = back(t); kl = C["loop"] - C["snap"]; a0 = np.floor(kl / .5) * 6 + tick(kl % .5, 0); end = np.where(t > C["loop"], a0 + (-24 - a0) * q, end); return np.where(t > 60, end, a)
def moves(t):
    """{part: (n,4,4)} for the film times t"""
    t = np.atleast_1d(np.asarray(t, float)); s = second(t); o = dict(hand_s=rotT(CC, s)); v = np.maximum(t - C["fling"], 0) * (t < 60); spin = v ** 2 * 420; year = 0.0; k = np.where(t > 60, np.maximum(t - C["snap"], 0) * .1, 0) * (1 - back(t)); o["hand_m"] = rotT(CC, np.clip(s, -80, 0) * .02 - .1 - spin - year + k); o["hand_h"] = rotT(CC, -.01 - spin / 12 - year / 12)
    for n, c, r, te, th, m, kk in GEARS: o[n] = rotT(CC + np.array(c), kk * (s + 6))
    return o
def grip(t, l=.60, dy=-.27): a = np.radians(second(t)); a = np.atleast_1d(a); return CC + np.stack([np.sin(a) * l, np.full(len(a), dy), np.cos(a) * l], 1)
