#!/usr/bin/env python3
"""
Original mysterious cinematic score for the NIRMAAN '27 teaser (16 s). No narration, no samples, no licensed music:
every note and sound is synthesised here from oscillators and noise (scripts/audio/sfx.py), so the music is
original and licence-free.

The music is in D minor. Cue times come from src/config/timeline.json, the file the animation reads, so picture and
sound stay locked. Times below are real seconds.

   0.0 s   low D drone + dark strings (Dm add9 -> Bbmaj7#11 -> Gm add9 -> A7b9), slow filter opening, clock tick
   1.67 s  the celesta motif D A F E | D A Bb A, entering with "SOMETHING BIG"
   3.6 s   heartbeat, accelerating with the tension
   4.5 s   whoosh as the ribbons open; the motif turns into an accelerating ostinato
   5.5 s   string tremolo + riser, cut hard at 7.2 s
   7.2 s   near-silence (the breath before the reveal)
   7.5 s   the impact: sub drop + boom + a low D "braam" (sample-exact at 360000) + golden light
   7.7 s   metallic shimmer with the light sweep on the title
   9.0 s   the motif again, low and slow, under NIRMAAN '27
  11.0 s   resolve: Bbmaj9 -> open Dsus2 (unresolved, mysterious), glittering arpeggio with JANUARY
  15.28 s  final echo of the motif (ping-pong delay), ringing out at 16.000 s

Master: static gain to -14 LUFS integrated (EBU R128) + true-peak limiter at -1.5 dBTP (target <= -1 dBTP),
keeping the score's dynamics: a crescendo from the opening into the silence, then the impact as the loudest moment.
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
from sfx import SR, add_verb, butter, impact, pan, pink, riser, shimmer, stereo, whoosh  # noqa: E402

TL = json.loads((ROOT / "src/config/timeline.json").read_text())
FPS = TL["fps"]
TOTAL = TL["durationInFrames"] / FPS  # 16.000 s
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

# note frequencies (A4 = 440)
NOTE = {n: 440.0 * 2 ** ((i - 57) / 12) for i, n in enumerate(
    f"{p}{o}" for o in range(0, 8) for p in ("C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"))}


def hz(*names: str) -> list[float]:
    return [NOTE[n] for n in names]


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


def window(a: float, b: float, xf: float) -> np.ndarray:
    """1 between a and b with raised-cosine crossfades of xf seconds centred on each edge."""
    up = np.clip((t - (a - xf / 2)) / xf, 0, 1)
    dn = np.clip(((b + xf / 2) - t) / xf, 0, 1)
    return (0.5 - 0.5 * np.cos(np.pi * up)) * (0.5 - 0.5 * np.cos(np.pi * dn))


def silence_gate(x: np.ndarray, residual_db: float = -60.0) -> np.ndarray:
    """The breath before the reveal: everything that belongs to the build-up stops at the silence cue (25 ms fade)."""
    g = 1 - np.clip((t - CUE["silence"]) / 0.025, 0, 1)
    g = np.maximum(g, (10 ** (residual_db / 20)) * ((t >= CUE["silence"]) & (t < CUE["impact"])))
    g[t >= CUE["impact"]] = 0
    return x * g[:, None]


def end_tail(x: np.ndarray, dur: float = 0.6) -> np.ndarray:
    g = np.ones(N)
    m = t > TOTAL - dur
    g[m] = np.linspace(1, 0, m.sum()) ** 1.5  # ring out exactly at the last frame
    return x * g[:, None]


def unit(x: np.ndarray) -> np.ndarray:
    return x / (np.abs(x).max() + 1e-9)


# ---------------------------------------------------------------------------------------------------- instruments
def strings(chords: list[tuple[float, float, list[float]]], xf: float, cutoff: np.ndarray, vib: float = 0.004) -> np.ndarray:
    """Bowed string ensemble: three detuned saws per note, slow vibrato, a soft time-varying low-pass."""
    y = np.zeros(N)
    vibr = 1 + vib * np.sin(2 * np.pi * 5.1 * t) * ramp(0, 1.5)
    for a, b, notes in chords:
        w = window(a, b, xf)
        seg = np.zeros(N)
        for i, f in enumerate(notes):
            for d in (-0.0045, 0.0, 0.0045):
                ph = 2 * np.pi * np.cumsum(f * (1 + d) * vibr) / SR + 1.7 * i + 13 * d
                seg += signal.sawtooth(ph) * (1.25 if i == 0 else 1.0)
        y += seg * w
    y = sfx.lowpass_sweep(y, cutoff, 0.5)
    y = butter(y, "highpass", 45)
    return unit(y)


def bell(f: float, dur: float = 2.6, bright: float = 1.0) -> np.ndarray:
    """Celesta / music-box tone: struck sine with a quick inharmonic partial and a soft metallic tick."""
    n = int(dur * SR)
    tt = np.arange(n) / SR
    y = np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.9)
    y += 0.35 * bright * np.sin(2 * np.pi * f * 2.0 * tt) * np.exp(-tt / 0.35)
    y += 0.18 * bright * np.sin(2 * np.pi * f * 4.07 * tt) * np.exp(-tt / 0.08)
    y += 0.08 * bright * np.sin(2 * np.pi * f * 6.93 * tt) * np.exp(-tt / 0.03)
    return y * np.minimum(1, tt / 0.002)


def soft_piano(f: float, dur: float = 3.0) -> np.ndarray:
    """A low, soft felt-piano-like tone for the motif's second statement."""
    n = int(dur * SR)
    tt = np.arange(n) / SR
    y = sum((0.6 ** k) * np.sin(2 * np.pi * f * (k + 1) * (1 + 0.0004 * k * k) * tt) * np.exp(-tt / (1.4 / (k + 1)))
            for k in range(6))
    return butter(y * np.minimum(1, tt / 0.006), "lowpass", 2400)


