"""Builds config/film.json: scene timeline (cuts snapped to the 12 Hz drawing grid), word cues and the quoted-dialogue
windows used for mouth flaps. Reads analysis/whisper_raw.json (word timestamps)."""
import json

SC = [
    ("S01", "Three Years", 0.00), ("S02", "Incoming Call", 2.25), ("S03", "Which Bloody Bulb", 4.17), ("S04", "The Lighting Aisle", 8.50),
    ("S05", "Nine Hundred", 11.25), ("S06", "Is It a Screw?", 14.42), ("S07", "Not Particularly Close", 15.92), ("S08", "He Laughs", 19.33),
    ("S09", "Oh No", 20.25), ("S10", "Extension Leads", 23.75), ("S11", "How Long", 26.42), ("S12", "About a Minute", 28.58),
    ("S13", "A Minute", 30.42), ("S14", "Longer Than That", 31.92), ("S15", "Every Sunday", 35.08), ("S16", "The Computer", 38.50),
    ("S17", "Escape, Space Bar", 41.08), ("S18", "A Map of Japan", 44.08), ("S19", "Every Week", 46.58), ("S20", "While I've Got You, Son", 48.33),
    ("S21", "Sorry", 51.50), ("S22", "Thirty Years of Aeroplanes", 56.33), ("S23", "He Knew", 60.50), ("S24", "Aisle Seven", 63.83),
    ("S25", "Crying Into Bulbs", 65.75), ("S26", "A Hand", 69.50), ("S27", "An Excuse", 73.00), ("S28", "The Click", 75.75),
    ("S29", "The Line Goes Dead", 77.25), ("S30", "Pull Over", 79.00), ("S31", "Six Months", 82.42), ("S32", "You All Right, Mate?", 84.00),
    ("S33", "The Empty Seat", 88.00), ("S34", "You Smile", 89.92), ("S35", "Light Bulbs", 93.92), ("S36", "The Hall Light", 96.67)]
DUR = 101.256979  # decoded duration of audio.mp3 (4,860,335 samples at 48 kHz)
FPS = 24
NF = 2431  # ceil(DUR * FPS): the video covers the whole audio
END = NF / FPS

import os
if os.path.exists("analysis/word_timestamps.json"):  # corrected words (see analyse_audio.py), cues keyed on the raw spelling
    words = [dict(w=w.get("corrected_from", w["w"]), shown=w["w"], s=w["s"], e=w["e"]) for w in json.load(open("analysis/word_timestamps.json"))["words"]]
else:
    raw = json.load(open("analysis/whisper_raw.json"))
    words = [dict(w=w["w"], shown=w["w"], s=w["s"], e=w["e"]) for s in raw["segments"] for w in s["words"]]
norm = lambda s: s.strip().lower().strip(",.?!")


def wt(word, near):
    c = [w for w in words if norm(w["w"]) == norm(word) and abs(w["s"] - near) < 2.0]
    assert c, (word, near)
    return round(min(c, key=lambda w: abs(w["s"] - near))["s"], 2)


scenes = []
for i, (sid, name, st) in enumerate(SC):
    st = round(round(st * 12) / 12, 4)
    en = round(round(SC[i + 1][2] * 12) / 12, 4) if i + 1 < len(SC) else round(END, 4)
    spoken = " ".join(w["shown"].strip() for w in words if st <= (w["s"] + w["e"]) / 2 < en)
    scenes.append({"id": sid, "name": name, "start": st, "end": en, "spoken": spoken})

