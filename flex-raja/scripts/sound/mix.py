"""Episode 1 mix. Dry voices (audio/ep01) + synthesised effects + synthesised rooms + an original drum part.
-> audio/mix/ep01_{voice,sfx,ambience,drums}.wav stems and ep01_mix.wav (48 kHz stereo, exactly as long as the picture, about -14 LUFS, true peak under -1 dB)."""
import glob, json, os, re, subprocess, numpy as np, scipy.signal as ss, soundfile as sf
import sys; sys.path.insert(0, os.path.dirname(__file__))
from sfx import *
from sfx import mix as add
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")); FPS = 24; D = json.load(open(f"{ROOT}/data/ep01.cues.json")); NF = D["frames"]; N = int(NF / FPS * SR); S = lambda f: int(round(f / FPS * SR))
SH = D["starts"]; F = lambda shot, k=0: (NF if shot > len(SH) else SH[f"E01_{shot:02d}"]) + k # frame k of a shot
bus = {k: np.zeros((N + 3 * SR, 2)) for k in ("voice", "sfx", "ambience", "drums")}
def lay(b, x, f, db=0.0): x = x if x.ndim == 2 else st(x) / 1.2; i = S(f); n = min(len(x), len(bus[b]) - i); bus[b][i:i + n] += x[:n] * 10 ** (db / 20)
# ---- voices, each in the space it is spoken in
def pa(x): # stage loudspeaker
    y = np.tanh(filt(filt(x, 190), None, 6200) * 1.5) / 1.35; z = np.zeros(len(y) + SR); z[:len(y)] = y; d = int(0.094 * SR); z[d:] += filt(z, None, 2600)[:-d] * 0.2; return room(st(z) / 1.2, 0.9, 0.14)
def nasal(x): return room(st(x * 0.55 + res(x, 980, 2.2) * 0.75 + res(x, 2300, 3) * 0.3) / 1.2, 0.18, 0.22, lo=300, hi=3500, pre=0.004) # inside a shallow box
def phone(x): y = filt(filt(x, 330, o=4), None, 3300, 6); y = np.tanh(y * 3.2) * 0.42; return st(y) / 1.2
def near(x): return room(st(x) / 1.2, 0.4, 0.05)
def hall(x): return room(st(x) / 1.2, 0.7, 0.12)
def inside(x): return room(st(filt(filt(x, 260), None, 2600) * 1.1) / 1.2, 0.12, 0.3, lo=300, hi=2600, pre=0.002) # against glass
SPACE = {"hall": hall, "nasal": nasal, "near": near, "pa": pa, "phone": phone, "inside": inside}
key = np.zeros(N + 3 * SR)
for c in D["cues"]:
    if "wav" not in c: continue # a preview without voices
    x, sr = sf.read(f"{ROOT}/{c['wav']}"); assert sr == SR
    lay("voice", SPACE[c["room"]](x), c["startFrame"], c["db"]); i = S(c["startFrame"]); key[i:i + len(x)] += np.abs(x)
# ---- effects from the cue sheet: name -> level
G = dict(drop_fall=-15, drop_splat=-7, glass_rub=-17, frame_creak=-12, plates=-9, reverse_click=-10, frame_burst=-1.5, marigold_patter=-7, head_thud=-3, paper_snap=-5, land=-5, chappal_lift=-12, chappal_hit=-1, nudge=-11, ticket_punch=-7, camera_flash=-7, rod_whoosh=-8, rod_hit=-1, thunder=-9, palm_slap=-6, thunder_close=-4, ink_sink=-8, garland_iris=-9, squeeze=-9, samosa_pocket=-10, dabba_snap=-7, ring_flick=-13, phone_tap=-10, shoe_tap=-7, knife_draw=-6, leap=-7, screen_thunk=0, skin_squeak=-14, suck_in=-6, knife_through=-2, badge_buzz=-15, paper_pop=-5, tie_grab=-9, cloth_rip=-1, crowd_gasp=-6, phones_up=-10, mic_grab=-7, ringtone=-9, call_pick=-8, paan_spit=-4, chew=-19, crunch=-12, marker=-13, bare_step=-13, cloth_swish=-13)
for f, n, db in D["sounds"]: lay("sfx", make(n), f, G[n] + db)
# ---- rooms
L = N / SR; t = T(L); r = rng(1)
def loop(y): return y[:N]
fan = 0.5 * np.sin(2 * np.pi * 49 * t) + 0.35 * np.sin(2 * np.pi * 98 * t + 0.4) + 0.14 * np.sin(2 * np.pi * 147 * t); fan = fan * (1 + 0.16 * np.sin(2 * np.pi * 3.1 * t)) + filt(noise(L, 401), 180, 900) * 0.5 * (0.55 + 0.45 * np.sin(2 * np.pi * 9.3 * t) ** 2)
fan = st(fan) * 0.03
rain = np.stack([filt(noise(L, 402 + i), 900, 7500) for i in (0, 1)], 1) * 0.012
for i in range(900): # drops on stretched tarpaulin: small drums
    q = r.uniform(0, L - 0.1); f = r.uniform(170, 460); j = int(q * SR); z = st(sweep(0.05, f, f * 0.7) * dec(0.05, 0.012), r.uniform(-1, 1)) * r.uniform(0.01, 0.05); rain[j:j + len(z)] += z
