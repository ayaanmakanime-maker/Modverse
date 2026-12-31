"""Checks a finished file: stream facts, full decode, black and frozen frames, flashes, loudness.   python src/qc.py output/FILE.mp4 [--json report.json]"""
import subprocess, json, sys, os, numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, f"{ROOT}/src")
def main(p):
    import timeline as TL
    r = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", p], capture_output=True, text=True, check=True).stdout); v = next(s for s in r["streams"] if s["codec_type"] == "video"); a = next((s for s in r["streams"] if s["codec_type"] == "audio"), None); o = dict(file=os.path.basename(p), size_mb=round(int(r["format"]["size"]) / 1e6, 1), duration=float(r["format"]["duration"]), video={k: v.get(k) for k in ("codec_name", "profile", "width", "height", "pix_fmt", "r_frame_rate", "color_space", "color_primaries", "color_transfer", "color_range", "nb_frames", "bit_rate")}, audio=a and {k: a.get(k) for k in ("codec_name", "sample_rate", "channels", "bit_rate")}); head = open(p, "rb").read(200000); o["faststart"] = 0 <= head.find(b"moov") < (head.find(b"mdat") if head.find(b"mdat") >= 0 else 1 << 30)
    w, h = 108, 192; e = subprocess.Popen(["ffmpeg", "-v", "error", "-i", p, "-vf", f"scale={w}:{h}:flags=area,format=rgb24", "-f", "rawvideo", "-"], stdout=subprocess.PIPE, stderr=subprocess.PIPE); F = np.frombuffer(e.stdout.read(), np.uint8).reshape(-1, h, w, 3); err = e.stderr.read().decode(); o["decode_errors"] = err.strip()[:400]; o["frames"] = len(F); lin = np.where(F / 255.0 <= .04045, F / 255.0 / 12.92, ((F / 255.0 + .055) / 1.055) ** 2.4) @ np.array([.2126, .7152, .0722]); fps = 60; m = lin.mean((1, 2)); bl = np.where(F.reshape(len(F), -1).max(1) < 20)[0]; runs = np.split(bl, np.where(np.diff(bl) > 1)[0] + 1) if len(bl) else []; o["black_runs"] = [[int(q[0]), int(q[-1])] for q in runs]; o["black_expected"] = [round(TL.sec(TL.BLACK[0]) * 60), round(TL.sec(TL.BLACK[1]) * 60) - 1]; df = np.abs(np.diff(F.astype(int), axis=0)).mean((1, 2, 3)); fz = np.where(df < .02)[0]; o["identical_neighbours_outside_black"] = [int(i) for i in fz if not any(q[0] <= i <= q[-1] for q in runs)][:20]
    # flashes, after the usual rule: a pair of opposing changes of at least 10 % in relative luminance (darker side under 0.8), over a quarter of the picture, at most three pairs in any second
    B = lin.reshape(len(lin), 16, 12, 9, 12).mean((2, 4)).reshape(len(lin), -1); ref = B[0].copy(); dirn = np.zeros(B.shape[1], int); ev = np.zeros((len(B), B.shape[1]), np.int8); ext = B[0].copy()
    for n in range(1, len(B)):
        up, dn = B[n] - ext >= .10, ext - B[n] >= .10; dark = np.minimum(B[n], ext) < .80; u = up & dark & (dirn <= 0); d = dn & dark & (dirn >= 0); ev[n][u] = 1; ev[n][d] = -1; dirn[u] = 1; dirn[d] = -1; ext = np.where(u | d, B[n], np.where(dirn > 0, np.maximum(ext, B[n]), np.where(dirn < 0, np.minimum(ext, B[n]), ext)))
    win = np.array([np.sum((np.abs(ev[n:n + fps]).sum(0) // 2) >= 4) / B.shape[1] for n in range(0, max(1, len(ev) - fps + 1), 3)]); o["flash_worst_share_of_picture_over_limit"] = round(float(win.max()), 3); o["flash_worst_at_s"] = round(float(win.argmax() * 3 / 60), 2); o["flash_ok"] = bool(win.max() < .25); o["flash_profile"] = [round(float(win[i:i + 20].max()), 2) for i in range(0, len(win), 20)]; k, last, tog = 0, 0, []
    while k < len(ev):   # second count: a quarter of the picture turning brighter (or darker) together, within three frames
        w3 = ev[k:k + 3]; up, dn = float((w3 > 0).any(0).mean()), float((w3 < 0).any(0).mean()); s_ = 1 if up >= dn else -1
        if max(up, dn) >= .25: tog += [(k, s_)] if s_ != last else []; last = s_; k += 3
        else: k += 1
    at = np.array([q[0] for q in tog] or [-99]); c = [int(((at >= n) & (at < n + fps)).sum()) for n in at]; o["flash_pairs_together_most_in_one_second"] = max(c) / 2 if tog else 0; o["flash_pairs_together_at_s"] = round(float(at[int(np.argmax(c))]) / 60, 2); o["flash_pairs_allowed"] = 3
    o["mean_light_per_second"] = [round(float(m[i:i + 60].mean()), 3) for i in range(0, len(m), 60)]
    if a:
        import soundfile as sf, pyloudnorm as py, io; from scipy.signal import resample_poly
        x, sr = sf.read(io.BytesIO(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "wav", "-c:a", "pcm_f32le", "-"], capture_output=True).stdout)); o["loudness_lufs"] = round(float(py.Meter(sr).integrated_loudness(x)), 2); o["true_peak_dbtp"] = round(float(20 * np.log10(np.abs(resample_poly(x, 4, 1, axis=0)).max() + 1e-9)), 2); s0 = int(TL.sec(TL.BLACK[0]) * sr) + 1200; o["silence_db"] = round(float(20 * np.log10(np.sqrt((x[s0:s0 + int(.16 * sr)] ** 2).mean()) + 1e-9)), 1)
    return o
if __name__ == "__main__":
    o = main(sys.argv[1]); print(json.dumps(o, indent=1))
    if "--json" in sys.argv: json.dump(o, open(sys.argv[sys.argv.index("--json") + 1], "w"), indent=1)
