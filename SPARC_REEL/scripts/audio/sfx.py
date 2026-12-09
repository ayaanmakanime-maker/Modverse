#!/usr/bin/env python3
"""
Procedural sound-design library: every sound is synthesised from noise and oscillators, so it is
original, licence-free and reproducible from a seed. All functions return float32 stereo arrays
shaped (n, 2) at SR, peak-normalised to about -1 dBFS; the mixer sets their level.

Vocabulary (what each is for in a product film):
  whoosh      camera moves, trucks, transitions (band sweep through pink noise, stereo pass-by)
  swish       small, fast element arrivals
  riser       tension into a reveal (rising band + glide, ends on the cue)
  suck        reverse inhale into a collapse / cut
  impact      logo lock, hard cuts (sub drop + transient + body + tail)
  shimmer     light sweeps, "clarity" moments (high partial cluster)
  pop / click / tick / toggle / chime   interface foley
  swell       warm low swell under an emotional last word
  bed         evolving harmonic drone with an air layer; brightness follows the story
"""
from __future__ import annotations

import numpy as np
from scipy import signal

SR = 48000


# ----------------------------------------------------------------- helpers
def _rng(seed: int | None):
    return np.random.default_rng(seed)


def _n(dur: float) -> int:
    return max(1, int(round(dur * SR)))


def pink(n: int, rng) -> np.ndarray:
    """Pink (1/f) noise via spectral shaping."""
    w = rng.standard_normal(n)
    W = np.fft.rfft(w)
    f = np.fft.rfftfreq(n, 1 / SR)
    f[0] = f[1]
    W /= np.sqrt(f)
    x = np.fft.irfft(W, n)
    return x / (np.abs(x).max() + 1e-9)


