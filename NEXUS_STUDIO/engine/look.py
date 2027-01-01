"""Reading renders, glow and the film look (linear light in, screen values out)."""
import numpy as np, cv2, os
cv2.setNumThreads(1)
def read(path):
    """EXR -> float32 (h, w, 4), premultiplied linear light"""
    import OpenEXR
    with OpenEXR.File(path) as f:
        c = f.channels(); k = next(x for x in c if x.split(".")[-1].startswith("RGB")); a = np.asarray(c[k].pixels, np.float32)
    return a if a.shape[-1] == 4 else np.dstack([a, np.ones(a.shape[:2], np.float32)])
def blur(a, s):
    """wide, cheap gaussian: works on a smaller picture when the radius is large"""
    h, w = a.shape[:2]; k = max(1, int(s / 4)); 
    if k > 1: b = cv2.resize(a, (max(2, w // k), max(2, h // k)), interpolation=cv2.INTER_AREA); b = cv2.GaussianBlur(b, (0, 0), s / k); return cv2.resize(b, (w, h), interpolation=cv2.INTER_LINEAR)
    return cv2.GaussianBlur(a, (0, 0), s)
def bloom(x, thr=.85, amt=.55, sizes=(5, 16, 48), tint=(1, 1, 1), k=1.0):
    """light that spills over from very bright places; red stays red"""
    m = x.max(-1, keepdims=True); b = x * np.clip((m - thr) / np.maximum(m, 1e-6), 0, 1); o = sum(blur(b, s * k) * w for s, w in zip(sizes, (.45, .33, .22))); return x + o * amt * np.asarray(tint, np.float32)
def curve(x, toe=.018, knee=.72):
    """soft shoulder above the knee, a gentle toe in the blacks"""
    x = np.maximum(x, 0); x = x * (x + toe * .35) / (x + toe); return np.where(x < knee, x, knee + (1 - knee) * (1 - np.exp(-(x - knee) / (1 - knee))))
def film(x, exposure=1.0, keep=.72):
    """tone curve that keeps the hue: crimson does not turn orange or pink"""
    x = np.maximum(x * exposure, 0); m = x.max(-1, keepdims=True); a = x * (curve(m) / np.maximum(m, 1e-6)); hot = np.clip((m - 1.1) / 5, 0, 1); a = a + (curve(m) - a) * hot * .55; return a * keep + curve(x) * (1 - keep)
def srgb(x): x = np.clip(x, 0, 1); return np.where(x < .0031308, x * 12.92, 1.055 * np.power(np.maximum(x, 1e-9), 1 / 2.4) - .055)
def lin(x): x = np.asarray(x, np.float32); return np.where(x < .04045, x / 12.92, np.power((x + .055) / 1.055, 2.4)).astype(np.float32)
def hexlin(h): h = h.lstrip("#"); return lin(np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255)
def over(bg, fg): return fg[..., :3] + bg * (1 - fg[..., 3:4])
def place(a, box, W, H):
    """puts a cropped render back to its place in the full picture"""
    o = np.zeros((H, W, a.shape[-1]), np.float32); x0, y0 = int(box[0]), int(box[1]); h, w = a.shape[:2]; o[y0:y0 + h, x0:x0 + w] = a[:H - y0, :W - x0]; return o
def to8(x, seed=0):
    """screen values with a little noise against banding"""
    n = np.random.default_rng(seed).random(x.shape[:2], np.float32)[..., None]; return np.clip(srgb(x) * 255 + n, 0, 255).astype(np.uint8)
