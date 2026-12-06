"""TJR Vault clipping pipeline: one URL in, reviewed-ready Reels out.

    ./clip.sh "https://youtu.be/VIDEO_ID"
    ./clip.sh URL --source-file ~/Downloads/stream.mp4     # platform blocked the download
    ./clip.sh URL --clips my_picks.csv                      # your own timestamps (start,end per line)
"""
from __future__ import annotations

import argparse
import csv
import shutil
import sys
import time
from pathlib import Path

from . import captions, highlights, llm, qc, report, sources
from .render import render_clip
from .transcribe import extract_audio, transcribe
from .util import load_config, log, output_root, read_json, require_binary, slugify, ts

RULES_SOURCE = "https://reachclipping.com/TJR (checked 2026-12-06; Content Rewards reference files require joining the campaign)"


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
            c = highlights.score_window(sents, idx[0], idx[-1], cfg["highlights"]["weights"])
            c["reasons"].append("picked manually")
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


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("url", help="Source video URL (must be an authorized TJR account)")
    ap.add_argument("--source-file", help="Use a video file you already downloaded instead of downloading")
    ap.add_argument("--clips", help="CSV of your own picks: start,end (e.g. 12:30,13:15). Skips auto-selection")
    ap.add_argument("--max-clips", type=int)
    ap.add_argument("--out", help="Output folder (default from config.json)")
    ap.add_argument("--config")
    ap.add_argument("--redo", action="store_true", help="Discard this video's earlier clips and pick again")
    ap.add_argument("--confirm-tjr-source", action="store_true",
                    help="With --source-file: you confirm the file comes from the URL's authorized TJR account")
    ap.add_argument("--test-footage", action="store_true",
                    help="Pipeline test on non-TJR footage. Outputs are marked TEST ONLY and must not be posted")
    a = ap.parse_args(argv)

    cfg = load_config(a.config)
    for b in ("ffmpeg", "ffprobe"):
        require_binary(b)
    root = output_root(cfg, a.out)
    feats = cfg["assisted_features"]
    t0 = time.time()

    # 1. Authorization
    val = sources.validate(a.url, cfg)
    if a.test_footage:
        val = {"authorized": False, "platform": "test", "channel": None,
               "evidence": ["TEST FOOTAGE: not a TJR source; outputs must not be posted"]}
    elif sources.platform_of(a.url) == "unknown":
        sys.exit("Rejected: not a YouTube, Kick, Instagram or TikTok URL from an authorized TJR account.")
    elif not val["authorized"] and (val["platform"] == "youtube" or val.get("other_account")):
        sys.exit(f"Rejected: this video is not from an authorized TJR channel ({'; '.join(val['evidence'])}).")
    log(f"Source check: {'; '.join(val['evidence'])}")

    if a.source_file and not a.test_footage and not val["authorized"]:
        if not a.confirm_tjr_source:
            sys.exit("Can't verify the account from this URL. If the file really is from an authorized TJR "
                     "account, rerun with --confirm-tjr-source (recorded in the compliance report).")
        val["authorized"] = True
        val["evidence"].append("Confirmed manually by you with --confirm-tjr-source")

    # 2. Acquire (the account is checked from metadata before anything downloads)
    def verify(info: dict) -> None:
        nonlocal val
        if a.test_footage:
            return
        val = sources.validate(a.url, cfg, info)
        if not val["authorized"]:
            raise sources.SourceError(f"Rejected: not an authorized TJR account ({'; '.join(val['evidence'])})")

    try:
        src, meta = sources.acquire(a.url, root, cfg, a.source_file, verify)
    except sources.SourceError as e:
        sys.exit(str(e))
    vid = slugify(str(meta.get("id") or src.stem), 30)
    title = meta.get("title") or val.get("title") or src.stem
    log(f"Source: {title} -> {src.name}")

    # 3. Transcribe (or manual mode: your timestamps, no speech recognition, no auto-subtitles)
    manual = not feats["transcription"]
    if manual:
        if not a.clips:
            sys.exit("Manual mode (transcription off in config.json): pass --clips picks.csv with start,end,quote.")
        tr = {"words": []}
    else:
        tr = transcribe(src, root, vid, cfg)
    audio = highlights.Audio(extract_audio(src, root / "work" / f"{vid}.wav"))
    words = tr["words"]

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
    max_clips = min(15, a.max_clips or h["max_clips"])
    if a.clips and manual:
        cands = manual_rows(a.clips)
        pool = cands
    elif a.clips:
        cands = manual_candidates(a.clips, tr, cfg)
        pool = cands
    else:
        if not feats["highlight_selection"]:
            sys.exit("Automatic highlight selection is off in config.json. Pass --clips picks.csv.")
        cands = highlights.candidates(tr, cfg)
        log(f"Scored {len(cands)} candidate windows")
        if llm.available(h["llm"]):
            log(f"Second opinion from local model {h['llm']['model']} on the top candidates...")
            top = highlights.pick(cands, 25, previous)
            for c in top:
                r = llm.rate(c["text"], h["llm"])
                if r:
                    lscore = 10 * sum(r[k] * h["weights"][k if k != "clarity" else "clarity"]
                                      for k in ("hook", "retention", "entertainment", "clarity", "shareability"))
                    c["llm"] = r
                    c["score"] = round(0.5 * c["score"] + 0.5 * lscore - (8 if not r["standalone"] else 0), 1)
            cands = sorted(top, key=lambda c: c["score"], reverse=True) + cands
        else:
            log("Ollama not running: using heuristic scoring only")
        pool = highlights.pick(cands, max_clips * 3, previous)

    # 5. Edit, render, check
    made, skipped = [], []
    others = list(previous)
    for c in pool:
        if len(made) >= max_clips:
            break
        if not a.clips and isinstance(c["score"], (int, float)) and c["score"] < h["min_score"] and len(made) >= h["min_clips"]:
            skipped.append({"s": c["s"], "e": c["e"], "reason": f"score {c['score']} below threshold {h['min_score']}"})
            continue
        if manual:
            fps = cfg["video"]["fps"]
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
                                        words[k0 - 1]["e"] if k0 > 0 else None, cfg["video"]["fps"])
        if edit["duration"] < 15:
            skipped.append({"s": c["s"], "e": c["e"], "reason": f"only {edit['duration']:.0f}s after removing dead air"})
            continue
        n = len(made) + len(previous) + 1
        quote = captions._quote(c["text"], [])
        name = f"{vid}_{n:02d}_{slugify(' '.join(quote.split()[:6]), 36)}"
        mp4 = root / "finished_clips" / f"{name}.mp4"
        thumb = root / "thumbnails" / f"{name}.jpg"
        log(f"Rendering {mp4.name}  [{ts(c['s'])}-{ts(c['e'])}, score {c['score']}]")
        clip = {**c, "edit": edit}
        rinfo = render_clip(src, edit, root / "work", mp4, thumb, cfg, n)
        fr = rinfo["framing"]
        if fr["face_presence"] < h["min_face_presence"] and feats["subject_tracking"] and not a.clips:
            log(f"  dropped: a face is on screen only {fr['face_presence'] * 100:.0f}% of the clip (every clip must feature TJR)")
            skipped.append({"s": c["s"], "e": c["e"], "reason": f"TJR on screen only {fr['face_presence'] * 100:.0f}%"})
            mp4.unlink(missing_ok=True); thumb.unlink(missing_ok=True)
            continue
        cap = captions.build(c, n, cfg, (c.get("llm") or {}).get("summary"),
                             cfg["audio"].get("music_credit") if rinfo["audio"]["music"] else None)
        if a.test_footage:
            cap["caption"] = "[TEST FOOTAGE - DO NOT POST]\n\n" + cap["caption"]
        qres = qc.check_clip(mp4, clip, rinfo, cap, others, cfg)
        if a.test_footage:
            qres["status"] = "TEST ONLY - DO NOT POST"
        (root / "captions" / f"{name}.txt").write_text(cap["caption"] + "\n")
        Path(rinfo["intermediate"]).unlink(missing_ok=True)
        entry = {
            "filename": mp4.name, "thumbnail": thumb.name, "source_url": a.url,
            "source_start": round(edit["segments"][0][0], 2), "source_end": round(edit["segments"][-1][1], 2),
            "duration": edit["duration"], "topic": c["topic"], "score": c["score"], "parts": c["parts"],
            "reasons": c["reasons"], "text": c["text"], "caption": cap["caption"], "hashtags": cap["hashtags"],
            "edit": {k: edit[k] for k in ("cuts", "removed_seconds", "raw_duration", "kept_nonspeech_gaps", "words_dropped")},
            "framing": fr, "audio": rinfo["audio"], "cover_time": rinfo["cover_time"], "qc": qres,
            "compliance": "Automated checks passed - needs your review" if qres["status"].startswith("READY") else qres["status"],
            "llm": c.get("llm"),
        }
        made.append(entry)
        others.append({"s": c["s"], "e": c["e"], "text": c["text"], "filename": mp4.name})
        log(f"  {qres['status']}" + (f" ({len(qres['flags'])} flags)" if qres["flags"] else ""))

    if previous and not a.redo:
        made = read_json(prev_report)["clips"] + made
    run = {
        "video_id": vid, "source": {"url": a.url, "title": title, "file": src.name, "meta": meta},
        "validation": val, "processed_at": time.strftime("%Y-%m-%d %H:%M"), "rules_source": RULES_SOURCE,
        "assisted_features": feats, "organizer_confirmed_ai_assist": cfg.get("organizer_confirmed_ai_assist", False),
        "test_footage": a.test_footage, "stats": {"candidates": len(cands), "seconds": round(time.time() - t0)},
        "clips": made, "skipped": skipped,
    }
    rep = report.write_run_report(root, run)
    dash = report.build_dashboard(root)
    shutil.rmtree(root / "work" / "_tmp", ignore_errors=True)
    ready = sum(1 for c in made if c["qc"]["status"].startswith("READY"))
    log(f"Done in {(time.time() - t0) / 60:.1f} min: {len(made)} clips ({ready} ready for review)")
    log(f"Dashboard: {dash}")
    log(f"Compliance report: {rep}")
    log("Reminder: post manually, submit on Content Rewards within 30 min, check Insights audience geography.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
