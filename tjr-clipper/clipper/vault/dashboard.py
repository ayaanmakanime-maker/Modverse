"""Local dashboard: http://127.0.0.1:8765 (only this Mac can reach it).

Access: a random token in ~/.tjr-vault/dashboard_token. `./vault.sh dashboard` prints the one link
that sets it as a same-site cookie; every request needs that cookie, POSTs must also come from the
dashboard's own origin, and the Host header must be 127.0.0.1/localhost (blocks DNS rebinding).
Nothing here shows access tokens; account panels show names, ids and status only.
"""
from __future__ import annotations

import errno
import http.server
import json
import mimetypes
import os
import re
import secrets as pysecrets
import subprocess
import sys
import threading
import urllib.parse
from pathlib import Path

from ..util import TOOL_DIR, read_json
from . import acct, db as dbm, publisher, revenue, schedule, storage

STATIC = Path(__file__).parent / "static"
HOME = Path(os.environ.get("TJR_VAULT_HOME", Path.home() / ".tjr-vault"))


def token() -> str:
    p = HOME / "dashboard_token"
    if not p.exists():
        HOME.mkdir(parents=True, exist_ok=True)
        os.chmod(HOME, 0o700)
        p.write_text(pysecrets.token_urlsafe(24))
        os.chmod(p, 0o600)
    return p.read_text().strip()


# ------------------------------------------------------------------ data for the panels

def overview(db, cfg, root) -> dict:
    today = schedule.ist_day(dbm.now())
    posts = db.q("SELECT * FROM posts")
    up_today = [p for p in posts if p["state"] in ("published", "simulated") and p.get("published_at")
                and schedule.ist_day(p["published_at"]) == today]
    upcoming = db.q("SELECT p.id, p.platform, p.scheduled_at, p.state, p.error, c.headline, c.id clip_id FROM posts p "
                    "JOIN clips c ON c.id=p.clip_id WHERE p.state IN ('scheduled','held','uploading','processing') "
                    "ORDER BY p.scheduled_at LIMIT 10")
    for u in upcoming:
        u["when"] = schedule.ist(u["scheduled_at"])
    views = db.one("SELECT SUM(v) t FROM (SELECT (SELECT views FROM metrics m WHERE m.post_id=p.id ORDER BY taken_at DESC LIMIT 1) v "
                   "FROM posts p WHERE p.state='published')") or {}
    rev = revenue.summary(db, cfg)
    return {"mode": db.mode(), "paused": bool(db.get("paused")), "stopped": bool(db.get("emergency_stop")),
            "uploads_today": len(up_today), "queue": publisher.queue_health(db, cfg), "upcoming": upcoming,
            "total_views": views.get("t"), "estimated_usd": rev["estimated_gross_usd"], "confirmed_usd": rev["confirmed_usd"],
            "received_usd": rev["received_usd"], "last_tick": db.get("last_tick"),
            "blocked": _blocked(db, cfg, root)}


def _blocked(db, cfg, root) -> dict:
    """Why live publishing is blocked, per account and campaign (offline: no network)."""
    out = {}
    for a in acct.registry():
        if not a["enabled"]:
            continue
        for cid in a["campaigns"]:
            label = f"{a['platform']}" + ("" if a["key"] == acct.DEFAULT else f":{a['key']}") + ("" if cid == "tjr" else f" ({cid})")
            out[label] = publisher.gates(db, cfg, root, a["platform"], offline=True, account_key=a["key"], cid=cid)
    return out


