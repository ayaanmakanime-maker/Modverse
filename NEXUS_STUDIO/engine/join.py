"""Joins the finished shots, lays the captions over them and writes the delivery files (two-pass H.264, AAC, 48 kHz).
called by make.py join; or: join.py test <t1,t2,..> <out.jpg>   caption look on finished shots
                            join.py sound <video.mp4> <mix.wav>  gives a finished video a new sound, the picture is copied untouched"""
import os, sys, json, shutil, subprocess, functools, tempfile, time, numpy as np, skia
from stage import text, text_w, face
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SIZE, LEAD, Y1, Y2 = 60, 74, 1440, 1477                                # text size, line distance, first baseline of two lines, baseline of a single line
RED8, WHT8 = skia.Color(255, 62, 70), skia.Color(250, 250, 252)
def runs(line):
    """'we're *still here*' -> [(text, red?)]"""
    o = []; red = False
    for p in line.split("*"):
        if p: o.append((p, red))
        red = not red
    return o
@functools.lru_cache(40)
def card(tx, W=1080, H=1920, dark=138):
    """premultiplied picture of one caption card: very soft dark bed without visible edges, shadows that follow the letters, text; returns (top row, rgba float)"""
    L = tx.replace("'", "\u2019").split("/"); k = W / 1080; y0 = 1290; h = 330; s = skia.Surface(W, int(h * k)); c = s.getCanvas(); c.clear(0); c.scale(k, k); c.translate(0, -y0); ws = [sum(text_w(a, SIZE, "I", 700, 100, -.005) for a, _ in runs(l)) for l in L]; ys = [Y1 + LEAD * i for i in range(len(L))] if len(L) == 2 else [Y2]; m = max(ws)
    bed = skia.Paint(AntiAlias=True, Color=skia.Color(4, 5, 9, int(dark * (.74 + .15 * (dark - 138) / 84))), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 36)); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(540 - m / 2 - 8, ys[0] - 47, 540 + m / 2 + 8, ys[-1] + 15), 42, 42), bed)
    for sh in ((14, 255), (5, 225), None):                                                                                   # wide shadow, close shadow, letters
        for l, w, y in zip(L, ws, ys):
            x = 540 - w / 2
            for a, red in runs(l): p = skia.Paint(AntiAlias=True, Color=skia.Color(2, 3, 6, sh[1]), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, sh[0])) if sh else skia.Paint(AntiAlias=True, Color=RED8 if red else WHT8); text(c, a, x, y + (2 if sh else 0), SIZE, "I", 700, 100, -.005, paint=p); x += text_w(a, SIZE, "I", 700, 100, -.005)
    a = np.array(s.makeImageSnapshot().convert(colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType)); return int(y0 * k), a.astype(np.float32)
def behind(c, im):
    """how dark the soft bed has to be: more over a bright or restless part of the picture, and behind red words on red cloth; follows slowly, so that nothing flickers"""
    k = im.shape[1] / 1080; w = 26 * max(len(l.replace("*", "")) for l in c["text"].split("/")) / 2 + 20; r = im[int(1385 * k):int(1535 * k):3, int((540 - min(w, 470)) * k):int((540 + min(w, 470)) * k):3].astype(np.float32); g = r @ np.float32([.30, .55, .15]); rd = np.maximum(r[..., 0] - r[..., 1:].max(2), 0); b = float(np.clip(max((np.percentile(g, 92) - 60) / 110, (np.percentile(rd, 75) - 30) / 70 if "*" in c["text"] else 0), 0, 1)); c["_b"] = b if "_b" not in c else c["_b"] + .10 * (b - c["_b"]); return int(round((138 + 84 * c["_b"]) / 6)) * 6
def lay(im, caps, t):
    """draws the caption of this moment: fades in within four frames, rises a few pixels once, then stands still"""
    for c in caps:
        if c["a"] - .001 <= t < c["b"]:
            e = min(1, (t - c["a"]) / .12 + .25); e = e * e * (3 - 2 * e); f = min(1, (c["b"] - t) / .08) if c.get("gap", True) else 1.0; y, a = card(c["text"], im.shape[1], im.shape[0], behind(c, im)); y += int(round((1 - e) * 10 * im.shape[1] / 1080)); v = e * max(f, 0); h = a.shape[0]; r = im[y:y + h].astype(np.float32); im = im.copy(); im[y:y + h] = np.clip(r * (1 - a[..., 3:] / 255 * v) + a[..., :3] * v + .5, 0, 255).astype(np.uint8); break
    return im
def load(path="scripts/captions.json"):
    """caption cards of this film; a relative path starts in the project folder"""
    c = json.load(open(path if os.path.isabs(path) else os.path.join(R, path)))
    for p, q in zip(c, c[1:]): p["gap"] = q["a"] - p["b"] > .01
    return c
