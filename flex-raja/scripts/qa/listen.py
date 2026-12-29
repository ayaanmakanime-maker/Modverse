"""Transcribe the finished mix (not the dry takes) and compare it with the script, cue by cue."""
import json, os, re, sys, warnings; warnings.filterwarnings("ignore")
import numpy as np, soundfile as sf, scipy.signal as ss
from faster_whisper import WhisperModel
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")); D = json.load(open(f"{ROOT}/data/ep01.cues.json"))["cues"]
x, sr = sf.read(f"{ROOT}/audio/mix/ep01_mix.wav"); x = ss.resample_poly(x.mean(1), 1, 3).astype("float32"); m = WhisperModel(sys.argv[1] if len(sys.argv) > 1 else "large-v3", device="cpu", compute_type="int8", cpu_threads=4)
only = sys.argv[2].split(",") if len(sys.argv) > 2 else None
for c in D:
    if only and c["id"] not in only: continue
    a, b = int((c["startFrame"] / 24 - 0.25) * 16000), int((c["endFrame"] / 24 + 0.25) * 16000); s, _ = m.transcribe(x[max(a, 0):b], language="hi", beam_size=5); print(c["id"], "| script:", c["text"], "| heard:", " ".join(q.text.strip() for q in s), flush=True)