def sources(db, cfg, root) -> dict:
    st = TOOL_DIR / "state"
    vods = read_json(st / "vods.json") if (st / "vods.json").exists() else {}
    used = read_json(st / "used.json") if (st / "used.json").exists() else []
    per = {}
    for u in used:
        per[u["vod_id"]] = per.get(u["vod_id"], 0) + 1
    rows = [{"id": k, "title": v.get("title"), "date": v.get("date"), "minutes": round((v.get("duration") or 0) / 60),
             "category": v.get("category"), "transcribed_at": v.get("transcribed_at"), "clips_used": per.get(k, 0),
             "url": v.get("url")} for k, v in vods.items()]
    rows.sort(key=lambda r: r.get("date") or "", reverse=True)
    errs = db.q("SELECT at, message FROM events WHERE kind IN ('produce','discover') ORDER BY id DESC LIMIT 10")
    return {"recordings": rows, "last_production": db.get("last_production"), "errors": errs,
            "channel": cfg["daily"]["channel"], "max_new_per_run": cfg["daily"]["max_new_vods_per_run"]}


def clips(db, root, status: str | None, cfg: dict | None = None) -> list[dict]:
    out = []
    suffix: dict[str, str] = {}
    for c in db.clips(status):
        cid = publisher.campaign_of(c)
        if cid not in suffix:
            cc = publisher.cfg_for(cfg, cid)["caption"] if cfg else {"required_hashtag": "#TJR"}
            suffix[cid] = " " + " ".join([cc["required_hashtag"]] + list(cc.get("extra_required_hashtags") or [])) + " #shorts"
        f = Path(c["file"])
        try:
            rel = f.resolve().relative_to(root.resolve()).as_posix()
        except ValueError:
            rel = None
        thumb = root / "thumbnails" / (c.get("thumbnail") or "")
        out.append({**{k: c.get(k) for k in ("id", "status", "headline", "hooks", "category", "score", "rubric", "duration",
                                              "qc_status", "qc_flags", "source_title", "source_date", "source_start",
                                              "source_end", "source_url", "yt_title", "yt_description", "ig_caption",
                                              "text", "money", "style", "created_at", "note")},
                    "video": rel, "thumb": thumb.relative_to(root).as_posix() if c.get("thumbnail") and thumb.exists() else None,
                    "campaign_id": cid, "title_suffix": suffix[cid], "source_platform": c.get("source_platform"),
                    "predicted": c.get("predicted"),
                    "posts": db.q("SELECT id, platform, account_key, state, url, scheduled_at FROM posts WHERE clip_id=?", c["id"])})
    return out


def queue(db) -> list[dict]:
    rows = db.q("""SELECT p.*, c.headline, COALESCE(c.campaign_id,'tjr') campaign_id, s.id sub_id, s.state sub_state, s.deadline_at, s.submitted_at, s.ref
                   FROM posts p JOIN clips c ON c.id=p.clip_id LEFT JOIN submissions s ON s.post_id=p.id
                   ORDER BY p.scheduled_at DESC LIMIT 200""")
    for r in rows:
        r["when"] = schedule.ist(r["scheduled_at"]) if r.get("scheduled_at") else None
        r.pop("session", None)
    return rows


def accounts(db, cfg) -> dict:
    from . import secrets
    out = {}
    for pf, key in (("youtube", "youtube_oauth"), ("instagram", "instagram_oauth")):
        rec = secrets.get(key) or {}
        out[pf] = {"bound": db.get(f"bound_{pf}"), "tested": db.get(f"tested_{pf}"),
                   "token_stored": bool(rec), "token_expires": rec.get("expires_at") if pf == "instagram" else None}
    out["content_rewards"] = db.get("content_rewards")
    out["campaign"] = {k: v for k, v in (db.get("campaign") or {}).items() if k != "ai_sentences"}
    out["organizer_confirmed_ai_assist"] = bool(cfg.get("organizer_confirmed_ai_assist"))
    out["registry"], out["slots"] = registry_panel(db, cfg)
    return out


