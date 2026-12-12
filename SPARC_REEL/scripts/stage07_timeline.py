"""Stage 07 - scene timeline from the real narration.

Reads voiceover/words.json + beats.json and configuration/scenes.yaml (scene cut rules expressed
as word anchors), writes scenes/sparc/timeline.json (frames) and storyboard/scene_timeline.md.
Scene timings therefore follow the actual voice, never the other way round.
"""
import json
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
CFG = yaml.safe_load((ROOT / "configuration/sparc.yaml").read_text())
SC = yaml.safe_load((ROOT / "configuration/scenes.yaml").read_text())
FPS = CFG["video"]["fps"]
words = json.loads((ROOT / "voiceover/words.json").read_text())
beats = json.loads((ROOT / "voiceover/beats.json").read_text())
total = beats["duration"]


def anchor(spec):
    """'0', '12.5', 'word:room', 'word:SPARC#2' (2nd occurrence), 'word:leave@end', 'end', with +/- offsets."""
    if isinstance(spec, (int, float)):
        return float(spec)
    off = 0.0
    m = re.search(r"([+-]\d+(?:\.\d+)?)$", spec)
    if m and spec != m.group(1):
        off = float(m.group(1))
        spec = spec[: m.start()]
    if spec == "end":
        return total + off
    if spec.startswith("word:"):
        key = spec[5:]
        at_end = key.endswith("@end")
        key = key.replace("@end", "")
        nth = 1
        if "#" in key:
            key, n = key.split("#")
            nth = int(n)
        hits = [w for w in words if w["text"].strip(".,?!—:;") == key]  # case-sensitive
        if len(hits) < nth:
            raise SystemExit(f"anchor not found: {spec}")
        w = hits[nth - 1]
        return (w["end"] if at_end else w["start"]) + off
    return float(spec) + off


f = lambda s: int(round(s * FPS))
scenes = []
for s in SC["scenes"]:
    a, b = anchor(s["start"]), anchor(s["end"])
    scenes.append({"id": s["id"], "name": s["name"], "from": f(a), "to": f(b), "durationInFrames": f(b) - f(a),
                   "start_s": round(a, 3), "end_s": round(b, 3)})
marks = {k: f(anchor(v)) for k, v in SC.get("marks", {}).items()}
out = {
    "fps": FPS, "durationInFrames": f(total), "duration_s": total,
    "scenes": scenes, "marks": marks,
    "words": [{"text": w["text"], "beat": w["beat"], "f": f(w["start"]), "fe": f(w["end"])} for w in words],
    "beats": [{**b, "f": f(b["start"]), "fe": f(b["end"])} for b in beats["beats"]],
}
(ROOT / "scenes/sparc/timeline.json").write_text(json.dumps(out, indent=1))

md = ["# SPARC — scene timeline (generated from the recorded narration)", "",
      f"Total: {total:.2f} s · {f(total)} frames @ {FPS} fps", "",
      "| Scene | Name | In (s) | Out (s) | Dur (s) | Narration |", "|---|---|---|---|---|---|"]
for s in scenes:
    vo = " ".join(b["text"] for b in beats["beats"] if s["start_s"] - 0.3 <= b["start"] < s["end_s"])
    md.append(f"| {s['id']} | {s['name']} | {s['start_s']:.2f} | {s['end_s']:.2f} | {s['end_s'] - s['start_s']:.2f} | {vo} |")
md += ["", "## Sync marks (frame)", ""] + [f"- `{k}`: {v} ({v / FPS:.2f} s)" for k, v in marks.items()]
(ROOT / "storyboard/scene_timeline.md").write_text("\n".join(md) + "\n")
print("\n".join(md))
