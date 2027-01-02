"""Small steps between the script of an episode and its film. usage: episode_tools.py check|timing|captions <episode folder> [--draft]      run with .venv-nx
check     is the script complete, long enough, and is every factual line backed by a verified fact with a source?
timing    puts the chosen voice takes on the time axis (timing.json, narration.wav); --draft estimates the times without a voice
captions  caption cards with at most two lines, words between * * in red (captions.json, captions.srt)"""
import sys, os, json, re, glob; R = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
WPM = dict(fast=172, normal=153, slow=118); KINDS = "presenter title number chart globe footage document feed typing years".split(); ACTIONS = "talk both point fold pocket chin lean shrug walk sit turn salute".split(); CAMERAS = "wide mid close low".split()
NEED = dict(title=["text"], number=["value"], chart=["bars"], document=["quote"], feed=["posts"], typing=["text"], years=["events"])
def words(l): return [w for w in l["text"].replace("*", "").split() if any(c.isalnum() for c in w)]
def gap(L, i): return L[i].get("gap", 1.5 if i == len(L) - 1 else .60 if L[i + 1].get("chapter", 1) != L[i].get("chapter", 1) else .30)
def guess(S): L = S["lines"]; return S.get("start", .45) + sum(len(words(l)) / WPM[l.get("pace", "normal")] * 60 + gap(L, i) for i, l in enumerate(L))
def scenes(l): return l.get("scenes") or [l.get("scene", {"type": "presenter"})]
def check(D):
    S = json.load(open(D + "/script.json")); bad, note = [], []; F = {f["id"]: f for f in S.get("facts", [])}; lic = open(R + "/exports/NEXUS_ASSET_LICENCES.csv").read() if os.path.exists(R + "/exports/NEXUS_ASSET_LICENCES.csv") else ""
    if not S.get("lines"): bad.append("the script has no lines")
    for l in S.get("lines", []):
        i = l.get("id", "?")
        if not re.fullmatch(r"N\d\d", i): bad.append(f"{i}: the id must look like N01")
        if not l.get("text", "").strip(): bad.append(f"{i}: no text"); continue
        if "TODO" in json.dumps(l) or "<" in l["text"]: bad.append(f"{i}: still contains a placeholder")
        if l["text"].count("*") % 2: bad.append(f"{i}: a * is missing")
        if l.get("pace", "normal") not in WPM: bad.append(f"{i}: unknown pace {l['pace']}")
        if re.search(r"\d", l["text"]) and "say" not in l: note.append(f"{i}: contains digits; give 'say' with the numbers written as words")
        if l.get("claim", bool(re.search(r"\d", l["text"]))) and not l.get("facts"): bad.append(f"{i}: makes a factual statement but names no fact (facts: [..]), or set claim: false")
        for f in l.get("facts", []):
            if f not in F: bad.append(f"{i}: fact {f} does not exist")
            elif F[f].get("status") != "verified": bad.append(f"{i}: fact {f} is not verified yet")
            elif not F[f].get("sources"): bad.append(f"{i}: fact {f} has no source")
        for s in scenes(l):
            k = s.get("type", "presenter")
            if k not in KINDS: bad.append(f"{i}: unknown scene type {k}"); continue
            bad += [f"{i}: the scene {k} needs '{n}'" for n in NEED.get(k, []) if n not in s]
            if k == "presenter" and s.get("do", "talk") not in ACTIONS: bad.append(f"{i}: unknown action {s['do']}")
            if s.get("camera", "mid") not in CAMERAS: bad.append(f"{i}: unknown camera {s['camera']}")
            for c in ([s["clip"]] if "clip" in s else []) + s.get("clips", []) + ([s["panel"]] if "panel" in s else []):
                if not os.path.isdir(f"{R}/footage/work/{c}") and not any(os.path.exists(f"{R}/footage/{d}/{c}{e}") for d in ("work", "raw", "photos") for e in (".npy", ".mp4", ".jpg", ".png")): bad.append(f"{i}: footage '{c}' does not exist")
    wall = S.get("archive_clips") or json.loads(re.search(r'EP\.get\("archive_clips"\) or (\[.*?\])', open(f"{R}/engine/episode.py").read()).group(1))      # the pictures of the archive behind NEXUS
    if [c for c in wall if not os.path.exists(f"{R}/footage/work/{c}/0000.jpg")]: bad.append("the stock clips are not there yet. Run once: python3 footage/fetch.py && .venv-nx/bin/python footage/cut.py")
    if S.get("lines"):
        g, d = guess(S), float(S.get("duration", 175)); n = sum(len(words(l)) for l in S["lines"]); note.append(f"{n} words, about {g:.0f} s (wanted {d:.0f} s)")
        if abs(g - d) > max(4, .15 * d): note.append(f"the script is about {abs(g - d):.0f} s too {'long' if g > d else 'short'}")
        pr = sum(1 for l in S["lines"] for s in scenes(l) if s.get("type", "presenter") == "presenter"); al = sum(len(scenes(l)) for l in S["lines"]); note.append(f"{al} scenes, NEXUS is in {pr} of them")
    return bad, note