def registry_panel(db, cfg) -> tuple[list[dict], dict]:
    """Every publishing account: connection, test, campaigns, daily cap and what is planned (no tokens)."""
    from datetime import datetime, timedelta, timezone
    from . import secrets
    v = cfg.get("vault") or {}
    today = schedule.ist_day(dbm.now())
    rows = []
    try:
        reg = acct.registry()
    except acct.AccountError as e:
        return [{"error": str(e)}], {}
    for a in reg:
        pf, k = a["platform"], a["key"]
        b = db.get(acct.bound(pf, k)) or None
        planned = db.q("SELECT p.id, p.scheduled_at, p.state, c.headline, COALESCE(c.campaign_id,'tjr') campaign_id "
                       "FROM posts p JOIN clips c ON c.id=p.clip_id WHERE p.platform=? AND COALESCE(p.account_key,'default')=? "
                       "AND p.state IN ('scheduled','held','uploading','processing') ORDER BY p.scheduled_at LIMIT 15", pf, k)
        for r in planned:
            r["when"] = schedule.ist(r["scheduled_at"])
        today_n = sum(1 for r in db.q("SELECT scheduled_at FROM posts WHERE platform=? AND COALESCE(account_key,'default')=? "
                                      "AND state!='cancelled'", pf, k) if schedule.ist_day(r["scheduled_at"]) == today)
        tok = secrets.get(acct.secret(pf, k)) or {}
        rows.append({**a, "bound": {x: b.get(x) for x in ("id", "name", "handle", "picture", "confirmed_at")} if b else None,
                     "tested": db.get(acct.tested(pf, k)), "token_stored": bool(tok),
                     "token_expires": tok.get("expires_at") if pf == "instagram" and isinstance(tok, dict) else None,
                     "cap": acct.daily_cap(a, int(v.get("clips_per_day", 3))), "today": today_n, "planned": planned,
                     "content_rewards": {cid: bool(db.get(acct.cr_setting(cid))) for cid in a["campaigns"]}})
    windows = v.get("assisted_windows", [["18:00", "00:30"]])
    nxt = schedule.slots_for(v, datetime.now(timezone.utc), windows, days=2)[:8]
    return rows, {"mode": v.get("slot_mode", "ist"), "next": [schedule.ist(schedule.utc(t)) for t in nxt],
                  "audience": v.get("audience_slots"), "windows": windows, "per_day": int(v.get("clips_per_day", 3))}


# ------------------------------------------------------------------ campaigns, creators, platforms, discovery

def _snap(db, cid: str) -> dict:
    s = db.get("campaign" if cid == "tjr" else f"campaign:{cid}") or {}
    return {"terms": s.get("terms"), "fetched": s.get("fetched"), "assisted_restricted": s.get("restricted")} if s else {}


def campaigns_panel(db, cfg) -> dict:
    from .. import campaigns as cm
    try:
        rows = cm.ranked(db.get("learned_campaigns") or {})
    except cm.CampaignError as e:
        return {"error": str(e), "campaigns": []}
    by = revenue.summary(db, cfg)["by_campaign"]
    try:
        reg = acct.registry()
    except acct.AccountError:
        reg = []
    out = []
    for c in rows:
        cid = c["id"]
        e = cm.eligibility(c, rules_snapshot=_snap(db, cid) or None)
        clips_ = {r["status"]: r["n"] for r in db.q("SELECT status, COUNT(*) n FROM clips WHERE COALESCE(campaign_id,'tjr')=? "
                                                     "GROUP BY status", cid)}
        items = {r["status"]: r["n"] for r in db.q("SELECT status, COUNT(*) n FROM source_items WHERE campaign_id=? "
                                                    "GROUP BY status", cid)}
        wm = c.get("watermark")
        out.append({
            "id": cid, "name": c["name"], "enabled": c.get("enabled", True), "creator": c["creator"],
            "eligibility": e, "priority": c["_priority"], "rules_url": c.get("rules_url"), "submit_url": c.get("submit_url"),
            "permission": c["permission"], "creator_eligibility": c["creator_eligibility"],
            "sources": [{"platform": s_["platform"], "enabled": s_.get("enabled", True), "media": s_.get("media"),
                         "pipeline": s_.get("pipeline"),
                         "label": s_.get("channel") or s_.get("folder_id") or s_.get("path") or s_.get("manifest")
                         or s_.get("feed") or (f"{len(s_.get('urls') or [])} URL(s)" if s_.get("urls") else "")}
                        for s_ in c["sources"]],
            "publish_platforms": c.get("publish_platforms"), "payout": c["payout"], "audience": c["audience"],
            "required_hashtags": c["caption"]["required_hashtags"], "credit": c["caption"].get("credit"),
            "watermark": (Path(wm["file"]).name if wm and wm.get("file") else None), "duration": c["duration"],
            "budget": c.get("budget"), "expires": c.get("expires"), "clips": clips_, "items": items,
            "earnings": by.get(cid), "accounts": [f"{a['platform']}:{a['key']}" for a in reg if a["enabled"] and cid in a["campaigns"]],
            "content_rewards_confirmed": bool(db.get(acct.cr_setting(cid)))})
    return {"campaigns": out}


