"""python src/mix.py sfx|beat|song   -> renders/mix_<mode>.wav      sfx: effects and tones; beat: original beat + effects; song: the supplied song + effects, no tones (they would fight its key)"""
import sys; from sound_lib import *; import timeline as TL
G = dict(sfx=(1.0, 1.0, 0.0), beat=(.60, .0, 1.0), song=(.55, .0, 1.05))
def main(m):
    rd = lambda n: sf.read(f"{ROOT}/output/stems/{n}.wav")[0]; fx, tn = rd("SFX"), rd("TONES"); a, b, c = G[m]; h = int(TL.sec(52) * SR); x = fx * a + tn * b
    if m == "beat": x[h:] += tn[h:] * .55
    if c: # the song leads: effects lose their floor where it has its own, and it steps back for the big blows
        mu = rd("MUSIC"); lo = np.stack([bq(x[:, q], None, 110) for q in (0, 1)], 1); on = np.clip(follow(np.abs(mu).max(1), np.exp(-1 / (.2 * SR))) * 3, 0, 1)[:, None]; x = x - lo * .55 * on; r = lambda z: np.sqrt(np.mean(z[int(TL.sec(12) * SR):int(TL.sec(22) * SR)] ** 2)) + 1e-9; mu = mu * (r(fx) / r(mu)) * 1.28 * c; e = np.clip(follow(np.abs(fx).max(1), np.exp(-1 / (.12 * SR))), 0, 1); x = x + mu * (1 - .38 * e ** 1.5)[:, None]
    i, j = int(TL.sec(50) * SR), int(TL.sec(52) * SR); y, l = master(x); tp = 20 * np.log10(np.abs(resample_poly(y, 8, 1, axis=0)).max()); sf.write(f"{ROOT}/renders/mix_{m}.wav", y, SR, subtype="PCM_24"); print(m, f"{len(y) / SR:.3f} s {l:.2f} LUFS, true peak {tp:.2f} dBTP, black {20 * np.log10(np.sqrt((y[i:i + int(.18 * SR)] ** 2).mean()) + 1e-9):.0f} dB")
if __name__ == "__main__": [main(m) for m in sys.argv[1:]]
