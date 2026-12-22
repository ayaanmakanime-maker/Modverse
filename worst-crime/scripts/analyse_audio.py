"""Audio analysis (reads a decoded copy; audio.mp3 itself is never modified).
Force-aligns the resolved poem text to the recording with faster-whisper medium.en and writes
analysis/transcript.json, analysis/word_timestamps.json and analysis/envelope.json (24 Hz loudness and an onset flag).
The text was transcribed by medium.en (analysis/whisper_raw.json) and distil-large-v3 (the cross-check); where they
disagreed, candidate wordings were scored against the audio by token probability and the likelier, sensible one kept."""
import json, subprocess
import numpy as np
from faster_whisper import WhisperModel
from faster_whisper.audio import pad_or_trim
from faster_whisper.tokenizer import Tokenizer

# line, window start, window end (seconds; from the two raw transcripts)
LINES = [
    ("The worst crime in all of mankind.", 0.0, 2.2), ("They caught this man, we all know who he is.", 2.3, 5.1),
    ("It was the strangest thing we'd all seen in years.", 4.9, 7.4), ("They arrested him on his way to the gym,", 7.0, 9.7),
    ("and there's a lot of confusion about what he did.", 9.2, 11.8), ("See, he slept with that girl, and she had his kid,", 11.5, 14.6),
    ("and the kid didn't know who his father is,", 14.0, 16.6), ("and the good book states that's a hell of a sin.", 16.1, 18.8),
    ("A man must provide, that's 5-8-10.", 18.3, 21.2), ("It was the prettiest court, an all-female jury,", 20.8, 23.5),
    ("and a lot of us said, that's a stitch-up, surely,", 23.0, 25.7), ("but the female judge and all the law girlies,", 25.2, 28.2),
    ("the verdict arrived in just one minute thirty.", 27.7, 30.4), ("And all my brothers, we cried at the sentence.", 30.2, 32.7),
    ("They rushed through the bill with such evil intention,", 32.2, 34.8), ("said, from this day forth, all men who are dads", 34.3, 37.2),
    ("who do not give up all that they have,", 36.8, 39.2), ("in blood, sweat, and tears, and physical pain,", 38.8, 42.2),
    ("to raise a child in God's good name,", 41.7, 44.0), ("must live out their lives in permanent shame,", 43.5, 46.4),
    ("must risk their health and be labelled insane,", 46.0, 48.6), ("for feeling the burden of an unwanted life", 48.2, 50.7),
    ("is a dangerous promise to make.", 50.2, 52.1), ("And his wife shall not be responsible or held in contempt.", 51.5, 55.1),
    ("And at this part, a chill to my spine was sent", 54.6, 57.4), ("when they chose castration as punishment.", 56.9, 59.8),
    ("If he can't raise a child or can't close his legs,", 59.5, 62.4), ("then his right to create is forfeit, she said.", 62.0, 65.3),
    ("And with tears in his eyes, he said,", 65.0, 67.1), ("I'm sorry, but don't tell me what to do with my body.", 66.8, 70.0),
    ("Then the lights came on, and the walls collapsed,", 69.6, 72.5), ("and the audience cheered, and everyone clapped,", 72.2, 75.1),
    ("and the all-woman jury sat back and relaxed,", 74.7, 77.5), ("and some pregnant woman sat right at the back.", 77.1, 80.0),
    ("She turned to the camera with blood in her hands,", 79.6, 82.6), ("said, your body is yours?", 82.4, 84.4),
    ("Oh, you do understand.", 84.6, 86.4)]

m = WhisperModel("medium.en", device="cpu", compute_type="int8", cpu_threads=4)
tok = Tokenizer(m.hf_tokenizer, m.model.is_multilingual, task="transcribe", language="en")
raw16 = subprocess.run(["ffmpeg", "-v", "error", "-i", "audio.mp3", "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True, check=True).stdout
a = np.frombuffer(raw16, np.float32)
words, lines = [], []
# the encoder always processes a 30 s window, so neighbouring lines are aligned together, about 18 s at a time
groups, cur = [], []
for L in LINES:
    if cur and L[2] - cur[0][1] > 19:
        groups.append(cur); cur = []
    cur.append(L)
groups.append(cur)
for grp in groups:
    s, e = grp[0][1], grp[-1][2]
    f = m.feature_extractor(a[int(s * 16000):int(e * 16000)])
    enc = m.encode(pad_or_trim(f))
    al = m.find_alignment(tok, [tok.encode(" " + " ".join(l[0] for l in grp))], enc, f.shape[-1])[0]
    merged = []  # rejoin hyphenated tokens ("5" "-8" "-10", "all" "-female")
    for w in al:
        t = w["word"].strip()
        if not t: continue
        d = dict(w=t, s=round(s + float(w["start"]), 2), e=round(s + float(w["end"]), 2), p=round(float(w["probability"]), 3))
        if merged and (t[0] in "-,.?" or merged[-1]["w"].endswith("-")):
            merged[-1]["w"] += t; merged[-1]["e"] = d["e"]
        else:
            merged.append(d)
    k = 0
    for text, _, _ in grp:
        n = len(text.split())
        ws = merged[k:k + n]; k += n
        assert " ".join(w["w"] for w in ws) == text, (text, ws)
        lines.append({"text": text, "start": ws[0]["s"], "end": ws[-1]["e"]})
    words += merged
pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", "audio.mp3", "-f", "f32le", "-ac", "1", "-ar", "48000", "-"], capture_output=True, check=True).stdout
x = np.frombuffer(pcm, np.float32)
hop = 2000
env = [round(float(20 * np.log10(np.sqrt(np.mean(x[i:i + hop] ** 2)) + 1e-9)), 1) for i in range(0, len(x), hop)]
json.dump({"model": "faster-whisper medium.en, forced alignment of the resolved text", "decoded_duration_s": round(len(x) / 48000, 4), "words": words}, open("analysis/word_timestamps.json", "w"), indent=1)
json.dump({"title": "The worst crime in all of mankind", "lines": lines,
           "resolved": [
               {"heard": "averted to arrive in just one minute thirty / the verdict derives", "used": "the verdict arrived in just one minute thirty"},
               {"heard": "I chilled to my spammers, sent / I'll chill to my spymor", "used": "a chill to my spine was sent"},
               {"heard": "the ill woman jury", "used": "the all-woman jury"},
               {"heard": "some impregnant woman / some un-pregnant woman", "used": "some pregnant woman"},
               {"heard": "if you can't raise a child", "used": "if he can't raise a child (scored slightly higher by both models)"}]},
          open("analysis/transcript.json", "w"), indent=1)
json.dump({"rate_hz": 24, "dbfs": env}, open("analysis/envelope.json", "w"))
for l in lines: print(f"{l['start']:6.2f}-{l['end']:6.2f} {l['text']}")
print(" ".join(f"{w['w']}@{w['s']}" for w in words))
