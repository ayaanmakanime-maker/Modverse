"""The publishing engine: queue, schedule, safety gates, uploads, submissions, analytics, learning.

`tick()` runs every few minutes (launchd on the Mac). Each tick:
  1. stops at once if the emergency stop is on; skips publishing while paused,
  2. refreshes the campaign check (rules page) at most every few hours,
  3. auto-approves clips in AUTOMATIC mode (score >= auto bar, QC clean),
  4. schedules approved clips into free IST slots, per platform,
  5. moves every due post forward one step (upload -> processing -> published), each step
     persisted before the next, so a crash or reboot resumes instead of re-uploading,
  6. opens a Content Rewards submission (30-minute deadline) for each newly public post and
     alerts you; marks it missed if the deadline passes,
  7. collects analytics at 24 h / 72 h / 7 d and updates what the daily picker learns from.

Modes: DRY_RUN (default; simulates every step, no network), MANUAL_APPROVAL (only clips you
approve are published), AUTOMATIC (pre-approved by the quality bar; needs every gate below).
"""
from __future__ import annotations

import json
import math
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

from .. import campaigns as campaigns_mod
from .. import categories, rules
from ..util import log
from . import acct
from . import db as dbm
from . import instagram, metadata, notify, schedule, youtube
from .db import now, parse

PLATFORMS = ("youtube", "instagram")
CAMPAIGN_URL_DEFAULT = "https://contentrewards.com/c/campaigns/a2730f07-3202-4e24-8b92-9d7a34e29383"


class Stop(Exception):
    """Abort publishing for safety (account mismatch, campaign closed, ...)."""


def vcfg(cfg: dict) -> dict:
    return cfg.get("vault") or {}


def campaign_of(clip: dict | None) -> str:
    return (clip or {}).get("campaign_id") or "tjr"


def load_campaign(cid: str) -> dict | None:
    try:
        return campaigns_mod.get(cid)
    except campaigns_mod.CampaignError:
        return None


def cfg_for(cfg: dict, cid: str | None) -> dict:
    """The config a clip of campaign `cid` is captioned and checked with. TJR keeps the base config
    unchanged; another campaign gets its creator, credit, disclosure and required hashtags."""
    if (cid or "tjr") == "tjr":
        return cfg
    c = load_campaign(cid)
    return campaigns_mod.overlay(cfg, c) if c else cfg


# ------------------------------------------------------------------ ingest

def duplicate_of(db: dbm.DB, source_url: str | None, item_uid: str | None, s: float | None, e: float | None) -> str | None:
    """A queued clip cut from the same source moment (>= 50% overlap), even if re-rendered differently."""
    if s is None or e is None or not (source_url or item_uid):
        return None
    rows = db.q("SELECT id, source_start, source_end FROM clips WHERE status!='rejected' AND "
                "((item_uid IS NOT NULL AND item_uid=?) OR (source_url IS NOT NULL AND source_url=?))",
                item_uid or "", source_url or "")
    for r in rows:
        if r["source_start"] is None or r["source_end"] is None:
            continue
        ov = min(e, r["source_end"]) - max(s, r["source_start"])
        if ov > 0 and ov >= 0.5 * min(e - s, r["source_end"] - r["source_start"]):
            return r["id"]
    return None


