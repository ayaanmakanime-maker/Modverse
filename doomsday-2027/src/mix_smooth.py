"""Sound of version 3: the supplied song and nothing else, "slowed + reverb". One unbroken stretch from its first note, played at 85 % speed (pitch and tempo together, like a slowed record),
drums softened, bass warmed, a long hall around it, the first bars heard as if from the next room. Before each new part the song breathes in: its own next chord, reversed.
   python src/mix_smooth.py  ->  renders/v3/song.wav (48 kHz, 24 bit)      film second = beat * BEAT, beat 0 = first note"""
import os, subprocess, json, numpy as np, scipy.signal as S, soundfile as sf
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SR = 48000; SPEED = .85; SONGBEAT = 60 / 87.482; BEAT = SONGBEAT / SPEED; START = 13.026 - 19 * SONGBEAT; BEATS = 47; N = int(round(BEATS * BEAT * SR)); PARTS = (7, 15, 31, 41.5)
def load(): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f"{ROOT}/assets/audio/ALL_CAPS.mp3", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).T.astype(np.float64)
def soften(y, down=.62):
    """split into tones and hits (median filtering), bring the hits above 180 Hz down; the kick keeps its body"""
    from scipy.ndimage import median_filter
    f, t, Z = S.stft(y, SR, nperseg=4096, noverlap=3072); A = np.abs(Z).mean(0); h, p = median_filter(A, (1, 23)), median_filter(A, (31, 1)); m = p ** 2 / (h ** 2 + p ** 2 + 1e-12); hp = np.clip((f - 120) / 120, 0, 1)[:, None]
    g = 1 - (1 - down) * m * hp; return S.istft(Z * g, SR, nperseg=4096, noverlap=3072)[1][:, :y.shape[1]]
def shelf(y, f0, db, high=True):
    A = 10 ** (db / 40); w = 2 * np.pi * f0 / SR; c, a = np.cos(w), np.sin(w) / np.sqrt(2); s = 1 if high else -1; q = 2 * np.sqrt(A) * a
    b = [A * ((A + 1) + s * (A - 1) * c + q), -2 * s * A * ((A - 1) + s * (A + 1) * c), A * ((A + 1) + s * (A - 1) * c - q)]; d = [(A + 1) - s * (A - 1) * c + q, 2 * s * ((A - 1) - s * (A + 1) * c), (A + 1) - s * (A - 1) * c - q]
    return S.lfilter(np.array(b) / d[0], np.array(d) / d[0], y)
def hall(seconds=3.4, t60=2.9, seed=4):
    r = np.random.default_rng(seed); n = int(seconds * SR); t = np.arange(n) / SR; out = np.zeros((2, n)); edges = [180, 400, 900, 2000, 4500, 9000]; T = [t60 * 1.05, t60, t60 * .92, t60 * .74, t60 * .46]; G = [.75, 1, .9, .55, .22]
    for ch in range(2):
        for k in range(5): out[ch] += S.sosfilt(S.butter(2, [edges[k], edges[k + 1]], "band", fs=SR, output="sos"), r.normal(size=n)) * 10 ** (-3 * t / T[k]) * G[k]
    out *= np.clip(t / .035, 0, 1) ** .7; pre = int(.024 * SR); out = np.pad(out, ((0, 0), (pre, 0)))[:, :n]; return out / np.sqrt((out ** 2).sum(1, keepdims=True))
def lowpass_ride(y, curve):
    """slowly opening filter: cross-fades between a ladder of low-passed copies"""
    fc = np.array([500, 800, 1300, 2100, 3400, 5500, 9000, 16000.]); L = [S.sosfiltfilt(S.butter(2, f, fs=SR, output="sos"), y) for f in fc]; x = np.interp(np.log(curve), np.log(fc), np.arange(len(fc))); o = np.zeros_like(y)
    for k in range(len(fc)): o += L[k] * np.clip(1 - np.abs(x - k), 0, 1)
    return o
