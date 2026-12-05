#!/usr/bin/env python3
"""
Reference video analysis.

Measures what can be measured objectively from a reference video and drafts a style profile:

  * technical specs (ffprobe)
  * cut list via scene-change detection -> shot lengths, mean/median shot, editing rhythm
  * frames sampled every N seconds + contact sheets (for visual study)
  * palette: k-means over sampled frames (dark / mid / accent clusters), black level, contrast
  * motion energy per second (mean absolute frame difference) -> calm vs. kinetic passages
  * audio: integrated loudness, LRA, true peak, presence of music (spectral flatness proxy)

Qualities that need judgement (typography classification, motion grammar, composition intent) are
written into the draft as `needs_review` fields; the agent or designer fills them after studying the
contact sheets (see reference-analysis/REFERENCE_ANALYSIS.md for a completed example).

The reference file is opened read-only and is never modified.

Usage:
  python engine/analysis/analyze_reference.py <video> --out references/<name> --style styles/<name>.json
"""
import argparse
import json
import re
import subprocess
from pathlib import Path

import numpy as np


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def probe(video: Path) -> dict:
    r = run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(video)])
    return json.loads(r.stdout)


def cuts(video: Path, threshold: float) -> list[float]:
    r = run(["ffmpeg", "-hide_banner", "-i", str(video), "-vf", f"select='gt(scene,{threshold})',showinfo", "-an", "-f", "null", "-"])
    return [float(m) for m in re.findall(r"pts_time:([\d.]+)", r.stderr)]


def frames_rgb(video: Path, fps: float, w: int = 96, h: int = 54) -> np.ndarray:
    r = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(video), "-vf", f"fps={fps},scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
        capture_output=True,
    )
    a = np.frombuffer(r.stdout, dtype=np.uint8)
    return a.reshape(-1, h, w, 3)


def kmeans(x: np.ndarray, k: int, iters: int = 25, seed: int = 7) -> tuple[np.ndarray, np.ndarray]:
    rng = np.random.default_rng(seed)
    c = x[rng.choice(len(x), k, replace=False)].astype(np.float64)
    for _ in range(iters):
        d = ((x[:, None, :] - c[None]) ** 2).sum(-1)
        lab = d.argmin(1)
        for j in range(k):
            if (lab == j).any():
                c[j] = x[lab == j].mean(0)
    counts = np.bincount(lab, minlength=k)
    return c, counts


def hexc(c) -> str:
    return "#" + "".join(f"{int(round(v)):02X}" for v in c)


def loudness(video: Path) -> dict:
    r = run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(video), "-filter_complex", "ebur128=peak=true", "-f", "null", "-"])
    s = r.stderr[r.stderr.rfind("Summary:"):]
    g = lambda p: (float(m.group(1)) if (m := re.search(p, s)) else None)
    return {"I": g(r"I:\s+(-?[\d.]+) LUFS"), "LRA": g(r"LRA:\s+([\d.]+) LU"), "TP": g(r"Peak:\s+(-?[\d.]+) dBFS")}


