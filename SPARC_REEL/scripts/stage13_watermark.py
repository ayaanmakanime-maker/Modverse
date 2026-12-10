"""Stage 13 - watermark asset: the official logo mark (pixels untouched, only resized) on a soft light plate.

The logo's navy line work disappears on the film's dark purple, so per the brief ("backing plate if needed")
it sits on a #F5F3FF rounded plate. Output is drawn at 2x for a crisp downscale in the compositor.
Writes project_files/openfilm/assets/watermark.png and reports/watermark.json (placement in frame pixels).
"""
import json
from pathlib import Path

import yaml
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
CFG = yaml.safe_load((ROOT / "configuration/sparc.yaml").read_text())
WM = CFG["branding"]["watermark"]
K = 2  # supersample
logo = Image.open(ROOT / WM["source"]).convert("RGBA")
lw = WM["width"] * K
lh = round(logo.height * lw / logo.width)
logo = logo.resize((lw, lh), Image.LANCZOS)
pad, rad, sh = WM["plate_pad"] * K, WM["plate_radius"] * K, 4 * K
pw, ph = lw + 2 * pad, lh + 2 * pad
out = Image.new("RGBA", (pw + 2 * sh, ph + 2 * sh), (0, 0, 0, 0))
shadow = Image.new("L", out.size, 0)
ImageDraw.Draw(shadow).rounded_rectangle([sh, sh + K * 2, sh + pw, sh + ph + K * 2], rad, fill=110)
shadow = shadow.filter(ImageFilter.GaussianBlur(sh / 2))
out.paste(Image.new("RGBA", out.size, (8, 5, 20, 255)), (0, 0), shadow)
plate = Image.new("RGBA", out.size, (0, 0, 0, 0))
ImageDraw.Draw(plate).rounded_rectangle([sh, sh, sh + pw, sh + ph], rad, fill=(245, 243, 255, round(255 * WM["plate_opacity"])))
out.alpha_composite(plate)
out.alpha_composite(logo, (sh + pad, sh + pad))
dst = ROOT / "project_files/openfilm/assets"
dst.mkdir(parents=True, exist_ok=True)
out.save(dst / "watermark.png")
place = {"left": WM["x"] - WM["plate_pad"] - sh // K, "top": WM["y"] - WM["plate_pad"] - sh // K,
         "width": out.width // K, "height": out.height // K,
         "plate_box": [WM["x"] - WM["plate_pad"], WM["y"] - WM["plate_pad"], pw // K, ph // K],
         "logo_box": [WM["x"], WM["y"], WM["width"], lh // K],
         "logo_width_pct_of_frame": round(100 * WM["width"] / CFG["video"]["width"], 1),
         "plate_width_pct_of_frame": round(100 * (pw // K) / CFG["video"]["width"], 1)}
(ROOT / "reports/watermark.json").write_text(json.dumps(place, indent=1))
print(place)