def creators_panel(db, cfg) -> list[dict]:
    camps = campaigns_panel(db, cfg).get("campaigns", [])
    by: dict[str, dict] = {}
    for c in camps:
        name = c["creator"].get("name") or c["id"]
        r = by.setdefault(name, {"name": name, "credit": c["creator"].get("credit"), "campaigns": [], "platforms": set(),
                                 "sources": [], "clips": 0, "published": 0})
        r["campaigns"].append({"id": c["id"], "name": c["name"], "eligible": c["eligibility"]["process"]})
        for s_ in c["sources"]:
            r["platforms"].add(s_["platform"])
            r["sources"].append(f"{s_['platform']}: {s_['label']}" + ("" if s_["enabled"] else " (off)"))
        r["clips"] += sum(c["clips"].values())
        r["published"] += c["clips"].get("published", 0)
    return [{**r, "platforms": sorted(r["platforms"])} for r in by.values()]


def platforms_panel(db, root) -> dict:
    from .. import env
    from ..adapters.base import Ledger
    try:
        creds = env.describe()
        cred_err = None
    except env.InsecureEnvFile as e:
        creds, cred_err = {}, str(e)
    counts: dict[str, dict] = {}
    for r in db.q("SELECT platform, status, COUNT(*) n FROM source_items GROUP BY 1, 2"):
        counts.setdefault(r["platform"], {})[r["status"]] = r["n"]
    led = Ledger(root / "state_quota.json")
    needs = {"youtube": ["YOUTUBE_API_KEY"], "twitch": ["TWITCH_CLIENT_ID", "TWITCH_CLIENT_SECRET"],
             "gdrive": ["GOOGLE_DRIVE_API_KEY|GOOGLE_DRIVE_TOKEN"], "kick": [], "direct": [], "library": []}
    def ready(req):
        return all(any((creds.get(x) or {}).get("set") for x in r.split("|")) for r in req)
    plats = [{"platform": pf, "discovery_ready": ready(req), "needs": req, "items": counts.get(pf, {})} for pf, req in needs.items()]
    return {"sources": plats, "credentials": creds, "credentials_error": cred_err,
            "quota_today": {k: led.used(k) for k in ("youtube", "twitch")},
            "last_discover": db.get("hub_last_discover"),
            "publishing": [{"platform": a["platform"], "key": a["key"], "connected": bool(db.get(acct.bound(a["platform"], a["key"]))),
                            "tested": bool(db.get(acct.tested(a["platform"], a["key"]))), "enabled": a["enabled"]}
                           for a in acct.registry()]}


def items_panel(db, status: str | None) -> list[dict]:
    from ..adapters.base import scrub
    q = "SELECT * FROM source_items" + (" WHERE status=?" if status else "") + " ORDER BY COALESCE(published_at, discovered_at) DESC LIMIT 300"
    out = []
    for r in db.q(q, *([status] if status else [])):
        hints = json.loads(r.get("hints") or "[]")
        stats = json.loads(r.get("stats") or "{}")
        out.append({k: r.get(k) for k in ("uid", "campaign_id", "platform", "title", "published_at", "duration", "kind",
                                           "status", "note", "clips", "attempts", "processed_at")}
                   | {"url": scrub(r.get("url") or ""), "last_error": scrub(r.get("last_error") or "") or None,
                      "hints": len(hints), "views": stats.get("viewCount")})
    return out