def ingest_clip(db: dbm.DB, cfg: dict, file: Path, clip: dict, src: dict) -> tuple[str, bool]:
    """Add one finished clip (from a run report) to the queue with fresh, unique metadata."""
    text = clip.get("text") or ""
    cid_campaign = clip.get("campaign") or src.get("campaign") or "tjr"
    dup = duplicate_of(db, clip.get("source_url") or src.get("url"), clip.get("item_uid") or src.get("item_uid"),
                       clip.get("source_start"), clip.get("source_end"))
    if dup and not db.one("SELECT id FROM clips WHERE sha256=?", dbm.sha256(Path(file))):
        db.event("clip", f"Skipped a duplicate of clip {dup} (same source moment)", clip=dup)
        return dup, False
    cat = clip.get("category") or categories.classify(text)["category"]
    opener = None
    cap = Path(str(file).replace(".mp4", "_caption.txt"))
    if cap.exists():  # a caption you already reviewed: keep its opening quote
        first = cap.read_text().split("\n", 1)[0].strip()
        opener = first if first.startswith("“") else None
    rec = {"file": str(file), "vod_id": src.get("vod_id"), "source_url": clip.get("source_url") or src.get("url"),
           "source_title": src.get("title"), "source_date": src.get("date"),
           "source_start": clip.get("source_start"), "source_end": clip.get("source_end"),
           "duration": clip.get("duration"), "category": cat,
           "score": clip.get("score"), "rubric": clip.get("rubric"), "qc_status": clip["qc"]["status"],
           "qc_flags": clip["qc"]["flags"], "text": clip.get("text"), "headline": clip.get("headline"),
           "hooks": clip.get("hooks") or [], "money": clip.get("money") or [], "mood": clip.get("mood"),
           "style": clip.get("style"), "thumbnail": clip.get("thumbnail"), "campaign_id": cid_campaign,
           "source_platform": src.get("platform") or clip.get("source_platform"),
           "item_uid": clip.get("item_uid") or src.get("item_uid"), "predicted": clip.get("predicted")}
    cid, created = db.add_clip(rec)
    if created:
        c = db.clip(cid)
        meta = metadata.build({**c, "opener": opener}, cfg_for(cfg, cid_campaign), db.clips())
        db.update_clip(cid, yt_title=meta["yt_title"], yt_description=meta["yt_description"],
                       yt_tags=meta["yt_tags"], ig_caption=meta["ig_caption"])
        db.event("clip", f"New clip in the queue: {c.get('headline') or cid} ({c['duration']:.0f}s, score {c['score']})",
                 clip=cid)
    return cid, created


def ingest_delivered(root: Path, cfg: dict, delivered: list[dict], day: str) -> int:
    db = dbm.open_db(root)
    n = 0
    for r in delivered:
        f = root / "daily" / day / r["delivered_as"]
        _, created = ingest_clip(db, cfg, f, r["clip"], {"vod_id": r.get("vod_id"), "url": r.get("url"),
                                                          "title": r.get("vod_title"), "date": r.get("vod_date")})
        n += created
    return n


# ------------------------------------------------------------------ gates

def campaign(db: dbm.DB, root: Path, max_age_h: float = 4, cid: str = "tjr") -> dict:
    """The campaign's rules page, re-read at most every few hours (TJR's under its original key)."""
    key = "campaign" if cid == "tjr" else f"campaign:{cid}"
    snap = db.get(key) or {}
    if snap.get("checked") and time.time() - snap["checked"] < max_age_h * 3600:
        return snap
    c = load_campaign(cid) if cid != "tjr" else None
    if cid != "tjr" and not (c and c.get("rules_url")):
        return {}  # no rules page configured: eligibility rests on the campaign file alone
    r = rules.check(root) if cid == "tjr" else rules.check(root, url=c["rules_url"], key=campaigns_mod.rules_key(c))
    snap = {"checked": time.time(), "fetched": r.get("fetched"), "restricted": r.get("assisted_restricted"),
            "changed": r.get("changed"), "terms": r.get("terms") or snap.get("terms") or {},
            "ai_sentences": r.get("ai_sentences"), "error": r.get("error")}
    db.set(key, snap)
    if r.get("changed"):
        db.event("campaign", f"The {cid} campaign rules page changed since the last check: re-read {r.get('url')}",
                 level="warn")
    return snap


def campaign_block(db: dbm.DB, root: Path, cid: str, offline: bool = False) -> list[str]:
    """Reasons this campaign must not be published to now (its config + its rules page)."""
    c = load_campaign(cid)
    if not c:
        return [f"campaign '{cid}' has no valid config in campaigns/"]
    snap = (db.get("campaign" if cid == "tjr" else f"campaign:{cid}") or {}) if offline else campaign(db, root, cid=cid)
    e = campaigns_mod.eligibility(c, rules_snapshot={"terms": snap.get("terms"), "fetched": snap.get("fetched"),
                                                     "assisted_restricted": snap.get("restricted")} if snap else None)
    return [f"{cid}: {r}" for r in e["reasons"]]


