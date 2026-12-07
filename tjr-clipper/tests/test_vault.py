"""Publishing-system tests against local fake YouTube/Instagram servers (no real accounts, no network).

    .venv/bin/python -m unittest discover -s tests -v
"""
from __future__ import annotations

import http.server
import json
import os
import re
import shutil
import tempfile
import threading
import time
import unittest
import urllib.parse
from datetime import datetime, timedelta, timezone
from pathlib import Path

TMP = Path(tempfile.mkdtemp(prefix="vault_test_"))
os.environ["TJR_VAULT_HOME"] = str(TMP / "home")
os.environ["TJR_VAULT_FILE_SECRETS"] = "1"


class Fake:
    """State of the fake platforms. `fail_next` makes the next matching request fail."""
    def __init__(self):
        self.reset()

    def reset(self):
        self.channel_id = "UC_CLIP"
        self.ig_id = "17840000000000001"
        self.videos = {}          # id -> {"tags", "privacy", "bytes"}
        self.sessions = {}        # sid -> {"meta", "size", "got"}
        self.ig_media = {}        # media id -> caption
        self.ig_containers = {}   # id -> {"caption", "bytes", "status"}
        self.fail_next = {}       # path regex -> (status, after_effect)
        self.calls = []
        self.lock_private = False


FAKE = Fake()


class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _json(self, code, obj, headers=None):
        data = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _body(self):
        n = int(self.headers.get("Content-Length") or 0)
        return self.rfile.read(n) if n else b""

    def _maybe_fail(self, path) -> bool:
        for rx, (code, effect) in list(FAKE.fail_next.items()):
            if re.search(rx, path):
                del FAKE.fail_next[rx]
                if effect == "after":  # the server did the work, but the client sees an error
                    return code
                self._json(code, {"error": "injected"})
                return True
        return False

    def route(self, method):
        u = urllib.parse.urlsplit(self.path)
        q = dict(urllib.parse.parse_qsl(u.query))
        p = u.path
        FAKE.calls.append((method, p))
        body = self._body() if method in ("POST", "PUT") else b""
        f = self._maybe_fail(p)
        if f is True:
            return
        after_code = f if isinstance(f, int) else None
        # ---------------- Google
        if p == "/token":
            return self._json(200, {"access_token": "at", "expires_in": 3600})
        if p == "/yt/channels":
            return self._json(200, {"items": [{"id": FAKE.channel_id, "snippet": {"title": "TJR Vault", "customUrl": "@tjrvault",
                                    "thumbnails": {"default": {"url": "x"}}}, "contentDetails": {"relatedPlaylists": {"uploads": "UU1"}}}]})
        if p == "/upload" and method == "POST":
            sid = f"s{len(FAKE.sessions) + 1}"
            FAKE.sessions[sid] = {"meta": json.loads(body), "size": int(self.headers["X-Upload-Content-Length"]), "got": b""}
            return self._json(200, {}, {"Location": f"http://127.0.0.1:{PORT}/session/{sid}"})
        m = re.match(r"^/session/(\w+)$", p)
        if m and method == "PUT":
            s = FAKE.sessions.get(m.group(1))
            if not s:
                return self._json(404, {"error": "expired"})
            rng = self.headers.get("Content-Range", "")
            if rng.startswith("bytes */"):
                if s.get("vid"):
                    return self._json(200, {"id": s["vid"]})
                return self._json(308, {}, {"Range": f"bytes=0-{len(s['got']) - 1}"} if s["got"] else {})
            s["got"] += body
            if len(s["got"]) >= s["size"]:
                vid = f"v{len(FAKE.videos) + 1}"
                s["vid"] = vid
                meta = s["meta"]
                FAKE.videos[vid] = {"tags": meta["snippet"].get("tags", []), "bytes": len(s["got"]),
                                    "privacy": "private" if FAKE.lock_private else meta["status"]["privacyStatus"]}
                if after_code:
                    return self._json(after_code, {"error": "injected after upload"})
                return self._json(200, {"id": vid})
            return self._json(308, {}, {"Range": f"bytes=0-{len(s['got']) - 1}"})
        if p == "/yt/videos":
            items = [{"id": v, "status": {"privacyStatus": FAKE.videos[v]["privacy"], "uploadStatus": "processed"},
                      "processingDetails": {"processingStatus": "succeeded"}, "snippet": {"tags": FAKE.videos[v]["tags"]}}
                     for v in q.get("id", "").split(",") if v in FAKE.videos]
            return self._json(200, {"items": items})
        if p == "/yt/playlistItems":
            return self._json(200, {"items": [{"contentDetails": {"videoId": v}} for v in FAKE.videos]})
        # ---------------- Instagram
        if p.endswith("/me"):
            return self._json(200, {"user_id": FAKE.ig_id, "username": "tjrvault", "account_type": "MEDIA_CREATOR"})
        if p.endswith("/content_publishing_limit"):
            return self._json(200, {"data": [{"quota_usage": 1, "config": {"quota_total": 100}}]})
        m = re.match(r"^/ig/v21.0/(\d+)/media$", p)
        if m and method == "POST":
            form = dict(urllib.parse.parse_qsl(body.decode()))
            cid = f"c{len(FAKE.ig_containers) + 1}"
            FAKE.ig_containers[cid] = {"caption": form["caption"], "bytes": 0, "status": "IN_PROGRESS"}
            return self._json(200, {"id": cid, "uri": f"http://127.0.0.1:{PORT}/rupload/v21.0/{cid}"})
        if m and method == "GET":
            return self._json(200, {"data": [{"id": k, "caption": v} for k, v in FAKE.ig_media.items()]})
        m = re.match(r"^/rupload/v21.0/(\w+)$", p)
        if m:
            c = FAKE.ig_containers[m.group(1)]
            c["bytes"] = len(body)
            c["status"] = "FINISHED"
            return self._json(200, {"success": True})
        m = re.match(r"^/ig/v21.0/(\d+)/media_publish$", p)
        if m:
            cid = dict(urllib.parse.parse_qsl(body.decode()))["creation_id"]
            c = FAKE.ig_containers[cid]
            if c.get("published"):
                return self._json(400, {"error": "already published"})
            mid = f"m{len(FAKE.ig_media) + 1}"
            FAKE.ig_media[mid] = c["caption"]
            c["published"] = mid
            c["status"] = "PUBLISHED"
            if after_code:
                return self._json(after_code, {"error": "injected after publish"})
            return self._json(200, {"id": mid})
        m = re.match(r"^/ig/v21.0/(\w+)$", p)
        if m:
            k = m.group(1)
            if k in FAKE.ig_containers:
                return self._json(200, {"status_code": FAKE.ig_containers[k]["status"]})
            if k in FAKE.ig_media:
                return self._json(200, {"id": k, "permalink": f"https://www.instagram.com/reel/{k}/"})
        return self._json(404, {"error": f"no route {method} {p}"})

    def do_GET(self):
        self.route("GET")

    def do_POST(self):
        self.route("POST")

    def do_PUT(self):
        self.route("PUT")


