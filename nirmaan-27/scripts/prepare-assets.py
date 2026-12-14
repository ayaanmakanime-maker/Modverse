"""Asset preparation: official logos and fonts for the NIRMAAN '27 reel.

Inputs (supplied by the organisers, kept untouched in assets/originals/):
  nirmaan27_event_poster.jpg  - the event poster (1265x729), source of every institutional, collaborator and partner logo
  sparc_logo_official.jpg     - the official SPARC logo (navy / red on white)

What this does, without redrawing or recolouring any logo:
  1. Crops each logo from the poster at its exact position.
  2. Upscales the crop 2x with Lanczos (no AI, no detail invented) so it stays smooth at its on-screen size.
  3. Removes the poster's gradient behind it by *difference matting*: the background under the logo is rebuilt
     from the surrounding poster pixels (OpenCV inpainting), and each pixel's alpha is solved from
     how far it departs from that background. The logo's own pixels keep their original colour.
     Closed shapes that the poster fills with dark ink (the Notion cube's "N", the Unstop roundel's "un",
     the NMIMS crest) are filled back in from the original pixels, so nothing is lost.
  4. Checks fidelity: re-composites every cut-out over its estimated background and measures the difference
     against the original crop (reports/logo_fidelity.json). A logo that fails the check is shipped as its
     original rectangular crop instead.
  5. Official SPARC logo: the white page around it is keyed out the same way (foreground over white); colours untouched.
  6. Copies the OFL fonts from @fontsource into public/fonts.

Run:  .venv/bin/python scripts/prepare-assets.py
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
ORIG = ROOT / "assets/originals"
OUT = ROOT / "assets/logos"
PUB = ROOT / "public/logos"
REP = ROOT / "reports"
for d in (OUT, PUB, REP, ROOT / "public/fonts", ROOT / "assets/fonts"):
    d.mkdir(parents=True, exist_ok=True)

poster = np.asarray(Image.open(ORIG / "nirmaan27_event_poster.jpg").convert("RGB")).astype(np.float32)

# name: (x0, y0, x1, y1) in poster pixels, plus hole-fill boxes (in the same coordinates) for dark ink inside shapes
LOGOS = {
    "nmims": dict(box=(26, 18, 206, 92), fill=[(30, 22, 80, 90)], color=[(30, 22, 80, 90), (82, 60, 206, 90)]),
    "mpstme": dict(box=(222, 12, 556, 92), fill=[], color=[]),
    "sparc_poster": dict(box=(892, 10, 1060, 118), fill=[], color=[]),
    "shebuilds": dict(box=(1072, 4, 1252, 114), fill=[], color=[(1165, 5, 1236, 110), (1220, 5, 1252, 46)]),
    "unstop": dict(box=(26, 600, 200, 676), fill=[(30, 604, 96, 676)], color=[(30, 604, 96, 676)]),
    "notion": dict(box=(250, 584, 446, 652), fill=[(254, 584, 320, 652)], color=[(254, 584, 320, 652)]),
    "notion_docpartner": dict(box=(243, 672, 448, 696), fill=[], color=[]),
    "drrashel": dict(box=(770, 604, 1022, 668), fill=[], color=[]),
    "ifoc": dict(box=(1056, 609, 1248, 670), fill=[], color=[]),
}
SCALE = 2


def estimate_background(crop: np.ndarray, color_boxes: list[tuple[int, int, int, int]]) -> np.ndarray:
    """Background under the logo, rebuilt from the surrounding poster pixels by inpainting (cv2 Telea).
    The logo mask starts from white ink (min channel high) and, inside the colour boxes, anything that departs
    from a smoothed background; it is grown, re-estimated and grown again."""
    img = crop.clip(0, 255).astype(np.uint8)
    mask = (crop.min(-1) > 135).astype(np.uint8)
    cmask = np.zeros(mask.shape, np.uint8)
    for x0, y0, x1, y1 in color_boxes:
        cmask[y0:y1, x0:x1] = 1
    mask = np.maximum(mask, cmask)  # colour boxes (crest, mascot, icons) are rebuilt entirely from outside
    bg = None
    for it in range(3):
        m = np.maximum(cv2.dilate(mask, np.ones((5, 5), np.uint8), iterations=2), cmask)
        bg = cv2.inpaint(img, m, 9, cv2.INPAINT_TELEA).astype(np.float32)
        bg = cv2.GaussianBlur(bg, (0, 0), 3)
        res = np.linalg.norm(crop - bg, axis=-1)
        mask = ((crop.min(-1) > 135) | ((res > 28) & (cmask > 0)) | ((crop.mean(-1) - bg.mean(-1)) > 40)).astype(np.uint8)
    return bg


def matte(crop: np.ndarray, bg: np.ndarray, color_boxes, white=np.array([250, 248, 252], np.float32)) -> tuple[np.ndarray, np.ndarray]:
    """White ink: alpha from projection onto (white - background); colour taken as white (removes JPEG chroma noise).
    Inside colour boxes (crest, mascot, icons): alpha also from the residual colour, colour recovered by un-premultiplying."""
    d = crop - bg
    fb = white - bg
    a_w = np.clip((d * fb).sum(-1) / np.maximum((fb * fb).sum(-1), 1.0), 0, 1)
    a = a_w.copy()
    fg = np.broadcast_to(white, crop.shape).copy()
    for x0, y0, x1, y1 in color_boxes:
        sd, sb, sc = d[y0:y1, x0:x1], bg[y0:y1, x0:x1], crop[y0:y1, x0:x1]
        aw = a_w[y0:y1, x0:x1]
        resid = np.linalg.norm(sd - aw[..., None] * fb[y0:y1, x0:x1], axis=-1)
        ac = np.clip((resid - 22.0) / 30.0, 0, 1)
        sa = np.maximum(aw, ac)
        a[y0:y1, x0:x1] = sa
        rec = sb + sd / np.maximum(sa[..., None], 1e-3)
        fg[y0:y1, x0:x1] = np.where((ac > aw)[..., None], rec, fg[y0:y1, x0:x1])
    a = np.where(a < 0.06, 0.0, a)
    # drop faint blobs (light streaks in the poster background), keep every component that has real ink
    n, lab, st, _ = cv2.connectedComponentsWithStats((a > 0).astype(np.uint8), connectivity=8)
    peak = np.zeros(n)
    np.maximum.at(peak, lab.ravel(), a.ravel())
    a = np.where(peak[lab] < 0.25, 0.0, a)
    return np.clip(a, 0, 1), np.clip(fg, 0, 255)


def fill_holes(alpha: np.ndarray, fg: np.ndarray, crop: np.ndarray, region: tuple[int, int, int, int]):
    """Inside `region`, pixels enclosed by the logo's own outline are restored opaque with their original colour."""
    x0, y0, x1, y1 = region
    sub = (alpha[y0:y1, x0:x1] > 0.5).astype(np.uint8)
    if sub.sum() == 0:
        return
    # close small gaps, then flood-fill from the border: whatever is not reached is enclosed
    closed = cv2.morphologyEx(sub, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    pad = np.pad(closed, 1)
    flood = pad.copy()
    mask = np.zeros((pad.shape[0] + 2, pad.shape[1] + 2), np.uint8)
    cv2.floodFill(flood, mask, (0, 0), 2)
    enclosed = (flood[1:-1, 1:-1] == 0)
    enclosed = cv2.dilate(enclosed.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & ~(sub.astype(bool))
    ys, xs = np.nonzero(enclosed)
    alpha[y0 + ys, x0 + xs] = 1.0
    fg[y0 + ys, x0 + xs] = crop[y0 + ys, x0 + xs]


def save_rgba(name: str, fg: np.ndarray, alpha: np.ndarray):
    rgba = np.dstack([fg, alpha * 255]).round().clip(0, 255).astype(np.uint8)
    ys, xs = np.nonzero(alpha > 0.02)
    pad = 4
    y0, y1 = max(0, ys.min() - pad), min(alpha.shape[0], ys.max() + pad + 1)
    x0, x1 = max(0, xs.min() - pad), min(alpha.shape[1], xs.max() + pad + 1)
    img = Image.fromarray(rgba[y0:y1, x0:x1], "RGBA")
    img.save(OUT / f"{name}.png", optimize=True)
    shutil.copy(OUT / f"{name}.png", PUB / f"{name}.png")
    return img.size


report = {"method": "crop -> 2x Lanczos -> difference matting over an inpainted background; white ink kept white, coloured ink keeps its original colour", "logos": {}}
sheet = []
for name, spec in LOGOS.items():
    x0, y0, x1, y1 = spec["box"]
    raw = Image.fromarray(poster[y0:y1, x0:x1].astype(np.uint8))
    up = np.asarray(raw.resize((raw.width * SCALE, raw.height * SCALE), Image.LANCZOS)).astype(np.float32)
    cb = [((cx0 - x0) * SCALE, (cy0 - y0) * SCALE, (cx1 - x0) * SCALE, (cy1 - y0) * SCALE) for cx0, cy0, cx1, cy1 in spec["color"]]
    bg = estimate_background(up, cb)
    alpha, fg = matte(up, bg, cb)
    for fx0, fy0, fx1, fy1 in spec["fill"]:
        fill_holes(alpha, fg, up, ((fx0 - x0) * SCALE, (fy0 - y0) * SCALE, (fx1 - x0) * SCALE, (fy1 - y0) * SCALE))
    recomposite = fg * alpha[..., None] + bg * (1 - alpha[..., None])
    Y = np.array([0.299, 0.587, 0.114], np.float32)
    err = np.abs((recomposite - up) @ Y)  # luminance: white ink is stored as clean white, so JPEG chroma noise is not an error
    ink = alpha > 0.5
    stats = {
        "poster_box": spec["box"],
        "mean_abs_error": round(float(err.mean()), 2),
        "p99_abs_error": round(float(np.percentile(err, 99)), 2),
        "ink_pixels": int(ink.sum()),
    }
    ok = stats["mean_abs_error"] < 4.0 and stats["p99_abs_error"] < 30
    if ok:
        size = save_rgba(name, fg, alpha)
        stats["output"] = f"assets/logos/{name}.png"
    else:  # fall back to the untouched rectangular crop
        raw.resize((raw.width * SCALE, raw.height * SCALE), Image.LANCZOS).save(OUT / f"{name}.png")
        shutil.copy(OUT / f"{name}.png", PUB / f"{name}.png")
        size = (raw.width * SCALE, raw.height * SCALE)
        stats["output"] = f"assets/logos/{name}.png (rectangular crop: matting check failed)"
    stats["size_px"] = list(size)
    stats["pass"] = ok
    report["logos"][name] = stats
    print(f"{name:18s} {size}  err mean {stats['mean_abs_error']:5.2f} p99 {stats['p99_abs_error']:5.1f}  {'cut-out' if ok else 'CROP'}")

# official SPARC logo: navy/red art on a white page -> key the page out (foreground over white), colours untouched
src = np.asarray(Image.open(ORIG / "sparc_logo_official.jpg").convert("RGB")).astype(np.float32)
paper = np.array([255, 255, 255], np.float32)
dist = (paper - src).max(-1)  # how far below white
alpha = np.clip((dist - 10) / 70.0, 0, 1)
fg = np.where(alpha[..., None] > 1e-3, paper - (paper - src) / np.maximum(alpha[..., None], 1e-3), 0)
size = save_rgba("sparc_official", np.clip(fg, 0, 255), alpha)
report["logos"]["sparc_official"] = {"source": "assets/originals/sparc_logo_official.jpg", "method": "white page keyed out; colours untouched", "size_px": list(size)}
print(f"{'sparc_official':18s} {size}")

# Official NMIMS | MPSTME lockup (vector art from MPSTME's own 2025-26 placement brochure, page 1, downloaded from
# https://engineering.nmims.edu/wp-content/uploads/2025/08/Engineering-Placement-Brochure-29.pdf). The poster's copy of
# this lockup is only ~180 px wide and comes with orange bleed from the poster gradient, so the reel uses this sharp
# original instead. It is shown exactly as NMIMS shows it on its own dark covers: full colour on a white rounded plate.
# Nothing is recoloured or redrawn: the lockup is only scaled (Lanczos) and composited onto white.
lock_src = ORIG / "nmims_mpstme_lockup_official.png"
pdf = ORIG / "mpstme_placement_brochure_2025-26.pdf"
if not lock_src.exists() and pdf.exists() and shutil.which("pdftoppm"):
    import subprocess, tempfile
    with tempfile.TemporaryDirectory() as td:
        subprocess.run(["pdftoppm", "-f", "1", "-l", "1", "-r", "600", "-x", "0", "-y", "300", "-W", "3200", "-H", "600", "-png", str(pdf), f"{td}/p"], check=True)
        pg = Image.open(f"{td}/p-01.png").convert("RGB")
        a = np.asarray(pg).astype(int)
        m = a.min(2) < 235
        m[:, 2990:] = False  # right of the white plate is cover artwork
        ys, xs = np.nonzero(m)
        pg.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)).save(lock_src)
