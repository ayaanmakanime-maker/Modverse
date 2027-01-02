"""Fetches the surface textures of the sets from Poly Haven (all CC0) -> v2/assets/tex/<name>_<map>.jpg and v2/assets/textures.json (source list).   usage: get_textures.py"""
import json, os, sys, urllib.request, concurrent.futures as cf
H = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); T = H + "/assets/tex"; os.makedirs(T, exist_ok=True)
WANT = {"concrete_floor_02": "2k", "hangar_concrete_floor": "2k", "concrete_wall_008": "1k", "concrete_panels": "1k", "brushed_concrete_03": "1k", "metal_plate_02": "1k", "rusty_metal_02": "1k", "marble_01": "1k", "moon_01": "2k", "moon_dusted_01": "2k", "moon_footprints_01": "2k", "sparse_grass": "1k", "leafy_grass": "1k", "dark_paneled_wood": "1k", "worn_asphalt": "1k", "rock_tile_floor": "1k", "granite_tile": "2k", "velour_velvet": "1k", "denim_fabric": "1k"}
def get(u): r = urllib.request.Request(u, headers={"User-Agent": "texture-fetch/1.0"}); return urllib.request.urlopen(r, timeout=60).read()
def one(n):
    d = json.loads(get(f"https://api.polyhaven.com/files/{n}")); o = []
    for key, short in (("Diffuse", "diff"), ("Rough", "rough"), ("Displacement", "disp"), ("nor_gl", "nor")):
        q = d.get(key, {}).get(WANT[n], {}); f = q.get("jpg") or q.get("png")
        if not f: o.append(f"{short}: none"); continue
        p = f"{T}/{n}_{short}.{f['url'].rsplit('.', 1)[1]}"
        if not os.path.exists(p): open(p, "wb").write(get(f["url"]))
        o.append(short)
    return n, o
with cf.ThreadPoolExecutor(6) as ex:
    for n, o in ex.map(one, WANT): print(n, o)
json.dump([dict(name=n, size=s, source=f"https://polyhaven.com/a/{n}", licence="CC0 1.0", author="Poly Haven") for n, s in WANT.items()], open(H + "/assets/textures.json", "w"), indent=1)
