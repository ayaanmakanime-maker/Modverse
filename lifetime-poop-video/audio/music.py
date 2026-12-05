"""Original procedural score: a small additive-synthesis orchestra and a step sequencer.

The music follows the film: every scene gets its own style (quirky march, industrial funk, mad
scientist harpsichord, montage build, game-show swing, oom-pah, golden epic, boom-chick, surf,
wonder, plant-tour marimba, anthem), and goes silent right before punchlines.
"""
from __future__ import annotations

from functools import lru_cache

import numpy as np

import sfx as S
from dsp import SR, T, additive, bp, env_adsr, env_exp, fade, hp, lp, pan, phase, saw, white


def m2f(m: float) -> float:
    return 440.0 * 2 ** ((m - 69) / 12)


NOTE = {n: i for i, n in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"])}
NOTE.update({"Db": 1, "Eb": 3, "Gb": 6, "Ab": 8, "Bb": 10})


def n(name: str) -> int:
    """'C4' -> 60, 'Bb2' -> 46."""
    p, o = name[:-1], int(name[-1])
    return 12 * (o + 1) + NOTE[p]


QUAL = {"": (0, 4, 7), "m": (0, 3, 7), "7": (0, 4, 7, 10), "m7": (0, 3, 7, 10), "maj7": (0, 4, 7, 11), "sus": (0, 5, 7)}


def chord(root: str, q: str = "", octave: int = 4) -> list[int]:
    r = n(f"{root}{octave}")
    return [r + i for i in QUAL[q]]


# ---- instruments (cached) -------------------------------------------------------------------
@lru_cache(maxsize=4096)
def inst(name: str, midi: float, dur: float, vel: float = 1.0) -> np.ndarray:
    f = m2f(midi)
    d = max(0.05, dur)
    if name == "pluck":
        x = additive(f, d + 0.4, [k ** -1.2 for k in range(1, 14)], [3 + k * 2.2 for k in range(1, 14)])
    elif name == "harpsi":
        x = additive(f, d + 0.3, [(1 / k) * (1.3 if k % 2 else 0.8) for k in range(1, 20)], [4 + k * 1.6 for k in range(1, 20)])
    elif name == "pizz":
        x = additive(f, d + 0.25, [k ** -1.4 for k in range(1, 10)], [9 + k * 3 for k in range(1, 10)])
    elif name == "marimba":
        x = additive(f, d + 0.5, [1, 0, 0, 0.35, 0, 0, 0, 0, 0, 0.1], [5, 0, 0, 18, 0, 0, 0, 0, 0, 40])
    elif name == "celesta":
        t = T(d + 1.2)
        x = sum(a * np.sin(phase(f * p, len(t))) * np.exp(-t * dc) for p, a, dc in [(1, 1, 2.2), (2, 0.4, 3.5), (3.01, 0.15, 5), (4.1, 0.06, 7)])
    elif name == "steel":
        t = T(d + 0.6)
        x = sum(a * np.sin(phase(f * p, len(t))) * np.exp(-t * dc) for p, a, dc in [(1, 1, 4), (2, 0.5, 5), (3, 0.25, 7), (4.6, 0.12, 10)])
    elif name == "bass":
        t = T(d + 0.08)
        x = additive(f, d + 0.08, [(1 / k) * np.exp(-k * 0.25) for k in range(1, 14)]) + 0.6 * np.sin(phase(f, len(t)))
        x *= env_adsr(len(t), 0.004, 0.18, 0.7, 0.06)
    elif name == "walk":
        t = T(d + 0.1)
        x = additive(f, d + 0.1, [1, 0.5, 0.2, 0.08], [6, 9, 14, 20])
    elif name == "pad":
        t = T(d + 0.6)
        x = sum(additive(f * (1 + det), d + 0.6, [k ** -1.6 for k in range(1, 10)]) for det in (-0.005, 0.0, 0.005))
        x = lp(x, 2600) * env_adsr(len(t), 0.35, 0.6, 0.8, 0.5)
    elif name == "strings":
        t = T(d + 0.3)
        vib = 1 + 0.004 * np.sin(2 * np.pi * 5.3 * t)
        x = sum(saw(f * vib * (1 + det), d + 0.3, 18) for det in (-0.004, 0.004))
        x = lp(x, 3200) * env_adsr(len(t), 0.08, 0.3, 0.85, 0.25)
    elif name == "brass":
        t = T(d + 0.12)
        bright = np.asarray(500 + 3000 * env_exp(len(t), 4, 0.03))
        from dsp import tv_filter
        x = tv_filter(saw(f, d + 0.12, 26) + saw(f * 1.003, d + 0.12, 26), bright, "lowpass")
        x *= env_adsr(len(t), 0.03, 0.2, 0.8, 0.1)
    elif name == "lead":
        t = T(d + 0.08)
        vib = 1 + 0.006 * np.sin(2 * np.pi * 5.5 * t) * np.clip(t / 0.25, 0, 1)
        x = np.sin(phase(f * vib)) + 0.12 * np.sin(2 * phase(f * vib))
        x *= env_adsr(len(t), 0.02, 0.1, 0.85, 0.06)
    elif name == "uke":
        x = additive(f, d + 0.3, [k ** -1.1 for k in range(1, 12)], [6 + k * 3 for k in range(1, 12)])
    elif name == "choir":
        x = S.choir_hit(d + 0.6, (f,))
    else:
        raise ValueError(name)
    return fade(x * vel, 0.002, 0.03).astype(np.float64)


@lru_cache(maxsize=64)
def drum(name: str, vel: float = 1.0) -> np.ndarray:
    if name == "kick":
        t = T(0.4)
        x = np.sin(phase(45 + 110 * np.exp(-t * 28))) * np.exp(-t * 9) + hp(white(0.4), 2000) * np.exp(-t * 200) * 0.3
    elif name == "snare":
        t = T(0.3)
        x = bp(white(0.3), 1200, 7000) * np.exp(-t * 18) * 0.8 + np.sin(phase(190, len(t))) * np.exp(-t * 25) * 0.6
    elif name == "hat":
        t = T(0.06)
        x = hp(white(0.06), 7000) * np.exp(-t * 70)
    elif name == "ohat":
        t = T(0.35)
        x = hp(white(0.35), 6500) * np.exp(-t * 9)
    elif name == "clap":
        t = T(0.25)
        e = sum(np.exp(-np.maximum(0, t - o) * 90) * (t >= o) for o in (0, 0.011, 0.023)) + np.exp(-np.maximum(0, t - 0.03) * 16) * (t >= 0.03) * 0.6
        x = bp(white(0.25), 900, 4500) * e
    elif name == "wood":
        t = T(0.08)
        x = np.sin(phase(1150, len(t))) * np.exp(-t * 60) + np.sin(phase(1830, len(t))) * np.exp(-t * 80) * 0.4
    elif name == "shaker":
        t = T(0.07)
        x = bp(white(0.07), 4000, 11000) * np.sin(np.pi * t / 0.07) ** 2
    elif name == "brush":
        t = T(0.18)
        x = bp(white(0.18), 2500, 9000) * np.exp(-t * 16)
    elif name == "clank":
        x = S.metal_crash(0.35, 520) * 0.6
    elif name == "timp":
        t = T(1.2)
        x = np.sin(phase(70 + 18 * np.exp(-t * 6))) * np.exp(-t * 3) + lp(white(1.2), 300) * np.exp(-t * 12) * 0.3
    elif name == "tom":
        t = T(0.4)
        x = np.sin(phase(110 + 70 * np.exp(-t * 16))) * np.exp(-t * 8)
    elif name == "crash":
        x = S.cymbal(2.0)
    elif name == "hit":
        x = S.orchestra_hit(1.8)
    else:
        raise ValueError(name)
    return fade(np.asarray(x) * vel, 0.0005, 0.02)


# ---- sequencer --------------------------------------------------------------------------
class Section:
    def __init__(self, t0: float, t1: float, bpm: float, gain: float = 1.0):
        self.t0, self.t1, self.bpm, self.gain = t0, t1, bpm, gain
        self.spb = 60.0 / bpm
        self.buf = np.zeros((2, int((t1 - t0 + 3.0) * SR)))
        self.beats = (t1 - t0) / self.spb
        self.mutes: list[tuple[float, float]] = []

    def at(self, beat: float) -> float:
        return beat * self.spb

    def add(self, x: np.ndarray, sec: float, vel: float = 1.0, p: float = 0.0):
        s = int(sec * SR)
        if s < 0 or s >= self.buf.shape[1]:
            return
        st = pan(x * vel, p)
        e = min(self.buf.shape[1], s + st.shape[1])
        self.buf[:, s:e] += st[:, : e - s]

    def note(self, name: str, midi: float, beat: float, length: float, vel: float = 0.7, p: float = 0.0):
        sec = self.at(beat)
        if sec > self.t1 - self.t0:
            return
        self.add(inst(name, round(midi, 2), round(length * self.spb, 3), 1.0), sec, vel, p)

    def chord(self, name: str, notes, beat: float, length: float, vel: float = 0.5, p: float = 0.0, spread: float = 0.5):
        for i, m in enumerate(notes):
            self.note(name, m, beat, length, vel / max(1, len(notes) ** 0.5), p + spread * (i / max(1, len(notes) - 1) - 0.5))

    def hit(self, name: str, beat: float, vel: float = 0.7, p: float = 0.0):
        sec = self.at(beat)
        if sec > self.t1 - self.t0:
            return
        self.add(drum(name), sec, vel, p)

    def hit_at(self, name: str, scene_sec: float, vel: float = 0.8, p: float = 0.0):
        self.add(drum(name), scene_sec, vel, p)

    def mute(self, a: float, b: float):
        """Silence (scene-relative seconds) with short fades — the 'beat of silence' before a joke."""
        self.mutes.append((a, b))

    def render(self) -> tuple[int, np.ndarray]:
        n = self.buf.shape[1]
        t = np.arange(n) / SR
        g = np.ones(n)
        for a, b in self.mutes:  # fade out over 60 ms into the gap, back in over 40 ms after it
            g *= 1 - np.clip(np.minimum((t - (a - 0.06)) / 0.06, (b + 0.04 - t) / 0.04), 0, 1)
        end = self.t1 - self.t0
        g *= np.clip((end + 0.35 - t) / 0.35, 0, 1)
        g *= np.clip(t / 0.03, 0, 1)
        return int(self.t0 * SR), self.buf * g * self.gain


def bars(sec: Section, start_beat: float = 0, end_beat: float | None = None, per: int = 4):
    end = sec.beats if end_beat is None else end_beat
    b = start_beat
    i = 0
    while b < end:
        yield i, b
        b += per
        i += 1