def gates(db: dbm.DB, cfg: dict, root: Path, platform: str, offline: bool = False,
          account_key: str = acct.DEFAULT, cid: str = "tjr") -> list[str]:
    """Reasons live publishing must not happen right now (empty = clear)."""
    v = vcfg(cfg)
    why = []
    a = acct.get(platform, account_key)
    if not a or not a["enabled"]:
        why.append(f"{platform} account '{account_key}' is not enabled in campaigns/accounts.json")
    elif cid not in a["campaigns"]:
        why.append(f"{platform} account '{account_key}' does not post for campaign '{cid}'")
    if db.get("emergency_stop"):
        why.append("emergency stop is on")
    if db.get("paused"):
        why.append("publishing is paused")
    if not (v.get(platform) or {}).get("enabled", True):
        why.append(f"{platform} publishing is turned off in config")
    tag = "" if account_key == acct.DEFAULT else f" --account {account_key}"
    if not db.get(acct.bound(platform, account_key)):
        why.append(f"no {platform} account connected and confirmed{' for ' + account_key if tag else ''}")
    if not db.get(acct.tested(platform, account_key)):
        why.append(f"{platform} integration test not passed yet (./vault.sh test {platform}{tag})")
    why += campaign_block(db, root, cid, offline)
    if not offline and cid == "tjr":
        c = campaign(db, root)
        if not c.get("fetched") and not c.get("terms"):
            why.append("campaign rules could not be verified")
        if c.get("restricted"):
            why.append("the campaign page now restricts AI-assisted editing")
        if (c.get("terms") or {}).get("closed"):
            why.append("the campaign page says the campaign is closed or out of budget")
        allowed = (c.get("terms") or {}).get("platforms") or []
        name = {"youtube": "YouTube", "instagram": "Instagram"}[platform]
        if allowed and name not in allowed:
            why.append(f"{name} is not listed as an allowed platform on the campaign page")
    if not db.get(acct.cr_setting(cid)):
        why.append(f"Content Rewards account not confirmed for {cid} (./vault.sh connect contentrewards"
                   f"{'' if cid == 'tjr' else ' --campaign ' + cid})")
    if db.mode() == "AUTOMATIC":
        if not db.get("automatic_approved_at"):
            why.append("you have not approved AUTOMATIC mode")
        if not cfg.get("organizer_confirmed_ai_assist"):
            why.append("organizer permission for AI-assisted editing not confirmed (config organizer_confirmed_ai_assist)")
    return why


def verify_account(db: dbm.DB, platform: str, account_key: str | None = None) -> dict:
    """Live account id must equal the one you confirmed (and accounts.json's expected_id, if set).
    Any mismatch pauses everything. Runs with the account's own token."""
    key = account_key or acct.active()
    with acct.use(key):
        return _verify_account(db, platform, key)


def _verify_account(db: dbm.DB, platform: str, key: str) -> dict:
    bound = db.get(acct.bound(platform, key)) or {}
    live = youtube.channel() if platform == "youtube" else instagram.account()
    expected = (acct.get(platform, key) or {}).get("expected_id")
    if str(live["id"]) != str(bound.get("id")) or (expected and str(expected) != str(live["id"])):
        db.set("paused", True)
        notify.send(db, "Account mismatch: publishing paused",
                    f"{platform} token belongs to {live.get('title') or live.get('username')} ({live['id']}), "
                    f"not the confirmed {bound.get('name')} ({bound.get('id')}).", urgent=True)
        raise Stop(f"{platform} account '{key}' mismatch")
    return live


# ------------------------------------------------------------------ approvals + scheduling

def auto_approve(db: dbm.DB, cfg: dict) -> int:
    bar = cfg["daily"].get("auto_publish_min_score", 75)
    n = 0
    for c in db.clips("pending_review"):
        if (c.get("score") or 0) >= bar and str(c.get("qc_status", "")).startswith("READY") and not c.get("qc_flags"):
            if not metadata.validate(c, cfg_for(cfg, campaign_of(c))):
                db.update_clip(c["id"], status="approved", approved_at=now(), note="auto-approved (quality bar)")
                db.event("approve", f"Auto-approved {c.get('headline') or c['id']} (score {c['score']})", clip=c["id"])
                n += 1
    return n


def route(db: dbm.DB, cfg: dict, clip: dict, platform: str, slot: datetime, load: dict) -> dict | None:
    """The account a clip goes to on `platform`: one that posts for the clip's campaign, is under its
    daily cap that IST day and has that slot free; the least-loaded wins (ties: accounts.json order)."""
    day = schedule.ist_day(schedule.utc(slot))
    target = int(vcfg(cfg).get("clips_per_day", 3))
    ok = []
    for a in acct.for_campaign(platform, campaign_of(clip)):
        k = (platform, a["key"])
        n = load.get((k, day), 0)
        if n < acct.daily_cap(a, target) and schedule.utc(slot) not in load.get((k, "slots"), set()):
            ok.append((n, a))
    return min(ok, key=lambda t: t[0])[1] if ok else None


