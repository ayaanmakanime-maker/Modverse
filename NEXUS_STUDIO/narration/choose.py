"""Chooses the best take of every line, cleans it and writes narration/chosen.json (words with their times). usage: choose.py [tempo]     run with .venv-nx
Best take: every word right, then natural (DistillMOS), then lively (pitch movement) and close to the wanted speed. narration/picks.json can name a take by hand.
Cleaning: silence cut, low rumble out, a little less mud, a little more presence, de-esser, gentle compressor, same loudness for every line."""
import os, sys, json, subprocess, tempfile, numpy as np, soundfile as sf; from scipy import signal as sg
R = os.path.abspath(os.path.join(os.path.dirname(__file__), "..")); N = os.environ.get("VOICE", R + "/narration"); SR = 48000
WPM = dict(fast=172, normal=153, slow=118)                                                       # wanted words per minute per kind of line
SLOW = {"N07", "N21", "N22", "N23", "N24", "N26", "N27", "N28", "N29"}; FAST = {"N13", "N14", "N15", "N16"}
def bq(x, f, g, q, kind):
    a = 10 ** (g / 40); w = 2 * np.pi * f / SR; al = np.sin(w) / (2 * q); c = np.cos(w)
    if kind == "peak": b, d = [1 + al * a, -2 * c, 1 - al * a], [1 + al / a, -2 * c, 1 - al / a]
    elif kind == "high": s = 2 * np.sqrt(a) * al; b, d = [a * ((a + 1) + (a - 1) * c + s), -2 * a * ((a - 1) + (a + 1) * c), a * ((a + 1) + (a - 1) * c - s)], [(a + 1) - (a - 1) * c + s, 2 * ((a - 1) - (a + 1) * c), (a + 1) - (a - 1) * c - s]
    return sg.lfilter(np.array(b) / d[0], np.array(d) / d[0], x)
def env(x, at, rl):
    """level of the signal in dB with attack and release times"""
    p = sg.lfilter([1 - np.exp(-1 / (.006 * SR))], [1, -np.exp(-1 / (.006 * SR))], x * x); d = p[::48]; o = np.zeros_like(d); y = 0.0; a, r = np.exp(-1 / (at * 1000)), np.exp(-1 / (rl * 1000))
    for i, v in enumerate(d): k = a if v > y else r; y = k * y + (1 - k) * v; o[i] = y
    return np.interp(np.arange(len(x)), np.arange(len(d)) * 48, 10 * np.log10(o + 1e-10))
def clean(x):
    x = sg.sosfiltfilt(sg.butter(2, 72, "high", fs=SR, output="sos"), x); x = x / (np.sqrt(np.mean(x[np.abs(x) > .02] ** 2)) + 1e-9) * .11; x = bq(x, 260, -1.8, 1.0, "peak"); x = bq(x, 3300, 2.2, .8, "peak"); x = bq(x, 9500, 1.8, .7, "high")
    b = sg.sosfiltfilt(sg.butter(3, [5200, 10500], "band", fs=SR, output="sos"), x); e, l = env(b, .001, .05), env(x, .005, .10); g = -np.clip(e - np.maximum(l - 12.5, -44), 0, 9) * .75; x = x + b * (10 ** (g / 20) - 1)                     # sharp s sounds
    l = env(x, .006, .11); g = -np.clip(l + 23, 0, 30) * (1 - 1 / 2.6); x = x * 10 ** (g / 20); x = np.tanh(x * 2.6 * 1.25) / 1.25; return x / (np.sqrt(np.mean(x[np.abs(x) > .02] ** 2)) + 1e-9) * .125
def stretch(x, k):
    if abs(k - 1) < .004: return x
    with tempfile.TemporaryDirectory() as d:
        sf.write(d + "/a.wav", x, SR, subtype="FLOAT"); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", d + "/a.wav", "-af", f"rubberband=tempo={k}:pitchq=quality:formant=preserved:transients=crisp" if "rubberband" in subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True).stdout else f"atempo={k}", "-c:a", "pcm_f32le", d + "/b.wav"], check=True); return sf.read(d + "/b.wav")[0]
