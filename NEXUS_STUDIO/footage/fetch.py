"""Downloads the licensed photos and clips listed in footage/list.json into footage/raw (originals are never changed). usage: fetch.py [key ...]
list.json: key -> {"commons": file name} or {"url": address}, plus "ext"; Commons files are taken straight from upload.wikimedia.org."""
import sys, os, json, hashlib, urllib.parse, urllib.request, time; R = os.path.dirname(os.path.abspath(__file__)); UA = {"User-Agent": "Mozilla/5.0 (compatible; research-client/1.0)"}
def address(e):
    if "url" in e: return e["url"]
    n = e["commons"].replace(" ", "_"); h = hashlib.md5(n.encode()).hexdigest(); q = urllib.parse.quote(n)
    if e.get("width"): return f"https://upload.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/{q}/{e['width']}px-{q}"
    if e.get("transcode"): return f"https://upload.wikimedia.org/wikipedia/commons/transcoded/{h[0]}/{h[:2]}/{q}/{q}.{e['transcode']}"
    return f"https://upload.wikimedia.org/wikipedia/commons/{h[0]}/{h[:2]}/{q}"
def get(k, e):
    """one try; returns (done, message, seconds the site asks us to wait)"""
    u = address(e); ext = e.get("ext") or os.path.splitext(urllib.parse.unquote(u))[1].lower(); p = f"{R}/raw/{k}{ext}"
    if os.path.exists(p) and os.path.getsize(p) > 2000: return True, f"{k}: have {os.path.getsize(p)/1e6:.1f} MB", 0
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=90) as r, open(p + ".part", "wb") as f:
            while b := r.read(1 << 20): f.write(b)
        os.replace(p + ".part", p); return True, f"{k}: {os.path.getsize(p)/1e6:.1f} MB", 0
    except urllib.error.HTTPError as x: return x.code not in (429, 500, 502, 503), f"{k}: {x.code}", int(x.headers.get("Retry-After") or 20) + 5
    except Exception as x: return False, f"{k}: {str(x)[:80]}", 8
if __name__ == "__main__":
    # one file at a time; after a 'too many requests' answer the whole queue pauses for exactly the time the site asks for
    L = json.load(open(R + "/list.json")); os.makedirs(R + "/raw", exist_ok=True); Q = sys.argv[1:] or list(L); tries = {k: 0 for k in Q}; end = time.time() + 5 * 3600
    while Q and time.time() < end:
        k = Q.pop(0); ok, m, w = get(k, L[k]); print(time.strftime("%H:%M"), m, f"(waiting {w} s)" if w else "", flush=True); tries[k] += 1
        if not ok and tries[k] < 25: Q.append(k)
        time.sleep(w or 1.5)
    print("finished; missing:", Q, flush=True)
