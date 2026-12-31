"""Cuts and bends a song to the film, as listed in data/remix.json: plays, half speed, backwards, tape stop, stutters, filter sweeps, mutes, reverb throws. The song's own beats (data/beat_map.json)
are laid on the film's beats, so every cut stays on the grid.   python src/remix.py assets/audio/song.mp3      -> output/stems/MUSIC.wav   (the source file is only read)"""
import sys, librosa; from sound_lib import *; import timeline as TL
def main(p):
    J = json.load(open(f"{ROOT}/data/remix.json")); bm = json.load(open(TL.BM)); x, _ = librosa.load(p, sr=SR, mono=False); x = np.stack([x, x], 1) if x.ndim == 1 else x.T; sec = TL.sec; N = int(round(sec(TL.BEATS) * SR)); s0 = bm.get("section_start", 0.0); song = lambda b: s0 + sec(b) if b <= TL.BEATS else s0 + sec(TL.BEATS) + (b - TL.BEATS) * (sec(1) - sec(0)); out = np.zeros((N, 2)); XF = int(.004 * SR); ix = np.arange(len(x))
    def lay(a, b, pos):
        i, j = int(sec(a) * SR), min(N, int(sec(b) * SR)); m = j - i; q = np.clip(pos(np.arange(m) / SR), 0, (len(x) - 2) / SR) * SR; y = np.stack([np.interp(q, ix, x[:, c]) for c in (0, 1)], 1); e = np.ones(m); k = min(XF, m // 4); e[:k] = np.linspace(0, 1, k); e[-k:] = np.linspace(1, 0, k); out[i:j] = out[i:j] * (1 - e)[:, None] + y * e[:, None]
    for s in J["play"]:
        t0 = song(s["src"]); v = s["speed"]; L = sec(s["b"]) - sec(s["a"])
        lay(s["a"], s["b"], (lambda t, t0=t0, L=L: t0 + t - t * t / (2 * L)) if v == "stop" else (lambda t, t0=t0, v=v: t0 + t * v))
    for s in J["stutter"]:
        for k in range(s["times"]): t0 = song(s["at"]); lay(s["at"] + k * s["slice"], s["at"] + (k + 1) * s["slice"], lambda t, t0=t0: t0 + t)
    bank = [(f, np.stack([bq(out[:, c], None, f) for c in (0, 1)], 1)) for f in (260, 700, 1500, 3200, 7000)] + [(16000, out)]; t = np.arange(N) / SR; hz = np.full(N, 16000.0)
    for s in J["sweep"]: a, b = sec(s["a"]), sec(s["b"]); m = (t >= a) & (t < b); hz[m] = s["hz0"] * (s["hz1"] / s["hz0"]) ** ((t[m] - a) / (b - a))
    pos = np.interp(np.log(hz), [np.log(f) for f, _ in bank], np.arange(len(bank))); y = np.zeros_like(out)
    for k, (_, z) in enumerate(bank): w = np.clip(1 - np.abs(pos - k), 0, 1); y += z * w[:, None]
    g = np.interp(t, [sec(b) for b, _ in J["gain"]], [v for _, v in J["gain"]]); wet = np.zeros(N)
    for a, b in J["mute"]: i, j = int(sec(a) * SR), int(sec(b) * SR); r = int(.006 * SR); g[i:j] = 0; g[max(0, i - r):i] *= np.linspace(1, 0, min(r, i)) if i else 1
    y *= g[:, None]
    for s in J["throw"]: wet[int(sec(s["at"]) * SR):int(sec(s["at"] + s["len"]) * SR)] = s["wet"]
    for s in J["wash"]: wet[int(sec(s["a"]) * SR):int(sec(s["b"]) * SR)] = s["wet"]
    rv = np.stack([fftconvolve(y[:, c] * wet, ir(3.2, 4800, 9)[:, c])[:N] for c in (0, 1)], 1); y = y + rv * .85; i, j = int(sec(50) * SR), int(sec(52) * SR); y[i:j] = 0; y[-int(.02 * SR):] *= np.linspace(1, 0, int(.02 * SR))[:, None]; os.makedirs(f"{ROOT}/output/stems", exist_ok=True); sf.write(f"{ROOT}/output/stems/MUSIC.wav", np.clip(y / max(1, np.abs(y).max() / .95), -1, 1), SR, subtype="PCM_24"); print("MUSIC.wav", round(N / SR, 3), "s from", os.path.basename(p))
if __name__ == "__main__": main(sys.argv[1])
