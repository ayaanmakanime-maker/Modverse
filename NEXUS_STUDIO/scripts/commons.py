"""commons.py "query" [video|image|any] [n]   or   commons.py cat "Category name" [n]
Search Wikimedia Commons; prints kind, size, length, licence, author, date and file name. Uses a generic client name."""
import sys, json, re, time, urllib.parse, urllib.request, urllib.error
UA = "Mozilla/5.0 (compatible; research-client/1.0)"
def api(**k):
    """One request at a time, as slowly as the site asks for (Retry-After), then give up and say so."""
    k.update(format="json", formatversion=2); u = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(k); err = None
    for i in range(14):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA}), timeout=40) as r: d = json.load(r)
            if "error" not in d: return d
            err = d["error"].get("code"); time.sleep(30)
        except urllib.error.HTTPError as e: err = e; time.sleep(int(e.headers.get("Retry-After") or 30) + 15 + 10 * i)
        except Exception as e: err = e; time.sleep(20)
    print("failed:", err, flush=True); return {}
plain = lambda s: re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", s or "")).strip()
def show(pages):
    for p in sorted(pages, key=lambda p: p.get("index", 0)):
        i = (p.get("imageinfo") or p.get("videoinfo") or [{}])[0]; m = i.get("extmetadata", {}); g = lambda k: plain(m.get(k, {}).get("value", ""))
        print(f"- {p['title'][5:]} | {i.get('mime','?').split('/')[-1]} {i.get('width')}x{i.get('height')} {('%.0fs' % i['duration']) if i.get('duration') else ''} {i.get('size',0)/1e6:.1f}MB | {g('LicenseShortName')} | {g('Artist')[:60]} | {g('DateTimeOriginal')[:22]} | {g('ImageDescription')[:110]}")
if __name__ == "__main__":
    a = sys.argv[1:]; pr = dict(prop="imageinfo", iiprop="url|size|mime|extmetadata|mediatype", iiextmetadatafilter="LicenseShortName|Artist|DateTimeOriginal|ImageDescription")
    if a[0] == "cat":
        n = int(a[2]) if len(a) > 2 else 40; r = api(action="query", generator="categorymembers", gcmtitle="Category:" + a[1], gcmtype="file", gcmlimit=n, **pr); show(r.get("query", {}).get("pages", []))
        s = api(action="query", list="categorymembers", cmtitle="Category:" + a[1], cmtype="subcat", cmlimit=60); print("subcategories:", "; ".join(c["title"][9:] for c in s.get("query", {}).get("categorymembers", [])))
    else:
        kind = a[1] if len(a) > 1 else "any"; n = int(a[2]) if len(a) > 2 else 15; q = a[0] + {"video": " filetype:video", "image": " filetype:bitmap", "any": ""}[kind]
        show(api(action="query", generator="search", gsrsearch=q, gsrnamespace=6, gsrlimit=n, **pr).get("query", {}).get("pages", []))
