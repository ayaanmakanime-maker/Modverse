"""Original procedural sound effects. Each function returns a mono float array (peak ~1).

None of these copy existing recordings: cartoon conventions (record scratch, slide whistle,
rimshot, sad trombone, crowd cheer...) are re-created from oscillators and filtered noise.
"""
from __future__ import annotations

import numpy as np

from dsp import SR, T, additive, bp, brown, env_adsr, env_exp, fade, formant, hp, lp, norm, phase, pink, rng, saw, square, sweep, tv_filter, white


def _n(sec):
    return len(T(sec))


# ---- impacts -------------------------------------------------------------------------------
def thud(f0=95, dur=0.55, body=1.0):
    t = T(dur)
    tone = np.sin(phase(f0 * 0.42 + f0 * 0.58 * np.exp(-t * 14))) * np.exp(-t * 7)
    nz = lp(white(dur), 900) * np.exp(-t * 26)
    return norm(tone * body + nz * 0.7)


def boom(dur=1.8):
    t = T(dur)
    sub = np.sin(phase(26 + 60 * np.exp(-t * 6))) * np.exp(-t * 2.6)
    rum = lp(brown(dur), 260) * np.exp(-t * 2.2)
    crack = hp(white(dur), 1500) * np.exp(-t * 30)
    return norm(sub * 1.0 + rum * 0.8 + crack * 0.3)


def splat(dur=0.5):
    t = T(dur)
    body = np.sin(phase(70 + 160 * np.exp(-t * 18))) * np.exp(-t * 9)
    wet = bp(white(dur), 250, 1800) * np.exp(-t * 14)
    blips = sum(np.roll(np.sin(phase(sweep(300 + 200 * k, 900 + 300 * k, dur))) * np.exp(-T(dur) * 40), int((0.03 + 0.05 * k) * SR)) for k in range(3))
    return norm(body + wet * 0.8 + blips * 0.25)


def plop(pitch=1.0):
    dur = 0.26
    t = T(dur)
    f = 140 * pitch + 520 * pitch * np.exp(-t * 26)
    body = np.sin(phase(f)) * env_exp(len(t), 16, 0.001)
    bloop = np.sin(phase(380 * pitch * (1 + 2.5 * t / dur))) * np.exp(-t * 30) * 0.5
    wet = bp(white(dur), 400, 2500) * np.exp(-t * 45) * 0.35
    return norm(body + bloop + wet)


def metal_crash(dur=1.4, f0=310):
    t = T(dur)
    r = rng()
    parts = [1, 1.47, 2.09, 2.56, 3.13, 4.21, 5.43]
    ring = sum(np.sin(phase(f0 * p, len(t)) + r.uniform(0, 6.28)) * np.exp(-t * (3 + i * 1.5)) / (1 + i * 0.4) for i, p in enumerate(parts))
    nz = hp(white(dur), 2500) * np.exp(-t * 9)
    return norm(ring * 0.7 + nz * 0.6 + thud(80, dur) * 0.6)


def stamp():
    t = T(0.35)
    slap = bp(white(0.35), 700, 3500) * np.exp(-t * 40)
    return norm(thud(120, 0.35) * 0.9 + slap * 0.8)


def clunk():
    t = T(0.4)
    ring = np.sin(phase(820, len(t))) * np.exp(-t * 25) + np.sin(phase(1340, len(t))) * np.exp(-t * 32) * 0.6
    return norm(thud(110, 0.4) + ring * 0.35)


def click():
    t = T(0.03)
    return norm(bp(white(0.03), 2000, 7000) * np.exp(-t * 300) + np.sin(phase(1800, len(t))) * np.exp(-t * 400) * 0.5)


def tick():
    t = T(0.018)
    return norm(np.sin(phase(2600, len(t))) * np.exp(-t * 500))


# ---- motion --------------------------------------------------------------------------------
def whoosh(dur=0.6, f0=350, f1=2600, up=True):
    n = _n(dur)
    t = np.arange(n) / SR
    k = t / dur
    fc = f0 * (f1 / f0) ** k  # sweeps from f0 to f1 (up or down)
    x = tv_filter(pink(dur), fc, "bandpass", 1.7)
    e = np.sin(np.pi * np.clip(k, 0, 1)) ** 1.6
    return norm(x * e)


def swish(dur=0.28):
    return whoosh(dur, 900, 4200)


