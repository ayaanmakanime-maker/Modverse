"""Judges recordings: word errors (Whisper large-v3), naturalness (DistillMOS, a model of human ratings, 1..5), pitch, liveliness and speed.
usage: judge.py cast | takes [line,line]   -> narration/casting.json or narration/takes.json   (also stores the time of every word)"""
import sys, os, json, glob, re, warnings, numpy as np, soundfile as sf, parselmouth, scipy.signal, torch
warnings.filterwarnings("ignore"); os.environ.setdefault("HF_HUB_OFFLINE", "1" if os.path.isdir(os.path.expanduser(os.environ.get("HF_HOME", "~/.cache/huggingface") + "/hub/models--Systran--faster-whisper-large-v3/snapshots")) else "0")
from faster_whisper import WhisperModel
import distillmos
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..")); mode = sys.argv[1]; only = sys.argv[2].split(",") if len(sys.argv) > 2 else None; VO = os.environ.get("VOICE", f"{ROOT}/narration"); OUT = f"{VO}/{'casting' if mode == 'cast' else 'takes'}.json"; D = json.load(open(OUT)) if os.path.exists(OUT) else {}
NUM = {"one sixty-four to one": "164 1", "four hundred and fifty-seven": "457", "a hundred and sixty-seven": "167", "one hundred and sixty-seven": "167", "seventeen million": "17000000", "17 million": "17000000", "thirty-nine": "39", "thirteen": "13", "nineteen": "19", "twenty twenty-seven": "2027", "nineteen seventy-seven": "1977", "two billion": "2000000000", "2 billion": "2000000000", "four billion": "4000000000", "4 billion": "4000000000", "gta six": "gta6", "gta 6": "gta6", "gta vi": "gta6", "one in six": "1 6", "twelve": "12", "day three": "day 3", "eight weeks": "8 weeks", "four people": "4 people", "two hours": "2 hours", "one narrow": "1 narrow", "t twenty": "t20", "one sixth": "1 6th"}
def norm(s):
    s = s.lower().replace("’", "'").replace("—", " ").replace("‑", "-")
    for a, b in sorted(NUM.items(), key=lambda q: -len(q[0])): s = s.replace(a, b)
    s = s.replace("-", " ").replace(",", ""); return re.sub(r"[^a-z0-9' ]", " ", s).split()
def ed(a, b):
    p = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        q = [i]
        for j, y in enumerate(b, 1): q.append(min(p[j] + 1, q[-1] + 1, p[j - 1] + (x != y)))
        p = q
    return p[-1]
if __name__ == "__main__":
    m = WhisperModel("Systran/faster-whisper-large-v3", device="cpu", compute_type="int8", cpu_threads=min(os.cpu_count() or 4, 8)); mos = distillmos.ConvTransformerSQAModel(); mos.eval(); torch.set_num_threads(min(os.cpu_count() or 4, 8))
    for p in sorted(glob.glob(f"{VO}/{'auditions' if mode == 'cast' else 'takes'}/*.wav")):
        k = os.path.basename(p)[:-4]; c = k.split("_")[0]
        if k in D or (only and c not in only): continue
        x, sr = sf.read(p); i = np.where(np.abs(x) > .02)[0]; line = json.load(open(p[:-4] + ".json"))["text"]
        if not len(i): D[k] = {"wer": 9}; continue
        y = scipy.signal.resample_poly(x, 1, sr // 16000).astype("float32"); dur = (i[-1] - i[0]) / sr; seg = list(m.transcribe(y, language="en", beam_size=3, temperature=0.0, word_timestamps=True, condition_on_previous_text=False)[0]); txt = " ".join(s.text.strip() for s in seg); w = [[q.word.strip(), round(q.start, 2), round(q.end, 2)] for s in seg for q in s.words]
        f0 = parselmouth.Sound(p).to_pitch(time_step=.01, pitch_floor=60, pitch_ceiling=400).selected_array["frequency"]; f0 = f0[f0 > 0]
        with torch.no_grad(): s = float(mos(torch.tensor(y[None])).flatten()[0])
        n = norm(line); e = ed(n, norm(txt)) / max(len(n), 1); D[k] = {"wer": round(e, 3), "mos": round(s, 2), "dur": round(dur, 2), "wpm": round(len(line.split()) / dur * 60), "f0": round(float(np.median(f0)), 1) if len(f0) else 0, "f0sd": round(float(np.std(12 * np.log2(f0 / np.median(f0)))), 2) if len(f0) else 0, "text": txt, "words": w}
        json.dump(D, open(OUT, "w"), ensure_ascii=False, indent=1); q = D[k]; print(k, "wer", q["wer"], "mos", q["mos"], "dur", q["dur"], "wpm", q["wpm"], "f0", q["f0"], "sd", q["f0sd"], "|", txt[:150], flush=True)
