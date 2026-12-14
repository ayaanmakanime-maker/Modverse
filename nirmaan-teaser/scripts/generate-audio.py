#!/usr/bin/env python3
"""
Original score for the NIRMAAN '27 teaser (16 s): the sound of something being built. No narration, no samples, no
licensed music: every note and sound is synthesised here from oscillators and noise, so the music is original and
licence-free.

निर्माण means construction, creation, building, formation, and the score is built the same way the picture is.
It is in D minor. Cue times come from src/config/timeline.json, which the animation reads too, so picture and sound
stay locked; the tower's lock events ("locks") are shared beat for beat. Times below are real seconds.

   0.0 s   darkness: a sub breath, a glassy whisper, the strike's own ring reversed, sucking into...
   0.8 s   IGNITION: one huge anvil strike as the light ignites; it rings across the opening
   1.0 s   compass scribing; dark strings and a low drone rise out of the ring
   1.67 s  the motif on struck steel beams: D A F E | D A Bb A
   2.4 s   pencil strokes as the blueprint sketches itself
   3.0 s   distant pile-driving, getting closer
   4.5 s   whoosh: the ribbons open, the building starts
   4.55 s  THE TOWER PLAYS ITSELF: every ring that locks rings the next note of a rising D minor scale on steel
           (D3 E3 F3 G3 A3 Bb3 C4 D4) with a drum; every storey between is a pile-driver hit + clamps + hydraulics;
           the bass climbs with the rings; a Shepard-Risset glissando rises endlessly underneath, accelerating
   6.83 s  the keystone: a bright high strike, then the whole machine TAPE-STOPS (pitch and speed dive) into...
   7.2 s   silence
   7.5 s   the impact: sub drop + boom + low D braam + every note of the tower struck at once + a choir answers
   7.7 s   metallic shimmer with the light sweep on the title
   9.0 s   the motif again, low, on a soft piano-like tone, over the choir
  11.0 s   JANUARY: choir + strings Bbmaj9 -> open Dsus2, a rising steel arpeggio
  15.28 s  the opening anvil strike returns as an echo: the film ends where it began

Master: static gain to -14 LUFS integrated (EBU R128) + true-peak limiter at -1.5 dBTP (target <= -1 dBTP),
keeping the score's dynamics.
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


LOCKS = [x / FPS for x in TL["locks"]]  # the construction's lock events (seconds), shared with Construction.tsx
SCALE = hz("D3", "E3", "F3", "G3", "A3", "Bb3", "C4", "D4")  # ring k of the tower plays SCALE[k]


# ---------------------------------------------------------------------------------------------------- instruments
def steel(f: float, dur: float = 2.0, bright: float = 1.0, decay: float = 1.0) -> np.ndarray:
    """A struck steel beam: free-free bar partials (1, 2.756, 5.404, 8.933) with a hard mallet transient and a little
    beating, so it rings like metal rather than a bell."""
    n = int(dur * SR)
    tt = np.arange(n) / SR
    y = np.zeros(n)
    for m, a, d in ((1.0, 1.0, 1.5), (2.756, 0.55 * bright, 0.55), (5.404, 0.3 * bright, 0.22), (8.933, 0.14 * bright, 0.09)):
        for det in (-0.0018, 0.0018):
            y += a * np.sin(2 * np.pi * f * m * (1 + det) * tt + 3 * m) * np.exp(-tt / (d * decay))
    click = butter(rng.standard_normal(n), "highpass", 2500) * np.exp(-tt / 0.0025) * 0.6 * bright
    return (y / 2 + click) * np.minimum(1, tt / 0.0008)


def anvil(f0: float = NOTE["D5"], dur: float = 4.5) -> np.ndarray:
    """A big anvil / steel-plate strike: inharmonic plate modes, a long singing ring, a low body and a sub thump."""
    n = int(dur * SR)
    tt = np.arange(n) / SR
    y = np.zeros(n)
    for m, a, d in ((1.0, 1.0, 2.6), (1.47, 0.45, 1.6), (2.09, 0.5, 1.2), (2.56, 0.3, 0.8), (2.98, 0.25, 0.6), (3.59, 0.18, 0.4), (4.21, 0.12, 0.25)):
        y += a * np.sin(2 * np.pi * f0 * m * tt + m) * np.exp(-tt / d) * (1 + 0.08 * np.sin(2 * np.pi * (2.1 + m) * tt))
    body = np.sin(2 * np.pi * NOTE["D3"] * tt) * np.exp(-tt / 0.5) * 0.6
    sub = np.sin(2 * np.pi * np.cumsum(46 + 60 * np.exp(-tt / 0.02)) / SR) * np.exp(-tt / 0.28) * 0.9
    click = butter(rng.standard_normal(n), "bandpass", [1500, 9000]) * np.exp(-tt / 0.004)
    return (y / 2.2 + body + sub + 0.7 * click) * np.minimum(1, tt / 0.0006)


def taiko(f_hi: float = 120, f_lo: float = 52, dur: float = 0.9) -> np.ndarray:
    """A deep drum / pile-driver thump: a pitch-dropping membrane + skin noise."""
    n = int(dur * SR)
    tt = np.arange(n) / SR
    th = np.sin(2 * np.pi * np.cumsum(f_lo + (f_hi - f_lo) * np.exp(-tt / 0.03)) / SR) * np.exp(-tt / 0.32)
    skin = butter(rng.standard_normal(n), "bandpass", [150, 1200]) * np.exp(-tt / 0.025) * 0.5
    return (th + skin) * np.minimum(1, tt / 0.001)


def clank(f: float = 880, dur: float = 0.35) -> np.ndarray:
    """A short metallic clank: a bolt or a clamp snapping shut."""
    n = int(dur * SR)
    tt = np.arange(n) / SR
    y = sum(a * np.sin(2 * np.pi * f * m * tt + m) * np.exp(-tt / d) for m, a, d in ((1, 1, 0.09), (1.83, 0.7, 0.06), (2.71, 0.5, 0.04), (3.9, 0.35, 0.025)))
    return (y + butter(rng.standard_normal(n), "highpass", 3000) * np.exp(-tt / 0.003)) * np.minimum(1, tt / 0.0005)


def hiss(dur: float = 0.22) -> np.ndarray:
    """A hydraulic hiss."""
    n = int(dur * SR)
    tt = np.arange(n) / SR
    return butter(rng.standard_normal(n), "bandpass", [2200, 7500]) * np.minimum(1, tt / 0.01) * np.exp(-tt / 0.07)


def choir(chords: list[tuple[float, float, list[float]]], xf: float) -> np.ndarray:
    """A synthesised "aah" choir: vibrato-ed glottal sources through the formants of the vowel 'a'."""
    src = np.zeros(N)
    for a, b, notes in chords:
        w = window(a, b, xf)
        for i, f in enumerate(notes):
            for v in range(3):
                det = (v - 1) * 0.0045 + 0.001 * i
                vib = 1 + 0.004 * np.sin(2 * np.pi * (5.2 + 0.3 * v) * t + v + i) + 0.0015 * np.sin(2 * np.pi * 0.7 * t + v)
                src += signal.sawtooth(2 * np.pi * np.cumsum(f * (1 + det) * vib) / SR, 0.98) * w
    src = butter(src, "lowpass", 3800)
    y = sum(g * butter(src, "bandpass", [fc * 0.86, fc * 1.14]) for fc, g in ((730, 1.0), (1090, 0.55), (2440, 0.25), (3300, 0.1)))
    y += 0.02 * butter(pink(N, rng), "bandpass", [1500, 6000]) * (np.abs(src) > 0).astype(float)  # breath
    return unit(y)


def tapestop(x: np.ndarray, t0: float, t1: float) -> np.ndarray:
    """The tape-stop: from t0 the playback slows to a halt at t1 (pitch and speed dive together), then nothing."""
    s0, s1 = int(t0 * SR), int(t1 * SR)
    out = x.copy()
    n = s1 - s0
    u = np.arange(n) / n
    speed = (1 - u) ** 1.6
    pos = s0 + np.cumsum(speed)
    for c in range(x.shape[1]):
        out[s0:s1, c] = np.interp(pos, np.arange(len(x)), x[:, c]) * (1 - u ** 6)
    out[s1:] = 0
    return out


def pre_impact(x: np.ndarray) -> np.ndarray:
    """Everything before the reveal goes through the tape-stop at the keystone, then the silence gate."""
    return silence_gate(tapestop(x, CUE["keystone"] + 0.03, CUE["silence"]))


# ---------------------------------------------------------------------------------------------------- layers
def darkness() -> np.ndarray:
    """0-0.8 s: the dark. A sub breath, a faint glassy whisper, and a reversed metal ring that sucks into the ignition."""
    buf = np.zeros((N, 2))
    g = CUE["ignite"]
    breath = np.sin(2 * np.pi * 31 * t + 0.6 * np.sin(2 * np.pi * 0.4 * t)) * np.clip(t / g, 0, 1) ** 1.5 * (t < g + 0.05)
    glass = np.sin(2 * np.pi * NOTE["D7"] * t) * (0.5 + 0.5 * np.sin(2 * np.pi * 6.3 * t)) * 0.08 * np.clip(t / g, 0, 1) * (t < g)
    buf += stereo(breath, 0.2) + stereo(glass, 0.9)
    rev = anvil(NOTE["D5"], 1.2)[::-1][-int(0.7 * SR):]  # the strike's own ring, reversed
    rev = rev * np.linspace(0, 1, len(rev)) ** 2.5
    at(buf, stereo(rev, 0.6), g - 0.7, -6)
    return pre_impact(buf)


def ignition() -> np.ndarray:
    """0.8 s: the light ignites with one huge anvil strike that rings out across the opening."""
    buf = np.zeros((N, 2))
    at(buf, add_verb(stereo(anvil(NOTE["D5"], 4.5), 0.5), wet=0.55, dur=3.2, seed=5)[: int(4.5 * SR)], CUE["ignite"])
    return pre_impact(buf)


def drone() -> np.ndarray:
    """A low D drone that rises out of the strike's ring and swells to the keystone."""
    sub = 0.6 * np.sin(2 * np.pi * NOTE["D1"] * t + 0.4 * np.sin(2 * np.pi * 0.09 * t))
    sub += 0.35 * np.sin(2 * np.pi * NOTE["A1"] * 1.002 * t + 1.1) + 0.25 * np.sin(2 * np.pi * NOTE["D2"] * 0.998 * t)
    br = np.cumsum(rng.standard_normal(N))
    br = butter(br - butter(br, "lowpass", 2), "bandpass", [24, 150], 2)
    y = (sub + 0.6 * unit(br)) * ramp(CUE["ignite"] + 0.3, 3.0, 1.2) * (0.55 + 0.45 * ramp(3.0, CUE["keystone"], 1.5))
    air = butter(pink(N, rng), "bandpass", [2500, 9000]) * 0.05 * ramp(CUE["ignite"], CUE["keystone"])
    return pre_impact(stereo(y, 0.4) + stereo(air, 0.9))