def _load(db: dbm.DB) -> dict:
    """Posts already planned, per (platform, account) and IST day, plus the slots each account uses."""
    load: dict = {}
    for p in db.q("SELECT platform, COALESCE(account_key,'default') k, scheduled_at FROM posts WHERE state!='cancelled'"):
        key = (p["platform"], p["k"])
        if p["platform"] == "instagram":  # stored staggered; count it against the slot it was planned in
            continue
        d = schedule.ist_day(p["scheduled_at"])
        load[(key, d)] = load.get((key, d), 0) + 1
        load.setdefault((key, "slots"), set()).add(p["scheduled_at"])
    for p in db.q("SELECT i.platform, COALESCE(i.account_key,'default') k, COALESCE(y.scheduled_at, i.scheduled_at) s "
                  "FROM posts i LEFT JOIN posts y ON y.clip_id=i.clip_id AND y.platform='youtube' "
                  "WHERE i.platform='instagram' AND i.state!='cancelled'"):
        key = (p["platform"], p["k"])
        d = schedule.ist_day(p["s"])
        load[(key, d)] = load.get((key, d), 0) + 1
        load.setdefault((key, "slots"), set()).add(p["s"])
    return load


def plan(db: dbm.DB, cfg: dict, at: datetime | None = None) -> int:
    """Give approved clips the next free slots, each platform on an account that posts for the
    clip's campaign. Slots are US/UK audience hours (DST-aware) or fixed IST times (config
    vault.slot_mode), inside the windows when you can submit. The Instagram post of a clip is
    offset from its YouTube post by `stagger_minutes`. A clip whose campaign is blocked waits."""
    v = vcfg(cfg)
    at = at or datetime.now(timezone.utc)
    windows = v.get("assisted_windows", [["18:00", "00:30"]])
    assisted = v.get("submission_mode", "assisted") != "automated" or not db.get("cr_automation_permitted")
    upcoming = schedule.slots_for(v, at + timedelta(minutes=10), windows if assisted else None)
    load = _load(db)
    made = 0
    blocked: dict[str, list] = {}
    for c in sorted(db.clips("approved"), key=lambda c: (-(c.get("score") or 0), c["created_at"])):
        cid = campaign_of(c)
        if cid not in blocked:
            blocked[cid] = campaign_block(db, Path(db.path).parent, cid, offline=True)
        if blocked[cid]:
            continue
        pfs = [pf for pf in PLATFORMS if (v.get(pf) or {}).get("enabled", True)]
        done = {p["platform"] for p in db.q("SELECT platform FROM posts WHERE clip_id=?", c["id"])}
        pfs = [pf for pf in pfs if pf not in done]
        if not pfs:
            continue
        chosen = None
        for slot in upcoming:
            picks = {pf: route(db, cfg, c, pf, slot, load) for pf in pfs}
            picks = {pf: a for pf, a in picks.items() if a}
            if picks:
                chosen = (slot, picks)
                break
        if not chosen:
            if not any(acct.for_campaign(pf, cid) for pf in pfs):
                db.event("schedule", f"No account posts for campaign '{cid}' (campaigns/accounts.json); "
                         f"{c.get('headline') or c['id']} waits", level="warn", clip=c["id"])
            continue
        slot, picks = chosen
        when = schedule.utc(slot)
        for pf, a in picks.items():
            t = slot + timedelta(minutes=int(v.get("stagger_minutes", 10)) if pf == "instagram" else 0)
            db.schedule(c["id"], pf, schedule.utc(t), (db.get(acct.bound(pf, a["key"])) or {}).get("id"), a["key"])
            k = ((pf, a["key"]), schedule.ist_day(when))
            load[k] = load.get(k, 0) + 1
            load.setdefault(((pf, a["key"]), "slots"), set()).add(when)
        db.update_clip(c["id"], status="scheduled")
        who = ", ".join(f"{pf}:{a['key']}" for pf, a in picks.items())
        db.event("schedule", f"Scheduled {c.get('headline') or c['id']} for {schedule.ist(when)} ({who})", clip=c["id"])
        made += 1
    return made


# ------------------------------------------------------------------ one post, one step

def step(db: dbm.DB, cfg: dict, root: Path, post: dict) -> None:
    with acct.use(post.get("account_key") or acct.DEFAULT):
        _step(db, cfg, root, post)


