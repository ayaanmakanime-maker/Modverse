"""Daily runner: 3 randomised, story-driven Reels a day from TJR's ended Kick streams, no URL needed.

    ./daily.sh                    # discover new streams, pick the day's best moments, render them
    ./daily.sh --shortlist        # stop after ranking: writes shortlist.json for a human/assistant to review
    ./daily.sh --picks picks.json # render a reviewed list (vod_id, start, end, headline?) instead

Each run:
 1. re-checks the campaign rules (switches to manual mode if they restrict assisted editing),
 2. lists kick.com/<channel>/videos and skips casino / betting-app streams (gambling and third-party
    branding put TJR in a negative light and break the no-logos rule),
 3. for up to `max_new_vods_per_run` new streams: fetches only the low-res copy, transcribes it,
    and records what's on screen (to avoid moments where a betting app fills the screen),
 4. collects every story moment above the quality bar across all ended streams (old and new),
    never one that was delivered before, and draws the day's mix at random from them,
 5. renders the draw (plus backups) with the normal pipeline and delivers `reels_per_day` that
    pass QC, in TJR_Clips/daily/<date>/ with their captions.

Nothing is posted. Persistent memory (transcripts, screen timelines, delivered moments) lives in
tjr-clipper/state/ so a fresh machine or cloud session doesn't repeat itself.
"""
from __future__ import annotations

import argparse
import gzip
import json
import math
import random
import re
import shutil
import sys
import time
import urllib.request
from datetime import date, datetime, timezone
from pathlib import Path

from . import acquire, categories, cli, highlights, rules, safety, screen, sources, story
from .audio import mood_of
from .transcribe import normalize_words, transcribe
from .util import TOOL_DIR, load_config, log, output_root, read_json, slugify, ts, write_json

STATE = TOOL_DIR / "state"


# ----------------------------------------------------------------------------- state

def _load(name: str, default):
    p = STATE / name
    return read_json(p) if p.exists() else default


def _save(name: str, data) -> None:
    STATE.mkdir(parents=True, exist_ok=True)
    write_json(STATE / name, data)


def _tr_path(vid: str) -> Path:
    return STATE / "transcripts" / f"{vid}.json.gz"


def load_transcript(vid: str) -> dict | None:
    p = _tr_path(vid)
    if not p.exists():
        return None
    with gzip.open(p, "rt", encoding="utf-8") as f:
        tr = json.load(f)
    tr["words"] = normalize_words(tr["words"])
    return tr


def save_transcript(vid: str, tr: dict) -> None:
    p = _tr_path(vid)
    p.parent.mkdir(parents=True, exist_ok=True)
    slim = {k: tr[k] for k in ("model", "duration", "language") if k in tr}
    slim["words"] = [{"w": w["w"], "s": round(w["s"], 2), "e": round(w["e"], 2), "p": round(w.get("p", 1), 2)}
                     for w in tr["words"]]
    with gzip.open(p, "wt", encoding="utf-8") as f:
        json.dump(slim, f, separators=(",", ":"))


# ----------------------------------------------------------------------------- discovery

def discover(channel: str, limit: int = 40) -> list[dict]:
    """Public VOD list of kick.com/<channel> (yt-dlp), with stream categories when Kick's public
    channel API answers. No logins or workarounds: if Kick refuses, the run stops and says so."""
    import yt_dlp  # type: ignore
    url = f"https://kick.com/{channel}/videos"
    with yt_dlp.YoutubeDL({"quiet": True, "no_warnings": True, "extract_flat": True, "playlistend": limit}) as y:
        info = y.extract_info(url, download=False)
    vods = []
    for e in info.get("entries") or []:
        vid_url = re.sub(r"#.*$", "", e.get("url") or "")
        ts_ = e.get("timestamp")
        vods.append({"id": e.get("id"), "url": vid_url, "title": e.get("title") or "", "duration": e.get("duration") or 0,
                     "date": datetime.fromtimestamp(ts_, timezone.utc).strftime("%Y-%m-%d") if ts_ else None,
                     "category": None})
    try:
        req = urllib.request.Request(f"https://kick.com/api/v2/channels/{channel}/videos",
                                     headers={"User-Agent": "Mozilla/5.0 (TJR clipper)", "Accept": "application/json"})
        api = json.loads(urllib.request.urlopen(req, timeout=20).read())
        for v in vods:
            for x in api:
                same_len = abs((x.get("duration") or 0) / 1000 - v["duration"]) < 3
                if same_len and (x.get("session_title") or "").strip() == v["title"].strip():
                    v["category"] = ", ".join(c.get("name", "") for c in x.get("categories") or []) or None
                    break
    except Exception as e:  # categories are a nice-to-have; titles still filter
        log(f"(stream categories unavailable: {str(e)[:80]})")
    return vods


