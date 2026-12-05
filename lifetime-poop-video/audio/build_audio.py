#!/usr/bin/env python3
"""Build the procedural SFX, ambience and music stems from src/data/timeline.json.

Every effect is placed on a named story beat (or a time derived from one exactly as the scene
component derives it), so sound and picture share one source of truth. Output (48 kHz stereo
float WAV):  public/audio/stems/{sfx,ambience,music}.wav

    .venv/bin/python audio/build_audio.py
"""
from __future__ import annotations

import json
import math
import os
import sys
import time

import numpy as np
from scipy.io import wavfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sfx as X  # noqa: E402
from dsp import SR, T, bp, brown, convolve_stereo, doppler, fade, hp, lp, pan, phase, pink, reverb_ir, saw, white  # noqa: E402
from music import Section, bars, chord, inst, n  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TL = json.load(open(os.path.join(ROOT, "src/data/timeline.json")))
OUT = os.path.join(ROOT, "public/audio/stems")
DUR = TL["duration"]
NS = int((DUR + 2.0) * SR)
SC = {s["id"]: s for s in TL["scenes"]}
R = np.random.default_rng(42)


# ---- timeline helpers (mirror src/lib/timeline.ts) -------------------------------------------
def start(sid):
    return SC[sid]["start"]


def dur(sid):
    return SC[sid]["duration"]


def beat(sid, name):
    return SC[sid]["beats"][name]


def line(sid, lid):
    return next(l for l in SC[sid]["lines"] if l["id"] == lid)


def word(sid, lid, w):
    q = w.lower()
    L = line(sid, lid)
    for x in L["words"]:
        if any(tok.rstrip(".,!?;:") == q for tok in x["text"].lower().split(" ")):
            return x["start"]
    for x in L["words"]:
        if x["text"].lower().startswith(q):
            return x["start"]
    raise KeyError(f"{sid}.{lid}:{w}")


# ---- SFX bus with per-room reverb sends -----------------------------------------------------
ROOMS = {"outdoor": (0.6, 0.10, 7000), "factory": (1.5, 0.22, 5000), "lab": (0.8, 0.16, 6000), "warehouse": (2.2, 0.26, 5000), "soft": (2.6, 0.30, 4500)}
sfx_dry = np.zeros((2, NS))
sends = {k: np.zeros((2, NS)) for k in ROOMS}
log: list[tuple[float, str]] = []


def fx(sid, t_rel, sig, gain=0.5, p=0.0, name="", room=None):
    """Place a mono or stereo effect at scene-relative time t_rel."""
    t_abs = start(sid) + t_rel
    if t_abs < 0 or t_abs >= DUR:
        return
    st = sig if sig.ndim == 2 else pan(sig, p)
    st = st * gain
    s = int(t_abs * SR)
    e = min(NS, s + st.shape[1])
    sfx_dry[:, s:e] += st[:, : e - s]
    rm = room or SC[sid]["room"]
    sends[rm][:, s:e] += st[:, : e - s]
    log.append((t_abs, f"{sid}:{name or getattr(sig, 'name', '')}"))


def stream(sid, t0, t1, rate0, rate1, maker, gain, spread=0.5, name="stream"):
    """Deterministic sequence of small sounds whose rate ramps from rate0 to rate1."""
    t = t0
    i = 0
    while t < t1:
        k = (t - t0) / max(1e-6, t1 - t0)
        fx(sid, t, maker(i), gain * (0.6 + 0.4 * R.random()), (R.random() * 2 - 1) * spread, name)
        t += 1.0 / (rate0 + (rate1 - rate0) * k) * (0.7 + 0.6 * R.random())
        i += 1


def transition_whooshes():
    for s in TL["scenes"][1:]:
        fx(s["id"], -0.18, X.whoosh(0.5, 600, 3200), 0.22, 0.0, "transition")


def sfx_hook():
    S = "hook"
    fz, fall, land, turn, zoom, title = (beat(S, k) for k in ("freeze", "fall", "land", "turn", "zoom", "title"))
    fx(S, 0.08, X.pop(700), 0.3, 0, "title-question pop")
    fx(S, beat(S, "carGlint") - 0.1, X.glint(), 0.35, 0.45, "car glint")
    step = 1 / (2 * 0.72)
    k = 0
    while 0.25 + k * step < fz:
        fx(S, 0.25 + k * step, X.footsteps(1, 0.1, 0.6), 0.22, -0.05 if k % 2 else 0.05, "footstep")
        k += 1
    fx(S, fz, X.record_scratch(0.6), 0.85, 0, "record scratch (freeze)")
    fx(S, fall, X.slide_whistle_down(land - fall, 2000, 300), 0.45, -0.15, "falling whistle")
    fx(S, land, X.splat(0.6), 0.95, -0.1, "poop lands")
    fx(S, land, X.boom(1.6), 0.75, 0, "impact boom")
    fx(S, land + 0.02, X.poof(), 0.35, -0.1, "dust")
    fx(S, turn, X.swish(0.35), 0.4, 0, "head turn")
    fx(S, zoom + 0.6, X.whoosh(1.3, 300, 2400), 0.45, 0, "dramatic zoom")
    for i, d in enumerate((0, 0.12, 0.24)):
        fx(S, title + d, X.thud(110 - 15 * i, 0.5), 0.55, 0, "title crash")


def sfx_factory():
    S = "factory"
    fx(S, beat(S, "enter"), X.whoosh(0.85, 300, 2600), 0.55, 0, "belly zoom")
    fx(S, beat(S, "inside") - 0.05, X.splat(0.4), 0.35, 0, "squelch inside")
    fx(S, beat(S, "vacation") - 0.3, X.pop(820), 0.28, 0.3, "note pop")
    run = beat(S, "workerRun")
    fx(S, run - 0.6, X.footsteps(9, 0.13, 0.5), 0.32, -0.4, "worker running")
    burger = beat(S, "burger")
    fx(S, burger - 0.62, X.slide_whistle_down(0.6, 1700, 400), 0.4, -0.2, "burger falls")
    fx(S, burger, X.plop(0.8), 0.55, -0.2, "burger lands")
    al = beat(S, "alarm")
    fx(S, al, X.alarm(dur(S) - al + 0.3), 0.4, 0, "alarm")
    fx(S, al + 0.05, X.thud(120, 0.4), 0.35, 0, "MAX CAPACITY slam")


def sfx_lab():
    S = "lab"
    fx(S, 0.0, X.footsteps(4, 0.3, 0.6), 0.22, 0.2, "prof walks in")
    fx(S, beat(S, "drop"), X.slide_whistle_down(0.4, 1500, 500), 0.32, -0.2, "drop")
    fx(S, beat(S, "plop"), X.plop(1.0), 0.8, -0.2, "plop on scale")
    fx(S, beat(S, "scale"), X.beep(1500, 0.06), 0.3, -0.2, "scale beep")
    fx(S, beat(S, "scale") + 0.62, X.ding(1760, 0.8), 0.3, -0.2, "128 g readout")
    fx(S, beat(S, "pour"), X.pour(beat(S, "full") - beat(S, "pour") + 0.1), 0.55, 0.2, "pour into jug")
    fx(S, beat(S, "full"), X.ding(1568, 0.9), 0.3, 0.2, "jug full")
    fx(S, beat(S, "shrug"), X.swish(0.3), 0.2, 0, "shrug")
    fx(S, beat(S, "calc"), X.whoosh(0.45, 600, 3500), 0.4, -0.1, "calculator flies in")
    fx(S, beat(S, "calcLand"), X.clunk(), 0.55, -0.1, "calculator lands")
    fx(S, beat(S, "calcLand") + 0.1, X.calc_beeps(6), 0.3, -0.1, "calculator beeps")
    sy = beat(S, "symbols")
    fx(S, sy, X.sparkle(1.0, 12), 0.35, 0, "math symbols")
    for i in range(8):
        fx(S, sy + i * 0.07, X.pop(600 + 90 * i), 0.18, (i % 3 - 1) * 0.5, "symbol pop")
    fx(S, beat(S, "goggles"), X.boing(260, 0.5), 0.42, 0, "goggles snap")


