"""Automated QA for the NIRMAAN '27 deliverables. Exit code 1 if any hard check fails.

    .venv/bin/python scripts/validate-video.py [renders/NIRMAAN_27_FINAL_1080x1920.mp4]

Hard checks (FAIL): container/codec, 1080x1920, 60/1 constant frame rate, exactly 2640 frames, 44.000 s, yuv420p,
BT.709 tags, AAC 48 kHz stereo, audio length, integrated loudness -14 +/- 0.5 LUFS, true peak <= -1.0 dBTP,
no clipped samples, no black frames, QR code decodes to the exact registration URL at the start, middle and end of
the CTA (full size and phone size), all scene windows sum to 2640 frames, MUSIC_ONLY has the identical picture.
Soft checks (INFO): freeze detection (long static holds are expected on the CTA), per-scene luminance.
Writes reports/validation.json.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
P = json.loads((ROOT / "src/config/production.json").read_text())
EV = (ROOT / "src/config/event.ts").read_text()
URL = re.search(r'registrationUrl:\s*"([^"]+)"', EV).group(1)
FPS, NFR, W, H = P["fps"], P["durationInFrames"], P["width"], P["height"]
TOTAL = NFR / FPS
FINAL = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "renders/NIRMAAN_27_FINAL_1080x1920.mp4"
MUSIC = ROOT / "renders/NIRMAAN_27_MUSIC_ONLY.mp4"
results: list[dict] = []


def check(name, ok, value, expect="", hard=True):
    results.append({"check": name, "status": ("PASS" if ok else "FAIL") if hard else "INFO", "value": value, "expected": expect})
    print(f"  [{'PASS' if ok else ('FAIL' if hard else 'INFO')}] {name}: {value}" + (f"  (expected {expect})" if expect and not ok else ""))


def sh(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def probe(path):
    r = sh(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)])
    return json.loads(r.stdout)


def frame_at(path, n, scale=None):
    vf = f"select=eq(n\\,{n})" + (f",scale={scale}:flags=area" if scale else "")
    r = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", str(path), "-vf", vf, "-frames:v", "1", "-fps_mode", "passthrough",
                        "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True)
    return cv2.imdecode(np.frombuffer(r.stdout, np.uint8), cv2.IMREAD_COLOR)


def main():
    print(f"validating {FINAL.relative_to(ROOT)}")
    check("file exists", FINAL.exists(), str(FINAL.name))
    if not FINAL.exists():
        sys.exit(1)
    info = probe(FINAL)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    a = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    check("video codec", v["codec_name"] == "h264", v["codec_name"], "h264")
    check("resolution", (v["width"], v["height"]) == (W, H), f"{v['width']}x{v['height']}", f"{W}x{H}")
    sar, dar = v.get("sample_aspect_ratio", "1:1"), v.get("display_aspect_ratio", "")
    check("aspect ratio (Instagram Reels 9:16)", sar in ("1:1", "0:1") and dar in ("9:16", "") and W * 16 == H * 9, f"SAR {sar}, DAR {dar or 'n/a'}", "SAR 1:1, DAR 9:16")
    check("r_frame_rate", v["r_frame_rate"] == f"{FPS}/1", v["r_frame_rate"], f"{FPS}/1")
    check("avg_frame_rate", v["avg_frame_rate"] == f"{FPS}/1", v["avg_frame_rate"], f"{FPS}/1")
    check("pixel format", v["pix_fmt"] == "yuv420p", v["pix_fmt"], "yuv420p")
    tags = (v.get("color_primaries"), v.get("color_transfer"), v.get("color_space"))
    check("BT.709 colour tags", all(t == "bt709" for t in tags), "/".join(map(str, tags)), "bt709/bt709/bt709")
    # exact frame count and constant frame spacing from packet timestamps
    r = sh(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "packet=pts_time", "-of", "csv=p=0", str(FINAL)])
    pts = np.array(sorted(float(x) for x in r.stdout.split() if x.strip()))
    check("frame count", len(pts) == NFR, len(pts), NFR)
    d = np.diff(pts)
    check("constant frame rate (pts spacing)", bool(np.all(np.abs(d - 1 / FPS) < 1e-3)), f"min {d.min():.5f}s max {d.max():.5f}s", f"{1 / FPS:.5f}s")
    vdur = len(pts) / FPS
    check("video duration", abs(vdur - TOTAL) < 1e-6, f"{vdur:.3f}s", f"{TOTAL:.3f}s")
    check("scene windows sum", sum(s["to"] - s["from"] for s in P["scenes"]) == NFR and P["scenes"][-1]["to"] == NFR, P["scenes"][-1]["to"], NFR)
    check("audio stream", a is not None and a["codec_name"] == "aac" and int(a["sample_rate"]) == 48000 and a["channels"] == 2,
          f"{a and a['codec_name']} {a and a['sample_rate']} Hz {a and a['channels']} ch", "aac 48000 Hz 2 ch")
    adur = float(a.get("duration", 0)) if a else 0
    check("audio duration", abs(adur - TOTAL) < 0.03, f"{adur:.3f}s", f"{TOTAL:.3f}s")
    check("faststart (moov before mdat)", open(FINAL, "rb").read(4096).find(b"moov") > 0, "moov in first 4 KiB")

    # loudness of the delivered (AAC) audio
    for path, label in ((FINAL, "final"), (MUSIC, "music-only")):
        if not path.exists():
            check(f"{label}: file exists", False, "missing")
            continue
        r = sh(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128=peak=true:framelog=quiet", "-f", "null", "-"])
        s = r.stderr[r.stderr.rfind("Summary:"):]
        I = float(re.search(r"I:\s+(-?[\d.]+) LUFS", s).group(1))
        TP = float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", s).group(1))
        check(f"{label}: integrated loudness", abs(I + 14) <= 0.5, f"{I} LUFS", "-14 +/- 0.5 LUFS")
        check(f"{label}: true peak", TP <= -1.0, f"{TP} dBTP", "<= -1.0 dBTP")
        x = np.frombuffer(subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", str(path), "-f", "f32le", "-ac", "2", "-ar", "48000", "-"], capture_output=True).stdout, np.float32)
        check(f"{label}: no clipped samples", int(np.sum(np.abs(x) >= 0.999)) == 0, f"peak sample {20 * np.log10(np.abs(x).max() + 1e-12):.2f} dBFS")

    if MUSIC.exists():
        mv = sh(["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", str(MUSIC), "-map", "0:v", "-c", "copy", "-f", "md5", "-"]).stdout.strip()
        fv = sh(["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", str(FINAL), "-map", "0:v", "-c", "copy", "-f", "md5", "-"]).stdout.strip()
        check("music-only has the identical picture stream", mv == fv and mv != "", mv[-12:])

    # black frames / freezes
    r = sh(["ffmpeg", "-hide_banner", "-i", str(FINAL), "-vf", "blackdetect=d=0.05:pix_th=0.06:pic_th=0.98", "-an", "-f", "null", "-"])
    blacks = re.findall(r"black_start:(\S+) black_end:(\S+)", r.stderr)
    check("no black frames", not blacks, blacks or "none")
    r = sh(["ffmpeg", "-hide_banner", "-i", str(FINAL), "-vf", "freezedetect=n=0.0008:d=1.0", "-an", "-f", "null", "-"])
    fr = re.findall(r"freeze_start: (\S+)", r.stderr)
    check("freeze holds >= 1 s (informational)", True, fr or "none", hard=False)

    # QR: exact URL from rendered CTA frames. OpenCV at full and 720-wide size (hard); ZXing (the decoder family used by
    # most phone scanner apps) at phone-screen sizes (hard); OpenCV at small sizes is reported for information only.
    det = cv2.QRCodeDetector()
    try:
        import zxingcpp
    except ImportError:
        zxingcpp = None
    cta = next(s for s in P["scenes"] if s["id"] == "cta")
    for n in (cta["from"], (cta["from"] + cta["to"]) // 2, cta["to"] - 1):
        full = frame_at(FINAL, n)
        for w in (1080, 720, 540, 360):
            img = full if w == 1080 else cv2.resize(full, (w, w * 16 // 9), interpolation=cv2.INTER_AREA)
            data = det.detectAndDecode(img)[0]
            check(f"QR frame {n} @ {w}px wide (OpenCV)", data == URL, (data[:48] + "…") if data else "no decode", "exact registration URL", hard=w >= 720)
            if zxingcpp and w <= 540:
                z = [b.text for b in zxingcpp.read_barcodes(img)]
                check(f"QR frame {n} @ {w}px wide (ZXing)", URL in z, (z[0][:48] + "…") if z else "no decode", "exact registration URL")
        if zxingcpp is None:
            check("ZXing available for phone-size QR checks", False, "pip install zxing-cpp")

    # per-scene mean luminance (catches washed-out or empty scenes)
    lum = {}
    for s in P["scenes"]:
        img = frame_at(FINAL, (s["from"] + s["to"]) // 2, "270:480")
        lum[s["id"]] = round(float(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).mean()), 1)
    check("mid-scene mean luminance (informational)", True, lum, hard=False)

    fails = [r for r in results if r["status"] == "FAIL"]
    out = {"file": str(FINAL.relative_to(ROOT)), "url": URL, "passed": not fails, "n_checks": len(results), "n_fail": len(fails), "results": results}
    (ROOT / "reports").mkdir(exist_ok=True)
    (ROOT / "reports/validation.json").write_text(json.dumps(out, indent=2, ensure_ascii=False))
    print(f"\n{'ALL HARD CHECKS PASSED' if not fails else f'{len(fails)} CHECK(S) FAILED'}  ->  reports/validation.json")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