def strings_build() -> np.ndarray:
    """Dark strings under the drafting: Dm(add9) -> Bbmaj7#11, then they step aside for the machine."""
    chords = [(CUE["ignite"] + 0.4, 2.8, hz("D2", "D3", "F3", "A3", "E4")), (2.8, 4.7, hz("Bb1", "Bb2", "F3", "A3", "E4"))]
    cut = 300 + 900 * ramp(1.0, 4.5, 1.2)
    y = strings(chords, 0.8, cut) * ramp(CUE["ignite"] + 0.2, 2.2, 1.5)
    return pre_impact(add_verb(stereo(y, 0.85), wet=0.35, dur=2.6, seed=11)[:N])


def motif() -> np.ndarray:
    """The motif on struck steel beams: D5 A4 F5 E5 | D5 A4 Bb4 A4, out of the strike's ring."""
    buf = np.zeros((N, 2))
    m0 = CUE["motif"]
    for i, (n, dt) in enumerate([("D5", 0.0), ("A4", 0.5), ("F5", 1.0), ("E5", 1.5), ("D5", 2.0), ("A4", 2.5), ("Bb4", 3.0), ("A4", 3.5)]):
        at(buf, pan(steel(NOTE[n], 2.4, 0.8, 1.3), -0.3 + 0.6 * (i % 2)), m0 + dt, -1 if i % 4 == 0 else -4)
    out = add_verb(buf, wet=0.5, dur=2.8, seed=21)[:N]
    d = int(0.375 * SR)
    out[d:, 0] += 0.25 * out[:-d, 1]
    out[d:, 1] += 0.25 * out[:-d, 0]
    return pre_impact(out)