def slide_whistle_down(dur=0.55, f0=1900, f1=320):
    t = T(dur)
    f = sweep(f0, f1, dur) * (1 + 0.012 * np.sin(2 * np.pi * 6 * t))
    x = np.sin(phase(f)) + 0.15 * np.sin(2 * phase(f))
    breath = bp(white(dur), 1500, 5000) * 0.05
    return norm((x + breath) * env_adsr(len(t), 0.02, 0.3, 0.85, 0.06))


def boing(f=170, dur=0.7):
    t = T(dur)
    fr = f * (1 + 0.55 * np.exp(-t * 5) * np.sin(2 * np.pi * 13 * t) + 0.4 * t / dur)
    x = np.sin(phase(fr)) + 0.25 * np.sin(2 * phase(fr))
    return norm(x * env_exp(len(t), 4.5, 0.003))


def zip_tape(dur=0.45):
    t = T(dur)
    rate = 30 + 120 * (t / dur)
    clicks = (np.sin(phase(rate)) > 0.96).astype(float)
    x = bp(clicks * 1.0 + white(dur) * 0.15, 1500, 6000)
    return norm(x * np.sin(np.pi * t / dur) ** 0.6)


def footsteps(count=4, interval=0.28, heavy=1.0):
    out = np.zeros(_n(interval * count + 0.2))
    for i in range(count):
        t = T(0.09)
        step = bp(white(0.09), 200, 1400) * np.exp(-t * 55) + np.sin(phase(90, len(t))) * np.exp(-t * 40) * 0.6 * heavy
        s = int(i * interval * SR)
        out[s:s + len(step)] += step * (0.85 + 0.3 * rng().random())
    return norm(out)


def run_away(dur=0.9):
    """Cartoon zip-off: fast footstep flurry plus a whoosh."""
    steps = footsteps(10, 0.07, 0.4)
    w = whoosh(dur, 500, 3000)
    out = np.zeros(max(len(steps), len(w)))
    out[: len(steps)] += steps * 0.6
    out[: len(w)] += w
    return norm(out)


# ---- record scratch & freeze -----------------------------------------------------------------
def record_scratch(dur=0.6):
    t = T(dur)
    v = np.sin(2 * np.pi * 2.6 * t) * (1 - 0.3 * t / dur)  # platter velocity: forward, back, forward
    sp = np.abs(v)
    src_phase = np.cumsum(sp * 950) / SR * 2 * np.pi
    tone = sum(np.sin(k * src_phase) / k for k in range(1, 9))
    nz = bp(white(dur), 900, 5000) * sp
    crackle = (rng().random(len(t)) > 0.9985) * rng().standard_normal(len(t)) * 2
    return norm(lp(tone, 4000) * 0.7 + nz * 0.5 + hp(crackle, 2000) * 0.2) * np.minimum(1, (dur - t) / 0.05)


# ---- liquids -------------------------------------------------------------------------------
def bubbles(dur=1.0, rate=25, lo=300, hi=1300, seed=None):
    r = np.random.default_rng(seed) if seed is not None else rng()
    out = np.zeros(_n(dur + 0.1))
    for _ in range(int(dur * rate)):
        f0 = r.uniform(lo, hi)
        d = r.uniform(0.025, 0.07)
        t = T(d)
        b = np.sin(phase(f0 * (1 + 2.8 * t / d))) * np.exp(-t * (40 + r.uniform(0, 40)))
        s = int(r.uniform(0, dur) * SR)
        out[s:s + len(b)] += b * r.uniform(0.3, 1.0)
    return norm(out)


def pour(dur=1.4, rise=True):
    n = _n(dur)
    t = np.arange(n) / SR
    fc = 500 + (900 if rise else 0) * t / dur
    stream = tv_filter(pink(dur), fc, "bandpass", 2.2) * (0.8 + 0.2 * np.sin(2 * np.pi * 9 * t))
    b = bubbles(dur, 18, 400, 1400)[:n]
    e = np.minimum(1, t / 0.08) * np.minimum(1, (dur - t) / 0.2)
    return norm((stream + b * 0.5) * e)


def gush(dur=2.0):
    n = _n(dur)
    t = np.arange(n) / SR
    roar = bp(pink(dur), 150, 2500) * (0.85 + 0.15 * np.sin(2 * np.pi * 3 * t))
    b = bubbles(dur, 30, 200, 900)[:n]
    e = np.minimum(1, t / 0.25) * np.minimum(1, (dur - t) / 0.4)
    return norm((roar + b * 0.4) * e)


