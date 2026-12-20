"""Audio analysis (reads a decoded copy; audio.mp3 itself is never modified). Writes transcript, word timestamps,
waveform, emotional beats and the scene timeline used by the renderer (analysis/timeline.json)."""
import json, subprocess, sys
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

A = "analysis/"
raw = json.load(open(A + "whisper_raw.json"))
cx = json.load(open(A + "whisper_crosscheck_distil_large_v3.json"))
pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", "audio.mp3", "-f", "f32le", "-ac", "2", "-ar", "48000", "-"], capture_output=True, check=True).stdout
x = np.frombuffer(pcm, np.float32).reshape(-1, 2)
SR = 48000
dur = len(x) / SR
mono = x.mean(1)
hop = 480  # 10 ms
rms = np.sqrt(np.convolve(mono ** 2, np.ones(hop) / hop, "same")[::hop] + 1e-12)
db = 20 * np.log10(rms + 1e-9)
t = np.arange(len(db)) * hop / SR

words = [dict(w=w["w"].strip(), s=w["s"], e=w["e"], p=w["p"]) for s in raw["segments"] for w in s["words"]]
for w in words:
    w["low_confidence"] = w["p"] < 0.6
json.dump({"model": "faster-whisper medium.en (int8, CPU), word_timestamps=True; cross-checked against distil-large-v3",
           "decoded_duration_s": round(dur, 4), "samples": len(x), "sample_rate": SR, "channels": 2,
           "speech_end_s": words[-1]["e"], "words": words}, open(A + "word_timestamps.json", "w"), indent=1)
uncertain = [
    {"t": 4.9, "medium": "The banner reads", "crosscheck": "a banner reads"},
    {"t": 16.5, "medium": "I think you're just overwhelmed / You'll realise in a moment", "crosscheck": "I think he just overwhelmed / You're realised in a moment"},
    {"t": 73.2, "medium": "Okay, no, no, no / Then tell me who / Is everyone they're mourning for", "crosscheck": "okay, no, no, no, no, tell me who? / Is everyone then mourning for"},
    {"t": 78.6, "medium": "In tears and strength of beauty", "crosscheck": "In tears and strength of beauty (both models; 'strands' is possible)"},
    {"t": 83.6, "medium": "You've been grieving just for you", "crosscheck": "grieving just for you"},
    {"t": 85.1, "medium": "You say, I'm sorry you were distracted", "crosscheck": "See, I'm sorry you were distracted"},
]
json.dump({"text": " ".join(s["text"] for s in raw["segments"]),
           "segments": [{"start": round(s["start"], 2), "end": round(s["end"], 2), "text": s["text"]} for s in raw["segments"]],
           "crosscheck_segments": [{"start": round(s["start"], 2), "end": round(s["end"], 2), "text": s["text"]} for s in cx["segments"]],
           "uncertain_passages": uncertain,
           "speakers": [{"from": 0.0, "to": 104.2, "voice": "single narrator throughout; the poem alternates 'you say' (protagonist) and 'they say' (the welcoming figures). The figures' long answer runs ~45.1-95.4 s."}]},
          open(A + "transcript.json", "w"), indent=1)

def wt(word, near):
    c = [w for w in words if w["w"].lower().strip(",.?!") == word.lower() and abs(w["s"] - near) < 2.5]
    return min(c, key=lambda w: abs(w["s"] - near))["s"] if c else near

# pauses between words
pauses = [{"from": round(a["e"], 2), "to": round(b["s"], 2), "len": round(b["s"] - a["e"], 2)} for a, b in zip(words, words[1:]) if b["s"] - a["e"] >= 0.35]
# music bed level where nobody speaks (RMS of the gaps), and the tail after the speech ends
def lvl(a, b):
    m = (t >= a) & (t < b)
    return round(float(np.mean(db[m])), 1) if m.any() else None