def drafting() -> np.ndarray:
    """Compass and pencil: a scribing whisper as the circles draw, then pencil strokes as the blueprint sketches."""
    buf = np.zeros((N, 2))
    def stroke(dur, f_lo, f_hi):
        n = int(dur * SR)
        tt = np.arange(n) / SR
        grain = (rng.random(n) < 0.08).astype(float) * rng.uniform(0.3, 1, n)
        y = butter(rng.standard_normal(n) * 0.4 + signal.lfilter([1], [1, -0.6], grain), "bandpass", [f_lo, f_hi])
        return y * np.sin(np.pi * tt / dur) ** 0.7
    at(buf, pan(stroke(1.1, 3000, 9000), -0.3), 1.0, -6)  # the compass circles
    at(buf, pan(stroke(1.0, 3000, 9000), 0.3), 1.35, -9)
    x, k = CUE["blueprint"], 0
    while x < 4.45:  # the blueprint, line by line
        d = 0.16 + 0.12 * rng.random()
        at(buf, pan(stroke(d, 2200, 7000), np.sin(k * 1.7) * 0.6), x, -4 - 3 * rng.random())
        x += d + 0.05
        k += 1
    return pre_impact(add_verb(buf, wet=0.25, dur=1.0, seed=24)[:N])


def pile() -> np.ndarray:
    """3.0-4.5 s: distant pile-driving, getting closer: something is being built."""
    buf = np.zeros((N, 2))
    x, k = 3.0, 0
    while x < CUE["whoosh"] - 0.05:
        p = (x - 3.0) / (CUE["whoosh"] - 3.0)
        hit = butter(taiko(100, 45, 0.9), "lowpass", 600 + 2000 * p)
        at(buf, stereo(hit, 0.3), x, -14 + 12 * p)
        at(buf, pan(clank(620 + 40 * (k % 2), 0.3), 0.4 * (-1) ** k), x + 0.01, -22 + 12 * p)
        x += 0.5
        k += 1
    return pre_impact(add_verb(buf, wet=0.4, dur=2.0, seed=31)[:N])


