"""The effects of the version without any film material (CUT=original). Events are read from the timeline, so they follow the cut when it is re-timed."""
import os; os.environ["CUT"] = "original"
from instruments import *
S = TL.SLOTS; T = [sec(s["b"]) for s in S]; Q = sec(1) - sec(0)
SIL0, SIL1 = sec(50), sec(52)
for s, t in zip(S, T):
    b = s["b"]; p = float(R.uniform(-.35, .35))
    if b >= 50: continue
    y, g = voice(s); mo = 1.75 if 12 <= b < 22 or 36 <= b < 44 else 1.0; FX.add(y, t, g * (.42 + .62 * s["imp"]) * mo, p, .10, .25)
    if s["imp"] >= .9: FX.add(boom(1.5, 38, .9), t, .62 * min(1.25, s["imp"]), 0, .16, .10); FX.add(clank(1.2, s["i"] + 40), t, .30, -p, .16, .2)
    if s["imp"] >= 1.2: FX.add(plate(2.6, 55, s["i"]), t, .42, 0, .3); TN.add(braam(1.7, 36.71 if b < 30 else 32.7), t, .40, 0, .22)
    if s["tr"]:
        nm, db, k = s["tr"]; d = sec(b + db) - t
        if nm == "whip": sg = -np.sign((k.get("d") or (1, 0))[0] or 1); FX.add(whoosh(.46, 300, 6200, .52, (-.9 * sg, .9 * sg)), t - .24, .85, 0, .08)
        if nm == "punch": FX.add(whoosh(.40, 180, 4200, .80, (-.2, .2)), t - .32, .8, 0, .1); 
        if nm == "spin": FX.add(whoosh(.50, 220, 5000, .5, (.9, -.9)), t - .25, .8, 0, .1)
        if nm == "wave": FX.add(wavefx(1.0), t - .02, .85, 0, .25)
        if nm == "ink": FX.add(ink(.55), t - .04, .75, .2, .1, .1)
        if nm == "paper": FX.add(tear(.62), t - .03, .95, -.1, .06, .15)
        if nm == "portal": FX.add(wavefx(.8), t - .05, .5, 0, .2); FX.add(servo(.55), t - .02, .35, .2, .1, .2); FX.add(clank(1.0, 9), t + d, .5, 0, .2)
        if nm == "shatter": FX.add(glassy(1.7, 150, 1500, 11000, .20), t, .95, 0, .22, .15); FX.add(glassy(1.3, 70, 900, 5000, .12), t + .03, .5, .4, .2); FX.add(boom(1.6, 40), t, .75, 0, .2)
# ---- the clock that never stops: tick and tock on the beat grid, louder when the picture shows it
for h in range(0, 100):
    b = h / 2; t = sec(b); q = 1.0 if b < 4 or 44 <= b < 50 else .55 if (12 <= b < 24 or 36 <= b < 41) else .72; FX.add(tick(1.0, h % 2 == 1), t, .30 * q * (1 if h % 2 == 0 else .7), -.25 if h % 2 else .25, .10, .30)
    if (12 <= b < 22) or (36 <= b < 40): FX.add(tick(1.5), sec(b + .25), .13, .5, 0, .3); FX.add(tick(1.5, True), sec(b + .375), .08, -.5, 0, .3)
for b in np.arange(4, 50, 1.0): # a low pulse under the machine
    q = t_(.34); y = np.sin(2 * np.pi * (43 * q + 38 * (1 - np.exp(-q * 45)) / 45)) * np.exp(-q * 11); FX.add(y, sec(b), .34 if b < 12 else .72 if b < 22 else .40 if b < 36 else .75 if b < 44 else .5); 
    if b % 4 == 3: FX.add(y, sec(b + .75), .28)
    if 12 <= b < 22 or 36 <= b < 40: FX.add(y, sec(b + (.75 if b % 2 else .5)), .42); c = bq(nz(.09), 5200) * np.exp(-t_(.09) * 60); FX.add(nrm(c), sec(b + .5), .13, .3, .05, .2); FX.add(clank(.45, int(b) % 3 + 200), sec(b + .5), .24, -.3, .08, .25)
