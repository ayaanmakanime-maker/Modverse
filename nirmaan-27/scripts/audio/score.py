"""Original score for NIRMAAN '27: cinematic electronic, A minor, 120 BPM (one bar = 2.000 s, grid from t = 0).

Every sound is synthesised here from oscillators and filtered noise: no samples, no loops, no third-party music.
The arrangement follows the eight scene windows of src/config/production.json (all scene cuts sit on beats):

  hook        0-4    sub drone, heartbeat pulse, dark pad             (tension)
  reveal      4-9    wide pads + shimmering arpeggio, swell to the title  (awe)
  hackathon   9-14   beat enters: kick, 16th hats, 8th bass, arps        (energy)
  challenge  14-20   groove + accents on SOLVE / BUILD / AUTOMATE
  rewards    20-25   brighter progression, lead motif                    (triumph)
  timeline   25-33   half-time, lighter, lift on the finale date
  eligibility 33-38  build: rising clap roll into the CTA
  cta        38-44   drop, motif, final resolve on C(add9) that rings out
"""
from __future__ import annotations

import numpy as np

import sfx as S

SR = S.SR
BPM = 120.0
BEAT = 60 / BPM
BAR = 4 * BEAT
rng = np.random.default_rng(27)

NOTE = {"C": 0, "C#": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "Bb": 10, "B": 11}


def hz(n: str) -> float:
    name, octv = n[:-1], int(n[-1])
    return 440.0 * 2 ** ((NOTE[name] + 12 * (octv + 1) - 69) / 12)


CHORDS = {
    "Am9": ["A2", "C3", "E3", "G3", "B3"], "Fmaj7": ["F2", "A2", "C3", "E3", "A3"], "C": ["C3", "E3", "G3", "C4", "E4"],
    "G": ["G2", "B2", "D3", "G3", "B3"], "Dm7": ["D3", "F3", "A3", "C4"], "Esus": ["E2", "B2", "E3", "A3", "B3"],
    "Fmaj9": ["F2", "C3", "E3", "G3", "A3"], "Cadd9": ["C3", "G3", "C4", "D4", "E4"], "Gsus": ["G2", "D3", "G3", "C4", "D4"],
}
ROOT_OF = {"Am9": "A1", "Fmaj7": "F1", "C": "C2", "G": "G1", "Dm7": "D2", "Esus": "E1", "Fmaj9": "F1", "Cadd9": "C2", "Gsus": "G1"}


def lp(x, f, o=2):
    return S.butter(x, "lowpass", f, o)


def hp(x, f, o=2):
    return S.butter(x, "highpass", f, o)


def place(buf, x, t, gain=1.0):
    i = int(round(t * SR))
    if i >= len(buf) or i + len(x) <= 0:
        return
    if i < 0:
        x, i = x[-i:], 0
    x = x[: len(buf) - i]
    buf[i:i + len(x)] += gain * (x if x.ndim == 2 else np.stack([x, x], 1))


def bars_between(a, b):
    k = int(np.ceil(a / BAR - 1e-6))
    out = []
    while k * BAR < b - 1e-6:
        out.append(k * BAR)
        k += 1
    return out


# ------------------------------------------------------------------ instruments
def kick():
    n = int(0.45 * SR)
    t = np.arange(n) / SR
    f = 44 + 110 * np.exp(-t / 0.03)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.18)
    y += 0.22 * hp(rng.standard_normal(n), 3000) * np.exp(-t / 0.004)
    return y / np.abs(y).max()


def clap():
    n = int(0.35 * SR)
    t = np.arange(n) / SR
    e = sum(np.exp(-np.clip(t - d, 0, None) / 0.011) * (t >= d) for d in (0, 0.012, 0.024))
    e = e + 0.5 * np.exp(-np.clip(t - 0.03, 0, None) / 0.13) * (t >= 0.03)
    y = S.butter(rng.standard_normal(n), "bandpass", [950, 4400]) * e
    y = S.add_verb(S.stereo(y / np.abs(y).max(), 0.5, rng), 0.25, 1.0)[:n]
    return y / np.abs(y).max()