if lock_src.exists():
    lk = Image.open(lock_src).convert("RGB")
    lw, lh = lk.size
    px, py = int(0.30 * lh), int(0.24 * lh)  # clear space around the lockup
    W0, H0 = lw + 2 * px, lh + 2 * py
    plate = Image.new("RGBA", (W0, H0), (0, 0, 0, 0))
    mask = Image.new("L", (W0, H0), 0)
    from PIL import ImageDraw
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, W0 - 1, H0 - 1), radius=int(0.26 * lh), fill=255)
    white = Image.new("RGBA", (W0, H0), (255, 255, 255, 255))
    plate.paste(white, (0, 0), mask)
    plate.paste(lk, (px, py))
    plate.putalpha(mask)
    target_w = 1800  # ~2.5x the largest on-screen width (700 px), so it stays crisp after scaling
    plate = plate.resize((target_w, round(H0 * target_w / W0)), Image.LANCZOS)
    for d in (ROOT / "assets/logos", ROOT / "public/logos"):
        plate.save(d / "nmims_mpstme_plate.png", optimize=True)
    report["logos"]["nmims_mpstme_plate"] = {"source": "assets/originals/nmims_mpstme_lockup_official.png (vector page of the official MPSTME brochure, rendered at 600 dpi)",
                                             "method": "full-colour official lockup on a white rounded plate; scaled only", "size_px": list(plate.size)}
    print(f"{'nmims_mpstme_plate':18s} {plate.size}")