def whoosh_layer() -> np.ndarray:
    buf = np.zeros((N, 2))
    w = whoosh(dur=1.2, f0=220, f1=2200, f2=520, peak=0.62, width=0.9, direction=1, seed=41, body=0.45)
    at(buf, w, CUE["whoosh"] - 0.62 * 1.2)
    return pre_impact(buf)


def build() -> np.ndarray:
    """The tower plays itself. Every lock event is a beat: rings ring out the next note of a rising D minor scale on
    struck steel (with a drum), the storeys between them are pile-driver hits + clamps + hydraulic hiss. The bass
    climbs with the rings, and everything ducks a little on each hit so the machine breathes."""
    buf = np.zeros((N, 2))
    bass = np.zeros(N)
    for e, x in enumerate(LOCKS):
        if e % 2 == 0:  # a ring locks: the next note of the scale
            k = e // 2
            f = SCALE[k]
            at(buf, pan(steel(f, 2.0, 1.0, 0.9), 0.35 * np.sin(k * 1.9)), x, -1)
            at(buf, pan(steel(f * 2, 1.4, 0.8, 0.6), -0.35 * np.sin(k * 1.9)), x, -9)
            at(buf, stereo(taiko(140, 55, 0.8), 0.2), x, -3)
            nxt = LOCKS[e + 2] if e + 2 < len(LOCKS) else CUE["keystone"]
            bass += np.sin(2 * np.pi * (f / 2) * t) * window(x, nxt, 0.02) + 0.4 * signal.sawtooth(2 * np.pi * (f / 2) * t) * window(x, nxt, 0.02)
        else:  # a storey: pillars driven in, clamps, hydraulics
            at(buf, stereo(taiko(95, 40, 0.8), 0.3), x, -2)
            at(buf, pan(clank(900 + 60 * (e % 3), 0.3), -0.5), x + 0.012, -8)
            at(buf, pan(clank(1250, 0.25), 0.5), x + 0.03, -12)
            at(buf, pan(hiss(0.2), 0.6 * (-1) ** e), x + 0.04, -14)
    bass = butter(bass, "lowpass", 380)
    duck = np.ones(N)
    for x in LOCKS:
        m = (t >= x) & (t < x + 0.25)
        duck[m] = 1 - 0.45 * np.exp(-(t[m] - x) / 0.09)
    y = buf + stereo(unit(bass) * 0.5 * duck, 0.2)
    return pre_impact(add_verb(y, wet=0.22, dur=1.6, seed=51)[:N])


