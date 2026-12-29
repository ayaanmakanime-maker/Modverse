"""Judge what was recorded: how close the words are (Whisper large-v3), how natural it sounds (DistillMOS, 1..5, a model of human
ratings), and how much the voice moves. usage: judge.py cast|takes [cue,cue]   -> data/casting.json or data/takes.json"""
import sys, os, json, glob, re, unicodedata, warnings, numpy as np, soundfile as sf, parselmouth, scipy.signal, torch
warnings.filterwarnings("ignore"); os.environ["HF_HUB_OFFLINE"] = "1"
from faster_whisper import WhisperModel
import distillmos
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")); V = json.load(open(f"{ROOT}/data/voices.json")); mode = sys.argv[1]; only = sys.argv[2].split(",") if len(sys.argv) > 2 else None
OUT = f"{ROOT}/data/{'casting' if mode == 'cast' else 'takes'}.json"; D = json.load(open(OUT)) if os.path.exists(OUT) else {}
def norm(s):
    s = unicodedata.normalize("NFD", s).replace("\u093c", ""); s = s.replace("ँ", "ं").replace("ई", "इ").replace("ऊ", "उ").replace("ी", "ि").replace("ू", "ु").replace("5", "पांच").replace("५", "पांच")
    return re.sub(r"[^\u0900-\u097F]", "", s.replace("।", ""))
def ed(a, b):
    p = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        q = [i]
        for j, y in enumerate(b, 1): q.append(min(p[j] + 1, q[-1] + 1, p[j - 1] + (x != y)))
        p = q
    return p[-1]
m = WhisperModel("Systran/faster-whisper-large-v3", device="cpu", compute_type="int8", cpu_threads=4); mos = distillmos.ConvTransformerSQAModel(); mos.eval(); torch.set_num_threads(4)
for p in sorted(glob.glob(f"{ROOT}/audio/{'cast' if mode == 'cast' else 'takes'}/*.wav")):
    k = os.path.basename(p)[:-4]; c = k.split("_")[0]
    if k in D or (only and c not in only) or (not only and re.match(r"N\d", c)): continue
    x, sr = sf.read(p); i = np.where(np.abs(x) > 0.02)[0]
    if not len(i): D[k] = {"cer": 9}; continue
    if mode != "cast" and len(x) / sr > 9: D[k] = {"cer": 9, "dur": round(len(x) / sr, 2), "text": "(runaway take)"}; continue
    line = json.load(open(p[:-4] + ".json"))["text"]; y = scipy.signal.resample_poly(x, 1, sr // 16000).astype("float32"); dur = (i[-1] - i[0]) / sr
    seg = list(m.transcribe(y, language="hi", beam_size=3, temperature=0.0, word_timestamps=True, condition_on_previous_text=False)[0]); txt = " ".join(s.text.strip() for s in seg); w = [[q.word.strip(), round(q.start, 2), round(q.end, 2), round(q.probability, 2)] for s in seg for q in (s.words or [])]
    f0 = parselmouth.Sound(p).to_pitch(time_step=0.01, pitch_floor=65, pitch_ceiling=600).selected_array["frequency"]; f0 = f0[f0 > 0]
    with torch.no_grad(): s = float(mos(torch.tensor(y[None])).flatten()[0])
    n = norm(line); D[k] = {"cer": round(ed(n, norm(txt)) / len(n), 3), "mos": round(s, 2), "dur": round(dur, 2), "f0": round(float(np.median(f0)), 1) if len(f0) else 0, "f0sd": round(float(np.std(12 * np.log2(f0 / np.median(f0)))), 2) if len(f0) else 0, "text": txt, "words": w}
    json.dump(D, open(OUT, "w"), ensure_ascii=False, indent=1); q = D[k]; print(k, "cer", q["cer"], "mos", q["mos"], "dur", q["dur"], "f0", q["f0"], "sd", q["f0sd"], txt[:110], flush=True)
