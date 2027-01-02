"""Checks that his hands really arrive at the things they touch. usage: reachcheck.py <names|all>   -> per performance and hand: largest gap while in contact, and how far he would have to stand closer"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import numpy as np, acts2 as A, actlib2 as AL
import actlib2; N = list(actlib2.ACT) if sys.argv[1] == "all" else sys.argv[1].split(",")
for nm in N:
    r = AL.build(nm); p = next(x for x in r if hasattr(x, "touch")) if isinstance(r, tuple) else r
    for sd, (w, g) in getattr(p, "goal", {}).items():
        e = np.linalg.norm(p.X["hand." + sd] - g, axis=1) * (w > .995); i = int(e.argmax()); d = (g - p.X["hand." + sd])[i]; on = np.where(w > .995)[0]; print(nm, sd, "contact pictures", f"{on[0]}-{on[-1]}" if len(on) else "-", "| largest gap %.0f mm at picture %d, missing vector x %.0f y %.0f z %.0f mm" % (e[i] * 1000, i, *(d * 1000)), "| gap over time", " ".join("%.0f" % (x * 1000) for x in e[on[0]:on[-1] + 1:max(1, (len(on)) // 10)]) if len(on) else "")
