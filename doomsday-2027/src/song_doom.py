"""The supplied song under the Doom cut: one continuous stretch at its natural speed and pitch (nothing is re-sung, re-ordered or stretched), with a few edits of the kind a DJ would make:
echo thrown into the song's own two pauses, a tape stop as the fist closes, real silence at midnight, bass held back for a beat before the big drops, and a closing filter that hides the loop.
python src/song_doom.py assets/audio/ALL_CAPS.mp3   -> output/stems/MUSIC.wav   (the source file is only read)"""
import sys, librosa, pyloudnorm as pyln; from sound_lib import *; import timeline as TL
def main(p):
    bm = json.load(open(TL.BM)); sec = TL.sec; N = int(round(sec(TL.BEATS) * SR)); x, _ = librosa.load(p, sr=SR, mono=False); x = np.stack([x, x], 1) if x.ndim == 1 else x.T; i0 = int(round(bm["section_start"] * SR)); y = x[i0:i0 + N].copy(); t = np.arange(N) / SR; at = lambda b: int(round(sec(b) * SR))
    y *= 10 ** ((-14 - pyln.Meter(SR).integrated_loudness(y)) / 20); y = y + .30 * np.stack([bq(y[:, c], 38, 95) for c in (0, 1)], 1)   # a little more weight under the kick
    # tape stop: from the "1" to the black the turntable runs down
    a, b = at(44.40), at(TL.BLACK[0]); m = b - a; q = np.arange(m) / m; pos = a + np.cumsum(np.clip(1 - .93 * q ** 1.25, .05, 1)); y[a:b] = np.stack([np.interp(pos, np.arange(N), y[:, c]) for c in (0, 1)], 1) * (1 - .35 * q ** 3)[:, None]
    # filters: (beat, low cut Hz, high cut Hz)
    K = [(0, 20, 18000), (32.95, 20, 18000), (33.2, 20, 750), (33.7, 20, 900), (33.98, 20, 18000), (38.4, 20, 18000), (38.7, 60, 18000), (39.85, 330, 18000), (39.97, 20, 18000), (57.30, 20, 18000), (57.95, 160, 700), (58, 160, 700)]; hz = np.exp(np.interp(t, [sec(k[0]) for k in K], [np.log(k[2]) for k in K])); lo = np.exp(np.interp(t, [sec(k[0]) for k in K], [np.log(k[1]) for k in K]))
    def bank(z, fs, make, h):
        L = [make(z, f) for f in fs]; p = np.interp(np.log(h), np.log(fs), np.arange(len(fs))); o = np.zeros_like(z)
        for k, v in enumerate(L): o += v * np.clip(1 - np.abs(p - k), 0, 1)[:, None]
        return o
    y = bank(y, [600, 900, 1500, 3000, 7000, 18000], lambda z, f: z if f > 17000 else np.stack([bq(z[:, c], None, f) for c in (0, 1)], 1), hz); y = bank(y, [20, 60, 120, 220, 340], lambda z, f: z if f < 21 else np.stack([bq(z[:, c], f, None) for c in (0, 1)], 1), lo)
    # echoes in the song's own pauses, cut off by its return
    ec = np.zeros_like(y); d = int(.5 * (sec(1) - sec(0)) * SR)
    for b0, b1, b2 in ((18.05, 18.60, 20.0), (26.50, 27.0, 28.0)):
        s = y[at(b0):at(b1)].copy(); r = int(.02 * SR); s[:r] *= np.linspace(0, 1, r)[:, None]; s[-r:] *= np.linspace(1, 0, r)[:, None]; s = np.stack([bq(s[:, c], 260, 3400) for c in (0, 1)], 1); g = .50
        for k in range(1, 7):
            j = at(b0) + k * d; e = min(j + len(s), at(b2) - int(.01 * SR))
            if e > j: w = np.array([1.0, .35]) if k % 2 else np.array([.35, 1.0]); ec[j:e] += s[:e - j] * g * w
            g *= .62
    m0 = np.ones(N)
    for b0, b2 in ((18.60, 20.0), (27.0, 28.0)): m0[at(b0) - int(.004 * SR):at(b2) - int(.012 * SR)] = np.nan
    y = y + ec * np.where(np.isnan(m0), 1, 0)[:, None]
    # midnight: digital silence from the black to the song's own return
    g = np.ones(N); a, b = at(TL.BLACK[0]), int(round(32.864 * SR)); r = int(.006 * SR); g[a:b] = 0; g[a - r:a] = np.linspace(1, 0, r); g[b:b + r] = np.linspace(0, 1, r); r = int(.004 * SR); g[:r] *= np.linspace(0, 1, r); r = int(.012 * SR); g[-r:] *= np.linspace(1, 0, r); y *= g[:, None]
    os.makedirs(f"{ROOT}/output/stems", exist_ok=True); k = min(1, .97 / np.abs(y).max()); sf.write(f"{ROOT}/output/stems/MUSIC.wav", y * k, SR, subtype="PCM_24"); print("MUSIC.wav", round(N / SR, 3), "s, from", bm["section_start"], "s of", os.path.basename(p), "peak", round(20 * np.log10(np.abs(y * k).max()), 1), "dB")
if __name__ == "__main__": main(sys.argv[1])
