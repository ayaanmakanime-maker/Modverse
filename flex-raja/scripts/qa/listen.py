"""Transcribe the finished mix (not the dry takes) and compare it with the script, cue by cue.   listen.py [sound or video file] [E01_C01,E01_C02]
Works offline: the large-v3 model must already be downloaded."""
import json, os, subprocess, sys, tempfile, warnings; os.environ["HF_HUB_OFFLINE"] = "1"; warnings.filterwarnings("ignore")
import numpy as np, soundfile as sf, scipy.signal as ss
from faster_whisper import WhisperModel
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")); D = json.load(open(f"{ROOT}/data/ep01.cues.json"))["cues"]; D = [c for c in D if not c.get("effort")]
src = sys.argv[1] if len(sys.argv) > 1 else f"{ROOT}/audio/mix/ep01_mix.wav"
if not os.path.isfile(src): sys.exit(f"no such file: {src}")
with tempfile.TemporaryDirectory() as t: subprocess.run(["ffmpeg", "-loglevel", "error", "-i", src, "-vn", "-ac", "2", "-ar", "48000", f"{t}/a.wav"], check=True); x, sr = sf.read(f"{t}/a.wav")
x = ss.resample_poly(x.mean(1), 1, 3).astype("float32"); m = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=3)
only = sys.argv[2].split(",") if len(sys.argv) > 2 else None
for c in D:
    if only and c["id"] not in only: continue
    a, b = int((c["startFrame"] / 24 - 0.25) * 16000), int((c["endFrame"] / 24 + 0.25) * 16000); s, _ = m.transcribe(x[max(a, 0):b], language="hi", beam_size=5); print(c["id"], "| script:", c["text"], "| heard:", " ".join(q.text.strip() for q in s), flush=True)
