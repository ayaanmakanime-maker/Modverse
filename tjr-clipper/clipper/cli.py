"""TJR Vault clipping pipeline: one URL in, reviewed-ready Reels out.

    ./clip.sh "https://youtu.be/VIDEO_ID"                   # that's all you need
    ./clip.sh URL --source-file ~/Downloads/stream.mp4     # platform blocked the download
    ./clip.sh URL --clips my_picks.csv                      # your own timestamps (start,end per line)
"""
from __future__ import annotations

import argparse
import csv
import math
import shutil
import sys
import time
from pathlib import Path

from . import acquire, campaigns, captions, deps, highlights, llm, qc, report, rules, screen, signals, sources, story, streams, hooks
from .audio import mood_of
from .render import render_clip
from .transcribe import extract_audio, transcribe
from .util import ffprobe, load_config, log, media_duration, output_root, read_json, require_binary, slugify, ts



def parse_time(s: str) -> float:
    parts = [float(p) for p in s.strip().split(":")]
    t = 0.0
    for p in parts:
        t = t * 60 + p
    return t


def manual_candidates(path: str, transcript: dict, cfg: dict) -> list[dict]:
    sents = highlights.sentences(transcript["words"])
    out = []
    with open(path) as f:
        for row in csv.reader(f):
            if not row or row[0].strip().startswith("#") or row[0].strip().lower() == "start":
                continue
            a, b = parse_time(row[0]), parse_time(row[1])
            idx = [k for k, s in enumerate(sents) if s["e"] > a and s["s"] < b]
            if not idx:
                log(f"No speech found between {row[0]} and {row[1]}; skipped")
                continue
            c = highlights.score_window(sents, idx[0], idx[-1], cfg["highlights"]["weights"],
                                         cfg["highlights"].get("sweet_spot", (35, 75)))
            c["reasons"].append("picked manually")
            out.append(c)
    return out


def plan_candidates(path: str, transcript: dict, cfg: dict) -> list[dict]:
    """Daily runner / reviewer plan: JSON list of {start, end, headline?, mood?, cold_open?}."""
    sents = highlights.sentences(transcript["words"])
    out = []
    for row in read_json(Path(path)):
        a, b = float(row["start"]), float(row["end"])
        idx = [k for k, s in enumerate(sents) if s["e"] > a + 0.05 and s["s"] < b - 0.05]
        if not idx:
            log(f"No speech found between {ts(a)} and {ts(b)}; skipped")
            continue
        c = highlights.score_window(sents, idx[0], idx[-1], cfg["highlights"]["weights"],
                                    cfg["highlights"].get("sweet_spot", (35, 75)))
        c["reasons"].append(row.get("why") or "picked by the daily planner")
        for k in ("headline", "mood", "cold_open", "plan_id", "category", "hooks"):
            if k in row:
                c[k] = row[k]
        if row.get("exact"):
            # the planner checked the words: cut exactly at its start/end (e.g. where Whisper ran
            # "...what it means Okay, let's see" together), still on whole words
            ws = [w for k in idx for w in sents[k]["words"] if w["s"] >= a - 0.3 and w["e"] <= b + 0.3]
            if ws:
                c["s"], c["e"] = ws[0]["s"], ws[-1]["e"]
                c["duration"] = c["e"] - c["s"]
                c["text"] = " ".join(w["w"] for w in ws)
        out.append(c)
    return out


def manual_rows(path: str) -> list[dict]:
    """Manual mode rows: start,end,quote (the quote is typed by you from what TJR says)."""
    out = []
    with open(path) as f:
        for row in csv.reader(f):
            if not row or row[0].strip().startswith("#") or row[0].strip().lower() == "start":
                continue
            quote = row[2].strip() if len(row) > 2 else ""
            out.append({"s": parse_time(row[0]), "e": parse_time(row[1]), "score": "manual",
                        "parts": {k: 0 for k in ("hook", "retention", "entertainment", "clarity", "shareability")},
                        "topic": row[3].strip() if len(row) > 3 else "trading talk", "text": quote or "TJR clip",
                        "reasons": ["picked manually"], "flags": []})
    return out


def target_clip_count(duration: float, h: dict) -> int:
    """More source minutes -> more clips: about one per `minutes_per_clip`, 1 to 15."""
    minutes = max(0.0, duration) / 60
    return int(min(15, max(1, math.ceil(minutes / h.get("minutes_per_clip", 6)))))


