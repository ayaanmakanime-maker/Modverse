"""Looks for shaking: how far hands, head, elbows and hips jump to and fro within a few pictures. usage: jitter.py <names|all> [limit in mm]
A human hand does not turn round more than about four times a second; faster movement of more than a few millimetres is a mistake in the performance."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import numpy as np, glob, json, setview as SV
V2 = os.path.abspath(os.path.dirname(os.path.abspath(__file__)) + "/.."); N = sorted(os.path.basename(p)[:-4] for p in glob.glob(V2 + "/renders/perf/*.npz")) if sys.argv[1] == "all" else sys.argv[1].split(","); lim = float(sys.argv[2]) if len(sys.argv) > 2 else 6
for n in N:
    a = SV.Actor(n); D, X = a.bones; o = []
    for j in X:
        p = np.asarray(X[j]).astype(float).reshape(len(X[j]), -1)[:, -3:]; q = p.copy(); k = np.array([1, 2, 3, 2, 1]) / 9; s = np.stack([np.convolve(np.pad(p[:, c], 2, "edge"), k, "valid") for c in range(3)], 1); r = np.linalg.norm(p - s, axis=1); r[:2] = r[-2:] = 0; v = np.diff(p, axis=0); turn = np.array([v[i] @ v[i + 1] < 0 for i in range(len(v) - 1)]); big = np.array([min(np.linalg.norm(v[i]), np.linalg.norm(v[i + 1])) for i in range(len(v) - 1)]) * 1000; t = np.where(turn & (big > lim))[0]; o.append((len(t), r.max() * 1000, j, t[:5]))
    o.sort(key=lambda z: (-z[0], -z[1])); print(n.ljust(5), len(p), "|", "  ".join(f"{j}: {c} turns, {m:.0f} mm at {list(map(int, t))}" for c, m, j, t in o[:4]))
