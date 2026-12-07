"""TJR Vault command line. Run through ./vault.sh.

  status                         queue, mode, accounts, next posts
  tick                           one scheduler pass (launchd runs this every 5 minutes)
  produce [--count N]            top the clip queue up from Kick (daily runner), if it's low
  ingest-used                    add clips already delivered by the daily runner to the queue
  approve CLIP [--headline TEXT] / reject CLIP / edit CLIP --field yt_title --value "..."
  mode DRY_RUN|MANUAL_APPROVAL|AUTOMATIC [--i-approve]
  pause | resume | stop | unstop  (stop = emergency stop: nothing moves until `unstop`)
  connect youtube --client-secret FILE | connect instagram [--token]   [--account KEY]
  connect contentrewards [--campaign ID]
  test youtube|instagram [--account KEY]   private/unpublished integration test against your real account
  accounts                       publishing accounts (campaigns/accounts.json) and their connection state
  submitted POST [--ref ID]      you submitted this post on Content Rewards
  reviewed POST approved|rejected [--note TEXT]   what Content Rewards decided about the submission
  earnings SUBMISSION USD [--views N] | payment USD [--fees USD] [--note TEXT]
  cleanup [--dry]                free disk space (never touches queued clips)
  rehearse [--hours 30]          full DRY-RUN rehearsal of the next day (simulated clock)
  dashboard [--port 8765]        local dashboard (http://127.0.0.1:PORT, token-protected)
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from ..util import TOOL_DIR, load_config, log, output_root, read_json
from . import acct, accounts, db as dbm, publisher, revenue, schedule, storage


def _root(cfg, out=None) -> Path:
    return output_root(cfg, out)


def cmd_status(db, cfg, root):
    h = publisher.queue_health(db, cfg)
    print(f"Mode: {db.mode()}   paused: {bool(db.get('paused'))}   emergency stop: {bool(db.get('emergency_stop'))}")
    for a in acct.registry():
        pf, k = a["platform"], a["key"]
        b = db.get(acct.bound(pf, k))
        print(f"{pf:10s} {k:10s} {'bound to ' + b['name'] + ' (' + str(b['id']) + ')' if b else 'not connected'}"
              f"{'' if db.get(acct.tested(pf, k)) else '   [integration test pending]'}"
              f"   campaigns: {', '.join(a['campaigns'])}{'' if a['enabled'] else '   [disabled]'}")
    print(f"Content Rewards (tjr): {'confirmed' if db.get('content_rewards') else 'not confirmed'}")
    print(f"Queue: {h['pending_review']} awaiting review, {h['approved_or_scheduled']} approved/scheduled "
          f"({h['days_left']} days; target {h['target']})")
    for p in db.q("SELECT p.*, c.headline FROM posts p JOIN clips c ON c.id=p.clip_id "
                  "WHERE p.state NOT IN ('published','simulated','cancelled') ORDER BY scheduled_at LIMIT 12"):
        print(f"  #{p['id']:<4} {p['platform']:9s} {schedule.ist(p['scheduled_at'])}  {p['state']:10s} "
              f"{(p['headline'] or p['clip_id'])[:44]}  {('! ' + p['error'][:60]) if p['error'] else ''}")
    for a in acct.registry():
        if not a["enabled"]:
            continue
        for cid in a["campaigns"]:
            why = publisher.gates(db, cfg, root, a["platform"], offline=True, account_key=a["key"], cid=cid)
            if db.mode() != "DRY_RUN" and why:
                print(f"  {a['platform']}:{a['key']} ({cid}) live publishing blocked: {'; '.join(why)}")


def cmd_produce(db, cfg, root, count: int | None, config: str | None):
    h = publisher.queue_health(db, cfg)
    v = cfg.get("vault") or {}
    deficit = h["target"] - h["approved_or_scheduled"] - h["pending_review"]
    n = count or max(0, min(int(v.get("max_renders_per_run", 5)), deficit))
    if n <= 0:
        log(f"Queue is full ({h['days_left']} days of clips); nothing to produce.")
        return 0
    from .. import daily
    argv = ["--reels", str(n), "--force", "--out", str(root)] + (["--config", config] if config else [])
    log(f"Producing {n} clip(s) to top the queue up toward {h['target']}...")
    try:
        return daily.main(argv)
    except SystemExit as e:
        db.event("produce", f"production stopped: {e}", level="warn")
        return 1


def cmd_ingest_used(db, cfg, root):
    used = read_json(TOOL_DIR / "state" / "used.json") if (TOOL_DIR / "state" / "used.json").exists() else []
    vods = read_json(TOOL_DIR / "state" / "vods.json") if (TOOL_DIR / "state" / "vods.json").exists() else {}
    n = 0
    for u in used:
        rep = next(iter(root.glob(f"reports/{u['vod_id'][:30]}*.json")), None)
        if not rep or rep.name.endswith("_campaign_rules.json"):
            continue
        clip = next((c for c in read_json(rep).get("clips", []) if c["filename"] == u.get("file")), None)
        if not clip:
            continue
        orig = root / "finished_clips" / clip["filename"]
        # prefer the delivered copy (what you reviewed); it is byte-identical to the finished clip
        day_dir = root / "daily" / u.get("delivered", "")
        f = next((p for p in day_dir.glob("*.mp4") if orig.exists() and p.stat().st_size == orig.stat().st_size), orig)
        if not f.exists():
            continue
        v = vods.get(u["vod_id"], {})
        _, created = publisher.ingest_clip(db, cfg, f, clip, {"vod_id": u["vod_id"], "url": v.get("url"),
                                                              "title": v.get("title"), "date": v.get("date")})
        n += created
    log(f"{n} clip(s) added to the queue")


def cmd_test(db, cfg, root, platform: str, account: str = acct.DEFAULT):
    with acct.use(account):
        return _cmd_test(db, cfg, root, platform, account)


def _cmd_test(db, cfg, root, platform: str, account: str):
    """Real-account integration test that never publishes publicly: YouTube gets a 4-second test card
    uploaded UNLISTED (which also reveals whether your API project is audit-locked to private);
    Instagram gets a container uploaded and processed but never published."""
    from . import instagram, youtube
    card = root / "work" / "vault_test_card.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "color=c=0x101418:s=1080x1920:d=4:r=30",
                    "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", "4", "-vf",
                    "drawtext=text='TJR Vault connection test':fontcolor=white:fontsize=60:x=(w-tw)/2:y=(h-th)/2",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", str(card)], check=True)
    if not acct.get(platform, account):
        sys.exit(f"No {platform} account '{account}' in campaigns/accounts.json")
    live = publisher.verify_account(db, platform, account)
    print(f"Account check OK: {live.get('title') or live.get('username')} ({live['id']})")
    if platform == "youtube":
        uri = youtube.start_upload(card, {"title": "TJR Vault connection test (safe to delete)",
                                          "description": "Automated connection test. Not public.", "tags": [],
                                          "privacy": "unlisted", "paid_promotion": False})
        vid = youtube.resume_upload(uri, card)
        import time
        for _ in range(30):
            st = youtube.verify(vid)
            if st.get("upload") in ("processed", "rejected", "failed"):
                break
            time.sleep(10)
        print(f"Uploaded test video {vid}: privacy={st.get('privacy')}, upload={st.get('upload')}")
        if st.get("privacy") == "private":
            db.set(acct.tested("youtube"), None)
            print("RESULT: your Google API project is locked to PRIVATE uploads (not yet audited by YouTube).\n"
                  "Apply with the YouTube API Services audit form; until then YouTube publishing stays off.\n"
                  "Delete the test video in YouTube Studio.")
            return 1
        db.set(acct.tested("youtube"), {"at": dbm.now(), "video": vid})
        print("RESULT: OK. Uploads keep their privacy setting. Delete the unlisted test video in YouTube Studio.")
    else:
        ig_id = (db.get(acct.bound("instagram")) or {})["id"]
        lim = instagram.publishing_limit(ig_id)
        c = instagram.create_container(ig_id, "TJR Vault connection test (never published)")
        instagram.upload(c, card)
        st = instagram.wait_ready(c["id"], timeout=600)
        print(f"Container {c['id']}: {st['code']} (publishing quota {lim.get('used')}/{lim.get('total')})")
        if st["code"] != "FINISHED":
            print("RESULT: Instagram did not process the test upload; check app permissions.")
            return 1
        db.set(acct.tested("instagram"), {"at": dbm.now(), "container": c["id"]})
        print("RESULT: OK. Nothing was published (the unpublished container expires by itself in 24 h).")
    db.event("test", f"{platform} integration test passed (account '{account}')")
    return 0


def cmd_rehearse(db_path: Path, cfg, root, hours: float):
    """Copy the queue into a scratch database, force DRY_RUN, and step a simulated clock through
    the next `hours` every 5 minutes. Your real queue is untouched."""
    import shutil
    import tempfile
    tmp = Path(tempfile.mkdtemp(prefix="vault_rehearsal_"))
    shutil.copy2(db_path, tmp / "vault.db") if db_path.exists() else None
    for sub in ("reports",):
        (tmp / sub).mkdir(exist_ok=True)
    rdb = dbm.DB(tmp / "vault.db")
    rdb.set("mode", "DRY_RUN")
    rdb.x("DELETE FROM posts WHERE state IN ('scheduled','held')")
    for c in rdb.clips("pending_review"):
        rdb.update_clip(c["id"], status="approved", note="rehearsal: treated as approved")
    for c in rdb.clips("scheduled"):
        rdb.update_clip(c["id"], status="approved")
    t = datetime.now(timezone.utc)
    end = t + timedelta(hours=hours)
    while t < end:
        publisher.tick(tmp, cfg, offline=True, at=t)
        t += timedelta(minutes=5)
    rows = rdb.q("SELECT p.platform, p.scheduled_at, p.state, p.url, c.headline, c.yt_title, s.state sub "
                 "FROM posts p JOIN clips c ON c.id=p.clip_id LEFT JOIN submissions s ON s.post_id=p.id "
                 "ORDER BY p.scheduled_at")
    print(f"Rehearsal of the next {hours:.0f} h (simulated, nothing sent):")
    for r in rows:
        print(f"  {schedule.ist(r['scheduled_at'])}  {r['platform']:9s} {r['state']:9s} sub={r['sub']}  {r['yt_title'][:60]}")
    return rows


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="vault", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command")
    ap.add_argument("args", nargs="*")
    ap.add_argument("--config"); ap.add_argument("--out")
    ap.add_argument("--count", type=int); ap.add_argument("--headline"); ap.add_argument("--field"); ap.add_argument("--value")
    ap.add_argument("--i-approve", action="store_true"); ap.add_argument("--client-secret"); ap.add_argument("--token", action="store_true")
    ap.add_argument("--ref"); ap.add_argument("--views", type=int); ap.add_argument("--fees", type=float, default=0.0)
    ap.add_argument("--note"); ap.add_argument("--dry", action="store_true"); ap.add_argument("--offline", action="store_true")
    ap.add_argument("--hours", type=float, default=30); ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--account", default=acct.DEFAULT); ap.add_argument("--campaign", default="tjr")
    a = ap.parse_args(argv)
    cfg = load_config(a.config)
    root = _root(cfg, a.out)
    db = dbm.open_db(root)
    c = a.command
    if c == "status":
        cmd_status(db, cfg, root)
    elif c == "tick":
        print(json.dumps(publisher.tick(root, cfg, offline=a.offline), default=str))
    elif c == "produce":
        return cmd_produce(db, cfg, root, a.count, a.config)
    elif c == "ingest-used":
        cmd_ingest_used(db, cfg, root)
    elif c in ("approve", "reject"):
        cid = a.args[0]
        if not db.clip(cid):
            sys.exit(f"No clip {cid}")
        kv = {"status": "approved" if c == "approve" else "rejected", "approved_at": dbm.now() if c == "approve" else None}
        if a.headline:
            kv["headline"] = a.headline
        db.update_clip(cid, **kv)
        db.event("approve" if c == "approve" else "reject", f"{c}d clip {cid} (command line)", clip=cid)
        print(f"{cid}: {kv['status']}")
    elif c == "edit":
        db.update_clip(a.args[0], **{a.field: a.value})
        print("saved")
    elif c == "mode":
        m = a.args[0].upper()
        if m not in dbm.MODES:
            sys.exit(f"Mode must be one of {dbm.MODES}")
        if m == "AUTOMATIC":
            if not a.i_approve:
                sys.exit("AUTOMATIC publishes pre-approved clips and opens submissions without asking. "
                         "Re-run with --i-approve to confirm it's your decision.")
            why = [w for a in acct.registry() if a["enabled"] for cid in a["campaigns"]
                   for w in publisher.gates(db, cfg, root, a["platform"], offline=True, account_key=a["key"], cid=cid)
                   if "approved AUTOMATIC" not in w]
            if why:
                sys.exit("Not switching: " + "; ".join(sorted(set(why))))
            db.set("automatic_approved_at", dbm.now())
        db.set("mode", m)
        db.event("mode", f"Mode set to {m}")
        print(f"Mode: {m}")
    elif c in ("pause", "resume", "stop", "unstop"):
        if c == "pause":
            db.set("paused", True)
        elif c == "resume":
            db.set("paused", False)
        elif c == "stop":
            db.set("emergency_stop", True)
        else:
            db.set("emergency_stop", False)
        db.event("control", f"{c} (command line)", level="warn")
        print(c + " done")
    elif c == "connect":
        what = a.args[0]
        if what == "youtube":
            if not a.client_secret:
                sys.exit("Pass --client-secret PATH (the OAuth client JSON from Google Cloud, Desktop app type).")
            accounts.connect_youtube(db, a.client_secret, account=a.account)
        elif what == "instagram":
            accounts.connect_instagram(db, token_mode=a.token, account=a.account)
        elif what == "contentrewards":
            url, _, name = publisher.submit_target(db, cfg, a.campaign)
            if not publisher.load_campaign(a.campaign):
                sys.exit(f"No valid campaign '{a.campaign}' in campaigns/")
            accounts.connect_contentrewards(db, url, campaign_id=a.campaign, name=name)
        else:
            sys.exit("connect youtube | instagram | contentrewards")
    elif c == "test":
        return cmd_test(db, cfg, root, a.args[0], a.account)
    elif c == "accounts":
        for r in acct.registry():
            b = db.get(acct.bound(r["platform"], r["key"])) or {}
            print(json.dumps({"platform": r["platform"], "key": r["key"], "enabled": r["enabled"],
                              "campaigns": r["campaigns"], "per_day": r["per_day"], "expected_id": r["expected_id"],
                              "bound": {k: b.get(k) for k in ("id", "name", "handle")} if b else None,
                              "tested": bool(db.get(acct.tested(r["platform"], r["key"])))}))
    elif c == "reviewed":
        pid, verdict = int(a.args[0]), a.args[1].lower()
        if verdict not in ("approved", "rejected"):
            sys.exit("reviewed POST approved|rejected")
        s = db.one("SELECT * FROM submissions WHERE post_id=?", pid)
        if not s or s["state"] not in ("submitted", "approved", "rejected"):
            sys.exit("That post has no submitted entry to review")
        db.set_submission(s["id"], state=verdict, reviewed_at=dbm.now(), **({"note": a.note} if a.note else {}))
        db.event("submission", f"Post {pid} submission {verdict} on Content Rewards")
        print(f"marked {verdict}")
    elif c == "submitted":
        pid = int(a.args[0])
        s = db.one("SELECT * FROM submissions WHERE post_id=?", pid)
        if not s:
            sys.exit("No submission is open for that post")
        db.set_submission(s["id"], state="submitted", submitted_at=dbm.now(), ref=a.ref)
        print("marked submitted")
    elif c == "earnings":
        db.set_submission(int(a.args[0]), confirmed_usd=float(a.args[1]),
                          **({"eligible_views": a.views} if a.views is not None else {}))
        print("saved")
    elif c == "payment":
        db.x("INSERT INTO payments(received_at,amount_usd,fees_usd,note) VALUES(?,?,?,?)", dbm.now(), float(a.args[0]),
             a.fees, a.note)
        print("saved")
    elif c == "revenue":
        print(json.dumps(revenue.summary(db, cfg), indent=2, default=str))
    elif c == "cleanup":
        print(json.dumps(storage.cleanup(root, db, cfg, dry=a.dry), indent=2))
    elif c == "rehearse":
        cmd_rehearse(db.path, cfg, root, a.hours)
    elif c == "dashboard":
        from . import dashboard
        dashboard.serve(root, cfg, a.port, a.config)
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