heavy = np.stack([filt(noise(L, 410 + i), 400, 9000) for i in (0, 1)], 1) * 0.05
# people talking under their breath: our own synthetic voices, cut up, reversed, moved, blurred until no word survives
mur = np.zeros((N, 2)); src = [sf.read(p)[0] for p in sorted(glob.glob(f"{ROOT}/audio/ep01/*.wav"))]
for i in range(170):
    x = src[r.integers(len(src))]; m = int(r.uniform(0.35, 0.8) * SR)
    if len(x) <= m: continue
    a = r.integers(len(x) - m); z = x[a:a + m][::-1] * np.hanning(m); z = ss.resample(z, int(m * r.uniform(0.8, 1.35))); z = filt(z, 160, 900); j = r.integers(N - len(z)); mur[j:j + len(z)] += st(z, r.uniform(-0.9, 0.9)) * r.uniform(0.2, 0.7)
mur = room(mur, 1.2, 0.8)[:N] * 0.34
def beat(pat, f0, f1, step=3, g=1.0): # one character per `step` frames: D deep, d deep soft, t rim, T rim loud, . rest
    y = np.zeros((N + SR, 2)); k = 0
    while f0 + k * step < f1:
        c = pat[k % len(pat)]; h = rng(k).uniform(0.88, 1.08); j = S(f0 + k * step); z = None
        if c in "Dd": e = T(0.34); z = np.sin(2 * np.pi * np.cumsum(74 + 46 * np.exp(-e / 0.03) + 22 * np.clip((e - 0.07) / 0.12, 0, 1) * np.exp(-e / 0.2)) / SR) * dec(0.34, 0.12, 0.002) + filt(noise(0.34, k), None, 700) * dec(0.34, 0.012) * 0.7; z = st(z, -0.12) * (0.9 if c == "D" else 0.5)
        elif c in "tT": z = modes(0.16, [392, 588, 790, 1180], [0.05, 0.035, 0.025, 0.012], [0.9, 0.6, 0.45, 0.4], k % 5) + filt(noise(0.16, k + 9), 1400, 6500) * dec(0.16, 0.007, 0.0004) * 1.2; z = st(z, 0.18) * (0.5 if c == "T" else 0.26)
        elif c == "k": z = st(modes(0.1, [1650, 2470], [0.018, 0.012], [1, 0.6], 3), 0.4) * 0.22 # small steel cymbal pair
        if z is not None: y[j:j + len(z)] += z * h
        k += 1
    return y[:N]
def gate(segs): # [(from, to, dB)] with short fades at the cuts
    e = np.zeros(N)
    for a, b, db in segs: e[S(a):S(b)] = 10 ** (db / 20)
    w = int(0.03 * SR); return np.convolve(e, np.ones(w) / w, "same")[:, None]