C = {"dies": ("dies", 1.64), "phone": ("phone", 2.76), "dad1": ("dad", 5.82), "bloody": ("bloody", 6.46), "hall": ("hall", 7.88),
     "lighting": ("lighting", 10.42), "nine": ("900", 12.02), "bastards": ("bastards", 13.24), "screw": ("screw", 15.48),
     "dontknow": ("don't", 16.62), "close": ("close", 18.28), "laughs": ("laughs", 19.76), "realize": ("realize", 21.06), "oh": ("oh", 22.22),
     "sit": ("sit", 24.22), "leads": ("leads", 25.84), "howlong": ("how", 27.14), "minute1": ("minute", 30.0), "minute2": ("minute", 31.32),
     "longer": ("longer", 32.38), "phone2": ("phone", 33.86), "sunday": ("sunday", 36.04), "football": ("football", 37.30), "computer": ("computer", 39.98),
     "escape": ("escape", 41.76), "space": ("space", 43.18), "hell": ("hell", 44.88), "japan": ("japan", 45.92), "fix": ("fix", 47.66),
     "got1": ("got", 49.86), "things": ("things", 50.78), "sorry": ("sorry", 52.76), "impatient": ("impatient", 53.58), "thick": ("thick", 55.68),
     "thirty": ("30", 57.98), "aeroplanes": ("airplanes", 59.24), "knew": ("knew", 60.92), "spacebar2": ("space", 61.84), "aisle": ("aisle", 65.04),
     "crying": ("crying", 65.86), "bulbs": ("bulbs", 68.08), "hand": ("hand", 72.28), "excuse": ("excuse", 74.28), "click": ("click", 76.76),
     "dead": ("dead", 78.12), "pull": ("pull", 80.42), "ring": ("ring", 81.44), "brother": ("brother", 81.98), "six": ("six", 82.86),
     "answers": ("answers", 84.68), "worried": ("worried", 85.38), "mate": ("mate", 86.5), "whatsup": ("what's", 87.12), "seat": ("seat", 89.38),
     "smile": ("smile", 90.2), "listen": ("listen", 91.82), "gotyou": ("got", 92.82), "lightbulbs": ("light", 95.36)}
cues = {k: wt(*v) for k, v in C.items()}
cues["speech_end"] = round(words[-1]["e"], 2)
cues["end"] = round(DUR, 4)

# quoted dialogue (all read by the narrator): who "speaks" on screen, for mouth flaps
dialogue = [
    {"who": "son", "from": 5.82, "to": 8.08}, {"who": "dad", "from": 15.00, "to": 15.76},
    {"who": "son", "from": 16.44, "to": 19.10}, {"who": "dad", "from": 29.54, "to": 30.26},
    {"who": "son", "from": 41.26, "to": 42.12}, {"who": "son", "from": 42.58, "to": 43.78}, {"who": "son", "from": 44.20, "to": 46.24},
    {"who": "dad", "from": 49.60, "to": 51.08}, {"who": "son", "from": 52.30, "to": 56.04}, {"who": "dad", "from": 57.04, "to": 59.72},
    {"who": "dad", "from": 60.88, "to": 62.90}, {"who": "bro", "from": 86.08, "to": 87.52}, {"who": "son", "from": 91.82, "to": 96.06}]

cfg = {
    "title": "While I've Got You",
    "audio": {"file": "audio.mp3", "sha256": "ee5d94bbc00488dd753bca0316cd4893846a20d85d87e1b6d8c6365279730e8a", "codec": "mp3",
              "sample_rate": 48000, "channels": 1, "bitrate_kbps": 192, "duration_s": DUR,
              "policy": "read-only (chmod 444); only ever stream-copied or decoded, never re-written"},
    "render": {"width": 1080, "height": 1920, "fps": FPS, "frames": NF, "video_duration_s": round(END, 4),
               "cadence": "everything on twos (12 drawings a second), camera included, as measured in the reference",
               "workers": 4, "crf_preview": 20, "crf_final": 14, "grain": 5, "overscan": 1.03},
    "style": {"ink": "#15152b", "outline": "about 5 px (wide shots) to 13 px (close-ups) at 1080 wide, scaled with the drawing",
              "notes": "flat fills, one hard-edged cel shade per form, blush ovals with hatch lines, gradient skies with star dots, light grain"},
    "scenes": scenes, "cues": cues, "dialogue": dialogue}
json.dump(cfg, open("config/film.json", "w"), indent=1)
for s in scenes:
    print(s["id"], s["start"], s["end"], round(s["end"] - s["start"], 2), s["name"], "|", s["spoken"])
print("frames", NF, END)
