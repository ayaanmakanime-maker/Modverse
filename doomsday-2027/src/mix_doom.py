"""python src/mix_doom.py sfx|song   -> renders/mix_<mode>.wav at -14 LUFS, true peak under -1 dBTP.   song: the supplied song leads, effects under it;  sfx: effects, clock and drones alone"""
import sys, pyloudnorm as pyln; from sound_lib import *; import timeline as TL
def main(m):
    rd = lambda n: sf.read(f"{ROOT}/output/stems/{n}.wav")[0]; fx, ck, tn = rd("SFX"), rd("CLOCK"), rd("TONES"); M = pyln.Meter(SR); L = lambda z, v: z * 10 ** ((v - M.integrated_loudness(z)) / 20); at = lambda b: int(TL.sec(b) * SR); N = len(fx)
    if m == "sfx": x = fx + ck * 1.7 + tn * 1.6; y, l = master(x, ceil=-2.6)   # bare hits overshoot more when they are packed as AAC
    else:
        mu = L(rd("MUSIC"), -14.0); on = np.clip(follow(np.abs(mu).max(1), np.exp(-1 / (.22 * SR))) * 3, 0, 1)[:, None]; e = fx + ck * np.interp(np.arange(N) / SR, [0, TL.sec(4), TL.sec(4.1), TL.sec(39.9), TL.sec(40), TL.sec(58)], [1.0, 1.0, .25, .25, 1.0, 1.0])[:, None]
        lo = np.stack([bq(e[:, c], None, 105) for c in (0, 1)], 1); hi = np.stack([bq(e[:, c], 1500, None, 1) for c in (0, 1)], 1); e = L(e - lo * .55 * on + hi * .20, -21.5); d = np.clip(follow(np.abs(e).max(1), np.exp(-1 / (.10 * SR))) * 1.6, 0, 1); x = mu * (1 - .34 * d ** 1.6)[:, None] + e; y, l = master(x, phone=False)
    i, j = at(TL.BLACK[0]) + 200, at(45.9); tp = 20 * np.log10(np.abs(resample_poly(y, 8, 1, axis=0)).max()); sf.write(f"{ROOT}/renders/mix_{m}.wav", y, SR, subtype="PCM_24"); print(m, f"{len(y) / SR:.3f} s, {l:.2f} LUFS, true peak {tp:.2f} dBTP, first second of the black {20 * np.log10(np.sqrt((y[i:j] ** 2).mean()) + 1e-9):.0f} dB")
if __name__ == "__main__": [main(m) for m in sys.argv[1:]]
