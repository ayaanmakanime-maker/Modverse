"""verify.py [id ...]: opens every source of events.py, checks the key fact, stores title, date and the sentence found in research/checked.json."""
import sys, re, json, html, os, time, concurrent.futures as cf, urllib.request, gzip
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from events import E
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36"; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "checked.json")
def get(u):
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA, "Accept": "text/html,*/*", "Accept-Language": "en", "Accept-Encoding": "gzip"}), timeout=25); b = r.read(6_000_000)
        return r.status, (gzip.decompress(b) if r.headers.get("Content-Encoding") == "gzip" else b).decode("utf8", "ignore")
    except Exception as e: return getattr(e, "code", 0) or 0, ""
def one(a):
    i, u, rx = a; code, s = get(u)
    if not s: return i, u, dict(url=u, http=code, found=False)
    m = re.search(r'<meta[^>]+property="og:title"[^>]+content="([^"]*)"', s) or re.search(r'<meta[^>]+content="([^"]*)"[^>]+property="og:title"', s) or re.search(r"<title[^>]*>(.*?)</title>", s, re.S); title = html.unescape(re.sub(r"\s+", " ", m.group(1))).strip() if m else ""
    d = re.search(r'(?:article:published_time|datePublished|parsely-pub-date|"dateCreated")[^0-9]{1,40}(20\d\d-\d\d-\d\d)', s) or re.search(r'<time[^>]+datetime="(20\d\d-\d\d-\d\d)', s)
    t = re.sub(r"<(script|style|svg|nav|footer)\b.*?</\1>", " ", s, flags=re.S | re.I); ld = " ".join(re.findall(r'"(?:articleBody|description)"\s*:\s*"((?:[^"\\]|\\.)*)"', s)); t = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", t))) + " " + ld
    hits = [k for k in re.finditer(rx, t, re.I | re.S)]; q = ""
    if hits:
        k = hits[min(1, len(hits) - 1)] if len(hits) > 1 and hits[0].start() < 300 else hits[0]; a0 = max(0, k.start() - 130); q = t[a0:k.end() + 130].strip()
    return i, u, dict(url=u, http=code, title=title[:180], published=d.group(1) if d else "", found=bool(hits), evidence=q[:420])
if __name__ == "__main__":
    old = json.load(open(OUT)) if os.path.exists(OUT) else {}; want = sys.argv[1:]
    jobs = [(e["id"], u, rx) for e in E for u, rx in e["sources"] if (not want and not old.get(e["id"], {}).get(u, {}).get("found")) or e["id"] in want]
    with cf.ThreadPoolExecutor(12) as P:
        for i, u, r in P.map(one, jobs): old.setdefault(i, {})[u] = r
    json.dump(old, open(OUT, "w"), indent=1, ensure_ascii=False); n = 0
    for e in E:
        ok = [u for u, _ in e["sources"] if old.get(e["id"], {}).get(u, {}).get("found")]; n += len(ok) >= 2
        print(f"{e['id']:15s} {len(ok)}/{len(e['sources'])} confirmed", "" if len(ok) == len(e["sources"]) else " | not: " + "; ".join(f"{u.split('/')[2]} ({old[e['id']][u]['http']})" for u, _ in e["sources"] if u not in ok))
    print(n, "of", len(E), "events with at least two confirmed sources")