def sfx_lifetime():
    S = "lifetime"
    tot, award = beat(S, "total"), beat(S, "award")
    for k in ("eq1", "eq3", "eq4"):
        fx(S, beat(S, k), X.pop(700), 0.28, 0, "equation row")
    fx(S, beat(S, "eq3") + 1.0, X.pop(760), 0.28, 0, "equation row")
    t = 0.4
    while t < tot:  # counter ticks
        fx(S, t, X.tick(), 0.1, 0.0, "counter tick")
        t += 1 / 14
    for a in (0.95, 1.94, 2.9, 4.1):
        fx(S, a, X.poof(), 0.42, 0, "aging puff")
    for k in (beat(S, "zoom1"), beat(S, "zoom2"), beat(S, "zoom3"), tot - 1.2):
        fx(S, k, X.whoosh(0.7, 250, 1800), 0.3, 0, "camera pull-back")
    fx(S, beat(S, "zoom2"), X.rumble(1.1), 0.45, 0, "walls pushed")
    fx(S, beat(S, "zoom3") + 0.6, X.rumble(1.0), 0.45, 0, "walls pushed")
    stream(S, 0.35, tot, 2.0, 8.0, lambda i: X.plop(0.7 + 0.1 * (i % 4)), 0.17, 0.35, "falling poops")
    fx(S, tot, X.ding(1568, 1.2), 0.45, 0, "total reached")
    fx(S, tot, X.popper(), 0.65, 0, "confetti")
    fx(S, tot + 0.05, X.cheer(2.6), 0.42, 0, "cheer")
    fx(S, award, X.popper(), 0.45, 0.1, "award confetti")
    fx(S, award, X.swish(0.3), 0.3, 0, "card in")
    fx(S, award + 0.1, X.cheer(2.0, 0.6), 0.28, 0, "cheer")
    fx(S, beat(S, "linkedin"), X.chime2(1046.5, 1568), 0.33, 0.2, "profile notification")


def sfx_suvs():
    S = "suvs"
    for k in ("car1", "car2"):
        c = beat(S, k)
        fx(S, c, X.slide_whistle_down(0.55, 1500, 350), 0.32, -0.4, f"{k} falls")
        fx(S, c + 0.55, X.metal_crash(1.2, 260), 0.6, -0.4, f"{k} lands")
        fx(S, c + 0.55, X.thud(70, 0.6), 0.6, -0.4, f"{k} thud")
    stream(S, beat(S, "pile") + 0.6, beat(S, "balance") - 0.2, 6, 12, lambda i: X.plop(0.8 + 0.08 * (i % 5)), 0.2, 0.2, "pile plops")
    fx(S, beat(S, "balance"), X.creak(0.9), 0.38, 0, "beam creak")
    fx(S, beat(S, "balance") + 0.05, X.ding(1318, 1.0), 0.38, 0, "balanced")
    fx(S, beat(S, "salesIn"), X.footsteps(5, 0.28, 0.6), 0.28, 0.5, "salesman walks in")
    fx(S, beat(S, "walkAway"), X.footsteps(4, 0.28, 0.6), 0.24, 0.6, "salesman leaves")
    fx(S, beat(S, "rimshot"), X.rimshot(), 0.8, 0, "rimshot")


def sfx_burgers():
    S = "burgers"
    for row in range(15):
        fx(S, 0.1 + row * 0.09 + 0.25 + 0.03, X.thud(130 - row * 2, 0.3), 0.22, (row % 3 - 1) * 0.2, "sack lands")
    fx(S, 1.3, X.pop(700), 0.22, 0, "pin pop")
    fx(S, beat(S, "lift"), X.creak(0.85), 0.32, 0.3, "strain")
    fall = beat(S, "fall")
    fx(S, fall + 0.3, X.thud(70, 0.6), 0.8, 0.2, "Bob topples")
    fx(S, fall + 0.32, X.poof(), 0.35, 0.2, "dust")
    stream(S, fall + 0.25, beat(S, "restaurant") - 0.2, 6, 10, lambda i: X.plop(0.55 + 0.05 * (i % 4)), 0.15, 0.6, "burger rain")
    fx(S, fall + 0.5, X.pop(700), 0.25, 0, "equation")
    fx(S, beat(S, "zoomOut"), X.whoosh(0.9, 300, 2000), 0.38, 0, "zoom out")
    fx(S, beat(S, "zoomOut"), X.pop(760), 0.25, 0, "equation")
    fx(S, beat(S, "restaurant"), X.shop_bell(), 0.42, 0, "shop bell")
    cu = beat(S, "customers")
    fx(S, cu - 1.2, X.footsteps(6, 0.25, 0.5), 0.2, -0.5, "customers arrive")
    fx(S, cu + 0.3, X.boing(120, 0.45), 0.28, -0.3, "customers notice")
    run = beat(S, "run")
    src = X.run_away(1.1)
    fx(S, run, doppler(src, lambda t: (-1.5 - t * 26, 4.0 + 0 * t), gain=4.0), 0.75, 0, "customers flee (Doppler)")
    bk = beat(S, "bankrupt")
    fx(S, bk, X.stamp(), 0.8, 0, "BANKRUPT stamp")
    fx(S, bk + 0.12, X.sad_trombone(), 0.5, 0, "sad trombone")


def sfx_liquid():
    S = "liquid"
    w, dive, fac, btn, fill, rise, rev, shake, sign = (beat(S, k) for k in ("wait", "dive", "facility", "button", "fill", "rise", "reveal", "shake", "sign"))
    fx(S, w, X.record_scratch(0.55), 0.8, 0, "record scratch (wait)", room="factory")
    fx(S, w + 0.8, X.alarm(1.0), 0.15, 0.4, "door beacons")
    fx(S, dive - 0.35, X.door_slide(0.5), 0.45, 0.3, "door slides open")
    fx(S, dive - 0.1, X.whoosh(0.8, 300, 3000), 0.55, 0, "dive through")
    fx(S, fac - 0.35, X.sparkle(1.0, 12), 0.33, 0, "golden shimmer")
    fx(S, btn, X.button_press(), 0.65, 0, "big red button")
    fx(S, btn + 0.02, X.thud(60, 0.7), 0.45, 0, "button impact")
    fx(S, fill, X.gush(rev - fill + 0.3), 0.3, 0, "tanks fill")
    fx(S, fill, X.bubbles(rev - fill, 22, 300, 1100), 0.25, 0, "bubbles")
    fx(S, fill, X.electric_hum(rev - fill, 90), 0.12, 0, "pumps")
    t = fill
    while t < rev + 1.8:
        fx(S, t, X.tick(), 0.08, 0, "litre counter")
        t += 1 / 12
    fx(S, rise, X.whoosh(1.0, 300, 1500), 0.22, 0, "rise")
    fx(S, rev, X.rumble(1.2), 0.55, 0, "back wall drops")
    fx(S, rev + 0.78, X.clunk(), 0.4, 0, "wall stops")
    fx(S, rev + 0.3, X.gush(2.0), 0.32, 0, "reservoir fills")
    fx(S, 12.95, X.swish(0.3), 0.3, 0, "cut outside", room="outdoor")
    fx(S, shake - 0.3, X.slide_whistle_down(0.3, 1600, 500), 0.35, -0.2, "tower drops", room="outdoor")
    fx(S, shake, X.boom(1.6), 0.85, -0.15, "tower lands", room="outdoor")
    fx(S, shake, X.metal_crash(1.2, 200), 0.45, -0.15, "tower clang", room="outdoor")
    fx(S, sign, X.clunk(), 0.42, -0.1, "sign swings in", room="outdoor")
    fx(S, sign + 0.05, X.ding(1318, 1.0), 0.32, -0.1, "promotion ding", room="outdoor")
    fx(S, sign, X.poof(), 0.38, 0.25, "hardhat poof", room="outdoor")
    fx(S, sign + 0.3, X.pour(2.0, rise=False), 0.18, 0, "pipes to town", room="outdoor")


