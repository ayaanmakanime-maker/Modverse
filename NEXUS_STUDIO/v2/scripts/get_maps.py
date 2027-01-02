"""Satellite pictures and heights for the relief tables of version 2 (all free to use):
NASA GIBS: HLS (harmonised Landsat / Sentinel-2, 30 m) for Caracas, MODIS / VIIRS true colour (250 m) for the Strait of Hormuz; AWS open terrain tiles for the heights.
usage: get_maps.py scan <caracas|hormuz>     looks for a clear day    |   get_maps.py make <name> <layer> <date>     -> v2/assets/maps/<name>.npz (height) and .jpg (colour)"""
import sys, os, io, math, urllib.request, datetime as dt, concurrent.futures as cf, numpy as np, cv2
V2 = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); G = V2 + "/assets/maps/"; os.makedirs(G, exist_ok=True); UA = {"User-Agent": "Mozilla/5.0 (compatible; research-client/1.0)"}
B = "https://gibs.earthdata.nasa.gov/wmts/epsg3857/best"; L = dict(S30=("HLS_S30_Nadir_BRDF_Adjusted_Reflectance", "GoogleMapsCompatible_Level12", "png"), L30=("HLS_L30_Nadir_BRDF_Adjusted_Reflectance", "GoogleMapsCompatible_Level12", "png"), TERRA=("MODIS_Terra_CorrectedReflectance_TrueColor", "GoogleMapsCompatible_Level9", "jpg"), AQUA=("MODIS_Aqua_CorrectedReflectance_TrueColor", "GoogleMapsCompatible_Level9", "jpg"), SNPP=("VIIRS_SNPP_CorrectedReflectance_TrueColor", "GoogleMapsCompatible_Level9", "jpg"), NOAA20=("VIIRS_NOAA20_CorrectedReflectance_TrueColor", "GoogleMapsCompatible_Level9", "jpg"))
BOX = dict(caracas=(-67.16, 10.34, -66.64, 10.74), hormuz=(54.6, 25.0, 58.0, 27.9))
def tl(lo, la, z): n = 2 ** z; return (lo + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(la))) / math.pi) / 2 * n
def get(u):
    for k in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40) as r: return r.read()
        except Exception as e: err = e
    return b""
def mosaic(box, z, url, ch=3):
    x0, y1 = tl(box[0], box[1], z); x1, y0 = tl(box[2], box[3], z); X, Y = range(int(x0), int(x1) + 1), range(int(y0), int(y1) + 1)
    def one(a): x, y = a; b = get(url(z, x, y)); i = cv2.imdecode(np.frombuffer(b, np.uint8), cv2.IMREAD_UNCHANGED) if b else None; i = np.zeros((256, 256, 4), np.uint8) if i is None else i; return a, np.dstack([i, np.full((256, 256), 255, np.uint8)]) if i.ndim == 3 and i.shape[2] == 3 else i if i.ndim == 3 else np.zeros((256, 256, 4), np.uint8)
    with cf.ThreadPoolExecutor(8) as ex: T = dict(ex.map(one, [(x, y) for y in Y for x in X]))
    M = np.block([[[T[x, y]] for x in X] for y in Y]) if False else np.vstack([np.hstack([T[x, y] for x in X]) for y in Y]); a, b = int((x0 - X[0]) * 256), int((y0 - Y[0]) * 256); return M[b:b + int((y1 - y0) * 256), a:a + int((x1 - x0) * 256)]
def gibs(k, day): n, s, e = L[k]; return lambda z, x, y: f"{B}/{n}/default/{day}/{s}/{z}/{y}/{x}.{e}"
if __name__ == "__main__":
    m, n = sys.argv[1], sys.argv[2]; box = BOX[n]
    if m == "scan":
        K = ("S30", "L30") if n == "caracas" else ("TERRA", "AQUA", "SNPP"); z = 9 if n == "caracas" else 6; d0 = dt.date(2025, 11, 1) if n == "caracas" else dt.date(2025, 12, 1); days = [(d0 + dt.timedelta(i)).isoformat() for i in range(150 if n == "caracas" else 90)]; J = [(k, d) for d in days for k in K]; o = []
        def one(a): M = mosaic(box, z, gibs(*a)).astype(np.float32); ok = M[..., 3] > 10; g = M[..., :3].mean(-1)[ok]; s = (M[..., :3].max(-1) - M[..., :3].min(-1))[ok]; return (a, ok.mean(), float((g > 165).mean()) if ok.any() else 1, float(g.mean()) if ok.any() else 0)
        with cf.ThreadPoolExecutor(6) as ex: o = list(ex.map(one, J))
        for q in sorted([q for q in o if q[1] > .9], key=lambda q: q[2])[:14]: print(q[0], "covered", round(q[1], 2), "cloud", round(q[2], 3), "mean", round(q[3]))
    else:
        k, day = sys.argv[3], sys.argv[4]; z = 12 if k in ("S30", "L30") else 9; C = mosaic(box, z, gibs(k, day)); H = mosaic(box, 11 if n == "caracas" else 9, lambda z, x, y: f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png").astype(np.float32); h = H[..., 2] * 256 + H[..., 1] + H[..., 0] / 256 - 32768; cv2.imwrite(G + n + ".jpg", C[..., :3], [1, 93]); np.savez_compressed(G + n, h=h.astype(np.int16), box=np.array(box), day=day, layer=L[k][0]); print(n, C.shape, h.shape, h.min(), h.max())