def _step(db: dbm.DB, cfg: dict, root: Path, post: dict) -> None:
    clip = db.clip(post["clip_id"])
    cid = campaign_of(clip)
    cfg = cfg_for(cfg, cid)
    key = post.get("account_key") or acct.DEFAULT
    mode = db.mode()
    if mode == "DRY_RUN":
        db.set_post(post["id"], state="simulated", url=f"dry-run://{post['platform']}/{clip['id']}",
                    published_at=now(), error=None)
        db.event("dry-run", f"[dry run] would publish {clip.get('headline') or clip['id']} to {post['platform']}",
                 clip=clip["id"])
        _after_publish(db, cfg, post["id"], simulated=True)
        return
    if mode == "MANUAL_APPROVAL" and clip["status"] not in ("scheduled", "approved", "published"):
        db.set_post(post["id"], state="held", error="clip is not approved")
        return
    blocked = gates(db, cfg, root, post["platform"], account_key=key, cid=cid)
    if blocked:
        if post["state"] != "held" or post.get("error") != "; ".join(blocked):
            db.event("hold", f"Holding {post['platform']} post of {clip.get('headline') or clip['id']}: {'; '.join(blocked)}",
                     level="warn", post=post["id"])
        db.set_post(post["id"], state="held", error="; ".join(blocked))
        return
    issues = metadata.validate(clip, cfg)
    if issues:
        db.set_post(post["id"], state="held", error="metadata: " + "; ".join(issues))
        return
    f = Path(clip["file"])
    if not f.exists() or dbm.sha256(f) != clip["sha256"]:
        db.set_post(post["id"], state="failed", error="video file missing or changed since approval")
        return
    try:
        if post["platform"] == "youtube":
            _youtube(db, cfg, post, clip, f)
        else:
            _instagram(db, cfg, post, clip, f)
    except Stop as e:
        db.set_post(post["id"], state="held", error=str(e))
    except (youtube.AuthError, instagram.AuthError) as e:
        db.set("paused", True)
        db.set_post(post["id"], state="held", error=str(e))
        notify.send(db, "Reconnect needed: publishing paused", str(e), urgent=True, cfg=cfg)
    except Exception as e:  # network / API error: keep the state, retry next tick (with backoff)
        n = (post.get("attempts") or 0) + 1
        db.set_post(post["id"], attempts=n, error=str(e)[:300])
        db.event("error", f"{post['platform']} step failed (attempt {n}): {str(e)[:160]}", level="error", post=post["id"])
        if n >= int(vcfg(cfg).get("max_attempts", 6)):
            db.set_post(post["id"], state="failed")
            notify.send(db, f"{post['platform']} upload failed", f"{clip.get('headline') or clip['id']}: {str(e)[:120]}",
                        urgent=True, cfg=cfg)


def _youtube(db, cfg, post, clip, f: Path) -> None:
    pid = post["id"]
    if post["state"] in ("scheduled", "held", "uploading"):
        verify_account(db, "youtube", acct.active())
        quota = db.get("yt_quota") or {}
        today = datetime.now(timezone(timedelta(hours=-8))).date().isoformat()  # quota resets at Pacific midnight
        used = quota.get(today, 0)
        cost = int((vcfg(cfg).get("youtube") or {}).get("insert_cost", 1600))
        if used + cost > int((vcfg(cfg).get("youtube") or {}).get("quota_per_day", 10000)):
            raise Stop("YouTube API daily quota would be exceeded; will retry after the reset")
        marker = f"tjrvault-{clip['id']}"
        vid = None
        if post["state"] == "uploading" and not post.get("session"):
            vid = youtube.find_by_marker(marker)  # ambiguous earlier failure: did it land?
        if not vid:
            sess = post.get("session")
            if not sess:
                meta = {"title": clip["yt_title"], "description": clip["yt_description"], "tags": clip["yt_tags"],
                        "category_id": (vcfg(cfg).get("youtube") or {}).get("category_id", "24"), "privacy": "public",
                        "paid_promotion": True}
                sess = youtube.start_upload(f, meta)  # session URI is saved before any byte is sent
                db.set_post(pid, state="uploading", session=sess)
                db.set("yt_quota", {today: used + cost})
            try:
                vid = youtube.resume_upload(sess, f)
            except RuntimeError as e:
                if "expired" not in str(e):
                    raise
                vid = youtube.find_by_marker(marker)
                if not vid:  # the session died before completing: start a fresh one next tick
                    db.set_post(pid, state="uploading", session=None)
                    raise
        db.set_post(pid, state="processing", remote_id=vid, session=None, url=f"https://www.youtube.com/shorts/{vid}")
        post = db.post(pid)
    if post["state"] == "processing":
        st = youtube.verify(post["remote_id"])
        if not st.get("exists"):
            raise RuntimeError("uploaded video not found yet")
        if st.get("rejection"):
            db.set_post(pid, state="failed", error=f"YouTube rejected it: {st['rejection']}")
            notify.send(db, "YouTube rejected an upload", st["rejection"], urgent=True, cfg=cfg)
            return
        if st.get("upload") == "processed" and st.get("privacy") != "public":
            db.set_post(pid, state="failed", public=0,
                        error="YouTube kept the video PRIVATE: the API project has not passed Google's compliance "
                              "audit (uploads from unaudited projects are locked private). Not submitted.")
            db.set("paused_youtube_reason", "unaudited API project")
            notify.send(db, "YouTube upload locked private",
                        "Your Google API project needs the YouTube API audit before public uploads. Nothing was submitted.",
                        urgent=True, cfg=cfg)
            return
        if not st.get("public"):
            return  # still processing; next tick checks again
        db.set_post(pid, state="published", public=1, published_at=now(), url=st["url"], error=None)
        db.update_clip(clip["id"], status="published")
        _after_publish(db, cfg, pid)


