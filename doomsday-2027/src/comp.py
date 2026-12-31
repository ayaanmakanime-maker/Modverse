"""Assembles the film from timeline.py.
  python comp.py sheet out.jpg 0 90 120 ...        contact sheet of single frames          (S=.5 for half size)
  python comp.py film out.mkv [a b step]           frames a..b with 4 workers              (TYPE=0 leaves out all titles)"""
import os, sys, time
if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "film": os.environ.setdefault("NUMBA_NUM_THREADS", "1")
from core import *
import scenes, looks, trans, typo, timeline as TL
import doom
from typo import metal, flat
SL, sec, TXT = TL.SLOTS, TL.sec, TL.TXT; TYPE = int(os.environ.get("TYPE", 1)); N = int(round(sec(TL.BEATS) * FPS)); T0 = [sec(s["b"]) for s in SL]; T1 = [sec(s["e"]) for s in SL]
CRISP = ("shot", "city", "hero", "zero", "pullout", "finale"); RAMP = dict(real=.3, one=.45, dial=.35, city=.40, pair=.35, eclipse=.3, iris=.4, panels=.35); LEAD = dict(whip=.5, punch=.45, spin=.5, pull=.45, letters=.9, shatter=.0, paper=.08, ink=.12, wave=.06, portal=.10, slices=.2, glitch=.4)
HITS = [(sec(s["b"]), s["imp"], s["i"]) for s in SL if s["imp"] >= .2] + [(sec(b), k, 101 + i) for i, (b, k) in enumerate(TL.KICKS)]   # cuts that land hard, and drum hits inside a shot
if os.path.exists(f"{ROOT}/data/world_motion.json"): HITS += [(sec(TL.HERO) + q * (sec(TL.BEATS) - sec(TL.HERO) - next((s["a"].get("loop", 0) for s in SL if s["scene"] == "finale"), 0)) / 7.2, .16 + .10 * (q < 2.15), 200 + k) for k, q in enumerate(sorted(set(round(v, 2) for v in json.load(open(f"{ROOT}/data/world_motion.json"))["locks"]))[::3])]
HITS.sort()
def words(it): return it.get("raw") or TXT[it["key"]]
@functools.lru_cache(120)
def _spr(text, fnt, size, sy, sty, bev, ext, glow, lead, track): return metal(text, fnt, size, track, sy, sty, bev, ext, glow, lead)
def sprite(it):
    t = words(it); size = min(it["size"], typo.fitsize(t, it["fnt"], it.get("w", 930), it.get("track", 0))); return _spr(t, it["fnt"], round(size, 1), it.get("sy", 1.0), it["sty"], it.get("bev", 7), tuple(it.get("ext", (0, 20))), it.get("glow", 0.0), it.get("lead", 1.0), it.get("track", 0.0))