def sfx_tankers():
    S = "tankers"
    t1, t5 = beat(S, "truck1"), beat(S, "truck5")
    fx(S, 0.15, X.engine(1.5, 40), 0.25, -0.2, "truck engines")
    for i in range(4):
        fx(S, t1 + i * 0.17 + 0.32, X.thud(70, 0.5), 0.5, -0.3 + i * 0.1, "tanker lands")
        fx(S, t1 + i * 0.17 + 0.32, X.metal_crash(0.6, 240 + 20 * i), 0.18, -0.3 + i * 0.1, "tanker clang")
    fx(S, t5 + 0.32, X.thud(100, 0.4), 0.4, 0.2, "small tanker lands")
    fx(S, t5 + 0.38, X.truck_horn(0.6), 0.32, 0.2, "horn")
    fx(S, t1 + 0.5, X.pop(700), 0.25, 0, "text pop")
    fx(S, t5 + 0.2, X.pop(760), 0.25, 0, "text pop")
    tubs = beat(S, "tubs")
    for i in range(26):
        fx(S, tubs + i * 0.04, X.pop(820 + (i % 6) * 60), 0.13, (i % 5 - 2) * 0.25, "bathtubs pop in")
    fx(S, tubs + 0.3, X.squeak(), 0.35, 0, "duck squeak")
    bt = beat(S, "bottles")
    fx(S, bt, X.glass_clinks(1.6, 22), 0.42, 0, "bottles")
    fx(S, beat(S, "street"), X.swish(0.3), 0.25, 0, "cut to street")
    sale = beat(S, "sale")
    fx(S, sale, X.boing(150, 0.5), 0.42, -0.3, "FOR SALE sign")
    fx(S, sale, X.poof(), 0.35, -0.3, "dust")
    fx(S, sale + 0.2, X.footsteps(4, 0.3, 0.5), 0.22, -0.5, "neighbour leaves")


def sfx_pool():
    S = "pool"
    for k in ("len", "wid", "dep"):
        fx(S, beat(S, k), X.zip_tape(0.45), 0.42, 0.2, f"measure {k}")
    fx(S, beat(S, "dep") + 0.3, X.pop(700), 0.25, 0, "equation")
    fl = beat(S, "fill")
    fx(S, fl, X.gush(1.6), 0.5, 0, "pool fills")
    fx(S, fl + 0.3, X.pop(760), 0.25, 0, "equation")
    bob = beat(S, "bob")
    fx(S, bob - 0.1, X.swish(0.3), 0.22, 0, "cut")
    k = 0
    while bob + k * 0.785 < beat(S, "notice"):
        fx(S, bob + k * 0.785, X.boing(140, 0.4), 0.22, 0, "diving board")
        k += 1
    fx(S, bob + 0.2, X.squeak(), 0.3, 0, "duck ring squeak")
    fx(S, beat(S, "horror"), X.horror_sting(2.0), 0.6, 0, "horror sting")
    run = beat(S, "run")
    fx(S, run + 0.04, X.lifeguard_whistle(), 0.6, -0.3, "lifeguard whistle")
    steps = X.footsteps(11, 0.085, 0.6)
    fx(S, run, doppler(steps, lambda t: (22 - t * 22, 3.0 + 0 * t), gain=3.0), 0.6, 0, "lifeguard sprints in (Doppler)")
    fx(S, beat(S, "warning"), X.buzzer(0.6), 0.42, 0, "warning buzzer")
    fx(S, beat(S, "warning"), X.thud(120, 0.4), 0.3, 0, "sign slam")


def sfx_science():
    S = "science"
    for a, b in ((0, 6.45), (beat(S, "wide"), dur(S))):
        k = 0
        while True:
            t = 0.209 + 0.838 * k
            k += 1
            if t > b:
                break
            if t >= a:
                fx(S, t, X.heartbeat(), 0.28, 0, "heartbeat")
    fx(S, beat(S, "food"), X.gulp(), 0.42, 0, "gulp")
    fx(S, beat(S, "food") + 0.3, X.bubbles(3.0, 6, 150, 500), 0.15, 0, "digestion")
    fx(S, beat(S, "nutrients"), X.sparkle(0.8, 10), 0.24, 0.3, "nutrients absorbed")
    for i in range(4):
        fx(S, beat(S, "water") + 0.2 * i, X.drip(), 0.22, -0.4 + 0.2 * i, "water absorbed")
    fx(S, 6.45, X.whoosh(0.6, 400, 2200), 0.28, 0, "to poop")
    for w in ("water", "bacteria", "undigested", "substances"):
        fx(S, word(S, "c3", w), X.pop(680), 0.2, 0, f"label {w}")
    for i in range(3):
        fx(S, word(S, "c3", "bacteria") + 0.12 * i, X.boing(300 + 60 * i, 0.3), 0.16, (i - 1) * 0.5, "bacteria wiggle")
    fx(S, beat(S, "kidney"), X.whoosh(0.7, 300, 2400), 0.33, 0, "kidney")
    fx(S, beat(S, "filter") - 0.1, X.swish(0.35), 0.33, 0, "into nephron")
    fx(S, beat(S, "filter"), X.bubbles(3.5, 8, 300, 800), 0.14, 0, "filtrate flow")
    for i in range(3):
        fx(S, beat(S, "reabsorb") + 0.3 * i, X.drip(), 0.2, 0.2, "reabsorb")
    fx(S, beat(S, "urea"), X.drip(), 0.3, 0.4, "urea drop")
    fx(S, beat(S, "urea") + 0.7, X.drip(), 0.25, 0.4, "urea drop")
    fx(S, beat(S, "wide"), X.whoosh(0.6, 300, 1800), 0.28, 0, "pull back")
    fa = word(S, "c5", "fall")
    fx(S, fa, X.glass_clinks(0.8, 12), 0.33, 0, "falls apart")
    fx(S, fa, X.boing(110, 0.6), 0.28, 0, "wobble")