# ---------------------------------------------------------------------------------------------------------------
# Sharp ("HD") logo versions. The poster's logos are only 60-180 px wide, so on a 1080 px canvas they look soft.
# Where an official vector or larger original exists it replaces the poster crop; otherwise the poster cut-out is
# upscaled and only its edges are tightened. Nothing is redrawn, re-lettered or re-proportioned; colours follow the
# treatment the poster itself uses on the dark background (white / reversed artwork).
import subprocess


def rasterise_svg(svg_text: str, width: int) -> Image.Image:
    """SVG -> RGBA via sharp (librsvg), already a project dependency."""
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        sp, pp = Path(td) / "in.svg", Path(td) / "out.png"
        sp.write_text(svg_text)
        import re
        vb_w = float(re.search(r'viewBox="[\d.\s-]+?\s([\d.]+)\s[\d.]+"', svg_text).group(1))
        density = 72.0 * width / vb_w * 1.25  # rasterise slightly above the target, then Lanczos down
        js = "require('sharp')(process.argv[1],{density:+process.argv[4]}).resize({width:+process.argv[3]}).png().toFile(process.argv[2]).catch(e=>{console.error(e);process.exit(1)})"
        subprocess.run(["node", "-e", js, str(sp), str(pp), str(width), f"{density:.2f}"], check=True, cwd=ROOT)
        return Image.open(pp).convert("RGBA").copy()


