"""Stage 10 - original score (no samples, no third-party music): cinematic electronic, D minor, 120 BPM.

Arranged against the narration's sync marks so it follows the brief's emotional stages:
  S1 hook        dark sub drone, pulse, tension
  S2 smart room  curious: soft pluck arpeggio + pad, opens when the lights switch on
  S3 automation  energy: kick, bass ostinato, 16th arps, build to DETECT/DECIDE/EXECUTE
  S4 SPARC       awe: drums drop out, wide pads, swell into the logo
  S5 what we do  groove: kick/clap/bass/pluck under the voice
  S6 benefits    inspiring: VI-III-i-VII progression + a 4-note motif
  S7 climax      build, drop on the logo, final chord rings out after the call to action
Writes assets/music/SPARC_SCORE.wav (48 kHz stereo) + stems (drums, bass, harmony, lead).
"""
import json
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal

ROOT = Path(__file__).resolve().parents[1]
import sys

sys.path.insert(0, str(ROOT / "scripts/audio"))
import sfx as S  # noqa: E402

SR = S.SR
TL = json.loads((ROOT / "scenes/sparc/timeline.json").read_text())
FPS = TL["fps"]
TOTAL = TL["durationInFrames"] / TL["fps"]  # exactly the picture length
M = {k: v / FPS for k, v in TL["marks"].items()}
SC = {s["id"]: (s["start_s"], s["end_s"]) for s in TL["scenes"]}
BPM = 120.0
BEAT = 60 / BPM
BAR = 4 * BEAT
# grid origin chosen so the final drop (S7 logo) lands on a downbeat
T0 = M["s7_logo"] % BAR
N = int((TOTAL + 0.5) * SR)
rng = np.random.default_rng(23)

NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8, "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11}


def hz(n: str) -> float:
    name, octv = n[:-1], int(n[-1])
    return 440.0 * 2 ** ((NOTE[name] + 12 * (octv + 1) - 69) / 12)


CHORDS = {
    "Dm9": ["D3", "F3", "A3", "C4", "E4"], "Bbmaj7": ["Bb2", "D3", "F3", "A3", "D4"], "F": ["F2", "C3", "F3", "A3", "C4"],
    "C": ["C3", "E3", "G3", "C4", "D4"], "Gm7": ["G2", "D3", "F3", "Bb3", "D4"], "Asus": ["A2", "E3", "A3", "D4", "E4"],
    "Bbmaj9": ["Bb2", "F3", "A3", "C4", "D4"], "Fadd9": ["F2", "C3", "F3", "G3", "A3", "C4"], "Dm": ["D3", "A3", "D4", "F4"],
}
ROOT_OF = {"Dm9": "D2", "Bbmaj7": "Bb1", "F": "F2", "C": "C2", "Gm7": "G1", "Asus": "A1", "Bbmaj9": "Bb1", "Fadd9": "F1", "Dm": "D2"}


def bars_between(a: float, b: float):
    """Bar start times inside [a, b)."""
    k0 = int(np.ceil((a - T0) / BAR - 1e-6))
    t = T0 + k0 * BAR
    out = []
    while t < b - 1e-6:
        out.append(t)
        t += BAR
    return out


def place(buf, x, t, gain=1.0):
    i = int(round(t * SR))
    if i >= len(buf) or i + len(x) <= 0:
        return
    if i < 0:
        x, i = x[-i:], 0
    x = x[: len(buf) - i]
    buf[i:i + len(x)] += gain * (x if x.ndim == 2 else np.stack([x, x], 1))


def lp(x, hz_, order=2):
    return S.butter(x, "lowpass", hz_, order)


def hp(x, hz_, order=2):
    return S.butter(x, "highpass", hz_, order)


# ----------------------------------------------------------------- instruments
def kick(gain=1.0):
    n = int(0.42 * SR)
    t = np.arange(n) / SR
    f = 46 + 95 * np.exp(-t / 0.035)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.16)
    y += 0.25 * hp(rng.standard_normal(n), 3000) * np.exp(-t / 0.004)
    return gain * y / np.abs(y).max()


def clap(gain=1.0):
    n = int(0.35 * SR)
    t = np.arange(n) / SR
    e = sum(np.exp(-np.clip(t - d, 0, None) / 0.012) * (t >= d) for d in (0, 0.011, 0.023))
    e = e + 0.5 * np.exp(-np.clip(t - 0.03, 0, None) / 0.12) * (t >= 0.03)
    y = S.butter(rng.standard_normal(n), "bandpass", [900, 4200]) * e
    y = S.add_verb(S.stereo(y / np.abs(y).max(), 0.5, rng), 0.25, 1.0)[:n]
    return gain * y / np.abs(y).max()