# ---- 1. hook
FX.add(rev(plate(1.3, 80, 5)), sec(1.0) - 1.3 - .28 + .30, .30, 0, .2); FX.add(whoosh(.66, 120, 7000, .62, (0, 0)), .02, .90, 0, .15); FX.add(clank(1.5, 3), sec(1.0) - .035, .55, 0, .2); FX.add(servo(.16), sec(1.0) + .02, .4, 0, 0, .2); FX.add(clank(1.7, 4), sec(1.17), .95, 0, .2, .2); FX.add(boom(1.8, 36), sec(1.17), .85, 0, .2); FX.add(tick(.7), sec(1.75), .9, .3, .15, .4)
FX.add(plate(3.0, 49, 8), sec(3.25), .55, 0, .3); FX.add(clank(1.2, 14), sec(3.43), .6, 0, .2, .2)
# ---- 2. arrival: the street, footsteps of something very large, then the ground lets go
for b, g in ((4.0, .5), (4.75, .55), (5.5, .5), (6.25, .6), (7.0, .6)): FX.add(boom(1.0, 30, .25), sec(b), g, 0, .25)
FX.add(clank(1.6, 21), sec(4.25), .5, 0, .25, .1); FX.add(plate(2.2, 73, 22), sec(6.06), .5, 0, .3); FX.add(riser(1.1, 73.4, 1.4), sec(8) - 1.1, .55, 0, .1); FX.add(rubble(2.2, 130), sec(8.0), .85, 0, .2, .1); FX.add(rubble(1.8, 90), sec(10.0), .75, .1, .2); FX.add(zap(.5), sec(8.05), .4, -.3, .1); FX.add(zap(.4), sec(10.1), .4, .4, .1)
FX.add(rev(boom(1.1, 40, .4)), sec(12) - 1.1, .5, 0, .1)
# ---- 3. every reality
FX.add(clank(1.3, 31), sec(16.2), .55, 0, .2, .1); FX.add(riser(.9, 146.8, 1.0, (600, 9000)), sec(22) - .9, .5, 0, .1); FX.add(plate(3.4, 36.7, 33), sec(22.0), .62, 0, .4); TN.add(braam(2.0, 36.71, .8), sec(22), .30, 0, .3)
# ---- 4. incursion
n = int((sec(30) - sec(24)) * SR); x = np.cumsum(R.normal(size=n)); x = bq(bq(x, 24), None, 120); e = np.linspace(.15, 1, n) ** 1.5; FX.add(nrm(x) * e * np.minimum(1, np.arange(n)[::-1] / (.2 * SR)), sec(24), .85, 0, .05)
for b in (25.1, 25.55, 25.8, 26.9, 27.1, 27.3, 28.2, 28.6): FX.add(zap(R.uniform(.2, .45)), sec(b), .42, R.uniform(-.7, .7), .2)
FX.add(riser(sec(28) - sec(25.75), 55, 1.7), sec(25.75), .72, 0, .15); FX.add(boom(2.6, 29, 1.2), sec(28), 1.05, 0, .35); FX.add(rubble(2.4, 150, 45, 700), sec(28), .9, 0, .25); FX.add(plate(3.0, 41, 44), sec(28), .5, 0, .3); FX.add(clank(1.4, 50), sec(29.0), .5, .2, .1)
for b, g in ((30.1, .7), (30.45, .4), (30.75, .5), (31.0, .45), (31.25, .6), (31.5, .7)): FX.add(glassy(.5, 18, 700, 5200, .04), sec(b), g * .7, R.uniform(-.5, .5), .2); FX.add(rubble(.4, 14, 120, 1400), sec(b), g * .7, R.uniform(-.4, .4), .1)
FX.add(riser(sec(31.75) - sec(30.1), 65, 2.0), sec(30.1), .55, 0, .1)
# ---- 5. mortal, king, god
FX.add(glassy(1.3, 90, 1800, 9000, .14), sec(32.5), .8, 0, .2); FX.add(boom(1.4, 44, .8), sec(32.5), .8, 0, .2); FX.add(clank(1.1, 60), sec(32.27), .45, 0, .2); q = t_(.8); FX.add(nrm(bq(nz(.8), 3000, 9000) * np.exp(-q * 4)), sec(32.52), .25, .2, .1)
FX.add(clank(1.8, 61), sec(34.0), .8, 0, .25, .1); FX.add(nrm(modal(2.0, [294, 587, 883, 1475, 2210, 3300], [1.0, .8, .6, .4, .3, .2], [1, .9, .7, .5, .4, .3])), sec(34.0), .32, 0, .3); FX.add(boom(1.4, 42, .8), sec(34.0), .8, 0, .2); FX.add(riser(.7, 98, 1.2), sec(34.5) - .7, .5, 0, .1)
FX.add(boom(3.0, 27.5, 1.2), sec(34.5), 1.1, 0, .4); FX.add(plate(3.6, 32.7, 66), sec(34.5), .7, 0, .45); TN.add(braam(2.6, 32.70, 1.1), sec(34.5), .55, 0, .35)
FX.add(riser(1.0, 130, 1.0, (500, 9000)), sec(40) - 1.0, .55, 0, .1); FX.add(plate(3.0, 36.7, 67), sec(40), .6, 0, .4); FX.add(riser(sec(44) - sec(41.75), 73.4, 2.2), sec(41.75), .75, 0, .12)
# ---- 6. three, two, one
for k, b in enumerate((44, 46, 48)): FX.add(servo(.16), sec(b), .45, 0, 0, .2); FX.add(clank(1.9 + .2 * k, 80 + k), sec(b + .17), 1.0, 0, .3, .2); FX.add(boom(2.0, 34 - 2 * k, 1.0), sec(b + .17), .95 + .08 * k, 0, .3); FX.add(clank(1.5, 90 + k), sec(b + .75), .75, 0, .25); FX.add(boom(1.3, 40, .8), sec(b + .75), .6, 0, .2); TN.add(braam(1.5, [36.71, 34.65, 32.70][k], 1 + .1 * k), sec(b + .17), .34 + .06 * k, 0, .3)
FX.add(whoosh(.55, 300, 7000, .9, (-.9, .9)), sec(45.95) - .55, .7, 0, .1); FX.add(boom(1.8, 30, 1.2), sec(47.55), .95, 0, .3); FX.add(rubble(1.0, 70), sec(47.55), .7, 0, .2); FX.add(riser(sec(50) - sec(48.4), 98, 2.6, (300, 10000)), sec(48.4), .8, 0, .05); FX.add(clank(2.2, 99), sec(49.75), .9, 0, .1, .1); 
# ---- 7. nothing: air leaves the room, then only the machine turning over, far away
d = SIL1 - SIL0; q = t_(d); QT.add(bq(np.sin(2 * np.pi * 5230 * q), None, 9000) * np.minimum(1, q / .3) * np.minimum(1, (d - q) / .2), SIL0, .0045); z = clank(1.6, 101); QT.add(bq(z, None, 420), sec(50.5), .20, 0, .0); QT.add(bq(servo(.4), None, 600), sec(50.42), .05); 
for b in (51.45, 51.62, 51.78, 51.9): QT.add(bq(rubble(.25, 8, 90, 600), None, 900), sec(b), .10 + .10 * (b - 51.4), R.uniform(-.3, .3))
QT.add(rev(plate(.62, 90, 12)) * .8, SIL1 - .62, .42); QT.add(whoosh(.35, 200, 5000, .97, (0, 0)), SIL1 - .345, .35)
# ---- 8. the last world: impact, orbit, every slab locking, water, air, light
H0 = sec(52); W = json.load(open(f"{ROOT}/data/world_motion.json")); FX.add(boom(3.6, 26, 1.4), H0, 1.25, 0, .5); FX.add(glassy(2.4, 200, 700, 9000, .30), H0, .75, 0, .3); FX.add(rubble(2.6, 190, 40, 900), H0, .95, 0, .3); FX.add(plate(4.2, 29, 120), H0, .8, 0, .5); FX.add(clank(2.6, 121), H0, .8, 0, .3); TN.add(braam(3.0, 27.5, 1.2), H0, .55, 0, .4)
HK = (sec(64) - sec(52)) / 7.2; L = np.array(W["locks"]) * HK; 
for i, l in enumerate(L):
    big = 1.0 if l < 2.15 * HK else .5; r = np.random.default_rng(500 + i); k = t_(.5); f = r.uniform(44, 78); y = np.sin(2 * np.pi * (f * k + 46 * (1 - np.exp(-k * 40)) / 40)) * np.exp(-k * 10) + nrm(bq(nz(.5), 150, 1600) * np.exp(-k * 26)) * .5; FX.add(nrm(y), H0 + l, .62 * big, r.uniform(-.7, .7), .22, .12); FX.add(clank(.8, 500 + i), H0 + l, .16 * big, r.uniform(-.7, .7), .3); FX.add(whoosh(.42, 160, 2600, .92, (r.uniform(-.9, .9), 0)), H0 + l - .40, .20 * big + .04, 0, .1)
