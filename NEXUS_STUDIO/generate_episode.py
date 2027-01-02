#!/usr/bin/env python3
"""Starts and produces an episode of the channel NEXUS.

python generate_episode.py --topic "The Dark Side of Artificial Intelligence" --duration 175 --language en --format vertical

Steps (every step writes files into episodes/<name>/ and is skipped when its result is newer than its input; run the same command again to go on):
  1 research   collects open sources for the topic: research/candidates.csv. They are candidates, nothing counts as true before somebody has read the source.
  2 script     needs episodes/<name>/script.json. Without one it writes WRITER_BRIEF.md and script.template.json and stops here.
               --script FILE uses a finished script; --writer claude asks the program Claude Code to write it (uses your own Claude plan, therefore only when you say so).
  3 check      stops when a factual line has no verified fact with a source
  4 voice      NEXUS' own voice (VoxCPM2, offline), several takes, the best one is chosen automatically, word times from Whisper
  5 timing     time axis and captions
  6 acting     NEXUS' performance for every scene he is in
  7 pictures   --quality draft: fast preview of everything; --quality final: Cycles for NEXUS, full size for all shots
  8 sound      original score and effects that follow the pictures, mix at -14 LUFS
  9 film       exports in episodes/<name>/exports: final with captions, clean without, captions.srt, sources.csv
 10 check      technical check of the finished file

--until STEP stops after a step; --no-voice uses estimated times and no narration (only for a silent draft)."""
import argparse, csv, hashlib, json, os, re, shutil, subprocess, sys, time, unicodedata, urllib.parse, urllib.request
R = os.path.dirname(os.path.abspath(__file__)); STEPS = "research script check voice timing acting pictures sound film".split()
NX = f"{R}/.venv-nx/bin/python"; own = lambda here, there: here if os.path.exists(here) or not os.path.exists(there) else there      # the folder of the guide, or the one that an earlier project in this repository already has
VOICE_PY = os.environ.get("NEXUS_VOICE_PY", own(f"{R}/.venv-vox/bin/python", f"{R}/../flex-raja/.venv-vox/bin/python")); JUDGE_PY = os.environ.get("NEXUS_JUDGE_PY", own(f"{R}/.venv-judge/bin/python", f"{R}/../flex-raja/.venv/bin/python")); UA = {"User-Agent": "nexus-episode-tool/1.0"}
def slug(s): return re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()).strip("-")[:60]
def say(*a): print(*a, flush=True)
def run(cmd, env=None, log=None, n=1):
    """runs a tool of the studio; n > 1: the same command n times with worker numbers"""
    e = dict(os.environ, **(env or {})); ps = [subprocess.Popen([*map(str, cmd), *([str(w), str(n)] if n > 1 else [])], cwd=R, env=e, stdout=open(log, "a") if log else None, stderr=subprocess.STDOUT if log else subprocess.DEVNULL) for w in range(n)]; bad = [p.wait() for p in ps]
    if any(bad): raise SystemExit(f"stopped: {' '.join(os.path.basename(str(c)) for c in cmd[:4])} failed" + (f", see {log}" if log else ""))
def fresh(n):
    """a changed performance must not be mixed with pictures of the old one"""
    sig = hashlib.sha1(open(f"{R}/renders/perf/{n}.npz", "rb").read()).hexdigest(); m = f"{R}/renders/cy/{n}/made_from.txt"
    if os.path.exists(m) and open(m).read() == sig: return
    for d in (f"{R}/renders/cy/{n}", f"{R}/renders/nexus/{n}"): [os.remove(f"{d}/{x}") for x in (os.listdir(d) if os.path.isdir(d) else []) if x.endswith(".exr")]
    os.makedirs(os.path.dirname(m), exist_ok=True); open(m, "w").write(sig)
def newer(a, *b): return os.path.exists(a) and all(not os.path.exists(x) or os.path.getmtime(a) >= os.path.getmtime(x) for x in b)
def get(url, n=2):
    for k in range(n):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=25) as r: return json.loads(r.read().decode("utf-8", "replace"))
        except Exception as x: err = x; time.sleep(2 + 4 * k)
    say("   not reachable now:", url.split("/")[2], f"({err})"); return None
