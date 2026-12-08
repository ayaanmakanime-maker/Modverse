"""Multi-platform hub: discover new content on every eligible campaign's sources, resolve authorised
media, clip it with the existing pipeline (FFmpeg streaming), and add the clips to the vault's
review queue. Nothing here publishes or submits anything; the vault's mode and gates decide that.

    ./hub.sh discover [--campaign ID]          find new content (official APIs / approved listings)
    ./hub.sh process  [--campaign ID] [--limit N]   clip queued items, add clips to the review queue
    ./hub.sh run      [--campaign ID]          discover, then process
    ./hub.sh status                            what is queued, blocked or done; API quota used today
    ./hub.sh retry UID | skip UID              put a failed item back in the queue / never process it
    --dry-run                                  say what would happen; fetches no media and changes nothing

Item states
    queued        authorised media is available: will be processed
    needs_media   discovered (e.g. a YouTube upload or Twitch VOD) but no authorised file yet: add it to the
                  campaign's footage library or Drive folder and the next discover links it
    discovered    discovery only (the source is listed for ideas/stats, never processed)
    daily         Kick VODs that ./daily.sh already handles (not processed twice)
    processing / done / failed / skipped
Kick sources with "pipeline": "daily" are left to ./daily.sh and not even listed unless --include-daily.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

from . import adapters, campaigns
from .adapters.base import AdapterError, NeedsCredentials, SourceItem
from .util import TOOL_DIR, load_config, log, output_root, read_json, slugify
from .vault import db as dbm
from .vault import publisher

STATUS_OF = {"ready": "queued", "needs_authorised_media": "needs_media", "discovery_only": "discovered",
             "daily_pipeline": "daily"}
MEDIA_SOURCES = ("library", "gdrive")


def _ledger(root: Path, cfg: dict) -> adapters.Ledger:
    h = cfg.get("hub") or {}
    return adapters.Ledger(root / "state_quota.json", {"youtube": int(h.get("youtube_units_per_day", 2000)),
                                                       "twitch": int(h.get("twitch_requests_per_day", 5000))})


def _row(it: SourceItem) -> dict:
    d = it.to_row()
    for k in ("stats", "hints", "extra"):
        d[k] = json.dumps(d[k], ensure_ascii=False, default=str)
    return d


def _item(r: dict) -> SourceItem:
    return SourceItem(campaign_id=r["campaign_id"], platform=r["platform"], source_key=r["source_key"],
                      item_id=r["item_id"], title=r["title"], url=r["url"], published_at=r["published_at"],
                      duration=r["duration"], kind=r["kind"], stats=json.loads(r["stats"] or "{}"),
                      hints=json.loads(r["hints"] or "[]"), media_status=r["media_status"], note=r["note"] or "",
                      extra=json.loads(r["extra"] or "{}"))


def upsert(db: dbm.DB, it: SourceItem, status: str, media_ref: str | None = None, note: str | None = None) -> str:
    """New items get `status`; known ones keep their progress (done/failed/skipped/processing) but
    refresh stats/hints, and move needs_media -> queued once authorised media turns up."""
    r = _row(it)
    old = db.one("SELECT status, media_ref FROM source_items WHERE uid=?", it.uid)
    now = dbm.now()
    if not old:
        db.x("INSERT INTO source_items(uid,campaign_id,platform,source_key,item_id,title,url,published_at,duration,kind,"
             "stats,hints,media_status,note,extra,status,media_ref,discovered_at,updated_at) "
             "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
             r["uid"], r["campaign_id"], r["platform"], r["source_key"], r["item_id"], r["title"], r["url"],
             r["published_at"], r["duration"], r["kind"], r["stats"], r["hints"], r["media_status"],
             note if note is not None else r["note"], r["extra"], status, media_ref, now, now)
        return status
    keep = old["status"] in ("done", "failed", "skipped", "processing")
    new_status = old["status"] if keep else status
    db.x("UPDATE source_items SET title=?, stats=?, hints=?, media_status=?, note=?, extra=?, duration=?, status=?, "
         "media_ref=COALESCE(?, media_ref), updated_at=? WHERE uid=?",
         r["title"], r["stats"], r["hints"], r["media_status"], note if note is not None else r["note"], r["extra"],
         r["duration"], new_status, media_ref, now, it.uid)
    return new_status


# ------------------------------------------------------------------ discover

def discover(root: Path, cfg: dict, only: str | None = None, dry: bool = False, limit: int = 20,
             include_daily: bool = False) -> dict:
    db = dbm.open_db(root)
    ledger = _ledger(root, cfg)
    report = {"campaigns": [], "new": 0, "blockers": []}
    learned = db.get("learned_campaigns") or {}
    for c in campaigns.ranked(learned):
        if only and c["id"] != only:
            continue
        e = c["_eligibility"]
        entry = {"id": c["id"], "eligible": e["process"], "reasons": e["reasons"], "sources": []}
        report["campaigns"].append(entry)
        if not e["process"]:
            log(f"[{c['id']}] skipped: {'; '.join(e['reasons'])}")
            continue
        srcs = [s for s in c["sources"] if s.get("enabled", True)]
        # media sources first, so discovered videos can be matched to their authorised files
        srcs.sort(key=lambda s: s["platform"] not in MEDIA_SOURCES)
        lib: list[SourceItem] = []
        for s in srcs:
            label = f"{s['platform']}:{s.get('channel') or s.get('folder_id') or s.get('path') or s.get('manifest') or s.get('feed') or 'urls'}"
            if s["platform"] == "kick" and s.get("pipeline", "daily") == "daily" and not include_daily:
                entry["sources"].append({"source": label, "items": 0, "note": "handled by ./daily.sh"})
                continue
            if s.get("pipeline") == "campaign_runner":  # e.g. The Cut: its own verified-asset runner
                entry["sources"].append({"source": label, "items": 0, "note": "handled by the campaign's own runner"})
                continue
            try:
                items = adapters.discover(c, s, ledger, limit)
            except NeedsCredentials as ex:
                report["blockers"].append({"campaign": c["id"], "source": label, "needs": str(ex)})
                entry["sources"].append({"source": label, "error": str(ex)})
                log(f"[{c['id']}] {label}: needs credentials: {ex}")
                continue
            except AdapterError as ex:
                entry["sources"].append({"source": label, "error": str(ex)})
                log(f"[{c['id']}] {label}: {ex}")
                if not dry:
                    db.event("discover", f"{c['id']} {label}: {str(ex)[:160]}", level="warn")
                continue
            if s["platform"] in MEDIA_SOURCES:
                lib += items
            n_new = 0
            for it in items:
                status, ref, note = STATUS_OF.get(it.media_status, "discovered"), None, None
                if status == "needs_media":
                    med, why = adapters.resolve_media(c, it, lib)
                    if med is not None:
                        status = "queued"
                        m = adapters.library.find_match(lib, it.platform, it.item_id, it.title)
                        ref = m.uid if m else None
                        note = why
                    else:
                        note = why
                if s["platform"] in MEDIA_SOURCES and s.get("match_only"):
                    status = "discovered"  # this folder only supplies files for other sources' items
                    note = "authorised copies for discovered videos (match_only)"
                is_new = not db.one("SELECT 1 FROM source_items WHERE uid=?", it.uid)
                if not dry:
                    upsert(db, it, status, ref, note)
                n_new += is_new
            report["new"] += n_new
            entry["sources"].append({"source": label, "items": len(items), "new": n_new})
            log(f"[{c['id']}] {label}: {len(items)} item(s), {n_new} new")
    if not dry:
        db.set("hub_last_discover", {"at": dbm.now(), "new": report["new"], "blockers": report["blockers"]})
    report["quota"] = {k: ledger.used(k) for k in ("youtube", "twitch")}
    return report


# ------------------------------------------------------------------ process

def _media_for(db: dbm.DB, c: dict, r: dict):
    it = _item(r)
    lib = []
    if r.get("media_ref"):
        m = db.one("SELECT * FROM source_items WHERE uid=?", r["media_ref"])
        if m:
            lib = [_item(m)]
    return adapters.resolve_media(c, it, lib) + (it,)


def _cli(cfg_path: str | None, root: Path, c: dict, it: SourceItem, med, max_clips: int, hints_file: Path | None):
    cmd = [sys.executable, "-m", "clipper.cli", it.url, "--campaign", c["id"], "--out", str(root),
           "--max-clips", str(max_clips), "--item-uid", it.uid, "--title", it.title or it.item_id]
    env = {k: v for k, v in os.environ.items() if k != "CLIPPER_MEDIA_HEADERS"}
    if med.kind in ("stream", "file"):
        cmd += ["--media-url", med.url, "--evidence", med.evidence]
        if med.headers:
            env["CLIPPER_MEDIA_HEADERS"] = json.dumps(med.headers)  # read once by the child, never on argv
    if hints_file:
        cmd += ["--hints", str(hints_file)]
    if cfg_path:
        cmd += ["--config", cfg_path]
    return cmd, env


def _report_for(root: Path, it: SourceItem, kind: str) -> Path | None:
    vid = slugify(str(it.item_id), 30) if kind in ("stream", "file") else None
    if vid and (root / "reports" / f"{vid}.json").exists():
        return root / "reports" / f"{vid}.json"
    cands = [p for p in (root / "reports").glob("*.json") if not p.name.startswith("_")]
    for p in sorted(cands, key=lambda p: p.stat().st_mtime, reverse=True)[:20]:
        try:
            if read_json(p).get("item_uid") == it.uid:
                return p
        except Exception:
            continue
    return None


def ingest_report(root: Path, cfg: dict, rep: Path, it: SourceItem) -> int:
    run = read_json(rep)
    if run.get("test_footage"):
        return 0
    db = dbm.open_db(root)
    n = 0
    for cl in run.get("clips") or []:
        # READY and NEEDS ATTENTION both go to your review queue (flags shown there); AUTOMATIC mode only
        # ever approves READY clips with no flags. Test-footage outputs never enter the queue.
        if cl.get("item_uid") != it.uid or str((cl.get("qc") or {}).get("status", "")).upper().startswith("TEST"):
            continue
        f = root / "finished_clips" / cl["filename"]
        if not f.exists():
            continue
        _, created = publisher.ingest_clip(db, cfg, f, cl, {
            "vod_id": it.item_id, "url": it.url, "title": it.title, "date": (it.published_at or "")[:10] or None,
            "campaign": it.campaign_id, "item_uid": it.uid, "platform": it.platform})
        n += created
    return n


def process(root: Path, cfg: dict, only: str | None = None, limit: int = 2, dry: bool = False,
            cfg_path: str | None = None, uid: str | None = None) -> dict:
    db = dbm.open_db(root)
    ranked = {c["id"]: c for c in campaigns.ranked(db.get("learned_campaigns") or {})}
    order = list(ranked)
    q = "SELECT * FROM source_items WHERE status='queued'" + (" AND uid=?" if uid else "")
    rows = db.q(q, *([uid] if uid else []))
    rows = [r for r in rows if (not only or r["campaign_id"] == only) and r["campaign_id"] in ranked]
    # best campaign first, then the item's own popularity; ties: newest first (two stable sorts)
    rows.sort(key=lambda r: r["published_at"] or "", reverse=True)
    rows.sort(key=lambda r: (order.index(r["campaign_id"]), -int((json.loads(r["stats"] or "{}")).get("viewCount") or 0)))
    out = {"processed": [], "would_process": [], "skipped": []}
    per_item = int((cfg.get("hub") or {}).get("clips_per_item", 3))
    for r in rows[:limit]:
        c = ranked[r["campaign_id"]]
        e = c["_eligibility"]
        if not e["process"]:
            out["skipped"].append({"uid": r["uid"], "why": e["reasons"]})
            continue
        med, why, it = _media_for(db, c, r)
        if med is None:
            out["skipped"].append({"uid": r["uid"], "why": [why]})
            if not dry:
                db.x("UPDATE source_items SET status='needs_media', note=?, updated_at=? WHERE uid=?", why, dbm.now(), r["uid"])
            continue
        if dry:
            out["would_process"].append({"uid": r["uid"], "title": r["title"], "media": med.public(), "how": why})
            continue
        hints_file = None
        if it.hints:
            hints_file = root / "work" / f"hints_{slugify(it.uid, 40)}.json"
            hints_file.parent.mkdir(parents=True, exist_ok=True)
            hints_file.write_text(json.dumps(it.hints))
        db.x("UPDATE source_items SET status='processing', attempts=attempts+1, updated_at=? WHERE uid=?", dbm.now(), r["uid"])
        cmd, env = _cli(cfg_path, root, c, it, med, per_item, hints_file)
        log(f"[{c['id']}] processing {it.platform} {it.item_id}: {it.title[:60]} ({why})")
        t0 = time.time()
        p = subprocess.run(cmd, env=env, cwd=str(TOOL_DIR), capture_output=True, text=True)
        if hints_file:
            hints_file.unlink(missing_ok=True)
        tail = adapters.base.scrub((p.stderr or p.stdout or "").strip().splitlines()[-1] if (p.stderr or p.stdout) else "")
        rep = _report_for(root, it, med.kind) if p.returncode == 0 else None
        if p.returncode != 0 or not rep:
            attempts = (db.one("SELECT attempts FROM source_items WHERE uid=?", r["uid"]) or {}).get("attempts") or 1
            final = "failed" if attempts >= int((cfg.get("hub") or {}).get("max_attempts", 3)) else "queued"
            db.x("UPDATE source_items SET status=?, last_error=?, updated_at=? WHERE uid=?", final, tail[:300] or
                 f"exit {p.returncode}", dbm.now(), r["uid"])
            db.event("process", f"{c['id']} {it.item_id}: {tail[:160] or 'failed'}", level="warn")
            out["processed"].append({"uid": r["uid"], "ok": False, "error": tail[:300], "status": final})
            continue
        n = ingest_report(root, cfg, rep, it)
        db.x("UPDATE source_items SET status='done', clips=?, processed_at=?, last_error=NULL, updated_at=? WHERE uid=?",
             n, dbm.now(), dbm.now(), r["uid"])
        db.event("process", f"{c['id']}: {n} clip(s) from {it.platform} '{it.title[:50]}' added for review")
        out["processed"].append({"uid": r["uid"], "ok": True, "clips_added": n, "seconds": round(time.time() - t0)})
    return out


# ------------------------------------------------------------------ status

def status(root: Path) -> dict:
    db = dbm.open_db(root)
    rows = db.q("SELECT campaign_id, platform, status, COUNT(*) n FROM source_items GROUP BY 1,2,3 ORDER BY 1,2,3")
    blocked = db.q("SELECT uid, title, status, note, last_error FROM source_items WHERE status IN ('needs_media','failed') "
                   "ORDER BY updated_at DESC LIMIT 20")
    led = adapters.Ledger(root / "state_quota.json")
    return {"counts": rows, "attention": blocked, "last_discover": db.get("hub_last_discover"),
            "quota_today": {k: led.used(k) for k in ("youtube", "twitch")}}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="hub", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["discover", "process", "run", "status", "retry", "skip"])
    ap.add_argument("uid", nargs="?")
    ap.add_argument("--campaign"); ap.add_argument("--limit", type=int, default=2)
    ap.add_argument("--per-source", type=int, default=20); ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--include-daily", action="store_true"); ap.add_argument("--config"); ap.add_argument("--out")
    a = ap.parse_args(argv)
    from . import env
    try:
        env.load()
    except env.InsecureEnvFile as e:
        sys.exit(str(e))
    cfg = load_config(a.config)
    root = output_root(cfg, a.out)
    try:
        campaigns.load_all()
    except campaigns.CampaignError as e:
        sys.exit(f"Campaign config error: {e}")
    if a.command in ("discover", "run"):
        print(json.dumps(discover(root, cfg, a.campaign, a.dry_run, a.per_source, a.include_daily), indent=1, default=str))
    if a.command in ("process", "run"):
        print(json.dumps(process(root, cfg, a.campaign, a.limit, a.dry_run, a.config, a.uid), indent=1, default=str))
    if a.command == "status":
        print(json.dumps(status(root), indent=1, default=str))
    if a.command in ("retry", "skip"):
        if not a.uid:
            sys.exit(f"{a.command} needs an item uid (see ./hub.sh status)")
        db = dbm.open_db(root)
        st = "queued" if a.command == "retry" else "skipped"
        if not db.one("SELECT 1 FROM source_items WHERE uid=?", a.uid):
            sys.exit(f"no item {a.uid}")
        db.x("UPDATE source_items SET status=?, attempts=0, updated_at=? WHERE uid=?", st, dbm.now(), a.uid)
        print(f"{a.uid}: {st}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