def trim(img: Image.Image, pad: int = 6) -> Image.Image:
    a = np.asarray(img)[..., 3]
    ys, xs = np.nonzero(a > 4)
    return img.crop((max(0, xs.min() - pad), max(0, ys.min() - pad), min(img.width, xs.max() + pad + 1), min(img.height, ys.max() + pad + 1)))


def save_hd(name: str, img: Image.Image, info: dict):
    img = trim(img)
    for d in (OUT, PUB):
        img.save(d / f"{name}.png", optimize=True)
    report["logos"][name] = {**info, "size_px": list(img.size)}
    print(f"{name:18s} {img.size}  (sharp)")


# Unstop: official SVG (unstop.com CDN). The poster shows it reversed for a dark background: white roundel with dark
# "un", white "stop". The roundel's "un" is cut out of the circle, so a dark disc behind the circle gives exactly that.
uns = (ORIG / "unstop_logo_official.svg").read_text()
uns = uns.replace("fill:#1C4980", "fill:#FFFFFF").replace("<g>", '<g><circle cx="397.6" cy="398" r="384" fill="#0A0A0C"/>', 1)
save_hd("unstop_hd", rasterise_svg(uns, 1400), {"source": "assets/originals/unstop_logo_official.svg (https://d8it4huxumps7.cloudfront.net/uploads/images/unstop/svg/unstop-logo.svg)",
                                              "method": "official vector, reversed as on the poster (white roundel + dark 'un', white 'stop')"})