# ---------------------------------------------------------------------------------------------------- layers
def drone() -> np.ndarray:
    """Low D drone (D1 + A1, slowly beating) + brown-noise rumble + high air, audible from the first frame."""
    sub = 0.6 * np.sin(2 * np.pi * NOTE["D1"] * t + 0.4 * np.sin(2 * np.pi * 0.09 * t))
    sub += 0.35 * np.sin(2 * np.pi * NOTE["A1"] * 1.002 * t + 1.1) + 0.25 * np.sin(2 * np.pi * NOTE["D2"] * 0.998 * t)
    br = np.cumsum(rng.standard_normal(N))
    br = butter(br - butter(br, "lowpass", 2), "bandpass", [24, 150], 2)
    y = sub + 0.7 * unit(br)
    y *= (0.6 + 0.4 * ramp(0, CUE["silence"], 1.8)) * np.minimum(1, t / 0.15)  # swells towards the silence
    air = butter(pink(N, rng), "bandpass", [2500, 9000]) * 0.05 * (0.4 + 0.6 * ramp(0, CUE["silence"]))
    return silence_gate(stereo(y, 0.4) + stereo(air, 0.9))


def strings_build() -> np.ndarray:
    """Dark strings under the mystery and the build-up: Dm(add9) -> Bbmaj7#11 -> Gm(add9) -> A7b9 (tension)."""
    s = CUE["silence"]
    chords = [
        (-1.0, 2.6, hz("D2", "D3", "F3", "A3", "E4")),
        (2.6, 4.5, hz("Bb1", "Bb2", "F3", "A3", "E4")),
        (4.5, 6.0, hz("G1", "G2", "D3", "Bb3", "A4")),
        (6.0, s + 0.5, hz("A1", "A2", "E3", "G3", "Bb3", "C#4")),
    ]
    cut = 260 + 900 * ramp(0, 5.0, 1.2) + 2200 * ramp(5.0, s, 2.0)
    y = strings(chords, 0.7, cut) * (0.45 + 0.55 * ramp(0, s, 1.7))  # crescendo across the mystery and the build-up
    y *= np.minimum(1, t / 0.6)
    return silence_gate(add_verb(stereo(y, 0.85), wet=0.35, dur=2.6, seed=11)[:N])