for u, p in ((.75, -.8), (1.15, .8), (1.6, -.6), (2.2, .6), (2.8, -.4)): FX.add(whoosh(.8, 90, 1500, .5, (p, -p)), H0 + u, .42, 0, .2)
q = t_(2.6); FX.add(nrm(bq(nz(2.6), 120, 2600) * np.sin(np.pi * q / 2.6) ** 1.6), H0 + 2.7, .30, 0, .25); FX.add(plate(3.4, 36.7, 130), H0 + 3.74, .50, 0, .5); FX.add(boom(2.2, 32, .5), H0 + 3.74, .70, 0, .35)
FX.add(boom(2.4, 30, .7), sec(60.25), .85, 0, .4); FX.add(plate(3.2, 43.65, 131), sec(60.25), .45, 0, .45); 
for i in range(24): FX.add(tick(float(R.uniform(1.3, 2.1))), sec(61.6) + i * .038, .035, float(R.uniform(-.4, .4)), 0, .2)
# ---- tones: a drone that opens the film exactly as it closes, and a chord that comes up with the new world
def pad(fs, d, a, r, bright=900): 
    t = t_(d); y = np.zeros((len(t), 2))
    for f in fs:
        for ch in (0, 1):
            for dt in (-.0025, .0011, .003): y[:, ch] += np.sin(2 * np.pi * f * (1 + dt * (1 if ch else -1)) * t + R.uniform(0, 6.28) + .6 * np.sin(2 * np.pi * f * t)) / (f / 60) ** .45
    y = np.stack([bq(y[:, c], 30, bright) for c in (0, 1)], 1); e = np.clip(t / a, 0, 1) ** 1.5 * np.clip((d - t) / r, 0, 1) ** 1.2; return y / np.abs(y).max() * e[:, None]
