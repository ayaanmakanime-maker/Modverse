"""Asset preparation for the NIRMAAN '27 teaser.

Inputs (supplied by the organisers, kept untouched in assets/originals/):
  nirmaan27_event_poster.jpg  the event poster: source of the original metallic Devanagari title artwork and the
                              logos that have no better official source
  sparc_logo_official.jpg     the official SPARC logo
  + official artwork downloaded for the reel: NMIMS | MPSTME lockup (MPSTME brochure), Unstop and Notion vectors

Steps
  1. Original title artwork: the poster's metallic निर्माण is cut out of the poster (no redrawing). The crop is upscaled
     2x (Lanczos); the background behind the letters is rebuilt by inpainting from the surrounding poster pixels; each
     pixel's alpha comes from how far it departs from that background, and its colour is un-premultiplied, so the
     lettering keeps its own champagne-lavender gradient, bevel and shading. Background leaks (orange/yellow specks
     at the bevel edges, where the poster's light streak passes behind) and tiny islands are removed.
     A fidelity check (re-composite over the estimated background vs the poster) goes to reports/title_extraction.json.
  2. Logos: scripts/logo_pipeline.py (the same pipeline the reel uses) builds the sharp versions.
  3. Fonts (SIL OFL 1.1) are copied from @fontsource into public/fonts.

Run:  .venv/bin/python scripts/prepare-assets.py
"""
from __future__ import annotations

import json
import runpy
import shutil
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
ORIG = ROOT / "assets/originals"
REP = ROOT / "reports"
for d in (ROOT / "public/title", ROOT / "public/fonts", ROOT / "assets/fonts", ROOT / "assets/logos", REP):
    d.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------- 1. title artwork
TITLE_BOX = (150, 120, 1160, 480)  # poster pixels: the Devanagari title only (the tagline is set live in Cinzel)
S = 2
poster = Image.open(ORIG / "nirmaan27_event_poster.jpg").convert("RGB")
crop = poster.crop(TITLE_BOX)
c = np.asarray(crop.resize((crop.width * S, crop.height * S), Image.LANCZOS)).astype(np.float32)

L, B = c.mean(-1), c[..., 2]
face = ((L > 175) & (B > 175) & (c.min(-1) > 150)).astype(np.uint8)  # the light letter faces
# the bevel / extrusion sits next to the faces, mostly down and right: grow the region that way
k = np.zeros((15 * S, 15 * S), np.uint8)
k[7 * S:, 7 * S:] = 1
k[7 * S, :] = 1
k[:, 7 * S] = 1
reg = np.maximum(cv2.dilate(face, np.ones((9 * S, 9 * S), np.uint8)), cv2.dilate(face, k))
reg = cv2.dilate(reg, np.ones((3, 3), np.uint8))
bg = cv2.inpaint(c.clip(0, 255).astype(np.uint8), reg, 15 * S, cv2.INPAINT_TELEA).astype(np.float32)
bg = cv2.GaussianBlur(bg, (0, 0), 4 * S)
res = np.linalg.norm(c - bg, axis=-1)
a = np.clip((res - 14) / 40, 0, 1) * (reg > 0)
a = np.maximum(a, face.astype(np.float32))
fg = (bg + (c - bg) / np.maximum(a[..., None], 1e-3)).clip(0, 255)

# background leaks: saturated orange/yellow pixels that are not part of the lettering, plus tiny islands
R_, G_, B_ = fg[..., 0], fg[..., 1], fg[..., 2]
leak = (B_ < 0.58 * R_) & (G_ > 0.5 * R_) & (a < 0.97)
a = np.where(leak, 0.0, a)
n, lab, st, _ = cv2.connectedComponentsWithStats((a > 0.08).astype(np.uint8), 8)
keep = np.zeros(n, bool)
keep[1:] = st[1:, cv2.CC_STAT_AREA] >= 80 * S * S
hasface = np.zeros(n, bool)
hasface[np.unique(lab[face > 0])] = True
a = a * (keep & hasface)[lab]
a = np.where(a < 0.04, 0.0, a)

recomp = fg * a[..., None] + bg * (1 - a[..., None])
err = np.abs((recomp - c) @ np.array([0.299, 0.587, 0.114], np.float32))
rgba = np.dstack([np.where(a[..., None] > 0, fg, 0), a * 255]).round().clip(0, 255).astype(np.uint8)
ys, xs = np.nonzero(a > 0.02)
pad = 6
img = Image.fromarray(rgba[max(0, ys.min() - pad): ys.max() + pad + 1, max(0, xs.min() - pad): xs.max() + pad + 1], "RGBA")
for d in (ROOT / "assets/logos", ROOT / "public/title"):
    img.save(d / "nirmaan_title_original.png", optimize=True)
# a soft alpha-only version for glows / light sweeps
alpha = Image.fromarray(np.asarray(img)[..., 3])
glow = Image.merge("RGBA", (Image.new("L", img.size, 255),) * 3 + (alpha,))
glow.save(ROOT / "public/title/nirmaan_title_mask.png", optimize=True)
title_rep = {
    "source": "assets/originals/nirmaan27_event_poster.jpg",
    "poster_box": TITLE_BOX,
    "method": "2x Lanczos, inpainted background, difference matting with un-premultiplied colour; orange/yellow background leaks and tiny islands removed",
    "output": "public/title/nirmaan_title_original.png",
    "size_px": list(img.size),
    "recomposite_mean_abs_error": round(float(err.mean()), 2),
    "recomposite_p99_abs_error": round(float(np.percentile(err, 99)), 2),
}
print("title", title_rep)

# ---------------------------------------------------------------- 2. logos
runpy.run_path(str(ROOT / "scripts/logo_pipeline.py"), run_name="__main__")
LOGO_FILES = ["nmims_mpstme_plate", "sparc_white_hd", "shebuilds_hd", "unstop_hd", "notion_hd", "drrashel_hd", "ifoc_hd"]
for f in LOGO_FILES:
    assert (ROOT / "public/logos" / f"{f}.png").exists(), f

# ---------------------------------------------------------------- 3. fonts (SIL OFL 1.1)
FONTS = {
    "cinzel": ["cinzel-latin-500-normal", "cinzel-latin-600-normal", "cinzel-latin-700-normal"],
    "sora": ["sora-latin-300-normal", "sora-latin-400-normal", "sora-latin-500-normal", "sora-latin-600-normal", "sora-latin-700-normal"],
    "montserrat": ["montserrat-latin-500-normal", "montserrat-latin-600-normal"],
    "noto-sans-devanagari": ["noto-sans-devanagari-devanagari-700-normal"],
}
for pkg, files in FONTS.items():
    for f in files:
        s = ROOT / f"node_modules/@fontsource/{pkg}/files/{f}.woff2"
        if not s.exists():
            raise SystemExit(f"missing font {s} (run npm install)")
        shutil.copy(s, ROOT / "public/fonts" / s.name)
        shutil.copy(s, ROOT / "assets/fonts" / s.name)

(REP / "title_extraction.json").write_text(json.dumps(title_rep, indent=2))
print("assets ready")