def motif() -> np.ndarray:
    """The celesta motif: D5 A4 F5 E5 | D5 A4 Bb4 A4, then an accelerating D5 A4 F5 A4 ostinato into the riser."""
    buf = np.zeros((N, 2))
    m0 = CUE["motif"]
    phrase = [("D5", 0.0), ("A4", 0.5), ("F5", 1.0), ("E5", 1.5), ("D5", 2.0), ("A4", 2.5), ("Bb4", 3.0), ("A4", 3.5)]
    for i, (n, dt) in enumerate(phrase):
        at(buf, pan(bell(NOTE[n], 2.8), -0.25 + 0.5 * (i % 2)), m0 + dt, -3)
    # ostinato: starts after the phrase, gaps shrink 0.30 -> 0.12 s, quieter, under the riser
    k, x = 0, m0 + 4.2
    pat = ["D5", "A4", "F5", "A4"]
    while x < CUE["silence"] - 0.05:
        prog = (x - (m0 + 4.2)) / (CUE["silence"] - (m0 + 4.2))
        at(buf, pan(bell(NOTE[pat[k % 4]], 1.2, 0.7), 0.45 * np.sin(k * 1.3)), x, -9 + 3 * prog)
        x += 0.30 - 0.18 * prog ** 0.8
        k += 1
    out = add_verb(buf, wet=0.5, dur=2.8, seed=21)[:N]
    # a quarter-note-ish stereo delay for the "music box in an empty hall" feel
    d = int(0.375 * SR)
    out[d:, 0] += 0.28 * out[:-d, 1]
    out[d:, 1] += 0.28 * out[:-d, 0]
    return silence_gate(out)


def clock() -> np.ndarray:
    """A faint clock tick-tock from 0.5 s until the ribbons open (time is running out)."""
    buf = np.zeros((N, 2))
    x, k = 0.5, 0
    while x < CUE["whoosh"] + 0.4:
        n = int(0.05 * SR)
        tt = np.arange(n) / SR
        f = 3100 if k % 2 == 0 else 2500
        tk = butter(rng.standard_normal(n), "bandpass", [f * 0.8, f * 1.25]) * np.exp(-tt / 0.006)
        tk += 0.4 * np.sin(2 * np.pi * f * 0.5 * tt) * np.exp(-tt / 0.01)
        at(buf, pan(tk, -0.3 if k % 2 == 0 else 0.3), x, -2 * (x > CUE["whoosh"]))
        x += 0.5
        k += 1
    return silence_gate(add_verb(buf, wet=0.3, dur=1.2, seed=31)[:N])


def heartbeat() -> np.ndarray:
    """Heartbeat (lub-dub) from 3.6 s, accelerating 64 -> 132 BPM and getting closer until the silence."""
    buf = np.zeros(N)
    s0, s1 = CUE["heartbeat"], CUE["silence"]
    x = s0
    while x < s1 - 0.12:
        p = (x - s0) / (s1 - s0)
        bpm = 64 + 68 * p ** 1.6
        for off, g in ((0.0, 1.0), (0.17 - 0.06 * p, 0.62)):
            n = int(0.35 * SR)
            tt = np.arange(n) / SR
            f = 48 + 34 * np.exp(-tt / 0.025)
            th = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.11)
            at(buf, th * g * (0.45 + 0.55 * p), x + off)
        x += 60 / bpm
    return silence_gate(stereo(buf, 0.15))


def whoosh_layer() -> np.ndarray:
    buf = np.zeros((N, 2))
    w = whoosh(dur=1.2, f0=220, f1=2200, f2=520, peak=0.62, width=0.9, direction=1, seed=41, body=0.45)
    at(buf, w, CUE["whoosh"] - 0.62 * 1.2)  # the whoosh peaks as the energy source opens into the ribbons
    return silence_gate(buf)


def riser_layer() -> np.ndarray:
    """String tremolo crescendo (A4/Bb4/C#5 cluster) + filtered-noise riser, cut hard into the silence."""
    buf = np.zeros((N, 2))
    a, s = CUE["riser"], CUE["silence"]
    dur = s - a
    r = riser(dur=dur + 0.03, f0=220, f1=7000, seed=51, tone=True)
    at(buf, r, a, -3)
    n = int((dur + 0.03) * SR)
    tt = np.arange(n) / SR
    rate = 7 + 17 * (tt / dur) ** 2  # tremolo bowing accelerates
    trem = 0.5 + 0.5 * np.sin(2 * np.pi * np.cumsum(rate) / SR)
    cl = sum(signal.sawtooth(2 * np.pi * f * (1 + d) * tt + i) for i, f in enumerate(hz("A4", "Bb4", "C#5", "A3")) for d in (-0.004, 0.004))
    cl = butter(cl, "lowpass", 4200) * trem * (tt / dur) ** 2.4
    at(buf, add_verb(stereo(unit(cl), 0.7), wet=0.25, dur=1.2, seed=52)[:n], a, -4)
    return silence_gate(buf)


