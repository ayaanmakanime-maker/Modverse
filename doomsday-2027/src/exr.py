import numpy as np, OpenEXR
def read(p):
    """float32 (h,w,4) RGBA, linear, premultiplied"""
    with OpenEXR.File(p) as f:
        c = f.channels(); 
        if "RGBA" in c: return np.asarray(c["RGBA"].pixels, np.float32)
        if "RGB" in c: a = np.asarray(c["RGB"].pixels, np.float32); return np.concatenate([a, np.ones_like(a[..., :1])], 2)
        k = {q.split(".")[-1]: v for q, v in c.items()}; return np.stack([np.asarray(k[q].pixels, np.float32) if q in k else np.ones_like(np.asarray(k["R"].pixels, np.float32)) for q in "RGBA"], -1)
def write(p, a):
    a = np.ascontiguousarray(a, np.float16); OpenEXR.File({"compression": OpenEXR.ZIP_COMPRESSION, "type": OpenEXR.scanlineimage}, {"RGBA" if a.shape[2] == 4 else "RGB": a}).write(p)
