"""Can every word be understood in the finished mix? A speech recogniser (Whisper large-v3, offline) writes down what it hears in the film, with music and effects, line by line, and the result is compared with the script.
usage: $NEXUS_JUDGE_PY scripts/hear.py <film> [result.txt]      other episodes: EPISODE=script.json TIMING=timing.json
"U.S." for "US" or "$4 billion" for "four billion dollars" count as differences; read the lines before you worry."""
import os, sys, json, subprocess, tempfile, warnings; warnings.filterwarnings("ignore"); os.environ.setdefault("HF_HUB_OFFLINE", "1" if os.path.isdir(os.path.expanduser(os.environ.get("HF_HOME", "~/.cache/huggingface") + "/hub/models--Systran--faster-whisper-large-v3/snapshots")) else "0")
R = os.path.abspath(os.path.join(os.path.dirname(__file__), "..")); film = sys.argv[1]; out = open(sys.argv[2], "w", encoding="utf-8") if len(sys.argv) > 2 else None; sys.argv = ["judge.py", "takes"]; sys.path.insert(0, R + "/narration")
import judge, soundfile as sf
from faster_whisper import WhisperModel


def say(*a): print(*a, flush=True); print(*a, file=out, flush=True) if out else None


with tempfile.TemporaryDirectory() as d:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", film, "-ac", "1", "-ar", "16000", d + "/a.wav"], check=True); x, sr = sf.read(d + "/a.wav", dtype="float32")
m = WhisperModel("Systran/faster-whisper-large-v3", device="cpu", compute_type="int8", cpu_threads=int(os.environ.get("THREADS", 4)))
text = {l["id"]: l["text"].replace("*", "") for l in json.load(open(os.environ.get("EPISODE", R + "/scripts/nexus_2026.json")))["lines"]}; words = wrong = 0
for l in json.load(open(os.environ.get("TIMING", R + "/scripts/timing.json")))["lines"]:
    if l["id"] not in text: continue
    a, b = l["words"][0][1], l["words"][-1][2]; y = x[int(max(0, a - .35) * sr):int((b + .45) * sr)]; h = " ".join(s.text.strip() for s in m.transcribe(y, language="en", beam_size=3, temperature=0.0, condition_on_previous_text=False)[0]); n, k = judge.norm(text[l["id"]]), judge.norm(h); e = judge.ed(n, k); words += len(n); wrong += e
    say(l["id"], f"{a:6.1f} s", f"{e} of {len(n)} words differ", f"| script: {text[l['id']]} | heard: {h}" if e else "")
say(f"{words} words, {wrong} differ ({100 * wrong / max(words, 1):.1f} %)")
