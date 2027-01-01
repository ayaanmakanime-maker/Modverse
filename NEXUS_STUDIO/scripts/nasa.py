"""nasa.py "query" [video|image] [n]: search images.nasa.gov (NASA media is generally public domain)."""
import sys, json, urllib.parse, urllib.request
q, kind, n = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else "video"), int(sys.argv[3]) if len(sys.argv) > 3 else 15
u = "https://images-api.nasa.gov/search?" + urllib.parse.urlencode(dict(q=q, media_type=kind, year_start=2026 if "--all" not in sys.argv else 1977, page_size=n))
r = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (compatible; research-client/1.0)"}), timeout=30))["collection"]
print(r["metadata"]["total_hits"], "hits")
for i in r["items"][:n]: d = i["data"][0]; print("-", d["nasa_id"], "|", d["date_created"][:10], "|", d.get("center"), "|", d["title"][:90], "|", (d.get("description") or "")[:140].replace("\n", " "))
