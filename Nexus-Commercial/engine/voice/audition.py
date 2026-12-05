#!/usr/bin/env python3
"""
Voice audition: synthesise one test line with several Kokoro voices / blends and measure them.

Metrics (objective proxies; a human should still listen to the written clips):
  f0_median_hz      perceived pitch
  pitch_sd_st       pitch movement in semitones (monotone narrators sit < 2.5; lively reads > 3.5)
  presence_ratio    energy 2–6 kHz / total (articulation, "sharpness")
  centroid_hz       spectral brightness
  wpm               speaking rate at the given speed
  asr_wer           Whisper word error rate on the test line (intelligibility)

Usage:
  python engine/voice/audition.py --out audio/auditions/reel --speed 1.08 \
      --line "Turn conversations into actions." \
      --cand am_michael --cand "am_michael:0.6,am_fenrir:0.4"
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
import generate_voiceover as gv  # noqa: E402

SR = gv.KOKORO_SR


def f0_track(y: np.ndarray, sr: int, fmin=60, fmax=320, frame=0.04, hop=0.01):
    n, h = int(frame * sr), int(hop * sr)
    out = []
    lo, hi = int(sr / fmax), int(sr / fmin)
    for i in range(0, len(y) - n, h):
        x = y[i:i + n] * np.hanning(n)
        if np.sqrt((x ** 2).mean()) < 0.01:
            continue
        ac = np.correlate(x, x, "full")[n - 1:]
        ac /= ac[0] + 1e-9
        k = lo + int(np.argmax(ac[lo:hi]))
        if ac[k] > 0.45:
            out.append(sr / k)
    return np.array(out)


def metrics(y: np.ndarray, words: int, text: str) -> dict:
    f0 = f0_track(y, SR)
    spec = np.abs(np.fft.rfft(y * np.hanning(len(y)))) ** 2
    fr = np.fft.rfftfreq(len(y), 1 / SR)
    dur = len(y) / SR
    wer, heard = gv.asr_check(y, text)
    return {
        "f0_median_hz": round(float(np.median(f0)), 1) if len(f0) else None,
        "pitch_sd_st": round(float(np.std(12 * np.log2(f0 / np.median(f0)))), 2) if len(f0) else None,
        "presence_ratio": round(float(spec[(fr > 2000) & (fr < 6000)].sum() / spec.sum()), 4),
        "centroid_hz": round(float((fr * spec).sum() / spec.sum())),
        "duration_s": round(dur, 2),
        "wpm": round(words / dur * 60),
        "asr_wer": round(wer, 3),
        "heard": heard,
    }


def parse_blend(s: str) -> dict:
    if ":" not in s:
        return {s: 1.0}
    return {k: float(v) for k, v in (p.split(":") for p in s.split(","))}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--line", required=True)
    ap.add_argument("--speed", type=float, default=1.0)
    ap.add_argument("--cand", action="append", required=True)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    results = {}
    for c in a.cand:
        blend = parse_blend(c)
        gv._pipe = None  # reload pack for each blend
        y, words = gv.synth(a.line, {"blend": blend, "model": "hexgrad/Kokoro-82M", "lang_code": "a"}, a.speed)
        y, words = gv.trim(y, words, -55)
        name = "_".join(f"{k.split('_')[1]}{int(round(v * 100))}" for k, v in blend.items())
        sf.write(out / f"{name}.wav", y, SR)
        m = metrics(y, len(a.line.split()), a.line)
        results[name] = {"blend": blend, **m}
        print(f"{name:28s} f0={m['f0_median_hz']}  sd={m['pitch_sd_st']}st  presence={m['presence_ratio']}  "
              f"centroid={m['centroid_hz']}  wpm={m['wpm']}  wer={m['asr_wer']}", flush=True)
    (out / "auditions.json").write_text(json.dumps({"line": a.line, "speed": a.speed, "results": results}, indent=2))


if __name__ == "__main__":
    main()
