"""Final mix of version 2: the same desk as version 1 (audio/mix.py: voice first, music and effects make room for every word, -14 LUFS), fed with the new stems.
usage: mix2.py [out.wav]   needs v2/audio/stems/*.wav and v2/exports/NEXUS_NARRATION_V2.wav; prints loudness, peaks and how far the voice stands above the rest on a phone. run with .venv-nx"""
import cue2; from cue2 import V2
import os, sys, subprocess, re, numpy as np
os.environ["STEMS"] = V2 + "/audio/stems"; os.environ["NARRATION"] = os.environ.get("NARRATION", V2 + "/exports/NEXUS_NARRATION_V2.wav")
import mix; from words import W, E; from cues import T0; from clockwork import GRAB; from cues import SNAP
mix.LEVEL.update(dict(drums=-1.0, bass=-2.0, harmony=3.0, melody=1.5, fx=1.0, amb=-.5))
def main(out=None):
    out = out or V2 + "/audio/master.wav"; z = mix.main(out); SR, m = mix.SR, mix.m_; END = len(z) / SR
    S = [("countdown", 0, GRAB), ("his apology", GRAB + .5, T0["S03"]), ("title", T0["S03"], T0["S05"]), ("world", T0["S05"], T0["S09"]), ("future", T0["S09"], T0["S12"]), ("internet", T0["S12"], T0["S17"]), ("India", T0["S17"], T0["S21"]), ("quiet", T0["S21"], T0["S26"]), ("months", T0["S26"], SNAP), ("midnight", SNAP, END)]
    print("loudness of the parts (LUFS):", "  ".join(f"{n} {m.integrated_loudness(z[int(a * SR):int(b * SR)]):.1f}" for n, a, b in S))
    i, j = int(.05 * SR), int((END - .08) * SR); print("loop: level of the first and the last 50 ms (dB)", round(20 * np.log10(np.sqrt((z[:i] ** 2).mean()) + 1e-9), 1), round(20 * np.log10(np.sqrt((z[j:j + i] ** 2).mean()) + 1e-9), 1)); return z
if __name__ == "__main__": main(*sys.argv[1:])