def hat(gain=1.0, open_=False):
    n = int((0.22 if open_ else 0.05) * SR)
    t = np.arange(n) / SR
    y = hp(rng.standard_normal(n), 7500, 4) * np.exp(-t / (0.07 if open_ else 0.012))
    return gain * y / np.abs(y).max()


def saw(f, n, detune=0.0):
    t = np.arange(n) / SR
    ph = (f * (1 + detune) * t + rng.uniform()) % 1.0
    return 2 * ph - 1


def pad(chord, dur, cutoff=1400, voices=4, gain=1.0, attack=0.6):
    n = int(dur * SR)
    L = np.zeros(n)
    R = np.zeros(n)
    for note in CHORDS[chord]:
        f = hz(note)
        for v in range(voices):
            d = (v - (voices - 1) / 2) * 0.006
            s = saw(f, n, d)
            (L if v % 2 else R)[:] += s
            (R if v % 2 else L)[:] += s * 0.4
    e = np.minimum(1, np.arange(n) / (attack * SR)) * np.minimum(1, (n - np.arange(n)) / (0.5 * SR))
    y = np.stack([lp(L, cutoff, 2), lp(R, cutoff, 2)], 1) * e[:, None]
    return gain * y / (np.abs(y).max() + 1e-9)


def pluck(f, dur=0.5, bright=3000, gain=1.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = 0.6 * np.sin(2 * np.pi * f * t) + 0.4 * saw(f, n)
    y = S.lowpass_sweep(y, 300 + bright * np.exp(-t / 0.06), 0.7) * np.exp(-t / 0.18)
    return gain * y / (np.abs(y).max() + 1e-9)


def bass(note, dur, gain=1.0, cutoff=380):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = hz(note)
    y = 0.7 * saw(f, n) + 0.5 * np.sin(2 * np.pi * f * t)
    y = lp(y, cutoff, 2) * np.minimum(1, t / 0.006) * np.exp(-t / max(dur, 0.1)) * np.minimum(1, (n - np.arange(n)) / (0.01 * SR))
    return gain * y / (np.abs(y).max() + 1e-9)


def lead(note, dur, gain=1.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = hz(note) * (1 + 0.004 * np.sin(2 * np.pi * 5.2 * t) * np.minimum(1, t / 0.3))
    ph = np.cumsum(f) / SR
    y = 0.55 * (2 * (ph % 1) - 1) + 0.45 * np.sign(np.sin(2 * np.pi * ph)) * 0.6
    y = lp(y, 2600, 2) * np.minimum(1, t / 0.03) * np.exp(-t / (dur * 1.2)) * np.minimum(1, (n - np.arange(n)) / (0.04 * SR))
    return gain * y / (np.abs(y).max() + 1e-9)


# ----------------------------------------------------------------- arrangement
drums = np.zeros((N, 2))
bassb = np.zeros((N, 2))
harm = np.zeros((N, 2))
leadb = np.zeros((N, 2))
fx = np.zeros((N, 2))
K, CL, HH, OH = kick(), clap(), hat(), hat(open_=True)


def prog_at(seq, bars):
    return [(b, seq[i % len(seq)]) for i, b in enumerate(bars)]


def harmony(a, b, seq, cutoff=1400, gain=0.5, attack=0.5, arp=None, arp_gain=0.35, arp_div=2, arp_oct=1):
    for t, ch in prog_at(seq, bars_between(a - BAR, b)):
        start, end = max(t, a), min(t + BAR, b)
        if end <= start:
            continue
        place(harm, pad(ch, end - start + 0.4, cutoff, gain=1.0, attack=attack), start, gain)
        if arp:
            notes = CHORDS[ch][1:]
            step = BEAT / arp_div
            k = 0
            tt = t
            while tt < t + BAR - 1e-6:
                if start <= tt < end:
                    nn = notes[(k * 2 + (k // 4)) % len(notes)]
                    name, o = nn[:-1], int(nn[-1]) + arp_oct
                    p = pluck(hz(f"{name}{o}"), 0.45, 2400 + 800 * np.sin(k), 1.0)
                    place(harm, S.pan(p, 0.35 * np.sin(k * 1.7)), tt, arp_gain)
                    place(harm, S.pan(p, -0.35 * np.sin(k * 1.7)), tt + BEAT * 0.75, arp_gain * 0.35)  # dotted-8th echo
                k += 1
                tt += step


def bassline(a, b, seq, pattern="8ths", gain=0.6):
    for t, ch in prog_at(seq, bars_between(a - BAR, b)):
        root = ROOT_OF[ch]
        steps = 8 if pattern == "8ths" else 4
        for k in range(steps):
            tt = t + k * BAR / steps
            if a <= tt < b:
                place(bassb, bass(root if (k % 4) != 3 else root[:-1] + str(int(root[-1]) + 1), BAR / steps * 0.9), tt, gain)


def beat(a, b, kick_every=1, clap_on=(1, 3), hats="8ths", gain=1.0):
    for t in bars_between(a - BAR, b):
        for k in range(4):
            tt = t + k * BEAT
            if a <= tt < b:
                if k % kick_every == 0:
                    place(drums, K, tt, 0.9 * gain)
                if k in clap_on:
                    place(drums, CL, tt, 0.42 * gain)
            if hats:
                for h in range(2 if hats == "8ths" else 4):
                    th = tt + (h + (0.5 if hats == "8ths" else 0)) * BEAT / (2 if hats == "8ths" else 4)
                    if a <= th < b and not (hats == "8ths" and h == 1):
                        place(drums, S.pan(OH if (k == 3 and hats == "8ths") else HH, 0.2), th, 0.16 * gain)


s1, s2, s3, s4, s5, s6, s7 = (SC[k] for k in ("S1", "S2", "S3", "S4", "S5", "S6", "S7"))

# S1 hook: sub drone + heartbeat pulse
drone_n = int((s2[0] + 1.0) * SR)
t = np.arange(drone_n) / SR
drone = 0.6 * np.sin(2 * np.pi * hz("D1") * t) + 0.3 * np.sin(2 * np.pi * hz("A1") * t)
drone *= np.minimum(1, t / 0.4) * np.minimum(1, (drone_n - np.arange(drone_n)) / (1.0 * SR))
place(bassb, S.stereo(drone, 0.2), 0, 0.55)
for k, tt in enumerate(np.arange(0.5, s2[0], BEAT)):
    place(drums, lp(K, 160)[: int(0.3 * SR)], tt, 0.35)
place(harm, pad("Dm9", s2[0] + 0.8, 700, attack=1.2), 0.2, 0.32)

# S2 curious
harmony(s2[0], s3[0], ["Dm9", "Bbmaj7"], cutoff=900, gain=0.4, arp=True, arp_gain=0.22, arp_div=2)
harmony(M["s2_lights_on"], M["s2_lights_off"], ["Dm9", "Bbmaj7"], cutoff=2200, gain=0.12)  # the room "opens"
for tt in np.arange(s2[0], s3[0], BEAT):
    place(drums, S.pan(HH, -0.3), tt + BEAT / 2, 0.08)

# S3 energy
harmony(s3[0], s4[0], ["Dm9", "Bbmaj7", "F", "C"], cutoff=1500, gain=0.4, arp=True, arp_gain=0.26, arp_div=4)
bassline(M["s3_chip"], M["s3_trigger"], ["Dm9", "Bbmaj7", "F", "C"], gain=0.55)
beat(M["s3_chip"], M["s3_trigger"] - 0.05, clap_on=(1, 3), hats="16ths", gain=0.95)
for k in ("s3_trigger", "s3_decide", "s3_execute"):
    place(drums, K, M[k], 1.0)
    place(drums, CL, M[k], 0.5)
    place(bassb, bass("D1", 0.5), M[k], 0.7)

# S4 awe: break, wide pads, swell into the logo, settle
harmony(s4[0], M["s4_logo"], ["Bbmaj9", "F", "Gm7", "Asus"], cutoff=1800, gain=0.42, attack=0.9)
harmony(M["s4_logo"], s5[0], ["Dm9", "Bbmaj9"], cutoff=2400, gain=0.46, attack=0.2, arp=True, arp_gain=0.2, arp_div=2)
for tt in np.arange(M["s4_logo"], s5[0] - 0.3, BEAT):
    place(drums, S.pan(HH, 0.3), tt + BEAT / 2, 0.08)

# S5 groove (under the voice)
harmony(s5[0], s6[0], ["Dm9", "Bbmaj7", "F", "C"], cutoff=1300, gain=0.34, arp=True, arp_gain=0.2, arp_div=4)
bassline(s5[0] + 0.05, s6[0] - 0.2, ["Dm9", "Bbmaj7", "F", "C"], gain=0.45)
beat(s5[0] + 0.05, s6[0] - 0.2, clap_on=(1, 3), hats="8ths", gain=0.7)

# S6 inspiring: VI-III-i-VII, motif from the first benefit
SEQ6 = ["Bbmaj7", "F", "Dm9", "C"]
harmony(s6[0], s7[0], SEQ6, cutoff=1700, gain=0.4, arp=True, arp_gain=0.18, arp_div=2)
bassline(s6[0], s7[0] - BAR / 2, SEQ6, pattern="4ths", gain=0.45)
beat(M.get("s6_b1", s6[0]) - 0.02, s7[0] - BAR / 2, clap_on=(1, 3), hats="8ths", gain=0.55)
motif = [("A4", 1), ("C5", 1), ("D5", 2), ("F5", 1.5), ("E5", 0.5), ("D5", 2)]
for b in bars_between(M.get("s6_b1", s6[0]), s7[0] - BAR)[::2]:
    tt = b
    for note, beats in motif:
        place(leadb, S.stereo(lead(note, beats * BEAT * 0.95), 0.3, rng), tt, 0.16)
        tt += beats * BEAT

# S7 build -> drop on the logo -> final chord rings out
harmony(s7[0], M["s7_logo"], ["Gm7", "Asus"], cutoff=1200, gain=0.38, attack=0.4)
for i, tt in enumerate(np.arange(s7[0], M["s7_logo"] - 0.05, BEAT / 2)):
    k = i / max(1, (M["s7_logo"] - s7[0]) / (BEAT / 2))
    place(drums, CL, tt, 0.08 + 0.3 * k ** 2)
harmony(M["s7_logo"], M["s7_cta"], ["Bbmaj9", "F", "C"], cutoff=2600, gain=0.5, attack=0.05, arp=True, arp_gain=0.24, arp_div=4)
bassline(M["s7_logo"], M["s7_cta"] - 0.02, ["Bbmaj9", "F", "C"], gain=0.6)
beat(M["s7_logo"], M["s7_cta"] - 0.02, clap_on=(1, 3), hats="16ths", gain=1.0)
tt = M["s7_logo"]
for note, beats in motif:
    place(leadb, S.stereo(lead(note, beats * BEAT * 0.95), 0.3, rng), tt, 0.2)
    tt += beats * BEAT
end_chord = pad("Fadd9", TOTAL - M["s7_cta"] + 0.5, 2000, voices=5, attack=0.02)
fade = np.linspace(1, 0, len(end_chord)) ** 1.6
place(harm, end_chord * fade[:, None], M["s7_cta"], 0.6)
place(bassb, S.stereo(bass("F1", TOTAL - M["s7_cta"], cutoff=220), 0.1), M["s7_cta"], 0.7)
place(drums, K, M["s7_cta"], 1.0)

# ----------------------------------------------------------------- bus processing
def sidechain(x, hits, depth=0.45, rel=0.22):
    g = np.ones(len(x))
    for h in hits:
        i = int(h * SR)
        n = int(rel * SR)
        if i < len(g):
            seg = 1 - depth * np.exp(-np.arange(min(n, len(g) - i)) / (0.35 * n))
            g[i:i + len(seg)] = np.minimum(g[i:i + len(seg)], seg)
    return x * g[:, None]


kick_times = []
for a, b in [(M["s3_chip"], M["s3_trigger"]), (s5[0], s6[0]), (M.get("s6_b1", s6[0]), s7[0]), (M["s7_logo"], M["s7_cta"])]:
    kick_times += [t for t in bars_between(a - BAR, b) for t in (t, t + BEAT, t + 2 * BEAT, t + 3 * BEAT) if a <= t < b]
harm = sidechain(harm, kick_times, 0.35)
bassb = sidechain(bassb, kick_times, 0.5, 0.18)
harm = S.add_verb(harm, 0.22, 2.2)[:N]
leadb = S.add_verb(leadb, 0.3, 2.0)[:N]

stems = {"drums": drums, "bass": bassb, "harmony": harm, "lead": leadb}
mix = drums * 0.9 + bassb * 0.85 + harm * 0.75 + leadb * 0.8
mix = hp(mix.T, 32, 2).T if False else np.stack([hp(mix[:, c], 30, 2) for c in range(2)], 1)
mix = mix / np.abs(mix).max() * 10 ** (-3 / 20)
out = ROOT / "assets/music"
(out / "stems").mkdir(parents=True, exist_ok=True)
sf.write(out / "SPARC_SCORE.wav", mix.astype(np.float32), SR, subtype="PCM_24")
for k, v in stems.items():
    sf.write(out / "stems" / f"{k}.wav", (v / (np.abs(v).max() + 1e-9) * 0.7).astype(np.float32), SR, subtype="PCM_16")
print(f"score: {out / 'SPARC_SCORE.wav'}  {N / SR:.2f}s  grid origin {T0:.3f}s  BPM {BPM}")