def sfx_sewer():
    S = "sewer"
    fx(S, beat(S, "flush"), X.flush(3.4), 0.75, 0, "toilet flush", room="lab")
    fx(S, beat(S, "pipe") - 0.1, X.whoosh(0.7, 2400, 300, up=False), 0.45, 0, "down the drain")
    fx(S, beat(S, "pipe"), X.bubbles(1.0, 25, 150, 500), 0.28, 0, "gurgle")
    fx(S, beat(S, "pipe") + 0.1, X.gush(beat(S, "plant") - beat(S, "pipe")), 0.18, 0, "sewer flow")
    fx(S, word(S, "w1", "neighbour's") - 0.1, X.sparkle(0.6, 6), 0.18, 0.4, "happy neighbour")
    pl = beat(S, "plant")
    fx(S, pl, X.whoosh(0.6, 400, 2600), 0.38, 0, "plant reveal")
    fx(S, pl + 0.2, X.gush(beat(S, "uv") - pl), 0.13, 0, "plant water")
    fx(S, beat(S, "screen"), X.clunk(), 0.45, -0.3, "screen")
    fx(S, beat(S, "screen") + 0.1, X.metal_crash(0.6, 400), 0.15, -0.3, "screen rattle")
    fx(S, beat(S, "microbes"), X.bubbles(2.2, 30, 300, 1200), 0.33, 0, "aeration")
    fx(S, beat(S, "microbes") + 0.3, X.nom(6), 0.33, 0.1, "microbes munch")
    fx(S, beat(S, "uv"), X.zap(), 0.38, 0, "UV on")
    fx(S, beat(S, "uv"), X.electric_hum(1.0, 120), 0.25, 0, "UV hum")
    fx(S, beat(S, "digester"), X.gas_hiss(1.0), 0.28, 0.3, "biogas")
    fx(S, beat(S, "digester") + 0.3, X.flame_whoosh(0.9), 0.38, 0.4, "flare")
    fx(S, beat(S, "power"), X.power_up(0.9), 0.55, 0.2, "power up")
    fx(S, beat(S, "power") + 0.3, X.ding(1568, 0.9), 0.25, 0.2, "lights on")
    w5 = line(S, "w5")["start"]
    fx(S, w5, X.sparkle(1.2, 16), 0.33, 0.2, "renewable sparkle")
    fx(S, w5 + 0.9, X.pop(760), 0.28, 0, "100% RENEWABLE pop")
    fx(S, beat(S, "rimshot"), X.rimshot(), 0.8, 0, "rimshot")


def sfx_finale():
    S = "finale"
    po, pe, st, ra, sa, fw, tear, sub, fl = (beat(S, k) for k in ("poop", "pee", "statue", "rays", "salute", "fireworks", "tear", "subscribe", "flush"))
    fx(S, po, X.rumble(1.5), 0.45, -0.3, "poop mountain rises")
    stream(S, po, po + 1.5, 10, 6, lambda i: X.plop(0.6 + 0.07 * (i % 5)), 0.13, 0.3, "pile plops")
    fx(S, po, X.pop(700), 0.25, 0, "text")
    fx(S, pe, X.gush(1.8), 0.42, 0.3, "tank fills")
    fx(S, pe, X.pop(760), 0.25, 0, "text")
    fx(S, st, X.rumble(1.3), 0.55, 0, "statue rises")
    fx(S, st, X.poof(), 0.45, 0, "dust")
    fx(S, st + 1.0, X.glint(), 0.32, 0, "gold glint")
    fx(S, word(S, "e2", "billionaire"), X.stamp(), 0.65, 0, "UNLIKELY stamp")
    fx(S, word(S, "e3", "medal"), X.stamp(), 0.65, 0, "ALSO UNLIKELY stamp")
    fx(S, ra, X.sparkle(1.2, 14), 0.28, 0, "god rays")
    fx(S, sa, X.swish(0.3), 0.22, 0.2, "salute")
    fx(S, sa + 0.25, X.glint(), 0.22, 0.2, "salute ting")
    xs = [-12, 9, 16, -5, 2, -16, 12, -2, 7, -9]
    e5 = line(S, "e5")
    for i in range(10):
        t0 = fw + i * 0.55 + (1.6 if i > 4 else 0)
        pn = xs[i] / 18
        # dialogue first: bursts under old Bob's line are pushed into the distance
        far = 0.28 if e5["start"] - 0.4 <= t0 <= e5["end"] + 0.3 else 1.0
        fx(S, t0 - 0.6, X.firework_launch(0.6), 0.22 * far, pn, "firework launch")
        fx(S, t0, lp(X.firework_burst(2.2), 2500) if far < 1 else X.firework_burst(2.2), 0.42 * far, pn, "firework burst")
    fx(S, tear, X.sparkle(0.6, 6, 3000, 6000), 0.22, 0.2, "tear twinkle")
    h = line(S, "e6")["start"]
    fx(S, h, X.popper(), 0.55, 0, "confetti")
    fx(S, h + 0.05, X.cheer(3.0), 0.48, 0, "cheer")
    fx(S, sub, X.thud(100, 0.5), 0.55, 0, "SUBSCRIBE crash")
    fx(S, sub, X.whoosh(0.5, 800, 3500), 0.3, 0, "crash in")
    fx(S, sub + 0.25, X.pop(760), 0.25, 0, "end card")
    fx(S, fl, X.flush(dur(S) - fl + 0.4), 0.85, 0, "the world is flushed")


# ---- ambience -------------------------------------------------------------------------------
def stereo_noise(maker, d, *a):
    return np.vstack([maker(d, *a), maker(d, *a)])


def birds(d, rate=0.6, seed=1):
    r = np.random.default_rng(seed)
    out = np.zeros((2, len(T(d)) + SR))
    t = r.uniform(0, 1.0)
    while t < d:
        p = r.uniform(-0.8, 0.8)
        f0 = r.uniform(2400, 4200)
        tt = t
        for _ in range(r.integers(2, 6)):
            nd = r.uniform(0.05, 0.1)
            x = T(nd)
            f = f0 * (1 + r.uniform(-0.25, 0.35) * x / nd) * (1 + 0.04 * np.sin(2 * np.pi * r.uniform(25, 60) * x))
            c = np.sin(phase(f)) * np.sin(np.pi * x / nd) ** 2 * r.uniform(0.3, 1.0)
            s = int(tt * SR)
            out[:, s:s + len(c)] += pan(c, p)
            tt += nd + r.uniform(0.03, 0.09)
        t += r.exponential(1 / rate)
    return out[:, : len(T(d))]


def amb_outdoor(d, bird=1.0, traffic=0.5, wind=0.6, seed=1):
    n_ = len(T(d))
    t = np.arange(n_) / SR
    w = np.vstack([lp(pink(d), 650), lp(pink(d), 650)]) * (0.65 + 0.35 * np.sin(2 * np.pi * 0.09 * t + seed)) * wind
    tr = np.vstack([lp(brown(d), 260), lp(brown(d), 260)]) * traffic * 0.7
    return w * 0.25 + tr * 0.25 + birds(d, 0.7 * bird + 0.01, seed) * 0.12 * bird


def amb_factory(d, rel0, alarm_rel=None):
    n_ = len(T(d))
    t = np.arange(n_) / SR + rel0
    speed = np.ones(n_) if alarm_rel is None else 1 + 0.8 * (t > alarm_rel)
    hum = lp(saw(55, d, 12), 380) * 0.5 + np.sin(phase(110, n_)) * 0.15
    rattle = bp(white(d), 700, 3000) * (0.5 + 0.5 * np.sign(np.sin(phase(10 * speed)))) * 0.25
    gurgle = lp(brown(d), 200) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.3 * t)) * 0.3
    out = pan(hum + gurgle, 0) + np.vstack([rattle, np.roll(rattle, 900)])
    k = 0.2
    while k < d:  # clanks on a 0.48 s machine cycle
        c = X.metal_crash(0.3, 480 + 60 * (int(k / 0.48) % 3)) * 0.18
        s = int(k * SR)
        out[:, s:s + len(c)] += pan(c, 0.5 if int(k / 0.48) % 2 else -0.5)[:, : max(0, n_ - s)]
        k += 0.48 / (speed[min(n_ - 1, int(k * SR))])
    k = 1.3
    while k < d:
        h = X.gas_hiss(0.8) * 0.15
        s = int(k * SR)
        out[:, s:s + len(h)] += pan(h, -0.3)[:, : max(0, n_ - s)]
        k += 3.1
    return out * 0.6


def amb_golden(d):
    n_ = len(T(d))
    t = np.arange(n_) / SR
    hum = lp(saw(90, d, 8), 500) * 0.3
    pump = lp(brown(d), 300) * (0.6 + 0.4 * np.sin(2 * np.pi * 1.6 * t)) * 0.4
    shimmer = hp(pink(d), 5000) * 0.03
    return pan(hum + pump + shimmer, 0) * 0.5