def flush(dur=3.2):
    n = _n(dur)
    t = np.arange(n) / SR
    k = t / dur
    fc = 350 + 1400 * np.sin(np.pi * np.clip(k * 1.2, 0, 1))
    rush = tv_filter(pink(dur), fc, "bandpass", 2.0)
    swirl = 0.7 + 0.3 * np.sin(2 * np.pi * np.cumsum(2 + 9 * k) / SR)
    e = np.minimum(1, t / 0.12) * np.exp(-np.maximum(0, t - dur * 0.55) * 2.2)
    g = bubbles(dur * 0.4, 30, 150, 600)
    out = rush * swirl * e
    s = int(dur * 0.55 * SR)
    out[s:s + len(g)] += g[: n - s] * 0.6
    out[: _n(0.03)] += click()[: _n(0.03)] * 2
    return norm(out)


def drip():
    t = T(0.12)
    return norm(np.sin(phase(sweep(900, 2400, 0.12))) * np.exp(-t * 38))


def gulp():
    t = T(0.3)
    return norm(np.sin(phase(sweep(180, 420, 0.3))) * np.sin(np.pi * t / 0.3) + lp(white(0.3), 600) * 0.2 * np.exp(-t * 10))


def splash(dur=0.9):
    t = T(dur)
    return norm(bp(white(dur), 300, 6000) * np.exp(-t * 7) + bubbles(dur, 30)[: len(t)] * 0.4)


# ---- bells, beeps, UI -----------------------------------------------------------------------
def ding(f=1320, dur=1.3):
    t = T(dur)
    parts = [(1, 1.0, 2.5), (2.0, 0.45, 3.5), (2.76, 0.35, 5), (5.4, 0.18, 8), (8.93, 0.08, 12)]
    return norm(sum(a * np.sin(phase(f * p, len(t))) * np.exp(-t * d) for p, a, d in parts) * env_exp(len(t), 0, 0.002))


def chime2(f1=880, f2=1320):
    a, b = ding(f1, 0.9), ding(f2, 1.1)
    out = np.zeros(len(b) + _n(0.14))
    out[: len(a)] += a
    out[_n(0.14): _n(0.14) + len(b)] += b
    return norm(out)


def beep(f=1250, dur=0.07):
    t = T(dur)
    return norm(square(f, dur, 7) * np.minimum(1, (dur - t) / 0.01) * np.minimum(1, t / 0.003))


def calc_beeps(n=6):
    out = np.zeros(_n(0.09 * n + 0.1))
    for i in range(n):
        b = beep(1100 + 150 * ((i * 3) % 5), 0.055)
        s = _n(i * 0.09)
        out[s:s + len(b)] += b
    return norm(out)


def pop(f=760):
    t = T(0.07)
    return norm(np.sin(phase(f * 1.6 * np.exp(-t * 30) + f * 0.6)) * np.exp(-t * 45))


def sparkle(dur=0.9, n=14, lo=2200, hi=6500):
    r = rng()
    out = np.zeros(_n(dur + 0.4))
    for i in range(n):
        f = lo * (hi / lo) ** (i / max(1, n - 1)) * r.uniform(0.95, 1.05)
        p = ding(f, 0.35) * 0.6
        s = int((i / n) * dur * SR)
        out[s:s + len(p)] += p[: len(out) - s]
    return norm(out)


def glint():
    a, b = ding(2640, 0.6), ding(3960, 0.5)
    a[: len(b)] += b * 0.5
    return norm(a)


def cash_register():
    ka = bp(white(0.05), 2000, 6000) * np.exp(-T(0.05) * 70)
    bell = ding(2100, 1.0) + ding(2650, 1.0) * 0.8
    out = np.zeros(_n(1.15))
    out[: len(ka)] += ka
    out[_n(0.06): _n(0.06) + len(bell)] += bell[: len(out) - _n(0.06)]
    return norm(out)


def shop_bell():
    a, b = ding(2600, 0.8), ding(3150, 0.8)
    out = np.zeros(_n(1.0))
    out[: len(a)] += a
    out[_n(0.09): _n(0.09) + len(b)] += b[: len(out) - _n(0.09)]
    return norm(out)


def glass_clinks(dur=1.6, rate=14):
    r = rng()
    out = np.zeros(_n(dur + 0.3))
    for _ in range(int(dur * rate)):
        f = r.uniform(2300, 4200)
        t = T(0.18)
        c = sum(np.sin(phase(f * p, len(t))) * np.exp(-t * (30 + 12 * i)) for i, p in enumerate([1, 1.62, 2.41]))
        s = int(r.uniform(0, dur) * SR)
        out[s:s + len(c)] += c * r.uniform(0.3, 1.0)
    return norm(out)