low = lambda y, f: np.stack([filt(y[:, i], None, f, 3) for i in (0, 1)], 1)
A = np.zeros((N, 2)); HALL = [(0, F(8), 0), (F(8), F(9), -3), (F(11), F(12), -5), (F(13), F(14), -5), (F(14), F(15), -1), (F(15), F(16), -3), (F(16), F(17), -7), (F(17), F(23), -1), (F(24), F(28), 0), (F(28), F(29), -4), (F(29), F(30, -6), -8)]
base = fan + rain + mur; A += base * gate(HALL); A += low(base, 480) * gate([(F(23), F(24), -3)])
wed = low(room(beat("D.tTd.tTD.ttd.T.", F(9), F(11), 3), 1.0, 0.7)[:N], 1500) * 0.35 + mur * 1.5; A += wed * gate([(F(9), F(10, 40), 0), (F(10, 40), F(10, 54), -8)])
mach = np.zeros((N, 2))
for k in range((F(13) - F(12)) // 8): # the press goes round once every eight frames
    j = S(F(12) + k * 8); z = add(thud(0.2, 120, 60, 0.05, 5, 0.8), modes(0.15, [310, 905], [0.03, 0.02], [0.5, 0.3]) * 0.8); mach[j:j + len(z)] += st(z) * 0.3; z = click(0.04, 1500, 7) * 0.5; q = j + S(4); mach[q:q + len(z)] += st(z, 0.3) * 0.3
A += (heavy + mach + rain) * gate([(F(12), F(13), 0)])
hiss = st(filt(filt(noise(L, 430), 500), None, 3000)) * 0.0035; A += hiss * gate([(F(30, 4), F(31), 0)])
def tyres(d=2.6): e = hump(d, 0.45, 2.2); y = movebp(noise(d, 440), 2600, 1100, 1.1, 40) * e + filt(noise(d, 441), 60, 220) * e * 0.6; p = np.linspace(-0.9, 0.9, len(y)); return np.stack([y * np.sqrt((1 - p) / 2), y * np.sqrt((1 + p) / 2)], 1)
def shutter(d=1.3): # corrugated steel coming down next door
    y = np.zeros(int(d * SR)); q = 0.0; k = 0
    while q < d - 0.35: put(y, modes(0.09, [410 + 60 * (k % 3), 960, 1730], [0.02, 0.015, 0.01], [1, 0.7, 0.5], k) + filt(noise(0.09, k), 500, 3000) * dec(0.09, 0.012), q, 0.5 + 0.5 * q); q += 0.042 - 0.012 * q; k += 1
    put(y, thud(0.3, 170, 60, 0.07, 3, 0.8) + modes(0.3, [310, 720], [0.1, 0.06], [0.5, 0.3]), d - 0.33, 2.0); return room(st(filt(y, None, 2600), 0.5), 0.9, 0.5)
bus["ambience"][:N] += A; lay("ambience", tyres() * 0.075, F(6)); lay("ambience", shutter() * 0.09, F(13)); lay("ambience", tyres() * 0.085, F(18))
# ---- drums: only where someone is running, and dead silent on every blow
M = beat("DtTtDtTt", F(4), F(4, 13), 1.5) * 0.7 + beat("Ttktdtkt", F(8, 4), F(9), 3) * 0.45
M += beat("d..kd..kd.ktd.kt", F(18), F(22), 3) * 0.75 + beat("DtktDtktDkTtDtTT", F(22), F(23, -1), 1.5) * 0.7
M += beat("DtkTdtkT", F(25, 2), F(25, 24), 2) * 0.65 + beat("D.tTdtT.DttTdtTT", F(25, 25), F(26, 8), 1.5) * 0.6 + beat("D.ktdkt.D.kTdtkT", F(27, 40), F(27, 95), 3) * 0.85
bus["drums"][:N] += M * 0.62
# ---- everything ducks under the words
env = ss.sosfiltfilt(ss.butter(2, 5, "lp", fs=SR, output="sos"), key)[:N + 3 * SR]; duck = np.clip(env / 0.03, 0, 1)[:, None]
for k, db in (("ambience", 4.5), ("drums", 7), ("sfx", 2.5)): bus[k] *= 10 ** (-db * duck / 20)
for k in bus:
    bus[k] = bus[k][:N]; q = int(0.004 * SR); bus[k][-q:] *= np.linspace(1, 0, q)[:, None]
B = {k: v * {"voice": 1.0, "sfx": 0.62, "ambience": 1.0, "drums": 0.62}[k] for k, v in bus.items()}; m = sum(B.values()); out = f"{ROOT}/audio/mix"; os.makedirs(out, exist_ok=True)
def lufs(p): e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr; e = e[e.rfind("Summary"):]; return float(re.search(r"I:\s+(-?[\d.]+)", e)[1]), float(re.search(r"Peak:\s+(-?[\d.]+)", e)[1])
def limit(x, ceil=0.84): # look-ahead limiter on the 4x oversampled peak
    p = np.abs(ss.resample_poly(x, 4, 1, axis=0)).max(1)[:len(x) * 4].reshape(-1, 4).max(1); w = int(0.004 * SR); from scipy.ndimage import maximum_filter1d as mx, uniform_filter1d as un
    g = np.minimum(1, ceil / np.maximum(mx(p, 2 * w + 1), 1e-9)); a = np.exp(-1 / (0.06 * SR)); h = ss.lfilter([1 - a], [1, -a], 1 - g); g = 1 - np.maximum(1 - g, h); return x * un(g, w)[:, None]
g = 1.0
for _ in range(4):
    y = limit(m * g); sf.write(f"{out}/ep01_mix.wav", y, SR, subtype="PCM_24"); I, P = lufs(f"{out}/ep01_mix.wav"); print(f"gain {20*np.log10(g):.1f} dB -> {I} LUFS, true peak {P} dB")
    if abs(I + 14) < 0.25: break
    g *= 10 ** ((-14 - I) / 20)
for k, v in B.items(): sf.write(f"{out}/ep01_{k}.wav", v * min(g, 1.0), SR, subtype="PCM_24")
vr = lambda a, b, x: 20 * np.log10(np.sqrt(np.mean(x[S(a):S(b)] ** 2)) + 1e-9)
print("samples", len(y), "=", len(y) / SR, "s"); rest = B["sfx"] + B["ambience"] + B["drums"]
for c in (q for q in D["cues"] if "wav" in q): a, b = c["startFrame"], c["endFrame"]; print(c["id"], f"voice {vr(a, b, B['voice']):.1f}  rest {vr(a, b, rest):.1f}  difference {vr(a, b, B['voice']) - vr(a, b, rest):.1f} dB")
