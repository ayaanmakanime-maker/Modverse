"""Downloads the free sound effects named in sfx_list.json (Mixkit Sound Effects Free License) into audio/raw. One request every ten seconds."""
import json, os, time, urllib.request; A = os.path.dirname(os.path.abspath(__file__)); L = json.load(open(A + "/sfx_list.json"))
for i, n in L.items():
    p = f"{A}/raw/{i}.mp3"
    if os.path.exists(p): continue
    for k in range(4):
        try:
            d = urllib.request.urlopen(urllib.request.Request(f"https://assets.mixkit.co/active_storage/sfx/{i}/{i}-preview.mp3", headers={"User-Agent": "Mozilla/5.0"}), timeout=40).read(); open(p, "wb").write(d); print(i, n, len(d) // 1024, "KB", flush=True); break
        except Exception as e: print(i, e, flush=True); time.sleep(120)
    time.sleep(10)
print("DONE")