def eligible(v: dict, d: dict) -> tuple[bool, str]:
    t = v["title"].lower()
    minutes = (v["duration"] or 0) / 60
    for p in d["skip_title_patterns"]:
        if re.search(p, t):
            return False, f"title matches '{p}' (gambling / betting-app stream)"
    if v.get("category") and any(c.lower() in v["category"].lower() for c in d["skip_categories"]):
        if not any(re.search(p, t) for p in d["allow_if_title_matches"]):
            return False, f"category {v['category']}"
    if minutes < d["min_vod_minutes"]:
        return False, f"only {minutes:.0f} min"
    if minutes > d["max_vod_minutes"]:
        return False, f"{minutes:.0f} min is longer than max_vod_minutes ({d['max_vod_minutes']})"
    return True, "ok"


# ----------------------------------------------------------------------------- per-stream prep

def prepare(v: dict, cfg: dict, root: Path, keep_audio: bool) -> dict | None:
    """Permission checks, low-res copy, transcript and screen timeline for one stream."""
    vods = _load("vods.json", {})
    rec = vods.get(v["id"], {})
    vid = slugify(v["id"], 30)
    tr = load_transcript(vid)
    if tr and rec.get("screen_timeline") is not None and not keep_audio:
        return {**rec, "vid": vid}
    tmp = root / "tmp" / f"daily_{vid}"
    remote = acquire.Remote(v["url"], cfg, tmp)
    try:
        info = remote.probe()
        val = sources.validate(v["url"], cfg, info)
        if not val["authorized"]:
            log(f"  skipped: not from an authorized TJR account ({'; '.join(val['evidence'])})")
            return None
        evidence = val["evidence"] + remote.permission_check()
        audio_src = remote.fetch_audio()
    except sources.SourceError as e:
        log(f"  skipped: {str(e).splitlines()[0]}")
        shutil.rmtree(tmp, ignore_errors=True)
        return None
    if not tr:
        tr = transcribe(audio_src, root, vid, cfg)
        save_transcript(vid, tr)
    else:
        (root / "transcripts").mkdir(parents=True, exist_ok=True)
        write_json(root / "transcripts" / f"{vid}.json", tr)
    tl = screen.timeline(audio_src)
    rec = {"id": v["id"], "url": v["url"], "title": v["title"], "date": v["date"], "duration": v["duration"],
           "category": v.get("category"), "evidence": evidence, "screen_timeline": tl,
           "transcribed_at": rec.get("transcribed_at") or time.strftime("%Y-%m-%d %H:%M")}
    vods[v["id"]] = rec
    _save("vods.json", vods)
    if keep_audio:
        rec = {**rec, "audio_file": str(audio_src), "tmp": str(tmp)}
    else:
        shutil.rmtree(tmp, ignore_errors=True)
    return {**rec, "vid": vid}


# ----------------------------------------------------------------------------- ranking

def _similar(a: str, b: str) -> float:
    return highlights._similar(a, b)


def gambling_nearby(words: list[dict], s: float, e: float, before: float = 120, after: float = 30) -> bool:
    """True when the talk around a moment (2 min before, 30 s after) is gambling, e.g. a "$40,000"
    that is really a slot win in a stream titled as trading. One stray word ("bonus") is allowed."""
    ctx = " ".join(w["w"] for w in words if s - before <= w["s"] <= e + after).lower()
    return sum(len(re.findall(p, ctx)) for p in safety.GAMBLING) >= 2


