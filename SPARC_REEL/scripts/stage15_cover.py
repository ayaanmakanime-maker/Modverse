"""Stage 15 - Instagram cover + branding deliverables.

SPARC_COVER.png (1080x1920): a still from the film (the S3 running-workflows shot, original 3D render) graded down,
the official logo on its light card (pixels untouched), "ENGINEER THE FUTURE" / "THE AUTOMATION CLUB OF MPSTME".
Everything important sits inside the central 1080x1350 area the profile grid crops to (y 285-1635).
Also copies SPARC_LOGO_TRANSPARENT.png and SPARC_LOGO_SYMBOL.png to output/.
"""
import shutil
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output"
W, H = 1080, 1920
PIC = ROOT / "cache/render/SPARC_picture.mp4"
if not PIC.exists():
    PIC = ROOT / "cache/render/SPARC_picture_pass0.mp4"
import json
_TL = json.loads((ROOT / "scenes/sparc/timeline.json").read_text())
BG_T = (_TL["marks"]["s3_data"] + 2) / _TL["fps"]  # S3 workflows, before the HUD label types in

bg_png = ROOT / "cache/qc/cover_bg.png"
subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", str(BG_T), "-i", str(PIC), "-frames:v", "1", str(bg_png)], check=True)
bg = Image.open(bg_png).convert("RGB")
# push the workflow graph into the lower third: scale up, then shift down so the type sits on clean void
s, shift = 1.10, 560
big = bg.resize((round(W * s), round(H * s)), Image.LANCZOS)
big = big.crop((round((W * s - W) / 2), 0, round((W * s + W) / 2), H))
img = Image.new("RGBA", (W, H), (8, 5, 20, 255))
img.paste(big.convert("RGBA"), (0, shift))

# grade: void from the top, dissolving into the chip below the text block
grad = Image.new("L", (1, H))
for y in range(H):
    t = y / H
    a = 255 if t < 0.66 else max(0, int(255 * (1 - (t - 0.66) / 0.16) ** 1.4)) if t < 0.82 else 0
    grad.putpixel((0, y), a)
void = Image.new("RGBA", (W, H), (8, 5, 20, 255))
void.putalpha(grad.resize((W, H)))
img.alpha_composite(void)
# faint violet aura behind the type so the top isn't flat
aura = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(aura).ellipse([90, 760, 990, 1360], fill=(48, 16, 107, 150))
img.alpha_composite(aura.filter(ImageFilter.GaussianBlur(140)))
# bottom vignette
vig = Image.new("L", (W, H), 0)
ImageDraw.Draw(vig).rectangle([0, 1640, W, H], fill=170)
vig = vig.filter(ImageFilter.GaussianBlur(90))
shade = Image.new("RGBA", (W, H), (8, 5, 20, 255))
shade.putalpha(vig)
img.alpha_composite(shade)

# logo card (official artwork on its light card), with a soft violet bloom like the film's LogoCard
card = Image.open(ROOT / "assets/branding/SPARC_LOGO_REVEAL_CARD.png").convert("RGBA")
cw = 700
ch = round(card.height * cw / card.width)
card = card.resize((cw, ch), Image.LANCZOS)
mask = Image.new("L", (cw, ch), 0)
ImageDraw.Draw(mask).rounded_rectangle([0, 0, cw - 1, ch - 1], 34, fill=255)
card.putalpha(Image.composite(card.getchannel("A"), Image.new("L", (cw, ch), 0), mask))
cx, cy = W // 2, 560
x0, y0 = cx - cw // 2, cy - ch // 2
bloom = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(bloom).rounded_rectangle([x0 - 10, y0 - 10, x0 + cw + 10, y0 + ch + 10], 44, fill=(180, 76, 255, 150))
img.alpha_composite(bloom.filter(ImageFilter.GaussianBlur(46)))
img.alpha_composite(card, (x0, y0))


def font(path, size, wght):
    f = ImageFont.truetype(str(ROOT / path), size)
    try:
        f.set_variation_by_axes([wght])
    except Exception:
        pass
    return f


d = ImageDraw.Draw(img)
disp = font("assets/fonts/SpaceGrotesk-VF.ttf", 128, 700)
sub = font("assets/fonts/Manrope-VF.ttf", 38, 800)


def centred(text, y, f, fill, tracking=0):
    widths = [d.textlength(c, font=f) for c in text]
    tw = sum(widths) + tracking * (len(text) - 1)
    x = (W - tw) / 2
    for c, w in zip(text, widths):
        d.text((x, y), c, font=f, fill=fill)
        x += w + tracking


y1 = y0 + ch + 92
centred("ENGINEER", y1, disp, "#F5F3FF", 2)
centred("THE FUTURE", y1 + 132, disp, "#B44CFF", 2)
# divider + sub line
ly = y1 + 132 + 168
d.rounded_rectangle([W // 2 - 60, ly, W // 2 + 60, ly + 5], 3, fill="#F21B60")
centred("THE AUTOMATION CLUB OF MPSTME", ly + 34, sub, "#F5F3FF", 5)

OUT.mkdir(exist_ok=True)
img.convert("RGB").save(OUT / "SPARC_COVER.png", optimize=True)
for n in ("SPARC_LOGO_TRANSPARENT.png", "SPARC_LOGO_SYMBOL.png"):
    shutil.copy2(ROOT / "assets/branding" / n, OUT / n)
print("cover:", OUT / "SPARC_COVER.png", "text block ends at y =", ly + 34 + 50)
