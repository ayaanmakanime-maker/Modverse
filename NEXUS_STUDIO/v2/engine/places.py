"""Places that the sets (Blender), the performances and the film share: pure numbers, no graphics."""
import os, math, functools, numpy as np
V2 = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); V = lambda *a: np.array(a, float)
# ---------------------------------------------------------------- relief tables
class Terrain:
    """satellite relief on a table: at(lon, lat, lift) -> place in the room"""
    def __init__(s, name, width, ex, O):
        d = np.load(f"{V2}/assets/maps/terrain_{name}.npz"); s.h, s.sea, s.box = d["h"], d["sea"], d["box"]; b = s.box; s.name = name; s.w = width; s.hgt = width * float(d["ratio"]); s.O = np.asarray(O, float); km = (b[2] - b[0]) * 111.32 * math.cos(math.radians((b[1] + b[3]) / 2)); s.k = width / (km * 1000) * ex; s.km = km; s.m0, s.m1 = s._m(b[1]), s._m(b[3])
    def _m(s, la): return np.log(np.tan(np.pi / 4 + np.radians(la) / 2))
    def uv(s, lo, la): return (np.asarray(lo, float) - s.box[0]) / (s.box[2] - s.box[0]), (s._m(np.asarray(la, float)) - s.m0) / (s.m1 - s.m0)
    def height(s, u, v): ny, nx = s.h.shape; x, y = np.clip(np.asarray(u) * (nx - 1), 0, nx - 1).astype(int), np.clip((1 - np.asarray(v)) * (ny - 1), 0, ny - 1).astype(int); return s.h[y, x] * s.k
    def at(s, lo, la, lift=.0): u, v = s.uv(lo, la); return s.O + np.stack([(u - .5) * s.w, (v - .5) * s.hgt, s.height(u, v) + lift], -1)
    def grid(s): ny, nx = s.h.shape; u, v = np.meshgrid(np.linspace(0, 1, nx), np.linspace(1, 0, ny)); return s.O[0] + (u - .5) * s.w, s.O[1] + (v - .5) * s.hgt, s.O[2] + s.h * s.k
TOP = .93
@functools.lru_cache(4)
def terrain(name): return Terrain(name, *dict(caracas=(2.0, 2.1, (0, 0, TOP)), hormuz=(1.92, 7.5, (0, 0, TOP)))[name])
# ---------------------------------------------------------------- United Nations: 193 places in rows around the stage
UN_C = V(0, 6.0, 0)
@functools.lru_cache(1)
def seats():
    """(193, 3) places, rows rise towards the back; and the direction they look to"""
    o, r = [], 5.2; n = [13, 16, 19, 22, 25, 30, 33, 35]
    for i, k in enumerate(n): a = np.radians(np.linspace(-62 + i * .6, 62 - i * .6, k)); o += [(UN_C[0] + np.sin(x) * (r + i * 1.25), UN_C[1] - np.cos(x) * (r + i * 1.25), .16 + .30 * i, x) for x in a]
    o = np.array(o); return o[:, :3], o[:, 3]
# ---------------------------------------------------------------- zeta landscape
@functools.lru_cache(1)
def zeta(nx=150, nt=900, s0=-.55, s1=1.55, t0=2.0, t1=72.0, N=110):
    """|zeta(s)| on a grid, alternating series with Borwein's weights; x = (Re - 1/2), y = Im"""
    k = np.arange(N + 1); lg = np.array([math.lgamma(N + i) - math.lgamma(N - i + 1) - math.lgamma(2 * i + 1) + i * math.log(4) for i in k]); d = np.cumsum(np.exp(lg - lg.max())); w = ((-1.0) ** k[:N]) * (d[:N] - d[N]) / -d[N]; S, T = np.meshgrid(np.linspace(s0, s1, nx), np.linspace(t0, t1, nt)); z = S + 1j * T; L = np.log(k[:N] + 1.0); o = np.zeros(z.shape, complex)
    for j in range(N): o += w[j] * np.exp(-z * L[j])
    return S, T, np.abs(o / (1 - 2 ** (1 - z)))
ZEROS = (14.134725, 21.022040, 25.010858, 30.424876, 32.935062, 37.586178, 40.918719, 43.327073, 48.005151, 49.773832, 52.970321, 56.446248, 59.347044, 60.831779, 65.112544, 67.079811, 69.546402)
ZX, ZY, ZH = 4.6, .55, .62                                                                       # metres per unit of Re, per unit of Im, height of one step of log|zeta|
def zplace(re, im): return V((re - .5) * ZX, im * ZY - 10, 0)
def zheight(a): return ZH * np.log(np.maximum(a, .035) / .035) / np.log(1 / .035)
# ---------------------------------------------------------------- months along the corridor
MON = "JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split(); GATE = 5.2
def gate(i): """place, and turning (degrees) of the month portal i = 0..11""" ; s = -1 if i % 2 == 0 else 1; return V(s * 2.25, i * GATE, 0), -s * 33.0
# ---------------------------------------------------------------- globe room
GL_O, GL_R = V(0, 1.2, 1.95), 1.28
def sph(lon, lat, r=1.0, spin=0.0, tilt=0.0):
    """place on the globe (lon 0 looks to the camera at -y when spin is 0), before it is moved to GL_O"""
    a, b = np.radians(np.asarray(lon, float) - spin), np.radians(np.asarray(lat, float)); p = np.stack([np.cos(b) * np.sin(a), -np.cos(b) * np.cos(a), np.sin(b)], -1) * r; t = math.radians(tilt); R = np.array([[1, 0, 0], [0, math.cos(t), -math.sin(t)], [0, math.sin(t), math.cos(t)]]); return p @ R.T
def prepare(nx=520):
    """writes the small height maps that Blender can read (needs OpenCV)"""
    import cv2
    for n in ("caracas", "hormuz"): d = np.load(f"{V2}/assets/maps/{n}.npz"); h = np.maximum(d["h"].astype(np.float32), 0); ny = int(nx * h.shape[0] / h.shape[1]); r = lambda a: cv2.resize(a, (nx, ny), interpolation=cv2.INTER_AREA); np.savez_compressed(f"{V2}/assets/maps/terrain_{n}.npz", h=r(cv2.GaussianBlur(h, (0, 0), .8)), sea=r((d["h"] <= .5).astype(np.float32)) > .5, box=d["box"], ratio=h.shape[0] / h.shape[1])
if __name__ == "__main__": prepare()