def main():
    y = load(); a = max(0, int(START * SR)); src = y[:, a:a + int((BEATS + 1.5) * SONGBEAT * SR)]; src = soften(src); s = S.resample_poly(src, 20, 17, axis=1)   # 20/17 longer = 85 % speed
    s = s[:, :N + SR]; t = np.arange(s.shape[1]) / SR; b = t / BEAT
    end = 46.0; g = np.where(b < end, 1, np.clip(1 - (b - end) / .10, 0, 1)); s = s * g   # the song's own stop is the end of the film
    fc = np.interp(b, [0, 1.5, 6.2, 6.85, 7.0, 38, 38.02, 39.0, 39.1, 47], [900, 1100, 3600, 1500, 15500, 15500, 15500, 15500, 15500, 15500]); s = lowpass_ride(s, fc)
    s = shelf(shelf(s, 95, 1.5, high=False), 2600, 2.5)   # a little warmth, and enough voice in the middle for a phone speaker
    IR = hall(); wet = np.stack([S.fftconvolve(S.sosfilt(S.butter(2, 160, "high", fs=SR, output="sos"), .72 * s[c] + .28 * s[1 - c]), IR[c]) for c in range(2)])[:, :N + int(3 * SR)]
    k = np.interp(np.arange(wet.shape[1]) / SR / BEAT, [0, 6.5, 7.3, 37.9, 38.05, 39.2, 45.9, 46.1, 60], [.62, .62, .36, .36, .52, .36, .36, .60, .60]); dry = np.pad(s, ((0, 0), (0, wet.shape[1] - s.shape[1]))); m = dry * .90 + wet * k
    for q in PARTS:   # breath in: the sound of the coming part, reversed, inside the hall
        i = int(q * BEAT * SR); L = int(1.5 * BEAT * SR); seg = s[:, i:i + L] * np.linspace(1, 0, L) ** 1.5; r = np.stack([S.fftconvolve(seg[c], IR[c])[:L * 2] for c in range(2)])[:, ::-1]; r = S.sosfilt(S.butter(2, [260, 5200], "band", fs=SR, output="sos"), r); e = np.linspace(0, 1, r.shape[1]) ** 2.2; j = max(0, i - r.shape[1]); seg = (r * e)[:, -(i - j):]
        seg = seg * .55 * np.minimum(1, (i - np.arange(j, i)) / (.02 * SR)); w = int(BEAT * SR); r = lambda a: 20 * np.log10(np.sqrt((a[:, -w:] ** 2).mean()) + 1e-9); print('swell before beat %s: %.1f dB under the song' % (q, r(m[:, j:i]) - r(seg))); m[:, j:i] += seg
    tail = m[:, N:N + int(2.4 * SR)] * np.linspace(1, 0, min(int(2.4 * SR), m.shape[1] - N)) ** 1.2; m = m[:, :N]; m[:, :tail.shape[1]] += tail   # the last echo runs on under the first bar: the loop has no edge
    m = S.sosfilt(S.butter(2, 28, "high", fs=SR, output="sos"), m)
    env = np.sqrt(S.sosfiltfilt(S.butter(1, 3.0, fs=SR, output="sos"), (m ** 2).mean(0)).clip(1e-9)); ref = np.sqrt((m ** 2).mean()); m *= np.minimum(1.0, (ref * 1.35 / env) ** .35)[None]   # gentle levelling
    ride = np.interp(np.arange(N) / SR / BEAT, [0, 4, 6.7, 6.98, 8, 14.8, 15, 46, 47], [-6.0, -5.0, -4.0, 1.5, 2.0, 2.0, .3, 0, 0]); m *= 10 ** (ride / 20)   # the first bars keep their distance, so the drums arrive
    os.makedirs(f"{ROOT}/renders/v3", exist_ok=True); out = f"{ROOT}/renders/v3/song.wav"; sf.write(out, m.T / np.abs(m).max() * .5, SR, subtype="PCM_24")
    j = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", out, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr; j = json.loads(j[j.rindex("{"):]); gain = 10 ** ((-14 - float(j["input_i"])) / 20); x = m.T / np.abs(m).max() * .5 * gain
    up = S.resample_poly(np.abs(S.resample_poly(x, 4, 1, axis=0)).max(1), 1, 1); lim = 10 ** (-2.0 / 20); need = np.minimum(1, lim / np.maximum(up.reshape(-1, 4).max(1), 1e-9)); w = int(.006 * SR); from scipy.ndimage import minimum_filter1d, uniform_filter1d
    x *= uniform_filter1d(minimum_filter1d(need, 2 * w + 1), w)[:, None]; sf.write(out, x, SR, subtype="PCM_24"); print("limiter at most %.1f dB, active %.1f %% of the time" % (-20 * np.log10(need.min()), (need < .97).mean() * 100))
    print(subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", out, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr.split("Summary:")[1])
if __name__ == "__main__": main()