SRV = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
PORT = SRV.server_port
threading.Thread(target=SRV.serve_forever, daemon=True).start()
B = f"http://127.0.0.1:{PORT}"
os.environ.update(TJR_YT_TOKEN=f"{B}/token", TJR_YT_API=f"{B}/yt", TJR_YT_UPLOAD=f"{B}/upload",
                  TJR_IG_GRAPH=f"{B}/ig", TJR_IG_RUPLOAD=f"{B}/rupload")

from clipper.util import load_config  # noqa: E402  (env must be set first)
from clipper.vault import db as dbm, instagram, publisher, schedule, secrets, youtube  # noqa: E402


def make_root() -> Path:
    root = Path(tempfile.mkdtemp(dir=TMP))
    for d in ("reports", "work", "daily"):
        (root / d).mkdir()
    return root


def add_clip(db, root, cfg, name="a", score=80.0) -> str:
    f = root / "daily" / f"{name}.mp4"
    f.write_bytes(os.urandom(300_000))
    clip = {"source_start": 10, "source_end": 40, "duration": 30, "category": "funny", "score": score,
            "qc": {"status": "READY FOR HUMAN REVIEW", "flags": []}, "text": f"No way. I just lost $5,000 on {name}. Unreal.",
            "headline": f"TJR lost $5,000 live ({name})", "hooks": [{"text": f"TJR lost $5,000 live ({name})", "source": "money", "score": 80}]}
    cid, _ = publisher.ingest_clip(db, cfg, f, clip, {"vod_id": "v", "title": "TRADING WITH TJR", "date": "2026-11-17"})
    return cid


