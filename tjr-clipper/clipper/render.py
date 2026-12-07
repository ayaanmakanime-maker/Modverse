"""Cutting, reframing, subtitle burn-in and final H.264/AAC export."""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

import cv2

from . import audio as mixing
from . import reframe
from . import director
from .subtitles import build_ass
from .util import ASSETS, run


def cut_intermediate(source: Path, segments: list[list[float]], out: Path, fps: int) -> None:
    """Frame-accurate jump cuts into a lossless-ish working file (video + PCM audio)."""
    w0, w1 = min(s for s, _ in segments), max(e for _, e in segments)  # a cold-open teaser comes first
    k = len(segments)
    vs = "".join(f"[v{i}]" for i in range(k))
    as_ = "".join(f"[a{i}]" for i in range(k))
    parts = [f"[0:v]fps={fps},format=yuv420p,setpts=PTS-STARTPTS,split={k}{vs}",
             f"[0:a]aresample=48000,asetpts=PTS-STARTPTS,asplit={k}{as_}"]
    cat = ""
    for i, (s, e) in enumerate(segments):
        rs, re_ = s - w0, e - w0
        ln = re_ - rs
        parts.append(f"[v{i}]trim=start={rs:.4f}:end={re_:.4f},setpts=PTS-STARTPTS[vt{i}]")
        parts.append(f"[a{i}]atrim=start={rs:.4f}:end={re_:.4f},asetpts=PTS-STARTPTS,"
                     f"afade=t=in:d=0.008,afade=t=out:st={max(0.0, ln - 0.008):.4f}:d=0.008[at{i}]")
        cat += f"[vt{i}][at{i}]"
    parts.append(f"{cat}concat=n={k}:v=1:a=1[v][a]")
    run(["ffmpeg", "-y", "-v", "error", "-ss", f"{w0:.4f}", "-t", f"{w1 - w0 + 0.5:.4f}", "-i", str(source),
         "-filter_complex", ";".join(parts), "-map", "[v]", "-map", "[a]",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-c:a", "pcm_s16le", "-ac", "2", str(out)])


def _loudnorm_filter(path: Path, target: float) -> str:
    res = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-vn", "-af",
                          f"loudnorm=I={target}:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                         capture_output=True, text=True)
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", res.stderr, re.S)
    base = f"loudnorm=I={target}:TP=-1.5:LRA=11"
    if not m:
        return base
    d = json.loads(m.group(0))
    if d["input_i"] in ("-inf", "inf"):
        return base
    return (f"{base}:measured_I={d['input_i']}:measured_TP={d['input_tp']}:measured_LRA={d['input_lra']}"
            f":measured_thresh={d['input_thresh']}:offset={d['target_offset']}:linear=true")


def _esc(p: Path) -> str:
    return str(p).replace("\\", "\\\\").replace("'", "\\'").replace(":", "\\:")


WM_POS = {"top-right": ("W-w-40", "70"), "top-left": ("40", "70"), "bottom-right": ("W-w-40", "H-h-300"),
          "bottom-left": ("40", "H-h-300")}


def watermark_input(cfg: dict) -> dict | None:
    """A watermark only when the campaign requires one, and only its own file (never a generated logo)."""
    wm = (cfg.get("campaign") or {}).get("watermark")
    if not wm or not wm.get("file"):
        return None
    f = Path(wm["file"]).expanduser()
    if not f.is_absolute():
        from .util import TOOL_DIR
        f = TOOL_DIR / f
    if not f.exists():
        raise FileNotFoundError(f"campaign watermark file not found: {f}")
    x, y = WM_POS.get(wm.get("position", "top-right"), WM_POS["top-right"])
    return {"file": str(f), "width": int(wm.get("width", 180)), "opacity": float(wm.get("opacity", 0.85)), "x": x, "y": y}


def render_clip(source: Path, edit: dict, work: Path, out_mp4: Path, thumb: Path, cfg: dict,
                index: int = 0) -> dict:
    v, scfg, ecfg = cfg["video"], cfg["subtitles"], cfg["edit"]
    fps, OW, OH = v["fps"], v["width"], v["height"]
    work.mkdir(parents=True, exist_ok=True)
    inter = work / (out_mp4.stem + "_cut.mkv")
    cut_intermediate(source, edit["segments"], inter, fps)

    analysis = reframe.analyze(inter, sample_every=max(1, fps // 5))
    seg_bounds, acc = [], 0.0
    for s, e in edit["segments"]:
        seg_bounds.append(int(round(acc * fps)))
        acc += e - s
    if not cfg["assisted_features"]["subject_tracking"] and ecfg.get("layout", "auto") == "auto":
        ecfg = {**ecfg, "layout": "center"}  # manual framing: static centre crop
    style = director.style(edit.get("category"), cfg)
    ecfg = {**ecfg, **style["edit"], "reaction_frames": [int(t * fps) for t in director.reactions(
        edit.get("words") or [], style)]}
    fplan = reframe.plan(analysis, seg_bounds, ecfg, OW, OH)
    n = len(fplan["frames"])

    # Subtitle vertical position per layout: under the face, inside the safe area.
    # Below the face when there's room inside the safe area, otherwise above it; never on it.
    fb, ft = fplan["face_bottom_p90"], fplan["face_top_p10"]
    half_box = scfg["size"] * 0.75  # half the height of a subtitle line incl. outline
    if fb is None:
        y_track = 1350
    elif fb + 60 + half_box <= 1500:
        y_track = int(max(1180, fb + 60 + half_box))
    elif ft is not None and ft - 60 - half_box >= (430 if edit.get("headline") else 260):
        y_track = int(ft - 60 - half_box)  # above the face, but never up in the headline band
    else:
        y_track = 1450  # face fills the frame: lowest safe line
    fplan["subtitle_y"] = y_track
    lay_at = [f[0] for f in fplan["frames"]]

    def y_for_time(t: float) -> int:
        lay = lay_at[min(n - 1, max(0, int(t * fps)))] if n else "track"
        return {"track": y_track, "split": reframe.TOP_H - 70, "center": 1350,
                "screen": fplan["screen"]["subtitle_y"], "screenonly": 1500}.get(lay, 1350)

    shown = []
    sub_filter = "null"
    if cfg["assisted_features"]["burned_subtitles"] and edit.get("words"):
        ass = work / (out_mp4.stem + ".ass")
        head_y = reframe.HEADLINE_Y if "screen" in fplan["layouts"] else 260
        shown = build_ass(edit["words"], ass, scfg, y_for_time, n / fps, OW, OH,
                          headline=edit.get("headline"), headline_y=head_y, money_colors=style["money_colors"])
        fonts = ASSETS if (ASSETS / scfg["font_file"]).exists() else None
        sub_filter = f"ass='{_esc(ass)}'" + (f":fontsdir='{_esc(fonts)}'" if fonts else "")

    voice = _loudnorm_filter(inter, v["loudness_lufs"])
    co = edit.get("cold_open") or {}
    extra_in, audio_graph, audio_info = mixing.mix_graph(
        cfg, voice, n / fps, [f / fps for f in fplan["punch_frames"]], index, first_input=2,
        mood=edit.get("mood"), music_start=float(co.get("duration", 0.0)),
        transitions=[float(co["duration"])] if co else [])
    vgraph = f"[0:v]{sub_filter},format=yuv420p[v]"
    wm = watermark_input(cfg)
    if wm:
        k = 2 + sum(1 for x in extra_in if x == "-i")
        extra_in = [*extra_in, "-i", wm["file"]]
        vgraph = (f"[0:v]{sub_filter}[vs];[{k}:v]format=rgba,scale={wm['width']}:-1,colorchannelmixer=aa={wm['opacity']}[wm];"
                  f"[vs][wm]overlay={wm['x']}:{wm['y']},format=yuv420p[v]")
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{OW}x{OH}",
           "-r", str(fps), "-i", "-", "-i", str(inter), *extra_in,
           "-filter_complex", f"{vgraph};{audio_graph}", "-map", "[v]", "-map", "[a]",
           "-t", f"{n / fps:.3f}", "-c:v", "libx264", "-preset", v["preset"], "-crf", str(v["crf"]),
           "-profile:v", "high", "-level", "4.1", "-r", str(fps), "-g", str(fps * 2),
           "-c:a", "aac", "-b:a", v["audio_bitrate"], "-ar", "48000", "-ac", "2",
           "-movflags", "+faststart", "-map_metadata", "-1", "-metadata", "comment=", str(out_mp4)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    cap = cv2.VideoCapture(str(inter))
    sharp, dark_samples = [], []
    i = 0
    try:
        while i < n:
            ok, frame = cap.read()
            if not ok:
                break
            out = reframe.compose(frame, fplan["frames"][i], OW, OH)
            if i % 15 == 0 and fplan["frames"][i][0] == "screen":
                g = cv2.cvtColor(cv2.resize(frame, (160, 90)), cv2.COLOR_BGR2GRAY)
                dark_samples.append(float((g < 60).mean()) > 0.5)
            if i % 15 == 0 and 0.1 * n <= i <= 0.6 * n:
                g = cv2.cvtColor(cv2.resize(out, (270, 480)), cv2.COLOR_BGR2GRAY)
                sharp.append((cv2.Laplacian(g, cv2.CV_64F).var(), i))
            proc.stdin.write(out.tobytes())
            i += 1
    finally:
        cap.release()
        proc.stdin.close()
        err = proc.stderr.read().decode(errors="ignore")
        proc.wait()
    if proc.returncode != 0:
        raise RuntimeError("Final encode failed:\n" + err[-1500:])

    # Cover frame comes from the clip itself (no unrelated thumbnails, no added text).
    t_cover = (max(sharp)[1] if sharp else n // 4) / fps
    run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t_cover:.3f}", "-i", str(inter), "-frames:v", "1",
         "-vf", f"scale={analysis['W']}:{analysis['H']}", str(work / "_cover_src.png")])
    cover = cv2.imread(str(work / "_cover_src.png"))
    if cover is not None:
        cv2.imwrite(str(thumb), reframe.compose(cover, fplan["frames"][min(n - 1, int(t_cover * fps))], OW, OH),
                    [cv2.IMWRITE_JPEG_QUALITY, 92])
    return {"audio": audio_info, "frames_written": i, "frames_planned": n, "framing": {k: fplan[k] for k in (
        "layouts", "face_presence", "face_in_frame", "multi_person", "scene_cuts", "facecam_upscale",
        "facecam_rects", "reaction_punches")}, "style": style["name"],
        "subtitle_phrases": shown, "cover_time": round(t_cover, 2), "intermediate": str(inter),
        "screen_dark_fraction": round(sum(dark_samples) / len(dark_samples), 2) if dark_samples else None}
