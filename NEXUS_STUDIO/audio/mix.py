"""Final mix of an episode: voice first, music and effects make room for every word, loudness for phones and platforms.
usage: mix.py [out.wav]   needs audio/stems/*.wav and the narration (other episodes: TIMING, STEMS and NARRATION); writes the master (48 kHz stereo) and prints a report. run with .venv-nx"""
from bus import *; import soundfile as sf, pyloudnorm as pyln, subprocess, re; from numba import njit
E_ = os.path.join(A_, "..", "exports"); ST = os.environ.get("STEMS", A_ + "/stems"); NARR = os.environ.get("NARRATION", E_ + "/NEXUS_NARRATION.wav"); FILM = "STEMS" not in os.environ; N = int(round(END * SR)); MARGIN = 10.5; m_ = pyln.Meter(SR); db = lambda x: 10 ** (x / 20)
LEVEL = dict(drums=-1.0, bass=-2.0, harmony=3.5, melody=1.5, fx=1.0, amb=0.0)                       # balance of the stems in dB
@njit
def follow(x, up, dn):
    e = 0.0; o = np.empty_like(x)
    for i in range(len(x)): k = up if x[i] > e else dn; e = e + (x[i] - e) * k; o[i] = e
    return o
@njit
def limit(x, c, look, rel):
    n = len(x); g = np.ones(n); cur = 1.0; o = np.empty(n); lo = np.ones(n); dq = np.empty(n, np.int64); h = 0; t = 0
    for i in range(n): m = max(abs(x[i, 0]), abs(x[i, 1])); g[i] = min(1.0, c / m) if m > 0 else 1.0
    for i in range(n):
        while t > h and g[dq[t - 1]] >= g[i]: t -= 1
        dq[t] = i; t += 1
        while dq[h] <= i - look: h += 1
        lo[i] = g[dq[h]]
    for i in range(n): cur = min(lo[i], cur + (1 - cur) * rel); o[i] = cur
    return o
def voice():
    """narration: rumble off, a little warmth and air, calm compression, esses tamed, a hint of a small room"""
    v, r = sf.read(NARR); assert r == SR; v = v[:N] if len(v) >= N else np.pad(v, (0, N - len(v)))
    if np.abs(v).max() < 1e-4: return np.zeros((N, 2))
    v = bq(v, 72); v = v + .16 * bq(v, 130, 260, 1) + .22 * bq(v, 2600, 5200, 1) + .18 * bq(v, 9000, None, 1) - .10 * bq(v, 320, 620, 1); e = follow(np.abs(v), .02, .0006); th = .11; g = np.where(e > th, (th / np.maximum(e, 1e-6)) ** .42, 1.0); v = v * g
    s = bq(v, 5600, 9500); es = follow(np.abs(s), .05, .002); q = np.percentile(es[es > 1e-4], 97); v = v - s * np.clip(1 - q * .55 / np.maximum(es, 1e-9), 0, .62); room = ir(.32, 7000, 21); w = np.stack([fftconvolve(v, room[:, c])[:N] for c in (0, 1)], 1); return np.stack([v, v], 1) + .030 * w
