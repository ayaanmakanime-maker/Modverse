"""Puts the chosen takes of version 2 on the film's time axis. usage: timing2.py [--draft]   -> v2/scripts/timing.json and v2/exports/NEXUS_NARRATION_V2.wav
GAP is the silence after a line: part of the acting, and the place for the sound before a big reveal."""
import json, os, sys, numpy as np; H = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
START = 2.42
GAP = dict(N01=.30, N02=.16, N03=.08, N04=.34, N05=.26, N06a=.12, N06b=.16, N07=.36, N08a=.10, N08b=.14, N08c=.42, N09a=.22, N09b=.38, N10a=.10, N10b=.32, N11=.52, N12a=.14, N12b=.36, N13=.20, N14a=.12, N14b=.26, N15=.50, N16=.36, N17=.25, N18=.26, N19=.26, N20a=.20, N20b=.58, N21=.42, N22=.50, N23=.50, N24=.62, N25a=.26, N25b=.52, N26=.52, N27=1.25, N28=.62, N29=1.30)
DUR = dict(N01=2.0, N02=2.4, N03=2.5, N04=2.2, N05=5.6, N06a=5.0, N06b=3.2, N07=3.3, N08a=2.9, N08b=3.9, N08c=2.9, N09a=5.0, N09b=4.0, N10a=6.4, N10b=4.6, N11=5.0, N12a=3.0, N12b=3.0, N13=4.3, N14a=3.0, N14b=3.0, N15=6.0, N16=4.6, N17=3.2, N18=7.8, N19=4.2, N20a=6.4, N20b=3.3, N21=2.8, N22=2.8, N23=3.7, N24=6.0, N25a=5.8, N25b=3.0, N26=5.4, N27=2.7, N28=1.7, N29=2.5)
def words_of(s): return [w for w in s.replace("...", " ").split() if any(c.isalnum() for c in w)]
if __name__ == "__main__":
    draft = "--draft" in sys.argv; S = json.load(open(H + "/scripts/script.json")); C = {} if draft else json.load(open(H + "/narration/chosen.json")); t = START; out, audio = [], []
    for l in S["lines"]:
        i = l["id"]; c = C.get(i)
        if c: import soundfile as sf; f = H + "/narration/" + c["path"]; a, sr = sf.read(f if os.path.exists(f) else f[:-4] + ".flac"); d = len(a) / sr; W = [(w, t + b, t + e) for w, b, e in c["words"]]; audio.append((t, a, sr))
        else: d = DUR[i]; ws = words_of(l["text"]); k = np.array([len(w) + 2.2 + (4 if w[-1] in ".,?!" else 0) for w in ws], float); e = np.cumsum(k) / k.sum() * (d - .12); b = np.r_[0, e[:-1]]; W = [(w, t + float(x) + .04, t + float(y)) for w, x, y in zip(ws, b, e)]
        out.append(dict(id=i, chapter=l["chapter"], text=l["text"], t0=round(t, 3), t1=round(t + d, 3), words=[(w, round(a, 3), round(b, 3)) for w, a, b in W])); t += d + GAP[i]
    T = dict(draft=draft, end=round(t, 3), lines=out); json.dump(T, open(H + "/scripts/timing.json", "w"), indent=1, ensure_ascii=False); print("end", round(t, 2), "draft" if draft else ""); print(" | ".join(f"{o['id']} {o['t0']}-{o['t1']}" for o in out))
    if audio:
        import soundfile as sf; sr = audio[0][2]; y = np.zeros(int((t + .2) * sr))
        for a, x, _ in audio: k = int(a * sr); y[k:k + len(x)] += x
        os.makedirs(H + "/exports", exist_ok=True); sf.write(H + "/exports/NEXUS_NARRATION_V2.wav", y, sr, subtype="PCM_24"); e = np.sqrt(np.convolve(y * y, np.ones(int(sr * .03)) / int(sr * .03), "same"))[::sr // 30][: int(t * 30)]; e = np.clip(e / np.percentile(e[e > .01], 92), 0, 1); np.save(H + "/scripts/loud.npy", e.astype(np.float32))