def squeak():
    t = T(0.2)
    f = 1900 + 700 * np.sin(np.pi * t / 0.2) + 60 * np.sin(2 * np.pi * 30 * t)
    return norm((np.sin(phase(f)) + 0.3 * np.sin(2 * phase(f))) * np.sin(np.pi * t / 0.2))


def whistle_blast(dur=0.5):
    t = T(dur)
    roll = 1 + 0.035 * np.sin(2 * np.pi * 38 * t)
    tone = np.sin(phase(2900 * roll)) * (0.75 + 0.25 * np.sin(2 * np.pi * 38 * t))
    breath = bp(white(dur), 2000, 6000) * 0.12
    return norm((tone + breath) * env_adsr(len(t), 0.01, 0.1, 0.9, 0.04))


def lifeguard_whistle():
    a, b = whistle_blast(0.32), whistle_blast(0.6)
    out = np.zeros(_n(1.05))
    out[: len(a)] += a
    out[_n(0.42): _n(0.42) + len(b)] += b
    return norm(out)


def buzzer(dur=0.6):
    t = T(dur)
    return norm(lp(square(150, dur, 25), 2500) * np.minimum(1, (dur - t) / 0.02))


def alarm(dur=2.0):
    t = T(dur)
    f = np.where((t * 2.4) % 1 < 0.5, 720, 960)
    return norm(lp(square(f, dur, 9), 3500) * 0.9)


def button_press():
    out = np.zeros(_n(0.4))
    c = click()
    k = clunk()
    out[: len(c)] += c
    out[_n(0.04): _n(0.04) + len(k)] += k[: len(out) - _n(0.04)]
    return norm(out)


# ---- party, crowd, gags ----------------------------------------------------------------------
def popper():
    t = T(1.0)
    crack = hp(white(1.0), 800) * np.exp(-t * 60)
    r = rng()
    crackle = np.zeros(len(t))
    for _ in range(70):
        s = int(r.uniform(0.04, 0.9) * SR)
        crackle[s:s + 60] += r.standard_normal(60) * np.exp(-np.arange(60) / 12)
    return norm(crack + hp(crackle, 3000) * 0.4 + thud(140, 1.0) * 0.4)


def cheer(dur=2.6, size=1.0):
    n = _n(dur)
    t = np.arange(n) / SR
    base = formant(pink(dur), "a") * 0.6 + formant(pink(dur), "o") * 0.4
    r = rng()
    am = sum(0.5 + 0.5 * np.sin(2 * np.pi * r.uniform(0.6, 3.0) * t + r.uniform(0, 6.28)) for _ in range(8)) / 8
    out = base * am
    for _ in range(int(6 * size)):  # a few "woo!" glides
        d = r.uniform(0.4, 0.8)
        tt = T(d)
        f = r.uniform(500, 800) * (1 + 0.6 * np.sin(np.pi * tt / d)) * (1 + 0.02 * np.sin(2 * np.pi * 6 * tt))
        w = formant(saw(f, d, 10), "u") * np.sin(np.pi * tt / d)
        s = int(r.uniform(0.1, dur * 0.6) * SR)
        out[s:s + len(w)] += norm(w)[: n - s] * 0.25
    e = np.minimum(1, t / 0.25) * np.minimum(1, (dur - t) / 0.9)
    return norm(out * e)


def rimshot():
    out = np.zeros(_n(2.2))
    for at, f0, f1 in [(0.0, 230, 150), (0.17, 165, 105)]:
        t = T(0.3)
        tom = np.sin(phase(f1 + (f0 - f1) * np.exp(-t * 18))) * np.exp(-t * 11) + bp(white(0.3), 150, 1500) * np.exp(-t * 40) * 0.3
        s = _n(at)
        out[s:s + len(tom)] += tom
    t = T(1.6)
    cym = hp(white(1.6), 5000) * np.exp(-t * 2.6) + sum(np.sin(phase(f, len(t))) * np.exp(-t * 3) * 0.08 for f in (3410, 4790, 5930))
    s = _n(0.40)
    out[s:s + len(cym)] += cym * 0.8
    k = thud(70, 0.4)
    out[s:s + len(k)] += k * 0.6
    return norm(out)