scenes = [
    ("S01", "The Awakening", 0.0), ("S02", "The Welcome", 1.42), ("S03", "Welcome Home", 3.70), ("S04", "Expectation", 6.46),
    ("S05", "It Wasn't Special", 9.62), ("S06", "The Shock", 13.30), ("S07", "Disbelief", 16.40), ("S08", "The Confession", 20.70),
    ("S09", "A Life Passing", 22.50), ("S10", "Working Every Day", 24.05), ("S11", "The Dream They Sold", 26.20), ("S12", "Something Stolen", 30.25),
    ("S13", "People Who Hurt Them", 32.90), ("S14", "Small Wounds", 35.65), ("S15", "I Didn't Live", 38.70), ("S16", "The Silence", 41.70),
    ("S17", "Their Response", 45.05), ("S18", "The Trees", 49.70), ("S19", "Blue Trees", 54.05), ("S20", "Wealth and Worship", 56.00),
    ("S21", "The Sunset", 59.65), ("S22", "The People Who Loved You", 62.40), ("S23", "Objects and Anger", 65.70), ("S24", "Heart and Soul", 68.90),
    ("S25", "Then Tell Me Who", 72.00), ("S26", "The Funeral Reveal", 74.65), ("S27", "The People Left Behind", 77.90), ("S28", "The Ancient Shade of Blue", 79.60),
    ("S29", "You Missed the Clues", 84.95), ("S30", "The Treasure", 88.60), ("S31", "What You Gave the World", 92.50), ("S32", "The Second Awakening", 95.70),
    ("S33", "Finally Coming To", 97.65), ("S34", "The Choice", 99.90), ("S35", "The Ending Music", 104.40)]
keys = {  # word cues the animation hits (first matching word near the given time)
    "afterlife": wt("afterlife", 0.96), "hey": wt("hey", 2.42), "blink": wt("blink", 3.94), "banner": wt("banner", 5.24), "welcome": wt("welcome", 5.88),
    "child1": wt("child", 7.26), "dying": wt("dying", 8.84), "ah": wt("ah", 10.3), "special": wt("special", 12.16), "gasp": wt("gasp", 13.48),
    "music_stops": wt("stops", 14.64), "pale": wt("pale", 15.68), "overwhelmed": wt("overwhelmed", 18.18), "moment": wt("moment", 20.06),
    "nah": wt("nah", 21.38), "shit": wt("shit", 22.30), "born": wt("born", 22.94), "lived": wt("lived", 23.36), "old": wt("old", 23.84),
    "working": wt("working", 24.40), "day": wt("day", 25.94), "dream": wt("dream", 26.66), "sold": wt("sold", 27.04), "penny": wt("penny", 28.54),
    "home": wt("home", 30.0), "undermined": wt("undermined", 31.30), "stolen": wt("stolen", 32.56), "work": wt("work", 33.94), "school": wt("school", 34.32),
    "ex": wt("ex", 34.76), "dad": wt("dad", 35.10), "knives": wt("knives", 37.20), "cuts": wt("cuts", 37.76), "salt": wt("salt", 38.42),
    "didnt": wt("didn't", 40.34), "go": wt("go", 41.42), "silence": wt("silence", 42.64), "hour": wt("hour", 44.94), "child2": wt("child", 46.38),
    "heart1": wt("heart", 47.34), "power": wt("power", 48.64), "trees1": wt("trees", 50.46), "painted": wt("painted", 51.34), "love_trees": wt("love", 53.38),
    "blue1": wt("blue", 55.38), "rich": wt("rich", 57.14), "worshipped": wt("worshipped", 57.84), "sun": wt("sun", 60.32), "softer": wt("softer", 60.72),
    "soothed": wt("soothed", 61.82), "friends": wt("friends", 63.06), "lie": wt("lie", 64.70), "objects": wt("objects", 66.48), "anger": wt("anger", 67.06),
    "belong": wt("belong", 68.28), "heart2": wt("heart", 70.20), "soul": wt("soul", 70.68), "do": wt("do", 71.80), "no": wt("no", 73.62),
    "who1": wt("who", 74.48), "mourning": wt("mourning", 75.96), "black": wt("black", 77.12), "who2": wt("who", 77.56), "tears": wt("tears", 78.40),
    "beauty": wt("beauty", 79.34), "ancient": wt("ancient", 80.08), "blue2": wt("blue", 81.14), "sky": wt("sky", 82.82), "ocean": wt("ocean", 83.34),
    "grieving": wt("grieving", 83.70), "distracted": wt("distracted", 86.32), "clues": wt("clues", 88.26), "hunt": wt("hunt", 90.56),
    "treasure2": wt("treasure", 91.28), "in_you": wt("you", 92.14), "world": wt("world", 93.74), "through": wt("through", 95.40),
    "wake2": wt("wake", 96.64), "bed": wt("bed", 97.30), "finally": wt("finally", 97.68), "coming": wt("coming", 98.56), "forget": wt("forget", 101.16),
    "guess": wt("guess", 102.98), "up_to_you": wt("you", 103.84), "speech_end": words[-1]["e"], "end": round(dur, 4)}