def amb_lab(d):
    n_ = len(T(d))
    room = np.vstack([lp(pink(d), 320), lp(pink(d), 320)]) * 0.18
    hum = np.sin(phase(50, n_)) * 0.04 + np.sin(phase(100, n_)) * 0.02
    bub = X.bubbles(d, 6, 300, 900, seed=5)[:n_] * 0.08
    return room + pan(hum, 0) + pan(bub, 0.4)


def amb_warehouse(d):
    n_ = len(T(d))
    t = np.arange(n_) / SR
    room = np.vstack([lp(brown(d), 160), lp(brown(d), 160)]) * 0.35
    rattle = bp(white(d), 800, 2500) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 7 * t))) * 0.1
    return room + pan(rattle, 0)


def amb_soft(d):
    n_ = len(T(d))
    t = np.arange(n_) / SR
    body = np.vstack([lp(brown(d), 170), lp(brown(d), 170)]) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.22 * t)) * 0.35
    air = np.vstack([bp(pink(d), 300, 1500), bp(pink(d), 300, 1500)]) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.13 * t + 1)) * 0.05
    return body + air


def amb_water(d, level=1.0):
    n_ = len(T(d))
    t = np.arange(n_) / SR
    flow = np.vstack([bp(pink(d), 150, 1100), bp(pink(d), 150, 1100)]) * (0.75 + 0.25 * np.sin(2 * np.pi * 0.4 * t)) * 0.25
    return (flow + pan(X.bubbles(d, 5, 200, 700, seed=9)[:n_] * 0.05, 0.3)) * level


def amb_pool(d):
    n_ = len(T(d))
    t = np.arange(n_) / SR
    lap = np.vstack([lp(pink(d), 600), lp(pink(d), 600)]) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.45 * t) ** 2) * 0.18
    return amb_outdoor(d, 0.8, 0.2, 0.4, 7) + lap


amb = np.zeros((2, NS))


def amb_put(sid, a_rel, b_rel, sig, gain=1.0, xf=0.3):
    a = start(sid) + a_rel
    s = int(max(0, a) * SR)
    x = sig[:, : max(0, min(sig.shape[1], int((b_rel - a_rel) * SR)))] * gain
    n_ = x.shape[1]
    f = int(xf * SR)
    if n_ > 2 * f > 0:
        x[:, :f] *= np.linspace(0, 1, f)
        x[:, n_ - f:] *= np.linspace(1, 0, f)
    e = min(NS, s + n_)
    amb[:, s:e] += x[:, : e - s]


def build_ambience():
    pad = 0.35
    # hook: street ambience that freezes with the picture, back on the title
    S = "hook"
    fz, ti = beat(S, "freeze"), beat(S, "title")
    amb_put(S, 0, fz + 0.05, amb_outdoor(fz + 0.2, 1.0, 0.6, 0.5, 1), 1.0, 0.05)
    amb_put(S, ti, dur(S) + pad, amb_outdoor(dur(S) - ti + 1, 0.8, 0.6, 0.5, 2), 1.0)
    S = "factory"
    amb_put(S, 0.9, dur(S) + pad, amb_factory(dur(S), 0.9, beat(S, "alarm")), 1.0)
    S = "lab"
    amb_put(S, 0, dur(S) + pad, amb_lab(dur(S) + 1), 1.0)
    S = "lifetime"
    amb_put(S, 0, dur(S) + pad, amb_warehouse(dur(S) + 1), 1.0)
    for S, seed in (("suvs", 3), ("burgers", 4)):
        amb_put(S, 0, dur(S) + pad, amb_outdoor(dur(S) + 1, 0.6, 0.8, 0.5, seed), 1.0)
    S = "liquid"
    amb_put(S, 0, 2.7, amb_factory(3.0, 0), 0.8)
    amb_put(S, 2.6, 13.0, amb_golden(10.6), 1.0)
    amb_put(S, 12.95, dur(S) + pad, amb_outdoor(dur(S) - 12.5, 1.2, 0.3, 0.5, 5), 1.0)
    S = "tankers"
    amb_put(S, 0, beat(S, "street"), amb_outdoor(beat(S, "street") + 0.5, 0.4, 0.8, 0.6, 6), 1.0)
    amb_put(S, beat(S, "street"), dur(S) + pad, amb_outdoor(dur(S), 1.4, 0.3, 0.4, 7), 1.0)
    S = "pool"
    amb_put(S, 0, dur(S) + pad, amb_pool(dur(S) + 1), 1.0)
    S = "science"
    amb_put(S, 0, dur(S) + pad, amb_soft(dur(S) + 1), 1.0)
    S = "sewer"
    amb_put(S, 0, beat(S, "pipe"), amb_lab(2.0), 0.7)
    amb_put(S, beat(S, "pipe"), beat(S, "plant"), amb_water(beat(S, "plant") - beat(S, "pipe") + 0.5, 1.2), 1.0)
    amb_put(S, beat(S, "plant"), dur(S) + pad, amb_outdoor(dur(S), 1.0, 0.3, 0.5, 8) + amb_water(dur(S), 0.4)[:, : len(T(dur(S)))], 1.0)
    S = "finale"
    amb_put(S, 0, dur(S) - 1.3, amb_outdoor(dur(S), 0.5, 0.0, 0.9, 9), 1.0, 0.6)


# ---- music ------------------------------------------------------------------------------------
music = np.zeros((2, NS))
SECTIONS: list[tuple[str, Section]] = []


def arp(sec, prog, inst_name, rhythm, contours, octave, b0, b1, vel, p=0.0, per=4):
    for i, b in bars(sec, b0, b1, per):
        r, q = prog[i % len(prog)]
        base = chord(r, q, octave)
        ladder = sorted({m + 12 * o for o in (-1, 0, 1, 2) for m in base})
        lo = ladder.index(base[0])
        cont = contours[i % len(contours)]
        for (off, ln), c in zip(rhythm, cont):
            if c is None or b + off >= b1:
                continue
            sec.note(inst_name, ladder[min(len(ladder) - 1, lo + c)], b + off, ln, vel, p)


R8 = [(0, 0.5), (0.5, 0.5), (1, 0.5), (1.5, 0.5), (2, 1), (3, 0.5), (3.5, 0.5)]
C8 = [[2, 3, 4, 3, 2, 0, 1], [3, 2, 1, 0, 1, 2, 3], [4, 3, 2, 3, 4, 5, 4], [2, 1, 0, 1, 2, 2, 2]]
R16 = [(i * 0.25, 0.25) for i in range(16)]
C16 = [[0, 1, 2, 3, 4, 3, 2, 1] * 2, [0, 2, 1, 3, 2, 4, 3, 5] * 2]


