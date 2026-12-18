#!/usr/bin/env python3
"""
Assembles and validates the deliverables from the rendered (silent) picture and the mastered score.
  exports/work/reel_video.mp4      0-659  (Reel composition, picture only)
  exports/work/endcard_video.mp4   660-809 (Extended composition, picture only)
  [exports/work/landscape_video.mp4]
Outputs: exports/Nirmaan27_Cinematic_Reel.mp4, Nirmaan27_Registration_Extended.mp4, [Nirmaan27_Landscape.mp4],
Nirmaan27_Cover.png, Nirmaan27_ContactSheet.png, previews/qa/*.png, exports/QA_RESULTS.json
"""
import json, re, subprocess, sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
CFG = json.loads((ROOT / "config/nirmaan27.json").read_text())
EXP, WORK, QA = ROOT / "exports", ROOT / "exports/work", ROOT / "previews/qa"
QA.mkdir(parents=True, exist_ok=True)
URL = CFG["event"]["registrationUrl"]
FPS = CFG["video"]["fps"]


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"FAILED {' '.join(map(str, cmd))}\n{r.stderr[-2000:]}")
    return r.stdout + r.stderr


DELIVERY = ["-c:v", "libx264", "-preset", "slow", "-crf", str(CFG["export"]["deliveryCrf"]), "-maxrate", CFG["export"]["maxrate"], "-bufsize", CFG["export"]["bufsize"],
            "-pix_fmt", "yuv420p", "-profile:v", "high", "-x264-params", "colorprim=bt709:transfer=bt709:colormatrix=bt709"]


def picture(segments, out: Path):
    """Frame-accurate splice of rendered segments [(file, first_frame, last_frame_inclusive)], encoded for delivery."""
    ins, fc = [], []
    for k, (f, a, b) in enumerate(segments):
        ins += ["-i", str(f)]
        fc.append(f"[{k}:v]trim=start_frame={a}:end_frame={b + 1},setpts=PTS-STARTPTS[s{k}]")
    fc.append("".join(f"[s{k}]" for k in range(len(segments))) + f"concat=n={len(segments)}:v=1:a=0[v]")
    run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *ins, "-filter_complex", ";".join(fc), "-map", "[v]", "-r", str(FPS), *DELIVERY, str(out)])
    return out


def mux(video: Path, audio: Path, out: Path, dur: float):
    """Mux picture + mastered score as AAC. AAC can overshoot the master's true peak, so the encoded file is measured and,
    if needed, re-encoded through a slightly lower true-peak limiter (peaks only; loudness is unchanged)."""
    limit_db = None
    for _ in range(6):
        af = ["-af", f"alimiter=limit={10 ** (limit_db / 20):.4f}:attack=1:release=60:level=false"] if limit_db is not None else []
        run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(video), "-i", str(audio), "-map", "0:v:0", "-map", "1:a:0",
             "-c:v", "copy", *af, "-c:a", "aac", "-b:a", CFG["export"]["audioBitrate"], "-ar", "48000", "-ac", "2", "-t", f"{dur:.3f}",
             "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-movflags", "+faststart", str(out)])
        tp = ebur(out)["true_peak_dbtp"]
        if tp <= CFG["audio"]["truePeakMax"] - 0.2:
            return
        limit_db = (limit_db if limit_db is not None else -2.0) - (tp - (CFG["audio"]["truePeakMax"] - 0.3)) - 0.3


def probe(p: Path):
    j = json.loads(run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(p)]))
    v = next(s for s in j["streams"] if s["codec_type"] == "video")
    a = next((s for s in j["streams"] if s["codec_type"] == "audio"), {})
    nb = int(run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", str(p)]).strip())
    head = p.read_bytes()[:4096]
    return {"codec": v["codec_name"], "profile": v.get("profile"), "pix_fmt": v["pix_fmt"], "width": v["width"], "height": v["height"],
            "fps": v["r_frame_rate"], "frames": nb, "duration_s": float(j["format"]["duration"]), "color_space": v.get("color_space"),
            "color_primaries": v.get("color_primaries"), "color_transfer": v.get("color_transfer"), "audio_codec": a.get("codec_name"),
            "audio_rate": a.get("sample_rate"), "audio_channels": a.get("channels"), "audio_bitrate": a.get("bit_rate"),
            "faststart_moov_before_mdat": head.find(b"moov") != -1 and (head.find(b"mdat") == -1 or head.find(b"moov") < head.find(b"mdat")),
            "size_mb": round(p.stat().st_size / 1e6, 2)}


def ebur(p: Path):
    s = run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(p), "-af", "ebur128=peak=true", "-f", "null", "-"])
    s = s[s.rfind("Summary:"):]
    g = lambda k: float(re.search(rf"{k}:\s+(-?[\d.]+)", s).group(1))
    return {"integrated_lufs": g("I"), "true_peak_dbtp": g("Peak"), "lra_lu": g("LRA")}


def frame_at(p: Path, t: float, out: Path):
    run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-ss", f"{t:.3f}", "-i", str(p), "-frames:v", "1", str(out)])
    return out