def main(out=None, quiet=False):
    V = voice(); mute = float(np.abs(V).max()) < 1e-4; spk = np.zeros(N)                              # a silent draft has no voice: the music stays at its level
    for l in ([] if mute else T_["lines"]):
        if l["id"][0] != "N": continue
        for w in l["words"]:
            a, b = w_t(w); spk[max(int((a - .10) * SR), 0):int((b + .16) * SR)] = 1
    spk = follow(spk, 1 / (.055 * SR), 1 / (.32 * SR)); V = V * 0 if mute else V * db(-16.0 - m_.integrated_loudness(V[spk > .5])); S_ = {k: sf.read(f"{ST}/{k}.wav")[0][:N] * db(v) for k, v in LEVEL.items()}; mus = S_["drums"] + S_["bass"] + S_["harmony"] + S_["melody"]; fx, am = S_["fx"], S_["amb"]
    def duck(x, lo, mid, hi):
        """takes different amounts (dB) out of bass, speech range and treble while he talks"""
        L = bq(x, None, 220, 1); H_ = bq(x, 4800, None, 1); Md = x - L - H_; d = spk[:, None]; return L * db(-lo * d) + Md * db(-mid * d) + H_ * db(-hi * d)
    mus = duck(mus * db(1.5), 3.0, 7.0, 4.0); fx = duck(fx, 1.5, 4.0, 2.5); am = duck(am, 2.0, 6.5, 4.5); bed = mus + fx + am; tt = np.arange(N) / SR
    if FILM: bed *= db(np.interp(tt, [0, 2.60, 2.64, 168.6, 168.8, 170.5, 173], [-2.5, -2.5, 0, 0, -1.0, -1.0, 0]))[:, None]
    # second stage: measures both in the speech range, 40 times a second, and lowers the bed only where the distance would be too small
    hp = SR // 40; band = lambda y: np.sqrt(np.add.reduceat(bq(y.mean(1), 300, 5000) ** 2, np.arange(0, N, hp)) / hp + 1e-12); bv, bb = band(V), band(bed); K_ = np.hanning(9) / np.hanning(9).sum(); bv = np.maximum(np.convolve(bv, K_, "same"), np.convolve(bv, np.ones(15) / 15, "same")); bb = np.convolve(bb, K_, "same"); sp_ = spk[::hp][:len(bv)]; want = MARGIN - 20 * np.log10(bv / bb); need = np.clip(want, 0, 20) * (sp_ > .35); need = np.array([need[max(i - 4, 0):i + 7].max() for i in range(len(need))]); need = np.convolve(np.pad(need, 8, "edge"), np.hanning(17) / np.hanning(17).sum(), "valid"); d = np.interp(np.arange(N), np.arange(len(need)) * hp + hp / 2, need)[:, None]; L = bq(bed, None, 200, 1); H_ = bq(bed, 6000, None, 1); bed = L * db(-.45 * d) + (bed - L - H_) * db(-d) + H_ * db(-.8 * d); x = V + bed; lufs = m_.integrated_loudness(x)
    x = np.stack([bq(x[:, c], 24) - .30 * bq(x[:, c], None, 60, 1) + .22 * bq(x[:, c], 1500, None, 1) for c in (0, 1)], 1); k = .28 * np.exp(-np.arange(1) * 0); lo = bq(x, None, 120); x = x - lo + lo.mean(1, keepdims=True)      # the deep bass stays in the middle
    g = db(-14.0 - m_.integrated_loudness(x))
    for _ in range(6):
        u = resample_poly(np.tanh(x * g * .8) / .8, 4, 1, axis=0); look = int(.0015 * SR * 4); q = limit(np.ascontiguousarray(u), db(-2.1), look, 1 / (.09 * SR * 4)); v = np.convolve(q, np.hanning(look) / np.hanning(look).sum(), "same"); z = resample_poly(u * np.minimum(v, q)[:, None], 1, 4, axis=0)[:N]; l = m_.integrated_loudness(z)
        if abs(l + 14) < .1: break
        g *= db(-14 - l)
    f = int(.03 * SR); z[-f:] *= np.linspace(1, .0, f)[:, None]; out = out or A_ + "/work/master.wav"; os.makedirs(os.path.dirname(out), exist_ok=True); sf.write(out, z.astype(np.float32), SR, subtype="PCM_24")
    if quiet: return z
    # report: loudness, peaks, and how far the voice stands above everything else on a small speaker, line by line
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", out, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr; tail = r[r.rfind("Summary"):]; print(" ".join(re.findall(r"(?:I:|LRA:|Peak:)\s+[-\d.]+ \S+", tail))); ph = lambda y: bq(bq(y.mean(1), 260), None, 9000); pv, pb = ph(V), ph(bed); R_ = []
    for l in ([] if mute else T_["lines"]):
        if l["id"][0] == "N": a, b = int(l["t0"] * SR), int(l["t1"] * SR); g_ = spk[a:b] > .6; R_.append((l["id"], round(10 * np.log10((pv[a:b][g_] ** 2).mean() / (pb[a:b][g_] ** 2).mean()), 1)))
    print("voice above bed on a phone (dB):", " ".join(f"{a}:{b}" for a, b in R_)); mo = z.mean(1); print("mono loss dB", round(20 * np.log10(np.sqrt((mo ** 2).mean()) / np.sqrt((z ** 2).mean())), 2))
    if not FILM: return z
    sec = [(0, 2.62), (3, 18.5), (18.6, 46.8), (46.9, 73.6), (73.6, 102.9), (102.9, 129.8), (129.8, 158.1), (158.1, 168.7), (168.8, 176.6)]; print("sections LUFS", [round(float(m_.integrated_loudness(z[int(a * SR):int(b * SR)])), 1) for a, b in sec]); return z
def w_t(w): return (w[1], w[2]) if isinstance(w, (list, tuple)) else (w["a"], w["b"]) if "a" in w else (w["t0"], w["t1"])
if __name__ == "__main__": main(*sys.argv[1:])