tl = []
for i, (sid, name, s) in enumerate(scenes):
    e = scenes[i + 1][2] if i + 1 < len(scenes) else round(dur, 4)
    spoken = " ".join(w["w"] for w in words if s <= w["s"] < e)
    tl.append({"id": sid, "name": name, "start": s, "end": e, "spoken": spoken, "music_db": lvl(s, e)})
json.dump({"fps": 24, "duration_s": round(dur, 4), "frames": int(np.ceil(dur * 24)), "cues": keys, "scenes": tl, "pauses": pauses},
          open(A + "timeline.json", "w"), indent=1)
beats = [
    {"from": 0.0, "to": 9.6, "emotion": "curiosity / warmth", "intensity": 0.35},
    {"from": 9.6, "to": 13.3, "emotion": "discomfort, deflection", "intensity": 0.45},
    {"from": 13.3, "to": 20.7, "emotion": "shock -> concern", "intensity": 0.6, "note": "'the music stops' at %.2f s; bed level before/after: %s / %s dB" % (keys["music_stops"], lvl(13.4, 14.6), lvl(14.7, 16.4))},
    {"from": 20.7, "to": 38.7, "emotion": "bitterness, exhaustion, hurt (fast montage)", "intensity": 0.8},
    {"from": 38.7, "to": 45.1, "emotion": "flat despair, held silence", "intensity": 0.3, "note": "'The silence is profound' - longest held image"},
    {"from": 45.1, "to": 65.7, "emotion": "tenderness, wonder (trees, blue, sunset, love)", "intensity": 0.6},
    {"from": 65.7, "to": 74.6, "emotion": "gentle confrontation -> heart", "intensity": 0.65},
    {"from": 74.6, "to": 84.9, "emotion": "grief, recognition (funeral, blue)", "intensity": 1.0},
    {"from": 84.9, "to": 95.7, "emotion": "revelation, worth", "intensity": 0.8},
    {"from": 95.7, "to": 104.2, "emotion": "awakening, uncertainty -> quiet hope", "intensity": 0.5},
    {"from": 104.2, "to": round(dur, 2), "emotion": "release (ending music)", "intensity": 0.4},
]
json.dump({"beats": beats, "levels_db": {"0-3": lvl(0, 3), "13.4-14.6": lvl(13.4, 14.6), "14.7-16.4": lvl(14.7, 16.4), "42-45 silence": lvl(42, 45), "104.2-end music": lvl(104.2, dur)}},
          open(A + "emotional_beats.json", "w"), indent=1)
fig, ax = plt.subplots(figsize=(22, 5), dpi=110)
ax.plot(t, db, lw=0.5, color="#5a6f80")
ax.set_ylim(-70, 0); ax.set_xlim(0, dur)
for w in words:
    ax.axvspan(w["s"], w["e"], ymin=0.0, ymax=0.04, color="#d9a441" if not w["low_confidence"] else "#c0392b", lw=0)
for sc in tl:
    ax.axvline(sc["start"], color="#2c3e50", lw=0.6, alpha=0.6)
    ax.text(sc["start"] + 0.1, -3, sc["id"], fontsize=6, rotation=90, va="top")
ax.axvline(words[-1]["e"], color="#3E7BD6", lw=1.5); ax.text(words[-1]["e"] + 0.2, -60, "speech ends %.2f s" % words[-1]["e"], color="#3E7BD6")
ax.set_title("audio.mp3 - RMS (dBFS, 10 ms), words (gold; red = low confidence), scene starts")
fig.tight_layout(); fig.savefig(A + "audio_waveform.png")
print(json.dumps({"dur": dur, "samples": len(x), "levels": json.load(open(A + "emotional_beats.json"))["levels_db"], "music_stops": keys["music_stops"]}, indent=1))