# ------------------------------------------------------------------ 1 research
def research(D, topic):
    f = f"{D}/research/candidates.csv"
    if os.path.exists(f): return say("1 research    kept:", os.path.relpath(f, R))
    os.makedirs(f"{D}/research", exist_ok=True); q = urllib.parse.quote(topic); rows = []; y = time.gmtime().tm_year
    j = get(f"https://api.openalex.org/works?search={q}&filter=from_publication_date:{y - 3}-01-01,type:article&sort=cited_by_count:desc&per-page=15&select=title,publication_date,doi,primary_location,cited_by_count")
    for w in (j or {}).get("results", []): rows.append(("study", w["title"], w["publication_date"], w["doi"] or "", ((w.get("primary_location") or {}).get("source") or {}).get("display_name", ""), f"cited {w['cited_by_count']} times"))
    j = get(f"https://hn.algolia.com/api/v1/search?query={q}&tags=story&hitsPerPage=20&numericFilters=points%3E80")
    for w in (j or {}).get("hits", []): rows.append(("article", w["title"], w["created_at"][:10], w.get("url") or "", urllib.parse.urlparse(w.get("url") or "").netloc, f"{w['points']} points, {w['num_comments']} comments")) if w.get("url") else None
    j = get(f"https://en.wikipedia.org/w/api.php?action=query&list=search&srsearch={q}&format=json&srlimit=10", 1)
    for w in ((j or {}).get("query") or {}).get("search", []): rows.append(("overview", w["title"], w["timestamp"][:10], "https://en.wikipedia.org/wiki/" + urllib.parse.quote(w["title"].replace(" ", "_")), "Wikipedia", "starting point; follow its references"))
    with open(f, "w", newline="", encoding="utf-8") as h: c = csv.writer(h); c.writerow(["kind", "title", "date", "url", "publisher", "remark", "supporting evidence (fill in)", "verification status"]); [c.writerow([*r, "", "candidate"]) for r in rows]
    say(f"1 research    {len(rows)} candidate sources: {os.path.relpath(f, R)} (to be read and checked, they are not facts yet)")
# ------------------------------------------------------------------ 2 script
def brief(D, a):
    T = json.load(open(f"{R}/exports/NEXUS_EPISODE_TEMPLATE.json")); n = a.duration / 60 * 140; t = dict(T["script"], title=a.topic.upper(), duration=a.duration, language=a.language, format=a.format); json.dump(t, open(f"{D}/script.template.json", "w"), indent=1, ensure_ascii=False)
    open(f"{D}/WRITER_BRIEF.md", "w").write(f"# Write the script: {a.topic}\n\nResult: `{os.path.relpath(D, R)}/script.json`, same form as `script.template.json` (every field is explained in `exports/NEXUS_EPISODE_TEMPLATE.json`).\n\n- Length: {a.duration:.0f} seconds, about {n * .97:.0f} to {n * 1.05:.0f} spoken words.\n- Language: {a.language}. Picture: {a.format}.\n- NEXUS: a mysterious digital being that watches humanity. Intelligent, charismatic, dry, sometimes sarcastic, breaks the fourth wall. He never jokes about victims, deaths, suffering, disasters or vulnerable people.\n- First three seconds: a question or an interruption, no greeting, no logo. Then one central idea that the whole episode follows, a slow and quiet part before the end, and a last line that people remember.\n- Short spoken sentences. Put the one or two strongest words of a line between * *: he makes his gestures there and the captions show them in red.\n- Facts: read the sources in `research/candidates.csv` and better ones you find. Every factual line names its facts. A fact counts only with status \"verified\", a source address, and a date. Nothing is invented: no numbers, quotes, events or headlines. Predictions are called predictions.\n- Change the scene every 3 to 6 seconds; NEXUS is in about a third of them. Use presenter, title, number, chart, globe, footage, document, feed, typing and years.\n- Footage: only clips that are in `footage/work` and in `exports/NEXUS_ASSET_LICENCES.csv`.\n\nThen run the same command again.\n")
def script(D, a):
    f = f"{D}/script.json"
    if a.script: s = json.load(open(a.script)); s["duration"] = a.duration; s.setdefault("language", a.language); s.setdefault("format", a.format); t = json.dumps(s, indent=1, ensure_ascii=False); (open(f, "w").write(t) if not os.path.exists(f) or open(f).read() != t else None)
    if not os.path.exists(f):
        brief(D, a)
        if a.writer == "claude": say("2 script      Claude Code writes it, this uses your own Claude plan ..."); run(["claude", "-p", f"Read {D}/WRITER_BRIEF.md and do exactly what it says. Verify every fact on the web before you call it verified.", "--permission-mode", "acceptEdits"])
    if not os.path.exists(f): say(f"2 script      not there yet. Everything the writer needs is in {os.path.relpath(D, R)}/WRITER_BRIEF.md and script.template.json.\n              Save the script as {os.path.relpath(D, R)}/script.json and run the same command again (or use --script FILE, or --writer claude)."); return False
    say("2 script     ", os.path.relpath(f, R)); return True
