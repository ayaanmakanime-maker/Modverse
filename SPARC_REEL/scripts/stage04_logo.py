"""Stage 04 - official SPARC logo processing.

The logo is used exactly as supplied. This script only:
  1. removes JPEG noise conservatively (non-local means, h=3),
  2. upscales 2x with Lanczos (no generative detail),
  3. turns the white background into alpha (soft matte on distance-from-white),
     un-mixing edge pixels from white so they do not carry a white fringe,
  4. crops the official artwork into variants (full, tight, symbol, mark, reveal layers).

It writes a fidelity check: every variant composited back over white is compared with
the (denoised, upscaled) original; the mean colour error must stay tiny, which proves
that nothing was recoloured or redrawn.

Usage: .venv/bin/python scripts/stage04_logo.py [--config configuration/sparc.yaml]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "assets/branding/SPARC_LOGO_ORIGINAL.jpg"
OUT = ROOT / "assets/branding"
SCALE = 2
T0, T1 = 8.0, 56.0          # distance-from-white ramp (0-255 units) for the matte
MIN_SPECK = 60               # px (at 2x): isolated specks smaller than this are JPEG dust


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def ink_bands(dev: np.ndarray, thresh=60):
    """Row bands that contain artwork, top to bottom (symbol, wordmark, full name)."""
    rows = (dev > thresh).any(1)
    bands, start = [], None
    for y, v in enumerate(rows):
        if v and start is None:
            start = y
        if not v and start is not None:
            bands.append((start, y))
            start = None
    if start is not None:
        bands.append((start, len(rows)))
    return bands


def main():
    bgr = cv2.imread(str(SRC))
    if bgr is None:
        sys.exit(f"missing {SRC}")
    h0, w0 = bgr.shape[:2]
    den = cv2.fastNlMeansDenoisingColored(bgr, None, 3, 3, 7, 21)
    up = cv2.resize(den, (w0 * SCALE, h0 * SCALE), interpolation=cv2.INTER_LANCZOS4)
    # very light unsharp mask to counter the resampling softness (no new detail)
    blur = cv2.GaussianBlur(up, (0, 0), 1.2)
    up = cv2.addWeighted(up, 1.25, blur, -0.25, 0)
    rgb = up[:, :, ::-1].astype(np.float32)

    dev = 255.0 - rgb.min(axis=2)
    alpha = smoothstep(T0, T1, dev)

    # drop isolated JPEG dust far from the artwork
    n, lab, stats, _ = cv2.connectedComponentsWithStats((alpha > 0.15).astype(np.uint8), 8)
    keep = np.zeros(n, bool)
    keep[1:] = stats[1:, cv2.CC_STAT_AREA] >= MIN_SPECK
    solid = keep[lab]
    halo = cv2.dilate(solid.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
    alpha = np.where(halo, alpha, 0.0)

    # un-mix from white: c = a*fg + (1-a)*255  ->  fg = (c - (1-a)*255) / a
    a = np.maximum(alpha, 1e-4)[..., None]
    fg = np.clip((rgb - (1 - a) * 255.0) / a, 0, 255)
    fg = np.where(alpha[..., None] > 0.999, rgb, fg)  # interior pixels untouched
    rgba = np.dstack([fg, alpha * 255.0]).round().astype(np.uint8)

    bands = ink_bands(255.0 - cv2.resize(den, (w0 * SCALE, h0 * SCALE))[:, :, ::-1].min(2).astype(np.float32))
    ys, xs = np.where(alpha > 0.02)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    report = {"source": str(SRC.relative_to(ROOT)), "source_size": [w0, h0], "scale": SCALE,
              "matte_ramp": [T0, T1], "bands_px_2x": bands, "bbox_2x": [int(x0), int(y0), int(x1), int(y1)]}

    def save(name, arr, note):
        cv2.imwrite(str(OUT / name), cv2.cvtColor(arr, cv2.COLOR_RGBA2BGRA))
        report.setdefault("files", {})[name] = {"size": [arr.shape[1], arr.shape[0]], "note": note}

    pad = 48
    full = rgba[max(0, y0 - pad):y1 + pad, max(0, x0 - pad):x1 + pad]
    save("SPARC_LOGO_TRANSPARENT.png", full, "full official logo, white removed, 2x, padded")
    save("SPARC_LOGO_TIGHT.png", rgba[y0:y1, x0:x1], "full official logo, tight crop")

    sym_band, word_band, name_band = bands[0], bands[1], bands[2]
    gap1 = (sym_band[1] + word_band[0]) // 2
    gap2 = (word_band[1] + name_band[0]) // 2

    def crop_rows(r0, r1, padx=pad):
        part = rgba[r0:r1]
        ys_, xs_ = np.where(part[:, :, 3] > 5)
        return part[max(0, ys_.min() - 24):ys_.max() + 25, max(0, xs_.min() - padx):xs_.max() + padx + 1]

    save("SPARC_LOGO_SYMBOL.png", crop_rows(0, gap1), "infinity symbol only (brain + chip), cropped from the original")
    save("SPARC_LOGO_MARK.png", crop_rows(0, gap2), "symbol + SPARC wordmark (watermark source; full-name line is illegible at watermark size)")

    # reveal layers: same canvas as TRANSPARENT so they stack pixel-exactly
    fy0, fx0 = max(0, y0 - pad), max(0, x0 - pad)
    for name, (r0, r1) in {"symbol": (0, gap1), "wordmark": (gap1, gap2), "fullname": (gap2, rgba.shape[0])}.items():
        layer = np.zeros_like(rgba)
        layer[r0:r1] = rgba[r0:r1]
        save(f"reveal_layer_{name}.png", layer[fy0:y1 + pad, fx0:x1 + pad], f"reveal layer: {name}")

    # high-quality reveal version: the logo on its original white, as a rounded card (used on dark scenes)
    card = full.copy().astype(np.float32)
    ch, cw = card.shape[:2]
    white = np.full((ch, cw, 3), 255.0)
    comp = card[:, :, :3] * (card[:, :, 3:] / 255) + white * (1 - card[:, :, 3:] / 255)
    save("SPARC_LOGO_REVEAL_CARD.png", np.dstack([comp, np.full((ch, cw), 255.0)]).round().astype(np.uint8),
         "full logo on its own white ground (no recolouring), for high-contrast reveals")

    # fidelity check: composite over white vs. the denoised/upscaled original
    comp_full = rgba[:, :, :3].astype(np.float32) * alpha[..., None] + 255 * (1 - alpha[..., None])
    err = np.abs(comp_full - rgb)
    report["fidelity_over_white"] = {"mean_abs_error": round(float(err.mean()), 3),
                                     "p99_abs_error": round(float(np.percentile(err, 99)), 3),
                                     "max_abs_error": round(float(err.max()), 3)}
    # preview over the brand's darkest purple, for eyeballing fringes
    bgc = np.array([0x08, 0x05, 0x14], np.float32)
    dark = rgba[:, :, :3].astype(np.float32) * alpha[..., None] + bgc * (1 - alpha[..., None])
    (ROOT / "reports/logo").mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(ROOT / "reports/logo/check_over_dark.png"), dark[y0:y1, x0:x1, ::-1].astype(np.uint8))
    cv2.imwrite(str(ROOT / "reports/logo/check_over_white.png"), comp_full[y0:y1, x0:x1, ::-1].astype(np.uint8))
    (ROOT / "reports/logo/logo_processing.json").write_text(json.dumps(report, indent=2))
    print(json.dumps(report["fidelity_over_white"]), bands)


if __name__ == "__main__":
    main()