def _instagram(db, cfg, post, clip, f: Path) -> None:
    pid = post["id"]
    ig_id = (db.get(acct.bound("instagram")) or {}).get("id")
    if post["state"] in ("scheduled", "held", "uploading"):
        verify_account(db, "instagram", acct.active())
        lim = instagram.publishing_limit(ig_id)
        if lim.get("total") and (lim.get("used") or 0) >= lim["total"]:
            raise Stop("Instagram 24-hour publishing limit reached")
        if post["state"] == "uploading" and not post.get("session"):
            mid = instagram.find_by_caption(ig_id, clip["ig_caption"])
            if mid:
                return _ig_done(db, cfg, pid, clip, mid)
        cont = post.get("session")
        if not cont:  # the container id is saved before the bytes go up, so a retry reuses it
            cont = instagram.create_container(ig_id, clip["ig_caption"])["id"]
            db.set_post(pid, state="uploading", session=cont)
        instagram.upload({"id": cont, "uri": f"{instagram.RUPLOAD}/{instagram.VER}/{cont}"}, f)
        db.set_post(pid, state="processing", session=cont)
        post = db.post(pid)
    if post["state"] == "processing":
        st = instagram.container_status(post["session"])
        if st["code"] in ("ERROR", "EXPIRED"):
            db.set_post(pid, state="failed", error=f"Instagram processing {st['code']}: {st.get('detail')}")
            notify.send(db, "Instagram processing failed", str(st.get("detail"))[:150], urgent=True, cfg=cfg)
            return
        if st["code"] == "PUBLISHED":
            mid = instagram.find_by_caption(ig_id, clip["ig_caption"])
            if mid:
                return _ig_done(db, cfg, pid, clip, mid)
        if st["code"] != "FINISHED":
            return
        existing = instagram.find_by_caption(ig_id, clip["ig_caption"])
        mid = existing or instagram.publish(ig_id, post["session"])
        _ig_done(db, cfg, pid, clip, mid)


def _ig_done(db, cfg, pid, clip, media_id) -> None:
    m = instagram.media(media_id)
    db.set_post(pid, state="published", public=1, remote_id=media_id, url=m.get("permalink"), published_at=now(),
                session=None, error=None)
    db.update_clip(clip["id"], status="published")
    _after_publish(db, cfg, pid)


def submit_target(db, cfg, cid: str) -> tuple[str, int, str]:
    """(campaign page to submit on, minutes allowed, campaign name) for a clip's campaign."""
    c = load_campaign(cid) or {}
    snap = db.get("campaign" if cid == "tjr" else f"campaign:{cid}") or {}
    mins = int((snap.get("terms") or {}).get("submit_within_minutes") or c.get("submit_within_minutes") or 30)
    url = (vcfg(cfg).get("campaign_url") if cid == "tjr" else None) or c.get("submit_url") or CAMPAIGN_URL_DEFAULT
    return url, mins, (c.get("creator") or {}).get("name") or cid.upper()