TN.add(pad([36.71, 73.42, 110.0, 146.8], sec(12) + .2, .01, .8, 500), 0, .20, hall=.1); TN.add(pad([36.71, 73.42, 87.31, 110.0], sec(12.3), .6, .6, 700), sec(12), .17, hall=.1); TN.add(pad([34.65, 69.3, 103.8, 138.6], sec(8.2), .5, .4, 900), sec(24), .24, hall=.1); TN.add(pad([32.7, 65.41, 98.0, 130.8, 155.6], sec(18), .3, .1, 1300), sec(32), .22, hall=.1)
TN.add(pad([36.71, 73.42, 110, 146.83, 220, 293.66, 369.99], D - H0 - .9, 3.2, .001 + .9, 2600), H0 + .9, .40, hall=.35); TN.add(pad([146.83, 220, 293.66, 440, 587.33, 739.99], D - H0 - 4.0, 2.0, 1.2, 5000), H0 + 4.0, .20, hall=.4); TN.add(pad([36.71, 73.42, 110.0, 146.8], 2.2, 1.6, .01, 500), D - 2.2, .20, hall=.0)
# ------------------------------------------------------------------ rooms, mix, master
def ir(d, damp, seed): r = np.random.default_rng(seed); t = t_(d); y = np.stack([bq(r.normal(size=len(t)), 160, damp) * np.exp(-6.2 * t / d) for _ in (0, 1)], 1); y[:int(.012 * SR)] *= np.linspace(0, 1, int(.012 * SR))[:, None]; return y / np.sqrt((y ** 2).sum(0))
def wet(s): return s.x + np.stack([fftconvolve(s.hall[:, c], ir(2.9, 5200, 1)[:, c])[:len(s.x)] * .9 + fftconvolve(s.plate[:, c], ir(.75, 9000, 2)[:, c])[:len(s.x)] * .8 for c in (0, 1)], 1)
fx, tn = wet(FX), wet(TN)
i0, i1 = PAD + int(SIL0 * SR), PAD + int(SIL1 * SR); g = np.ones(len(fx)); r = int(.018 * SR); g[i0 - r:i0] = np.linspace(1, 0, r) ** 2
g[i0:i1] = 0; fx = fx * g[:, None] + wet(QT); tn = tn * g[:, None]  # nothing from before the cut may ring inside the silence
def wrap(x): y = x[PAD:PAD + N].copy(); e = x[PAD + N:PAD + N + int(1.0 * SR)]; y[:len(e)] += e * np.linspace(1, 0, len(e))[:, None] * .8; h = x[:PAD][-int(.3 * SR):]; y[-len(h):] += h; return y   # what rings over the end comes back at the start: the loop has no seam
fx, tn = wrap(fx), wrap(tn); lv = np.abs(fx).max(1); k = np.exp(-1 / (.16 * SR)); 
from numba import njit
@njit
def follow(x, k): 
    e = 0.0; o = np.empty_like(x)
    for i in range(len(x)): e = max(x[i], e * k); o[i] = e
    return o
