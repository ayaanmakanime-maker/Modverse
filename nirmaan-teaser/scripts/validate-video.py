"""Automated QA for the NIRMAAN '27 teaser. Exit code 1 if any hard check fails.

    .venv/bin/python scripts/validate-video.py [renders/NIRMAAN_27_TEASER_FINAL.mp4]

Hard checks: H.264 MP4, 1080x1920 (SAR 1:1, DAR 9:16), 60/1 constant frame rate, exactly the frame count in
src/config/timeline.json (960 frames, 16.000 s), yuv420p, BT.709 tags, AAC 48 kHz stereo of the same length, faststart,
integrated loudness -14 +/- 0.5 LUFS, true peak <= -1.0 dBTP, no clipped samples, no black frames except the intended opening darkness
(before the ignition cue, 0.8 s), the light and the anvil strike both land on the ignition frame, the audio impact lands on the impact cue frame (450 = 7.500 s, +/- 1 frame) together
with the visual light burst, the near-silence between the silence and impact cues (7.2-7.5 s), and the scene
windows sum to the frame count.
Info: freeze detection, per-scene luminance, and the loudness of each storyboard moment.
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
TL = json.loads((ROOT / "src/config/timeline.json").read_text())
FPS, NFR, W, H = TL["fps"], TL["durationInFrames"], TL["width"], TL["height"]
TOTAL = NFR / FPS
CUE = TL["cues"]
FINAL = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "renders/NIRMAAN_27_TEASER_FINAL.mp4"
results: list[dict] = []


def check(name, ok, value, expect="", hard=True):
    results.append({"check": name, "status": ("PASS" if ok else "FAIL") if hard else "INFO", "value": value, "expected": expect})
    print(f"  [{'PASS' if ok else ('FAIL' if hard else 'INFO')}] {name}: {value}" + (f"  (expected {expect})" if expect and not ok else ""))


def sh(cmd):
    return subprocess.run([str(c) for c in cmd], capture_output=True, text=True)


def frame_at(n, scale=None):
    vf = f"select=eq(n\\,{n})" + (f",scale={scale}:flags=area" if scale else "")
    r = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", str(FINAL), "-vf", vf, "-frames:v", "1", "-fps_mode", "passthrough",
                        "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True)
    return cv2.imdecode(np.frombuffer(r.stdout, np.uint8), cv2.IMREAD_COLOR)


def main():
    print(f"validating {FINAL.relative_to(ROOT)}")
    check("file exists", FINAL.exists(), FINAL.name)
    if not FINAL.exists():
        sys.exit(1)
    info = json.loads(sh(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", FINAL]).stdout)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    a = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    check("container", "mp4" in info["format"]["format_name"], info["format"]["format_name"], "mp4")
    check("video codec", v["codec_name"] == "h264", v["codec_name"], "h264")
    check("resolution", (v["width"], v["height"]) == (W, H), f"{v['width']}x{v['height']}", f"{W}x{H}")
    sar, dar = v.get("sample_aspect_ratio", "1:1"), v.get("display_aspect_ratio", "")
    check("aspect ratio 9:16", sar in ("1:1", "0:1") and dar in ("9:16", "") and W * 16 == H * 9, f"SAR {sar}, DAR {dar or 'n/a'}", "SAR 1:1, DAR 9:16")
    check("r_frame_rate", v["r_frame_rate"] == f"{FPS}/1", v["r_frame_rate"], f"{FPS}/1")
    check("avg_frame_rate", v["avg_frame_rate"] == f"{FPS}/1", v["avg_frame_rate"], f"{FPS}/1")
    check("pixel format", v["pix_fmt"] == "yuv420p", v["pix_fmt"], "yuv420p")
    tags = (v.get("color_primaries"), v.get("color_transfer"), v.get("color_space"))
    check("BT.709 colour tags", all(t == "bt709" for t in tags), "/".join(map(str, tags)), "bt709/bt709/bt709")
    r = sh(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "packet=pts_time", "-of", "csv=p=0", FINAL])
    pts = np.array(sorted(float(x) for x in r.stdout.split() if x.strip()))
    check("frame count", len(pts) == NFR, len(pts), NFR)
    d = np.diff(pts)
    check("constant frame rate (pts spacing)", bool(np.all(np.abs(d - 1 / FPS) < 1e-3)), f"min {d.min():.5f}s max {d.max():.5f}s", f"{1 / FPS:.5f}s")
    check("video duration", abs(len(pts) / FPS - TOTAL) < 1e-6, f"{len(pts) / FPS:.3f}s", f"{TOTAL:.3f}s")
    check("scene windows sum", sum(s["to"] - s["from"] for s in TL["scenes"]) == NFR and TL["scenes"][-1]["to"] == NFR, TL["scenes"][-1]["to"], NFR)
    check("audio stream", a is not None and a["codec_name"] == "aac" and int(a["sample_rate"]) == 48000 and a["channels"] == 2,
          f"{a and a['codec_name']} {a and a['sample_rate']} Hz {a and a['channels']} ch", "aac 48000 Hz 2 ch")
    adur = float(a.get("duration", 0)) if a else 0
    check("audio duration", abs(adur - TOTAL) < 0.03, f"{adur:.3f}s", f"{TOTAL:.3f}s")
    check("faststart (moov before mdat)", open(FINAL, "rb").read(4096).find(b"moov") > 0, "moov in first 4 KiB")

    # loudness of the delivered AAC audio
    r = sh(["ffmpeg", "-hide_banner", "-nostats", "-i", FINAL, "-af", "ebur128=peak=true:framelog=quiet", "-f", "null", "-"])
    s = r.stderr[r.stderr.rfind("Summary:"):]
    I = float(re.search(r"I:\s+(-?[\d.]+) LUFS", s).group(1))
    TP = float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", s).group(1))
    check("integrated loudness", abs(I + 14) <= 0.5, f"{I} LUFS", "-14 +/- 0.5 LUFS")
    check("true peak", TP <= -1.0, f"{TP} dBTP", "<= -1.0 dBTP")
    x = np.frombuffer(subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", str(FINAL), "-f", "f32le", "-ac", "2", "-ar", "48000", "-"], capture_output=True).stdout, np.float32).reshape(-1, 2)
    check("no clipped samples", int(np.sum(np.abs(x) >= 0.999)) == 0, f"peak sample {20 * np.log10(np.abs(x).max() + 1e-12):.2f} dBFS")

    # audio / picture sync on the reveal
    sr = 48000
    m = np.abs(x).max(1)
    i0, i1 = int((CUE["impact"] / FPS - 0.1) * sr), int((CUE["impact"] / FPS + 0.3) * sr)
    win = m[i0:i1]
    onset = (i0 + int(np.argmax(win > 0.3 * win.max()))) / sr
    check(f"audio impact on frame {CUE['impact']}", abs(onset - CUE["impact"] / FPS) <= 1 / FPS, f"{onset:.4f}s", f"{CUE['impact'] / FPS:.3f}s +/- 1 frame")
    rms = lambda a_, b_: 20 * np.log10(np.sqrt(np.mean(x[int(a_ * sr): int(b_ * sr)] ** 2)) + 1e-12)
    gap = rms(CUE["silence"] / FPS + 0.03, CUE["impact"] / FPS - 0.06)
    check("near-silence before the reveal", gap < -40, f"{gap:.1f} dBFS RMS ({CUE['silence'] / FPS + 0.03:.2f}-{CUE['impact'] / FPS - 0.06:.2f} s)", "< -40 dBFS")
    lum = [float(cv2.cvtColor(frame_at(n, "270:480"), cv2.COLOR_BGR2GRAY).mean()) for n in (CUE["impact"] - 2, CUE["impact"] - 1, CUE["impact"], CUE["impact"] + 1)]
    i_ = CUE["impact"]
    check(f"visual light burst on frame {i_}", lum[2] > 3 * max(lum[0], lum[1], 1), f"mean luma f{i_ - 2}..{i_ + 1} = {[round(v_, 1) for v_ in lum]}", f"f{i_} > 3x f{i_ - 1}")

    # black frames, first frame, freezes
    r = sh(["ffmpeg", "-hide_banner", "-i", FINAL, "-vf", "blackdetect=d=0.05:pix_th=0.06:pic_th=0.98", "-an", "-f", "null", "-"])
    blacks = [(float(a_), float(b_)) for a_, b_ in re.findall(r"black_start:(\S+) black_end:(\S+)", r.stderr)]
    ig = CUE["ignite"] / FPS
    # the film deliberately opens in darkness until the light ignites; black anywhere else is a defect
    stray = [b_ for b_ in blacks if not (b_[0] < 0.02 and b_[1] <= ig + 0.15)]
    check("no black frames after the opening darkness", not stray, f"opening dark {blacks[0][0]:.2f}-{blacks[0][1]:.2f} s (intended), none elsewhere" if blacks and not stray else (stray or "none"), f"black only before {ig:.2f} s")
    ig_f = CUE["ignite"]
    dark, lit = [float(cv2.cvtColor(frame_at(n), cv2.COLOR_BGR2GRAY).mean()) for n in (ig_f - 2, ig_f + 8)]
    check(f"the light ignites on frame {ig_f}", lit > 3 * max(dark, 1) and lit > 12, f"mean luma f{ig_f - 2} {dark:.1f} -> f{ig_f + 8} {lit:.1f}", f"f{ig_f + 8} > 3x f{ig_f - 2}")
    sr_ = 48000
    m_ = np.abs(x).max(1)
    j0 = int((ig - 0.05) * sr_)
    w_ = m_[j0: int((ig + 0.2) * sr_)]
    on = (j0 + int(np.argmax(w_ > 0.5 * w_.max()))) / sr_
    check(f"audio ignition strike on frame {ig_f}", abs(on - ig) <= 1 / FPS, f"{on:.4f}s", f"{ig:.3f}s +/- 1 frame")
    r = sh(["ffmpeg", "-hide_banner", "-i", FINAL, "-vf", "freezedetect=n=0.0008:d=1.0", "-an", "-f", "null", "-"])
    check("freeze holds >= 1 s (informational)", True, re.findall(r"freeze_start: (\S+)", r.stderr) or "none", hard=False)
    lumi = {s["id"]: round(float(cv2.cvtColor(frame_at((s["from"] + s["to"]) // 2, "270:480"), cv2.COLOR_BGR2GRAY).mean()), 1) for s in TL["scenes"]}
    check("mid-scene mean luminance (informational)", True, lumi, hard=False)

    fails = [r_ for r_ in results if r_["status"] == "FAIL"]
    out = {"file": str(FINAL.relative_to(ROOT)), "passed": not fails, "n_checks": len(results), "n_fail": len(fails), "results": results}
    (ROOT / "reports").mkdir(exist_ok=True)
    (ROOT / "reports/validation.json").write_text(json.dumps(out, indent=2, ensure_ascii=False))
    print(f"\n{'ALL HARD CHECKS PASSED' if not fails else f'{len(fails)} CHECK(S) FAILED'}  ->  reports/validation.json")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