def draw_type(img, it, t, left):
    """t = seconds since the word arrived, left = seconds until it goes"""
    if t < 0 or left <= 0: return img
    an, x, y = it["an"], it["x"], it["y"]; op, sc, dy, sx = 1.0, 1 + .018 * min(t, 3), 0.0, 1.0; prn = it["lay"] == "print"
    if it.get("flat") or an == "type":
        s = words(it); n = min(len(s), int(t / .038) + 1); full_ = flat(s, it["fnt"], it["size"], it.get("track", 0), 1.0, (.80, .95, .86), .35); w = full_.shape[1]; p = 40 * S; k = p + (w - 2 * p) * n / len(s); m = full_.copy(); m[:, int(k):] = 0; return put(img, m, x, y)
    if it["sty"] == "fan":   # plain white letters, there on the beat and gone again
        s = words(it); spr = flat(s, it["fnt"], round(min(it["size"], typo.fitsize(s, it["fnt"], it.get("w", 900), it.get("track", 0))), 1), it.get("track", 0), it.get("sy", 1.0), (.95, .97, .94), .05 if prn or it["key"] == "end_2" else 0, (.8, 1, .88), it.get("lead", 1.0), it.get("out", 0)); q = clamp(t / .09)
        return put(img, spr, x, y, (1 + .16 * (1 - q) ** 2) * (1 + .012 * min(t, 3)), it.get("rot", 0), min(1, .45 + q) * clamp(left / .07))
    if prn:
        k = it["key"]; s = words(it); size = min(it["size"], typo.fitsize(s, it["fnt"], 930, .04 if k == "change" else 0)); spr = flat(s, it["fnt"], round(size, 1), .04 if k == "change" else 0, it.get("sy", 1.0), (.95, .96, .90) if k != "krak" else (1.0, .80, .22), 0, (0, 1, .55), .9, 6 if k == "change" else 9, (.008, .014, .011), (0, 0) if k == "change" else (11, 13), (0, .62, .38) if k != "krak" else (.70, .10, .04))
    else: spr = sprite(it)
    if left < .10 and it.get("to"): op = left / .10; sc *= 1 + .25 * (1 - op)
    if an == "slam":
        if t < .12:
            L = np.zeros((H, W, 4), np.float32); 
            for k in range(3): q = clamp((t + (k - 1) * .005) / .12); z = sc * (1 + 1.7 * (1 - eout(q, 3))); R = np.zeros((H, W, 4), np.float32); _put4(R, spr, x, y, z, it.get("rot", 0)); L += R / 3
            L[..., :3] *= .22 + .78 * clamp(t / .12) ** 2; return over(img, L, min(1, t / .02 + .35) * op)   # the word is dark while it is huge: weight without a white flash
        sc *= 1 + .030 * math.exp(-10 * (t - .12)) * math.cos(34 * (t - .12))
    if an == "rise": q = eout(t / .34, 4); dy = 210 * (1 - q); op *= min(1, t / .10); sc *= 1 + .10 * (1 - q)
    if an == "track": q = eout(t / .55, 3); sx = 1.45 - .45 * q; op *= min(1, t / .25)
    if an == "emerge":
        q = eout(t / 1.25, 3); dy = 430 * (1 - q); op *= min(1, t / .30); h, w = spr.shape[:2]; X = np.linspace(-.2, 1.2, w, dtype=np.float32)[None, :] + np.linspace(.12, -.12, h, dtype=np.float32)[:, None]; g = 1 + 2.4 * np.exp(-((X - (t / 1.9 * 1.7 - .30)) / .075) ** 2); spr = np.dstack([spr[..., :3] * g[..., None], spr[..., 3]])
    if op < 1: spr = spr * op
    return put(img, spr, x, y + dy, sc, it.get("rot", 0), 1.0, sx=sx)
def _put4(d, spr, cx, cy, sc, rot): h, w = spr.shape[:2]; M = cv2.getRotationMatrix2D((w / 2, h / 2), -rot, sc); M[:, 2] += (cx * S - w / 2, cy * S - h / 2); cv2.warpAffine(spr, M, (W, H), dst=d, flags=cv2.INTER_LINEAR)
def slot(i, t, n):
    """display picture of slot i at film time t (also past its end, for transitions)"""
    s = SL[i]; d = T1[i] - T0[i]; u = t - T0[i]; a = s["a"]; k = a.get("ramp", RAMP.get(s["scene"], 0)); x = u / d; v = d * (x + k * x * (1 - x)) if 0 <= x <= 1 else u if x < 0 else d + (u - d) * (1 - k); b2 = lambda q: sec(s["b"] + q) - T0[i]; done = []
    def T(img, lay=None):
        if TYPE:
            for it in s["ty"]:
                if it["lay"] == "print" or (lay and (it["lay"] or "front") != lay): continue
                at = -9.0 if it["at"] < 0 else b2(it["at"]); draw_type(img, it, u - at if at >= 0 else u + 1.0, (b2(it["to"]) - u) if it.get("to") else 9)
        return img
    im = (getattr(doom, s["scene"], None) if s["scene"] in ("clip", "wide", "stack", "tri", "god", "pages", "finale") else getattr(scenes, s["scene"]))(v, d, a, T); im = show(im, a.get("expo", 1.0), a.get("sat", 1.08), a.get("bloom", 1.0)); im = looks.apply(s["look"], im, n)
    if s["scene"] in CRISP and not s["look"] and S > .8: im = np.clip(im + .38 * (im - blur(im, 1.15)), 0, 1.2)  # 720-line renders shown at 1080
    if a.get("neg") and 1 <= n - round(T0[i] * FPS) <= 2: im = looks.neg(im) * .72  # two frames of negative on the very biggest blows, never more
    if TYPE:
        for it in s["ty"]:
            if it["lay"] == "print": at = -9.0 if it["at"] < 0 else b2(it["at"]); draw_type(im, it, u - at if at >= 0 else u + 1.0, (b2(it["to"]) - u) if it.get("to") else 9)
    return im
