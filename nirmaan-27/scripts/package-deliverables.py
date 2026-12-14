"""Assemble the deliverables from the rendered picture and the audio mixes.

    .venv/bin/python scripts/package-deliverables.py [renders/parts/picture_full.mp4]

Writes to renders/:
  NIRMAAN_27_FINAL_1080x1920.mp4   picture + final mix (voice, music, SFX), AAC 320 kb/s 48 kHz stereo, +faststart
  NIRMAAN_27_MUSIC_ONLY.mp4        same picture, music + SFX only (no voice)
  NIRMAAN_27_PREVIEW.mp4           540x960 lightweight preview with the final mix
  NIRMAAN_27_COVER.png             1080x1920 cover still (the "Cover" composition, rendered at full size)
  NIRMAAN_27_STORYBOARD.png        contact sheet: 3 frames from each of the 8 scenes, pulled from the FINAL file
The picture stream is copied, never re-encoded, so FINAL and MUSIC_ONLY are frame-identical.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
P = json.loads((ROOT / "src/config/production.json").read_text())
FPS, TOTAL = P["fps"], P["durationInFrames"] / P["fps"]
OUT = ROOT / "renders"
PIC = Path(sys.argv[1]) if len(sys.argv) > 1 else OUT / "parts/picture_full.mp4"
AUD = ROOT / "assets/audio"


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"failed: {' '.join(map(str, cmd))}\n{r.stderr[-2000:]}")
    return r.stdout


def mux(audio: Path, out: Path):
    run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", PIC, "-i", audio, "-map", "0:v:0", "-map", "1:a:0",
         "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-ac", "2", "-t", f"{TOTAL:.3f}",
         "-metadata", "title=NIRMAAN '27 — Build Beyond Boundaries", "-movflags", "+faststart", out])
    print("->", out.relative_to(ROOT))


def main():
    OUT.mkdir(exist_ok=True)
    final = OUT / "NIRMAAN_27_FINAL_1080x1920.mp4"
    mux(AUD / "mix_final.wav", final)
    mux(AUD / "mix_music_only.wav", OUT / "NIRMAAN_27_MUSIC_ONLY.mp4")
    run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", final, "-vf", "scale=540:960:flags=lanczos", "-c:v", "libx264", "-preset", "slow",
         "-crf", "24", "-pix_fmt", "yuv420p", "-r", str(FPS), "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
         "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", OUT / "NIRMAAN_27_PREVIEW.mp4"])
    print("-> renders/NIRMAAN_27_PREVIEW.mp4")

    # cover: render the Cover composition at full size
    tmp = OUT / "parts"
    run(["npx", "tsx", ROOT / "scripts/render.ts", "stills", "0", "--comp", "Cover", "--scale", "1", "--out", tmp])
    Image.open(tmp / "Cover_0000.png").convert("RGB").save(OUT / "NIRMAAN_27_COVER.png", optimize=True)
    print("-> renders/NIRMAAN_27_COVER.png")

    # storyboard from the final file
    frames_dir = tmp / "storyboard"
    frames_dir.mkdir(exist_ok=True)
    tw, th = 300, 533
    def font(size, bold=False):
        for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",):
            try:
                return ImageFont.truetype(p, size)
            except OSError:
                pass
        return ImageFont.load_default(size=size)
    f_title, f_small = font(24, True), font(17)
    scenes = P["scenes"]
    pad, head = 14, 100
    W = len(scenes) * (tw + pad) + pad
    H = head + 3 * (th + 30) + pad + 40
    sheet = Image.new("RGB", (W, H), (16, 9, 31))
    d = ImageDraw.Draw(sheet)
    d.text((pad, 18), "NIRMAAN ’27 — storyboard (frames pulled from NIRMAAN_27_FINAL_1080x1920.mp4)", fill=(255, 224, 163), font=f_title)
    for i, s in enumerate(scenes):
        a, b = s["from"], s["to"] - 1
        picks = [a + int((b - a) * k) for k in (0.18, 0.55, 0.96)]
        x = pad + i * (tw + pad)
        for j, fr in enumerate(picks):
            png = frames_dir / f"{fr:04d}.png"
            run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", final, "-vf", f"select=eq(n\\,{fr})", "-frames:v", "1", "-fps_mode", "passthrough", png])
            im = Image.open(png).convert("RGB").resize((tw, th), Image.LANCZOS)
            y = head + j * (th + 30)
            sheet.paste(im, (x, y))
            d.text((x, y + th + 6), f"f{fr}  {fr / FPS:05.2f}s", fill=(200, 190, 230), font=f_small)
        d.text((x, head - 26), f"{i + 1}. {s['name']}  {a / FPS:.0f}–{s['to'] / FPS:.0f}s", fill=(248, 245, 255), font=f_small)
    sheet.save(OUT / "NIRMAAN_27_STORYBOARD.png", optimize=True)
    print("-> renders/NIRMAAN_27_STORYBOARD.png")


if __name__ == "__main__":
    main()