def sad_trombone():
    notes = [(233.08, 0.42), (220.0, 0.42), (207.65, 0.42), (196.0, 1.35)]
    out = np.zeros(_n(sum(d for _, d in notes) + 0.3))
    s = 0
    for i, (f, d) in enumerate(notes):
        t = T(d)
        vib = 1 + (0.025 * np.sin(2 * np.pi * 5.2 * t) * np.clip((t - 0.3) / 0.4, 0, 1) if i == 3 else 0)
        x = saw(f * vib, d, 30)
        wah = 380 + 1500 * np.sin(np.pi * np.clip(t / min(d, 0.5), 0, 1)) ** 1.5 if i < 3 else 380 + 1300 * np.exp(-t * 1.2) * (0.6 + 0.4 * np.sin(2 * np.pi * 2.5 * t))
        y = tv_filter(x, np.asarray(wah), "lowpass")
        y *= env_adsr(len(t), 0.03, 0.2, 0.9, 0.08)
        out[s:s + len(y)] += y
        s += len(t)
    return norm(out)


def horror_sting(dur=2.0):
    t = T(dur)
    cluster = sum(saw(f * (1 + 0.003 * np.sin(2 * np.pi * (5 + i) * t)), dur, 20) for i, f in enumerate([233.1, 246.9, 277.2, 311.1, 329.6]))
    low = saw(58.27, dur, 30)
    screech = np.sin(phase(sweep(1400, 2300, dur))) * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * t))
    e = env_exp(len(t), 1.6, 0.005)
    return norm((lp(cluster, 3500) * 0.6 + lp(low, 900) * 0.6 + screech * 0.25) * e)


def heartbeat():
    out = np.zeros(_n(0.7))
    for at, g in [(0.0, 1.0), (0.24, 0.7)]:
        t = T(0.18)
        b = np.sin(phase(48 + 30 * np.exp(-t * 30))) * np.exp(-t * 22) * g
        s = _n(at)
        out[s:s + len(b)] += b
    return norm(out)


def poof():
    t = T(0.45)
    return norm(lp(white(0.45), 1400) * env_exp(len(t), 9, 0.01) + np.sin(phase(sweep(400, 120, 0.45))) * np.exp(-t * 14) * 0.3)


def creak(dur=0.9):
    t = T(dur)
    rate = 26 + 22 * np.sin(np.pi * t / dur)
    pulses = (np.sin(phase(rate)) > 0.92).astype(float)
    return norm(bp(pulses, 500, 1600) * np.sin(np.pi * t / dur))


def nom(n=4):
    out = np.zeros(_n(0.16 * n + 0.2))
    for i in range(n):
        t = T(0.1)
        c = bp(white(0.1), 300, 1600) * np.exp(-t * 45) + np.sin(phase(130, len(t))) * np.exp(-t * 35) * 0.5
        s = _n(i * 0.16)
        out[s:s + len(c)] += c
    return norm(out)


def door_slide(dur=0.7):
    t = T(dur)
    motor = lp(saw(120 + 30 * t / dur, dur, 12), 900) * 0.4 + bp(white(dur), 300, 1200) * 0.3
    e = np.minimum(1, t / 0.05) * np.minimum(1, (dur - t) / 0.08)
    out = np.concatenate([motor * e, np.zeros(_n(0.3))])
    k = clunk()
    s = _n(dur - 0.05)
    out[s:s + len(k)] += k[: len(out) - s] * 0.8
    return norm(out)


def power_up(dur=1.0):
    t = T(dur)
    sw = lp(saw(sweep(90, 880, dur), dur, 18), 4000) * np.minimum(1, t / 0.05)
    crack = hp((rng().random(len(t)) > 0.996) * rng().standard_normal(len(t)), 2500) * 0.6
    out = np.concatenate([sw * 0.7 + crack, np.zeros(_n(0.5))])
    k = clunk()
    s = _n(dur)
    out[s:s + len(k)] += k[: len(out) - s]
    return norm(out)


def electric_hum(dur=1.2, f=120):
    t = T(dur)
    x = lp(saw(f, dur, 20), 2200) * (0.9 + 0.1 * np.sin(2 * np.pi * 4 * t))
    return norm(x * np.minimum(1, t / 0.05) * np.minimum(1, (dur - t) / 0.2))


def zap():
    t = T(0.35)
    return norm(hp(white(0.35), 1500) * np.exp(-t * 14) * (np.sin(2 * np.pi * 60 * t) > 0) + np.sin(phase(sweep(2400, 300, 0.35))) * np.exp(-t * 10) * 0.4)


