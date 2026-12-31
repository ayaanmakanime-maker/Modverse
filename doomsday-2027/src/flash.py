"""Where a film flashes too much.   python src/flash.py film.mkv   -> the light of every shot, the moments where a quarter of the picture jumps, and every second over the limit (3 pairs)"""
import subprocess, sys, os, numpy as np
os.environ.setdefault("S", ".4"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import timeline as TL
def load(p, w=108, h=192):
    F = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-vf", f"scale={w}:{h}:flags=area,format=rgb24", "-f", "rawvideo", "-"], capture_output=True).stdout, np.uint8).reshape(-1, h, w, 3); v = F / 255.0; return np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4) @ np.array([.2126, .7152, .0722])
def main(p):
    lin = load(p); fps = 60; B = lin.reshape(len(lin), 16, 12, 9, 12).mean((2, 4)).reshape(len(lin), -1); dirn = np.zeros(B.shape[1], int); ev = np.zeros((len(B), B.shape[1]), np.int8); ext = B[0].copy()
    for n in range(1, len(B)):
        up, dn = B[n] - ext >= .10, ext - B[n] >= .10; dark = np.minimum(B[n], ext) < .80; u = up & dark & (dirn <= 0); d = dn & dark & (dirn >= 0); ev[n][u] = 1; ev[n][d] = -1; dirn[u] = 1; dirn[d] = -1; ext = np.where(u | d, B[n], np.where(dirn > 0, np.maximum(ext, B[n]), np.where(dirn < 0, np.minimum(ext, B[n]), ext)))
    k, last, tog = 0, 0, []
    while k < len(ev):
        w3 = ev[k:k + 3]; up, dn = float((w3 > 0).any(0).mean()), float((w3 < 0).any(0).mean()); s = 1 if up >= dn else -1
        if max(up, dn) >= .25: tog += [(k, s, max(up, dn))] if s != last else []; last = s; k += 3
        else: k += 1
    share = np.array([np.mean((np.abs(ev[n:n + fps]).sum(0) // 2) >= 4) for n in range(len(ev))]); at = np.array([q[0] for q in tog] or [-999]); cnt = np.array([((at >= n) & (at < n + fps)).sum() for n in range(len(ev))]); bad = (share >= .25) | (cnt > 6); r = []; n = 0
    print("over the limit (first frames of the bad seconds):", [(int(q[0]), int(q[-1]), round(float(share[q].max()), 2), int(cnt[q].max()) / 2) for q in np.split(np.where(bad)[0], np.where(np.diff(np.where(bad)[0]) > 1)[0] + 1) if len(q)]); jumps = {}
    F0 = [round(TL.sec(s["b"]) * 60) for s in TL.SLOTS] + [len(lin)]
    for i, s in enumerate(TL.SLOTS):
        a, b = F0[i], F0[i + 1]; hot = bad[max(0, a - 59):b].any()
        if hot: print(f"{'*' if hot else ' '} {s['b']:6.2f} {a:5d}-{b:<5d} {s['scene'] + ':' + str(s['a'].get('n', s['a'].get('name', ''))):16s} light {lin[a:b].mean():.3f}  start {lin[a:a + 3].mean():.3f} end {lin[b - 3:b].mean():.3f}  top quarter {np.quantile(lin[a:b].mean(0), .75):.2f}  g={s['a'].get('g')}  jumps", [(int(q[0]), "+-"[q[1] < 0], round(q[2], 2)) for q in tog if a <= q[0] < b])
if __name__ == "__main__": main(sys.argv[1])
