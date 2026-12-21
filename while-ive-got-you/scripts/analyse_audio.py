"""Audio analysis (reads a decoded copy; audio.mp3 itself is never modified).
Writes analysis/transcript.json, analysis/word_timestamps.json, analysis/envelope.json (12 Hz loudness for mouth flaps)
and analysis/waveform.png. Inputs: analysis/whisper_raw.json (faster-whisper medium.en) and the distil-large-v3 cross-check."""
import json, subprocess
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

A = "analysis/"
raw = json.load(open(A + "whisper_raw.json"))
cx = json.load(open(A + "whisper_crosscheck_distil_large_v3.json"))
pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", "audio.mp3", "-f", "f32le", "-ac", "1", "-ar", "48000", "-"], capture_output=True, check=True).stdout
x = np.frombuffer(pcm, np.float32)
SR = 48000
dur = len(x) / SR

words = [dict(w=w["w"].strip(), s=round(w["s"], 2), e=round(w["e"], 2), p=round(w["p"], 3)) for s in raw["segments"] for w in s["words"]]
# corrections where the cross-check model is right (British narrator; the title line)
fix = {(49.60, "well,"): "while", (0.00, "3"): "Three", (9.26, "defense,"): "defence,", (59.24, "airplanes."): "aeroplanes."}
for w in words:
    k = (w["s"], w["w"])
    if k in fix:
        w["corrected_from"] = w["w"]; w["w"] = fix[k]
    w["low_confidence"] = w["p"] < 0.6
json.dump({"model": "faster-whisper medium.en (int8, CPU), word_timestamps=True; cross-checked against distil-large-v3",
           "decoded_duration_s": round(dur, 4), "samples": len(x), "sample_rate": SR, "channels": 1,
           "speech_start_s": words[0]["s"], "speech_end_s": words[-1]["e"], "words": words}, open(A + "word_timestamps.json", "w"), indent=1)
json.dump({
    "text": " ".join(w["w"] for w in words),
    "segments": [{"start": round(s["start"], 2), "end": round(s["end"], 2), "text": s["text"].strip()} for s in raw["segments"]],
    "crosscheck_segments": [{"start": round(s["start"], 2), "end": round(s["end"], 2), "text": s["text"].strip()} for s in cx["segments"]],
    "resolved_differences": [
        {"t": 0.0, "medium": "3 years", "crosscheck": "Three years", "used": "Three years"},
        {"t": 49.6, "medium": "well, I've got you son", "crosscheck": "while I've got you, son", "used": "while I've got you, son (the title line; audible 'while')"},
        {"t": 59.24, "medium": "airplanes", "crosscheck": "aeroplanes", "used": "aeroplanes (British narrator)"},
        {"t": 65.04, "medium": "aisle seven", "crosscheck": "Isle 7", "used": "aisle seven"},
    ],
    "speakers": [{"from": 0.0, "to": 96.06, "voice": "single British male narrator (synthetic, per the file's own tag) telling the story in the second person; quoted lines from 'you', Dad and the little brother are all read by the narrator"}],
    "music": "soft original score under the narration (gaps sit at about -35 to -53 dBFS); after the last word (96.06 s) the score carries alone and fades to silence by 101.26 s",
}, open(A + "transcript.json", "w"), indent=1)

# 12 Hz loudness envelope (dBFS) for mouth flaps and the waveform plot
hop = SR // 12
n = int(np.ceil(len(x) / hop))
env = [round(float(20 * np.log10(np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2)) + 1e-9)), 1) for i in range(n)]
json.dump({"rate_hz": 12, "dbfs": env}, open(A + "envelope.json", "w"))
pauses = [{"from": a["e"], "to": b["s"], "len": round(b["s"] - a["e"], 2)} for a, b in zip(words, words[1:]) if b["s"] - a["e"] >= 0.45]
json.dump({"pauses_over_0.45s": pauses, "tail": {"from": words[-1]["e"], "to": round(dur, 3)}}, open(A + "pauses.json", "w"), indent=1)

fig, ax = plt.subplots(figsize=(18, 3.2), dpi=110)
tt = np.arange(n) / 12
ax.plot(tt, env, lw=0.7, color="#303060")
for w in words:
    ax.axvspan(w["s"], w["e"], color="#f0b040", alpha=0.18, lw=0)
cfg = json.load(open("config/film.json"))
for s in cfg["scenes"]:
    ax.axvline(s["start"], color="#c03030", lw=0.6)
    ax.text(s["start"] + 0.1, -18, s["id"], fontsize=6, color="#c03030")
ax.set_xlim(0, dur); ax.set_ylim(-70, -5); ax.set_xlabel("seconds"); ax.set_ylabel("dBFS")
ax.set_title("While I've Got You: loudness (12 Hz), spoken words (amber) and scene cuts (red)")
fig.tight_layout(); fig.savefig(A + "waveform.png")
print("speech", words[0]["s"], "-", words[-1]["e"], "dur", dur, "words", len(words))