def shortlist(vods: list[dict], cfg: dict, d: dict, today: date) -> list[dict]:
    used = _load("used.json", [])
    pool = []
    for v in vods:
        tr = load_transcript(v["vid"])
        if not tr:
            continue
        cands = highlights.candidates(tr, cfg)
        prev = [{"s": u["start"], "e": u["end"], "text": u["text"]} for u in used if u["vod_id"] == v["id"]]
        sents = highlights.sentences(tr["words"])
        n_ok = 0
        for c in highlights.pick(cands, 40, prev):
            if c["score"] < d["min_score"]:
                break
            if any(f.startswith(("gambling", "sponsor")) for f in c.get("safety_flags", [])):
                continue  # never on the page: gambling (negative light) or third-party ads
            if gambling_nearby(tr["words"], c["s"], c["e"]):
                continue  # a "trading" stream that switched to slots around this moment
            odd = screen.unusual_fraction(v.get("screen_timeline"), c["s"], c["e"],
                                          setting=cfg["edit"].get("usual_screen", "light"))
            if odd is not None and odd > 0.15:
                continue
            if any(_similar(c["text"], u["text"]) > 0.5 for u in used):
                continue
            age = (today - date.fromisoformat(v["date"])).days if v.get("date") else 30
            teaser = story.cold_open(sents, c["i"], c["j"], c.get("hook_line", 1.0), cfg)
            pool.append({
                "vod_id": v["id"], "vid": v["vid"], "url": v["url"], "vod_title": v["title"], "vod_date": v.get("date"),
                "start": round(c["s"], 2), "end": round(c["e"], 2), "duration": round(c["duration"], 1),
                "score": c["score"], "rank_score": round(c["score"] - d["freshness_penalty_per_day"] * age, 2),
                "topic": c["topic"], "mood": mood_of(c["text"], c["topic"]), "parts": c["parts"],
                "story": {k: c["story"][k] for k in ("arc", "ending", "coherence")} if c.get("story") else None,
                "reasons": c["reasons"], "cold_open": teaser and teaser["text"], "text": c["text"],
                "category": c.get("category") or "education", "rubric": c.get("rubric"),
            })
            n_ok += 1
            if n_ok >= d["shortlist_per_vod"]:
                break
    pool.sort(key=lambda x: x["rank_score"], reverse=True)
    return pool


def choose(pool: list[dict], n: int, d: dict, seed: str) -> list[dict]:
    """Randomised daily mix: every pick is drawn at random from the moments that clear the quality
    bar (better-scoring moments a bit likelier), with at most `max_per_vod` per stream and varied
    topics and music moods. Seeded by the date, so re-running the same day gives the same mix."""
    rng = random.Random(seed)
    good = [c for c in pool if c["score"] >= d["min_score"]]
    if not good:
        return []
    best = max(c["rank_score"] for c in good)
    temp = max(0.5, d.get("random_temperature", 6.0))
    out, per_vod, topics, moods = [], {}, {}, {}
    target = categories.mix(d.get("_learned_perf"), d.get("category_mix"))
    cats: dict[str, int] = {}

    def mix_w(c: dict) -> float:
        # favour categories still below their share of today's draw (30/25/20/15/10 to start)
        want = target.get(c.get("category") or "education", 0.1) * n - cats.get(c.get("category"), 0)
        return max(0.15, want)
    while len(out) < n:
        for relax in (False, True):
            opts = [c for c in good if c not in out and per_vod.get(c["vod_id"], 0) < d["max_per_vod"]
                    and (relax or (topics.get(c["topic"], 0) < 2 and moods.get(c["mood"], 0) < 2))]
            if opts:
                break
        if not opts:
            break
        c = rng.choices(opts, weights=[math.exp((o["rank_score"] - best) / temp) * mix_w(o) for o in opts])[0]
        out.append(c)
        cats[c.get("category")] = cats.get(c.get("category"), 0) + 1
        per_vod[c["vod_id"]] = per_vod.get(c["vod_id"], 0) + 1
        topics[c["topic"]] = topics.get(c["topic"], 0) + 1
        moods[c["mood"]] = moods.get(c["mood"], 0) + 1
    return out


# ----------------------------------------------------------------------------- render + deliver