def mus_hook():
    S = "hook"
    sec = Section(start(S), start(S) + dur(S), 112)
    fz, zoom, ti = beat(S, "freeze"), beat(S, "zoom"), beat(S, "title")
    stop = fz / sec.spb
    prog = [("C", ""), ("F", ""), ("G", ""), ("C", "")]
    for i, b in bars(sec, 0, stop):
        r, q = prog[i % 4]
        root = n(r + "2")
        sec.note("pizz", root, b, 0.9, 0.85, -0.1)
        sec.note("pizz", root + 7, b + 2, 0.9, 0.75, -0.1)
        for off in (0.5, 1.5, 2.5, 3.5):
            sec.chord("pizz", chord(r, q, 4), b + off, 0.4, 0.42, 0.25, 0.3)
        sec.hit("wood", b + 1, 0.3, 0.35)
        sec.hit("wood", b + 3, 0.3, 0.35)
    arp(sec, prog, "marimba", R8, C8, 5, 1 * 4 if stop > 8 else 0, stop, 0.5, -0.2)
    sec.mute(fz, zoom)
    # dramatic zoom: low string cluster swelling into the title hit
    zb = zoom / sec.spb
    sec.note("strings", n("C2"), zb, (ti - zoom) / sec.spb, 0.55, -0.2)
    sec.note("strings", n("Db2"), zb, (ti - zoom) / sec.spb, 0.45, 0.2)
    sec.hit_at("hit", ti, 0.9)
    sec.hit_at("timp", ti, 0.7)
    tb = ti / sec.spb
    sec.chord("pad", chord("C", "", 3), tb, (dur(S) - ti) / sec.spb + 0.5, 0.6)
    sec.chord("brass", chord("C", "", 4), tb, 1.5, 0.45)
    SECTIONS.append((S, sec))


def mus_factory():
    S = "factory"
    sec = Section(start(S), start(S) + dur(S), 124)
    al = beat(S, "alarm") / sec.spb
    prog = [("E", "m"), ("E", "m"), ("C", ""), ("D", "")]
    riff = [(0, 0), (0.75, 0), (1, 3), (1.5, 0), (2, 5), (2.75, 0), (3, 7), (3.5, 5)]
    for i, b in bars(sec, 0):
        r, q = prog[i % 4]
        root = n(r + "2")
        for off, iv in riff:
            sec.note("bass", root + iv, b + off, 0.3, 0.7, 0)
        sec.hit("kick", b, 0.9)
        sec.hit("kick", b + 2, 0.85)
        sec.hit("kick", b + 2.75, 0.5)
        sec.hit("snare", b + 1, 0.6, 0.1)
        sec.hit("snare", b + 3, 0.6, 0.1)
        sec.hit("clank", b + 3.5, 0.35, 0.5)
        step = 0.25 if b >= al else 0.5
        h = 0.0
        while h < 4:
            sec.hit("hat", b + h, 0.28 if h % 1 else 0.38, -0.3)
            h += step
        if i % 2 == 1:
            sec.chord("brass", chord(r, q, 4), b + 1.5, 0.4, 0.45)
            sec.chord("brass", chord(r, q, 4), b + 3.75, 0.25, 0.4)
        if b >= al:
            sec.chord("strings", chord(r, q, 4), b, 4, 0.35)
    SECTIONS.append((S, sec))


def mus_lab():
    S = "lab"
    sec = Section(start(S), start(S) + dur(S), 100)
    stop = 11.9 / sec.spb
    prog = [("D", "m"), ("A#", ""), ("G", "m"), ("A", "7")]
    arp(sec, prog, "harpsi", R16, C16, 4, 0, stop, 0.32, 0.15)
    for i, b in bars(sec, 0, stop):
        r, q = prog[i % 4]
        root = n(r + "2")
        for off, iv in ((0, 0), (1, 0), (2, 7), (3, 0)):
            sec.note("pizz", root + iv, b + off, 0.8, 0.7, -0.15)
        for h in range(8):
            sec.hit("wood", b + h * 0.5, 0.12 if h % 2 else 0.18, 0.4)
    d4 = line(S, "d4")["start"]
    sec.hit_at("timp", d4, 0.9)
    sec.chord("strings", chord("D", "m", 3), d4 / sec.spb, (dur(S) - d4) / sec.spb, 0.45)
    SECTIONS.append((S, sec))


def mus_lifetime():
    S = "lifetime"
    sec = Section(start(S), start(S) + dur(S), 120)
    tot, award = beat(S, "total"), beat(S, "award")
    z1, z2 = beat(S, "zoom1") / sec.spb, beat(S, "zoom2") / sec.spb
    soft = line(S, "p3")["start"] / sec.spb
    tb = tot / sec.spb
    progA = [("C", ""), ("G", ""), ("A", "m"), ("F", "")]
    progB = [("D", ""), ("A", ""), ("B", "m"), ("G", "")]
    for i, b in bars(sec, 0, tb):
        r, q = progA[i % 4]
        for k in range(4):
            sec.hit("kick", b + k, 0.55 + 0.25 * (b / tb))
        if b >= z2:
            sec.hit("clap", b + 1, 0.45)
            sec.hit("clap", b + 3, 0.45)
        if b >= z1:
            sec.chord("pad", chord(r, q, 4), b, 4, 0.45)
        sec.note("bass", n(r + "2"), b, 1.8, 0.6)
        sec.note("bass", n(r + "2"), b + 2, 1.8, 0.6)
    arp(sec, progA, "pluck", R16, C16, 4, 0, tb, 0.3, 0.2)
    sec.hit_at("hit", tot, 0.85)
    sec.hit_at("crash", tot, 0.5)
    for i, b in bars(sec, tb, soft):
        r, q = progB[i % 4]
        sec.chord("brass", chord(r, q, 4), b, 1.6, 0.45)
        sec.chord("strings", chord(r, q, 3), b, 4, 0.4)
        for k in range(4):
            sec.hit("kick", b + k, 0.7)
        sec.hit("snare", b + 1, 0.5)
        sec.hit("snare", b + 3, 0.5)
        sec.note("bass", n(r + "2"), b, 3.8, 0.6)
    for i, b in bars(sec, soft):
        r, q = progB[i % 4]
        sec.chord("pad", chord(r, q, 4), b, 4, 0.35)
    arp(sec, progB, "pluck", R8, C8, 4, soft, sec.beats, 0.22, 0.2)
    sec.hit_at("crash", award, 0.35)
    SECTIONS.append((S, sec))


def mus_suvs():
    S = "suvs"
    sec = Section(start(S), start(S) + dur(S), 132)
    stop = (line(S, "v3")["end"] + 0.05) / sec.spb
    prog = [("F", ""), ("D", "m"), ("G", "m"), ("C", "7")]
    for i, b in bars(sec, 0, stop):
        r, q = prog[i % 4]
        nr, q2 = prog[(i + 1) % 4]
        root, nxt = n(r + "2"), n(nr + "2")
        for k, m in enumerate((root, root + (3 if "m" in q else 4), root + 7, nxt - 1)):
            sec.note("walk", m, b + k, 0.9, 0.75, -0.1)
        for off in (0, 1, 1.66, 2, 3, 3.66):
            sec.hit("brush" if off in (1, 3) else "hat", b + off, 0.25, 0.3)
        sec.chord("celesta", chord(r, "7" if q == "" else q + ("7" if q == "m" else ""), 4), b + 1.66, 0.6, 0.35, 0.1)
        sec.chord("celesta", chord(r, q, 4), b + 3, 0.5, 0.3, 0.1)
    sec.mute(line(S, "v3")["end"] + 0.05, dur(S) + 1)
    SECTIONS.append((S, sec))


def mus_burgers():
    S = "burgers"
    sec = Section(start(S), start(S) + dur(S), 128)
    stop = 9.15 / sec.spb
    prog = [("G", ""), ("C", ""), ("D", ""), ("G", "")]
    for i, b in bars(sec, 0, stop):
        r, q = prog[i % 4]
        root = n(r + "2")
        sec.note("bass", root, b, 0.8, 0.75)
        sec.note("bass", root + 7, b + 2, 0.8, 0.7)
        sec.chord("pluck", chord(r, q, 4), b + 1, 0.5, 0.45, 0.2)
        sec.chord("pluck", chord(r, q, 4), b + 3, 0.5, 0.45, 0.2)
        for h in range(8):
            sec.hit("shaker", b + h * 0.5, 0.2, 0.4)
    arp(sec, prog, "lead", R8, C8, 5, 0, stop, 0.32, -0.2)
    sec.mute(9.15, dur(S) + 1)
    SECTIONS.append((S, sec))


