"""Times of the spoken words (no graphics libraries, so Blender can use it too). W(line, word, k, end): film time at which the k-th such word of a line starts or ends; E(line): end of a line."""
import os, json
V2 = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); FPS = 30; T = json.load(open(V2 + "/scripts/timing.json")); LN = {l["id"]: l for l in T["lines"]}; END = T["end"]
def _n(w): return "".join(c for c in w.lower() if c.isalnum())
def W(line, word=None, k=0, end=False):
    l = LN[line]
    if word is None: return l["t1"] if end else l["t0"]
    m = [w for w in l["words"] if _n(w[0]) == _n(word)] or [w for w in l["words"] if _n(w[0]).startswith(_n(word))]
    if len(m) <= k: raise KeyError(f"{line}: {word}")
    return m[k][2] if end else m[k][1]
def E(line): return LN[line]["t1"]