def analytics(db) -> dict:
    rows = db.q("""SELECT p.id post, p.platform, p.scheduled_at, p.published_at, c.category, c.duration, c.style,
                   c.headline, c.hooks, m.bucket, m.views, m.avg_view_pct, m.avg_view_sec, m.likes, m.shares, m.comments,
                   m.geo, m.taken_at
                   FROM metrics m JOIN posts p ON p.id=m.post_id JOIN clips c ON c.id=p.clip_id ORDER BY m.taken_at""")
    latest: dict[int, dict] = {}
    for r in rows:
        latest[r["post"]] = r
    def group(key):
        g: dict[str, list] = {}
        for r in latest.values():
            k = key(r)
            if k is not None and r["views"] is not None:
                g.setdefault(k, []).append(r["views"])
        return [{"label": k, "n": len(v), "avg_views": round(sum(v) / len(v)),
                 "median_views": sorted(v)[len(v) // 2]} for k, v in sorted(g.items(), key=lambda kv: -sum(kv[1]) / len(kv[1]))]
    def hook_src(r):
        try:
            hs = json.loads(r["hooks"]) if isinstance(r["hooks"], str) else (r["hooks"] or [])
        except ValueError:
            hs = []
        h = next((x for x in hs if x.get("text") == r["headline"]), None)
        return (h or {}).get("source") or ("none" if not r["headline"] else "edited")
    geo: dict[str, int] = {}
    for r in latest.values():
        if r.get("geo"):
            for k, v in json.loads(r["geo"]).items():
                geo[k] = geo.get(k, 0) + (v or 0)
    tot = sum(geo.values())
    series = {}
    for r in rows:
        if r["views"] is None:
            continue
        d = (r["taken_at"] or "")[:10]
        series.setdefault(r["platform"], {}).setdefault(d, {})[r["post"]] = r["views"]
    over_time = {pf: [{"date": d, "views": sum(v.values())} for d, v in sorted(m.items())] for pf, m in series.items()}
    best = sorted(latest.values(), key=lambda r: -(r["views"] or 0))[:10]
    return {"over_time": over_time, "by_category": group(lambda r: r["category"]),
            "by_platform": group(lambda r: r["platform"]), "by_style": group(lambda r: r["style"]),
            "by_hook": group(hook_src),
            "by_slot": group(lambda r: schedule.ist(r["scheduled_at"])[-13:] if r.get("scheduled_at") else None),
            "by_length": group(lambda r: f"{int(r['duration'] // 10 * 10)}-{int(r['duration'] // 10 * 10 + 9)} s" if r.get("duration") else None),
            "geo": [{"country": k, "views": v, "share": round(100 * v / tot, 1)} for k, v in sorted(geo.items(), key=lambda kv: -kv[1])[:12]] if tot else [],
            "geo_note": "YouTube only: Instagram does not expose per-Reel countries through its API.",
            "best": [{k: r[k] for k in ("post", "platform", "headline", "views", "avg_view_pct", "category")} for r in best],
            "posts_measured": len(latest), "learned": db.get("learned_perf")}


def system(db, cfg, root) -> dict:
    return {"storage": storage.usage(root), "events": db.q("SELECT * FROM events ORDER BY id DESC LIMIT 150"),
            "mode": db.mode(), "paused": bool(db.get("paused")), "stopped": bool(db.get("emergency_stop")),
            "last_tick": db.get("last_tick"), "producing": bool(_JOBS.get("produce") and _JOBS["produce"].poll() is None)}


_JOBS: dict[str, subprocess.Popen] = {}


# ------------------------------------------------------------------ server

def serve(root: Path, cfg: dict, port: int = 8765, config_path: str | None = None) -> None:
    tok = token()
    local = threading.local()

    class _PerThreadDB:  # sqlite connections stay on the thread that opened them
        def __getattr__(self, k):
            if not hasattr(local, "db"):
                local.db = dbm.open_db(root)
            return getattr(local.db, k)
    db = _PerThreadDB()
    hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}
    origins = {f"http://{h}" for h in hosts}

    class H(http.server.BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _cookie_ok(self) -> bool:
            c = self.headers.get("Cookie") or ""
            m = re.search(r"(?:^|;\s*)vt=([^;]+)", c)
            return bool(m) and pysecrets.compare_digest(m.group(1), tok)

        def _send(self, code: int, body, ctype="application/json", headers=None):
            data = body if isinstance(body, bytes) else json.dumps(body, default=str).encode()
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("X-Frame-Options", "DENY")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("Content-Security-Policy", "default-src 'self'; img-src 'self' data: https:; media-src 'self'; "
                                                        "style-src 'self' 'unsafe-inline'; script-src 'self'")
            for k, v in (headers or {}).items():
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(data)

        def _guard(self) -> bool:
            if self.headers.get("Host") not in hosts:
                self._send(403, {"error": "bad host"}); return False
            return True

        def do_GET(self):
            if not self._guard():
                return
            u = urllib.parse.urlsplit(self.path)
            q = urllib.parse.parse_qs(u.query)
            if u.path == "/" and q.get("t", [""])[0]:
                if pysecrets.compare_digest(q["t"][0], tok):
                    return self._send(302, b"", "text/plain", {"Location": "/", "Set-Cookie":
                                      f"vt={tok}; HttpOnly; SameSite=Strict; Path=/; Max-Age=31536000"})
                return self._send(403, b"Wrong link. Run ./vault.sh dashboard for the right one.", "text/plain")
            if not self._cookie_ok():
                return self._send(403, b"Open the link printed by ./vault.sh dashboard.", "text/plain")
            if u.path in ("/", "/index.html"):
                return self._send(200, (STATIC / "index.html").read_bytes(), "text/html; charset=utf-8")
            if u.path.startswith("/static/"):
                f = (STATIC / u.path[8:]).resolve()
                if STATIC.resolve() in f.parents and f.is_file():
                    return self._send(200, f.read_bytes(), mimetypes.guess_type(f.name)[0] or "application/octet-stream")
                return self._send(404, {"error": "not found"})
            if u.path.startswith("/media/"):
                return self._media(urllib.parse.unquote(u.path[7:]))
            api = {
                "/api/overview": lambda: overview(db, cfg, root),
                "/api/sources": lambda: sources(db, cfg, root),
                "/api/clips": lambda: clips(db, root, q.get("status", [None])[0], cfg),
                "/api/queue": lambda: queue(db),
                "/api/accounts": lambda: accounts(db, cfg),
                "/api/analytics": lambda: analytics(db),
                "/api/revenue": lambda: {**revenue.summary(db, cfg), "payments": db.q("SELECT * FROM payments ORDER BY id DESC")},
                "/api/system": lambda: system(db, cfg, root),
                "/api/campaigns": lambda: campaigns_panel(db, cfg),
                "/api/creators": lambda: creators_panel(db, cfg),
                "/api/platforms": lambda: platforms_panel(db, root),
                "/api/items": lambda: items_panel(db, q.get("status", [None])[0]),
            }.get(u.path)
            if not api:
                return self._send(404, {"error": "not found"})
            try:
                return self._send(200, api())
            except Exception as e:
                return self._send(500, {"error": str(e)[:300]})

        def _media(self, rel: str):
            f = (root / rel).resolve()
            if root.resolve() not in f.parents or not f.is_file() or f.suffix.lower() not in (".mp4", ".jpg", ".png"):
                return self._send(404, {"error": "not found"})
            size = f.stat().st_size
            rng = re.match(r"bytes=(\d*)-(\d*)", self.headers.get("Range") or "")
            ctype = mimetypes.guess_type(f.name)[0] or "application/octet-stream"
            if rng:
                a = int(rng.group(1) or 0); b = min(size - 1, int(rng.group(2) or size - 1), a + (8 << 20))
                with open(f, "rb") as fh:
                    fh.seek(a); data = fh.read(b - a + 1)
                self.send_response(206)
                self.send_header("Content-Range", f"bytes {a}-{b}/{size}")
            else:
                data = f.read_bytes()
                self.send_response(200)
            self.send_header("Content-Type", ctype); self.send_header("Accept-Ranges", "bytes")
            self.send_header("Content-Length", str(len(data))); self.end_headers()
            self.wfile.write(data)

        def do_POST(self):
            if not self._guard():
                return
            if not self._cookie_ok() or self.headers.get("Origin") not in origins:
                return self._send(403, {"error": "forbidden"})
            n = int(self.headers.get("Content-Length") or 0)
            if n > 1 << 20:
                return self._send(413, {"error": "too large"})
            try:
                body = json.loads(self.rfile.read(n) or b"{}")
            except ValueError:
                return self._send(400, {"error": "bad json"})
            try:
                return self._send(200, post(self.path, body))
            except ValueError as e:
                return self._send(400, {"error": str(e)})
            except Exception as e:
                return self._send(500, {"error": str(e)[:300]})

    def post(path: str, b: dict) -> dict:
        m = re.match(r"^/api/clip/([0-9a-f]{16})$", path)
        if m:
            cid = m.group(1)
            c = db.clip(cid)
            if not c:
                raise ValueError("no such clip")
            act = b.get("action")
            edits = {k: str(b[k])[:5000] for k in ("yt_title", "yt_description", "ig_caption") if k in b}
            if edits:
                from . import metadata
                issues = metadata.validate({**c, **edits}, publisher.cfg_for(cfg, publisher.campaign_of(c)))
                if issues:
                    raise ValueError("Not saved: " + "; ".join(issues))
                db.update_clip(cid, **edits)
                db.event("edit", f"Edited metadata of {c.get('headline') or cid}", clip=cid)
            if act == "approve":
                db.update_clip(cid, status="approved", approved_at=dbm.now())
                db.event("approve", f"Approved {c.get('headline') or cid}", clip=cid)
            elif act == "reject":
                db.x("UPDATE posts SET state='cancelled' WHERE clip_id=? AND state IN ('scheduled','held')", cid)
                db.update_clip(cid, status="rejected")
                db.event("reject", f"Rejected {c.get('headline') or cid}", clip=cid)
            elif act == "restore":
                db.update_clip(cid, status="pending_review")
            return {"ok": True}
        m = re.match(r"^/api/post/(\d+)$", path)
        if m:
            pid = int(m.group(1))
            p = db.post(pid)
            if not p:
                raise ValueError("no such post")
            if b.get("action") == "retry" and p["state"] in ("failed", "held"):
                db.set_post(pid, state="scheduled" if not p.get("remote_id") else "processing", attempts=0, error=None,
                            scheduled_at=dbm.now())
            elif b.get("action") == "cancel" and p["state"] in ("scheduled", "held", "failed"):
                db.set_post(pid, state="cancelled")
                if not db.q("SELECT id FROM posts WHERE clip_id=? AND state NOT IN ('cancelled')", p["clip_id"]):
                    db.update_clip(p["clip_id"], status="approved")
            else:
                raise ValueError("not allowed in this state")
            return {"ok": True}
        m = re.match(r"^/api/submission/(\d+)$", path)
        if m:
            sid = int(m.group(1))
            act = b.get("action")
            kv = {}
            if act in ("submitted", "approved", "rejected", "missed", "pending"):
                kv["state"] = act
                if act == "submitted":
                    kv["submitted_at"] = dbm.now()
            for k in ("ref", "note"):
                if b.get(k) is not None:
                    kv[k] = str(b[k])[:200]
            for k in ("confirmed_usd", "eligible_views"):
                if b.get(k) not in (None, ""):
                    kv[k] = float(b[k]) if k == "confirmed_usd" else int(b[k])
            if not kv:
                raise ValueError("nothing to change")
            db.set_submission(sid, **kv)
            db.event("submission", f"Submission {sid}: {', '.join(f'{k}={v}' for k, v in kv.items())}")
            return {"ok": True}
        m = re.match(r"^/api/item/(.+)$", path)
        if m:
            uid = urllib.parse.unquote(m.group(1))
            r = db.one("SELECT status FROM source_items WHERE uid=?", uid)
            if not r:
                raise ValueError("no such item")
            act = b.get("action")
            if act == "retry" and r["status"] in ("failed", "skipped", "needs_media", "done"):
                db.x("UPDATE source_items SET status='queued', attempts=0, last_error=NULL, updated_at=? WHERE uid=?", dbm.now(), uid)
            elif act == "skip" and r["status"] in ("queued", "failed", "needs_media", "discovered"):
                db.x("UPDATE source_items SET status='skipped', updated_at=? WHERE uid=?", dbm.now(), uid)
            else:
                raise ValueError("not allowed in this state")
            db.event("hub", f"{act} {uid} (dashboard)")
            return {"ok": True}
        if path == "/api/payment":
            amt = float(b["amount_usd"])
            if not 0 < amt < 1e6:
                raise ValueError("amount out of range")
            db.x("INSERT INTO payments(received_at,amount_usd,fees_usd,note) VALUES(?,?,?,?)", b.get("received_at") or dbm.now(),
                 amt, float(b.get("fees_usd") or 0), str(b.get("note") or "")[:200])
            return {"ok": True}
        if path == "/api/control":
            act = b.get("action")
            if act == "pause":
                db.set("paused", True)
            elif act == "resume":
                db.set("paused", False)
            elif act == "stop":
                db.set("emergency_stop", True)
            elif act == "unstop":
                db.set("emergency_stop", False)
            elif act == "mode":
                mode = b.get("mode")
                if mode not in dbm.MODES:
                    raise ValueError("unknown mode")
                if mode == "AUTOMATIC":
                    if not b.get("i_approve"):
                        raise ValueError("Confirm that you approve AUTOMATIC mode")
                    why = sorted({w for k, ws in _blocked(db, cfg, root).items() for w in ws
                                  if "approved AUTOMATIC" not in w})
                    if why:
                        raise ValueError("Not switching: " + "; ".join(why))
                    db.set("automatic_approved_at", dbm.now())
                db.set("mode", mode)
            elif act == "tick":
                return {"ok": True, "result": publisher.tick(root, cfg)}
            elif act == "produce":
                job = _JOBS.get("produce")
                if job and job.poll() is None:
                    raise ValueError("production is already running")
                cmd = [sys.executable, "-m", "clipper.vault", "produce", "--out", str(root)] + (["--config", config_path] if config_path else [])
                logf = open(root / "work" / "produce.log", "ab")
                _JOBS["produce"] = subprocess.Popen(cmd, cwd=str(TOOL_DIR), stdout=logf, stderr=subprocess.STDOUT)
                db.set("last_production", dbm.now())
            elif act == "cleanup":
                return {"ok": True, "result": storage.cleanup(root, db, cfg, dry=bool(b.get("dry")))}
            else:
                raise ValueError("unknown action")
            db.event("control", f"{act}{' ' + b.get('mode') if act == 'mode' else ''} (dashboard)", level="warn" if act == "stop" else "info")
            return {"ok": True}
        raise ValueError("unknown endpoint")

    link = f"http://127.0.0.1:{port}/?t={tok}"
    try:
        srv = http.server.ThreadingHTTPServer(("127.0.0.1", port), H)
    except OSError as e:
        if e.errno not in (errno.EADDRINUSE, 48):
            raise
        # usually the background job (launchd) already serves it: just give the link
        print(f"TJR Vault dashboard (already running in the background): {link}\n(only this computer can open it)")
        return
    print(f"TJR Vault dashboard: {link}\n(only this computer can open it; Ctrl+C to stop)")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