def plays(p: Path):
    """Full decode of every frame and audio sample: proves the file plays end to end without errors."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-f", "null", "-"], capture_output=True, text=True)
    return r.returncode == 0 and not r.stderr.strip()


def blacks(p: Path):
    s = run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(p), "-vf", "blackdetect=d=0.1:pix_th=0.06", "-an", "-f", "null", "-"])
    return [(float(a), float(b)) for a, b in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", s)]


def contact_sheet(p: Path, times, out: Path, cols=7, label=""):
    ims = [Image.open(frame_at(p, t, QA / f"cs_{t:05.2f}.png")).convert("RGB") for t in times]
    w = 300; h = int(ims[0].height * w / ims[0].width); pad = 34
    rows = (len(ims) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * w + (cols + 1) * 12, rows * (h + pad) + 12 + 60), (10, 6, 18))
    d = ImageDraw.Draw(sheet)
    try:
        f1 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)
        f2 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
    except OSError:
        f1 = f2 = ImageFont.load_default()
    d.text((12, 18), label, fill=(244, 212, 154), font=f1)
    for k, (im, t) in enumerate(zip(ims, times)):
        x = 12 + (k % cols) * (w + 12); y = 60 + (k // cols) * (h + pad)
        d.text((x, y + 6), f"{t:.1f} s  (frame {round(t * FPS)})", fill=(201, 165, 255), font=f2)
        sheet.paste(im.resize((w, h), Image.LANCZOS), (x, y + pad - 6))
    sheet.save(out)


def safe_overlay(src: Path, out: Path):
    s = CFG["video"]["safe"]
    im = Image.open(src).convert("RGB"); d = ImageDraw.Draw(im)
    W, H = im.size
    d.rectangle([s["left"], s["top"], W - s["right"], H - s["bottom"]], outline=(0, 255, 140), width=3)
    im.save(out)


def main():
    res = {}
    # master renders (CRF 14): the full reel, a re-render of frames 520-659 (revision pass), and the end card 660-809
    master, patch, end_v = WORK / "reel_video.mp4", WORK / "reel_patch_520_659.mp4", WORK / "endcard_video.mp4"
    reel, ext = EXP / "Nirmaan27_Cinematic_Reel.mp4", EXP / "Nirmaan27_Registration_Extended.mp4"
    segs = [(master, 0, 519), (patch, 0, 139)] if patch.exists() else [(master, 0, 659)]
    reel_pic = picture(segs, WORK / "reel_delivery_picture.mp4")
    mux(reel_pic, ROOT / "assets/audio/nirmaan27_reel_22s.wav", reel, CFG["video"]["durationInFrames"] / FPS)
    if end_v.exists():
        ext_pic = picture(segs + [(end_v, 0, 149)], WORK / "extended_delivery_picture.mp4")
        mux(ext_pic, ROOT / "assets/audio/nirmaan27_extended_27s.wav", ext, CFG["video"]["extendedDurationInFrames"] / FPS)
    land_v = WORK / "landscape_video.mp4"
    outs = {"reel": reel, "extended": ext}
    if land_v.exists():
        outs["landscape"] = EXP / "Nirmaan27_Landscape.mp4"
        land_v = picture([(land_v, 0, 659)], WORK / "landscape_delivery_picture.mp4")
        mux(land_v, ROOT / "assets/audio/nirmaan27_reel_22s.wav", outs["landscape"], CFG["video"]["durationInFrames"] / FPS)
    for k, p in outs.items():
        if not p.exists():
            continue
        r = probe(p); r.update(ebur(p)); r["plays_full_decode_ok"] = plays(p); r["black_segments_s"] = blacks(p)
        res[k] = r
    # QR: decode from rendered frames of the extended cut (the code must be stationary: compare corners across frames)
    if ext.exists():
        qr = {}
        pts_all = []
        for t in (23.3, 24.0, 25.0, 26.0, 26.9):  # the QR fades in over 22.8-23.2 s, then holds still
            img = cv2.imread(str(frame_at(ext, t, QA / f"qr_{t}.png")))
            data, pts, _ = cv2.QRCodeDetector().detectAndDecode(img)
            qr[f"{t}s"] = data == URL
            if pts is not None:
                pts_all.append(pts.reshape(-1, 2))
        drift = float(np.abs(np.array(pts_all) - pts_all[0]).max()) if len(pts_all) > 1 else None
        res["qr"] = {"url": URL, "decodes_to_exact_url": qr, "max_corner_drift_px": drift}
    # cover + contact sheet (the brief's 14 times)
    frame_at(reel, 21.6, EXP / "Nirmaan27_Cover.png")
    times = [0.5, 2, 4, 5.5, 7, 8.5, 10, 11.5, 13, 14.5, 16, 17.5, 19, 21]
    contact_sheet(reel, times, EXP / "Nirmaan27_ContactSheet.png", 7, "NIRMAAN '27 - Cinematic Reel - QA contact sheet (1080x1920, 30 fps, 22 s)")
    for t in times:
        safe_overlay(QA / f"cs_{t:05.2f}.png", QA / f"safe_{t:05.2f}.png")
    if ext.exists():
        frame_at(ext, 25.0, QA / "endcard_25s.png")
        safe_overlay(QA / "endcard_25s.png", QA / "safe_endcard_25s.png")
    (EXP / "QA_RESULTS.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
