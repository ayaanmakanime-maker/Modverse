"""What's on TJR's screen, from the low-resolution copy already fetched for the audio.

His usual setup is a TradingView chart. Third-party apps (e.g. the MOON betting app, whose
branding the campaign's no-logos rule forbids) show up as a sustained switch of screen theme.
`timeline` samples one frame every few seconds; `unusual_fraction` says how much of a time
range looks unlike the stream's usual screen. Clips are pre-screened with it before rendering.
"""
from __future__ import annotations

import subprocess
from pathlib import Path

import numpy as np

STEP = 2.0  # seconds between samples


def timeline(video: Path) -> str | None:
    """'1' = dark-themed screen, '0' = light, one char per STEP seconds. None without video."""
    w, h = 64, 36
    res = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-an", "-vf",
                          f"fps={1 / STEP},scale={w}:{h},format=gray", "-f", "rawvideo", "-"],
                         capture_output=True)
    raw = res.stdout
    n = len(raw) // (w * h)
    if res.returncode != 0 or n == 0:
        return None
    frames = np.frombuffer(raw[:n * w * h], np.uint8).reshape(n, h, w)
    # ignore the bottom-left/right corners where a webcam overlay usually sits
    body = frames[:, :int(h * 0.6), :]
    return "".join("1" if float((f < 60).mean()) > 0.5 else "0" for f in body)


def usual(tl: str | None) -> str | None:
    if not tl:
        return None
    return "1" if tl.count("1") > len(tl) / 2 else "0"


def unusual_fraction(tl: str | None, start: float, end: float, pad: float = 4.0) -> float | None:
    if not tl:
        return None
    a, b = max(0, int((start - pad) / STEP)), min(len(tl), int((end + pad) / STEP) + 1)
    seg = tl[a:b]
    if not seg:
        return None
    u = usual(tl)
    return sum(1 for ch in seg if ch != u) / len(seg)
