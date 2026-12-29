"""Turn the chosen takes into final dry cue files and the editable cue sheet.
data/ep01.script.json says which take is used, which seconds of it, and where it starts (shot, frame inside the shot); data/ep01.shots.json
gives every shot its length. Lip shapes come from the recorded speech (Whisper word times + the letters of each word).
Drop a new WAV over audio/ep01/<cue>.wav to replace a voice, then re-run the mix.   -> audio/ep01/*.wav, data/ep01.cues.json"""
import json, os, numpy as np, soundfile as sf, scipy.signal as ss
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")); FPS, SR = 24, 48000
T = json.load(open(f"{ROOT}/data/takes.json")); SC = json.load(open(f"{ROOT}/data/ep01.script.json")); SH = json.load(open(f"{ROOT}/data/ep01.shots.json")); at = 0; START = {}
for s in SH["shots"]: START[s["id"]] = s["from"] = at; at += s["frames"]
SH["frames"] = NF = at; json.dump(SH, open(f"{ROOT}/data/ep01.shots.json", "w"), ensure_ascii=False, indent=1)
FR = lambda p: START[f"E01_{p[0]:02d}"] + p[1]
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
def level(y, db): y = y * 10 ** (db / 20) / (np.sqrt(np.mean(y[np.abs(y) > 0.01] ** 2)) + 1e-9); return np.tanh(y / 0.9) * 0.9 if np.abs(y).max() > 0.9 else y
for c in SC["cues"]:
    P = [dict(q, f=FR(q["at"])) for q in c["parts"]]; F0 = P[0]["f"]; n = int(np.ceil(max(q["f"] + (q["b"] - q["a"]) * FPS for q in P) - F0)) + 1; y = np.zeros(int(n / FPS * SR) + SR // 10); vis = [[0, "X"]]
    for q in P:
        x, sr = sf.read(f"{ROOT}/audio/takes/{q['take']}.wav"); x = clean(x, sr); a, b, f = q["a"], q["b"], q["f"]; p = level(x, -20 + q.get("db", 0))[int(a * SR):int(b * SR)].copy(); k = int(0.008 * SR); r = int(q.get("release", 0.05) * SR); p[:k] *= np.linspace(0, 1, k); p[-r:] *= np.linspace(1, 0, r) ** 1.4; o = int((f - F0) / FPS * SR); y[o:o + len(p)] += p[:len(y) - o]
        if c.get("effort"): continue
        L = []; words = q.get("words") or T.get(q["take"], {}).get("words") or []
        for w, s, e, *_ in words:
            s, e = max(s, a), min(e, b)
            if e - s < 0.04: continue
            z = lips(w); tot = sum(v for _, v in z); t = s
            for v, h in z: d = (e - s) * h / tot; L.append((f - F0 + (t - a) * FPS, v)); t += d
            L.append((f - F0 + (e - a) * FPS, None))
        for i, (t, v) in enumerate(L):
            if v is None and i + 1 < len(L) and L[i + 1][0] - t < 2.2: continue # words that run together keep the mouth going
            vis.append([round(t, 1), v or "X"])
    sf.write(f"{ROOT}/audio/ep01/{c['id']}.wav", y.astype("float32"), SR, subtype="PCM_24"); e = env(y, n)
    row = {"id": c["id"], "speaker": c["speaker"], "text": c["text"], "direction": c["direction"], "startFrame": F0, "endFrame": F0 + n - 1, "wav": f"audio/ep01/{c['id']}.wav", "take": "+".join(dict.fromkeys(q["take"] for q in P)), "voice": "synthetic: an invented speaker, VoxCPM2 (Apache 2.0)", "room": c.get("room", "hall"), "db": c.get("db", 0), "shotAction": c.get("shotAction", ""), "props": c.get("props", ""), "captions": []}
    if c.get("effort"): row["effort"] = True; out.append(row); print(c["id"], F0, F0 + n - 1); continue
    V = [] # one shape per frame at most; silence closes the mouth
    for t, v in sorted(vis, key=lambda q: q[0]):
        g = int(round(t))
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
    row["visemes"] = [[g, v] for g, v in enumerate(seq) if g == 0 or seq[g - 1] != v]; row["env"] = [round(float(q), 2) for q in e]
    # a caption starts with its first word: [part, seconds into the take]. It stays until the next one, or a moment after the voice.
    K = [round(P[q["on"][0]]["f"] + (q["on"][1] - P[q["on"][0]]["a"]) * FPS) for q in c["captions"]]; ends = [round(q["f"] + (q["b"] - q["a"]) * FPS) for q in P]
    for i, q in enumerate(c["captions"]):
        j = q["on"][0]; last = i + 1 == len(K) or c["captions"][i + 1]["on"][0] != j; to = ends[j] + q.get("hold", 8) if last else K[i + 1]; to = min(to, K[i + 1]) if i + 1 < len(K) else to
        row["captions"].append({"from": K[i], "to": min(to, NF), "text": q["text"], "key": q["key"], **({"y": q["y"]} if "y" in q else {})})
    out.append(row); print(c["id"], F0, F0 + n - 1, " ".join(v for _, v in row["visemes"])[:100], [(q["from"], q["to"]) for q in row["captions"]])
sounds = [[FR(q[:2]), q[2], q[3] if len(q) > 3 else 0] for q in SC["sounds"]]
json.dump({"episode": "01", "title": "अपनी मैयत में प्लस वन", "composition": "Flex01", "fps": FPS, "frames": NF, "starts": START, "sounds": sounds, "cues": out}, open(f"{ROOT}/data/ep01.cues.json", "w"), ensure_ascii=False, indent=1)
W = sorted([q for q in out if not q.get("effort")], key=lambda q: q["startFrame"])
for a, b in zip(W, W[1:]):
    if a["endFrame"] >= b["startFrame"]: print("OVERLAP", a["id"], b["id"])
caps = sorted([q for c in out for q in c["captions"]], key=lambda q: q["from"])
for a, b in zip(caps, caps[1:]):
    if a["to"] > b["from"]: print("CAPTION OVERLAP", a, b)
print("frames", NF, "=", NF / FPS, "s")
