"""Film pictures are 2.4 times as wide as they are high; a phone screen is 1.8 times as high as it is wide. Instead of zooming in, this paints what lies just above and below the picture
(sky, floor, darkness) with LaMa (big-lama, Apache-2.0 licence, runs on the CPU). The film picture itself is not touched: it is laid over the painted canvas later, with a soft seam.
   STEP=2 python src/extend.py lama.pt out_dir name[:first:last] ...        (needs torch, TORCH_SITE)      -> out_dir/<name>/<source frame>.jpg, 640 wide, film picture in the middle"""
import os, sys, time, cv2, numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.environ.get("TORCH_SITE") and sys.path.append(os.environ["TORCH_SITE"])
import torch
W, UP, DN = 640, .40, .46   # canvas width; how much is painted above and below, as a share of the picture height
def size(h, w): hh = round(W * h / w); t = int(round(hh * UP)); H = hh + t + int(round(hh * DN)); return hh, t, H + (-H) % 8
def main(model, out, names):
    torch.set_num_threads(int(os.environ.get("TH", 3))); M = torch.jit.load(model, map_location="cpu").eval()
    for q in names:
        n, a, b = (q.split(":") + ["", ""])[:3]; src = f"{ROOT}/renders/wf/{n}" if os.path.isdir(f"{ROOT}/renders/wf/{n}") and not n.startswith(("a_", "c_")) else f"{ROOT}/renders/cf/{n}"
        fs = [f for f in sorted(os.listdir(src)) if f.endswith(".jpg") and (not a or int(a) <= int(f[:5]) <= int(b))]; st = int(os.environ.get("STEP", 1)); fs = fs[::st] + ([fs[-1]] if (len(fs) - 1) % st else []); os.makedirs(f"{out}/{n}", exist_ok=True); t0 = time.time(); k = 0
        for f in fs:
            o = f"{out}/{n}/{f}"
            if os.path.exists(o): continue
            im = cv2.imread(f"{src}/{f}"); hh, t, H = size(*im.shape[:2]); s = cv2.resize(im, (W, hh), interpolation=cv2.INTER_AREA); c = np.zeros((H, W, 3), np.float32); c[t:t + hh] = s[..., ::-1] / 255.; m = np.ones((H, W), np.float32); m[t + 2:t + hh - 2] = 0
            with torch.inference_mode(): y = M(torch.from_numpy(c).permute(2, 0, 1)[None].contiguous(), torch.from_numpy(m)[None, None])
            y = (y[0].permute(1, 2, 0).numpy()[..., ::-1] * 255 + .5).clip(0, 255).astype(np.uint8); cv2.imwrite(o + ".tmp.jpg", y, [1, 95]); os.replace(o + ".tmp.jpg", o); k += 1
        print(f"@@ {n} {k} pictures {time.time() - t0:.0f} s", flush=True)
if __name__ == "__main__": main(sys.argv[1], sys.argv[2], sys.argv[3:])