def impact_layer() -> np.ndarray:
    """7.500 s: the strongest sound in the film. Sub drop + boom + a low D braam + transient + long hall tail."""
    buf = np.zeros((N, 2))
    at(buf, impact(dur=4.5, sub_hz=(62, 29), seed=60, bright=0.9, verb=0.42), CUE["impact"])
    n = int(5.0 * SR)
    tt = np.arange(n) / SR
    boom = np.sin(2 * np.pi * np.cumsum(37 + 30 * np.exp(-tt / 0.12)) / SR) * np.exp(-tt / 1.7)
    at(buf, stereo(boom, 0.2), CUE["impact"], -3)
    # braam: low brassy D (D1 D2 A2 D3) with a filter that slams open then closes slowly
    nb = int(3.6 * SR)
    tb = np.arange(nb) / SR
    br = sum(signal.sawtooth(2 * np.pi * f * tb * (1 + d)) for f in hz("D1", "D2", "A2", "D3") for d in (-0.005, 0.0, 0.005))
    br = sfx.lowpass_sweep(br, 180 + 1400 * np.exp(-tb / 0.35), 0.45)
    br = np.tanh(2.2 * unit(br)) * np.exp(-tb / 1.25) * np.minimum(1, tb / 0.008)
    slam = butter(rng.standard_normal(nb), "bandpass", [90, 1400]) * np.exp(-tb / 0.07)
    body = add_verb(stereo(unit(br) + 0.6 * unit(slam), 0.5), wet=0.45, dur=2.4, seed=61)[:nb]
    at(buf, unit(body), CUE["impact"], -1.5)
    pre = sfx.suck(dur=0.5, seed=62)  # a 60 ms reversed swell, so the hit blooms out of the silence
    at(buf, pre[-int(0.06 * SR):] * np.linspace(0, 1, int(0.06 * SR))[:, None] ** 3, CUE["impact"] - 0.06, -22)
    buf = unit(buf)
    return np.tanh(buf * 1.7) / np.tanh(1.7)  # glue: dense and loud rather than one spiky peak


def shimmer_layer() -> np.ndarray:
    buf = np.zeros((N, 2))
    at(buf, shimmer(dur=3.4, root_hz=NOTE["D6"], seed=70, partials=(1, 1.5, 2, 2.52, 3, 4.01)), CUE["shimmer"], -5)
    at(buf, shimmer(dur=2.8, root_hz=NOTE["A5"], seed=71, partials=(1, 2, 3.01, 4.2)), CUE["shimmer"] + 0.05, -10)
    return buf


def reveal_bed() -> np.ndarray:
    """Under the title: a dark Dm(add9) string bed + low D, and the motif again, low and slow, on a soft piano."""
    i, r = CUE["impact"], CUE["resolve"]
    chords = [(i - 0.2, r + 0.4, hz("D2", "A2", "D3", "F3", "A3", "E4"))]
    cut = 300 + 1100 * (1 - np.exp(-np.clip(t - i, 0, None) / 1.5))
    y = strings(chords, 0.6, cut) * ramp(i + 0.05, i + 1.2, 1.4)
    out = add_verb(stereo(y, 0.85), wet=0.35, dur=2.6, seed=81)[:N]
    pb = np.zeros((N, 2))
    m0 = i + 1.5  # 9.0 s: under NIRMAAN '27 / BUILD BEYOND BOUNDARIES
    for k, (n, dt) in enumerate([("D4", 0.0), ("A3", 0.55), ("F4", 1.1), ("E4", 1.65)]):
        at(pb, pan(soft_piano(NOTE[n], 3.0), -0.2 + 0.4 * (k % 2)), m0 + dt, -2)
    pb = add_verb(pb, wet=0.45, dur=2.6, seed=82)[:N]
    return 0.85 * unit(out) + 0.55 * unit(pb)


