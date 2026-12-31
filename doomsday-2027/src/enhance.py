"""Doom's film shots for version 3 -> renders/v3/hi/<name>/<source frame>.jpg, 1300 rows high: 70 % Real-ESRGAN, 30 % ordinary enlargement. Only mask, cloak, armour and scenery: where an actor's own eye shows
through the mask the ordinary enlargement stays, and shots with actors' faces are not listed here at all.
   TH=2 python src/enhance.py model.pth name[:first:last] ...     (needs torch)"""
import os, sys, time, cv2, numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.environ.get("TORCH_SITE") and sys.path.append(os.environ["TORCH_SITE"])
import torch
from up import Net
HH = 1300; EYE = dict(eye=[(.318, .43, .075, .22), (.318, .43, .075, .22)], cowl=[(.75, .46, .20, .30), (.75, .46, .20, .30)])   # x, y, half width, half height of the opening for the eye
def main(model, names):
    torch.set_num_threads(int(os.environ.get("TH", 2))); net = Net(); sd = torch.load(model, map_location="cpu", weights_only=True); net.load_state_dict(sd.get("params", sd)); net.eval()
    for nm in names:
        nm, *r = nm.split(":"); a, b = (int(r[0]), int(r[1])) if r else (0, 99999); d = f"{ROOT}/renders/wf/{nm}"; o = f"{ROOT}/renders/v3/hi/{nm}"; os.makedirs(o, exist_ok=True); fs = [f for f in sorted(os.listdir(d)) if a <= int(f[:5]) <= b]; t = time.time(); m = 0
        for i, f in enumerate(fs):
            if os.path.exists(f"{o}/{f}"): continue
            im = cv2.imread(f"{d}/{f}"); iw = 768 if im.shape[1] > 1280 else int(os.environ.get("IN", 960)); src = im if iw == im.shape[1] else cv2.resize(im, (iw, round(iw * im.shape[0] / im.shape[1])), interpolation=cv2.INTER_AREA); w = round(HH * im.shape[1] / im.shape[0])
            with torch.inference_mode(), torch.autocast("cpu", torch.bfloat16): y = net(torch.from_numpy(src[..., ::-1].astype(np.float32) / 255).permute(2, 0, 1)[None])
            y = (y[0].float().clamp(0, 1).permute(1, 2, 0).numpy()[..., ::-1] * 255 + .5).astype(np.uint8); y = cv2.resize(y, (w, HH), interpolation=cv2.INTER_AREA); p = cv2.resize(im, (w, HH), interpolation=cv2.INTER_LANCZOS4); p = cv2.addWeighted(p, 1.45, cv2.GaussianBlur(p, (0, 0), 2.2), -.45, 0); k = np.full((HH, w, 1), .70, np.float32)
            if nm in EYE: u = i / max(1, len(fs) - 1); x, yy, rx, ry = [q + (v - q) * u for q, v in zip(*EYE[nm])]; Y, X = np.mgrid[0:HH, 0:w].astype(np.float32); e = np.sqrt(((X / w - x) / rx) ** 2 + ((Y / HH - yy) / ry) ** 2); k *= np.clip((e - .8) / .35, 0, 1)[..., None]
            cv2.imwrite(f"{o}/{f}.tmp.jpg", (y * k + p * (1 - k) + .5).astype(np.uint8), [1, 94]); os.replace(f"{o}/{f}.tmp.jpg", f"{o}/{f}"); m += 1
        print("@@", nm, m, "pictures", round(time.time() - t), "s", flush=True)
if __name__ == "__main__": main(sys.argv[1], sys.argv[2:])
