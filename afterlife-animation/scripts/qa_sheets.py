"""QA contact sheets from a rendered video (not from the renderer), so what is checked is what was encoded.

  qa/final_2fps_N.png       every half second of the film, 14 per row
  qa/final_boundaries.png   the last frame before and the first frame after every scene cut
Needs Pillow (python -m pip install pillow) and ffmpeg.
"""
import json, pathlib, subprocess, sys
from PIL import Image, ImageDraw

ROOT = pathlib.Path(__file__).resolve().parent.parent
VIDEO = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "deliverables/Afterlife_Final.mp4"
QA = ROOT / "qa"
TW, TH = 180, 320


def frames_at(times):
    out = []
    for t in times:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(0, t):.4f}", "-i", str(VIDEO), "-frames:v", "1", "-vf", f"scale={TW}:{TH}",
                              "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], check=True, capture_output=True).stdout
        out.append(Image.frombytes("RGB", (TW, TH), raw))
    return out


def sheet(imgs, labels, cols, path):
    rows = (len(imgs) + cols - 1) // cols
    S = Image.new("RGB", (cols * TW, rows * (TH + 16)), "black")
    d = ImageDraw.Draw(S)
    for i, (im, lab) in enumerate(zip(imgs, labels)):
        x, y = (i % cols) * TW, (i // cols) * (TH + 16)
        S.paste(im, (x, y)); d.text((x + 4, y + TH + 2), lab, fill="white")
    S.save(path, optimize=True)
    print("wrote", path)


def main():
    QA.mkdir(exist_ok=True)
    ts = [i * 0.5 for i in range(220)]
    per = 56
    for k in range(0, len(ts), per):
        chunk = ts[k:k + per]
        sheet(frames_at(chunk), [f"{t:.1f}s" for t in chunk], 14, QA / f"final_2fps_{k // per + 1}.png")
    scenes = json.load(open(ROOT / "config/afterlife.json"))["scenes"]
    times, labels = [], []
    for a, b in zip(scenes, scenes[1:]):
        times += [b["start"] - 1 / 24, b["start"] + 0.001]
        labels += [f"{a['id']} end", f"{b['id']} {b['start']:.2f}"]
    sheet(frames_at(times), labels, 12, QA / "final_boundaries.png")


if __name__ == "__main__":
    main()