def band_sweep(x: np.ndarray, centre_hz: np.ndarray, width_oct: float = 0.9, floor: float = 0.0) -> np.ndarray:
    """Time-varying band-pass: a gaussian bump (in octaves) whose centre follows centre_hz (per sample)."""
    nper = 1024
    f, t, Z = signal.stft(x, SR, nperseg=nper, noverlap=nper * 3 // 4, boundary="even")
    idx = np.clip((t * SR).astype(int), 0, len(centre_hz) - 1)
    c = centre_hz[idx][None, :]
    ff = np.maximum(f, 20)[:, None]
    g = np.exp(-0.5 * (np.log2(ff / c) / width_oct) ** 2)
    Z *= np.maximum(g, floor)
    _, y = signal.istft(Z, SR, nperseg=nper, noverlap=nper * 3 // 4, boundary=True)
    y = y[: len(x)]
    if len(y) < len(x):
        y = np.pad(y, (0, len(x) - len(y)))
    return y


def lowpass_sweep(x: np.ndarray, cutoff_hz: np.ndarray, slope_oct: float = 0.6) -> np.ndarray:
    """Time-varying soft low-pass (STFT mask): full level below cutoff, gaussian roll-off above."""
    nper = 2048
    f, t, Z = signal.stft(x, SR, nperseg=nper, noverlap=nper * 3 // 4, boundary="even")
    idx = np.clip((t * SR).astype(int), 0, len(cutoff_hz) - 1)
    c = cutoff_hz[idx][None, :]
    ff = np.maximum(f, 1)[:, None]
    over = np.maximum(0, np.log2(ff / c))
    Z *= np.exp(-0.5 * (over / slope_oct) ** 2)
    _, y = signal.istft(Z, SR, nperseg=nper, noverlap=nper * 3 // 4, boundary=True)
    y = y[: len(x)]
    if len(y) < len(x):
        y = np.pad(y, (0, len(x) - len(y)))
    return y


def butter(x, kind, hz, order=2):
    sos = signal.butter(order, hz, kind, fs=SR, output="sos")
    return signal.sosfilt(sos, x, axis=0)


def pan(mono: np.ndarray, p) -> np.ndarray:
    """Equal-power pan; p in [-1, 1] (scalar or per-sample)."""
    p = np.broadcast_to(np.asarray(p, dtype=float), mono.shape)
    a = (p + 1) * np.pi / 4
    return np.stack([mono * np.cos(a), mono * np.sin(a)], axis=1)


def stereo(mono: np.ndarray, width: float = 0.0, rng=None) -> np.ndarray:
    """Centre a mono sound; optional width via a short decorrelating delay on one side."""
    if width <= 0:
        return np.stack([mono, mono], axis=1) * 0.7071
    d = int(0.004 * SR)
    side = np.concatenate([np.zeros(d), mono[:-d]])
    return np.stack([mono + width * side, mono - width * side], axis=1) * 0.7071


def env(n: int, attack: float, release: float, curve: float = 3.0, peak_at: float | None = None) -> np.ndarray:
    """Attack/release envelope; exponential-ish segments. peak_at (s) overrides attack length."""
    a = _n(peak_at if peak_at is not None else attack)
    a = min(a, n - 1)
    t1 = np.linspace(0, 1, a, endpoint=False) ** curve
    r = n - a
    t2 = np.exp(-np.linspace(0, 1, r) * (5.0 / max(release, 1e-3)) * (r / SR))
    return np.concatenate([t1, t2])


def norm(x: np.ndarray, peak_db: float = -1.0) -> np.ndarray:
    m = np.abs(x).max()
    return (x / m * 10 ** (peak_db / 20)).astype(np.float32) if m > 0 else x.astype(np.float32)


def reverb_ir(dur: float = 1.6, seed: int = 1, damp_hz: float = 5000, predelay: float = 0.012) -> np.ndarray:
    """Synthetic stereo hall IR: decorrelated exponentially decaying noise, darker as it decays."""
    rng = _rng(seed)
    n = _n(dur)
    t = np.arange(n) / SR
    decay = np.exp(-t * 6.9 / dur)  # -60 dB at dur
    out = []
    for _ in range(2):
        x = rng.standard_normal(n) * decay
        cut = damp_hz * np.exp(-t / dur * 1.6) + 600
        x = lowpass_sweep(x, cut, 0.8)
        out.append(x)
    ir = np.stack(out, axis=1)
    ir = np.concatenate([np.zeros((_n(predelay), 2)), ir])
    return ir / np.sqrt((ir ** 2).sum(axis=0)).max()


def add_verb(x: np.ndarray, wet: float = 0.2, dur: float = 1.4, seed: int = 3) -> np.ndarray:
    ir = reverb_ir(dur, seed)
    wetsig = np.stack([signal.fftconvolve(x[:, c], ir[:, c])[: len(x) + len(ir)] for c in range(2)], axis=1)
    dry = np.concatenate([x, np.zeros((len(wetsig) - len(x), 2))])
    return dry + wet * wetsig


# ----------------------------------------------------------------- sounds
def whoosh(dur=0.7, f0=350, f1=2600, f2=700, peak=0.6, width=0.8, direction=1, seed=None, body=0.35) -> np.ndarray:
    """Pass-by whoosh. Band centre rises f0→f1 until the peak (fraction of dur) then falls to f2."""
    rng = _rng(seed)
    n = _n(dur)
    x = pink(n, rng)
    k = int(n * peak)
    c = np.concatenate([np.geomspace(f0, f1, k), np.geomspace(f1, f2, n - k)])
    y = band_sweep(x, c, 0.85)
    lo = butter(rng.standard_normal(n), "lowpass", 220) * body
    y = y / (np.abs(y).max() + 1e-9) + lo / (np.abs(lo).max() + 1e-9) * body
    e = np.concatenate([np.linspace(0, 1, k) ** 2.2, np.exp(-np.linspace(0, 6, n - k))])
    y *= e
    p = np.linspace(-width, width, n) * direction
    return norm(pan(y, p))


def swish(dur=0.28, f0=1800, f1=6500, seed=None, direction=1) -> np.ndarray:
    return whoosh(dur, f0, f1, f1 * 0.6, peak=0.45, width=0.5, direction=direction, seed=seed, body=0.0)


def riser(dur=1.2, f0=300, f1=6000, seed=None, tone=True) -> np.ndarray:
    """Builds to the end of the sound; anchor it with align: end."""
    rng = _rng(seed)
    n = _n(dur)
    t = np.linspace(0, 1, n)
    x = pink(n, rng)
    y = band_sweep(x, np.geomspace(f0, f1, n), 0.7)
    y /= np.abs(y).max() + 1e-9
    if tone:
        ph = 2 * np.pi * np.cumsum(np.geomspace(110, 440, n)) / SR
        y += 0.18 * (np.sin(ph) + 0.4 * np.sin(2 * ph + 0.3)) * t
    y *= t ** 2.6 * (1 - np.exp(-(1 - t) * 400))
    return norm(stereo(y, 0.6))


def suck(dur=0.8, seed=None) -> np.ndarray:
    """Reverse inhale: a reversed, reverberant noise burst that ends hard."""
    rng = _rng(seed)
    n = _n(dur * 0.4)
    burst = butter(pink(n, rng), "bandpass", [500, 7000]) * env(n, 0.002, 0.15)
    tail = add_verb(stereo(burst, 0.5), wet=1.0, dur=dur * 0.9, seed=(seed or 0) + 11)
    rev = tail[::-1][-_n(dur):]
    return norm(rev)


def impact(dur=2.2, sub_hz=(72, 36), seed=None, bright=1.0, verb=0.28) -> np.ndarray:
    rng = _rng(seed)
    n = _n(dur)
    t = np.arange(n) / SR
    f = sub_hz[1] + (sub_hz[0] - sub_hz[1]) * np.exp(-t / 0.09)
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.55)
    body = butter(rng.standard_normal(n), "lowpass", 380) * np.exp(-t / 0.09)
    body /= np.abs(body).max() + 1e-9
    click = butter(rng.standard_normal(n), "bandpass", [1800, 7000]) * np.exp(-t / 0.006)
    click /= np.abs(click).max() + 1e-9
    y = sub + 0.45 * body + 0.35 * bright * click
    out = add_verb(stereo(y, 0.3), wet=verb, dur=1.8, seed=(seed or 0) + 5)[:n]
    return norm(out)


def shimmer(dur=1.8, root_hz=1174.7, seed=None, partials=(1, 1.5, 2, 2.245, 3)) -> np.ndarray:
    """Glassy cluster (D6, A6, D7, E7, A7 by default) with slow detune beating and a soft attack."""
    rng = _rng(seed)
    n = _n(dur)
    t = np.arange(n) / SR
    y = np.zeros(n)
    for i, m in enumerate(partials):
        for d in (-1, 1):
            fr = root_hz * m * (1 + d * 0.0015 * (i + 1))
            y += np.sin(2 * np.pi * fr * t + rng.uniform(0, 6.28)) / (1 + i * 0.6)
    y *= env(n, 0.06, dur * 0.7, curve=1.5)
    y *= 1 + 0.15 * np.sin(2 * np.pi * 5.2 * t)
    out = add_verb(pan(y, np.sin(t * 2.1) * 0.4), wet=0.45, dur=2.0, seed=(seed or 0) + 7)[:n]
    return norm(out)


def pop(pitch=720, dur=0.16, seed=None, pan_pos=0.0) -> np.ndarray:
    n = _n(dur)
    t = np.arange(n) / SR
    f = pitch * (0.62 + 0.38 * np.exp(-t / 0.018))
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.045)
    y += 0.3 * np.sin(2 * np.pi * np.cumsum(f * 2.01) / SR) * np.exp(-t / 0.02)
    rng = _rng(seed)
    y += 0.15 * butter(rng.standard_normal(n), "highpass", 3000) * np.exp(-t / 0.003)
    return norm(pan(y, pan_pos))


def click(dur=0.05, seed=None, tone_hz=2200) -> np.ndarray:
    rng = _rng(seed)
    n = _n(dur)
    t = np.arange(n) / SR
    y = butter(rng.standard_normal(n), "bandpass", [2500, 9000]) * np.exp(-t / 0.0025)
    y /= np.abs(y).max() + 1e-9
    y += 0.5 * np.sin(2 * np.pi * tone_hz * t) * np.exp(-t / 0.008)
    y += 0.4 * np.sin(2 * np.pi * 180 * t) * np.exp(-t / 0.012)  # little body
    return norm(stereo(y))


def tick(pitch=5200, dur=0.03, seed=None, pan_pos=0.0) -> np.ndarray:
    rng = _rng(seed)
    n = _n(dur)
    t = np.arange(n) / SR
    y = butter(rng.standard_normal(n), "bandpass", [pitch * 0.7, min(pitch * 1.4, 20000)]) * np.exp(-t / 0.004)
    y += 0.4 * np.sin(2 * np.pi * pitch * 0.5 * t) * np.exp(-t / 0.006)
    return norm(pan(y, pan_pos))


def toggle(seed=None) -> np.ndarray:
    a = click(0.05, seed, 1900)
    b = pop(980, 0.14, seed)
    out = np.zeros((_n(0.2), 2), np.float32)
    out[: len(a)] += a
    o = _n(0.035)
    out[o : o + len(b)] += 0.8 * b[: len(out) - o]
    return norm(out)


def chime(notes=(880.0, 1318.5), gap=0.07, dur=0.9, seed=None, pan_pos=0.0) -> np.ndarray:
    """Soft two-note glass chime (generic interface notification, not any platform's sound)."""
    n = _n(dur + gap * len(notes))
    t = np.arange(n) / SR
    y = np.zeros(n)
    for i, f in enumerate(notes):
        s = _n(gap * i)
        tt = t[: n - s]
        e = (1 - np.exp(-tt / 0.002)) * np.exp(-tt / 0.28)
        y[s:] += (np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(2 * np.pi * f * 2.76 * tt) * np.exp(-tt / 0.08)) * e
    out = add_verb(pan(y, pan_pos), wet=0.25, dur=1.0, seed=(seed or 0) + 9)[:n]
    return norm(out)


def swell(dur=2.4, root_hz=73.42, seed=None) -> np.ndarray:
    """Warm low swell (root + fifth + octave), filter opening then closing."""
    n = _n(dur)
    t = np.arange(n) / SR
    y = sum(signal.sawtooth(2 * np.pi * root_hz * m * t * (1 + d)) for m in (1, 1.5, 2) for d in (-0.003, 0.003))
    tt = t / dur
    cut = 180 + 1400 * np.sin(np.pi * np.clip(tt * 1.2, 0, 1)) ** 2
    y = lowpass_sweep(y, cut, 0.5)
    y *= np.sin(np.pi * np.clip(tt, 0, 1)) ** 1.5
    return norm(stereo(y, 0.7))


def ticks(n=14, dur=0.6, seed=None, f_lo=3500, f_hi=7500, spread=0.6) -> np.ndarray:
    """A scatter of data ticks (random times, pitches, positions), denser at the start."""
    rng = _rng(seed)
    out = np.zeros((_n(dur) + _n(0.05), 2))
    for k in range(n):
        t0 = dur * (rng.uniform() ** 1.6)
        x = tick(rng.uniform(f_lo, f_hi), 0.03, int(rng.integers(1e6)), rng.uniform(-spread, spread)) * rng.uniform(0.4, 1.0)
        s = _n(t0)
        out[s : s + len(x)] += x[: len(out) - s]
    return norm(out)


def rise_pops(n=8, dur=0.3, f0=520, f1=1040, seed=None) -> np.ndarray:
    """Ascending interface pops (bars growing, items stacking)."""
    out = np.zeros((_n(dur) + _n(0.2), 2))
    for k in range(n):
        x = pop(f0 * (f1 / f0) ** (k / max(1, n - 1)), 0.14, (seed or 0) + k, pan_pos=-0.4 + 0.8 * k / max(1, n - 1))
        s = _n(dur * k / max(1, n - 1))
        out[s : s + len(x)] += x[: len(out) - s] * (0.7 + 0.3 * k / n)
    return norm(out)


# ----------------------------------------------------------------- ambience bed
NOTE = {"D2": 73.42, "A2": 110.0, "D3": 146.83, "E3": 164.81, "F3": 174.61, "F#3": 185.0, "G3": 196.0, "A3": 220.0,
        "C4": 261.63, "B3": 246.94, "G2": 98.0, "F#4": 369.99, "D4": 293.66, "E4": 329.63, "F#4": 369.99, "A4": 440.0, "Bb2": 116.54, "C3": 130.81, "Eb3": 155.56}


def bed(total_s: float, sections: list[dict], seed: int = 11, air_db: float = -24.0) -> np.ndarray:
    """
    Harmonic drone. sections: [{start, end, notes:[...], cutoff:[from,to], gain_db}], crossfaded 1.2 s.
    Each note is three detuned saws; a slow STFT low-pass gives the brightness curve; pink "air" on top.
    """
    rng = _rng(seed)
    n = _n(total_s)
    t = np.arange(n) / SR
    out = np.zeros((n, 2))
    xf = 1.2
    cutoff = np.full(n, 300.0)
    for s in sections:
        a, b = _n(max(0, s["start"] - xf / 2)), min(n, _n(s["end"] + xf / 2))
        if b <= a:
            continue
        tt = t[a:b]
        voice = np.zeros((b - a, 2))
        for k, name in enumerate(s["notes"]):
            f = NOTE[name] if isinstance(name, str) else float(name)
            for j, d in enumerate((-0.0035, 0.0, 0.0042)):
                ph = rng.uniform(0, 1)
                lfo = 1 + 0.0012 * np.sin(2 * np.pi * (0.07 + 0.02 * j) * tt + k)
                w = signal.sawtooth(2 * np.pi * (f * (1 + d) * lfo * tt + ph))
                p = (j - 1) * 0.6
                voice += pan(w / (1 + 0.25 * k), p)
        g = np.ones(b - a)
        fi, fo = _n(xf), _n(xf)
        g[:fi] *= np.linspace(0, 1, min(fi, b - a))
        g[-fo:] *= np.linspace(1, 0, min(fo, b - a))
        out[a:b] += voice * (g * 10 ** (s.get("gain_db", 0) / 20))[:, None]
        c0, c1 = s.get("cutoff", [300, 300])
        ca, cb = _n(s["start"]), min(n, _n(s["end"]))
        cutoff[ca:cb] = np.geomspace(c0, c1, max(1, cb - ca))
    # smooth the cutoff curve (no zipper at section boundaries)
    cutoff = signal.filtfilt(*signal.butter(1, 0.6, fs=SR), cutoff)
    out = np.stack([lowpass_sweep(out[:, c], cutoff, 0.45) for c in range(2)], axis=1)
    out = butter(out, "highpass", 45)
    out /= np.abs(out).max() + 1e-9
    air = np.stack([butter(pink(n, rng), "highpass", 3500) for _ in range(2)], axis=1)
    air *= (1 + 0.3 * np.sin(2 * np.pi * 0.11 * t))[:, None]
    air /= np.abs(air).max() + 1e-9
    out = out + air * 10 ** (air_db / 20)
    fade = np.ones(n)
    fade[: _n(1.0)] = np.linspace(0, 1, _n(1.0)) ** 2
    return norm(out * fade[:, None])


REGISTRY = {
    "whoosh": whoosh, "swish": swish, "riser": riser, "suck": suck, "impact": impact, "shimmer": shimmer,
    "pop": pop, "click": click, "tick": tick, "toggle": toggle, "chime": chime, "swell": swell,
    "ticks": ticks, "rise_pops": rise_pops,
}