def _verified(mp4: Path, expected: float) -> bool:
    try:
        info = ffprobe(mp4)
        streams = {s["codec_type"] for s in info["streams"]}
        return {"video", "audio"} <= streams and abs(float(info["format"]["duration"]) - expected) < 0.25
    except Exception:
        return False


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("url", help="Source video URL (must be an authorized TJR account)")
    ap.add_argument("--source-file", help="Use a video file you already downloaded instead of downloading")
    ap.add_argument("--clips", help="CSV of your own picks: start,end (e.g. 12:30,13:15). Skips auto-selection")
    ap.add_argument("--audio-file", help=argparse.SUPPRESS)  # daily runner: low-res copy it already fetched from this URL
    ap.add_argument("--plan", help="JSON plan from the daily runner: [{start, end, headline, mood}] in seconds")
    ap.add_argument("--max-clips", type=int, help="Override the duration-based clip count (max 15)")
    ap.add_argument("--out", help="Output folder (default from config.json)")
    ap.add_argument("--config")
    ap.add_argument("--redo", action="store_true", help="Discard this video's earlier clips and pick again")
    ap.add_argument("--keep-temp", action="store_true", help="Keep temporary downloads after the run")
    ap.add_argument("--confirm-tjr-source", action="store_true",
                    help="With --source-file: you confirm the file comes from the URL's authorized TJR account")
    ap.add_argument("--test-footage", action="store_true",
                    help="Pipeline test on non-TJR footage. Outputs are marked TEST ONLY and must not be posted")
    ap.add_argument("--campaign", help="Campaign id (campaigns/<id>.json): its sources, captions, durations, watermark")
    ap.add_argument("--media-url", help="Authorised media to stream with FFmpeg (from a source adapter); the URL "
                                        "argument is then just the page link shown in reports")
    ap.add_argument("--title", help="Source title (stream mode)")
    ap.add_argument("--item-uid", help=argparse.SUPPRESS)  # hub: discovery record this run belongs to
    ap.add_argument("--evidence", help=argparse.SUPPRESS)  # hub: why this media is authorised
    ap.add_argument("--hints", help=argparse.SUPPRESS)     # hub: JSON engagement hints [{t, weight, why}]
    a = ap.parse_args(argv)

    cfg = load_config(a.config)
    camp = None
    if a.campaign:
        try:
            camp = campaigns.get(a.campaign)
        except campaigns.CampaignError as e:
            sys.exit(str(e))
        cfg = campaigns.overlay(cfg, camp)
    if a.media_url and not (camp or a.test_footage):
        sys.exit("--media-url needs --campaign (whose permission covers this source) or --test-footage")
    platform = "stream" if a.media_url else sources.platform_of(a.url)
    deps.ensure(need_youtube_js=(platform == "youtube" and not a.source_file))
    for b in ("ffmpeg", "ffprobe"):
        require_binary(b)
    root = output_root(cfg, a.out)
    feats = dict(cfg["assisted_features"])
    t0 = time.time()

    # 0. Campaign rules: re-read every run; assisted steps only while the campaign allows them
    rules_url = camp.get("rules_url") if camp else rules.RULES_URL
    if rules_url:
        rules_now = rules.check(root, url=rules_url, key=campaigns.rules_key(camp) if camp else "_campaign_rules")
    else:  # never read another campaign's page in its place
        rules_now = {"fetched": False, "error": "no rules page link in the campaign file",
                     "note": "Using the rules written in the campaign file."}
    if camp and not a.test_footage:
        elig = campaigns.eligibility(camp, rules_snapshot=rules_now)
        if not elig["process"]:
            sys.exit(f"Campaign '{camp['id']}' can't be processed right now: {'; '.join(elig['reasons'])}")
    if rules_now.get("changed"):
        log(f"WARNING: the campaign rules page changed since your last run. Re-read {rules_url}")
    if rules_now.get("assisted_restricted"):
        log("The campaign page now restricts AI tools/editing -> switching to manual mode (no transcription, "
            "auto-selection, tracking or auto-subtitles).")
        feats = {k: (False if not k.startswith("_") else v) for k, v in feats.items()}
    elif rules_now.get("fetched"):
        log("Campaign rules re-checked: AI-generated content is banned; AI-assisted editing is not restricted.")
    else:
        log(f"Couldn't reach the campaign rules page ({rules_now.get('error', '')}). "
            + rules_now.get("note", "Proceeding with the last known rules."))

    # 1. Authorization from the URL (stream mode: the campaign's confirmed permission + the adapter's evidence)
    if a.media_url:
        val = {"authorized": True, "platform": "stream", "channel": None,
               "evidence": [f"campaign {camp['id']}: {camp['permission']['evidence'][:200]}" if camp else "test run"]
               + ([a.evidence] if a.evidence else [])}
    else:
        val = sources.validate(a.url, cfg)
    if a.test_footage:
        val = {"authorized": False, "platform": "test", "channel": None,
               "evidence": ["TEST FOOTAGE: not a TJR source; outputs must not be posted"]}
    elif platform == "stream":
        pass
    elif platform == "unknown":
        sys.exit("Rejected: not a YouTube, Kick, Instagram or TikTok URL from an authorized TJR account.")
    elif not val["authorized"] and (platform == "youtube" or val.get("other_account")):
        sys.exit(f"Rejected: this video is not from an authorized TJR channel ({'; '.join(val['evidence'])}).")
    log(f"Source check: {'; '.join(val['evidence'])}")
    if a.source_file and not a.test_footage and not val["authorized"]:
        if not a.confirm_tjr_source:
            sys.exit("Can't verify the account from this URL. If the file really is from an authorized TJR "
                     "account, rerun with --confirm-tjr-source (recorded in the compliance report).")
        val["authorized"] = True
        val["evidence"].append("Confirmed manually by you with --confirm-tjr-source")

    # 2. Acquire: metadata -> permission checks -> audio first (full download only for short videos)
    remote = None
    full_video: Path | None = None
    tmp = root / "tmp" / time.strftime("run_%Y%m%d_%H%M%S")
    acq = {"mode": "local file", "downloaded_mb": 0.0}
    try:
        if a.source_file:
            src, meta = sources.acquire(a.url, root, cfg, a.source_file)
            full_video = audio_src = src
            duration = media_duration(src)
        elif a.media_url:
            remote = streams.StreamRemote(a.media_url, cfg, tmp, headers=streams.headers_from_env(), title=a.title,
                                          item_id=(a.item_uid or "").split(":")[-1] or None,
                                          evidence=a.evidence or "")
            remote.probe()
            val["evidence"] += remote.permission_check()
            meta = remote.meta()
            duration = float(meta.get("duration") or 0)
            log(f"Permitted: {'; '.join(val['evidence'])}")
            if 0 < duration < cfg["highlights"].get("min_duration", 18):
                sys.exit(f"Source is only {duration:.0f}s long: shorter than this campaign's minimum clip length.")
            if duration and duration <= cfg["download"].get("full_download_under", 240):
                full_video = audio_src = remote.fetch_full()
                acq["mode"] = "streamed: short source fetched once"
            else:
                audio_src = remote.fetch_audio()
                acq["mode"] = "streamed: chunked analysis copy, then only the chosen sections at full quality"
        else:
            remote = acquire.Remote(a.url, cfg, tmp)
            info = remote.probe()
            if not a.test_footage:
                val = sources.validate(a.url, cfg, info)
                if not val["authorized"]:
                    sys.exit(f"Rejected after reading metadata: {'; '.join(val['evidence'])}")
            val["evidence"] += remote.permission_check()
            val["evidence"].append(f"campaign {camp['id']} authorizes clipping this account ({camp.get('rules_url') or 'campaign page'})"
                                   if camp else "campaign authorizes clipping this account (reachclipping.com/TJR)")
            meta = remote.meta()
            duration = float(meta.get("duration") or 0)
            log(f"Permitted: {'; '.join(val['evidence'])}")
            if 0 < duration < 20:
                sys.exit(f"Video is only {duration:.0f}s long: too short to cut a 20-60 s Reel from.")
            if duration and duration <= cfg["download"].get("full_download_under", 240):
                full_video = audio_src = remote.fetch_full()
                acq["mode"] = "full download (short video)"
            elif a.audio_file:
                audio_src = Path(a.audio_file)
                acq["mode"] = "audio-first (fetched by the daily runner), then only the chosen sections at full quality"
            else:
                audio_src = remote.fetch_audio()
                acq["mode"] = "audio-first, then only the chosen sections at full quality"
    except sources.SourceError as e:
        if remote is not None and hasattr(remote, "close"):
            remote.close()
        shutil.rmtree(tmp, ignore_errors=True)
        sys.exit(str(e))
    vid = slugify(str(meta.get("id") or Path(audio_src).stem), 30)
    title = meta.get("title") or val.get("title") or Path(audio_src).stem
    log(f"Source: {title} ({ts(duration)})")

    # 3. Transcribe (or manual mode: your timestamps, no speech recognition, no auto-subtitles)
    manual = not feats["transcription"]
    if manual:
        if not a.clips:
            shutil.rmtree(tmp, ignore_errors=True)
            sys.exit("Manual mode: pass --clips picks.csv with rows start,end,quote,topic.")
        tr = {"words": []}
    else:
        tr = transcribe(audio_src, root, vid, cfg)
    screen_tl = screen.timeline(audio_src)  # what's on screen, from the low-res copy (None if audio-only)
    screen_setting = cfg["edit"].get("usual_screen", "light")
    usual_dark = screen.usual(screen_tl, screen_setting) == "1" if (screen_tl or screen_setting != "auto") else None
    audio = highlights.Audio(extract_audio(audio_src, root / "work" / f"{vid}.wav"))
    words = tr["words"]
    duration = duration or float(tr.get("duration") or 0)

    # 4. Select
    prev_report = root / "reports" / f"{vid}.json"
    previous = []
    if prev_report.exists() and not a.redo:
        previous = [{"s": c["source_start"], "e": c["source_end"], "text": c["text"], "filename": c["filename"]}
                    for c in read_json(prev_report).get("clips", [])]
        if previous:
            log(f"{len(previous)} clips already made from this video; picking different moments (use --redo to start over)")
    elif a.redo and prev_report.exists():
        for c in read_json(prev_report).get("clips", []):
            for p in (root / "finished_clips" / c["filename"], root / "thumbnails" / c["thumbnail"],
                      root / "captions" / (Path(c["filename"]).stem + ".txt")):
                p.unlink(missing_ok=True)

    h = cfg["highlights"]
    max_clips = min(15, a.max_clips or target_clip_count(duration, h))
    if not a.max_clips:
        log(f"{duration / 60:.0f}-minute video -> aiming for up to {max_clips} clips "
            f"(fewer if there aren't enough strong moments)")
    if a.clips and manual:
        cands = manual_rows(a.clips)
        pool = cands
    elif a.clips:
        cands = manual_candidates(a.clips, tr, cfg)
        pool = cands
    elif a.plan:
        cands = plan_candidates(a.plan, tr, cfg)
        pool = cands
    else:
        if not feats["highlight_selection"]:
            sys.exit("Automatic highlight selection is off. Pass --clips picks.csv.")
        cands = highlights.candidates(tr, cfg)
        log(f"Scored {len(cands)} candidate windows")
        if llm.available(h["llm"]):
            log(f"Second opinion from local model {h['llm']['model']} on the top candidates...")
            top = highlights.pick(cands, 25, previous)
            for c in top:
                r = llm.rate(c["text"], h["llm"])
                if r:
                    lscore = 10 * sum(r[k] * h["weights"][k]
                                      for k in ("hook", "retention", "entertainment", "clarity", "shareability"))
                    c["llm"] = r
                    c["score"] = round(0.5 * c["score"] + 0.5 * lscore - (8 if not r["standalone"] else 0), 1)
            cands = sorted(top, key=lambda c: c["score"], reverse=True) + cands
        else:
            log("Ollama not running: using heuristic scoring only")
        if (cfg.get("signals") or {}).get("enabled", True):
            hints = read_json(Path(a.hints)) if a.hints else []
            motion, scenes = signals.visual_tracks(audio_src)
            tracks = signals.Tracks(audio, words, duration, scenes, motion, hints)
            cands = signals.rank(cands, tracks, cfg)
            log(f"Ranked by predicted engagement (audio, moment type, {len(scenes)} scene changes"
                + (f", {len(hints)} viewer hints" if hints else "") + ")")
        pool = highlights.pick(cands, max_clips * 3, previous)

    # 5. Fetch only what's needed, edit, render, check
    fps = cfg["video"]["fps"]
    pad = cfg["download"].get("section_pad", 4.0)
    sents = highlights.sentences(words) if words else []
    picked = bool(a.clips or a.plan)
    made, skipped = [], []
    others = list(previous)
    for c in pool:
        if len(made) >= max_clips:
            break
        if not picked and isinstance(c["score"], (int, float)) and c["score"] < h["min_score"] and len(made) >= h["min_clips"]:
            skipped.append({"s": c["s"], "e": c["e"], "reason": f"score {c['score']} below threshold {h['min_score']}"})
            continue
        if manual:
            s0, e0 = round(c["s"] * fps) / fps, round(c["e"] * fps) / fps
            edit = {"segments": [[s0, e0]], "duration": round(e0 - s0, 3), "raw_duration": round(e0 - s0, 3),
                    "removed_seconds": 0.0, "cuts": 0, "kept_nonspeech_gaps": 0, "words": [], "words_dropped": 0}
        else:
            cw = [w for w in words if w["s"] >= c["s"] - 0.01 and w["e"] <= c["e"] + 0.01]
            if not cw:
                continue
            k0 = words.index(cw[0]); k1 = words.index(cw[-1])
            edit = highlights.edit_plan(cw, audio, cfg["edit"],
                                        words[k1 + 1]["s"] if k1 + 1 < len(words) else None,
                                        words[k0 - 1]["e"] if k0 > 0 else None, fps)
            # Storytelling: open on his strongest line when the moment's first line is weaker.
            teaser = None
            if c.get("cold_open") is not False and "i" in c:
                teaser = story.cold_open(sents, c["i"], c["j"], c.get("hook_line", 1.0), cfg)
                if teaser and not (c["s"] - 0.05 <= teaser["s"] and teaser["e"] <= c["e"] + 0.05):
                    teaser = None  # only a line that is in the clip itself
            if teaser:
                edit = story.apply_cold_open(edit, teaser, words, fps)
                c["teaser_text"] = teaser["text"]
        odd = screen.unusual_fraction(screen_tl, c["s"], c["e"], setting=screen_setting)
        if odd is not None and odd > 0.15 and not a.clips:
            skipped.append({"s": c["s"], "e": c["e"], "reason": f"another app fills the screen for {odd * 100:.0f}% "
                            "of this moment (possible third-party branding)"})
            log(f"  skipped {ts(c['s'])}-{ts(c['e'])}: a different app is on screen ({odd * 100:.0f}%)")
            continue
        c["usual_dark"] = usual_dark
        if edit["duration"] < 15:
            skipped.append({"s": c["s"], "e": c["e"], "reason": f"only {edit['duration']:.0f}s after removing dead air"})
            continue
        n = len(made) + len(previous) + 1
        quote = captions._quote(c["text"], []) or c["topic"]
        name = f"{vid}_{n:02d}_{slugify(' '.join(quote.split()[:6]), 36)}"
        mp4 = root / "finished_clips" / f"{name}.mp4"
        thumb = root / "thumbnails" / f"{name}.jpg"

        # Full-quality footage for just this moment (aligned to the audio by cross-correlation).
        clip_src, shift, align_conf = full_video, 0.0, None
        if clip_src is None:
            w0 = max(0.0, min(x[0] for x in edit["segments"]) - pad)
            w1 = max(x[1] for x in edit["segments"]) + pad
            try:
                log(f"Fetching {ts(w0)}-{ts(w1)} at full quality...")
                sec = remote.fetch_section(w0, w1, name[:40])
                shift, align_conf = acquire.align(sec, audio, w0, tmp)
                sec_len = media_duration(sec)
                fits = (min(x[0] for x in edit["segments"]) - shift >= 0
                        and max(x[1] for x in edit["segments"]) - shift <= sec_len - 0.05)
                if align_conf < 0.5 or not fits:
                    raise sources.SourceError(f"section alignment unreliable (confidence {align_conf:.2f}, fits={fits})")
                clip_src = sec
                log(f"  {sec.stat().st_size / 1e6:.0f} MB, aligned to the audio (confidence {align_conf:.2f})")
            except sources.SourceError as e:
                log(f"  Section download not usable here ({e}); falling back to one full download.")
                full_video = remote.fetch_full()
                acq["mode"] += " (fell back to a full download)"
                clip_src, shift, align_conf = full_video, 0.0, None
        if (cfg.get("signals") or {}).get("face_activity", True) and clip_src is not None and c.get("signals") is not None:
            try:
                fa = signals.face_activity(clip_src)
                c["signals"]["face"] = fa
                if c.get("predicted") is not None:
                    c["predicted"] = round(min(100.0, c["predicted"] + 4 * fa["expressiveness"] + 2 * fa["head_motion"]), 1)
            except Exception as e:  # a signal, never a reason to fail the clip
                log(f"  (face activity unavailable: {str(e)[:80]})")
        edit["mood"] = c.get("mood") or mood_of(c["text"], c["topic"])
        edit["category"] = c.get("category")
        if not c.get("hooks") and "i" in c and cfg.get("hooks", {}).get("enabled", True):
            c["hooks"] = hooks.headlines(c, sents, cfg)
        if not c.get("headline") and c.get("hooks") and cfg.get("hooks", {}).get("auto_headline", True):
            # a written title, never a quote of his: a quoted line reads as a sentence cut midway
            best = next((h for h in c["hooks"] if h.get("source") != "quote"), None)
            if best and best["score"] >= cfg.get("hooks", {}).get("min_headline_score", 65):
                c["headline"] = best["text"]
        if c.get("headline"):
            edit["headline"] = c["headline"]
        render_edit = dict(edit)
        if shift:
            render_edit["segments"] = []
            for s_, e_ in edit["segments"]:
                s2 = round((s_ - shift) * fps) / fps
                render_edit["segments"].append([s2, s2 + (e_ - s_)])

        log(f"Rendering {mp4.name}  [{ts(c['s'])}-{ts(c['e'])}, score {c['score']}]")
        clip = {**c, "edit": edit}
        rinfo = render_clip(clip_src, render_edit, root / "work", mp4, thumb, cfg, n)
        Path(rinfo["intermediate"]).unlink(missing_ok=True)
        if clip_src is not full_video:
            clip_src.unlink(missing_ok=True)  # section no longer needed
        fr = rinfo["framing"]
        if fr["face_presence"] < h["min_face_presence"] and feats["subject_tracking"] and not picked:
            log(f"  dropped: a face is on screen only {fr['face_presence'] * 100:.0f}% of the clip (every clip must feature TJR)")
            skipped.append({"s": c["s"], "e": c["e"], "reason": f"TJR on screen only {fr['face_presence'] * 100:.0f}%"})
            mp4.unlink(missing_ok=True); thumb.unlink(missing_ok=True)
            continue
        cap = captions.build(c, n, cfg, (c.get("llm") or {}).get("summary"),
                             cfg["audio"].get("music_credit") if rinfo["audio"]["music"] else None, title)
        if a.test_footage:
            cap["caption"] = "[TEST FOOTAGE - DO NOT POST]\n\n" + cap["caption"]
        qres = qc.check_clip(mp4, clip, rinfo, cap, others, cfg)
        if a.test_footage:
            qres["status"] = "TEST ONLY - DO NOT POST"
        (root / "captions" / f"{name}.txt").write_text(cap["caption"] + "\n")
        entry = {
            "filename": mp4.name, "thumbnail": thumb.name, "source_url": a.url,
            "source_start": round(c["s"], 2), "source_end": round(c["e"], 2),
            "cold_open": edit.get("cold_open"), "mood": edit.get("mood"), "headline": edit.get("headline"),
            "story": c.get("story"), "plan_id": c.get("plan_id"),
            "category": c.get("category"), "secondary_category": c.get("secondary_category"),
            "rubric": c.get("rubric"), "money": c.get("money"), "hooks": c.get("hooks"), "style": rinfo.get("style"),
            "duration": edit["duration"], "topic": c["topic"], "score": c["score"], "parts": c["parts"],
            "reasons": c["reasons"], "text": c["text"], "caption": cap["caption"], "hashtags": cap["hashtags"],
            "edit": {k: edit[k] for k in ("cuts", "removed_seconds", "raw_duration", "kept_nonspeech_gaps", "words_dropped")},
            "framing": fr, "audio": rinfo["audio"], "cover_time": rinfo["cover_time"], "qc": qres,
            "source_alignment": None if align_conf is None else round(align_conf, 3),
            "compliance": "Automated checks passed - needs your review" if qres["status"].startswith("READY") else qres["status"],
            "llm": c.get("llm"),
            "predicted": c.get("predicted"), "signals": c.get("signals"),
            "campaign": camp["id"] if camp else "tjr", "item_uid": a.item_uid,
        }
        made.append(entry)
        others.append({"s": c["s"], "e": c["e"], "text": c["text"], "filename": mp4.name})
        log(f"  {qres['status']}" + (f" ({len(qres['flags'])} flags)" if qres["flags"] else ""))

    # 6. Verify exports, then delete temporary downloads (finished clips + captions are kept)
    new_ok = all(_verified(root / "finished_clips" / m["filename"], m["duration"]) for m in made)
    if remote:
        net = getattr(remote, "network_bytes", None)
        acq["downloaded_mb"] = round((remote.downloaded_bytes if net is None else net) / 1e6, 1)
        acq["full_quality_size_mb"] = full_size_estimate(remote.info, cfg)
        if net is not None:  # stream engine: what crossed the network, measured at the local proxy
            acq["source_file_mb"] = round(remote.info["size"] / 1e6, 1) if remote.info.get("size") else None
            acq["temp_files_mb"] = round(remote.downloaded_bytes / 1e6, 1)
            if getattr(remote, "local_copy", False) and not full_video:
                acq["mode"] = ("streamed: chunked analysis copy; the full-quality sections were cut from the "
                               "temporary copy of the bytes already fetched (the file crossed the network once)")
    if remote is not None and hasattr(remote, "close"):
        remote.close()
    for p in list((root / "work").glob(f"{vid}_*.ass")) + [root / "work" / "_cover_src.png"]:
        p.unlink(missing_ok=True)
    if remote and new_ok and not a.keep_temp:
        shutil.rmtree(tmp, ignore_errors=True)
        (root / "work" / f"{vid}.wav").unlink(missing_ok=True)
        acq["temp"] = "deleted after all exports were verified"
        log(f"Exports verified; deleted temporary downloads ({acq['downloaded_mb']:.0f} MB).")
    elif remote:
        acq["temp"] = f"kept at {tmp}" + ("" if new_ok else " because an export failed verification")
        log(f"Temporary files kept at {tmp}")

    if previous and not a.redo:
        made = read_json(prev_report)["clips"] + made
    run = {
        "video_id": vid, "source": {"url": a.url, "title": title, "meta": meta},
        "validation": val, "processed_at": time.strftime("%Y-%m-%d %H:%M"),
        "rules_source": (f"{rules_url} (re-checked {rules_now.get('checked_at', '?')}"
                         + (", CHANGED since last run" if rules_now.get("changed") else "")
                         + ("" if rules_now.get("fetched") else ", unreachable - last known rules used") + ")")
                        if rules_url else "campaign file (no rules page link to re-check)",
        "campaign_ai_rules": rules_now.get("ai_sentences", []),
        "assisted_features": feats, "organizer_confirmed_ai_assist": cfg.get("organizer_confirmed_ai_assist", False),
        "acquisition": acq, "test_footage": a.test_footage,
        "campaign": camp["id"] if camp else "tjr", "item_uid": a.item_uid,
        "stats": {"candidates": len(cands), "target_clips": max_clips, "source_minutes": round(duration / 60, 1),
                  "seconds": round(time.time() - t0)},
        "clips": made, "skipped": skipped,
    }
    rep = report.write_run_report(root, run)
    dash = report.build_dashboard(root)
    ready = sum(1 for c in made if c["qc"]["status"].startswith("READY"))
    log(f"Done in {(time.time() - t0) / 60:.1f} min: {len(made)} clips ({ready} ready for review)")
    log(f"Dashboard: {dash}")
    log(f"Compliance report: {rep}")
    log("Reminder: post manually, submit on Content Rewards within 30 min, check Insights audience geography.")
    return 0


def full_size_estimate(info: dict, cfg: dict) -> float | None:
    """Size of the full-quality file a whole-video download would have cost (for the report)."""
    h = cfg["download"]["max_height"]
    dur = info.get("duration") or 0
    best = None
    for f in info.get("formats") or []:
        if (f.get("height") or 0) <= h and f.get("vcodec") not in (None, "none"):
            size = f.get("filesize") or f.get("filesize_approx") or ((f.get("tbr") or 0) * 125 * dur)
            if size and (best is None or (f.get("height") or 0) >= best[0]):
                best = ((f.get("height") or 0), size)
    return round(best[1] / 1e6, 1) if best else None


if __name__ == "__main__":
    raise SystemExit(main())
