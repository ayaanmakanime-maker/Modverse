"""Judge the takes: transcribe each with Whisper large-v3, score how close it is to the line, and measure pitch movement.
usage: judge.py [cue,cue]   -> data/takes.json (cached per take)"""
import sys, os, json, glob, re, unicodedata, numpy as np, soundfile as sf, parselmouth, scipy.signal
os.environ["HF_HUB_OFFLINE"] = "1"
from faster_whisper import WhisperModel
ROOT = os.path.join(os.path.dirname(__file__), "../.."); OUT = f"{ROOT}/data/takes.json"
LINE = {"R01": "अबे अगरबत्ती हटा बे मेरी नाक में घुस रही है", "R02": "आई मैं ज़िंदा हूँ", "A01": "पता है हरामखोर तेरी लाश पे टैटू ग़लत था", "R03": "कल रात शादी शूट कर रहा था किसी भोसड़ीवाले ने पीछे से बजा दी", "R04": "रॉड से माँ भी देख रही है", "B01": "हर परिवार को पाँच लाख दिए जा चुके हैं", "R05": "पैसे आए", "A02": "तेरे मरने पे सिर्फ़ तेरा क्रेडिट कार्ड वाला आया", "R06": "मादरचोद प्रिंट चाहिए", "R07": "मेरे पाँच लाख किसने खाए", "P01": "मैंने और तेरी आई मेरे साथ है"}
def norm(s):
    s = unicodedata.normalize("NFD", s).replace("\u093c", ""); s = s.replace("ँ", "ं").replace("ई", "इ").replace("ऊ", "उ").replace("5", "पांच")
    return re.sub(r"[^\u0900-\u097F]", "", s)
def ed(a, b):
    p = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        q = [i]
        for j, y in enumerate(b, 1): q.append(min(p[j] + 1, q[-1] + 1, p[j - 1] + (x != y)))
        p = q
    return p[-1]
D = json.load(open(OUT)) if os.path.exists(OUT) else {}
only = sys.argv[1].split(",") if len(sys.argv) > 1 else None
m = WhisperModel("Systran/faster-whisper-large-v3", device="cpu", compute_type="int8", cpu_threads=3)
for p in sorted(glob.glob(f"{ROOT}/audio/takes/*.wav")):
    k = os.path.basename(p)[:-4]; c = k.split("_")[0]
    if k in D or (only and c not in only): continue
    x, sr = sf.read(p); i = np.where(np.abs(x) > 0.02)[0]
    if not len(i): continue
    dur = (i[-1] - i[0]) / sr
    if dur > 6.5: D[k] = {"cer": 9, "dur": round(dur, 2)}; continue
    seg, _ = m.transcribe(scipy.signal.resample_poly(x, 2, 3).astype("float32") if sr == 24000 else x.astype("float32"), language="hi", beam_size=3, word_timestamps=True, condition_on_previous_text=False); seg = list(seg)
    txt = " ".join(s.text.strip() for s in seg); w = [[q.word.strip(), round(q.start, 2), round(q.end, 2), round(q.probability, 2)] for s in seg for q in (s.words or [])]
    f0 = parselmouth.Sound(p).to_pitch(time_step=0.01, pitch_floor=70, pitch_ceiling=520).selected_array["frequency"]; f0 = f0[f0 > 0]
    D[k] = {"cer": round(ed(norm(LINE[c]), norm(txt)) / len(norm(LINE[c])), 3), "dur": round(dur, 2), "text": txt, "words": w, "f0": round(float(np.median(f0)), 1), "f0sd": round(float(np.std(12 * np.log2(f0 / np.median(f0)))), 2)}
    json.dump(D, open(OUT, "w"), ensure_ascii=False, indent=1); print(k, D[k]["cer"], D[k]["dur"], D[k]["f0"], D[k]["f0sd"], txt, flush=True)