def hat(open_=False):
    n = int((0.22 if open_ else 0.05) * SR)
    t = np.arange(n) / SR
    y = hp(rng.standard_normal(n), 7800, 4) * np.exp(-t / (0.07 if open_ else 0.011))
    return y / np.abs(y).max()


def saw(f, n, detune=0.0):
    t = np.arange(n) / SR
    return 2 * ((f * (1 + detune) * t + rng.uniform()) % 1.0) - 1


def pad(chord, dur, cutoff=1400, voices=4, attack=0.6):
    n = int(dur * SR)
    L, R = np.zeros(n), np.zeros(n)
    for note in CHORDS[chord]:
        f = hz(note)
        for v in range(voices):
            s = saw(f, n, (v - (voices - 1) / 2) * 0.006)
            (L if v % 2 else R)[:] += s
            (R if v % 2 else L)[:] += 0.4 * s
    e = np.minimum(1, np.arange(n) / (attack * SR)) * np.minimum(1, (n - np.arange(n)) / (0.5 * SR))
    y = np.stack([lp(L, cutoff), lp(R, cutoff)], 1) * e[:, None]
    return y / (np.abs(y).max() + 1e-9)


def pluck(f, dur=0.45, bright=3000):
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = 0.6 * np.sin(2 * np.pi * f * t) + 0.4 * saw(f, n)
    y = S.lowpass_sweep(y, 300 + bright * np.exp(-t / 0.06), 0.7) * np.exp(-t / 0.17)
    return y / (np.abs(y).max() + 1e-9)


def bass(note, dur, cutoff=380):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = hz(note)
    y = 0.7 * saw(f, n) + 0.5 * np.sin(2 * np.pi * f * t)
    y = lp(y, cutoff) * np.minimum(1, t / 0.006) * np.exp(-t / max(dur, 0.1)) * np.minimum(1, (n - np.arange(n)) / (0.01 * SR))
    return y / (np.abs(y).max() + 1e-9)