# ------------------------------------------------------------------ the rest
def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("--topic", required=True); p.add_argument("--duration", type=float, default=175); p.add_argument("--language", default="en"); p.add_argument("--format", default="vertical", choices=["vertical", "horizontal", "square"]); p.add_argument("--script"); p.add_argument("--writer", default="file", choices=["file", "claude"]); p.add_argument("--quality", default="draft", choices=["draft", "final"]); p.add_argument("--until", default="film", choices=STEPS); p.add_argument("--name"); p.add_argument("--takes", type=int, default=3); p.add_argument("--no-voice", action="store_true"); a = p.parse_args()
    if a.format != "vertical": raise SystemExit("Only --format vertical (1080 x 1920) is built: the layouts of all scenes are made for it.")
    if a.language != "en": raise SystemExit("Only --language en is built: voice, word times and captions have been tested in English only. The voice model speaks other languages; see docs/SETUP.md, 'Another language'.")
    nm = a.name or slug(a.topic); D = f"{R}/episodes/{nm}"; os.makedirs(D, exist_ok=True); c0 = time.time(); stop = lambda s: STEPS.index(a.until) <= STEPS.index(s); rel = lambda x: os.path.relpath(x, R); log = f"{D}/log.txt"; say(f"NEXUS episode '{a.topic}', {a.duration:.0f} s, {a.quality}: {rel(D)}"); research(D, a.topic)
    if stop("research") or not script(D, a) or stop("script"): return
    miss = [x for x in [NX] + [f"{R}/.venv-bpy/bin/python"] * (a.quality == "final") if not os.path.exists(x)] + [x for x in ("ffmpeg", "ffprobe") if not shutil.which(x)]
    if miss: raise SystemExit("3 check       these tools are not installed yet: " + ", ".join(rel(x) if "/" in x else x for x in miss) + "\n              How to install them: docs/SETUP.md, chapter 1")
    if subprocess.run([NX, "engine/episode_tools.py", "check", D], cwd=R).returncode: raise SystemExit("3 check       please repair the script first")
    say("3 check       the script is complete")
    if stop("check"): return
    E = dict(EPISODE=f"{D}/script.json", TIMING=f"{D}/timing.json", VOICE=f"{D}/voice", CHAPTERS="episode", SHOTS=f"{D}/shots_{a.quality}"); S = json.load(open(E["EPISODE"])); os.makedirs(E["VOICE"] + "/takes", exist_ok=True); tx = f"{D}/voice/spoken.json"; now = json.dumps([[l["id"], l.get("say", l["text"]), l.get("mood"), l.get("pace")] for l in S["lines"]], ensure_ascii=False)
    if not os.path.exists(tx) or open(tx).read() != now:                                         # a changed line gets new takes
        old = {l[0]: l for l in json.load(open(tx))} if os.path.exists(tx) else {}; [os.remove(f"{D}/voice/takes/{f}") for f in os.listdir(f"{D}/voice/takes") if f.split("_")[0] in {l[0] for l in json.loads(now) if old.get(l[0]) not in (None, l)}]; tk = f"{D}/voice/takes.json"
        if os.path.exists(tk): j = json.load(open(tk)); json.dump({k: v for k, v in j.items() if old.get(k.split("_")[0]) in json.loads(now)}, open(tk, "w"))
        open(tx, "w").write(now)
    if not a.no_voice and not newer(f"{D}/voice/chosen.json", tx):
        need = [x for x in (VOICE_PY, JUDGE_PY) if not os.path.exists(x)]
        if need: raise SystemExit("4 voice       missing: " + ", ".join(need) + " (see docs/SETUP.md, or use --no-voice for a silent draft)")
        say(f"4 voice       {a.takes} takes of {len(S['lines'])} lines, about {len(S['lines']) * a.takes * .6:.0f} minutes on 4 cores ..."); run([VOICE_PY, "narration/act.py", "act", 0, 1, "all", a.takes], E, log); run([JUDGE_PY, "narration/judge.py", "takes"], E, log); run([NX, "narration/choose.py"], E, log)
    say("4 voice       " + ("left out" if a.no_voice else rel(D) + "/voice/chosen.json"))
    if stop("voice"): return
    run([NX, "engine/episode_tools.py", "timing", D] + (["--draft"] if a.no_voice else []), E, log); run([NX, "engine/episode_tools.py", "captions", D], E, log); T = json.load(open(E["TIMING"])); say(f"5 timing      {T['end']:.1f} seconds"); (say(f"              wanted were {a.duration:.0f} s: make the script {'shorter' if T['end'] > a.duration else 'longer'}") if abs(T["end"] - a.duration) > max(4, .15 * a.duration) else None)
    if stop("timing"): return
    P = json.loads(subprocess.run([NX, "-c", "import sys; sys.path.insert(0, 'engine'); import episode as e, json; print('@@' + json.dumps([[s['name'], s['b'] - s['a']] for s in e.SP if s['sc'].get('type', 'presenter') == 'presenter']))"], cwd=R, env=dict(os.environ, **E), capture_output=True, text=True).stdout.split("@@")[1]); names = ",".join(n for n, _ in P); sec = sum(d for _, d in P)
    if a.quality == "draft": E["NXDIR"] = f"{D}/quick"; (run([NX, "engine/quicklayers.py", names], E, log) if P else None); say(f"6 acting      {len(P)} scenes with NEXUS, {sec:.0f} s, preview figure")
    else:
        E["NXDIR"] = f"{R}/renders/nexus"
        if P: run([NX, "engine/episode.py", "export", names], E, log); [fresh(n) for n, _ in P]; run([NX, "engine/between.py", "keys", names], E, log); k = sum(len(json.load(open(f"{R}/renders/perf/{n}.json"))["frames"]) for n, _ in P); say(f"6 acting      {len(P)} scenes with NEXUS, {sec:.0f} s; Cycles computes {k} key pictures, about {k * 7 / 60:.0f} minutes ..."); run(["bash", "engine/queue.sh", *names.split(",")], E, log); run([NX, "engine/between.py", "fill", names], E, log, 3)
    if stop("acting"): return
    sig = hashlib.sha1((open(E["EPISODE"]).read() + open(E["TIMING"]).read() + open(f"{R}/engine/episode.py").read()).encode()).hexdigest(); os.makedirs(E["SHOTS"], exist_ok=True); mk = E["SHOTS"] + "/made_from.txt"; (E.update(KEEP="1") if os.path.exists(mk) and open(mk).read() == sig else None); open(mk, "w").write(sig)     # nothing changed: finished pictures are kept
    q = "0.34" if a.quality == "draft" else "1.0"; V = dict(E, **(dict(STEP="3", CRF="20") if a.quality == "draft" else {})); say(f"7 pictures    {T['end'] * (10 if a.quality == 'draft' else 30):.0f} pictures, about {T['end'] * (10 * .5 if a.quality == 'draft' else 30 * 3) / 4 / 60:.0f} minutes ..."); run([NX, "engine/make.py", "shots", "all", q], V, log, 4)
    if stop("pictures"): return
    run([NX, "audio/auto.py", f"{D}/audio"], E, log); run([NX, "audio/mix.py", f"{D}/audio/master.wav"], dict(E, STEMS=f"{D}/audio", NARRATION=f"{D}/narration.wav"), log); say("8 sound       original score, effects and voice are mixed")
    if stop("sound"): return
    X = f"{D}/exports"; os.makedirs(X, exist_ok=True); J = [NX, "engine/make.py", "join"]; mb = ["1.6", "veryfast"] if a.quality == "draft" else ["12", "slow"]; final = f"{X}/{nm}_{a.quality}.mp4"; run([*J, final, f"{D}/captions.json", f"{D}/audio/master.wav", *mb], V, log)
    if a.quality == "final": run([*J, f"{X}/{nm}_clean.mp4", "none", f"{D}/audio/master.wav", *mb], V, log)
    os.replace(f"{D}/captions.srt", f"{X}/{nm}.srt"); w = csv.writer(open(f"{X}/{nm}_sources.csv", "w", newline="", encoding="utf-8")); w.writerow(["fact", "claim", "date", "uncertainty", "source", "title", "published", "status"]); [w.writerow([f["id"], f.get("claim", ""), f.get("date", ""), f.get("uncertainty", ""), s.get("url", ""), s.get("title", ""), s.get("published", ""), f.get("status", "")]) for f in S.get("facts", []) for s in f.get("sources", [])]
    r = subprocess.run([NX, "scripts/qc.py", final, f"{X}/{nm}.srt"] + (["--size", "366x652"] if a.quality == "draft" else []), cwd=R, capture_output=True, text=True); j = json.load(open(f"{R}/docs/qc_{nm}_{a.quality}.json")); say(f"9 film        {rel(final)}: {j['seconds']} s, {j['picture']}, {j.get('loudness_LUFS')} LUFS; " + ("technical check passed" if not j["problems"] else "PROBLEMS: " + "; ".join(j["problems"]))); say(f"done after {(time.time() - c0) / 60:.1f} minutes. Please look at the film before you publish it.")
if __name__ == "__main__": main()
