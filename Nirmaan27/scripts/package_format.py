#!/usr/bin/env python3
"""
Package + validate the reference-format cut (compositions Format / FormatVertical and their Extended end cards).
Inputs (picture only, CRF 14 masters):
  exports/work/format_land.mp4 (0-659), format_land_end.mp4 (660-809), format_vert.mp4, format_vert_end.mp4
  assets/audio/nirmaan27_format_22s.wav, nirmaan27_format_extended_27s.wav
Outputs in exports/format/: the 16:9 and 9:16 22 s cuts, their 27 s registration cuts, a cover, two contact sheets,
QA_RESULTS_FORMAT.json (probe, loudness, full decode, black segments, QR decode + drift on both registration cuts).
"""
from __future__ import annotations

import json, sys
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import package_and_validate as pv  # noqa: E402
from package_and_validate import CFG, FPS, ROOT, URL, WORK, blacks, ebur, frame_at, mux, picture, plays, probe, safe_overlay  # noqa: E402

OUT = ROOT / "exports/format"
QA = ROOT / "previews/qa/format"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    QA.mkdir(parents=True, exist_ok=True)
    pv.QA = QA  # contact-sheet frames go to the format QA folder
    a22, a27 = ROOT / "assets/audio/nirmaan27_format_22s.wav", ROOT / "assets/audio/nirmaan27_format_extended_27s.wav"
    d22, d27 = CFG["video"]["durationInFrames"] / FPS, CFG["video"]["extendedDurationInFrames"] / FPS
    outs = {}
    for tag, base, end in (("16x9", WORK / "format_land.mp4", WORK / "format_land_end.mp4"), ("9x16", WORK / "format_vert.mp4", WORK / "format_vert_end.mp4")):
        if not base.exists():
            continue
        short, reg = OUT / f"Nirmaan27_Format_{tag}.mp4", OUT / f"Nirmaan27_Format_{tag}_Registration.mp4"
        pic = picture([(base, 0, 659)], WORK / f"format_{tag}_picture.mp4")
        mux(pic, a22, short, d22)
        outs[tag] = short
        if end.exists():
            pic2 = picture([(base, 0, 659), (end, 0, 149)], WORK / f"format_{tag}_reg_picture.mp4")
            mux(pic2, a27, reg, d27)
            outs[f"{tag}_registration"] = reg
    res = {}
    for k, p in outs.items():
        r = probe(p); r.update(ebur(p)); r["plays_full_decode_ok"] = plays(p); r["black_segments_s"] = blacks(p)
        res[k] = r
    for k in ("16x9_registration", "9x16_registration"):
        if k not in outs:
            continue
        qr, pts_all = {}, []
        for t in (23.3, 24.0, 25.0, 26.0, 26.9):
            img = cv2.imread(str(frame_at(outs[k], t, QA / f"qr_{k}_{t}.png")))
            data, pts, _ = cv2.QRCodeDetector().detectAndDecode(img)
            qr[f"{t}s"] = data == URL
            if pts is not None:
                pts_all.append(pts.reshape(-1, 2))
        drift = float(np.abs(np.array(pts_all) - pts_all[0]).max()) if len(pts_all) > 1 else None
        res[f"qr_{k}"] = {"url": URL, "decodes_to_exact_url": qr, "max_corner_drift_px": drift}
    times = [0.5, 1.8, 2.9, 4.2, 5.3, 6.0, 6.7, 7.5, 9.0, 10.4, 11.7, 13.0, 14.4, 15.4, 16.8, 18.4, 19.8, 21.0]
    if "16x9" in outs:
        frame_at(outs["16x9"], 20.6, OUT / "Nirmaan27_Format_Cover.png")
        pv.contact_sheet(outs["16x9"], times, OUT / "Nirmaan27_Format_ContactSheet_16x9.png", 6, "NIRMAAN '27 - reference-format cut - 16:9, 30 fps, 22 s")
    if "9x16" in outs:
        pv.contact_sheet(outs["9x16"], times, OUT / "Nirmaan27_Format_ContactSheet_9x16.png", 9, "NIRMAAN '27 - reference-format cut - 9:16, 30 fps, 22 s")
        for t in (5.3, 19.8):
            safe_overlay(frame_at(outs["9x16"], t, QA / f"v_{t}.png"), QA / f"safe_v_{t}.png")
    if "9x16_registration" in outs:
        safe_overlay(frame_at(outs["9x16_registration"], 25.0, QA / "v_end_25.png"), QA / "safe_v_end_25.png")
    (OUT / "QA_RESULTS_FORMAT.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