def reader(path, W, H): return subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "rgb24", "-vf", "scale=in_color_matrix=bt709:in_range=tv:out_range=pc", "-"], stdout=subprocess.PIPE, bufsize=W * H * 3 * 4)
def size(path): return tuple(int(v) for v in subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height", "-of", "csv=p=0", path], text=True).strip().split(",")[:2])
def stream(SH, N, frames, OUT, caps):
    """yields every picture of the film in order; stops with an error if a frame is missing"""
    n = 0; st = int(os.environ.get("STEP", 1))                                                     # the rough cut has every third picture: each one is shown three times
    for s in SH:
        fr = frames(s); p = f"{OUT}/{s[0]}.mkv"
        if not len(fr): continue
        W, H = size(p); x = reader(p, W, H)
        for i in fr:
            b = x.stdout.read(W * H * 3); assert len(b) == W * H * 3, f"{s[0]}: picture {i} is missing"; assert i == n, (s[0], i, n); im = np.frombuffer(b, np.uint8).reshape(H, W, 3); im = lay(im, caps, i / 30) if caps else im
            for _ in range(min(st, N - n)): yield im; n += 1
        assert not x.stdout.read(1), f"{s[0]} has too many pictures"; x.wait()
    assert n == N, (n, N)
def encode(wav, d, top=-1.1):
    """AAC lifts single peaks by up to 1.5 dB. This encodes, measures the encoded sound, lowers only the moments that are too loud, and repeats; returns the folder with out.m4a"""
    import soundfile as sf; from scipy.signal import resample_poly
    t = tempfile.mkdtemp(prefix="nexus_aac_"); x, sr = sf.read(wav, always_2d=True); x = x[:int(round(d * sr))]; h = sr // 100; cut = np.zeros(len(x) // h + 1); W = np.hanning(15); W /= W.sum()
    for k in range(8):
        sf.write(t + "/in.wav", x * 10 ** (-np.interp(np.arange(len(x)), np.arange(len(cut)) * h + h / 2, cut) / 20)[:, None], sr, subtype="PCM_24"); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", t + "/in.wav", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2", t + "/out.m4a"], check=True)
        y = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", t + "/out.m4a", "-f", "f32le", "-ac", "2", "-ar", str(sr), "-"]), np.float32).reshape(-1, 2); u = np.abs(resample_poly(y, 4, 1, axis=0)).max(1); n = len(u) // (4 * h); over = 20 * np.log10(u[:n * 4 * h].reshape(n, 4 * h).max(1) + 1e-9) - top
        if over.max() <= 0: break
        need = np.where(over > 0, over + .15, 0); need = np.array([need[max(i - 7, 0):i + 8].max() for i in range(n)]); need = np.convolve(need, W, "same"); cut[:n] += need[:len(cut)]
    print(f"sound: true peak {over.max() + top:.2f} dBTP after AAC, {k} corrections, at most {cut.max():.1f} dB", flush=True); return t
def mux(video, wav, out):
    """finished picture + sound -> delivery file with fast start"""
    d = float(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=duration", "-of", "csv=p=0", video], text=True).strip().split(",")[0]); t = encode(wav, d); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-i", t + "/out.m4a", "-map", "0:v", "-map", "1:a", "-c", "copy", "-t", f"{d:.4f}", "-movflags", "+faststart", out], check=True); shutil.rmtree(t, ignore_errors=True)
def main(SH, N, frames, OUT, out, caps="scripts/captions.json", audio="audio/work/master.wav", mbps="10", preset="slow", step="1"):
    c = load(caps) if caps not in ("none", "-") else None; W, H = size(f"{OUT}/{SH[0][0]}.mkv"); raw = ["-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-"]; vf = ["-vf", "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p"]; col = ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]; log = os.path.join(tempfile.mkdtemp(prefix="nexus_x264_"), "pass"); v = ["-c:v", "libx264", "-preset", preset, "-profile:v", "high", "-level", "4.2", "-b:v", f"{mbps}M", "-maxrate", f"{float(mbps) * 1.9:.2f}M", "-bufsize", f"{float(mbps) * 3:.2f}M", "-g", "60", "-bf", "3", "-x264-params", "aq-mode=3:aq-strength=0.9:deblock=-1,-1:psy-rd=1.0,0.12"]; c0 = time.time(); N_ = N
    for ps in (1, 2):
        end = ["-pass", str(ps), "-passlogfile", log, "-an", *(["-f", "null", "/dev/null"] if ps == 1 else ["-t", f"{N_ / 30:.4f}", out + ".part.mp4"])]
        x = subprocess.Popen(["ffmpeg", "-v", "error", "-y", *raw, *vf, *v, *col, *end], stdin=subprocess.PIPE)
        for im in stream(SH, N, frames, OUT, c): x.stdin.write(np.ascontiguousarray(im).tobytes())
        x.stdin.close(); assert x.wait() == 0; print(out, "pass", ps, f"{(time.time() - c0) / 60:.1f} min", flush=True)
    mux(out + ".part.mp4", audio, out); os.remove(out + ".part.mp4"); shutil.rmtree(os.path.dirname(log), ignore_errors=True)
if __name__ == "__main__" and sys.argv[1] == "sound": mux(sys.argv[2], sys.argv[3], sys.argv[2] + ".part.mp4"); os.replace(sys.argv[2] + ".part.mp4", sys.argv[2])
if __name__ == "__main__" and sys.argv[1] == "test":
    import cv2; c = load(); o = []
    for t in sys.argv[2].split(","): im = np.full((1920, 1080, 3), (70, 30, 34), np.uint8); im[::40] = 120; o.append(lay(im, c, float(t))[1250:1700])
    cv2.imwrite(sys.argv[3], np.hstack(o)[..., ::-1])
