"""One camera model for everything (Cycles, fast preview, compositor): z up, metres; lens in mm on a 36 mm high sensor; picture 1080 x 1920 unless told otherwise."""
import numpy as np
def nrm(a): return a / (np.linalg.norm(a, axis=-1, keepdims=True) + 1e-12)
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a + 1e-12), 0, 1); return t * t * (3 - 2 * t)
def s5(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a + 1e-12), 0, 1); return t * t * t * (t * (t * 6 - 15) + 10)
def expo(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a + 1e-12), 0, 1); return np.where(t >= 1, 1, 1 - 2 ** (-10 * t) * (1 - t))          # fast start, long settle
def back(a, b, x, k=1.70158): t = np.clip((np.asarray(x, float) - a) / (b - a + 1e-12), 0, 1) - 1; return t * t * ((k + 1) * t + k) + 1               # goes a little too far and comes back
def spring(t, f=3.0, z=.45):
    """step answer of a damped spring, t in seconds since the start"""
    t = np.maximum(np.asarray(t, float), 0); w = 2 * np.pi * f; wd = w * np.sqrt(1 - z * z); return 1 - np.exp(-z * w * t) * (np.cos(wd * t) + z * w / wd * np.sin(wd * t))
def path(t, keys, ease=s5):
    """keys: [(time, value), ...] eased from stop to stop"""
    t = np.atleast_1d(np.asarray(t, float)); K = [(k[0], np.atleast_1d(np.asarray(k[1], float)), *(k[2:] or (ease,))) for k in keys]; o = np.repeat(K[0][1][None], len(t), 0)
    for (a, va, *_), (b, vb, e) in zip(K, K[1:]): o = o + (vb - va) * e(a, b, t)[:, None]
    return o
def flow(t, keys):
    """a smooth line (Catmull-Rom) through the keys, without stopping"""
    t = np.atleast_1d(np.asarray(t, float)); T = np.array([k[0] for k in keys], float); P = np.array([np.atleast_1d(k[1]) for k in keys], float); M = np.gradient(P, T, axis=0) if len(T) > 1 else P * 0; i = np.clip(np.searchsorted(T, t, side="right") - 1, 0, max(len(T) - 2, 0)); h = (T[i + 1] - T[i])[:, None]; u = np.clip(((t - T[i])[:, None]) / h, 0, 1); a, b = P[i], P[i + 1]; return (2 * u**3 - 3 * u**2 + 1) * a + (u**3 - 2 * u**2 + u) * h * M[i] + (3 * u**2 - 2 * u**3) * b + (u**3 - u**2) * h * M[i + 1]
def drift(n, seed=0, amp=1.0, f=.35, fps=30):
    """slow organic wobble (n, 3) made of a few sines"""
    r = np.random.default_rng(seed); t = np.arange(n) / fps; return amp * sum(np.sin(2 * np.pi * (f * k * t[:, None] + r.random(3))) * r.uniform(.5, 1, 3) / k for k in (1, 1.9, 3.1)) / 1.6
class Cam:
    """loc, look (n,3), lens (n,), roll (n,) in degrees"""
    def __init__(s, loc, look, lens=50, roll=0.0, W=1080, H=1920, n=None):
        loc, look = np.atleast_2d(np.asarray(loc, float)), np.atleast_2d(np.asarray(look, float)); n = n or max(len(loc), len(look), np.size(lens), np.size(roll)); b = lambda a: np.broadcast_to(a, (n, 3)).copy(); s.loc, s.look, s.lens, s.roll, s.W, s.H, s.n = b(loc), b(look), np.broadcast_to(np.asarray(lens, float).ravel(), (n,)).copy(), np.broadcast_to(np.asarray(roll, float).ravel(), (n,)).copy(), W, H, n
        f = nrm(s.look - s.loc); r = nrm(np.cross(f, [0, 0, 1.0])); u = np.cross(r, f); a = np.radians(s.roll)[:, None]; s.R = np.stack([r * np.cos(a) + u * np.sin(a), u * np.cos(a) - r * np.sin(a), f], 1)          # rows: right, up, forward
    def f(s, i): return s.lens[i] / 36 * s.H
    def view(s, p, i): return (np.asarray(p, float) - s.loc[i]) @ s.R[i].T
    def project(s, p, i):
        """world points -> pixels (x, y) and depth"""
        q = s.view(p, i); z = q[..., 2]; k = s.f(i) / np.where(np.abs(z) < 1e-6, 1e-6, z); return np.stack([s.W / 2 + q[..., 0] * k, s.H / 2 - q[..., 1] * k], -1), z
    def ray(s, x, y, i): d = np.stack([(np.asarray(x, float) - s.W / 2) / s.f(i), -(np.asarray(y, float) - s.H / 2) / s.f(i), np.ones_like(np.asarray(x, float))], -1); return nrm(d @ s.R[i])
    def place(s, x, y, depth, i): d = np.array([(x - s.W / 2) / s.f(i), -(y - s.H / 2) / s.f(i), 1.0]) * depth; return s.loc[i] + d @ s.R[i]
    def scaled(s, k): c = Cam(s.loc, s.look, s.lens, s.roll, int(round(s.W * k)), int(round(s.H * k))); return c
    def part(s, a, b): return Cam(s.loc[a:b], s.look[a:b], s.lens[a:b], s.roll[a:b], s.W, s.H)