def resolve_layer() -> np.ndarray:
    """11.0 s (JANUARY): Bbmaj9 -> open Dsus2, the filter opening, plus a glittering rising arpeggio; to the end."""
    r = CUE["resolve"]
    chords = [
        (r - 0.3, 13.2, hz("Bb1", "Bb2", "F3", "A3", "C4", "D4")),
        (13.2, TOTAL + 1, hz("D2", "A2", "E3", "A3", "D4", "E4")),
    ]
    tt = np.clip(t - r, 0, None)
    cut = 420 + 2000 * (1 - np.exp(-tt / 1.4))
    y = strings(chords, 0.9, cut) * ramp(r - 0.3, r + 0.9, 1.5)
    out = add_verb(stereo(y, 0.85), wet=0.38, dur=2.8, seed=91)[:N]
    arp = np.zeros((N, 2))
    for k, n in enumerate(["D5", "F5", "A5", "C6", "E6", "A6"]):
        at(arp, pan(bell(NOTE[n], 2.4, 0.8), -0.5 + 0.2 * k), r + 0.12 + 0.11 * k, -4 - k)
    arp = add_verb(arp, wet=0.5, dur=2.6, seed=92)[:N]
    return end_tail(0.85 * unit(out) + 0.4 * unit(arp))


def echo_layer() -> np.ndarray:
    """15.28 s: the motif's first two notes (D5, A4) one last time, with a ping-pong delay into the dark."""
    buf = np.zeros((N, 2))
    delay = 0.1875
    for j, (n, dt) in enumerate([("D5", 0.0), ("A4", 0.28)]):
        note = bell(NOTE[n], 1.2, 0.8)
        for k in range(4):
            p = -0.6 if (k + j) % 2 == 0 else 0.6
            at(buf, pan(butter(note, "lowpass", 5200 - 900 * k) * (0.6 ** k), p), CUE["echo"] + dt + k * delay)
    return end_tail(add_verb(buf, wet=0.45, dur=1.8, seed=99)[:N])


# ---------------------------------------------------------------------------------------------------- mix
STEM_GAINS_DB = {  # relative levels before mastering; the impact is the loudest moment by design
    "drone": -12, "strings": -13, "motif": -15, "clock": -27, "heartbeat": -10, "whoosh": -13, "riser": -6,
    "impact": 0, "shimmer": -12, "reveal_bed": -10, "resolve": -7.5, "echo": -12,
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
    # static gain + true-peak limiter (not loudnorm: when its linear mode cannot reach the target it silently falls
    # back to dynamic mode, which would flatten the crescendo into the silence)
    q0 = ebur(pre)
    run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(pre), "-af", f"volume={MASTER['lufs'] - q0['integrated_lufs']:.2f}dB,{lim},aresample=48000", "-t", f"{TOTAL:.3f}", "-c:a", "pcm_s24le", str(out)])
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
        "drone": drone(), "strings": strings_build(), "motif": motif(), "clock": clock(), "heartbeat": heartbeat(),
        "whoosh": whoosh_layer(), "riser": riser_layer(), "impact": impact_layer(), "shimmer": shimmer_layer(),
        "reveal_bed": reveal_bed(), "resolve": resolve_layer(), "echo": echo_layer(),
    }
    for old in STEMS.glob("*.wav"):  # stems from the earlier soundscape
        if old.stem not in layers:
            old.unlink()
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
    s, i = CUE["silence"], CUE["impact"]
    q["windows_dbfs_rms"] = {
        "0.0-1.5 opening drone": win(0, 1.5), "1.7-3.6 motif": win(1.7, 3.6), "6.7-7.2 riser": win(s - 0.5, s),
        f"{s + 0.03:.2f}-{i - 0.06:.2f} near-silence": win(s + 0.03, i - 0.06), f"{i:.1f}-{i + 0.3:.1f} impact": win(i, i + 0.3),
        "9.0-11.0 title theme": win(9.0, 11.0), "11.0-15.0 resolve": win(11.0, 15.0), "15.3-16.0 echo": win(15.3, 16.0)}
    pk = np.abs(y[int((i - 0.05) * SR): int((i + 0.4) * SR)]).max(1)
    q["impact_onset_s"] = round(i - 0.05 + int(np.argmax(pk > 0.25 * pk.max())) / SR, 4)
    q["cues_s"] = {k: round(v, 3) for k, v in CUE.items()}
    q["stem_gains_db"] = STEM_GAINS_DB
    q["file"] = str(out.relative_to(ROOT))
    shutil.copy(out, ROOT / "public/audio/teaser_mix.wav")
    (REP / "audio_qc.json").write_text(json.dumps(q, indent=2))
    print(json.dumps(q, indent=1))


if __name__ == "__main__":
    main()