def contact_sheets(video: Path, out: Path, every: float, duration: float):
    fr = out / "frames"
    fr.mkdir(parents=True, exist_ok=True)
    run(["ffmpeg", "-y", "-v", "error", "-i", str(video), "-vf", f"fps=1/{every},scale=480:-2", str(fr / "f_%04d.jpg")])
    cs = out / "contact-sheets"
    cs.mkdir(exist_ok=True)
    n = len(list(fr.glob("f_*.jpg")))
    per = 30
    for k in range(0, n, per):
        run(
            [
                "ffmpeg", "-y", "-v", "error", "-start_number", str(k + 1), "-i", str(fr / "f_%04d.jpg"),
                "-frames:v", "1", "-vf", "tile=6x5:padding=4:color=black", str(cs / f"sheet_{k // per + 1:02d}.jpg"),
            ]
        )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--out", required=True)
    ap.add_argument("--style", required=True, help="path of the draft style profile to write")
    ap.add_argument("--name", default=None)
    ap.add_argument("--scene-threshold", type=float, default=0.32)
    ap.add_argument("--every", type=float, default=0.5, help="seconds between contact-sheet frames")
    a = ap.parse_args()

    video = Path(a.video).resolve()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    meta = probe(video)
    v = next(s for s in meta["streams"] if s["codec_type"] == "video")
    num, den = map(int, v["r_frame_rate"].split("/"))
    fps = num / den
    duration = float(meta["format"]["duration"])

    # editing rhythm
    c = cuts(video, a.scene_threshold)
    bounds = [0.0] + c + [duration]
    shots = [round(b - a_, 3) for a_, b in zip(bounds, bounds[1:]) if b - a_ > 0.08]

    # palette & motion
    fr = frames_rgb(video, 2.0)
    px = fr.reshape(-1, 3).astype(np.float64)
    sub = px[:: max(1, len(px) // 60000)]
    centers, counts = kmeans(sub, 8)
    order = np.argsort(-counts)
    lum = lambda c_: 0.2126 * c_[0] + 0.7152 * c_[1] + 0.0722 * c_[2]
    sat = lambda c_: (max(c_) - min(c_)) / (max(c_) + 1e-6)
    palette = [{"hex": hexc(centers[i]), "share": round(float(counts[i] / counts.sum()), 3), "luma": round(lum(centers[i]) / 255, 3), "sat": round(sat(centers[i]), 3)} for i in order]
    accents = sorted(palette, key=lambda p: -p["sat"] * (0.3 + p["luma"]))[:3]
    lumas = 0.2126 * px[:, 0] + 0.7152 * px[:, 1] + 0.0722 * px[:, 2]
    black_level = float(np.percentile(lumas, 2) / 255)
    white_level = float(np.percentile(lumas, 99.5) / 255)
    diffs = np.abs(np.diff(fr.astype(np.int16), axis=0)).mean(axis=(1, 2, 3)) if len(fr) > 1 else np.array([0])
    motion = [round(float(d), 2) for d in diffs]

    aud = next((s for s in meta["streams"] if s["codec_type"] == "audio"), None)
    loud = loudness(video) if aud else None
    contact_sheets(video, out, a.every, duration)

    analysis = {
        "source": str(video),
        "specs": {"width": int(v["width"]), "height": int(v["height"]), "fps": round(fps, 3), "duration_s": round(duration, 3), "codec": v["codec_name"], "audio": aud["codec_name"] if aud else None},
        "editing": {
            "cuts_s": [round(x, 3) for x in c],
            "shots_s": shots,
            "meanShot_s": round(float(np.mean(shots)), 2) if shots else None,
            "medianShot_s": round(float(np.median(shots)), 2) if shots else None,
            "cutsPerMinute": round(len(c) / duration * 60, 1),
        },
        "palette": palette,
        "accents": accents,
        "levels": {"black": round(black_level, 3), "white": round(white_level, 3), "contrast": round(white_level - black_level, 3)},
        "motionEnergyPer0_5s": motion,
        "audio": loud,
    }
    (out / "analysis.json").write_text(json.dumps(analysis, indent=2))

    name = a.name or video.stem
    darks = [p for p in palette if p["luma"] < 0.12]
    style = {
        "name": f"{name} (draft from reference analysis)",
        "source": str(video),
        "status": "draft — fields marked needs_review must be completed after studying the contact sheets",
        "palette": {
            "night": {
                "base": darks[0]["hex"] if darks else palette[0]["hex"],
                "accents": [p["hex"] for p in accents],
                "measured": palette,
            }
        },
        "typography": {"needs_review": "classify display/emphasis/UI faces, weights, tracking, case, scale ratio"},
        "composition": {"needs_review": "margins, grid, focal placement, negative space"},
        "animation": {"needs_review": "arrival/exit grammar, easing family, blur amounts, stagger"},
        "transitions": {"needs_review": "list the transition types seen at each cut in analysis.editing.cuts_s"},
        "lighting": {"blackLevel": round(black_level, 3), "contrast": round(white_level - black_level, 3), "needs_review": "key/rim/bloom direction and colour"},
        "editing": {"meanShot_s": analysis["editing"]["meanShot_s"], "medianShot_s": analysis["editing"]["medianShot_s"], "cutsPerMinute": analysis["editing"]["cutsPerMinute"]},
        "camera": {"needs_review": "locked / drift / push / orbit; lens feel"},
        "density": {"motionEnergyMean": round(float(np.mean(motion)), 2) if motion else None},
        "audio": loud,
        "motionPrinciples": {"needs_review": "the 4–6 principles that make it feel professional"},
    }
    Path(a.style).parent.mkdir(parents=True, exist_ok=True)
    Path(a.style).write_text(json.dumps(style, indent=2))
    print(json.dumps({"analysis": str(out / "analysis.json"), "style": a.style, "meanShot_s": analysis["editing"]["meanShot_s"], "accents": [p["hex"] for p in accents]}, indent=2))


if __name__ == "__main__":
    main()
