"""The voice of version 2: one chosen take per line, pauses that are too long are shortened, and every line has its own speed.
usage: .venv-nx/bin/python v2/narration/choose2.py      reads v2/narration/takes.json (made by narration/act.py and narration/judge.py), writes v2/narration/clean/*.wav and chosen.json
The takes were chosen by: every word right, natural (DistillMOS), lively, close to the sound of the version 1 voice, and a mood that fits the picture."""
import os, sys, json, numpy as np, soundfile as sf; from scipy import signal as sg
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(H + "/../.."); sys.path.insert(0, R + "/narration"); from choose import clean, stretch, align, SR
PICK = dict(N01=1, N02=3, N03=1, N04=0, N05=0, N06a=0, N06b=0, N07=1, N08a=0, N08b=1, N08c=0, N09a=0, N09b=1, N10a=1, N10b=0, N11=1, N12a=2, N12b=1, N13=0, N14a=0, N14b=1, N15=0, N16=0, N17=1, N18=0, N19=1, N20a=1, N20b=0, N21=1, N22=0, N23=0, N24=0, N25a=1, N25b=0, N26=0, N27=3, N28=1, N29=0)
TEMPO = dict(N01=1.06, N02=1.12, N03=1.05, N04=1.05, N05=1.06, N06a=1.03, N06b=1.04, N07=.96, N08a=1.07, N08b=1.04, N08c=1.12, N09a=1.15, N09b=1.06, N10a=1.06, N10b=1.08, N11=1.09, N12a=1.0, N12b=1.08, N13=1.08, N14a=1.08, N14b=1.02, N15=1.07, N16=1.09, N17=1.11, N18=1.06, N19=1.03, N20a=1.08, N20b=1.03, N21=1.03, N22=1.05, N23=1.06, N24=1.07, N25a=1.07, N25b=1.07, N26=1.03, N27=1.0, N28=1.0, N29=1.02)
PAUSE = dict(N02=.46, N05=.60, N10b=.42, N11=.34, N13=.40, N16=.78, N17=.44, N18=.36, N25b=.42, N26=.74)       # the longest silence inside a line, in seconds
def shorten(x, W, most):
    """cuts the quietest middle part out of every silence that is longer than `most`"""
    e = np.sqrt(sg.fftconvolve(x * x, np.ones(480) / 480, "same").clip(0)); lim = np.percentile(e, 95) * .035; W = [list(w) for w in W]; j = 0
    while j < len(W) - 1:
        a, b = W[j][2], W[j + 1][1]
        if b - a > most * .8:
            i0, i1 = int(max(a - .10, W[j][1] + .05) * SR), int(min(b + .10, W[j + 1][2]) * SR); q = e[i0:i1] < lim; best, s0, c = (0, 0), 0, 0
            for i, v in enumerate(q):
                if v: c += 1; best = max(best, (c, i - c + 1))
                else: c = 0
            n, s0 = best; cut = n - int(most * SR)
            if cut > 480: m = i0 + s0 + (n - cut) // 2; f = 480; r = np.linspace(0, 1, f); x = np.concatenate([x[:m], x[m:m + f] * (1 - r) + x[m + cut:m + cut + f] * r, x[m + cut + f:]]); e = np.concatenate([e[:m], e[m + cut:]]); d = cut / SR; W[j][2] = min(W[j][2], m / SR); [w.__setitem__(k, w[k] - d) for w in W[j + 1:] for k in (1, 2)]; W[j + 1][1] = max(W[j + 1][1], m / SR)
        j += 1
    return x, W
if __name__ == "__main__":
    D = json.load(open(H + "/takes.json")); S = json.load(open(R + "/v2/scripts/script.json")); o = {}; os.makedirs(H + "/clean", exist_ok=True)
    for l in S["lines"]:
        i = l["id"]; k = f"{i}_{PICK[i]}"; q = D[k]; x, sr = sf.read(f"{H}/takes/{k}.wav"); assert sr == SR; W = [[w, b, c] for w, b, c in align(l["text"].replace("*", ""), q["words"])]
        if i in PAUSE: x, W = shorten(x, W, PAUSE[i] * TEMPO[i])
        a = np.abs(x); e = sg.fftconvolve(a, np.ones(480) / 480, "same"); on = np.where(e > e.max() * .030)[0]; i0, i1 = max(0, on[0] - int(.030 * SR)), min(len(x), on[-1] + int(.10 * SR)); y = clean(x[i0:i1]); f = int(.012 * SR); y[:f] *= np.linspace(0, 1, f); g = int(.07 * SR); y[-g:] *= np.cos(np.linspace(0, np.pi / 2, g)); tk = TEMPO[i]; y = stretch(y, tk); sf.write(f"{H}/clean/{i}.wav", y, SR, subtype="PCM_24")
        W = [[w, max(0, round((b - i0 / SR) / tk, 3)), round((c - i0 / SR) / tk, 3)] for w, b, c in W]; o[i] = dict(path=f"clean/{i}.wav", take=k, tempo=tk, dur=round(len(y) / SR, 3), words=W, mos=q["mos"], f0=q["f0"], f0sd=q["f0sd"]); gp = [f"{W[j][0]}>{W[j + 1][1] - W[j][2]:.2f}" for j in range(len(W) - 1) if W[j + 1][1] - W[j][2] > .25]; print(i.ljust(5), k, "mos", q["mos"], "f0", round(q["f0"]), "tempo", tk, "dur", o[i]["dur"], *gp)
    json.dump(o, open(H + "/chosen.json", "w"), indent=1, ensure_ascii=False); print("speech", round(sum(v["dur"] for v in o.values()), 2), "s")
