"""Time and tools shared by all shots of an episode: cues from the spoken words, presenter layers, shot registry, transitions, captions."""
import json
from elements import *
FPS = 30; T = json.load(open(os.environ.get("TIMING", R + "/scripts/timing.json"))); LN = {l["id"]: l for l in T["lines"]}; END = T["end"]
def _n(w): return "".join(c for c in w.lower() if c.isalnum())
def W(line, word=None, k=0, end=False):
    """film time at which a word starts (or ends); word: text or index"""
    l = LN[line]
    if word is None: return l["t1"] if end else l["t0"]
    if isinstance(word, int): w = l["words"][word]; return w[2] if end else w[1]
    m = [w for w in l["words"] if _n(w[0]).startswith(_n(word))]
    if len(m) <= k: raise KeyError(f"{line}: {word}")
    return m[k][2] if end else m[k][1]
def E(line): return LN[line]["t1"]
FREEZE = 2.62; COUNT = (.30, 1.06, 1.82)
SHOTS = []
def shot(name, a, b):
    """registers a picture function f(t, s) that is used from a to b (film seconds)"""
    def go(f): SHOTS.append((name, a, b, f)); return f
    return go
NXDIR = os.environ.get("NXDIR", R + "/renders/nexus")
def stage(loc, look_, lens=50, roll=0.0, t=0.0, q=1.0, **k): return Stage(loc, look_, lens, roll, int(round(1080 * q)), int(round(1920 * q)), t, **k)
def onshot(t, a): return int(round((t - a) * FPS))
def u(a, b, t): return float(s5(a, b, t))
def sm(a, b, t): return float(ss(a, b, t))
def sp(t, f=2.6, z=.55): return float(spring(t, f, z)) if t > 0 else 0.0
def nx(s, name, t, start, depth, **k):
    """NEXUS in a shot: frame number counts from the start time a of his performance"""
    i = onshot(t, start); d = f"{NXDIR}/{name}"
    if not os.path.isdir(d): return s
    have = _have(d)
    if not have: return s
    j = min(have, key=lambda x: abs(x - i)) if i not in have else i
    return nexus(s, d, j, depth, **k) if abs(j - i) <= int(os.environ.get("NXTOL", 1)) else s
@functools.lru_cache(64)
def _have(d): return frozenset(int(f[:-4]) for f in os.listdir(d) if f.endswith(".exr") and f[:-4].isdigit())