def window(i): s = SL[i]; nm, b, k = s["tr"]; D = sec(s["b"] + b) - T0[i]; l = LEAD.get(nm, .1); return T0[i] - l * D, D, nm, k
def finish(im, t, n):
    dx = dy = ro = 0.0; z = 1.010; sp = 0.0
    for th, A, k in HITS:
        q = t - th
        if 0 <= q < .7: e = A * math.exp(-10 * q); dx += 26 * e * math.sin(2 * math.pi * 10.5 * q + k); dy += 34 * e * math.cos(2 * math.pi * 8.7 * q + k * 1.7); ro += .75 * e * math.sin(2 * math.pi * 7.3 * q + k * 2.3); z += .034 * A * math.exp(-9 * q); sp = max(sp, A * math.exp(-15 * q))
    z += (abs(dx) + abs(dy)) / 1080 * .6 + abs(ro) * .012; M = cv2.getRotationMatrix2D((W / 2, H / 2), ro, z); M[:, 2] += (dx * S, dy * S)
    if sp > .06: # the lens rings: red and blue leave the axis for a moment
        c = []; 
        for ch, g in ((0, 1 + .010 * sp), (1, 1), (2, 1 - .008 * sp)): Q = cv2.getRotationMatrix2D((W / 2, H / 2), ro, z * g); Q[:, 2] += (dx * S, dy * S); c.append(cv2.warpAffine(im[..., ch], Q, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT))
        im = np.ascontiguousarray(np.dstack(c))
    else: im = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    g = grain_bank()[n % 6]; r = np.random.default_rng(n); g = np.roll(g, (int(r.integers(0, H)), int(r.integers(0, W))), (0, 1)); return _fin(im, g, _vg2(), .020)
@functools.lru_cache(2)
def _vg2(): x, y = grid(W, H); r = np.hypot((x - W / 2) / (W * .80), (y - H / 2) / (H * .66)); return (1 - .42 * smn(.45, 1.15, r)).astype(np.float32)
@nb.njit(parallel=True, fastmath=True, cache=True)
def _fin(a, g, v, k):
    h, w = a.shape[:2]; o = np.empty((h, w, 3), np.uint8)
    for j in nb.prange(h):
        for i in range(w):
            y = .3 * a[j, i, 0] + .59 * a[j, i, 1] + .11 * a[j, i, 2]; n = g[j, i, 0] * k * (.25 + 1.2 * math.sqrt(max(0.0, y)) * (1.05 - min(1.0, max(0.0, y)))) * (1.0 if y > .004 else .35)
            for c in range(3): o[j, i, c] = int(min(255.0, max(0.0, (a[j, i, c] * v[j, i] + n) * 255 + .5)))
    return o
def frame(n, fin=True):
    t = n / FPS; i = max(k for k in range(len(SL)) if T0[k] <= t + 1e-6); im = None
    for j in (i, i + 1):
        if j < len(SL) and j > 0 and SL[j]["tr"]:
            a, D, nm, k = window(j)
            if a <= t < a + D: im = trans.T[nm](slot(j - 1, t, n), slot(j, t, n), (t - a) / D, **k)
    if im is None: im = slot(i, t, n)
    return finish(im.astype(np.float32), t, n) if fin else im
def black_at(n): return sec(TL.BLACK[0]) * FPS - .5 <= n < sec(TL.BLACK[1]) * FPS - .5
def out(n): return np.zeros((H, W, 3), np.uint8) if black_at(n) else frame(n)
def chunk(q):
    import subprocess
    k, fr, path = q; t = time.time(); p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-vf", "scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int", "-c:v", "libx264", "-preset", "ultrafast", "-crf", os.environ.get("CRF", "7"), "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-g", "30", "-threads", "1", path + ".tmp.mkv"], stdin=subprocess.PIPE)
    for n in fr: p.stdin.write(out(n).tobytes())
    p.stdin.close(); assert p.wait() == 0; os.replace(path + ".tmp.mkv", path); return k, len(fr), time.time() - t
def wordy(n):
    """is any title on screen (or in the reflection of the first shot) at frame n?"""
    t = n / FPS
    if t < T0[1] + .02: return True
    for i, s in enumerate(SL):
        if s["ty"]:
            on = T0[i] + min(sec(s["b"] + max(0, y["at"])) - T0[i] for y in s["ty"]); a = window(i)[0] if s["tr"] and on <= T0[i] + .02 else on; nx = SL[i + 1] if i + 1 < len(SL) else None; w = window(i + 1) if nx and nx["tr"] else None
            if a - .03 <= t <= max(T1[i], w[0] + w[1] if w else 0) + .03: return True
    return False
