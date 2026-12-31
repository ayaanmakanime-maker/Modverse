"""Comic panels for version 3 -> renders/v3/still/<name>.jpg (+ _d.png depth, .json size): speech bubbles painted out, the picture painted on above and below until it fills a phone screen, a depth map for a
moving camera. Real-ESRGAN enlarges, LaMa paints, Depth Anything V2 small (Apache-2.0) measures depth; all run on the CPU.      python src/still.py esrgan.pth lama.pt depth.onnx name ..."""
import os, sys, json, cv2, numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.environ.get("TORCH_SITE") and sys.path.append(os.environ["TORCH_SITE"])
import torch
from up import Net
# file, crop, bubbles (x0, y0, x1, y1 as shares of the crop; near-white areas inside are painted out), how much to paint on above and below (share of the height), dark = lines that glare are dimmed
C = dict(c_god=("038_God_Emperor", (0, 3, 650, 289), [(0, 0, .42, .80)], .30, .30), c_statue=("027_Doom_Lightning", (0, 0, 650, 753), [], .16, .16), c_mask=("039_Throne", (416, 4, 650, 273), [(0, 0, 1, .34), (.52, .50, 1, .90)], .24, .24),
         c_page=("040_White_Mask", (0, 4, 500, 529), [(.86, .02, 1, .11), (0, .72, .24, .84)], 0, 0), c_seat=("033_Doom_and_Strange", (0, 0, 500, 430), [(0, 0, .66, .42)], .28, .30), c_trio=("008_Doom_and_Beyonders", (0, 0, 650, 219), [(0, 0, .27, .48)], .42, .42))
def main(es, la, dm, names):
    torch.set_num_threads(int(os.environ.get("TH", 4))); net = Net(); sd = torch.load(es, map_location="cpu", weights_only=True); net.load_state_dict(sd.get("params", sd)); net.eval(); M = torch.jit.load(la, map_location="cpu").eval(); O = f"{ROOT}/renders/v3/still"; os.makedirs(O, exist_ok=True)
    def sr(f):
        with torch.inference_mode(), torch.autocast("cpu", torch.bfloat16): y = net(torch.from_numpy(f[..., ::-1].astype(np.float32) / 255).permute(2, 0, 1)[None])
        return (y[0].float().clamp(0, 1).permute(1, 2, 0).numpy()[..., ::-1] * 255 + .5).astype(np.uint8)
    def fill(im, m):
        h, w = im.shape[:2]; z = min(1, 1100 / w); hh, ww = int(h * z) // 8 * 8, int(w * z) // 8 * 8; a = cv2.resize(im, (ww, hh), interpolation=cv2.INTER_AREA); b = cv2.resize(m, (ww, hh), interpolation=cv2.INTER_NEAREST) > 0
        with torch.inference_mode(): y = M(torch.from_numpy(a[..., ::-1].astype(np.float32) / 255).permute(2, 0, 1)[None].contiguous(), torch.from_numpy(b.astype(np.float32))[None, None])
        y = (y[0].permute(1, 2, 0).numpy()[..., ::-1] * 255).clip(0, 255).astype(np.uint8); y = cv2.resize(y, (w, h), interpolation=cv2.INTER_CUBIC); y = cv2.addWeighted(y, 1.5, cv2.GaussianBlur(y, (0, 0), 2.2), -.5, 0); s = cv2.GaussianBlur(cv2.dilate(m, np.ones((5, 5), np.uint8)), (0, 0), 2.5)[..., None] / 255.; return (im * (1 - s) + y * s).astype(np.uint8)
    for n in names:
        f, (x0, y0, x1, y1), B, up, dn = C[n]; im = sr(cv2.imread(f"{ROOT}/assets/comics/{f}.webp")[y0:y1, x0:x1]); h, w = im.shape[:2]; m = np.zeros((h, w), np.uint8)
        for (a, b, c, d) in B:
            q = (int(a * w), int(b * h), int(c * w), int(d * h)); g = im[q[1]:q[3], q[0]:q[2]].min(2) > 232; k = cv2.morphologyEx(g.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8)); num, lab, st, _ = cv2.connectedComponentsWithStats(k)
            for j in range(1, num):
                if st[j, 4] > .004 * w * h: c_ = (lab == j).astype(np.uint8); cs, _ = cv2.findContours(c_, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE); cv2.drawContours(c_, cs, -1, 1, -1); m[q[1]:q[3], q[0]:q[2]] |= cv2.dilate(c_, np.ones((23, 23), np.uint8)) * 255
        if m.any(): im = fill(im, m)
        t, b = int(up * h), int(dn * h)
        if t or b: c = np.zeros((h + t + b, w, 3), np.uint8); c[t:t + h] = im; k = np.full(c.shape[:2], 255, np.uint8); k[t + 6:t + h - 6] = 0; im = fill(c, k)
        if n == "c_page": g = cv2.GaussianBlur((im.min(2) > 238).astype(np.float32), (0, 0), 1.2); r = (im.min(2) > 238).mean(1) > .8; r = cv2.dilate(r.astype(np.uint8)[:, None], np.ones((9, 1), np.uint8))[:, 0] > 0; im[r] = (im[r] * .10).astype(np.uint8)
        cv2.imwrite(f"{O}/{n}.jpg", im, [1, 95]); json.dump(dict(top=t, h=h, w=w), open(f"{O}/{n}.json", "w"))
        import onnxruntime as ort
        s = ort.InferenceSession(dm, providers=["CPUExecutionProvider"]); z = 518 / min(im.shape[:2]); hh, ww = int(round(im.shape[0] * z / 14)) * 14, int(round(im.shape[1] * z / 14)) * 14; x = cv2.resize(im, (ww, hh), interpolation=cv2.INTER_AREA)[..., ::-1].astype(np.float32) / 255; x = ((x - [.485, .456, .406]) / [.229, .224, .225]).transpose(2, 0, 1)[None].astype(np.float32); d = s.run(None, {s.get_inputs()[0].name: x})[0].squeeze()
        lo, hi = np.percentile(d, [2, 98]); d = np.clip((d - lo) / (hi - lo), 0, 1); d = cv2.GaussianBlur(cv2.dilate((d * 255).astype(np.uint8), np.ones((5, 5), np.uint8)), (0, 0), 3.0); cv2.imwrite(f"{O}/{n}_d.png", d); print("@@", n, im.shape, d.shape, flush=True)
if __name__ == "__main__": main(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:] or list(C))