HARD_FAILS = ("Screen shows his usual chart", "Brand safety", "TJR visible on screen", "Caption compliant",
              "Audio/video sync", "Every planned frame rendered", "Subtitles match")


def render(picks: list[dict], cfg_path: str | None, root: Path, prepared: dict) -> list[dict]:
    results = []
    by_vod: dict[str, list[dict]] = {}
    for p in picks:
        by_vod.setdefault(p["vod_id"], []).append(p)
    for k, p in enumerate(picks):
        p.setdefault("draw", k)
    for vod_id, ps in by_vod.items():
        v = prepared.get(vod_id) or {}
        url = ps[0]["url"]
        plan = root / "work" / f"plan_{slugify(vod_id, 30)}.json"
        rows = []
        for k, p in enumerate(ps):
            row = {"start": p["start"], "end": p["end"], "plan_id": f"{vod_id}@{p['start']}", "why": "daily pick"}
            for key in ("headline", "mood", "category"):
                if p.get(key):
                    row[key] = p[key]
            if p.get("cold_open") is False:
                row["cold_open"] = False
            if p.get("exact"):
                row["exact"] = True  # the planner set the cut on a sentence end Whisper ran together
            rows.append(row)
        write_json(plan, rows)
        log(f"Rendering {len(rows)} moment(s) from “{ps[0].get('vod_title', url)}”")
        argv = [url, "--plan", str(plan), "--out", str(root)]
        if cfg_path:
            argv += ["--config", cfg_path]
        if v.get("audio_file") and Path(v["audio_file"]).exists():
            argv += ["--audio-file", v["audio_file"]]
        try:
            cli.main(argv)
        except SystemExit as e:
            log(f"  render stopped for this stream: {e}")
            continue
        finally:
            if v.get("tmp"):
                shutil.rmtree(v["tmp"], ignore_errors=True)
        rep = root / "reports" / f"{slugify(vod_id, 30)}.json"
        if not rep.exists():
            continue
        ids = {r["plan_id"]: p for r, p in zip(rows, ps)}
        for clip in read_json(rep)["clips"]:
            if clip.get("plan_id") in ids:
                results.append({**ids[clip["plan_id"]], "clip": clip})
    return results


def quality(r: dict) -> tuple:
    q = r["clip"]["qc"]
    hard = sum(1 for f in q["flags"] if f.startswith(HARD_FAILS))
    return (hard, len(q["flags"]), -r["rank_score"])


def deliver(results: list[dict], n: int, root: Path, day: str) -> list[dict]:
    order = {id(r): k for k, r in enumerate(results)}
    passing = [r for r in results if quality(r)[0] == 0]
    # the day's random draw comes first; backups only step in for clips that failed QC
    ok = sorted(passing, key=lambda r: (r.get("draw", 99), order[id(r)]))[:n]
    out_dir = root / "daily" / day
    out_dir.mkdir(parents=True, exist_ok=True)
    used = _load("used.json", [])
    first = 1 + len(list(out_dir.glob(f"{day}_reel*_caption.txt")))
    for k, r in enumerate(ok, first):
        c = r["clip"]
        stem = f"{day}_reel{k}_{slugify(' '.join(c['text'].split()[:5]), 30)}"
        shutil.copy2(root / "finished_clips" / c["filename"], out_dir / f"{stem}.mp4")
        (out_dir / f"{stem}_caption.txt").write_text(c["caption"] + "\n")
        r["delivered_as"] = f"{stem}.mp4"
        used.append({"vod_id": r["vod_id"], "start": r["start"], "end": r["end"], "text": r["text"][:600],
                     "delivered": day, "file": c["filename"], "reel": f"{stem}.mp4", "url": r.get("url"),
                     "headline": c.get("headline"), "mood": c.get("mood"), "category": c.get("category")})
        used[-1].update({k: r[k] for k in ("exact", "cold_open") if r.get(k) is not None and r[k] in (True, False)})
    _save("used.json", used)
    lines = [f"# TJR Vault: Reels for {day}", "",
             "Review each one, post manually, and submit it on Content Rewards within 30 minutes of posting.",
             "Check Insights: 50%+ of viewers in US/UK/CA/AU/NZ; 5,000-view minimum.", ""]
    for k, r in enumerate(ok, first):
        c = r["clip"]
        lines += [f"## Reel {k}: {r['delivered_as']}",
                  f"- From “{r['vod_title']}” ({r.get('vod_date')}), {ts(r['start'])}-{ts(r['end'])}, "
                  f"{c['duration']:.0f}s, score {r['score']}",
                  "- Hook: " + (f"cold open on “{c['cold_open']['text']}”" if c.get("cold_open")
                                 else "opens on his first line"),
                  f"- Music: {(c['audio'].get('music') or {}).get('title') or 'none'} ({c.get('mood')}, CC0)",
                  f"- QC: {c['qc']['status']}" + (": " + "; ".join(c["qc"]["flags"]) if c["qc"]["flags"] else ""),
                  "", "```", c["caption"], "```", ""]
    skipped = [r for r in results if r not in ok]
    if skipped:
        lines += ["## Rendered but not delivered", ""]
        lines += [f"- {r['clip']['filename']}: " + ("; ".join(r["clip"]["qc"]["flags"]) or "backup (not needed)")
                  for r in skipped]
    (out_dir / "README.md").write_text("\n".join(lines) + "\n")
    return ok