def mus_liquid():
    S = "liquid"
    sec = Section(start(S), start(S) + dur(S), 90)
    w, fac, btn, rise, rev, shake, sign = (beat(S, k) for k in ("wait", "facility", "button", "rise", "reveal", "shake", "sign"))
    B = lambda s: s / sec.spb  # noqa: E731
    sec.chord("strings", chord("E", "m", 3), 0, B(w + 0.1), 0.4)
    sec.mute(w, fac - 0.1)
    prog = [("D#", ""), ("C", "m"), ("G#", ""), ("A#", "")]
    for i, b in bars(sec, B(fac), B(btn)):
        r, q = prog[i % 4]
        sec.chord("pad", chord(r, q, 4), b, 4, 0.42)
        sec.chord("choir", [n(r + "3")], b, 4, 0.18)
        sec.note("bass", n(r + "2"), b, 3.8, 0.4)
    arp(sec, prog, "celesta", R8, C8, 5, B(fac), B(btn), 0.3, 0.2)
    k = B(btn) - 2
    while k < B(btn):
        sec.hit("timp", k, 0.15 + 0.3 * (k - B(btn) + 2) / 2)
        k += 0.25
    sec.hit_at("hit", btn, 0.85)
    progB = [("G#", ""), ("A#", ""), ("C", "m"), ("A#", "")]
    for i, b in bars(sec, B(btn), B(rev)):
        r, q = progB[i % 4]
        for e in range(8):
            sec.chord("strings", chord(r, q, 4), b + e * 0.5, 0.42, 0.33 + 0.25 * (b - B(btn)) / (B(rev) - B(btn)))
        for kk in range(4):
            sec.hit("kick", b + kk, 0.6)
        sec.note("bass", n(r + "2"), b, 3.8, 0.55)
        if b >= B(rise):
            sec.chord("brass", chord(r, q, 4), b, 3.8, 0.4)
    sec.hit_at("crash", rev, 0.55)
    sec.hit_at("timp", rev, 0.9)
    held = B(13.15 - rev)
    sec.chord("brass", chord("D#", "", 4), B(rev), held, 0.55)
    sec.chord("choir", chord("D#", "", 3), B(rev), held, 0.5)
    sec.chord("strings", chord("D#", "", 3), B(rev), held, 0.45)
    sec.note("bass", n("D#2"), B(rev), held, 0.6)
    sec.note("pad", n("D#1") + 12, B(shake + 0.1), B(sign - shake - 0.25), 0.3)
    sec.mute(13.15, shake + 0.08)
    sb = B(sign)
    mel = [(0, "C5", 0.5), (0.5, "E5", 0.5), (1, "G5", 1), (2, "E5", 0.5), (2.5, "G5", 0.5), (3, "C6", 2)]
    for off, nm, ln in mel:
        sec.note("brass", n(nm), sb + off, ln, 0.5)
    for i, (r, q) in enumerate((("C", ""), ("F", ""), ("C", ""))):
        sec.chord("strings", chord(r, q, 3), sb + i * 2, 2, 0.4)
        sec.hit("snare", sb + i * 2, 0.35)
    sec.hit_at("crash", sign, 0.4)
    SECTIONS.append((S, sec))


def mus_tankers():
    S = "tankers"
    sec = Section(start(S), start(S) + dur(S), 110)
    st, sale = beat(S, "street") / sec.spb, beat(S, "sale")
    prog = [("A", ""), ("D", ""), ("E", ""), ("A", "")]
    for i, b in bars(sec, 0, sale / sec.spb):
        r, q = prog[i % 4]
        root = n(r + "2")
        sec.note("bass", root, b, 0.9, 0.7)
        sec.note("bass", root + 7, b + 2, 0.9, 0.65)
        sec.chord("uke", chord(r, q, 4), b + 1, 0.4, 0.4, 0.25)
        sec.chord("uke", chord(r, q, 4), b + 3, 0.4, 0.4, 0.25)
        if b < st:
            for h in range(8):
                sec.hit("brush", b + h * 0.5, 0.25 if h % 2 else 0.35, -0.3)
            sec.hit("kick", b, 0.6)
            sec.hit("kick", b + 2, 0.55)
    arp(sec, prog, "steel", R8, C8, 5, 0, st, 0.3, 0.2)
    sec.mute(9.45, line(S, "t3")["start"])
    sec.mute(11.40, line(S, "t4")["start"])
    b = sale / sec.spb
    for k, nm in enumerate(("A3", "G#3", "G3", "F#3")):
        sec.note("pizz", n(nm), b + k * 0.5, 0.6 if k < 3 else 1.2, 0.8)
    sec.hit_at("tom", sale + 1.6, 0.5)
    SECTIONS.append((S, sec))


def mus_pool():
    S = "pool"
    sec = Section(start(S), start(S) + dur(S), 120)
    notice = beat(S, "notice")
    stop = notice / sec.spb
    prog = [("D", ""), ("B", "m"), ("G", ""), ("A", "")]
    for i, b in bars(sec, 0, stop):
        r, q = prog[i % 4]
        sec.note("bass", n(r + "2"), b, 1.5, 0.6)
        sec.note("bass", n(r + "2") + 7, b + 2, 1.5, 0.55)
        for off in (0.5, 1.5, 2.5, 3.5):
            sec.chord("uke", chord(r, q, 4), b + off, 0.3, 0.38, 0.3)
        for h in range(16):
            sec.hit("shaker", b + h * 0.25, 0.14 + (0.08 if h % 2 == 0 else 0), 0.4)
        sec.hit("kick", b, 0.55)
        sec.hit("kick", b + 2, 0.5)
    arp(sec, prog, "steel", R8, C8, 5, 0, stop, 0.34, -0.2)
    sec.mute(notice, 10.75)
    tb = 10.8 / sec.spb
    k = tb
    while k < sec.beats:
        sec.note("pizz", n("D2"), k, 0.4, 0.45)
        k += 0.5
    sec.chord("strings", chord("D", "m", 3), tb, sec.beats - tb, 0.3)
    SECTIONS.append((S, sec))


def mus_science():
    S = "science"
    sec = Section(start(S), start(S) + dur(S), 84, 0.8)
    prog = [("G#", ""), ("F", "m"), ("C#", ""), ("D#", "")]
    for i, b in bars(sec, 0):
        r, q = prog[i % 4]
        sec.chord("pad", chord(r, q, 4), b, 4, 0.45)
        sec.note("bass", n(r + "2"), b, 3.8, 0.35)
    arp(sec, prog, "celesta", R8, C8, 5, 0, sec.beats, 0.3, 0.2)
    SECTIONS.append((S, sec))


def mus_sewer():
    S = "sewer"
    sec = Section(start(S), start(S) + dur(S), 116)
    power, talk = beat(S, "power") / sec.spb, line(S, "w4")["start"] / sec.spb
    hush = line(S, "w6")["start"] - 0.25
    prog = [("A#", ""), ("F", ""), ("G", "m"), ("D#", "")]
    for i, b in bars(sec, 0, hush / sec.spb):
        r, q = prog[i % 4]
        root = n(r + "2")
        sec.note("pizz", root, b, 0.9, 0.7)
        sec.note("pizz", root + 7, b + 2, 0.9, 0.6)
        if b < talk:
            sec.hit("kick", b, 0.5)
            sec.hit("kick", b + 2, 0.45)
            for h in range(8):
                sec.hit("hat", b + h * 0.5, 0.2, -0.3)
            sec.hit("wood", b + 3.5, 0.25, 0.4)
        if power <= b < talk:
            sec.chord("pad", chord(r, q, 4), b, 4, 0.4)
    arp(sec, prog, "marimba", R8, C8, 5, 0, hush / sec.spb, 0.38, 0.2)
    sec.mute(hush, dur(S) + 1)
    SECTIONS.append((S, sec))


