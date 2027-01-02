"""Joins the finished shots of version 2: transitions, captions, two-pass H.264 and the sound. The pieces come from shots2.py shots (v2/renders/shots/<name>/<first picture>.mkv).
usage: join2.py film <out.mp4> [mbps] [master.wav]  |  review <out.mp4>  (quick copy to look at)  |  tr <shot> <out.jpg>  (the pictures around the cut into this shot)  |  check  (are all pieces there?)
A transition only bends the last and the first pictures of two neighbours, so nothing is held or lost. kinds: whip (l r u d), push, pull, flash, dip, glitch"""
import sys, os, json, math, time, subprocess, shutil, tempfile, numpy as np, cv2; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H_); sys.path.append(os.path.join(H_, "..", "..", "engine"))
from words import END; from cues import T0, T1; V2 = os.path.abspath(H_ + "/.."); D = os.environ.get("SHOTS", V2 + "/renders/shots"); cv2.setNumThreads(2); FPS = 30
ORDER = sorted(T0, key=T0.get); F0 = {n: int(round(T0[n] * FPS)) for n in ORDER}; NALL = int(round(END * FPS)); F1 = {a: F0[b] for a, b in zip(ORDER, ORDER[1:])}; F1[ORDER[-1]] = NALL
# ------------------------------------------------ into this shot: (kind, pictures before the cut, pictures after the cut)
TR = {"S03": ("push", 2, 3), "S05": ("dip", 5, 6), "S05b": ("whip r", 5, 6), "S06": ("whip l", 5, 6), "S06b": ("push", 4, 5), "S07": ("pull", 4, 6), "S08": ("whip u", 5, 6), "S08c": ("push", 2, 3), "S09": ("flash", 4, 3), "S10": ("push", 5, 6), "S10b": ("flash", 2, 4), "S11": ("glitch", 3, 4), "S12": ("whip r", 4, 5),
 "S13": ("push", 5, 6), "S14": ("whip u", 5, 6), "S15": ("glitch", 4, 5), "S16": ("whip d", 5, 6), "S16b": ("flash", 2, 4), "S17": ("pull", 5, 6), "S18": ("whip r", 5, 6), "S18c": ("push", 2, 4), "S19": ("whip u", 5, 6), "S19b": ("flash", 5, 5), "S20": ("whip d", 5, 6), "S20b": ("push", 3, 4), "S20c": ("whip l", 4, 5), "S21": ("dip", 7, 9),
 "S22": ("dip", 5, 6), "S23": ("dip", 3, 5), "S24": ("dip", 4, 5), "S25": ("dip", 5, 7), "S25b": ("dip", 3, 5), "S26": ("dip", 5, 7), "S27": ("dip", 4, 6)}