@njit
def limit(x, c, look, rel):
    n = len(x); g = np.ones(n); cur = 1.0; o = np.empty(n)
    for i in range(n): m = max(abs(x[i, 0]), abs(x[i, 1])); g[i] = min(1.0, c / m) if m > 0 else 1.0
    lo = np.ones(n); dq = np.empty(n, np.int64); h = 0; t = 0
    for i in range(n):
        while t > h and g[dq[t - 1]] >= g[i]: t -= 1
        dq[t] = i; t += 1
        while dq[h] <= i - look: h += 1
        lo[i] = g[dq[h]]
    for i in range(n): cur = min(lo[i], cur + (1 - cur) * rel); o[i] = cur
    return o
duck = 1 - .55 * np.clip(follow(lv, k), 0, 1); tn = tn * duck[:, None]
def master(x, target=-14.0, ceil=-1.25):
    x = np.stack([bq(x[:, c], 24) - .42 * bq(x[:, c], None, 62, 1) + .55 * bq(x[:, c], 1300, None, 1) for c in (0, 1)], 1); m = \
        pyln.Meter(SR); g = 10 ** ((target - m.integrated_loudness(x)) / 20)
    for _ in range(5):
        y = np.tanh(x * g * .9) / .9 * 1.0; u = resample_poly(y, 4, 1, axis=0); look = int(.0015 * SR * 4); q = limit(np.ascontiguousarray(u), 10 ** (ceil / 20), look, 1 / (.09 * SR * 4)); sm_ = np.convolve(q, np.hanning(look) / np.hanning(look).sum(), "same"); v = np.minimum(sm_, q) if False else sm_; pad_ = look // 2; v = np.concatenate([v[pad_:], np.repeat(v[-1:], pad_)]) if False else v; z = resample_poly(u * np.minimum(v, q)[:, None], 1, 4, axis=0)[:len(x)]; l = m.integrated_loudness(z); 
        if abs(l - target) < .15: break
        g *= 10 ** ((target - l) / 20)
    return z, l, g
if __name__ == "__main__":
    os.makedirs(f"{ROOT}/output/stems", exist_ok=True); mix, l, g = master(fx + tn); tp = 20 * np.log10(np.abs(resample_poly(mix, 8, 1, axis=0)).max()); print(f"mix {len(mix) / SR:.3f} s  {l:.2f} LUFS  true peak {tp:.2f} dBTP  gain {20 * np.log10(g):.1f} dB"); sf.write(f"{ROOT}/renders/mix.wav", mix, SR, subtype="PCM_24"); s0, s1 = int(SIL0 * SR), int(SIL1 * SR); db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); print("section levels (dB RMS):", " ".join(f"b{b}:{db(mix[int(sec(b) * SR):int(sec(b + 2) * SR)]):.0f}" for b in range(0, 64, 2))); print("black", round(db(mix[s0:s0 + int(.18 * SR)]), 1))
    p = max(np.abs(fx * g).max(), np.abs(tn * g).max(), 1); sf.write(f"{ROOT}/output/stems/SFX.wav", fx * g / p * .89, SR, subtype="PCM_24"); sf.write(f"{ROOT}/output/stems/TONES.wav", tn * g / p * .89, SR, subtype="PCM_24"); sf.write(f"{ROOT}/output/stems/MUSIC_empty.wav", np.zeros((N, 2)), SR, subtype="PCM_24")
