"""Puts the chosen takes on the film's time axis. usage: timing.py [--draft]   -> scripts/timing.json (lines and words with film times) and exports/NEXUS_NARRATION.wav
Pauses are part of the acting: GAP holds the silence after every line; TEMPO speeds a line up a little without changing its pitch."""
import json, os, sys, numpy as np; R = os.path.abspath(os.path.join(os.path.dirname(__file__), "..")); sys.path.insert(0, R + "/engine")
START = 3.20                                                                                     # the crowd counts, time stops, half a second of silence
GAP = dict(N01=.50, N02=.30, N03=.15, N04=2.05, N05=.25, N06=.18, N07=.30, N08=.35, N09=.30, N10=.20, N11=.35, N12=.30, N13=.22, N14=.22, N15=.45, N16=.35, N17=.25, N18=.28, N19=.28, N20=.55, N21=.45, N22=.60, N23=.60, N24=.75, N25=.60, N26=.55, N27=1.55, N28=.75, N29=1.30)
def words_of(say): return [w for w in say.replace("...", " ").split() if any(c.isalnum() for c in w)]
if __name__ == "__main__":
    draft = "--draft" in sys.argv; S = json.load(open(R + "/scripts/nexus_2026.json")); L = [l for l in S["lines"] if "say" in l]; C = {} if draft else json.load(open(R + "/narration/chosen.json")); DUR = dict(N01=2.08, N02=3.36, N03=4.96, N04=2.72, N05=6.24, N06=8.16, N07=3.52, N08=10.40, N09=10.72, N10=11.04, N11=5.12, N12=6.56, N13=4.64, N14=6.2, N15=6.24, N16=4.64, N17=3.68, N18=8.64, N19=4.64, N20=9.76, N21=3.2, N22=3.0, N23=4.2, N24=5.6, N25=9.6, N26=5.6, N27=2.9, N28=1.7, N29=2.9)
    t = START; out = []; import soundfile as sf; audio = []
    for l in L:
        i = l["id"]; c = C.get(i); say = l["say"][0] if isinstance(l["say"], list) else l["say"]
        if c: x = c["path"]; a, sr = sf.read(R + "/narration/" + x); a = a if a.ndim == 1 else a.mean(1); d = len(a) / sr; W = [(w, t + b, t + e) for w, b, e in c["words"]]; audio.append((t, a, sr))
        else: d = DUR[i]; ws = words_of(l["text"]); k = np.array([len(w) + 2.2 + (4 if w[-1] in ".,?!" else 0) for w in ws], float); e = np.cumsum(k) / k.sum() * (d - .15); b = np.r_[0, e[:-1]]; W = [(w, t + float(x) + .05, t + float(y)) for w, x, y in zip(ws, b, e)]
        out.append(dict(id=i, chapter=l["chapter"], text=l["text"], t0=round(t, 3), t1=round(t + d, 3), words=[(w, round(a, 3), round(b, 3)) for w, a, b in W])); t += d + GAP[i]
    T = dict(draft=draft, end=round(t, 3), lines=out); json.dump(T, open(R + "/scripts/timing.json", "w"), indent=1, ensure_ascii=False); print("end", round(t, 2), "draft" if draft else "")
    for o in out: print(o["id"], o["t0"], o["t1"], end=" | ")
    if audio:
        sr = audio[0][2]; y = np.zeros(int((t + .2) * sr)); [y.__setitem__(slice(int(a * sr), int(a * sr) + len(x)), y[int(a * sr):int(a * sr) + len(x)] + x) for a, x, _ in audio]; os.makedirs(R + "/exports", exist_ok=True); sf.write(R + "/exports/NEXUS_NARRATION.wav", y, sr, subtype="PCM_24")