def shift(A, dx, dy, k):
    """moves the picture with the real blur of a fast pan; the edges are mirrored"""
    h, w = A.shape[:2]; M = np.float32([[1, 0, dx * w], [0, 1, dy * h]]); B = cv2.warpAffine(A, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101); n = max(1, int(abs(k) * (w if dx or not dy else h))) | 1
    for m in (n, max(1, n // 2) | 1): B = cv2.blur(B, (m, 1) if not dy else (1, m), borderType=cv2.BORDER_REFLECT_101) if m > 1 else B
    return B
def zoom(A, s0, s1, n=9):
    """pushes into the picture between two sizes while the shutter is open; drawn in a fine and a wide round, so that no single copies can be seen"""
    h, w = A.shape[:2]; n = m = int(np.clip(math.ceil(math.sqrt(abs(s1 - s0) * h * .55 / 1.8)), 2, 17)); d = math.log(s1 / s0) / n                 # equal ratios: the two rounds join without gaps
    def go(P, r): o = np.zeros(P.shape, np.float32); [cv2.accumulate(cv2.warpAffine(P, np.float32([[s, 0, w / 2 * (1 - s)], [0, s, h * .46 * (1 - s)]]), (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101), o) for s in r]; return o / len(r)
    A = A.astype(np.float32); A = go(A, [math.exp(d * ((i + .5) / m - .5)) for i in range(m)]) if m > 1 else A
    return go(A, [s0 * math.exp(d * (i + .5)) for i in range(n)])
def bend(A, kind, u, side):
    """u 0..1: how close to the cut; side -1 before, +1 after"""
    A = A.astype(np.float32); e = u * u; kd = kind.split()
    if kd[0] == "whip":
        dx, dy = dict(l=(1, 0), r=(-1, 0), u=(0, 1), d=(0, -1))[kd[1]]; m = (.62 if dx else .46) * u ** 2.4; return shift(A, -side * dx * m, -side * dy * m, .34 * e) * (1 + .10 * e)
    if kind in ("push", "pull"): d = (1 if kind == "push" else -1) * (-side); a = e * .34; s = 1 + a if d > 0 else 1 - a * .55; v = .16 * u; return zoom(A, s - v * .5 * d, s + v * .5 * d)
    if kind == "flash": g = float(u ** 1.6); l = cv2.GaussianBlur(cv2.resize(A, None, fx=.125, fy=.125, interpolation=cv2.INTER_AREA), (0, 0), 9); l = cv2.resize(l, (A.shape[1], A.shape[0])); return A * (1 + 1.1 * g) + l * .9 * g + np.float32([255, 236, 224]) * .42 * g * g
    if kind == "dip": return A * (1 - .97 * u ** 1.25)
    if kind == "glitch":
        r = np.random.default_rng(int(u * 997) + (side > 0) * 50); B = A.copy(); w = A.shape[1]; n = int(26 * u * w / 1080) + 1; B[..., 0] = np.roll(A[..., 0], n * 2, 1); B[..., 2] = np.roll(A[..., 2], -n * 2, 1)
        for _ in range(int(3 + 13 * u)): y = int(r.integers(0, A.shape[0] - 8)); hh = int(r.integers(6, int(20 + 130 * u) * w // 1080 + 8)); B[y:y + hh] = np.roll(B[y:y + hh], int(r.normal(0, 150 * u) * w / 1080), 1)
        return B * (1 + .25 * u * (r.random() > .5))
    return A
def joint(i, im):
    """the picture number i of the film with the transition that touches it"""
    k = max(j for j, n in enumerate(ORDER) if F0[n] <= i); n = ORDER[k]; nx = ORDER[k + 1] if k + 1 < len(ORDER) else None; out = None
    if n in TR: kd, _, m = TR[n]; d = i - F0[n]; out = bend(im, kd, 1 - (d + .5) / m, 1) if d < m else None
    if out is None and nx in TR: kd, m, _ = TR[nx]; d = F0[nx] - 1 - i; out = bend(im, kd, 1 - (d + .5) / m, -1) if d < m else None
    return im if out is None else np.clip(out + .5, 0, 255).astype(np.uint8)
def size(p): return tuple(int(v) for v in subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height", "-of", "csv=p=0", p], text=True).strip().split(",")[:2])
def piece(p, W, H):
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "rawvideo", "-pix_fmt", "rgb24", "-vf", "scale=in_color_matrix=bt709:in_range=tv:out_range=pc", "-"], capture_output=True, check=True).stdout; return np.frombuffer(b, np.uint8).reshape(-1, H, W, 3)
def pieces(n): return [f"{D}/{n}/{k:05d}.mkv" for k in range(0, F1[n] - F0[n], 30)]
def check(): bad = [p for n in ORDER for p in pieces(n) if not os.path.exists(p)]; print(len(bad), "pieces missing", bad[:12]); return not bad
def stream(caps=True, only=None):
    import captions2 as C; i = 0
    for n in ORDER:
        P_ = pieces(n); W, H = size(P_[0]); j = F0[n]; assert j == i, (n, i, j)
        for p in P_:
            A = piece(p, W, H)
            for im in A: im = joint(i, im); im = C.lay(im, i / FPS + 1e-6) if caps else im; yield im; i += 1
        assert i == F1[n], (n, "pictures", i - F0[n], "wanted", F1[n] - F0[n])
    assert i == NALL
def film(out, mbps="11", wav=None, preset="slow", caps=True):
    import join as J1; wav = wav or V2 + "/audio/master.wav"; assert check(); W, H = size(pieces("S01")[0]); raw = ["-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-"]; col = ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]; tmp = tempfile.mkdtemp(prefix="nexus2_x264_"); c0 = time.time()
    v = ["-c:v", "libx264", "-preset", preset, "-profile:v", "high", "-level", "4.2", "-b:v", f"{mbps}M", "-maxrate", f"{float(mbps) * 1.9:.2f}M", "-bufsize", f"{float(mbps) * 3:.2f}M", "-g", "60", "-bf", "3", "-x264-params", "aq-mode=3:aq-strength=0.9:deblock=-1,-1:psy-rd=1.0,0.12"]
    for ps in (1, 2):
        end = ["-pass", str(ps), "-passlogfile", tmp + "/pass", "-an", *(["-f", "null", "/dev/null"] if ps == 1 else ["-t", f"{NALL / 30:.4f}", out + ".part.mp4"])]; x = subprocess.Popen(["ffmpeg", "-v", "error", "-y", *raw, "-vf", "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p", *v, *col, *end], stdin=subprocess.PIPE)
        for im in stream(caps): x.stdin.write(np.ascontiguousarray(im).tobytes())
        x.stdin.close(); assert x.wait() == 0; print("pass", ps, f"{(time.time() - c0) / 60:.1f} min", flush=True)
    J1.mux(out + ".part.mp4", wav, out); os.remove(out + ".part.mp4"); shutil.rmtree(tmp, ignore_errors=True); print(out, os.path.getsize(out) // 1000000, "MB")
def review(out, wav=None, crf="16"):
    """a quick copy of the whole film in one pass, to look at and to measure"""
    import join as J1; wav = wav or V2 + "/audio/master.wav"; assert check(); W, H = size(pieces("S01")[0]); c0 = time.time(); x = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", str(crf), "-profile:v", "high", "-level", "4.2", "-g", "60", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-t", f"{NALL / 30:.4f}", out + ".part.mp4"], stdin=subprocess.PIPE)
    for im in stream(True): x.stdin.write(np.ascontiguousarray(im).tobytes())
    x.stdin.close(); assert x.wait() == 0; J1.mux(out + ".part.mp4", wav, out); os.remove(out + ".part.mp4"); print(out, os.path.getsize(out) // 1000000, "MB", f"{(time.time() - c0) / 60:.1f} min")
def demo(kind, a, b, out):
    """how a transition looks between two still pictures (for checking)"""
    A, B = [cv2.imread(x)[..., ::-1] for x in (a, b)]; m = 5; o = [bend(A, kind, (i + .5) / m, -1) for i in range(m)] + [bend(B, kind, 1 - (i + .5) / 6, 1) for i in range(6)]; return np.hstack([np.clip(x, 0, 255).astype(np.uint8) for x in o])
if __name__ == "__main__":
    m = sys.argv[1]
    if m == "check": check()
    elif m == "film": film(*sys.argv[2:])
    elif m == "review": review(*sys.argv[2:])
    elif m == "tr":
        n = sys.argv[2]; i0, o = F0[n], []; k = ORDER.index(n); pv = ORDER[k - 1]
        for i in range(i0 - 6, i0 + 7): s_ = pv if i < i0 else n; j = i - F0[s_]; A = piece(f"{D}/{s_}/{j // 30 * 30:05d}.mkv", *size(pieces(s_)[0]))[j % 30]; o.append(cv2.resize(joint(i, A), (216, 384), interpolation=cv2.INTER_AREA))
        cv2.imwrite(sys.argv[3], np.hstack(o)[..., ::-1])
    elif m == "demo": cv2.imwrite(sys.argv[2], np.vstack([demo(k, *sys.argv[3:5], None) for k in ("whip r", "whip u", "push", "pull", "flash", "dip", "glitch")])[..., ::-1])