def film(path, a=0, b=None, step=1, w=4, size=24):
    """finished chunks stay in <path>.parts, so a stopped render goes on where it was; REUSE=<other>.parts takes the chunks without titles from another render, ONLY=3,4 renders just those chunks again, NOJOIN=1 leaves the chunks unjoined"""
    import multiprocessing as mp, subprocess, shutil
    b = b or N; fr = list(range(a, b, step)); d = path + ".parts"; os.makedirs(d, exist_ok=True); J = [(k, fr[i:i + size], f"{d}/{k:04d}.mkv") for k, i in enumerate(range(0, len(fr), size))]; t = time.time(); done = 0; ru, only = os.environ.get("REUSE"), [int(q) for q in os.environ.get("ONLY", "").split(",") if q]
    for k, f, p in J:
        if ru and not any(wordy(n) for n in f): os.path.exists(p) and os.remove(p); os.link(f"{ru}/{k:04d}.mkv", p)
        if k in only and os.path.exists(p): os.remove(p)
    J2 = [j for j in J if not os.path.exists(j[2])]; print(f"@@ {len(J2)} of {len(J)} chunks to render", flush=True); fr = [n for j in J2 for n in j[1]]
    with mp.get_context("fork").Pool(w) as P:
        for k, m, s in P.imap_unordered(chunk, J2): done += m; print(f"@@ {done}/{len(fr)} frames, chunk {k} {s / m:.2f} s/frame, {time.time() - t:.0f} s", flush=True)
    open(f"{d}/list.txt", "w").write("".join(f"file '{os.path.abspath(j[2])}'\n" for j in J))
    if os.environ.get("NOJOIN"): print("@@ chunks ready in", d, f"{time.time() - t:.0f} s", flush=True); return   # encode.py reads the chunks directly: half the disk space
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", f"{d}/list.txt", "-c", "copy", path], check=True); print("@@ wrote", path, f"{time.time() - t:.0f} s", flush=True)
def sheet(path, fr, cols=10, h=480):
    L = []
    for n in fr:
        t = time.time(); im = cv2.resize(out(n), (h * 9 // 16, h), interpolation=cv2.INTER_AREA); i = max(k for k in range(len(SL)) if T0[k] <= n / FPS + 1e-6); im = im.copy(); cv2.putText(im, f"{n} b{np.interp(n / FPS, [sec(q) for q in range(TL.BEATS + 1)], range(TL.BEATS + 1)):.2f} {SL[i]['a'].get('n') or SL[i]['scene']}", (5, 14), cv2.FONT_HERSHEY_SIMPLEX, .36, (255, 255, 255), 1, cv2.LINE_AA); L.append(im); print(n, round(time.time() - t, 2), end=" ", flush=True)
    while len(L) % cols: L.append(np.zeros_like(L[0]))
    cv2.imwrite(path, np.concatenate([np.concatenate(L[i:i + cols], 1) for i in range(0, len(L), cols)])[..., ::-1], [1, 90]); print()
if __name__ == "__main__":
    c = sys.argv[1]
    if c == "sheet": sheet(sys.argv[2], [int(q) for q in sys.argv[3:]])
    if c == "film": film(sys.argv[2], *[int(q) for q in sys.argv[3:]])
    if c == "plate": # the last picture of the film, for the reflection in the first shot
        os.makedirs(f"{ROOT}/renders/cache", exist_ok=True)
        if SL[-1]["scene"] == "finale":
            q = SL[-1]; d = T1[-1] - T0[-1] - q["a"].get("loop", .46); dd = q["a"].get("total", T1[-1] - T0[-1]) - q["a"].get("loop", .46)
            def T(img, lay=None):
                for it in q["ty"] if TYPE else []:
                    at = sec(q["b"] + it["at"]) - T0[-1]
                    if (it["lay"] or "front") == (lay or "front") and not (it.get("to") and sec(q["b"] + it["to"]) - T0[-1] < d): draw_type(img, it, d - at, 9)
                return img
            np.save(f"{ROOT}/renders/cache/doomplate_{W}_{TYPE}.npy", scenes.hero(dd, dd, q["a"], T).astype(np.float16))
        else: im = frame(N - 1, False); np.save(f"{ROOT}/renders/cache/plate_{W}_{TYPE}.npy", srgb2lin(np.clip(im, 0, 1)).astype(np.float16))
        print("plate", W)