def _after_publish(db, cfg, pid: int, simulated: bool = False) -> None:
    post = db.post(pid)
    cid = campaign_of(db.clip(post["clip_id"]))
    camp, mins, name = submit_target(db, cfg, cid)
    deadline = (parse(post["published_at"]) + timedelta(minutes=mins)).strftime("%Y-%m-%dT%H:%M:%SZ")
    sid = db.open_submission(pid, post["url"], deadline)
    if simulated:
        if sid:
            db.set_submission(sid, state="simulated", note="dry run")
        return
    notify.send(db, f"Submit now ({mins} min): {post['platform']}",
                f"Your {post['platform']} post is live: {post['url']} (link copied). Submit it to the {name} campaign "
                f"before {schedule.ist(deadline)}, then mark it submitted in the dashboard.",
                urgent=True, cfg=cfg, open_url=camp, copy=post["url"])


# ------------------------------------------------------------------ deadlines, analytics, learning

def deadlines(db, cfg) -> None:
    for s in db.q("SELECT * FROM submissions WHERE state='pending'"):
        d = parse(s["deadline_at"])
        left = (d - datetime.now(timezone.utc)).total_seconds()
        if left < 0:
            db.set_submission(s["id"], state="missed", note="30-minute window passed without a confirmed submission")
            notify.send(db, "Submission window missed", s["url"], urgent=True, cfg=cfg)
        elif left < 600 and not (s.get("note") or "").startswith("reminded"):
            db.set_submission(s["id"], note="reminded")
            notify.send(db, "10 minutes left to submit", s["url"], urgent=True, cfg=cfg, copy=s["url"])


BUCKETS = (("24h", 24), ("72h", 72), ("7d", 168))


def analytics(db, cfg, force: bool = False) -> int:
    n = 0
    for p in db.q("SELECT * FROM posts WHERE state='published'"):
        age_h = (datetime.now(timezone.utc) - parse(p["published_at"])).total_seconds() / 3600
        have = {m["bucket"] for m in db.q("SELECT bucket FROM metrics WHERE post_id=?", p["id"])}
        due = [b for b, h in BUCKETS if age_h >= h and b not in have]
        if not due and not force:
            continue
        try:
            with acct.use(p.get("account_key") or acct.DEFAULT):
                if p["platform"] == "youtube":
                    start = parse(p["published_at"]).date().isoformat()
                    s = youtube.stats(p["remote_id"], start, datetime.now(timezone.utc).date().isoformat())
                else:
                    s = instagram.stats(p["remote_id"])
        except Exception as e:
            db.event("analytics", f"stats unavailable for post {p['id']}: {str(e)[:120]}", level="warn")
            continue
        for b in (due or ["latest"]):
            db.x("INSERT OR REPLACE INTO metrics(post_id,bucket,taken_at,views,likes,comments,shares,saves,avg_view_pct,"
                 "avg_view_sec,subs_gained,geo,raw) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",
                 p["id"], b, now(), s.get("views"), s.get("likes"), s.get("comments"), s.get("shares"), s.get("saves"),
                 s.get("avg_view_pct"), s.get("avg_view_sec"), s.get("subs_gained"),
                 json.dumps(s.get("geo")) if s.get("geo") else None, json.dumps(s))
            n += 1
    if n:
        learn(db)
    return n


def learn(db) -> dict:
    """Per-category performance from real numbers (latest snapshot per post, 72 h+ preferred)."""
    rows = db.q("""SELECT c.category, p.platform, p.scheduled_at, c.duration, c.headline, m.views, m.bucket
                   FROM posts p JOIN clips c ON c.id=p.clip_id JOIN metrics m ON m.post_id=p.id
                   WHERE m.views IS NOT NULL""")
    best: dict[tuple, dict] = {}
    rank = {"24h": 1, "72h": 2, "7d": 3, "latest": 0}
    for r in rows:
        k = (r["category"], r["platform"], r["scheduled_at"])
        if k not in best or rank[r["bucket"]] > rank[best[k]["bucket"]]:
            best[k] = r
    perf: dict[str, dict] = {}
    for r in best.values():
        p = perf.setdefault(r["category"], {"n": 0, "sum": 0.0})
        p["n"] += 1
        p["sum"] += math.log10(1 + (r["views"] or 0))
    out = {c: {"n": v["n"], "mean_log_views": round(v["sum"] / v["n"], 3)} for c, v in perf.items()}
    db.set("learned_perf", out)
    return out


