"""Stage 05 - storyboard document from the shot plan + the narration-derived timeline.

Reads storyboard/shot_plan.json and scenes/sparc/timeline.json; writes storyboard/storyboard.md.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TL = json.loads((ROOT / "scenes/sparc/timeline.json").read_text())
SHOTS = json.loads((ROOT / "storyboard/shot_plan.json").read_text())
FPS = TL["fps"]
SC = {s["id"]: s for s in TL["scenes"]}


def t_of(mark, scene):
    return SC[scene]["start_s"] if mark == "0" else TL["marks"][mark] / FPS


rows = []
for i, s in enumerate(SHOTS):
    first = i == 0 or SHOTS[i - 1]["scene"] != s["scene"]
    a = SC[s["scene"]]["start_s"] if first else t_of(s["mark"], s["scene"])
    nxt = SHOTS[i + 1] if i + 1 < len(SHOTS) else None
    b = t_of(nxt["mark"], nxt["scene"]) if nxt and nxt["scene"] == s["scene"] else SC[s["scene"]]["end_s"]
    sl = s["shot_language"]
    rows.append(f"| {s['id']} | {a:5.2f}–{b:5.2f} | {s['description']} | {sl['shot_size']} · {sl['camera_movement']} · {sl['lighting_key']} | {s['shot_intent']} |")

md = ["# SPARC — Engineer the Future · storyboard", "",
      f"1080×1920 · {FPS} fps · {TL['duration_s']:.2f} s. Times come from the recorded narration (word-level sync marks), not from a guess.",
      "All picture is original procedural 3D / motion graphics rendered in Remotion + three.js (see reports/MEDIA_MANIFEST.md for why no stock footage was used).",
      "The official logo appears only as supplied (S4b, S7b, and the watermark on every frame).", "",
      "## Scenes", "", "| Scene | In–Out (s) | Name |", "|---|---|---|"]
md += [f"| {s['id']} | {s['start_s']:.2f}–{s['end_s']:.2f} | {s['name']} |" for s in TL["scenes"]]
md += ["", "## Shots", "", "| Shot | Time (s) | Picture | Shot language | Intent |", "|---|---|---|---|---|", *rows, "",
       "## Emotional arc → music", "",
       "S1 tension (sub drone) · S2 curiosity (soft plucks) · S3 energy (kick + arps, hits on DETECT/DECIDE/EXECUTE) · "
       "S4 awe (drums drop, swell into the logo) · S5 groove · S6 inspiration (VI–III–i–VII + motif) · S7 build → drop on the logo → final impact.", ""]
(ROOT / "storyboard/storyboard.md").write_text("\n".join(md))
print("\n".join(md[:30]))
