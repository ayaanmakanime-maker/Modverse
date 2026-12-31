"""Supplied clips and pages -> working pictures in renders/cf/<name>/<source frame>.jpg: cropped to the part the film uses and enlarged four times. Doom's mask, armour, scenery, comics and
animation go through Real-ESRGAN (realesr-general-x4v3, BSD licence, runs on the CPU); shots with an actor's face are only enlarged with a normal filter, so no face is ever redrawn.
   python src/up.py model.pth name [name ...]      (needs torch)      data/clips.json lists the clips"""
import sys, os, json, time, cv2, numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); CL = json.load(open(f"{ROOT}/data/clips.json"))
os.environ.get('TORCH_SITE') and sys.path.append(os.environ['TORCH_SITE'])
import torch, torch.nn as nn, torch.nn.functional as F
class Net(nn.Module):
    def __init__(s, nf=64, nc=32, up=4):
        super().__init__(); s.up = up; b = [nn.Conv2d(3, nf, 3, 1, 1), nn.PReLU(nf)]
        for _ in range(nc): b += [nn.Conv2d(nf, nf, 3, 1, 1), nn.PReLU(nf)]
        s.body = nn.ModuleList(b + [nn.Conv2d(nf, 3 * up * up, 3, 1, 1)]); s.ps = nn.PixelShuffle(up)
    def forward(s, x):
        o = x
        for m in s.body: o = m(o)
        return s.ps(o) + F.interpolate(x, scale_factor=s.up, mode="nearest")
def main(model, names):
    torch.set_num_threads(int(os.environ.get("TH", 4))); net = Net(); sd = torch.load(model, map_location="cpu", weights_only=True); net.load_state_dict(sd.get("params", sd.get("params_ema", sd))); net.eval().to(memory_format=torch.channels_last)
    def sr(f):
        with torch.inference_mode(), torch.autocast("cpu", torch.bfloat16, enabled=os.environ.get("BF") == "1"): y = net(torch.from_numpy(f[..., ::-1].astype(np.float32) / 255).permute(2, 0, 1)[None].contiguous(memory_format=torch.channels_last))
        return (y[0].float().clamp(0, 1).permute(1, 2, 0).numpy()[..., ::-1] * 255 + .5).astype(np.uint8)
    def plain(f, z=1): g = cv2.resize(f, (round(f.shape[1] * z) * 4, round(f.shape[0] * z) * 4), interpolation=cv2.INTER_LANCZOS4); return cv2.addWeighted(g, 1.55, cv2.GaussianBlur(g, (0, 0), 3.2), -.55, 0)
    for nm in names:
        c = CL[nm]; d = f"{ROOT}/renders/cf/{nm}"; os.makedirs(d, exist_ok=True); p = f"{ROOT}/assets/{c['file']}"; t = time.time(); m = 0
        if p.endswith(".webp"): im = cv2.imread(p); L = [(0, im)]
        else: cap = cv2.VideoCapture(p); L = ((k, None) for k in range(c["a"], c["b"] + 1, c.get("step", 1)))
        for k, f in L:
            o = f"{d}/{k:05d}.jpg"
            if os.path.exists(o): continue
            if f is None:
                cap.set(1, k); ok, f = cap.read()
                if not ok: continue
            x0, y0, x1, y1 = c["box"]; f = f[y0:y1, x0:x1]
            s = c["lr"] / f.shape[0] if c.get("lr") else 1; ai = c.get("sr", 1); f = cv2.resize(f, None, fx=s, fy=s, interpolation=cv2.INTER_AREA) if s != 1 and ai else f
            cv2.imwrite(o + ".tmp.jpg", sr(f) if ai else plain(f, s), [1, 94]); os.replace(o + ".tmp.jpg", o); m += 1
        print(f"@@ {nm} {m} pictures {time.time() - t:.0f} s", flush=True)
if __name__ == "__main__": main(sys.argv[1], sys.argv[2:] or list(CL))
