"""SPARC-specific procedural sound effects (all synthesised; no samples).

Electrical / sensor / robotic / mechanical sounds that the shared library (sfx.py) does not cover.
Every function returns float stereo (n, 2) at sfx.SR, peak-normalised to -1 dBFS.
"""
import numpy as np

from sfx import SR, _n, _rng, add_verb, butter, env, norm, pan, pink, stereo


def zap(dur=0.35, seed=None, f0=2400, f1=180) -> np.ndarray:
    """Electrical arc: crackling band-limited noise gated by random micro-bursts, with a falling tone."""
    rng = _rng(seed)
    n = _n(dur)
    t = np.arange(n) / SR
    gate = (rng.uniform(size=n // 64 + 1) > 0.45).repeat(64)[:n].astype(float)
    gate = butter(gate, "lowpass", 900)
    crackle = butter(rng.standard_normal(n), "bandpass", [1500, 9000]) * np.clip(gate, 0, None)
    f = f1 + (f0 - f1) * np.exp(-t / (dur * 0.25))
    buzz = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.25
    y = (crackle / (np.abs(crackle).max() + 1e-9) + butter(buzz, "lowpass", 3000)) * env(n, 0.002, dur * 0.6, 2.0)
    return norm(add_verb(stereo(y, 0.4, rng), 0.18, 0.8))


def beep(f=1760, dur=0.09, n_beeps=1, gap=0.07, pan_pos=0.0) -> np.ndarray:
    """Clean sensor / device beep (sine + soft 2nd harmonic), optionally repeated."""
    one = _n(dur)
    tot = _n(dur + (n_beeps - 1) * (dur + gap)) + 10
    y = np.zeros(tot)
    t = np.arange(one) / SR
    b = (np.sin(2 * np.pi * f * t) + 0.18 * np.sin(4 * np.pi * f * t)) * np.minimum(1, t / 0.003) * np.minimum(1, (one - np.arange(one)) / (0.012 * SR))
    for k in range(n_beeps):
        s = _n(k * (dur + gap))
        y[s:s + one] += b
    return norm(pan(y, pan_pos))


def servo(dur=0.6, f0=170, f1=260, seed=None, pan_pos=0.0) -> np.ndarray:
    """Robot joint motor: geared whine (harmonic-rich, pitch glides with speed) + gear grit + stop clunk."""
    rng = _rng(seed)
    n = _n(dur)
    t = np.arange(n) / SR
    sp = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 0.6
    f = f0 + (f1 - f0) * sp
    ph = 2 * np.pi * np.cumsum(f) / SR
    whine = sum(np.sin(k * ph) / k ** 0.8 for k in range(1, 9))
    whine = butter(whine, "bandpass", [250, 4500])
    grit = butter(rng.standard_normal(n), "bandpass", [2000, 6000]) * (0.5 + 0.5 * np.sin(ph * 6) ** 2)
    y = (whine / (np.abs(whine).max() + 1e-9) + 0.25 * grit / (np.abs(grit).max() + 1e-9)) * sp
    stop = clunk(0.18, seed)
    out = np.zeros((n + len(stop), 2))
    out[:n] += pan(y, pan_pos) * 0.8
    out[n - _n(0.02):n - _n(0.02) + len(stop)] += stop * 0.5
    return norm(out)


def clunk(dur=0.3, seed=None, pitch=120) -> np.ndarray:
    """Mechanical latch / gripper close: damped metal resonances + thud."""
    rng = _rng(seed)
    n = _n(dur)
    t = np.arange(n) / SR
    y = np.sin(2 * np.pi * pitch * t) * np.exp(-t / 0.05)
    for fr, d in ((870, 0.03), (1530, 0.02), (2440, 0.012)):
        y += 0.35 * np.sin(2 * np.pi * fr * t + rng.uniform(0, 6)) * np.exp(-t / d)
    y += 0.5 * butter(rng.standard_normal(n), "bandpass", [400, 5000]) * np.exp(-t / 0.006)
    return norm(add_verb(stereo(y, 0.2, rng), 0.12, 0.5))


def relay(seed=None) -> np.ndarray:
    """Power relay: two quick metal clicks + a short contact buzz."""
    rng = _rng(seed)
    n = _n(0.22)
    t = np.arange(n) / SR
    y = np.zeros(n)
    for s, g in ((0.0, 1.0), (0.012, 0.6)):
        i = _n(s)
        tt = t[: n - i]
        y[i:] += g * butter(rng.standard_normal(n - i), "bandpass", [1200, 8000]) * np.exp(-tt / 0.003)
        y[i:] += g * 0.5 * np.sin(2 * np.pi * 2300 * tt) * np.exp(-tt / 0.01)
    y += 0.15 * np.sign(np.sin(2 * np.pi * 100 * t)) * np.exp(-t / 0.05)
    return norm(stereo(butter(y, "highpass", 80), 0.2, rng))


def hum(dur=1.5, mode="on", f=50.0) -> np.ndarray:
    """Mains / light hum that powers up (pitch + level rise) or powers down."""
    n = _n(dur)
    t = np.arange(n) / SR
    r = t / dur
    if mode == "on":
        lvl = np.minimum(1, r * 2.5) ** 0.5 * np.exp(-np.maximum(0, r - 0.4) * 2.0)
        fr = f * (0.85 + 0.15 * np.minimum(1, r * 3))
    else:
        lvl = (1 - r) ** 1.8
        fr = f * (1 - 0.35 * r)
    ph = 2 * np.pi * np.cumsum(fr) / SR
    y = sum(np.sin(k * ph) / k for k in (1, 2, 3, 4, 6)) * lvl
    y += 0.25 * np.sin(2 * np.pi * 7400 * t) * lvl * 0.1  # faint ballast whine
    return norm(stereo(y, 0.3))


def footstep(seed=None, pan_pos=0.0) -> np.ndarray:
    """Soft indoor shoe step: heel thump + sole scuff."""
    rng = _rng(seed)
    n = _n(0.25)
    t = np.arange(n) / SR
    heel = butter(rng.standard_normal(n), "lowpass", 260) * np.exp(-t / 0.02)
    heel /= np.abs(heel).max() + 1e-9
    i = _n(0.03)
    scuff = np.zeros(n)
    scuff[i:] = butter(rng.standard_normal(n - i), "bandpass", [1200, 5000]) * env(n - i, 0.01, 0.06, 2.0)
    scuff /= np.abs(scuff).max() + 1e-9
    return norm(pan(heel + 0.35 * scuff, pan_pos))


def steps(n=4, interval=0.5, seed=None, p0=-0.3, p1=0.3) -> np.ndarray:
    out = np.zeros((_n(interval * n + 0.3), 2))
    rng = _rng(seed)
    for k in range(n):
        x = footstep(int(rng.integers(1e6)), p0 + (p1 - p0) * k / max(1, n - 1)) * rng.uniform(0.75, 1.0)
        s = _n(k * interval + rng.uniform(-0.015, 0.015) + 0.02)
        out[s:s + len(x)] += x[: len(out) - s]
    return norm(out)


def typing(dur=1.2, rate=11, seed=None, pan_pos=0.0) -> np.ndarray:
    """Laptop keyboard bursts (low-profile keys)."""
    rng = _rng(seed)
    out = np.zeros(_n(dur + 0.1))
    t = 0.0
    while t < dur:
        k = _n(0.03)
        tt = np.arange(k) / SR
        key = butter(rng.standard_normal(k), "bandpass", [1800, 7000]) * np.exp(-tt / 0.004) + 0.4 * np.sin(2 * np.pi * rng.uniform(300, 520) * tt) * np.exp(-tt / 0.006)
        s = _n(t)
        out[s:s + k] += key * rng.uniform(0.5, 1.0)
        t += rng.exponential(1 / rate) + (0.25 if rng.uniform() < 0.08 else 0)
    return norm(pan(out, pan_pos))


def sizzle(dur=1.4, seed=None) -> np.ndarray:
    """Soldering-iron touch: hiss + crackle that swells and fades."""
    rng = _rng(seed)
    n = _n(dur)
    hiss = butter(pink(n, rng), "highpass", 3500)
    crack = (rng.uniform(size=n) > 0.9985).astype(float)
    crack = butter(crack, "bandpass", [2000, 8000]) * 30
    y = (hiss / (np.abs(hiss).max() + 1e-9) + crack) * env(n, 0.08, dur * 0.6, 1.5, peak_at=0.3)
    return norm(stereo(y, 0.5, rng))


def ping(f=1400, dur=1.1, pan_pos=0.0) -> np.ndarray:
    """Sonar / lidar ping: pure tone with a fast attack, gentle downward bend and a long verb tail."""
    n = _n(dur)
    t = np.arange(n) / SR
    fr = f * (1 - 0.02 * (1 - np.exp(-t / 0.2)))
    y = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t / 0.12) * np.minimum(1, t / 0.002)
    return norm(add_verb(pan(y, pan_pos), 0.55, 1.4)[:n])


def data_stream(dur=0.6, seed=None, f_lo=1200, f_hi=3600, rate=40, pan0=-0.6, pan1=0.6) -> np.ndarray:
    """A signal travelling along a wire: fast blips gliding in pitch and across the stereo field."""
    rng = _rng(seed)
    out = np.zeros((_n(dur + 0.05), 2))
    nb = int(dur * rate)
    for k in range(nb):
        r = k / max(1, nb - 1)
        f = f_lo * (f_hi / f_lo) ** r * rng.uniform(0.97, 1.03)
        m = _n(0.018)
        tt = np.arange(m) / SR
        b = np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.006)
        s = _n(dur * r)
        out[s:s + m] += pan(b, pan0 + (pan1 - pan0) * r)[: len(out) - s] * (0.6 + 0.4 * r)
    return norm(out)


REGISTRY = {
    "zap": zap, "beep": beep, "servo": servo, "clunk": clunk, "relay": relay, "hum": hum, "footstep": footstep,
    "steps": steps, "typing": typing, "sizzle": sizzle, "ping": ping, "data_stream": data_stream,
}
