"""Mixing desk: a Bus keeps a dry signal and what it sends into two rooms. All times are film seconds."""
import sys, os; A_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [A_, os.path.join(A_, "..", "engine")]
from instr import *; import json
T_ = json.load(open(os.environ.get("TIMING", os.path.join(A_, "..", "scripts", "timing.json")))); END = T_["end"]; PAD = SR * 2; TOT = int(round(END * SR)) + 2 * PAD + SR * 4
class Bus:
    def __init__(s): s.x, s.hall, s.room = (np.zeros((TOT, 2), np.float32) for _ in range(3))
    def add(s, y, at, g=1.0, p=0.0, hall=0.0, room=0.0):
        """at: film time of the first sample"""
        y = pan(y, p) if y.ndim == 1 else y; i = PAD + int(round(at * SR)); j = max(0, -i); i = max(i, 0); y = y[j:]; n = min(len(y), TOT - i)
        if n <= 0: return s
        s.x[i:i + n] += y[:n] * g
        if hall: s.hall[i:i + n] += y[:n] * g * hall
        if room: s.room[i:i + n] += y[:n] * g * room
        return s
    def rev(s, y, at, g=1.0, **k): return s.add(y[::-1], at - len(y) / SR, g, **k)                # ends exactly at a moment
    def cut(s, a, b, fin=.02, fout=.05, to=0.0):
        """silence (or a lower level) between two moments, also for the rooms"""
        i, j = PAD + int(a * SR), PAD + int(b * SR); m, n = int(fin * SR), int(fout * SR); e = np.concatenate([np.linspace(1, to, m), np.full(max(j - i - m - n, 0), to), np.linspace(to, 1, n)])[:, None].astype(np.float32)
        for q in (s.x, s.hall, s.room): q[i:i + len(e)] *= e[:len(q) - i]
        return s
    def auto(s, pts):
        """loudness curve: (time, factor)"""
        t = (np.arange(TOT) - PAD) / SR; e = np.interp(t, [p[0] for p in pts], [p[1] for p in pts])[:, None].astype(np.float32); s.x *= e; s.hall *= e; s.room *= e; return s
    def out(s, hall=1.0, room=1.0):
        H_, R_ = ir(2.6, 6500, 3), ir(.7, 9000, 4); w = np.stack([fftconvolve(s.hall[:, c], H_[:, c])[:TOT] * hall + fftconvolve(s.room[:, c], R_[:, c])[:TOT] * room for c in (0, 1)], 1); return s.x + w
