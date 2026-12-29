"""Turn the chosen takes into final dry cue files and the editable cue sheet.
Cuts each take on its real pauses, places the pieces on the timeline in whole frames, and derives lip shapes from the recorded
speech (Whisper word times + the letters of each word). Drop a new WAV over audio/ep01/<cue>.wav to replace a voice; then run
make_cues.py --from-wavs to re-time the lips to it.          -> audio/ep01/*.wav, data/ep01.cues.json"""
import json, os, sys, numpy as np, soundfile as sf, scipy.signal as ss
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")); FPS, SR = 24, 48000
T = json.load(open(f"{ROOT}/data/takes.json"))
# cue: speaker (mouth track), take, exact text, direction, pieces [(t0, t1, start frame)], captions [(start, end, text, keyword)], shot action, prop state, sfx
C = json.load(open(f"{ROOT}/data/ep01.script.json"))["cues"]
VOW = {"अ": "A", "आ": "AA", "इ": "E", "ई": "E", "उ": "U", "ऊ": "U", "ए": "E", "ऐ": "E", "ओ": "O", "औ": "O", "ा": "AA", "ि": "E", "ी": "E", "ु": "U", "ू": "U", "े": "E", "ै": "E", "ो": "O", "ौ": "O", "ॉ": "O", "ऑ": "O", "ृ": "R"}
LONG = set("आईऊएऐओऔाीूेैोौॉऑ"); CON = {**{c: "M" for c in "पफबभम"}, **{c: "L" for c in "तथदधनलटठडढणळ"}, **{c: "S" for c in "सशषचछजझज़"}, **{c: "K" for c in "कखगघङहय"}, **{c: "R" for c in "रड़ढ़"}, "व": "F"}
def lips(word):
    w = [c for c in word if "\u0900" <= c <= "\u097F"]; out = []; i = 0
    while i < len(w):
        c = w[i]; nx = w[i + 1] if i + 1 < len(w) else ""
        if c in VOW: out.append((VOW[c], 2.1 if c in LONG else 1.3))
        elif c in CON or c in "ज़फ़ड़ढ़":
            out.append(("F" if c == "फ़" or (c == "फ" and nx == "़") else CON.get(c, "K"), 0.9)); j = i + 1
            if j < len(w) and w[j] == "़": j += 1
            f = w[j] if j < len(w) else ""
            if f not in VOW and f != "्" and j < len(w): out.append(("A", 1.0)) # inherent vowel, silent at the end of a word
            i = j - 1
        i += 1
    return out or [("X", 1)]
def clean(x, sr):
    x = ss.sosfiltfilt(ss.butter(2, 75, "hp", fs=sr, output="sos"), x); return ss.resample_poly(x, SR, sr) if sr != SR else x
def env(x, n):
    h = SR // FPS; e = np.array([np.sqrt(np.mean(x[i * h:(i + 1) * h] ** 2) + 1e-9) for i in range(n)]); return np.clip(e / (np.percentile(e, 92) + 1e-6), 0, 1)
os.makedirs(f"{ROOT}/audio/ep01", exist_ok=True); out = []
for c in C:
    x, sr = sf.read(f"{ROOT}/audio/takes/{c['take']}.wav"); x = clean(x, sr); words = T.get(c["take"], {}).get("words") or c.get("words"); words = c.get("words") or words
    F0 = c["pieces"][0][2]; end = max(f + (b - a) * FPS for a, b, f in c["pieces"]); n = int(np.ceil(end - F0)) + 1; y = np.zeros(int(n / FPS * SR) + SR // 10); vis = [[0, "X"]]
    for a, b, f in c["pieces"]:
        p = x[int(a * SR):int(b * SR)].copy(); k = int(0.008 * SR); r = int(c.get("release", 0.03) * SR); p[:k] *= np.linspace(0, 1, k); p[-r:] *= np.linspace(1, 0, r) ** 1.4; o = int((f - F0) / FPS * SR); y[o:o + len(p)] += p
        L = []
        for w, s, e, *_ in words:
            s, e = max(s, a), min(e, b)
            if e - s < 0.04: continue
            q = lips(w); tot = sum(z for _, z in q); t = s
            for v, z in q: d = (e - s) * z / tot; L.append((f - F0 + (t - a) * FPS, v)); t += d
            L.append((f - F0 + (e - a) * FPS, None))
        for i, (t, v) in enumerate(L):
            if v is None and i + 1 < len(L) and L[i + 1][0] - t < 2.2: continue # words that run together keep the mouth going
            vis.append([round(t, 1), v or "X"])
    y *= 10 ** (-20 / 20) / (np.sqrt(np.mean(y[np.abs(y) > 0.01] ** 2)) + 1e-9); pk = np.abs(y).max(); y = np.tanh(y / 0.9) * 0.9 if pk > 0.9 else y
    sf.write(f"{ROOT}/audio/ep01/{c['id']}.wav", y.astype("float32"), SR, subtype="PCM_24"); e = env(y, n)
    V = [] # one shape per frame at most; silence closes the mouth
    for t, v in sorted(vis, key=lambda q: q[0]):
        g = int(round(t)); m = [t, v]
        if g < n and e[min(g, n - 1)] < 0.05 and v != "M": v = "X"
        if V and V[-1][0] == g: V[-1] = [g, v] if V[-1][1] != "M" else V[-1]
        elif not V or V[-1][1] != v: V.append([g, v])
    # word times are only good to a few hundredths: where the voice is plainly sounding, the mouth may not rest
    seq = []; cur = "X"; it = iter(V + [[10 ** 6, "X"]]); nxt = next(it)
    for g in range(n):
        while nxt[0] <= g: cur = nxt[1]; nxt = next(it)
        seq.append(cur)
    for g in range(n):
        if seq[g] == "X" and e[g] > 0.3: b = [q for q in seq[g + 1:g + 5] if q != "X"]; f_ = [q for q in seq[max(0, g - 4):g][::-1] if q != "X"]; seq[g] = (b or f_ or ["A"])[0] if (b or f_ or ["A"])[0] != "M" else "A"
    V = [[g, v] for g, v in enumerate(seq) if g == 0 or seq[g - 1] != v]
    out.append({"id": c["id"], "speaker": c["speaker"], "text": c["text"], "direction": c["direction"], "startFrame": F0, "endFrame": F0 + n - 1, "wav": f"audio/ep01/{c['id']}.wav", "take": c["take"], "voice": "synthetic (Chatterbox Multilingual, from synthetic Kokoro-derived references)", "shotAction": c["shotAction"], "props": c["props"], "sfx": c["sfx"], "captions": c["captions"], "visemes": V, "env": [round(float(q), 2) for q in e]})
    print(c["id"], F0, F0 + n - 1, "gap to next" if False else "", " ".join(v for _, v in V)[:110])
json.dump({"episode": "01", "title": "अपनी मैयत में प्लस वन", "composition": "Flex01", "fps": FPS, "frames": 1344, "cues": out}, open(f"{ROOT}/data/ep01.cues.json", "w"), ensure_ascii=False, indent=1)
for a, b in zip(out, out[1:]):
    if a["endFrame"] >= b["startFrame"]: print("OVERLAP", a["id"], b["id"])
