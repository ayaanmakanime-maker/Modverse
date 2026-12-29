"""Captions as an .srt file (they are also drawn into the picture)."""
import json, os
R = os.path.abspath(os.path.join(os.path.dirname(__file__), "..")); D = json.load(open(f"{R}/data/ep01.cues.json")); t = lambda f: "%02d:%02d:%02d,%03d" % (f // 86400, f // 1440 % 60, f // 24 % 60, round(f % 24 * 1000 / 24))
q = [k for c in D["cues"] for k in c["captions"]]; os.makedirs(f"{R}/output", exist_ok=True)
open(f"{R}/output/FLEX_RAJA_Ep01_hi.srt", "w").write("\n".join(f"{i}\n{t(k['from'])} --> {t(k['to'])}\n{k['text']}\n" for i, k in enumerate(q, 1))); print(len(q), "captions")