def mus_finale():
    S = "finale"
    sec = Section(start(S), start(S) + dur(S), 92, 1.05)
    B = lambda s: s / sec.spb  # noqa: E731
    po, pe, st, ra, fw, sub, fl = (beat(S, k) for k in ("poop", "pee", "statue", "rays", "fireworks", "subscribe", "flush"))
    e5, e6 = line(S, "e5"), line(S, "e6")
    prog = [("C", ""), ("A", "m"), ("F", ""), ("G", "")]
    for i, b in bars(sec, 0, B(ra)):
        r, q = prog[i % 4]
        sec.chord("pad", chord(r, q, 4), b, 4, 0.42)
        sec.chord("choir", [n(r + "3")], b, 4, 0.2)
        sec.note("bass", n(r + "2"), b, 3.8, 0.45)
    k = 0.0
    while k < B(st):
        sec.hit("timp", k, 0.08 + 0.25 * k / B(st))
        k += 0.5
    for tt in (po, pe):
        sec.hit_at("timp", tt, 0.8)
        sec.chord("brass", chord("C", "", 3), B(tt), 1.5, 0.45)
    sec.hit_at("hit", st, 0.85)
    for i, b in bars(sec, B(st) + 0.5, B(ra)):
        r, q = prog[i % 4]
        for off in (0, 1, 2, 3):
            sec.note("pizz", n(r + "3") + (0, 7, 12, 7)[int(off)], b + off + 0.5, 0.4, 0.45, 0.2)
    sec.hit_at("crash", ra, 0.4)
    anthem = [
        [(0, "G4", 0.5), (0.5, "C5", 0.5), (1, "D5", 0.5), (1.5, "E5", 1.5), (3, "D5", 0.5), (3.5, "C5", 0.5)],
        [(0, "D5", 1), (1, "E5", 0.5), (1.5, "D5", 0.5), (2, "B4", 2)],
        [(0, "E5", 0.5), (0.5, "F5", 0.5), (1, "G5", 1.5), (2.5, "E5", 0.5), (3, "C5", 1)],
        [(0, "D5", 0.5), (0.5, "C5", 0.5), (1, "A4", 0.5), (1.5, "C5", 0.5), (2, "C5", 2)],
    ]
    progA = [("C", ""), ("G", ""), ("A", "m"), ("F", "")]

    def anthem_block(b0, b1, drums: bool, mel: bool, vel=0.5):
        for i, b in bars(sec, b0, b1):
            r, q = progA[i % 4]
            sec.chord("strings", chord(r, q, 3), b, 4, 0.42)
            sec.chord("choir", chord(r, q, 3), b, 4, 0.3 if drums else 0.22)
            sec.note("bass", n(r + "2"), b, 3.8, 0.55)
            if mel:
                for off, nm, ln in anthem[i % 4]:
                    if b + off < b1:
                        sec.note("brass", n(nm), b + off, ln, vel)
            if drums:
                sec.hit("kick", b, 0.8)
                sec.hit("kick", b + 2, 0.75)
                sec.hit("snare", b + 1, 0.55)
                sec.hit("snare", b + 3, 0.55)
                for h in range(8):
                    sec.hit("hat", b + h * 0.5, 0.18, -0.3)

    anthem_block(B(ra), B(fw), False, True, 0.42)
    sec.hit_at("crash", fw, 0.5)
    anthem_block(B(fw), B(e5["start"] - 0.2), True, True, 0.5)
    for i, b in bars(sec, B(e5["start"] - 0.2), B(e6["start"])):
        r, q = progA[i % 4]
        sec.chord("strings", chord(r, q, 3), b, 4, 0.35)
        sec.chord("choir", chord(r, q, 3), b, 4, 0.18)
    sec.hit_at("hit", e6["start"], 0.8)
    anthem_block(B(e6["start"]), B(sub), True, True, 0.5)
    sec.hit_at("hit", sub, 0.9)
    sec.hit_at("crash", sub, 0.6)
    held = B(fl - sub + 1.5)
    sec.chord("brass", chord("C", "", 4), B(sub), held, 0.5)
    sec.chord("strings", chord("C", "", 3), B(sub), held, 0.45)
    sec.chord("choir", chord("C", "", 3), B(sub), held, 0.35)
    sec.note("bass", n("C2"), B(sub), held, 0.6)
    SECTIONS.append((S, sec))


def build_music():
    for f in (mus_hook, mus_factory, mus_lab, mus_lifetime, mus_suvs, mus_burgers, mus_liquid, mus_tankers, mus_pool, mus_science, mus_sewer, mus_finale):
        f()
    target = 10 ** (-20 / 20)
    for sid, sec in SECTIONS:
        s, y = sec.render()
        body = y[:, : int(dur(sid) * SR)]
        hop = SR // 10
        fr = np.array([np.mean(body[:, i:i + hop] ** 2) for i in range(0, body.shape[1] - hop, hop)])
        active = fr[fr > 1e-7]  # loudness of the playing parts only (ignore the joke silences)
        rms = np.sqrt(np.mean(active)) + 1e-9 if active.size else 1.0
        y *= (target / rms) * sec.gain
        e = min(NS, s + y.shape[1])
        music[:, s:e] += y[:, : e - s]
    # the final flush: the score winds down like a stopped tape
    fl = start("finale") + beat("finale", "flush")
    a, b = int(fl * SR), int((fl + 1.0) * SR)
    for c in range(2):
        seg = X.tape_stop(music[c, a:a + 2 * SR].copy(), 1.0)
        music[c, a:] = 0
        music[c, a:a + len(seg)] = seg
    del b
    wet = convolve_stereo(music, reverb_ir(2.0, 5500, 0.02, 11))
    music[:] = music * 0.86 + wet * 0.22


def write(name, x):
    os.makedirs(OUT, exist_ok=True)
    x = x[:, : int(math.ceil(DUR * SR))]
    wavfile.write(os.path.join(OUT, f"{name}.wav"), SR, x.T.astype(np.float32))
    pk = float(np.max(np.abs(x)))
    rms = float(np.sqrt(np.mean(x ** 2)))
    print(f"  {name:9s} peak {20 * np.log10(pk + 1e-9):6.1f} dBFS  rms {20 * np.log10(rms + 1e-9):6.1f} dBFS")


def main():
    t0 = time.time()
    print("sfx…")
    for f in (sfx_hook, sfx_factory, sfx_lab, sfx_lifetime, sfx_suvs, sfx_burgers, sfx_liquid, sfx_tankers, sfx_pool, sfx_science, sfx_sewer, sfx_finale):
        f()
    transition_whooshes()
    wet = np.zeros_like(sfx_dry)
    for rm, (sec, mix, bright) in ROOMS.items():
        if np.any(sends[rm]):
            wet += convolve_stereo(sends[rm], reverb_ir(sec, bright, 0.01, 31 + list(ROOMS).index(rm))) * mix
    sfx_bus = sfx_dry + wet
    print("ambience…")
    build_ambience()
    print("music…")
    build_music()
    print(f"{len(log)} sound events placed")
    write("sfx", sfx_bus)
    write("ambience", amb)
    write("music", music)
    with open(os.path.join(ROOT, "out", "sfx-cues.txt"), "w") as fh:
        for t, nm in sorted(log):
            fh.write(f"{t:8.3f}  {nm}\n")
    print(f"done in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    os.makedirs(os.path.join(ROOT, "out"), exist_ok=True)
    main()