def shepard() -> np.ndarray:
    """A Shepard-Risset glissando under the construction: a rise that never stops rising, speeding up to the keystone."""
    a, b = LOCKS[2], CUE["keystone"]
    m = (t >= a - 0.4) & (t < b + 0.4)
    tt = t[m] - (a - 0.4)
    dur = b - a + 0.4
    rate = 0.18 + 1.1 * (np.clip(tt / dur, 0, 1)) ** 2  # octaves per second
    ph = np.cumsum(rate) / SR
    y = np.zeros(m.sum())
    K = 7
    for k in range(K):
        o = (k + ph) % K  # octave position of this partial
        fr = 55 * 2 ** o
        amp = np.exp(-0.5 * ((o - 3.2) / 1.3) ** 2)
        y += amp * np.sin(2 * np.pi * np.cumsum(fr) / SR)
    y *= np.clip(tt / dur, 0, 1) ** 1.6
    out = np.zeros(N)
    out[m] = y
    return pre_impact(stereo(out, 0.7))


def keystone() -> np.ndarray:
    """The keystone locks: a bright high strike (it rides down the tape-stop with everything else)."""
    buf = np.zeros((N, 2))
    k = CUE["keystone"]
    at(buf, stereo(steel(NOTE["D6"], 1.5, 1.0, 0.8) + 0.6 * steel(NOTE["A5"], 1.5, 0.8, 0.8), 0.4), k, 0)
    at(buf, stereo(taiko(160, 60, 0.6), 0.2), k, -2)
    at(buf, stereo(clank(1500, 0.2), 0.3), k + 0.005, -6)
    return pre_impact(add_verb(buf, wet=0.3, dur=1.4, seed=61)[:N])


def structure_chord() -> np.ndarray:
    """On the impact the whole structure rings at once: every note of the tower struck together."""
    buf = np.zeros((N, 2))
    for i, n in enumerate(["D3", "A3", "D4", "F4", "A4", "E5"]):
        at(buf, pan(steel(NOTE[n], 4.0, 0.9, 2.2), -0.6 + 0.24 * i), CUE["impact"] + 0.004 * i, -2 * (i > 2))
    return add_verb(buf, wet=0.5, dur=3.2, seed=71)[:N]


def choir_layer() -> np.ndarray:
    """A choir answers the impact (Dm add9), carries the title, and opens into Bbmaj9 -> Dsus2 with JANUARY."""
    i, r = CUE["impact"], CUE["resolve"]
    y = choir([(i - 0.1, r, hz("D3", "A3", "D4", "F4", "E5")), (r, 13.2, hz("Bb2", "F3", "D4", "A4", "C5")), (13.2, TOTAL + 1, hz("D3", "A3", "E4", "A4", "D5"))], 0.7)
    g = ramp(i, i + 0.5, 1.2) * (0.85 + 0.15 * ramp(r - 0.4, r + 0.6))
    return end_tail(add_verb(stereo(y * g, 0.85), wet=0.45, dur=3.0, seed=72)[:N])


def title_theme() -> np.ndarray:
    """9.0 s: the motif again under NIRMAAN '27, low and slow on a soft piano-like tone."""
    pb = np.zeros((N, 2))
    m0 = CUE["impact"] + 1.5
    for k, (n, dt) in enumerate([("D4", 0.0), ("A3", 0.55), ("F4", 1.1), ("E4", 1.65)]):
        at(pb, pan(soft_piano(NOTE[n], 3.0), -0.2 + 0.4 * (k % 2)), m0 + dt, -2)
    return add_verb(pb, wet=0.45, dur=2.6, seed=82)[:N]


def resolve_layer() -> np.ndarray:
    """11.0 s (JANUARY): strings Bbmaj9 -> Dsus2 under the choir + a rising arpeggio on steel."""
    r = CUE["resolve"]
    chords = [(r - 0.3, 13.2, hz("Bb1", "Bb2", "F3", "A3", "C4", "D4")), (13.2, TOTAL + 1, hz("D2", "A2", "E3", "A3", "D4", "E4"))]
    tt = np.clip(t - r, 0, None)
    y = strings(chords, 0.9, 420 + 2000 * (1 - np.exp(-tt / 1.4))) * ramp(r - 0.3, r + 0.9, 1.5)
    out = add_verb(stereo(y, 0.85), wet=0.38, dur=2.8, seed=91)[:N]
    arp = np.zeros((N, 2))
    for k, n in enumerate(["D5", "F5", "A5", "C6", "E6", "A6"]):
        at(arp, pan(steel(NOTE[n], 2.4, 0.7, 1.2), -0.5 + 0.2 * k), r + 0.12 + 0.11 * k, -4 - k)
    arp = add_verb(arp, wet=0.5, dur=2.6, seed=92)[:N]
    return end_tail(0.85 * unit(out) + 0.45 * unit(arp))


