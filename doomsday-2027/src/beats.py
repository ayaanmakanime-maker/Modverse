"""Your song -> data/beat_map.json: tempo, beats, bar starts, kicks, snares, pauses, energy; then the 64 beats with the best arc for this film.
   python src/beats.py assets/audio/song.mp3 [start_seconds]        then: timeline.py, comp.py, sound.py, and mux with --music (see README)"""
import sys, os, json, numpy as np, librosa
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def main(p, start=None):
    y, sr = librosa.load(p, sr=22050, mono=True); hop = 256; S = np.abs(librosa.stft(y, n_fft=2048, hop_length=hop)); f = librosa.fft_frequencies(sr=sr); band = lambda a, b: librosa.onset.onset_strength(S=librosa.amplitude_to_db(S[(f >= a) & (f < b)] + 1e-6), sr=sr, hop_length=hop); on, kick, snare = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop), band(30, 120), band(1500, 6000); tempo, bf = librosa.beat.beat_track(onset_envelope=on, sr=sr, hop_length=hop, trim=False); bt = librosa.frames_to_time(bf, sr=sr, hop_length=hop); rms = librosa.feature.rms(S=S, frame_length=2048)[0]; T = lambda e, k: [round(float(t), 4) for t in librosa.frames_to_time(librosa.util.peak_pick(e / e.max(), pre_max=5, post_max=5, pre_avg=20, post_avg=20, delta=k, wait=8), sr=sr, hop_length=hop)]
    if len(bt) < 66: raise SystemExit("needs at least 65 beats of music")
    v = lambda e: np.array([e[max(0, b - 2):b + 3].max() for b in bf]); kb = v(kick); ph = int(np.argmax([kb[i::4].mean() for i in range(4)])); e = np.array([rms[a:b].mean() if b > a else 0 for a, b in zip(bf, np.append(bf[1:], len(rms)))]); e = e / e.max(); arc = np.interp(np.arange(64), [0, 4, 12, 24, 32, 44, 50, 52, 64], [1, .8, 1, .9, 1, .8, .5, .9, .8]); best = None
    for i in range(ph, len(bt) - 64, 4):
        sc = np.corrcoef(e[i:i + 64], arc)[0, 1] + .4 * e[i:i + 64].mean() if start is None else -abs(bt[i] - start)
        if best is None or sc > best[0]: best = (sc, i)
    i = best[1]; t0 = float(bt[i]); b = [round(float(q - t0), 5) for q in bt[i:i + 65]]; w = b[-1]; cut = lambda L: [round(q - t0, 4) for q in L if t0 <= q <= t0 + w]; q = rms / rms.max(); tm = librosa.frames_to_time(np.arange(len(q)), sr=sr, hop_length=hop); pauses = []; k = None
    for t, x in zip(tm, q):
        if x < .10 and k is None: k = t
        if x >= .10 and k is not None: (t - k > .12) and pauses.append([round(float(k), 3), round(float(t), 3)]); k = None
    json.dump(dict(source="analysed from " + os.path.basename(p), bpm=round(float(np.atleast_1d(tempo)[0]), 2), meter=4, section_start=round(t0, 4), section_length=round(w, 3), beats=b, downbeats=b[::4], kicks=cut(T(kick, .10)), snares=cut(T(snare, .12)), accents=cut(T(on, .22)), pauses_in_song=pauses, energy_per_beat=[round(float(z), 3) for z in e[i:i + 64]]), open(f"{ROOT}/data/beat_map.json", "w"), indent=1); print(f"{float(np.atleast_1d(tempo)[0]):.1f} BPM, section from {t0:.2f} s, {w:.2f} s long, {'OK' if 34 <= w <= 41 else 'outside 35-40 s: say so and adjust the cut'}")
if __name__ == "__main__": main(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else None)