# Notion: official block sticker (the white-outlined cube Notion publishes for dark backgrounds) + the official
# lockup's wordmark in white, laid out with the lockup's own spacing and vertical alignment.
K = 2  # render scale vs the lockup's 892x254 viewBox
lock = rasterise_svg((ORIG / "notion_lockup_official.svg").read_text().replace('fill="#000"', 'fill="#fff"'), 892 * K)
word = lock.crop((300 * K, 0, lock.width, lock.height))  # cube occupies x < 245 in the viewBox, the wordmark starts at ~315
cube_h = int(254 * K * 278 / 254 * 1.0)  # sticker drawn so its inner cube matches the lockup cube height
stick = rasterise_svg((ORIG / "notion_block_sticker_official.svg").read_text(), round(cube_h * 269 / 278))
gap = 300 * K - 245 * K
canvas = Image.new("RGBA", (stick.width + gap + word.width, max(stick.height, lock.height)), (0, 0, 0, 0))
cy = canvas.height // 2
canvas.alpha_composite(stick, (0, cy - stick.height // 2))
canvas.alpha_composite(word, (stick.width + gap - (300 * K - 300 * K), cy - lock.height // 2))
save_hd("notion_hd", canvas, {"source": "assets/originals/notion_lockup_official.svg + notion_block_sticker_official.svg (notion.com/front-static/shared/logos/)",
                              "method": "official sticker cube + official wordmark set in white for the dark background"})

# SPARC: white version (the poster's treatment) built from the official full-resolution art instead of the 168 px
# poster crop. Alpha = how far each pixel is from the white page; shapes are exactly the official ones.
sp_src = Image.open(ORIG / "sparc_logo_official.jpg").convert("RGB")
sp_up = np.asarray(sp_src.resize((sp_src.width * 2, sp_src.height * 2), Image.LANCZOS)).astype(np.float32)
sp_a = np.clip(((255.0 - sp_up.min(-1)) - 18.0) / 60.0, 0, 1)
n, lab, st, _ = cv2.connectedComponentsWithStats((sp_a > 0.3).astype(np.uint8), connectivity=8)
keep = np.zeros(n, bool)
keep[1:] = st[1:, cv2.CC_STAT_AREA] >= 40  # drop isolated JPEG specks on the page
sp_a = np.where(keep[lab] | (sp_a > 0.9), sp_a, 0.0) * (cv2.dilate(keep[lab].astype(np.uint8), np.ones((5, 5), np.uint8)) > 0)
sp_rgba = np.dstack([np.full(sp_a.shape + (3,), 255, np.float32), sp_a * 255]).round().astype(np.uint8)
save_hd("sparc_white_hd", Image.fromarray(sp_rgba, "RGBA"), {"source": "assets/originals/sparc_logo_official.jpg",
                                                              "method": "official art keyed off its white page, shown in white as on the poster"})


# No official high-resolution source found (SheBuilds' own site serves a 124 px file, smaller than the poster's;
# Dr. Rashel and i-FOC have no official site to source from): the poster cut-out is upscaled 3x more (Lanczos,
# premultiplied) and its alpha edge is tightened with a smoothstep. No shapes are added or redrawn.
def refine(name: str, factor: int = 3, lo: float = 0.22, hi: float = 0.78, sharpen: float = 0.0):
    im = np.asarray(Image.open(OUT / f"{name}.png").convert("RGBA")).astype(np.float32) / 255
    a = im[..., 3:4]
    pm = np.dstack([im[..., :3] * a, a])
    H, W = pm.shape[:2]
    up = cv2.resize(pm, (W * factor, H * factor), interpolation=cv2.INTER_LANCZOS4).clip(0, 1)
    ua = up[..., 3]
    rgb = up[..., :3] / np.maximum(ua[..., None], 1e-4)
    if sharpen > 0:
        rgb = (rgb + sharpen * (rgb - cv2.GaussianBlur(rgb, (0, 0), factor * 0.9))).clip(0, 1)
    t = np.clip((ua - lo) / (hi - lo), 0, 1)
    na = t * t * (3 - 2 * t)
    out = np.dstack([rgb, na]) * 255
    save_hd(f"{name}_hd", Image.fromarray(out.round().clip(0, 255).astype(np.uint8), "RGBA"),
            {"source": f"assets/logos/{name}.png (poster cut-out)", "method": f"{factor}x premultiplied Lanczos + edge tightening (smoothstep {lo}-{hi}); nothing redrawn"})


refine("shebuilds", sharpen=0.5)
refine("drrashel", lo=0.12, hi=0.66)
refine("ifoc", lo=0.06, hi=0.56)

# fonts (SIL OFL 1.1) from @fontsource
FONTS = {
    "cinzel": ["cinzel-latin-500-normal", "cinzel-latin-600-normal", "cinzel-latin-700-normal"],
    "inter": ["inter-latin-400-normal", "inter-latin-500-normal", "inter-latin-600-normal", "inter-latin-700-normal", "inter-latin-800-normal", "inter-latin-900-normal"],
    "noto-serif-devanagari": ["noto-serif-devanagari-devanagari-600-normal", "noto-serif-devanagari-devanagari-700-normal", "noto-serif-devanagari-devanagari-800-normal"],
    "noto-sans-devanagari": ["noto-sans-devanagari-devanagari-700-normal"],
    "tiro-devanagari-hindi": ["tiro-devanagari-hindi-devanagari-400-normal"],
    "rozha-one": ["rozha-one-devanagari-400-normal"],
    "jetbrains-mono": ["jetbrains-mono-latin-500-normal", "jetbrains-mono-latin-700-normal"],
}
for pkg, files in FONTS.items():
    for f in files:
        s = ROOT / f"node_modules/@fontsource/{pkg}/files/{f}.woff2"
        if s.exists():
            shutil.copy(s, ROOT / "public/fonts" / s.name)
            shutil.copy(s, ROOT / "assets/fonts" / s.name)
        else:
            print("missing font", s)
(REP / "logo_fidelity.json").write_text(json.dumps(report, indent=2))
print("fonts ->", ROOT / "public/fonts")