def live_ready(db):
    db.set("mode", "MANUAL_APPROVAL")
    db.set("bound_youtube", {"id": "UC_CLIP", "name": "TJR Vault"})
    db.set("bound_instagram", {"id": "17840000000000001", "name": "tjrvault"})
    db.set("tested_youtube", {"at": "t"}); db.set("tested_instagram", {"at": "t"})
    db.set("content_rewards", {"campaign_id": "x"})
    db.set("campaign", {"checked": time.time(), "fetched": True, "restricted": False,
                        "terms": {"platforms": ["Instagram", "TikTok", "YouTube"], "submit_within_minutes": 30, "closed": False,
                                  "rate_per_1k_usd": 0.65, "min_views": 5000, "max_payout_usd": 500}})
    secrets.put(youtube.KEY, {"client_id": "c", "client_secret": "s", "refresh_token": "r", "access_token": "at",
                              "expires_at": time.time() + 3000})
    secrets.put(instagram.KEY, {"access_token": "it", "expires_at": time.time() + 50 * 86400})


def run_due(db, cfg, root, rounds=4):
    for _ in range(rounds):
        for p in db.due("2999-01-01T00:00:00Z"):
            publisher.step(db, cfg, root, p)


class VaultTests(unittest.TestCase):
    def setUp(self):
        FAKE.reset()
        self.cfg = load_config(None)
        self.root = make_root()
        self.db = dbm.open_db(self.root)
        import clipper.vault.notify as n
        n.send = lambda db, title, msg, **kw: db.event("notify", f"{title}: {msg}")
        publisher.notify.send = n.send

    def schedule_now(self, cid):
        self.db.update_clip(cid, status="scheduled")
        for pf in ("youtube", "instagram"):
            self.db.schedule(cid, pf, dbm.now(), None)

    # -------------------------------------------------------------- modes
    def test_dry_run_publishes_nothing(self):
        cid = add_clip(self.db, self.root, self.cfg)
        self.db.update_clip(cid, status="approved")
        self.assertEqual(self.db.mode(), "DRY_RUN")
        publisher.plan(self.db, self.cfg, datetime.now(timezone.utc))
        posts = self.db.q("SELECT * FROM posts")
        self.assertEqual(len(posts), 2)
        for p in posts:
            publisher.step(self.db, self.cfg, self.root, p)
        self.assertEqual({p["state"] for p in self.db.q("SELECT state FROM posts")}, {"simulated"})
        self.assertEqual(FAKE.calls, [], "dry run must not touch the network")
        self.assertEqual({s["state"] for s in self.db.q("SELECT state FROM submissions")}, {"simulated"})

    def test_metadata_has_required_parts(self):
        cid = add_clip(self.db, self.root, self.cfg)
        c = self.db.clip(cid)
        from clipper.vault import metadata
        self.assertEqual(metadata.validate(c, self.cfg), [])
        self.assertIn("#TJR", c["yt_title"]); self.assertIn("#ad", c["ig_caption"]); self.assertIn("@tjr", c["ig_caption"])

    def test_unique_titles(self):
        a = add_clip(self.db, self.root, self.cfg, "same")
        f = self.root / "daily" / "b.mp4"; f.write_bytes(os.urandom(1000))
        clip = {"duration": 30, "score": 80, "qc": {"status": "READY", "flags": []}, "text": "I just lost $5,000. Unreal.",
                "headline": "TJR lost $5,000 live (same)", "hooks": [{"text": "TJR lost $5,000 live (same)", "source": "money"},
                                                                     {"text": "He just lost $5,000 live", "source": "money"}]}
        b, _ = publisher.ingest_clip(self.db, self.cfg, f, clip, {"title": "T"})
        self.assertNotEqual(self.db.clip(a)["yt_title"], self.db.clip(b)["yt_title"])

    def test_same_file_is_never_queued_twice(self):
        f = self.root / "daily" / "dup.mp4"; f.write_bytes(os.urandom(5000))
        clip = {"duration": 30, "score": 80, "qc": {"status": "READY", "flags": []}, "text": "x"}
        _, c1 = publisher.ingest_clip(self.db, self.cfg, f, clip, {})
        _, c2 = publisher.ingest_clip(self.db, self.cfg, f, clip, {})
        self.assertTrue(c1); self.assertFalse(c2)

    # -------------------------------------------------------------- live path (fake platforms)
    def test_publish_both_platforms_and_open_submissions(self):
        live_ready(self.db)
        cid = add_clip(self.db, self.root, self.cfg)
        self.schedule_now(cid)
        run_due(self.db, self.cfg, self.root)
        posts = {p["platform"]: p for p in self.db.q("SELECT * FROM posts")}
        self.assertEqual(posts["youtube"]["state"], "published")
        self.assertEqual(posts["instagram"]["state"], "published")
        self.assertTrue(posts["instagram"]["url"].startswith("https://www.instagram.com/reel/"))
        self.assertEqual(len(FAKE.videos), 1); self.assertEqual(len(FAKE.ig_media), 1)
        subs = self.db.q("SELECT * FROM submissions")
        self.assertEqual(len(subs), 2)
        self.assertTrue(all(s["state"] == "pending" for s in subs))
        dl = dbm.parse(subs[0]["deadline_at"]) - dbm.parse(posts[self.db.post(subs[0]["post_id"])["platform"]]["published_at"])
        self.assertEqual(dl, timedelta(minutes=30))
        # paid promotion flag + tags + language sent to YouTube
        meta = list(FAKE.sessions.values())[0]["meta"]
        self.assertTrue(meta["paidProductPlacementDetails"]["hasPaidProductPlacement"])
        self.assertEqual(meta["snippet"]["defaultLanguage"], "en")
        self.assertFalse(meta["status"]["selfDeclaredMadeForKids"])

    def test_account_mismatch_stops_everything(self):
        live_ready(self.db)
        FAKE.channel_id = "UC_PERSONAL"   # the token now belongs to a different channel
        cid = add_clip(self.db, self.root, self.cfg)
        self.schedule_now(cid)
        run_due(self.db, self.cfg, self.root, rounds=1)
        self.assertEqual(len(FAKE.videos), 0, "nothing may upload to the wrong channel")
        self.assertTrue(self.db.get("paused"))
        self.assertIn("mismatch", self.db.post_for(cid, "youtube")["error"])
        # paused: the Instagram post must not go out either
        self.assertEqual(len(FAKE.ig_media), 0)

    def test_instagram_mismatch(self):
        live_ready(self.db)
        FAKE.ig_id = "17849999999999999"
        cid = add_clip(self.db, self.root, self.cfg)
        self.db.update_clip(cid, status="scheduled")
        self.db.schedule(cid, "instagram", dbm.now(), None)
        run_due(self.db, self.cfg, self.root, rounds=1)
        self.assertEqual(FAKE.ig_containers, {})
        self.assertTrue(self.db.get("paused"))

    def test_youtube_error_after_upload_does_not_duplicate(self):
        live_ready(self.db)
        cid = add_clip(self.db, self.root, self.cfg)
        self.db.update_clip(cid, status="scheduled")
        self.db.schedule(cid, "youtube", dbm.now(), None)
        FAKE.fail_next[r"^/session/"] = (503, "after")  # upload completes server-side, client sees 503
        run_due(self.db, self.cfg, self.root, rounds=3)
        self.assertEqual(len(FAKE.videos), 1, "retry must find the finished upload, not upload again")
        self.assertEqual(self.db.post_for(cid, "youtube")["state"], "published")

    def test_youtube_crash_mid_upload_resumes(self):
        live_ready(self.db)
        cid = add_clip(self.db, self.root, self.cfg)
        self.db.update_clip(cid, status="scheduled")
        self.db.schedule(cid, "youtube", dbm.now(), None)
        FAKE.fail_next[r"^/session/"] = (500, "before")  # first byte transfer dies
        run_due(self.db, self.cfg, self.root, rounds=1)
        p = self.db.post_for(cid, "youtube")
        self.assertEqual(p["state"], "uploading"); self.assertTrue(p["session"])
        run_due(self.db, self.cfg, self.root, rounds=2)
        self.assertEqual(len(FAKE.sessions), 1, "the saved session is resumed, no second session")
        self.assertEqual(len(FAKE.videos), 1)
        self.assertEqual(self.db.post_for(cid, "youtube")["state"], "published")

    def test_instagram_publish_error_does_not_duplicate(self):
        live_ready(self.db)
        cid = add_clip(self.db, self.root, self.cfg)
        self.db.update_clip(cid, status="scheduled")
        self.db.schedule(cid, "instagram", dbm.now(), None)
        FAKE.fail_next[r"/media_publish$"] = (500, "after")
        run_due(self.db, self.cfg, self.root, rounds=3)
        self.assertEqual(len(FAKE.ig_media), 1)
        self.assertEqual(self.db.post_for(cid, "instagram")["state"], "published")

    def test_private_lock_is_detected_and_not_submitted(self):
        live_ready(self.db)
        FAKE.lock_private = True
        cid = add_clip(self.db, self.root, self.cfg)
        self.db.update_clip(cid, status="scheduled")
        self.db.schedule(cid, "youtube", dbm.now(), None)
        run_due(self.db, self.cfg, self.root, rounds=2)
        p = self.db.post_for(cid, "youtube")
        self.assertEqual(p["state"], "failed"); self.assertIn("PRIVATE", p["error"])
        self.assertEqual(self.db.q("SELECT * FROM submissions"), [])

    def test_gates_block_unapproved_setup(self):
        self.db.set("mode", "MANUAL_APPROVAL")
        cid = add_clip(self.db, self.root, self.cfg)
        self.schedule_now(cid)
        run_due(self.db, self.cfg, self.root, rounds=1)
        p = self.db.post_for(cid, "youtube")
        self.assertEqual(p["state"], "held")
        self.assertIn("no youtube account", p["error"])
        self.assertEqual(FAKE.calls, [])

    def test_emergency_stop(self):
        live_ready(self.db)
        self.db.set("emergency_stop", True)
        cid = add_clip(self.db, self.root, self.cfg)
        self.schedule_now(cid)
        out = publisher.tick(self.root, self.cfg, offline=True)
        self.assertTrue(out.get("stopped"))
        self.assertEqual(FAKE.calls, [])

    def test_mac_waking_outside_your_window_does_not_post(self):
        live_ready(self.db)
        ist_now = datetime.now(timezone.utc) + timedelta(hours=5, minutes=30)
        a, mid, b = ((ist_now + timedelta(hours=h)).strftime("%H:%M") for h in (2, 2.5, 3))
        cfg = {**self.cfg, "vault": {**self.cfg["vault"], "assisted_windows": [[a, b]],  # you're away right now
                                     "slots": [mid], "slot_mode": "ist"}}
        cid = add_clip(self.db, self.root, cfg)
        self.db.update_clip(cid, status="scheduled")
        an_hour_ago = (datetime.now(timezone.utc) - timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M:%SZ")
        for pf in ("youtube", "instagram"):
            self.db.schedule(cid, pf, an_hour_ago, None)
        publisher.tick(self.root, cfg, offline=True)
        self.assertEqual(FAKE.calls, [], "nothing may post while you can't submit it")
        self.assertEqual(self.db.q("SELECT * FROM posts"), [])
        self.assertEqual(self.db.clip(cid)["status"], "approved")
        # next tick gives it a new slot inside your window, both platforms again
        publisher.tick(self.root, cfg, offline=True)
        posts = self.db.q("SELECT * FROM posts")
        self.assertEqual(len(posts), 2)
        self.assertTrue(all(schedule.assisted_ok(dbm.parse(p["scheduled_at"]), [[a, b]]) for p in posts))

    def test_missed_instagram_half_is_replanned_alone(self):
        live_ready(self.db)
        cid = add_clip(self.db, self.root, self.cfg)
        self.db.update_clip(cid, status="scheduled")
        old = (datetime.now(timezone.utc) - timedelta(hours=4)).strftime("%Y-%m-%dT%H:%M:%SZ")
        yt = self.db.schedule(cid, "youtube", old, None)
        self.db.set_post(yt, state="published", url="https://youtu.be/x")
        self.db.schedule(cid, "instagram", old, None)  # Mac slept before the Instagram half
        publisher.tick(self.root, self.cfg, offline=True)
        publisher.tick(self.root, self.cfg, offline=True)
        posts = {p["platform"]: p for p in self.db.q("SELECT * FROM posts")}
        self.assertEqual(posts["youtube"]["state"], "published")
        self.assertEqual(posts["instagram"]["state"], "scheduled")
        self.assertGreater(dbm.parse(posts["instagram"]["scheduled_at"]), datetime.now(timezone.utc))

    def test_changed_file_is_refused(self):
        live_ready(self.db)
        cid = add_clip(self.db, self.root, self.cfg)
        Path(self.db.clip(cid)["file"]).write_bytes(b"tampered")
        self.db.update_clip(cid, status="scheduled")
        self.db.schedule(cid, "youtube", dbm.now(), None)
        run_due(self.db, self.cfg, self.root, rounds=1)
        self.assertEqual(self.db.post_for(cid, "youtube")["state"], "failed")
        self.assertEqual(FAKE.videos, {})

    def test_automatic_needs_explicit_approval_and_permission(self):
        live_ready(self.db)
        self.db.set("mode", "AUTOMATIC")
        why = publisher.gates(self.db, self.cfg, self.root, "youtube", offline=True)
        self.assertTrue(any("AUTOMATIC" in w for w in why))
        self.assertTrue(any("organizer" in w for w in why))

    def test_scheduler_ist_slots_and_daily_cap(self):
        for k in range(5):
            cid = add_clip(self.db, self.root, self.cfg, f"c{k}")
            self.db.update_clip(cid, status="approved")
        at = datetime(2026, 12, 7, 6, 0, tzinfo=timezone.utc)  # 11:30 IST
        cfg = {**self.cfg, "vault": {**self.cfg["vault"], "slot_mode": "ist"}}
        publisher.plan(self.db, cfg, at)
        yt = self.db.q("SELECT scheduled_at FROM posts WHERE platform='youtube' ORDER BY scheduled_at")
        from clipper.vault import schedule
        days = [schedule.ist_day(r["scheduled_at"]) for r in yt]
        self.assertLessEqual(max(days.count(d) for d in set(days)), 3)
        hours = {schedule.ist(r["scheduled_at"])[-12:] for r in yt}
        self.assertTrue(hours <= {"06:30 PM IST", "09:00 PM IST", "11:30 PM IST"}, hours)  # assisted windows only
        ig = self.db.q("SELECT scheduled_at FROM posts WHERE platform='instagram'")
        self.assertEqual(len(ig), len(yt))

    def test_deadline_marks_missed(self):
        live_ready(self.db)
        cid = add_clip(self.db, self.root, self.cfg)
        self.schedule_now(cid)
        run_due(self.db, self.cfg, self.root)
        self.db.x("UPDATE submissions SET deadline_at='2000-01-01T00:00:00Z'")
        publisher.deadlines(self.db, self.cfg)
        self.assertEqual({s["state"] for s in self.db.q("SELECT state FROM submissions")}, {"missed"})

    def test_learning_shifts_mix_slowly(self):
        from clipper import categories
        perf = {"funny": {"n": 10, "mean_log_views": 4.0}, "education": {"n": 10, "mean_log_views": 2.0},
                "psychology": {"n": 10, "mean_log_views": 3.0}}
        mix = categories.mix(perf)
        self.assertGreater(mix["funny"], 0.30); self.assertLess(mix["education"], 0.10)
        self.assertGreaterEqual(min(mix.values()), 0.05)
        self.assertAlmostEqual(sum(mix.values()), 1.0, places=2)
        small = categories.mix({"funny": {"n": 1, "mean_log_views": 4.0}, "education": {"n": 1, "mean_log_views": 2.0}})
        self.assertLess(abs(small["funny"] - 0.30), abs(mix["funny"] - 0.30), "one post must not move the mix much")


class HookTests(unittest.TestCase):
    def test_money_headlines_never_invent(self):
        from clipper import categories, hooks
        self.assertEqual(hooks._money_options("Bitcoin went up $60,000 this year."), [])
        opts = [o["text"] for o in hooks._money_options("So I just lost $70,000. Unreal.")]
        self.assertIn("TJR lost $70,000 live", opts)
        up = [o["text"] for o in hooks._money_options("We're up 20 grand right now.")]
        self.assertEqual(up, ["TJR was up $20,000 live"])  # unrealised stays "up", never "made"
        sim = [o["text"] for o in hooks._money_options("On the demo account I just made $5,000.")]
        self.assertTrue(all("sim account" in t for t in sim))
        self.assertEqual(categories.money_facts("I made 500 bucks"), [])

    def test_subtitle_money_colours(self):
        from clipper import subtitles
        w = [{"w": x, "s": 0, "e": 0} for x in "we are down $4,000 then made $9,000.".split()]
        kinds = [subtitles.money_kind(w, k) for k in range(len(w))]
        self.assertEqual(kinds[3], "loss"); self.assertEqual(kinds[6], "gain")


def tearDownModule():
    SRV.shutdown()
    shutil.rmtree(TMP, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
