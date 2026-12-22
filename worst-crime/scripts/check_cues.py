import json
c = json.load(open("config/film.json")); S = {s["id"]: s for s in c["scenes"]}
bad = [(k, v, S[k[:3]]["start"], S[k[:3]]["end"]) for k, v in c["cues"].items() if not S[k[:3]]["start"] - 0.05 <= v < S[k[:3]]["end"]]
print("cues outside their scene:", bad or "none", "| scenes", len(S), "| cues", len(c["cues"]))
