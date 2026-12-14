"""Assemble the teaser deliverables from the rendered picture and the mastered soundscape.

    .venv/bin/python scripts/package-deliverables.py [renders/parts/picture_full.mp4]

Writes to renders/:
  NIRMAAN_27_TEASER_FINAL.mp4     1080x1920, 60 fps, 960 frames (16 s), H.264 (picture stream copied, never re-encoded)
                                  + AAC 320 kb/s 48 kHz stereo, +faststart
  NIRMAAN_27_TEASER_PREVIEW.mp4   540x960 lightweight preview with the same audio
  NIRMAAN_27_TEASER_COVER.png     the final frame (designed to work as the poster), 1080x1920
  NIRMAAN_27_STORYBOARD.png       3 frames from each of the 4 scenes, pulled from the FINAL file
and the QA frames to reports/qa_frames/ (full size + a 390 px-wide phone-size copy). The brief's QA moments (1, 3, 4.5,
6 and 8.5 s of the original 10 s cut) are mapped through the story clock (timeline.json storyMap) to the same
moments of the 16 s cut: about 2.8, 6.0, 8.0, 10.25 and 13.86 s.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
TL = json.loads((ROOT / "src/config/timeline.json").read_text())
FPS, NFR = TL["fps"], TL["durationInFrames"]
TOTAL = NFR / FPS
OUT = ROOT / "renders"
PIC = Path(sys.argv[1]) if len(sys.argv) > 1 else OUT / "parts/picture_full.mp4"
AUDIO = ROOT / "assets/audio/teaser_mix.wav"
FINAL = OUT / "NIRMAAN_27_TEASER_FINAL.mp4"
MAP = TL["storyMap"]


def to_real(story: float) -> float:
    for (ra, sa), (rb, sb) in zip(MAP, MAP[1:]):
        if story <= sb:
            return ra + (story - sa) / (sb - sa) * (rb - ra)
    return MAP[-1][0] + story - MAP[-1][1]


# the brief's QA moments in the original 10 s design (story frames at 60 fps), as real seconds in this cut
QA_TIMES = [round(to_real(s_ * 60) / 60, 2) for s_ in (1.0, 3.0, 4.5, 6.0, 8.5)]


def run(cmd):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"failed: {' '.join(map(str, cmd))}\n{r.stderr[-2000:]}")
    return r.stdout


def frame(n: int, png: Path):
    run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", FINAL, "-vf", f"select=eq(n\\,{n})", "-frames:v", "1", "-fps_mode", "passthrough", png])


def font(size, bold=False):
    try:
        return ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/DejaVuSans{'-Bold' if bold else ''}.ttf", size)
    except OSError:
        return ImageFont.load_default(size=size)


def main():
    OUT.mkdir(exist_ok=True)
    run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", PIC, "-i", AUDIO, "-map", "0:v:0", "-map", "1:a:0",
         "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-ac", "2", "-t", f"{TOTAL:.3f}",
         "-metadata", "title=NIRMAAN '27 - The Reveal", "-movflags", "+faststart", FINAL])
    print("->", FINAL.relative_to(ROOT))
    prev = OUT / "NIRMAAN_27_TEASER_PREVIEW.mp4"
    run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", FINAL, "-vf", "scale=540:960:flags=lanczos", "-c:v", "libx264", "-preset", "slow",
         "-crf", "23", "-pix_fmt", "yuv420p", "-r", FPS, "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
         "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", prev])
    print("->", prev.relative_to(ROOT))

    tmp = OUT / "parts/frames"
    tmp.mkdir(parents=True, exist_ok=True)
    frame(NFR - 1, tmp / "last.png")
    Image.open(tmp / "last.png").convert("RGB").save(OUT / "NIRMAAN_27_TEASER_COVER.png", optimize=True)
    print("-> renders/NIRMAAN_27_TEASER_COVER.png (final frame)")

    # QA frames: full size and phone size
    qa = ROOT / "reports/qa_frames"
    qa.mkdir(parents=True, exist_ok=True)
    for old in qa.glob("*.png"):  # frames from an earlier cut
        old.unlink()
    for s in QA_TIMES:
        n = int(round(s * FPS))
        p = qa / f"t{s:04.1f}s_f{n:03d}.png"
        frame(n, p)
        Image.open(p).convert("RGB").resize((390, 693), Image.LANCZOS).save(qa / f"t{s:04.1f}s_f{n:03d}_phone390.png")
    print("-> reports/qa_frames/")

    # storyboard
    tw, th, pad, head = 300, 533, 14, 100
    scenes = TL["scenes"]
    W = len(scenes) * (tw + pad) + pad
    H = head + 3 * (th + 30) + pad + 30
    sheet = Image.new("RGB", (W, H), (16, 9, 31))
    d = ImageDraw.Draw(sheet)
    d.text((pad, 18), "NIRMAAN ’27 — The Reveal: storyboard", fill=(255, 224, 163), font=font(24, True))
    d.text((pad, 50), "frames pulled from NIRMAAN_27_TEASER_FINAL.mp4", fill=(200, 190, 230), font=font(16))
    for i, s in enumerate(scenes):
        a, b = s["from"], s["to"] - 1
        x = pad + i * (tw + pad)
        d.text((x, head - 26), f"{i + 1}. {s['name']}  {a / FPS:.2f}–{s['to'] / FPS:.2f}s", fill=(248, 245, 255), font=font(15))
        for j, k in enumerate((0.2, 0.6, 0.97)):
            fr = a + int((b - a) * k)
            png = tmp / f"{fr:04d}.png"
            frame(fr, png)
            y = head + j * (th + 30)
            sheet.paste(Image.open(png).convert("RGB").resize((tw, th), Image.LANCZOS), (x, y))
            d.text((x, y + th + 6), f"f{fr}  {fr / FPS:05.2f}s", fill=(200, 190, 230), font=font(15))
    sheet.save(OUT / "NIRMAAN_27_STORYBOARD.png", optimize=True)
    print("-> renders/NIRMAAN_27_STORYBOARD.png")


if __name__ == "__main__":
    main()
