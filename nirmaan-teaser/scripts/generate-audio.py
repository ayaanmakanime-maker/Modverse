#!/usr/bin/env python3
"""
Original cinematic electronic soundscape for the NIRMAAN '27 teaser (no narration, no samples, no licensed music):
every sound is synthesised here from noise and oscillators (scripts/audio/sfx.py), so it is original and licence-free.

The cue times come from src/config/timeline.json, the same file the animation reads, so picture and sound stay locked:
  0.0 s  deep atmospheric rumble              2.5 s  accelerating riser (ends hard at 3.8 s)
  0.5 s  mysterious electrical texture        3.8 s  near-silence (the breath before the reveal)
  1.5 s  low cinematic pulse                  4.0 s  bass impact (sample-exact at 192000) + golden light
  2.0 s  transition whoosh                    4.2 s  metallic shimmer with the light sweep on the title
  6.5 s  tonal resolve (warm Cmaj9)           9.5 s  mysterious echo (ping-pong delay)

Master: two-pass EBU R128 loudnorm to -14 LUFS integrated + true-peak limiter at -1.5 dBTP (target <= -1 dBTP).
Outputs: assets/audio/teaser_mix.wav (+ public/audio copy), assets/audio/stems/*.wav, reports/audio_qc.json

Run: .venv/bin/python scripts/generate-audio.py
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts/audio"))
import sfx  # noqa: E402
from sfx import SR, add_verb, butter, env, impact, norm, pan, pink, riser, shimmer, stereo, whoosh  # noqa: E402

TL = json.loads((ROOT / "src/config/timeline.json").read_text())
FPS = TL["fps"]
TOTAL = TL["durationInFrames"] / FPS  # 10.000 s
N = int(round(TOTAL * SR))
CUE = {k: v / FPS for k, v in TL["cues"].items()}  # seconds
AUD = ROOT / "assets/audio"
STEMS = AUD / "stems"
REP = ROOT / "reports"
for d in (AUD, STEMS, REP, ROOT / "public/audio", ROOT / ".cache"):
    d.mkdir(parents=True, exist_ok=True)
MASTER = {"lufs": -14.0, "tp": -1.0}
t = np.arange(N) / SR
rng = np.random.default_rng(2027)


def at(buf: np.ndarray, x: np.ndarray, start_s: float, gain_db: float = 0.0):
    s = int(round(start_s * SR))
    if s >= N:
        return
    x = x[: N - max(s, 0)] if s >= 0 else x[-s:][:N]
    s = max(s, 0)
    buf[s: s + len(x)] += x * 10 ** (gain_db / 20)


def ramp(a: float, b: float, e: float = 1.0) -> np.ndarray:
    """0 before a, 1 after b, eased in between (per sample over the whole timeline)."""
    return np.clip((t - a) / max(b - a, 1e-6), 0, 1) ** e


def fade_out_at(x: np.ndarray, t0: float, dur: float) -> np.ndarray:
    g = 1 - np.clip((t - t0) / dur, 0, 1)
    return x * g[:, None]


def silence_gate(x: np.ndarray, residual_db: float = -38.0) -> np.ndarray:
    """The breath before the reveal: everything that belongs to the build-up stops at 3.8 s (25 ms fade)."""
    return fade_out_at(x, CUE["silence"], 0.025) + x * (10 ** (residual_db / 20)) * ((t >= CUE["silence"]) & (t < CUE["impact"]))[:, None]


# ---------------------------------------------------------------------------------------------------- layers
def rumble() -> np.ndarray:
    """Deep atmospheric rumble: drifting sub partials + brown noise below 140 Hz, swelling with the build-up."""
    sub = 0.55 * np.sin(2 * np.pi * 36.7 * t + 0.4 * np.sin(2 * np.pi * 0.11 * t)) + 0.35 * np.sin(2 * np.pi * 55.0 * t + 1.1)
    br = np.cumsum(rng.standard_normal(N))
    br = butter(br - butter(br, "lowpass", 2), "bandpass", [24, 140], 2)
    br /= np.abs(br).max() + 1e-9
    y = sub + 0.8 * br
    lvl = 0.45 + 0.55 * ramp(0, CUE["silence"], 1.4)
    y *= lvl * np.minimum(1, t / 0.12)  # audible from the first frame, no click
    air = butter(pink(N, rng), "bandpass", [2500, 9000]) * 0.05 * (0.5 + 0.5 * ramp(0, 3.8))
    return silence_gate(stereo(y, 0.4) + stereo(air, 0.8))


def electrical() -> np.ndarray:
    """Mysterious electrical texture from 0.5 s: sparse band-passed crackle over a faint modulated 120 Hz buzz."""
    imp = np.zeros(N)
    k = rng.random(N) < 0.0009 * (0.4 + 1.6 * ramp(CUE["texture"], CUE["silence"]))
    imp[k] = rng.uniform(-1, 1, k.sum())
    crack = butter(imp, "bandpass", [1800, 7000], 2)
    crack = signal.fftconvolve(crack, np.exp(-np.arange(int(0.004 * SR)) / (0.0012 * SR)))[:N]
    crack /= np.abs(crack).max() + 1e-9
    buzz = signal.sawtooth(2 * np.pi * 120 * t) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.7 * t)) ** 3
    buzz = butter(buzz, "bandpass", [200, 2400], 2)
    buzz /= np.abs(buzz).max() + 1e-9
    y = 0.8 * crack + 0.18 * buzz
    y *= ramp(CUE["texture"], CUE["texture"] + 0.8) * (0.6 + 0.4 * ramp(CUE["texture"], CUE["silence"]))
    return silence_gate(pan(y, 0.55 * np.sin(2 * np.pi * 0.23 * t)))


def pulse() -> np.ndarray:
    """Low cinematic pulse from 1.5 s: a sub thump on every beat (120 BPM), getting closer as the tension rises."""
    y = np.zeros(N)
    beat = 0.5
    k = 0
    while CUE["pulse"] + k * beat < CUE["silence"] - 0.2:
        s = CUE["pulse"] + k * beat
        n = int(0.42 * SR)
        tt = np.arange(n) / SR
        f = 44 + 40 * np.exp(-tt / 0.03)
        th = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.16)
        click = butter(rng.standard_normal(n), "bandpass", [600, 3000]) * np.exp(-tt / 0.004) * 0.15
        g = 0.45 + 0.55 * min(1, k / 8)
        at(y, (th + click) * g, s)
        k += 1
    return silence_gate(stereo(y, 0.2))


def whoosh_layer() -> np.ndarray:
    buf = np.zeros((N, 2))
    w = whoosh(dur=0.9, f0=260, f1=2400, f2=600, peak=0.62, width=0.9, direction=1, seed=21, body=0.4)
    at(buf, w, CUE["whoosh"] - 0.62 * 0.9)  # the whoosh peaks on the cut into the ribbons
    return silence_gate(buf)


def riser_layer() -> np.ndarray:
    """Accelerating riser 2.5 -> 3.8 s: filtered noise + a rising tone with an accelerating tremolo, cut hard into silence."""
    buf = np.zeros((N, 2))
    dur = CUE["silence"] - CUE["riser"]
    r = riser(dur=dur + 0.02, f0=260, f1=7500, seed=33, tone=True)
    n = len(r)
    tt = np.arange(n) / SR
    rate = 4 + 18 * (tt / dur) ** 2  # tremolo accelerates
    trem = 0.65 + 0.35 * np.sin(2 * np.pi * np.cumsum(rate) / SR)
    at(buf, r * trem[:, None], CUE["riser"])
    # a pitched layer: two detuned saws gliding up an octave
    ph = 2 * np.pi * np.cumsum(np.geomspace(110, 220, n)) / SR
    saw = signal.sawtooth(ph) + signal.sawtooth(ph * 1.006)
    saw = butter(saw, "lowpass", 2200) * (tt / dur) ** 2.2 * 0.25
    at(buf, stereo(saw, 0.6), CUE["riser"])
    return silence_gate(buf, residual_db=-60)


def impact_layer() -> np.ndarray:
    """4.000 s: the strongest sound in the film. Sub drop + boom + transient + long hall tail."""
    buf = np.zeros((N, 2))
    hit = impact(dur=4.2, sub_hz=(64, 30), seed=40, bright=0.9, verb=0.42)
    at(buf, hit, CUE["impact"])
    n = int(5.0 * SR)
    tt = np.arange(n) / SR
    boom = np.sin(2 * np.pi * np.cumsum(38 + 30 * np.exp(-tt / 0.12)) / SR) * np.exp(-tt / 1.6)
    at(buf, stereo(boom, 0.2), CUE["impact"], -3)
    # mid-range body (what the ear reads as "big" on a phone speaker): a tuned A hit + a dark noise slam
    nb = int(2.6 * SR)
    tb = np.arange(nb) / SR
    tone = sum(signal.sawtooth(2 * np.pi * f * tb * (1 + d)) for f in (110.0, 164.81, 220.0) for d in (-0.004, 0.004))
    tone = butter(tone, "lowpass", 900) * np.exp(-tb / 0.5) / 6
    slam = butter(rng.standard_normal(nb), "bandpass", [90, 1400]) * np.exp(-tb / 0.07)
    slam /= np.abs(slam).max() + 1e-9
    body = add_verb(stereo(tone + 0.7 * slam, 0.5), wet=0.5, dur=2.2, seed=47)[:nb]
    at(buf, body / (np.abs(body).max() + 1e-9), CUE["impact"], -2)
    # a reversed swell that leads into the hit by 60 ms, so the impact blooms out of the silence
    pre = sfx.suck(dur=0.5, seed=44)
    at(buf, pre[-int(0.06 * SR):] * np.linspace(0, 1, int(0.06 * SR))[:, None] ** 3, CUE["impact"] - 0.06, -22)
    # glue: soft saturation lowers the crest factor, so the hit is dense and loud rather than one spiky peak
    buf /= np.abs(buf).max() + 1e-9
    return np.tanh(buf * 1.7) / np.tanh(1.7)


def shimmer_layer() -> np.ndarray:
    buf = np.zeros((N, 2))
    at(buf, shimmer(dur=3.2, root_hz=1318.5, seed=52, partials=(1, 1.5, 2, 2.52, 3, 4.01)), CUE["shimmer"], -5)
    at(buf, shimmer(dur=2.6, root_hz=659.25, seed=53, partials=(1, 2, 3.01, 4.2)), CUE["shimmer"] + 0.05, -10)
    return buf


def bed_after() -> np.ndarray:
    """Low drone that carries the reveal (A) and opens into the resolve."""
    a = 55.0
    y = sum(np.sin(2 * np.pi * a * m * t * (1 + d) + m) for m in (1, 1.5, 2) for d in (-0.002, 0.002))
    y = butter(y, "lowpass", 400) / 6
    g = ramp(CUE["impact"], CUE["impact"] + 0.4) * (1 - 0.6 * ramp(CUE["resolve"], CUE["resolve"] + 1.2))
    return stereo(y * g, 0.5)


def resolve_layer() -> np.ndarray:
    """6.5 s: a warm Cmaj9 pad (C3 G3 B3 D4 E4) over a C2 root, slow attack, filter opening; carries to the end."""
    notes = [65.41, 130.81, 196.0, 246.94, 293.66, 329.63]
    s0 = CUE["resolve"]
    m = t >= s0 - 0.01
    tt = np.clip(t - s0, 0, None)
    y = np.zeros(N)
    for i, f in enumerate(notes):
        for d in (-0.0035, 0.0, 0.0035):
            y += signal.sawtooth(2 * np.pi * f * (1 + d) * tt + i) * (0.55 if i == 0 else 1.0)
    cut = 300 + 1500 * (1 - np.exp(-tt / 1.2))
    y = sfx.lowpass_sweep(y * m, cut, 0.55)
    y *= np.clip(tt / 0.9, 0, 1) ** 1.6 * m
    y /= np.abs(y).max() + 1e-9
    out = add_verb(stereo(y, 0.8), wet=0.35, dur=2.4, seed=61)[:N]
    tail = np.ones(N)
    tail[t > TOTAL - 0.35] = np.linspace(1, 0, (t > TOTAL - 0.35).sum()) ** 1.5  # ring out exactly at 10.000 s
    return out * tail[:, None]


def echo_layer() -> np.ndarray:
    """9.5 s: a single glassy E5 ping with a ping-pong delay (dotted-eighth at 120 BPM) and a dark hall."""
    buf = np.zeros((N, 2))
    n = int(0.9 * SR)
    tt = np.arange(n) / SR
    f = 659.25
    note = (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * f * 2.01 * tt) * np.exp(-tt / 0.15)) * np.exp(-tt / 0.32)
    note *= np.minimum(1, tt / 0.004)
    delay = 0.1875
    for k in range(5):
        p = -0.6 if k % 2 == 0 else 0.6
        at(buf, pan(butter(note, "lowpass", 5000 - 800 * k) * (0.62 ** k), p), CUE["echo"] + k * delay)
    out = add_verb(buf, wet=0.4, dur=1.8, seed=71)[:N]
    tail = np.ones(N)
    tail[t > TOTAL - 0.35] = np.linspace(1, 0, (t > TOTAL - 0.35).sum()) ** 1.5
    return out * tail[:, None]


# ---------------------------------------------------------------------------------------------------- mix
STEM_GAINS_DB = {  # relative levels before mastering; the impact is the loudest moment by design
    "rumble": -11, "electrical": -21, "pulse": -12, "whoosh": -11, "riser": -16, "impact": 0,
    "shimmer": -11, "bed": -17, "resolve": -13, "echo": -16,
}


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr[-1500:])
    return r.stdout + r.stderr


def ebur(path: Path) -> dict:
    out = run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"])
    s = out[out.rfind("Summary:"):]
    g = lambda k: float(re.search(rf"{k}:\s+(-?[\d.]+|-inf)", s).group(1).replace("-inf", "-120"))
    return {"integrated_lufs": g("I"), "lra_lu": g("LRA"), "true_peak_dbtp": g("Peak")}


def master(pre: Path, out: Path) -> dict:
    tp = MASTER["tp"] - 0.5
    lim = f"alimiter=limit={10 ** ((tp) / 20):.4f}:attack=1:release=80:level=false"
    p = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(pre), "-af", f"loudnorm=I={MASTER['lufs']}:TP={tp}:LRA=14:print_format=json", "-f", "null", "-"], capture_output=True, text=True)
    m = json.loads(re.findall(r"\{[^{}]*\"input_i\"[^{}]*\}", p.stderr, re.S)[-1])
    lin = (f"loudnorm=I={MASTER['lufs']}:TP={tp}:LRA=14:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
           f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(pre), "-af", f"{lin},{lim},aresample=48000", "-t", f"{TOTAL:.3f}", "-c:a", "pcm_s24le", str(out)])
    q = ebur(out)
    for _ in range(4):  # the limiter can pull the integrated level down a little: nudge and re-limit
        if abs(q["integrated_lufs"] - MASTER["lufs"]) <= 0.2 and q["true_peak_dbtp"] <= MASTER["tp"]:
            break
        tmp = out.with_suffix(".tmp.wav")
        run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(out), "-af", f"volume={MASTER['lufs'] - q['integrated_lufs']:.2f}dB,{lim}", "-c:a", "pcm_s24le", str(tmp)])
        tmp.replace(out)
        q = ebur(out)
    info = sf.info(out)
    q.update({"duration_s": round(info.duration, 4), "sample_rate": info.samplerate, "channels": info.channels,
              "pass_loudness": abs(q["integrated_lufs"] - MASTER["lufs"]) <= 0.5, "pass_true_peak": q["true_peak_dbtp"] <= MASTER["tp"]})
    return q


def main():
    layers = {
        "rumble": rumble(), "electrical": electrical(), "pulse": pulse(), "whoosh": whoosh_layer(), "riser": riser_layer(),
        "impact": impact_layer(), "shimmer": shimmer_layer(), "bed": bed_after(), "resolve": resolve_layer(), "echo": echo_layer(),
    }
    mix = np.zeros((N, 2))
    for k, x in layers.items():
        x = x[:N]
        x = x / (np.abs(x).max() + 1e-9) * 10 ** (STEM_GAINS_DB[k] / 20)
        sf.write(STEMS / f"{k}.wav", x.astype(np.float32), SR, subtype="FLOAT")
        mix += x
    pre = ROOT / ".cache/teaser_pre.wav"
    sf.write(pre, (mix / max(1.0, np.abs(mix).max() / 0.98)).astype(np.float32), SR, subtype="FLOAT")
    out = AUD / "teaser_mix.wav"
    q = master(pre, out)
    # measure the windows the storyboard cares about (short-term RMS in dBFS)
    y, _ = sf.read(out, always_2d=True)
    win = lambda a, b: round(float(20 * np.log10(np.sqrt(np.mean(y[int(a * SR): int(b * SR)] ** 2)) + 1e-12)), 1)
    q["windows_dbfs_rms"] = {"0.0-0.5 rumble": win(0, 0.5), "3.3-3.8 riser": win(3.3, 3.8), "3.83-3.94 near-silence": win(3.83, 3.94),
                             "4.0-4.3 impact": win(4.0, 4.3), "6.5-9.0 resolve": win(6.5, 9.0), "9.5-10.0 echo": win(9.5, 10.0)}
    pk = np.abs(y[int((CUE["impact"] - 0.05) * SR): int((CUE["impact"] + 0.4) * SR)]).max(1)
    q["impact_onset_s"] = round(CUE["impact"] - 0.05 + int(np.argmax(pk > 0.25 * pk.max())) / SR, 4)
    q["cues_s"] = CUE
    q["stem_gains_db"] = STEM_GAINS_DB
    q["file"] = str(out.relative_to(ROOT))
    shutil.copy(out, ROOT / "public/audio/teaser_mix.wav")
    (REP / "audio_qc.json").write_text(json.dumps(q, indent=2))
    print(json.dumps(q, indent=1))


if __name__ == "__main__":
    main()