def gas_hiss(dur=1.0):
    t = T(dur)
    return norm(bp(white(dur), 3000, 9000) * np.minimum(1, t / 0.06) * np.minimum(1, (dur - t) / 0.3))


def flame_whoosh(dur=0.9):
    t = T(dur)
    return norm(lp(brown(dur), 900) * np.sin(np.pi * t / dur) + bp(white(dur), 400, 2500) * 0.3 * np.sin(np.pi * t / dur))


def rumble(dur=1.5):
    t = T(dur)
    return norm(lp(brown(dur), 140) * np.sin(np.pi * t / dur) ** 0.7)


def firework_launch(dur=0.6):
    t = T(dur)
    return norm(np.sin(phase(sweep(700, 2600, dur))) * (0.6 + 0.4 * t / dur) * 0.7 + bp(white(dur), 2000, 7000) * 0.3)


def firework_burst(dur=2.2):
    t = T(dur)
    bang = lp(white(dur), 1200) * np.exp(-t * 9) + np.sin(phase(45 + 40 * np.exp(-t * 10))) * np.exp(-t * 4)
    r = rng()
    crack = np.zeros(len(t))
    for _ in range(140):
        s = int(r.uniform(0.15, dur - 0.05) * SR)
        crack[s:s + 40] += r.standard_normal(40) * np.exp(-np.arange(40) / 8) * np.exp(-s / SR * 1.0)
    return norm(bang + hp(crack, 2500) * 0.5)


def engine(dur=2.0, f=42, rough=1.0):
    t = T(dur)
    fr = f * (1 + 0.01 * np.sin(2 * np.pi * 0.7 * t))
    x = lp(saw(fr, dur, 40), 700) * (0.8 + 0.2 * np.sin(phase(fr * 0.5)))
    x += lp(brown(dur), 200) * 0.4 * rough
    return norm(x)


def truck_horn(dur=0.8):
    t = T(dur)
    x = lp(saw(185, dur, 20) + saw(233, dur, 20), 2500)
    return norm(x * env_adsr(len(t), 0.02, 0.1, 0.9, 0.08))


def fanfare():
    """Short brass flourish (original): G4 C5 E5 | G5 held."""
    seq = [(392.0, 0.12), (523.25, 0.12), (659.25, 0.12), (783.99, 0.8)]
    out = np.zeros(_n(sum(d for _, d in seq) + 0.4))
    s = 0
    for f, d in seq:
        t = T(d + 0.1)
        bright = 600 + 3400 * env_exp(len(t), 5, 0.02)
        x = tv_filter(saw(f, d + 0.1, 24) + saw(f * 1.004, d + 0.1, 24), bright, "lowpass")
        x *= env_adsr(len(t), 0.02, 0.15, 0.8, 0.08)
        out[s:s + len(x)] += x
        s += _n(d)
    return norm(out)


def choir_hit(dur=2.4, chord=(261.63, 329.63, 392.0, 523.25)):
    t = T(dur)
    x = np.zeros(len(t))
    for f in chord:
        for det in (-0.006, 0.0, 0.006):
            x += saw(f * (1 + det) * (1 + 0.004 * np.sin(2 * np.pi * 5.1 * t)), dur, 16)
    y = formant(x, "a")
    return norm(y * env_adsr(len(t), 0.18, 0.6, 0.8, 0.7))


def cymbal(dur=2.4):
    t = T(dur)
    return norm(hp(white(dur), 4000) * np.exp(-t * 1.9) + sum(np.sin(phase(f, len(t))) * np.exp(-t * 2.4) * 0.06 for f in (3150, 4420, 5780, 7300)))


def orchestra_hit(dur=1.8, root=130.81):
    t = T(dur)
    ch = sum(saw(root * m, dur, 24) for m in (1, 1.5, 2, 2.52, 3))
    timp = np.sin(phase(65 + 25 * np.exp(-t * 8))) * np.exp(-t * 2.5)
    y = lp(ch, 3000) * env_exp(len(t), 2.6, 0.006) + timp * 0.8
    out = norm(y)
    c = cymbal(dur)
    return norm(out + c[: len(out)] * 0.45)


def tape_stop(x: np.ndarray, dur: float) -> np.ndarray:
    """Slow a buffer to a halt over `dur` (vinyl/tape stop)."""
    n = _n(dur)
    rate = np.linspace(1, 0, n) ** 1.3
    idx = np.cumsum(rate)
    idx = idx[idx < len(x) - 1]
    return fade(np.interp(idx, np.arange(len(x)), x), 0.001, 0.05)
