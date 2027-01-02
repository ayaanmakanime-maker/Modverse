"""Technical check of a finished video on the real file. usage: qc.py <video.mp4> [captions.srt] [--seconds a b] [--size 1080x1920]     run with .venv-nx
container, codecs, length, fast start; every picture: black, frozen or missing; loudness, true peak, mono; caption times. Writes <video>_qc.json next to the video's name in docs/ and returns 1 if something is wrong."""
import sys, os, json, re, subprocess, numpy as np, cv2
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); A = sys.argv[1:]; p = A[0]; srt = next((a for a in A[1:] if a.endswith(".srt")), None); lo, hi = (float(A[A.index("--seconds") + 1]), float(A[A.index("--seconds") + 2])) if "--seconds" in A else (0, 1e9); size = A[A.index("--size") + 1] if "--size" in A else "1080x1920"; bad = []; o = {}
j = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", p])); v = next(s for s in j["streams"] if s["codec_type"] == "video"); a = next((s for s in j["streams"] if s["codec_type"] == "audio"), None); d = float(j["format"]["duration"])
o.update(file=os.path.basename(p), bytes=int(j["format"]["size"]), seconds=round(d, 3), picture=f"{v['width']}x{v['height']}", codec=f"{v['codec_name']} {v.get('profile')}", pixel=v["pix_fmt"], rate=v["r_frame_rate"], colour=v.get("color_space"), mbps=round(int(j["format"]["bit_rate"]) / 1e6, 2), sound=f"{a['codec_name']} {a['sample_rate']} Hz {a['channels']} channels" if a else None)
def need(ok, txt): bad.append(txt) if not ok else None
need(o["picture"] == size, "wrong picture size"); need(v["codec_name"] == "h264", "not H.264"); need(v["pix_fmt"] == "yuv420p", "not yuv420p"); need(v["r_frame_rate"] == "30/1", "not 30 pictures per second"); need(a and a["codec_name"] == "aac" and a["channels"] == 2, "sound is not AAC stereo"); need(lo <= d <= hi, "wrong length")
b = open(p, "rb").read(1 << 20); i, k = b.find(b"moov"), b.find(b"mdat"); o["fast_start"] = 0 < i < (k if k > 0 else 1 << 30); need(o["fast_start"], "no fast start")
c = cv2.VideoCapture(p); n = 0; last = None; black, same, run, best = [], [], 0, 0; lum = []
while True:
    ok, im = c.read()
    if not ok: break
    g = cv2.resize(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), (135, 240), interpolation=cv2.INTER_AREA).astype(np.float32); m = float(g.mean()); lum.append(m)
    if g.max() < 12: black.append(n)
    if last is not None and float(np.abs(g - last).max()) < .35: run += 1; same.append(n); best = max(best, run)
    else: run = 0
    last = g; n += 1
o.update(pictures=n, wanted=round(d * 30), black=len(black), black_at=[round(x / 30, 2) for x in black[:12]], unchanged=len(same), longest_unchanged=best, mean_brightness=round(float(np.mean(lum)), 1)); need(abs(n - d * 30) <= 2, "pictures are missing"); need(len(black) < 6, "black pictures"); need(best < 12, f"picture stands still for {best} frames")
if a:
    t = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-map", "0:a", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr; t = t[t.rfind("Summary"):]; I, L, P = (float(re.search(x, t).group(1)) for x in (r"I:\s+([-\d.]+)", r"LRA:\s+([-\d.]+)", r"Peak:\s+([-\d.]+)")); o.update(loudness_LUFS=I, range_LU=L, true_peak_dBTP=P); need(-15 <= I <= -13, "loudness is not near -14 LUFS"); need(P <= -.9, "true peak too high")
    x = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", p, "-map", "0:a", "-f", "f32le", "-"]), np.float32).reshape(-1, 2); mono = x.mean(1); o["mono_loss_dB"] = round(float(20 * np.log10(np.sqrt((mono ** 2).mean()) / np.sqrt((x ** 2).mean()))), 2); need(o["mono_loss_dB"] > -3, "sound disappears in mono"); o["sound_seconds"] = round(len(x) / int(a["sample_rate"]), 2); need(abs(o["sound_seconds"] - d) < .1, "sound and picture have different lengths")
if srt:
    s = lambda q: sum(float(z) * w for z, w in zip(q.replace(",", ".").split(":"), (3600, 60, 1))); T = [(s(x), s(y)) for x, y in re.findall(r"(\d\d:\d\d:\d\d,\d\d\d) --> (\d\d:\d\d:\d\d,\d\d\d)", open(srt, encoding="utf-8").read())]; o.update(captions=len(T), shortest_caption=round(min(y - x for x, y in T), 2)); need(all(x < y for x, y in T) and all(p_[1] <= q_[0] + .002 for p_, q_ in zip(T, T[1:])) and T[-1][1] <= d + .05, "caption times overlap or leave the film")
o["problems"] = bad; f = f"{R}/docs/qc_{os.path.splitext(os.path.basename(p))[0]}.json"; json.dump(o, open(f, "w"), indent=1); print(json.dumps(o, indent=1)); sys.exit(1 if bad else 0)