# ----------------------------------------------------------------------------- main

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--shortlist", action="store_true", help="Rank only; write shortlist.json and stop")
    ap.add_argument("--picks", help="Render this reviewed list instead of auto-picking")
    ap.add_argument("--reels", type=int, help="Override reels_per_day")
    ap.add_argument("--force", action="store_true", help="Make another set even if today's was delivered")
    ap.add_argument("--out")
    ap.add_argument("--config")
    a = ap.parse_args(argv)

    cfg = load_config(a.config)
    d = cfg["daily"]
    try:  # what real analytics taught the category mix so far (empty until posts have views)
        from .vault import db as vdb
        d["_learned_perf"] = vdb.open_db(output_root(cfg, a.out)).get("learned_perf")
    except Exception:
        d["_learned_perf"] = None
    n = a.reels or d["reels_per_day"]
    root = output_root(cfg, a.out)
    day = date.today().isoformat()
    t0 = time.time()

    done_today = [u for u in _load("used.json", []) if u.get("delivered") == day]
    if len(done_today) >= n and not a.force:
        log(f"Today's {len(done_today)} Reels were already delivered ({root / 'daily' / day}); next batch tomorrow. "
            "Use --force for another set.")
        return 0

    r = rules.check(root)
    if r.get("assisted_restricted"):
        sys.exit("The campaign page now restricts AI tools/editing. The daily auto-runner is off; "
                 "use manual mode (./clip.sh URL --clips picks.csv).")
    if r.get("changed"):
        log("WARNING: the campaign rules page changed since the last run. Re-read https://reachclipping.com/TJR")

    if a.picks:
        picks = read_json(Path(a.picks))
        prepared = {}
        for vod_id in {p["vod_id"] for p in picks}:
            rec = _load("vods.json", {}).get(vod_id)
            if not rec:
                sys.exit(f"Unknown stream {vod_id}: run ./daily.sh --shortlist first.")
            p0 = prepare({"id": vod_id, "url": rec["url"], "title": rec["title"], "duration": rec["duration"],
                          "date": rec["date"]}, cfg, root, keep_audio=True)
            if p0:
                prepared[vod_id] = p0
        for p in picks:
            rec = prepared.get(p["vod_id"]) or {}
            p.setdefault("url", rec.get("url")); p.setdefault("vod_title", rec.get("title"))
            p.setdefault("vod_date", rec.get("date")); p.setdefault("rank_score", p.get("score", 0))
            p.setdefault("text", ""); p.setdefault("score", 0)
        results = render(picks, a.config, root, prepared)
        delivered = deliver(results, n, root, day)
        return _finish(delivered, results, root, day, t0, n)

    log(f"Checking kick.com/{d['channel']} for streams...")
    try:
        vods = discover(d["channel"])
    except Exception as e:
        sys.exit(f"Kick didn't return the stream list ({str(e).splitlines()[0][:160]}). Nothing was bypassed; "
                 "try again later.")
    seen = _load("vods.json", {})
    cutoff = date.today().toordinal() - d["lookback_days"]
    fresh = [v for v in vods if v["date"] and date.fromisoformat(v["date"]).toordinal() >= cutoff]
    use, new = [], 0
    for v in fresh:
        ok, why = eligible(v, d)
        if not ok:
            log(f"  skip  {v['date']}  {v['title'][:60]}  ({why})")
            continue
        known = v["id"] in seen and load_transcript(slugify(v["id"], 30))
        if not known:
            if new >= d["max_new_vods_per_run"]:
                log(f"  later {v['date']}  {v['title'][:60]}  (new-stream limit for this run)")
                continue
            new += 1
        v["_new"] = not known
        use.append(v)
        log(f"  use   {v['date']}  {v['title'][:60]}" + ("" if known else "  (new: transcribing)"))
    if not use:
        sys.exit("No eligible streams in the lookback window.")

    prepared = {}
    for v in use:
        log(f"Preparing “{v['title'][:60]}” ({v['date']}, {v['duration'] / 60:.0f} min)")
        p = prepare(v, cfg, root, keep_audio=v["_new"])  # new streams: keep the copy in case they're picked
        if p:
            prepared[v["id"]] = p
    pool = shortlist(list(prepared.values()), cfg, d, date.today())
    out_dir = root / "daily" / day
    out_dir.mkdir(parents=True, exist_ok=True)
    write_json(out_dir / "shortlist.json", pool[:40])
    log(f"{len(pool)} unused story moments across {len(prepared)} streams (top 40 in {out_dir / 'shortlist.json'})")
    picks = choose(pool, n + d["extra_renders"], d, seed=day)
    write_json(out_dir / "suggested_picks.json", picks)
    if a.shortlist:
        _cleanup(prepared)
        log(f"Today's random draw ({len(picks)} incl. backups) is in {out_dir / 'suggested_picks.json'}")
        for k, c in enumerate(pool[:12], 1):
            log(f"  {k:2d}. {c['rank_score']:5.1f} {c['vod_date']} {ts(c['start'])} {c['duration']:.0f}s {c['mood']:9s} "
                f"{c['text'][:80]}")
        return 0
    picked = {p["vod_id"] for p in picks}
    _cleanup({k: v for k, v in prepared.items() if k not in picked})
    if not picks:
        sys.exit("No moment met the quality bar today; nothing rendered.")
    for vod_id in picked:  # the low-res copy is the timing reference while rendering
        if not prepared[vod_id].get("audio_file"):
            v = next(x for x in use if x["id"] == vod_id)
            prepared[vod_id] = prepare(v, cfg, root, keep_audio=True) or prepared[vod_id]
    results = render(picks, a.config, root, prepared)
    delivered = deliver(results, n, root, day)
    return _finish(delivered, results, root, day, t0, n)


def _cleanup(prepared: dict) -> None:
    for v in prepared.values():
        if v.get("tmp"):
            shutil.rmtree(v["tmp"], ignore_errors=True)


def _finish(delivered, results, root, day, t0, n) -> int:
    out_dir = root / "daily" / day
    if delivered:
        try:  # hand the new clips to the publishing queue (TJR_Clips/vault.db); nothing is posted here
            from .vault import publisher
            added = publisher.ingest_delivered(root, load_config(None), delivered, day)
            log(f"{added} clip(s) added to the publishing queue (./vault.sh status)")
        except Exception as e:
            log(f"(publishing queue not updated: {str(e)[:120]})")
    log(f"Done in {(time.time() - t0) / 60:.1f} min: {len(delivered)} of {n} Reels delivered to {out_dir}")
    for r in delivered:
        log(f"  {r['delivered_as']}  [{r['clip']['qc']['status']}]")
    if len(delivered) < n:
        log(f"Only {len(delivered)} moment(s) passed the checks today; nothing weaker was padded in.")
    log("Nothing was posted. Review the clips (dashboard or daily folder); publishing follows the vault mode.")
    return 0 if delivered else 1


if __name__ == "__main__":
    sys.exit(main())