def echo_layer() -> np.ndarray:
    """15.28 s: the opening anvil strike returns, softer, with a ping-pong delay: the film ends where it began."""
    buf = np.zeros((N, 2))
    note = anvil(NOTE["D5"], 1.6)
    for k in range(4):
        at(buf, pan(butter(note, "lowpass", 6000 - 1100 * k) * (0.58 ** k), -0.6 if k % 2 == 0 else 0.6), CUE["echo"] + k * 0.1875)
    return end_tail(add_verb(buf, wet=0.45, dur=1.8, seed=99)[:N])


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


# ---------------------------------------------------------------------------------------------------- mix
STEM_GAINS_DB = {  # relative levels before mastering; the impact is the loudest moment by design
    "darkness": -18, "ignition": -4, "drone": -14, "strings": -16, "motif": -12, "drafting": -20, "pile": -12,
    "whoosh": -14, "build": -1, "shepard": -13, "keystone": -6, "impact": 0, "structure": -6, "shimmer": -14,
    "choir": -6, "title_theme": -12, "resolve": -10, "echo": -7,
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
        "darkness": darkness(), "ignition": ignition(), "drone": drone(), "strings": strings_build(), "motif": motif(),
        "drafting": drafting(), "pile": pile(), "whoosh": whoosh_layer(), "build": build(), "shepard": shepard(),
        "keystone": keystone(), "impact": impact_layer(), "structure": structure_chord(), "shimmer": shimmer_layer(),
        "choir": choir_layer(), "title_theme": title_theme(), "resolve": resolve_layer(), "echo": echo_layer(),
    }
    for old in STEMS.glob("*.wav"):  # stems from an earlier score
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
    g, ks, s, i = CUE["ignite"], CUE["keystone"], CUE["silence"], CUE["impact"]
    q["windows_dbfs_rms"] = {
        f"0.00-{g - 0.05:.2f} darkness": win(0, g - 0.05), f"{g:.2f}-{g + 0.6:.2f} ignition strike": win(g, g + 0.6),
        "1.7-3.6 motif + drafting": win(1.7, 3.6), f"{LOCKS[0]:.2f}-{ks:.2f} the tower plays itself": win(LOCKS[0], ks),
        f"{ks + 0.03:.2f}-{s:.2f} tape-stop": win(ks + 0.03, s),
        f"{s + 0.03:.2f}-{i - 0.06:.2f} near-silence": win(s + 0.03, i - 0.06), f"{i:.1f}-{i + 0.3:.1f} impact": win(i, i + 0.3),
        "9.0-11.0 title theme": win(9.0, 11.0), "11.0-15.0 resolve": win(11.0, 15.0), "15.3-16.0 echo": win(15.3, 16.0)}
    pk = np.abs(y[int((i - 0.05) * SR): int((i + 0.4) * SR)]).max(1)
    q["impact_onset_s"] = round(i - 0.05 + int(np.argmax(pk > 0.25 * pk.max())) / SR, 4)
    pk = np.abs(y[int((g - 0.05) * SR): int((g + 0.2) * SR)]).max(1)
    q["ignition_onset_s"] = round(g - 0.05 + int(np.argmax(pk > 0.5 * pk.max())) / SR, 4)
    q["cues_s"] = {k: round(v, 3) for k, v in CUE.items()}
    q["locks_s"] = [round(x, 3) for x in LOCKS]
    q["stem_gains_db"] = STEM_GAINS_DB
    q["file"] = str(out.relative_to(ROOT))
    shutil.copy(out, ROOT / "public/audio/teaser_mix.wav")
    (REP / "audio_qc.json").write_text(json.dumps(q, indent=2))
    print(json.dumps(q, indent=1))


if __name__ == "__main__":
    main()
