"""Renders the film shot by shot and joins it. Every shot is its own file, so a repaired shot is the only thing that has to be computed again.
usage: make.py shots <names|all> [scale] [worker workers]   -> renders/shots/<name>.mkv (clean picture, no captions)
       make.py patch <name> <from> <to> [<from> <to> ...] [scale]   computes only these film seconds of a finished scene again
       make.py sheet <out.jpg> <scale> <t1,t2,...|every:N[:a:b]>    contact sheet with times
       make.py cuts <out.jpg> [scale]                        last and first frame of every cut
       make.py join <out.mp4> [captions.json] [audio.wav] [mbps]   final file (two-pass H.264)"""
import sys, os, time, json, math, subprocess, importlib; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2; cv2.setNumThreads(1)
import film as F; from film import *; import look
CH = os.environ.get("CHAPTERS", "ch0 ch1 ch2 ch3 ch4 ch5 ch6").split()
for c_ in CH: importlib.import_module(c_)
SH = sorted(F.SHOTS, key=lambda s: s[1]); N = int(round(END * FPS)); OUT = os.environ.get("SHOTS", R + "/renders/shots")
STEP = int(os.environ.get("STEP", 1))                                                            # animatic: only every n-th picture
def frames(s): return range(-(-int(math.ceil(s[1] * FPS - 1e-6)) // STEP) * STEP, min(N, int(math.ceil(s[2] * FPS - 1e-6))), STEP)
# shots with very fast graphics: several moments inside one frame are averaged (real motion blur); (from, to) in film seconds, samples
def fast(t):
    for a, b, n in FAST:
        if a <= t <= b: return n
    return 1
if CH[0] != "ch0": FAST = []                                                                     # another episode
else:
    import acts as AC
    FAST = [(AC.PUSH, AC.LET, 3), (AC.LET, AC.T3, 8), (AC.T3, AC.T3 + 1.3, 6), (AC.T4 - .70, AC.T4, 7), (AC.HIT - .05, AC.HIT + .75, 5), (AC.T26 + 3.6, AC.T26 + 5.6, 5), (AC.T28, AC.T28 + 1.6, 4)]
def picture(s, n, q):
    t = n / FPS; k = fast(t)
    if k == 1: A = s[3](t, q)
    else: A = sum(s[3](min(max(t + (i + .5) / k * .5 / FPS, s[1]), s[2] - 1e-4), q).astype(np.float32) for i in range(k)) / k
    return A
def render(s, q, p=None, fr=None):
    os.makedirs(OUT, exist_ok=True); W_, H_ = int(round(1080 * q)) // 2 * 2, int(round(1920 * q)) // 2 * 2; p = p or f"{OUT}/{s[0]}.mkv"; c0 = time.time(); fr = frames(s) if fr is None else fr
    if not len(fr): return
    x = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W_}x{H_}", "-r", f"{30 / STEP:g}", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", os.environ.get("CRF", "9"), "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", p + ".part.mkv"], stdin=subprocess.PIPE)
    for n in fr:
        im = finish(picture(s, n, q), n); im = im[:H_, :W_]
        if im.shape[:2] != (H_, W_): im = cv2.resize(im, (W_, H_))
        x.stdin.write(np.ascontiguousarray(im).tobytes())
    x.stdin.close(); assert x.wait() == 0; os.replace(p + ".part.mkv", p); print(s[0], len(fr), "frames", f"{(time.time() - c0) / len(fr):.2f} s each", time.strftime("%H:%M"), flush=True)
def patch(s, q, spans):
    """computes only the film seconds (a, b), (c, d) ... of a finished scene again and puts them into its file, picture for picture"""
    fr = list(frames(s)); new = [n for n in fr if any(a - 1e-6 <= n / FPS <= b + 1e-6 for a, b in spans)]; p, t = f"{OUT}/{s[0]}.mkv", f"{OUT}/{s[0]}.new.mkv"; render(s, q, t, new); W, H = int(round(1080 * q)) // 2 * 2, int(round(1920 * q)) // 2 * 2; z = W * H * 3 // 2
    rd = lambda f: subprocess.Popen(["ffmpeg", "-v", "error", "-i", f, "-f", "rawvideo", "-pix_fmt", "yuv420p", "-fps_mode", "passthrough", "-"], stdout=subprocess.PIPE, bufsize=z * 2)
    A, B = rd(p), rd(t); C = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "8", "-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", p + ".part.mkv"], stdin=subprocess.PIPE)
    for n in fr:
        b = A.stdout.read(z); assert len(b) == z, f"{s[0]}: picture {n} is missing"
        if n in new: b = B.stdout.read(z); assert len(b) == z, f"{s[0]}: new picture {n} is missing"
        C.stdin.write(b)
    assert not A.stdout.read(1) and not B.stdout.read(1), f"{s[0]}: too many pictures"; C.stdin.close(); assert C.wait() == 0; os.replace(p + ".part.mkv", p); os.remove(t); print(s[0], "repaired", len(new), "of", len(fr), "frames", flush=True)
def one(t, q):
    s = [s for s in SH if s[1] <= t < s[2]][-1]; im = finish(picture(s, int(round(t * FPS)), q), int(round(t * FPS))).copy(); cv2.putText(im, f"{s[0]} {t:.2f}", (5, im.shape[0] - 6), 0, .42, (90, 255, 120), 1); return im
def grid(ims, k, out): ims = ims + [np.zeros_like(ims[0])] * (-len(ims) % k); cv2.imwrite(out, np.vstack([np.hstack(ims[i:i + k]) for i in range(0, len(ims), k)])[..., ::-1], [1, 88])
if __name__ == "__main__":
    m = sys.argv[1]
    if m == "shots":
        L = SH if sys.argv[2] == "all" else [s for s in SH if s[0] in sys.argv[2].split(",")]; q = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0; w, ws = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (0, 1)
        if ws > 1:                                                                               # the longest shots first, shared out evenly
            b = [0] * ws; mine = []
            for s in sorted(L, key=lambda s: -len(frames(s))): i = int(np.argmin(b)); b[i] += len(frames(s)); mine += [s] if i == w else []
            L = mine
        for s in L:
            if os.environ.get("KEEP") and os.path.exists(f"{OUT}/{s[0]}.mkv"): continue
            render(s, q)
    elif m == "patch": v = [float(x) for x in sys.argv[3:]]; patch(next(s for s in SH if s[0] == sys.argv[2]), v.pop() if len(v) % 2 else 1.0, list(zip(v[::2], v[1::2])))
    elif m == "sheet":
        q = float(sys.argv[3]); a = sys.argv[4]
        if a.startswith("every:"): v = a.split(":"); T_ = np.arange(float(v[2]) if len(v) > 2 else 0, float(v[3]) if len(v) > 3 else END - .03, float(v[1]))
        else: T_ = [float(x) for x in a.split(",")]
        ims = [one(t, q) for t in T_]; grid(ims, int(os.environ.get("COLS", max(1, int(1900 / ims[0].shape[1])))), sys.argv[2])
    elif m == "cuts":
        q = float(sys.argv[3]) if len(sys.argv) > 3 else .2; ims = []
        i0, i1 = [int(v) for v in sys.argv[4].split(":")] if len(sys.argv) > 4 else (0, 999)                # only the cuts i0 .. i1, so that several processes can share the work
        for a, b in list(zip(SH, SH[1:]))[i0:i1]: f = frames(b)[0]; ims += [one((f - 1) / FPS, q), one(f / FPS + 1e-5, q)]
        grid(ims, 10, sys.argv[2])
    elif m == "join": import join; join.main(SH, N, frames, OUT, *sys.argv[2:])
