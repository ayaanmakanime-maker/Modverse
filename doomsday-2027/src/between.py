"""True slow motion: paints the picture that lies between two film pictures at exactly the moment the cut asks for. RIFE v4.6 (MIT licence, rife-ncnn-vulkan, runs on the CPU).
   python src/smooth.py need ; python src/between.py path/to/rife-ncnn-vulkan [workers [shot ...]]     -> renders/v3/mid/<shot>/<source frame>_<48ths>.jpg, existing ones are kept
Calm shots can do without: there smooth.py's own optical flow gives the same picture (measured on eye, church and cowl: 47 to 60 dB apart). Fire, lightning and waving cloth need it."""
import os, sys, json, subprocess, time, cv2
from concurrent.futures import ThreadPoolExecutor, as_completed
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); V3 = f"{ROOT}/renders/v3"
def main():
    exe = os.path.abspath(sys.argv[1]); J = int(sys.argv[2]) if len(sys.argv) > 2 else 4; need = json.load(open(f"{V3}/need.json")); need = {n: need[n] for n in (sys.argv[3:] or need)}; T = []; t0 = time.time()
    for n, L in need.items():
        d = f"{ROOT}/renders/cf/{n}" if n.startswith("a_") else f"{ROOT}/renders/wf/{n}"; fr = sorted(int(f[:5]) for f in os.listdir(d) if f[:5].isdigit() and f.endswith(".jpg")); os.makedirs(f"{V3}/mid/{n}", exist_ok=True); os.makedirs(f"{V3}/low/{n}", exist_ok=True)
        for i in sorted({i + k for i, _ in L for k in (0, 1)}):
            p = f"{V3}/low/{n}/{fr[i]:05d}.png"
            if not os.path.exists(p): im = cv2.imread(f"{d}/{fr[i]:05d}.jpg"); cv2.imwrite(p, cv2.resize(im, (960, round(960 * im.shape[0] / im.shape[1])), interpolation=cv2.INTER_AREA))
        T += [(n, fr[i], fr[i + 1], q) for i, q in L if not os.path.exists(f"{V3}/mid/{n}/{fr[i]:05d}_{q:02d}.jpg")]
    def one(a):
        n, x, y, q = a; o = f"{V3}/mid/{n}/{x:05d}_{q:02d}"; r = subprocess.run([exe, "-0", f"{V3}/low/{n}/{x:05d}.png", "-1", f"{V3}/low/{n}/{y:05d}.png", "-o", o + ".tmp.png", "-s", f"{q / 48:.5f}", "-m", os.path.join(os.path.dirname(exe), "rife-v4.6"), "-g", "-1", "-j", "1:1:1"], capture_output=True, text=True)
        im = cv2.imread(o + ".tmp.png")
        if im is None: raise SystemExit(r.stderr[-400:])
        cv2.imwrite(o + ".tmp.jpg", im, [1, 96]); os.replace(o + ".tmp.jpg", o + ".jpg"); os.remove(o + ".tmp.png")
    print("@@ to do", len(T), flush=True)
    with ThreadPoolExecutor(J) as ex:
        for k, f in enumerate(as_completed([ex.submit(one, a) for a in T])): f.result(); (k + 1) % 100 == 0 and print(f"@@ {k + 1}/{len(T)} {time.time() - t0:.0f} s", flush=True)
    print("== all in-between pictures done", flush=True)
if __name__ == "__main__": main()
