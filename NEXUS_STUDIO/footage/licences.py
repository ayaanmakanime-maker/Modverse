"""licences.py: finds every clip, photo, sound, font, data set and program that the film really uses and writes exports/NEXUS_ASSET_LICENCES.csv."""
import csv, glob, json, os, re, sys; F = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(F); sys.path.insert(0, F); from cut import C
L = json.load(open(F + "/list.json")); CODE = {os.path.basename(p): open(p).read() for p in glob.glob(R + "/engine/*.py")}; M = json.load(open(F + "/commons_licences.json")) if os.path.exists(F + "/commons_licences.json") else {}; KNOWN = json.load(open(F + "/known_licences.json"))
def where(n):
    """shots whose code names this clip or photo"""
    o = []
    for f, s in CODE.items():
        if f in ("make.py", "join.py", "acts.py", "between.py"): continue
        cur = ""
        for l in s.splitlines():
            m = re.match(r'@shot\("(\w+)"', l); cur = m.group(1) if m else cur
            if f'"{n}"' in l or f'"{n}.' in l or f"/{n}." in l: o.append(cur or f[:-3])
    return sorted(set(o))
ROW = ["asset", "type", "creator", "source_url", "licence", "attribution", "changes_made", "used_in"]
def rows():
    o = []; add = lambda *a: o.append(dict(zip(ROW, a)))
    use = {}
    for n in C:
        w = where(n)
        if w: use.setdefault(C[n][0].split(".")[0], []).append((n, w))
    for n in L:
        w = where(n)
        if w: use.setdefault(n, []).append((n, w))
    for k, v in sorted(use.items()):
        d = L.get(k, {}); at = "; ".join(sorted({x for _, w in v for x in w}))
        if k.startswith("mk_"): t = d["page"].rstrip("/").split("/")[-1]; add(re.sub(r"-\d+$", "", t).replace("-", " "), "stock video", "Mixkit contributor", d["page"], "Mixkit Stock Video Free License (https://mixkit.co/license/#videoFree)", "not required", "trimmed, cropped, graded", at)
        elif k.startswith("nasa") or k == "voy_light": i = d.get("nasa_id") or k.replace("nasa_", ""); add(i, "video" if d["url"].endswith((".mp4", ".mov")) else "photo", KNOWN.get(k, {}).get("artist", "NASA"), d.get("page") or ("https://images.nasa.gov/details/" + i.replace(" ", "%20") if d.get("nasa_id") else d["url"]), "NASA media, not protected by copyright in the United States (https://www.nasa.gov/nasa-brand-center/images-and-media/)", "Footage/photo: NASA (shown on screen)", "trimmed, cropped, graded", at)
        elif "commons" in d: t = "File:" + d["commons"].replace("_", " "); q = M.get(t) or M.get("File:" + d["commons"]) or KNOWN.get(k, {}); add(d["commons"], "photo", q.get("artist", "see file page"), "https://commons.wikimedia.org/wiki/File:" + d["commons"], (q.get("lic", "see file page") + (" " + q.get("licurl", "") if q.get("licurl") else "")).strip(), q.get("credit", "shown in the source line"), "cropped, sharpened, graded", at)
    S = json.load(open(R + "/audio/sfx_list.json")); T = open(R + "/audio/sfx.py").read()
    for i, n in S.items():
        if f'"{i}"' in T: add(n, "sound effect", "Mixkit contributor", f"https://mixkit.co/free-sound-effects/ (item {i})", "Mixkit Sound Effects Free License (https://mixkit.co/license/#sfxFree)", "not required", "trimmed, filtered, mixed", "sound effects track")
    for a in KNOWN["_other"]: add(*a)
    return o
if __name__ == "__main__":
    o = rows()
    with open(R + "/exports/NEXUS_ASSET_LICENCES.csv", "w", newline="", encoding="utf-8-sig") as f: w = csv.DictWriter(f, ROW); w.writeheader(); w.writerows(o)
    print(len(o), "assets"); [print("  check:", r["asset"], r["licence"]) for r in o if "see file page" in r["licence"] or "see file page" in r["creator"]]