def key(w): return "".join(c for c in w.lower() if c.isalnum())
def align(text, W):
    """gives every word of the script the time of the recognised words; digits and spelled-out numbers fall into the gap between two sure matches"""
    T = [w for w in text.split() if key(w)]; a, b = [key(w) for w in T], [key(w[0]) for w in W]; n, m = len(a), len(b); sim = lambda x, y: 2.0 if x == y else 1.1 if x[:3] == y[:3] and min(len(x), len(y)) > 3 else -9
    D = np.zeros((n + 1, m + 1)); B = np.zeros((n + 1, m + 1), int)
    for i in range(1, n + 1):
        for j in range(1, m + 1): c = (D[i - 1, j], D[i, j - 1], D[i - 1, j - 1] + sim(a[i - 1], b[j - 1])); k = int(np.argmax(c)); D[i, j], B[i, j] = c[k], k
    i, j, P = n, m, {}
    while i and j:
        if B[i, j] == 2: P[i - 1] = j - 1; i, j = i - 1, j - 1
        elif B[i, j] == 0: i -= 1
        else: j -= 1
    o = [None] * n
    for i, j in P.items(): o[i] = [T[i], W[j][1], W[j][2]]
    i = 0
    while i < n:
        if o[i]: i += 1; continue
        e = i
        while e < n and not o[e]: e += 1
        jj = [j for j in range((P[i - 1] + 1) if i else 0, P[e] if e < n else m)]
        if jj: t0, t1 = W[jj[0]][1], W[jj[-1]][2]
        else:
            t0 = o[i - 1][2] if i else W[0][1]; t1 = o[e][1] if e < n else W[-1][2]
            if t1 - t0 < .16 * (e - i) and i: q = (o[i - 1][2] - o[i - 1][1]) * .55; o[i - 1][2] -= q; t0 = o[i - 1][2]; t1 = max(t1, t0 + .1)
        L = np.array([len(key(w)) + 1.5 for w in T[i:e]], float); c = np.r_[0, np.cumsum(L) / L.sum()] * (t1 - t0) + t0
        for k in range(i, e): o[k] = [T[k], float(c[k - i]), float(c[k - i + 1])]
        i = e
    return o
def score(i, q, pace=None):
    w = WPM[pace or ("slow" if i in SLOW else "fast" if i in FAST else "normal")]; return -60 * q["wer"] + 2.2 * q["mos"] + .55 * min(q["f0sd"], 4.2) - .028 * abs(q["wpm"] - w)
if __name__ == "__main__":
    tempo = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0; D = json.load(open(N + "/takes.json")); P = json.load(open(N + "/picks.json")) if os.path.exists(N + "/picks.json") else {}; S = json.load(open(os.environ.get("EPISODE", R + "/scripts/nexus_2026.json"))); o = {}; os.makedirs(N + "/clean", exist_ok=True)
    for l in S["lines"]:
        i = l["id"]
        if i[0] != "N": continue
        T = {k: v for k, v in D.items() if k.split("_")[0] == i and "mos" in v}
        if not T: print(i, "no take"); continue
        k = P.get(i) or max(T, key=lambda k: score(i, T[k], l.get("pace"))); q = T[k]; x, sr = sf.read(f"{N}/takes/{k}.wav"); assert sr == SR; tk = P.get("tempo", {}).get(i, tempo) if isinstance(P.get("tempo"), dict) else tempo
        a = np.abs(x); e = sg.fftconvolve(a, np.ones(480) / 480, "same"); on = np.where(e > e.max() * .030)[0]; i0, i1 = max(0, on[0] - int(.030 * SR)), min(len(x), on[-1] + int(.10 * SR)); y = clean(x[i0:i1]); f = int(.012 * SR); y[:f] *= np.linspace(0, 1, f); g = int(.07 * SR); y[-g:] *= np.cos(np.linspace(0, np.pi / 2, g)); y = stretch(y, tk); sf.write(f"{N}/clean/{i}.wav", y, SR, subtype="PCM_24"); W = [[w, max(0, round((b - i0 / SR) / tk, 3)), round((c - i0 / SR) / tk, 3)] for w, b, c in align(l["text"].replace("*", ""), q["words"])]
        o[i] = dict(path=f"clean/{i}.wav", take=k, tempo=tk, dur=round(len(y) / SR, 3), words=W, mos=q["mos"], wer=q["wer"], f0sd=q["f0sd"]); print(i, k, "mos", q["mos"], "wer", q["wer"], "sd", q["f0sd"], "wpm", q["wpm"], "dur", o[i]["dur"], "|", q["text"][:90])
    json.dump(o, open(N + "/chosen.json", "w"), indent=1, ensure_ascii=False); print("speech", round(sum(v["dur"] for v in o.values()), 2), "s")