def lead(note, dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = hz(note) * (1 + 0.004 * np.sin(2 * np.pi * 5.2 * t) * np.minimum(1, t / 0.3))
    ph = np.cumsum(f) / SR
    y = 0.55 * (2 * (ph % 1) - 1) + 0.27 * np.sign(np.sin(2 * np.pi * ph))
    y = lp(y, 2800) * np.minimum(1, t / 0.03) * np.exp(-t / (dur * 1.2)) * np.minimum(1, (n - np.arange(n)) / (0.04 * SR))
    return y / (np.abs(y).max() + 1e-9)


MOTIF = [("E5", 1), ("G5", 1), ("A5", 2), ("C6", 1.5), ("B5", 0.5), ("A5", 2)]


# ------------------------------------------------------------------ arrangement
def compose(total_s: float, accents: dict[str, float]) -> dict[str, np.ndarray]:
    """accents: absolute times (s) for musical hits: title, solve, build, automate, win, finale."""
    N = int(round(total_s * SR))
    drums, bassb, harm, leadb = (np.zeros((N, 2)) for _ in range(4))
    K, CL, HH, OH = kick(), clap(), hat(), hat(True)
    kicks: list[float] = []

    def harmony(a, b, seq, cutoff=1400, gain=0.5, attack=0.5, arp=False, arp_gain=0.3, div=2, oct_=1):
        for i, t in enumerate(bars_between(a - BAR + 1e-6, b)):
            ch = seq[i % len(seq)]
            s, e = max(t, a), min(t + BAR, b)
            if e <= s:
                continue
            place(harm, pad(ch, e - s + 0.4, cutoff, attack=attack), s, gain)
            if arp:
                notes = CHORDS[ch][1:]
                step = BEAT / div
                k, tt = 0, t
                while tt < t + BAR - 1e-6:
                    if s <= tt < e:
                        nn = notes[(k * 2 + k // 4) % len(notes)]
                        p = pluck(hz(nn[:-1] + str(int(nn[-1]) + oct_)), 0.45, 2400 + 800 * np.sin(k))
                        place(harm, S.pan(p, 0.35 * np.sin(k * 1.7)), tt, arp_gain)
                        place(harm, S.pan(p, -0.35 * np.sin(k * 1.7)), tt + 0.75 * BEAT, arp_gain * 0.33)
                    k += 1
                    tt += step

    def bassline(a, b, seq, steps=8, gain=0.55):
        for i, t in enumerate(bars_between(a - BAR + 1e-6, b)):
            root = ROOT_OF[seq[i % len(seq)]]
            for k in range(steps):
                tt = t + k * BAR / steps
                if a - 1e-6 <= tt < b:
                    note = root if k % 4 != 3 else root[:-1] + str(int(root[-1]) + 1)
                    place(bassb, bass(note, BAR / steps * 0.9), tt, gain)

    def beat(a, b, kick_beats=(0, 1, 2, 3), clap_on=(1, 3), hats="16ths", gain=1.0):
        for t in bars_between(a - BAR + 1e-6, b):
            for k in range(4):
                tt = t + k * BEAT
                if a - 1e-6 <= tt < b:
                    if k in kick_beats:
                        place(drums, K, tt, 0.9 * gain)
                        kicks.append(tt)
                    if k in clap_on:
                        place(drums, CL, tt, 0.4 * gain)
                if hats:
                    sub = 4 if hats == "16ths" else 2
                    for h in range(sub):
                        th = tt + h * BEAT / sub
                        if a - 1e-6 <= th < b and (hats == "16ths" or h == 1):
                            place(drums, S.pan(OH if (hats == "8ths" and k == 3) else HH, 0.2), th, (0.15 if h % 2 else 0.1) * gain)

    def motif(t0, gain=0.17):
        tt = t0
        for note, beats in MOTIF:
            place(leadb, S.stereo(lead(note, beats * BEAT * 0.95), 0.3, rng), tt, gain)
            tt += beats * BEAT

    def hit(t, note="A1", g=1.0):
        place(drums, K, t, 1.0 * g)
        place(bassb, bass(note, 0.6, 300), t, 0.7 * g)
        kicks.append(t)

    # hook: sub drone + heartbeat + dark pad
    n = int(4.4 * SR)
    t = np.arange(n) / SR
    drone = (0.6 * np.sin(2 * np.pi * hz("A1") * t) + 0.3 * np.sin(2 * np.pi * hz("E2") * t)) * np.minimum(1, t / 0.5) * np.minimum(1, (n - np.arange(n)) / (0.6 * SR))
    place(bassb, S.stereo(drone, 0.2, rng), 0, 0.5)
    for tt in np.arange(0.5, 3.4, BEAT * 2):
        place(drums, lp(K, 150)[: int(0.3 * SR)], tt, 0.4)
        place(drums, lp(K, 150)[: int(0.3 * SR)], tt + 0.22, 0.22)
    place(harm, pad("Am9", 4.2, 650, attack=1.2), 0.15, 0.3)

    # reveal: wide pads + arpeggio, swell to the title
    harmony(4.0, 9.0, ["Fmaj9", "Cadd9", "Gsus"], cutoff=1900, gain=0.42, attack=0.25, arp=True, arp_gain=0.2, div=2)
    hit(4.0, "F1", 0.9)
    hit(accents["title"], "A1", 0.8)

    # hackathon + challenge: the groove
    SEQ = ["Am9", "Fmaj7", "C", "G"]
    harmony(9.0, 20.0, SEQ, cutoff=1500, gain=0.36, arp=True, arp_gain=0.24, div=4)
    bassline(9.0, 20.0, SEQ, gain=0.5)
    beat(9.0, 14.0, clap_on=(), hats="16ths", gain=0.8)
    beat(14.0, 20.0, clap_on=(1, 3), hats="16ths", gain=0.9)
    for k in ("solve", "build", "automate"):
        place(drums, CL, accents[k], 0.35)

    # rewards: brighter, motif
    SEQ_W = ["Fmaj7", "G", "Am9", "C"]
    harmony(20.0, 25.0, SEQ_W, cutoff=2600, gain=0.4, arp=True, arp_gain=0.22, div=4)
    bassline(20.0, 25.0, SEQ_W, gain=0.55)
    beat(20.0, 24.9, clap_on=(1, 3), hats="16ths", gain=1.0)
    hit(20.0, "F1", 0.9)
    motif(accents["win"] - (accents["win"] % BEAT))

    # timeline: half-time, lighter; lift on the finale
    SEQ_T = ["Dm7", "Am9", "Fmaj7", "Esus"]
    harmony(25.0, 33.0, SEQ_T, cutoff=1300, gain=0.36, arp=True, arp_gain=0.2, div=2)
    harmony(accents["finale"], 33.0, ["Fmaj7", "Esus"], cutoff=2600, gain=0.12, attack=0.4)
    bassline(25.0, 33.0, SEQ_T, steps=4, gain=0.5)
    beat(25.0, 32.95, kick_beats=(0, 2), clap_on=(2,), hats="8ths", gain=0.65)

    # eligibility: build into the CTA
    harmony(33.0, 38.0, ["Fmaj7", "G"], cutoff=1700, gain=0.38, attack=0.3, arp=True, arp_gain=0.2, div=4)
    bassline(33.0, 37.5, ["Fmaj7", "G"], gain=0.5)
    beat(33.0, 35.0, kick_beats=(0, 2), clap_on=(), hats="8ths", gain=0.7)
    beat(35.0, 37.4, kick_beats=(0, 1, 2, 3), clap_on=(), hats="16ths", gain=0.8)
    roll = np.arange(35.0, 37.45, BEAT / 4)
    for i, tt in enumerate(roll):
        place(drums, CL, tt, 0.05 + 0.3 * (i / len(roll)) ** 2)

    # cta: drop, motif, then the resolve that rings out
    SEQ_A = ["Am9", "Fmaj7", "C", "G"]
    harmony(38.0, 42.0, SEQ_A, cutoff=2800, gain=0.42, attack=0.05, arp=True, arp_gain=0.24, div=4)
    bassline(38.0, 41.95, SEQ_A, gain=0.55)
    beat(38.0, 41.95, clap_on=(1, 3), hats="16ths", gain=1.0)
    hit(38.0, "A1", 1.0)
    motif(38.0, 0.18)
    end = pad("Cadd9", total_s - 42.0 + 0.6, 2200, voices=5, attack=0.02)
    end *= (np.linspace(1, 0, len(end)) ** 1.5)[:, None]
    place(harm, end, 42.0, 0.6)
    ring = bass("C2", total_s - 42.0, 240)
    place(bassb, S.stereo(ring * np.linspace(1, 0, len(ring)) ** 1.2, 0.1, rng), 42.0, 0.7)
    hit(42.0, "C2", 1.0)

    # bus processing: kick sidechain, space
    def sidechain(x, depth, rel):
        g = np.ones(len(x))
        n = int(rel * SR)
        for h in kicks:
            i = int(h * SR)
            if i < len(g):
                seg = 1 - depth * np.exp(-np.arange(min(n, len(g) - i)) / (0.35 * n))
                g[i:i + len(seg)] = np.minimum(g[i:i + len(seg)], seg)
        return x * g[:, None]

    harm = S.add_verb(sidechain(harm, 0.35, 0.22), 0.22, 2.2)[:N]
    bassb = sidechain(bassb, 0.5, 0.18)
    leadb = S.add_verb(leadb, 0.3, 2.0)[:N]
    mix = drums * 0.9 + bassb * 0.85 + harm * 0.75 + leadb * 0.8
    mix = np.stack([hp(mix[:, c], 30) for c in range(2)], 1)
    peak = np.abs(mix).max()
    return {"mix": mix / peak * 10 ** (-3 / 20), "drums": drums, "bass": bassb, "harmony": harm, "lead": leadb}