def timing(D, draft=False):
    import numpy as np, soundfile as sf; S = json.load(open(D + "/script.json")); L = S["lines"]; C = {} if draft else json.load(open(D + "/voice/chosen.json")); t = S.get("start", .45); out, au = [], []
    for i, l in enumerate(L):
        W = words(l)
        if draft: k = np.array([len(w) + 2.2 + 4 * (w[-1] in ".,?!") for w in W], float); d = len(W) / WPM[l.get("pace", "normal")] * 60; e = np.cumsum(k) / k.sum() * d; ws = [[w, round(t + a + .03, 3), round(t + b, 3)] for w, a, b in zip(W, np.r_[0, e[:-1]], e)]
        else: c = C[l["id"]]; a, sr = sf.read(f"{D}/voice/{c['path']}"); a = a if a.ndim == 1 else a.mean(1); d = len(a) / sr; ws = [[w, round(t + x, 3), round(t + y, 3)] for w, x, y in c["words"]]; au.append((t, a, sr))
        out.append(dict(id=l["id"], chapter=l.get("chapter", 1), text=l["text"].replace("*", ""), t0=round(t, 3), t1=round(t + d, 3), words=ws)); t += d + gap(L, i)
    json.dump(dict(draft=draft, end=round(t, 3), lines=out), open(D + "/timing.json", "w"), indent=1, ensure_ascii=False); sr = au[0][2] if au else 48000; y = np.zeros(int((t + .2) * sr))
    for a, x, _ in au: j = int(a * sr); y[j:j + len(x)] += x
    sf.write(D + "/narration.wav", y, sr, subtype="PCM_24"); print("length", round(t, 2), "s", "(estimated)" if draft else "")
def split2(ws, most=24):
    """one or two lines of similar length"""
    tx = " ".join(ws); plain = lambda w: w.replace("*", "")
    if len(plain(tx)) <= most or len(ws) < 2: return tx
    k = min(range(1, len(ws)), key=lambda k: max(len(plain(" ".join(ws[:k]))), len(plain(" ".join(ws[k:])))) + (3 if ws[k - 1].strip("*").lower() in ("a", "an", "the", "of", "to", "in") else 0)); return " ".join(ws[:k]) + "/" + " ".join(ws[k:])
WEAK = set("a an the of to in on at by for from with and or but that which who is are was were be been its his her their our your my this these no not as if than then so very".split())
def deal(tok, most=24):
    """cuts one sentence into cards: every card holds at most two lines; whole phrases stay together, no word is left alone and no card ends with a small word"""
    n = len(tok); plain = [x.replace("*", "") for x in tok]; fits = lambda a, b: max(len(x.replace("*", "")) for x in split2(tok[a:b], most).split("/")) <= most; best = {n: (0, None)}
    for a in range(n - 1, -1, -1):
        for b in range(a + 1, n + 1):
            if b > a + 1 and not fits(a, b): break
            c = 2.0 + best[b][0]; c += 0 if b == n else 6.0 if plain[b - 1].lower() in WEAK else -1.0 if plain[b - 1][-1] in ",;:" else 1.0; c += (4.0 if b - a == 1 and n > 1 else 0) + (1.2 if b - a == 2 and n > 2 else 0); c += 2.5 * any(x[-1] in ",;:" for x in plain[a:b - 1]); c += 3.0 * (b < n and tok[b - 1].endswith("*") and tok[b].startswith("*"))
            if a not in best or c < best[a][0]: best[a] = (c, b)
    o, a = [], 0
    while a < n: o.append((a, best[a][1])); a = best[a][1]
    return o
def captions(D, most=24):
    S = json.load(open(D + "/script.json")); T = {l["id"]: l for l in json.load(open(D + "/timing.json"))["lines"]}; o = []
    for l in S["lines"]:
        tok, red = [], False
        for w in l["text"].split():
            if not any(c.isalnum() for c in w): continue
            on = red or w.startswith("*"); red = (not red) if w.count("*") % 2 else red; b = w.replace("*", ""); m = re.match(r"^(.*?)([.,!?;:]*)$", b); tok.append(f"*{m[1]}*{m[2]}" if on else b)
        W = T[l["id"]]["words"]; i = 0
        while i < len(tok):
            k = next((k for k in range(i, len(tok)) if tok[k][-1] in ".!?"), len(tok) - 1) + 1
            for a, b in deal(tok[i:k], most): o.append(dict(a=round(W[i + a][1] - .05, 3), b=round(W[i + b - 1][2] + .22, 3), text=split2(tok[i + a:i + b], most).replace("* *", " "), line=l["id"]))
            i = k
    for p, q in zip(o, o[1:]):
        if q["a"] - p["b"] < .30: p["b"] = q["a"]
    json.dump(o, open(D + "/captions.json", "w"), indent=1, ensure_ascii=False); st = lambda t: (lambda ms: f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}")(int(round(t * 1000)))
    open(D + "/captions.srt", "w", encoding="utf-8").write("".join(f"{i}\n{st(c['a'])} --> {st(c['b'])}\n" + c["text"].replace("*", "").replace("/", "\n") + "\n\n" for i, c in enumerate(o, 1))); print(len(o), "caption cards")
if __name__ == "__main__":
    m, D = sys.argv[1], os.path.abspath(sys.argv[2])
    if m == "check": bad, note = check(D); [print("  note:", x) for x in note]; [print("  PROBLEM:", x) for x in bad]; sys.exit(1 if bad else 0)
    elif m == "timing": timing(D, "--draft" in sys.argv)
    elif m == "captions": captions(D)
