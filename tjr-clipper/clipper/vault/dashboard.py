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
from . import db as dbm, publisher, revenue, schedule, storage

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
            "blocked": {pf: publisher.gates(db, cfg, root, pf, offline=True) for pf in publisher.PLATFORMS}}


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


def clips(db, root, status: str | None) -> list[dict]:
    out = []
    for c in db.clips(status):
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
                    "posts": db.q("SELECT id, platform, state, url, scheduled_at FROM posts WHERE clip_id=?", c["id"])})
    return out


def queue(db) -> list[dict]:
    rows = db.q("""SELECT p.*, c.headline, s.id sub_id, s.state sub_state, s.deadline_at, s.submitted_at, s.ref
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
                "/api/clips": lambda: clips(db, root, q.get("status", [None])[0]),
                "/api/queue": lambda: queue(db),
                "/api/accounts": lambda: accounts(db, cfg),
                "/api/analytics": lambda: analytics(db),
                "/api/revenue": lambda: {**revenue.summary(db, cfg), "payments": db.q("SELECT * FROM payments ORDER BY id DESC")},
                "/api/system": lambda: system(db, cfg, root),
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
                issues = metadata.validate({**c, **edits}, cfg)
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
                    why = sorted({w for pf in publisher.PLATFORMS for w in publisher.gates(db, cfg, root, pf, offline=True)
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