# ------------------------------------------------------------------ queue health

def queue_health(db, cfg) -> dict:
    v = vcfg(cfg)
    per_day = int(v.get("clips_per_day", 3))
    ready = len(db.clips("approved")) + len(db.clips("scheduled"))
    pending = len(db.clips("pending_review"))
    days = (ready + (pending if db.mode() != "AUTOMATIC" else 0)) / max(1, per_day)
    return {"approved_or_scheduled": ready, "pending_review": pending, "days_left": round(days, 1),
            "target": per_day * int(v.get("buffer_days", 7)), "low": days < float(v.get("low_queue_days", 2))}


# ------------------------------------------------------------------ the tick

def tick(root: Path, cfg: dict, offline: bool = False, at: datetime | None = None) -> dict:
    """One pass. `at` (dry-run rehearsals only) pretends it is that time for scheduling."""
    db = dbm.open_db(root)
    if at is not None and db.mode() != "DRY_RUN":
        raise ValueError("time travel is only allowed in DRY_RUN")
    at_s = (at or datetime.now(timezone.utc)).strftime("%Y-%m-%dT%H:%M:%SZ")
    out = {"mode": db.mode(), "steps": 0}
    if db.get("emergency_stop"):
        out["stopped"] = True
        return out
    if not offline:  # the rules check runs in every mode (read-only), so the dashboard shows live terms
        try:
            ids = ["tjr"] + [k for k, c in campaigns_mod.load_all().items() if k != "tjr" and c.get("enabled", True)]
        except campaigns_mod.CampaignError as e:
            ids = ["tjr"]
            db.event("campaign", f"campaign config error: {str(e)[:160]}", level="error")
        for cid in ids:
            try:
                campaign(db, root, cid=cid)
            except Exception as e:
                db.event("campaign", f"{cid} rules check failed: {str(e)[:120]}", level="warn")
    if db.mode() == "AUTOMATIC":
        out["auto_approved"] = auto_approve(db, cfg)
    out["scheduled"] = plan(db, cfg, at)
    v = vcfg(cfg)
    assisted = v.get("submission_mode", "assisted") != "automated" or not db.get("cr_automation_permitted")
    windows = v.get("assisted_windows", [["18:00", "00:30"]])
    for p in db.due(at_s) + db.q("SELECT * FROM posts WHERE state='held' AND scheduled_at<=?", at_s):
        if db.get("emergency_stop"):
            break
        if db.get("paused") and db.mode() != "DRY_RUN":
            break
        # A post that missed its slot (the Mac was asleep or off) goes back to the queue for a new slot
        # when it is more than 3 h late, or when you couldn't submit it in time right now: a Mac that
        # wakes at 2 AM must not post the 11:30 PM clip while you're asleep.
        real_now = datetime.now(timezone.utc)
        lateness = (real_now - parse(p["scheduled_at"])).total_seconds()
        missed = lateness > 3 * 3600 or (assisted and lateness > 15 * 60
                                          and not schedule.assisted_ok(real_now, windows))
        if missed and p["state"] in ("scheduled", "held") and db.mode() != "DRY_RUN":
            db.x("DELETE FROM posts WHERE id=?", p["id"])
            # re-plan once nothing of this clip is waiting; plan() only adds the platforms still missing
            if not db.q("SELECT id FROM posts WHERE clip_id=? AND state IN ('scheduled','held')", p["clip_id"]):
                db.update_clip(p["clip_id"], status="approved")
            db.event("reschedule", f"{p['platform']} post {p['id']} missed its slot (Mac asleep or off?); "
                     "it moves to your next posting window", level="warn")
            continue
        step(db, cfg, root, p)
        out["steps"] += 1
    deadlines(db, cfg)
    if db.mode() != "DRY_RUN" and not offline:
        out["metrics"] = analytics(db, cfg)
    h = queue_health(db, cfg)
    if h["low"] and db.get("low_queue_alert") != datetime.now(timezone.utc).date().isoformat():
        db.set("low_queue_alert", datetime.now(timezone.utc).date().isoformat())
        notify.send(db, "Clip queue running low", f"{h['days_left']} days of clips left; production will top it up.",
                    cfg=cfg)
    out["queue"] = h
    db.set("last_tick", now())
    log(f"tick: mode {out['mode']}, {out['steps']} post step(s), queue {h['days_left']} days")
    return out
