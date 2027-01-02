"""Map data: Natural Earth land outlines (public domain), NASA Blue/Black Marble (public domain), AWS open terrain tiles (ETOPO1, SRTM, GMTED...: see credits).
writes assets/geo/land_110m.npz, land_50m.npz, land_10m_gulf.npz, relief_<name>.npz (height in metres, Web Mercator box)"""
import sys, os, json, math, io, urllib.request, concurrent.futures as cf, numpy as np, cv2
R = os.path.abspath(os.path.join(os.path.dirname(__file__), "..")); G = R + "/assets/geo/"; RAW = R + "/footage/raw/geo/"; UA = {"User-Agent": "Mozilla/5.0 (compatible; research-client/1.0)"}; os.makedirs(G, exist_ok=True); os.makedirs(RAW, exist_ok=True)
def get(u, p):
    if not os.path.exists(p):
        with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=90) as r: b = r.read()
        open(p, "wb").write(b)
    return p
NE = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/"
def rings(name, box=None):
    d = json.load(open(get(NE + name + ".geojson", RAW + name + ".geojson"))); o = []
    for f in d["features"]:
        g = f["geometry"]; P = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
        for p in P:
            for k, r in enumerate(p):
                a = np.array(r, np.float32)[:, :2]
                if box is None or (a[:, 0].max() > box[0] and a[:, 0].min() < box[2] and a[:, 1].max() > box[1] and a[:, 1].min() < box[3]): o.append((a, k > 0))
    return o
def save_rings(name, out, box=None):
    r = rings(name, box); n = np.array([len(a) for a, _ in r]); np.savez_compressed(G + out, pts=np.concatenate([a for a, _ in r]), n=n, hole=np.array([h for _, h in r])); print(out, len(r), "rings", n.sum(), "points")
def tile(lon, lat, z): n = 2 ** z; return (lon + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
def relief(name, lon0, lat0, lon1, lat1, z):
    """height map in Web Mercator; box = pixel box in the tile pyramid"""
    x0, y1 = tile(lon0, lat0, z); x1, y0 = tile(lon1, lat1, z); X, Y = range(int(x0), int(x1) + 1), range(int(y0), int(y1) + 1)
    def one(a): x, y = a; p = get(f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png", RAW + f"t_{z}_{x}_{y}.png"); i = cv2.imread(p).astype(np.float32); return (x, y), i[..., 2] * 256 + i[..., 1] + i[..., 0] / 256 - 32768
    with cf.ThreadPoolExecutor(8) as ex: T = dict(ex.map(one, [(x, y) for y in Y for x in X]))
    h = np.block([[T[x, y] for x in X] for y in Y]); np.savez_compressed(G + "relief_" + name, h=h.astype(np.int16), z=z, x0=X[0] * 256, y0=Y[0] * 256); print(name, h.shape, h.min(), h.max())
if __name__ == "__main__":
    save_rings("ne_110m_land", "land_110m"); save_rings("ne_50m_land", "land_50m"); save_rings("ne_10m_land", "land_10m_gulf", (46, 20, 64, 34))
    relief("hormuz", 54.2, 24.6, 58.6, 27.9, 9); relief("gulf", 46.0, 21.5, 62.0, 32.0, 7); relief("caribbean", -76.0, 6.0, -60.0, 21.0, 7)
    for n, u in (("blue_marble.jpg", "https://assets.science.nasa.gov/content/dam/science/esd/eo/images/bmng/bmng-topography-bathymetry/december/world.topo.bathy.200412.3x5400x2700.jpg"), ("black_marble.jpg", "https://assets.science.nasa.gov/content/dam/science/esd/eo/images/imagerecords/144000/144898/BlackMarble_2016_3km.jpg")):
        try: p = get(u, RAW + n); i = cv2.imread(p); print(n, i.shape)
        except Exception as e: print(n, "FAILED", e)
    try:                                                                                          # the Moon in natural colour (NASA CGI Moon Kit), 16 bit -> 8 bit
        if not os.path.exists(RAW + "moon_4k.jpg"): i = cv2.imread(get("https://svs.gsfc.nasa.gov/vis/a000000/a004700/a004720/lroc_color_16bit_srgb_4k.tif", RAW + "moon_4k.tif"), cv2.IMREAD_UNCHANGED); cv2.imwrite(RAW + "moon_4k.jpg", np.clip(i[..., :3] / 257., 0, 255).round().astype(np.uint8), [1, 95]); os.remove(RAW + "moon_4k.tif")
        print("moon_4k.jpg", cv2.imread(RAW + "moon_4k.jpg").shape)
    except Exception as e: print("moon_4k.jpg FAILED", e)
    # silhouettes of Africa and Greenland (filled as one shape, no borders are ever drawn)
    d = json.load(open(get(NE + "ne_50m_admin_0_countries.geojson", RAW + "ne_50m_admin_0_countries.geojson"))); P, n, c = [], [], []
    for f in d["features"]:
        p = f["properties"]; k = 1 if p.get("CONTINENT") == "Africa" else 2 if p.get("ADMIN") == "Greenland" else 0
        if k:
            g = f["geometry"]
            for q in ([g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]): a = np.array(q[0], np.float32)[:, :2]; P.append(a); n.append(len(a)); c.append(k)
    np.savez_compressed(G + "countries", pts=np.concatenate(P), n=np.array(n), c=np.array(c)); print("countries", len(n))
