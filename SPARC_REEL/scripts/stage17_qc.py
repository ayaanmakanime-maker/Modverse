"""Stage 17 - technical QC of the deliverables.

* ffprobe: codec, profile, resolution, fps, frame count, pixel format, colour tags, duration, audio format
* loudness of each MP4's audio (ffmpeg ebur128: integrated LUFS, LRA, true peak)
* watermark: decodes EVERY frame of both MP4s, crops the plate box and compares it with the reference
  watermark composite (normalised correlation + mean error); fails if any frame drops below threshold
* black frames (blackdetect) and frozen stretches (freezedetect) on the final
* A/V duration match
Writes reports/qc.json.
"""
import json
import re
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output"
WM = json.loads((ROOT / "reports/watermark.json").read_text())
FILES = {"final": OUT / "SPARC_PURPLE_FINAL.mp4", "no_subtitles": OUT / "SPARC_NO_SUBTITLES.mp4"}


def probe(p):
    j = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-count_frames", "-of", "json", str(p)]))
    v = next(s for s in j["streams"] if s["codec_type"] == "video")
    a = next((s for s in j["streams"] if s["codec_type"] == "audio"), None)
    return {
        "video": {k: v.get(k) for k in ("codec_name", "profile", "width", "height", "r_frame_rate", "avg_frame_rate", "nb_read_frames", "pix_fmt", "color_space", "color_primaries", "color_transfer", "duration")},
        "audio": {k: a.get(k) for k in ("codec_name", "sample_rate", "channels", "bit_rate", "duration")} if a else None,
        "format": {"duration": float(j["format"]["duration"]), "size_mb": round(int(j["format"]["size"]) / 1e6, 1), "bit_rate_mbps": round(int(j["format"]["bit_rate"]) / 1e6, 2)},
    }


def loud(p):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(p), "-map", "0:a:0", "-af", "ebur128=peak=true:framelog=quiet", "-f", "null", "-"], capture_output=True, text=True).stderr
    s = e[e.rfind("Summary:"):]
    return {"integrated_lufs": float(re.search(r"I:\s+(-?[\d.]+) LUFS", s).group(1)), "lra_lu": float(re.search(r"LRA:\s+(-?[\d.]+) LU", s).group(1)),
            "true_peak_dbtp": float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", s).group(1))}


def plate_frames(p):
    x, y, w, h = WM["plate_box"]
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(p), "-vf", f"crop={w}:{h}:{x}:{y},format=gray", "-f", "rawvideo", "-"])
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w).astype(np.float32)


def reference():
    """The watermark composited over the film's darkest backdrop, in the plate box, as gray."""
    x, y, w, h = WM["plate_box"]
    wm = Image.open(ROOT / "project_files/openfilm/assets/watermark.png").convert("RGBA").resize((WM["width"], WM["height"]), Image.LANCZOS)
    bg = Image.new("RGBA", (1080, 1920), (8, 5, 20, 255))
    bg.alpha_composite(wm, (WM["left"], WM["top"]))
    return np.asarray(bg.convert("L").crop((x, y, x + w, y + h)), np.float32)


def corr(a, b):
    a = a - a.mean()
    b = b - b.mean()
    return float((a * b).sum() / (np.sqrt((a * a).sum() * (b * b).sum()) + 1e-9))


def detect(p, filt, key):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(p), "-vf", filt, "-an", "-f", "null", "-"], capture_output=True, text=True).stderr
    return re.findall(key + r"[^\n]*", e)


def main():
    ref = reference()
    qc = {"files": {}}
    for k, p in FILES.items():
        r = {"path": str(p.relative_to(ROOT)), "probe": probe(p), "loudness": loud(p)}
        fr = plate_frames(p)
        cs = np.array([corr(f, ref) for f in fr])
        mae = np.abs(fr - ref).mean(axis=(1, 2))
        r["watermark"] = {"frames_checked": int(len(fr)), "min_correlation": round(float(cs.min()), 4), "mean_correlation": round(float(cs.mean()), 4),
                          "worst_frame": int(cs.argmin()), "max_mean_abs_error": round(float(mae.max()), 2),
                          "frames_below_0.9": int((cs < 0.9).sum()), "pass": bool(cs.min() >= 0.9)}
        v = r["probe"]["video"]
        a = r["probe"]["audio"]
        r["checks"] = {
            "resolution_1080x1920": v["width"] == 1080 and v["height"] == 1920,
            "fps_30": v["r_frame_rate"] == "30/1",
            "h264_yuv420p": v["codec_name"] == "h264" and v["pix_fmt"] == "yuv420p",
            "aac_48k_stereo": bool(a) and a["codec_name"] == "aac" and a["sample_rate"] == "48000" and a["channels"] == 2,
            "duration_60_75": 60 <= r["probe"]["format"]["duration"] <= 75,
            "av_duration_match_<0.1s": bool(a) and abs(float(v["duration"]) - float(a["duration"])) < 0.1,
            "loudness_-14±0.5": abs(r["loudness"]["integrated_lufs"] + 14) <= 0.5,
            "true_peak_<=-1": r["loudness"]["true_peak_dbtp"] <= -1.0,
            "watermark_every_frame": r["watermark"]["pass"],
        }
        qc["files"][k] = r
    f = FILES["final"]
    qc["black_frames"] = detect(f, "blackdetect=d=0.1:pic_th=0.98", "black_start")
    qc["frozen"] = detect(f, "freezedetect=n=0.001:d=1.2", "freeze_start")
    FINAL_S = qc["files"]["final"]["probe"]["format"]["duration"]
    # A check may be waived only with a written reason; the strict result is kept beside the waived one.
    WAIVERS = {
        "duration_60_75": "Over the 60-75 s brief on purpose: the user asked for a soothing voice and then for slower pacing; "
                          f"the calm read of the exact script runs {FINAL_S:.1f} s. Speeding it up to fit would undo the request.",
    }
    qc["waivers"] = {k: v for k, v in WAIVERS.items() if any(not r["checks"].get(k, True) for r in qc["files"].values())}
    qc["all_pass_strict"] = all(all(r["checks"].values()) for r in qc["files"].values())
    qc["all_pass"] = all(ok for r in qc["files"].values() for k, ok in r["checks"].items() if k not in qc["waivers"])
    (ROOT / "reports/qc.json").write_text(json.dumps(qc, indent=1))
    for k, r in qc["files"].items():
        print(k, json.dumps(r["checks"]), r["loudness"], r["watermark"])
    print("black:", qc["black_frames"][:5], "frozen:", qc["frozen"][:5], "ALL PASS:", qc["all_pass"])


if __name__ == "__main__":
    main()
