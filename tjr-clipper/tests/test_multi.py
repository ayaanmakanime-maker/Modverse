"""Multi-campaign / multi-account tests: campaign registry + eligibility, per-account routing and
tokens, per-campaign wording, DST-aware audience slots, duplicate detection. Local fakes only."""
from __future__ import annotations

import copy
import json
import os
import shutil
import tempfile
import time
import unittest
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import test_vault as tv  # noqa: E402  (sets TJR_VAULT_HOME, starts the fake YouTube/Instagram server)

from clipper import campaigns
from clipper.util import TOOL_DIR, load_config
from clipper.vault import acct, db as dbm, metadata, publisher, schedule, secrets, youtube

REAL = TOOL_DIR / "campaigns"


def gamer_campaign(**over) -> dict:
    c = json.loads((REAL / "_example.json").read_text())
    c.pop("_comment", None)
    c.update({"id": "gamer", "name": "Gamer clips", "enabled": True,
              "creator": {"name": "Gamer", "credit": "@gamer"},
              "permission": {"confirmed": True, "evidence": "Campaign page: 'clip any stream from twitch.tv/gamer'"},
              "creator_eligibility": {"countries": ["worldwide"], "confirmed": True, "evidence": "no country limit"},
              "sources": [{"platform": "twitch", "channel": "gamer", "enabled": True}],
              "caption": {"required_hashtags": ["#GamerClips", "#gamer"], "credit": "@gamer",
                          "disclosure": "Paid clip for the Gamer campaign. #ad", "hashtags": ["#gaming", "#twitch"]},
              "payout": {"rate_per_1k_usd": 1.0, "min_payout_usd": 1, "max_payout_usd": 100, "min_views": 1000},
              "budget": {"total_usd": 1000, "remaining_usd": 800}, "expires": "2099-01-01",
              "watermark": None, "duration": {"min": 15, "max": 60}, "rules_url": None})
    c["approved_sources"] = {**c.get("approved_sources", {}), "twitch_logins": ["gamer"]}
    c.update(over)
    return c


class Env:
    """A private campaigns/ + accounts.json for one test."""
    def __init__(self, extra: list[dict] | None = None, accounts: list[dict] | None = None):
        self.dir = Path(tempfile.mkdtemp(dir=tv.TMP))
        shutil.copy(REAL / "tjr.json", self.dir / "tjr.json")
        for c in extra or []:
            (self.dir / f"{c['id']}.json").write_text(json.dumps(c))
        (self.dir / "accounts.json").write_text(json.dumps({"accounts": accounts or []}))
        self._old = (campaigns.DIR, acct.FILE)

    def __enter__(self):
        campaigns.DIR, acct.FILE = self.dir, self.dir / "accounts.json"
        return self

    def __exit__(self, *a):
        campaigns.DIR, acct.FILE = self._old


class CampaignRegistry(unittest.TestCase):
    def test_tjr_campaign_is_valid_and_eligible(self):
        allc = campaigns.load_all(REAL)
        self.assertIn("tjr", allc)
        self.assertNotIn("_example", allc)
        e = campaigns.eligibility(allc["tjr"], date(2026, 12, 7))
        self.assertTrue(e["process"], e)
        self.assertEqual(allc["tjr"]["caption"]["required_hashtags"], ["#TJR"])

    def test_cannot_confirm_means_blocked(self):
        base = gamer_campaign()
        cases = {
            "permission": {"permission": {"confirmed": False, "evidence": ""}},
            "evidence": {"permission": {"confirmed": True, "evidence": "  "}},
            "country": {"creator_eligibility": {"countries": ["US", "CA"], "confirmed": True}},
            "unconfirmed country": {"creator_eligibility": {"countries": ["worldwide"], "confirmed": False}},
            "expired": {"expires": "2026-01-01"},
            "budget": {"budget": {"total_usd": 1000, "remaining_usd": 0}},
            "disabled": {"enabled": False},
        }
        for name, over in cases.items():
            e = campaigns.eligibility({**base, **over}, date(2026, 12, 7))
            self.assertFalse(e["process"], name)
            self.assertFalse(e["publish"], name)
            self.assertTrue(e["reasons"], name)
        e = campaigns.eligibility(base, date(2026, 12, 7), rules_snapshot={"terms": {"closed": True}, "fetched": True})
        self.assertFalse(e["process"])
        e = campaigns.eligibility(base, date(2026, 12, 7), rules_snapshot={"assisted_restricted": True, "fetched": True})
        self.assertFalse(e["process"])
        self.assertTrue(campaigns.eligibility(base, date(2026, 12, 7))["process"])

    def test_bad_config_is_refused(self):
        d = Path(tempfile.mkdtemp(dir=tv.TMP))
        (d / "x.json").write_text(json.dumps(gamer_campaign()))  # id 'gamer' in file x.json
        with self.assertRaises(campaigns.CampaignError):
            campaigns.load_all(d)
        (d / "x.json").unlink()
        (d / "gamer.json").write_text(json.dumps(gamer_campaign(duration={"min": 70, "max": 30})))
        with self.assertRaises(campaigns.CampaignError):
            campaigns.load_all(d)

    def test_estimates_respect_minimum_and_cap(self):
        c = campaigns.load_all(REAL)["tjr"]
        self.assertEqual(campaigns.estimate_usd(c, 4999), 0.0)
        self.assertEqual(campaigns.estimate_usd(c, 10000), 6.5)
        self.assertEqual(campaigns.estimate_usd(c, 10_000_000), 500)
        self.assertIsNone(campaigns.estimate_usd(c, None))
        self.assertEqual(campaigns.min_payout_progress(c, 1.625)["progress"], 0.5)

    def test_priority_prefers_open_worldwide_low_minimum(self):
        good = gamer_campaign(audience={"worldwide": True})
        narrow = gamer_campaign(id="narrow", creator_eligibility={"countries": ["US"], "confirmed": True},
                                payout={"rate_per_1k_usd": 1.0, "min_views": 20000, "min_payout_usd": 20})
        self.assertGreater(campaigns.priority(good), campaigns.priority(narrow))

    def test_overlay_uses_campaign_caption_rules(self):
        cfg = load_config(None)
        o = campaigns.overlay(cfg, gamer_campaign())
        self.assertEqual(o["caption"]["required_hashtag"], "#GamerClips")
        self.assertEqual(o["caption"]["extra_required_hashtags"], ["#gamer"])
        self.assertEqual(o["highlights"]["max_duration"], 60)
        self.assertEqual(cfg["caption"]["required_hashtag"], "#TJR", "the base config is not modified")


class Routing(unittest.TestCase):
    ACCOUNTS = [
        {"key": "default", "platform": "youtube", "campaigns": ["tjr"], "per_day": [3, 5]},
        {"key": "default", "platform": "instagram", "campaigns": ["tjr"], "per_day": [3, 5]},
        {"key": "gaming", "platform": "youtube", "campaigns": ["gamer"], "per_day": [3, 5]},
    ]

    def setUp(self):
        tv.FAKE.reset()
        self.cfg = load_config(None)
        self.root = tv.make_root()
        self.db = dbm.open_db(self.root)
        import clipper.vault.notify as n
        n.send = lambda db, title, msg, **kw: db.event("notify", f"{title}: {msg}")
        publisher.notify.send = n.send

    def add(self, name, campaign="tjr", start=10.0, url=None):
        f = self.root / "daily" / f"{name}.mp4"
        f.write_bytes(os.urandom(200_000))
        clip = {"source_start": start, "source_end": start + 30, "duration": 30, "category": "funny", "score": 80,
                "qc": {"status": "READY FOR HUMAN REVIEW", "flags": []}, "campaign": campaign,
                "text": "That was the cleanest entry of the week. I can't believe it worked.",
                "headline": f"The cleanest entry of the week ({name})",
                "hooks": [{"text": f"The cleanest entry of the week ({name})", "source": "story"}],
                "source_url": url or f"https://example.test/{name}"}
        cid, _ = publisher.ingest_clip(self.db, self.cfg, f, clip, {"title": "Stream", "date": "2026-12-01"})
        return cid

    def test_registry_defaults_and_secret_names(self):
        with Env(accounts=[]):
            reg = acct.registry()
            self.assertEqual({(a["platform"], a["key"]) for a in reg}, {("youtube", "default"), ("instagram", "default")})
        self.assertEqual(acct.secret("youtube", "default"), youtube.KEY, "the existing connection keeps its name")
        self.assertEqual(acct.bound("instagram", "default"), "bound_instagram")
        self.assertEqual(acct.secret("youtube", "gaming"), "youtube_oauth:gaming")
        with acct.use("gaming"):
            self.assertEqual(acct.secret("youtube"), "youtube_oauth:gaming")
        self.assertEqual(acct.secret("youtube"), "youtube_oauth")

    def test_clips_go_only_to_accounts_of_their_campaign(self):
        with Env([gamer_campaign()], self.ACCOUNTS):
            t = self.add("t1")
            g = self.add("g1", "gamer")
            for cid in (t, g):
                self.db.update_clip(cid, status="approved")
            publisher.plan(self.db, self.cfg, datetime(2026, 12, 7, 6, 0, tzinfo=timezone.utc))
            posts = {(p["clip_id"], p["platform"]): p["account_key"] for p in self.db.q("SELECT * FROM posts")}
            self.assertEqual(posts, {(t, "youtube"): "default", (t, "instagram"): "default", (g, "youtube"): "gaming"})
            gm = self.db.clip(g)
            self.assertIn("#GamerClips", gm["yt_title"]); self.assertIn("#gamer", gm["ig_caption"])
            self.assertNotIn("#TJR", gm["ig_caption"] + gm["yt_title"] + gm["yt_description"])
            self.assertIn("#ad", gm["ig_caption"]); self.assertIn("@gamer", gm["ig_caption"])
            self.assertEqual(metadata.validate(gm, publisher.cfg_for(self.cfg, "gamer")), [])
            self.assertTrue(metadata.validate(gm, self.cfg), "a Gamer clip fails TJR's hashtag rule")
            tm = self.db.clip(t)
            self.assertIn("#TJR", tm["yt_title"]); self.assertIn("@tjr", tm["ig_caption"])

    def test_per_account_daily_cap_and_audience_slots(self):
        with Env([gamer_campaign()], self.ACCOUNTS):
            for k in range(8):
                self.db.update_clip(self.add(f"t{k}", start=100.0 * k), status="approved")
            publisher.plan(self.db, self.cfg, datetime(2026, 12, 7, 6, 0, tzinfo=timezone.utc))
            yt = self.db.q("SELECT scheduled_at FROM posts WHERE platform='youtube' AND account_key='default'")
            days = [schedule.ist_day(r["scheduled_at"]) for r in yt]
            self.assertEqual(max(days.count(d) for d in set(days)), 3, "clips_per_day 3, inside the account's [3, 5]")
            windows = self.cfg["vault"]["assisted_windows"]
            self.assertTrue(all(schedule.assisted_ok(dbm.parse(r["scheduled_at"]), windows) for r in yt))
            self.assertEqual(len({r["scheduled_at"] for r in yt}), len(yt), "one post per account per slot")

    def test_no_account_for_campaign_waits(self):
        with Env([gamer_campaign()], self.ACCOUNTS[:2]):
            g = self.add("g2", "gamer")
            self.db.update_clip(g, status="approved")
            self.assertEqual(publisher.plan(self.db, self.cfg, datetime(2026, 12, 7, 6, tzinfo=timezone.utc)), 0)
            self.assertEqual(self.db.q("SELECT * FROM posts"), [])
            self.assertEqual(self.db.clip(g)["status"], "approved")

    def test_blocked_campaign_is_never_scheduled(self):
        with Env([gamer_campaign(permission={"confirmed": False, "evidence": ""})], self.ACCOUNTS):
            g = self.add("g3", "gamer")
            self.db.update_clip(g, status="approved")
            publisher.plan(self.db, self.cfg, datetime(2026, 12, 7, 6, tzinfo=timezone.utc))
            self.assertEqual(self.db.q("SELECT * FROM posts"), [])
            why = publisher.gates(self.db, self.cfg, self.root, "youtube", offline=True, account_key="gaming", cid="gamer")
            self.assertTrue(any("permission" in w for w in why), why)

    def _live_gaming(self):
        self.db.set("mode", "MANUAL_APPROVAL")
        self.db.set("bound_youtube:gaming", {"id": tv.FAKE.channel_id, "name": "Gaming channel"})
        self.db.set("tested_youtube:gaming", {"at": "t"})
        self.db.set("content_rewards:gamer", {"campaign_id": "g"})

    def test_second_account_publishes_with_its_own_token_only(self):
        with Env([gamer_campaign()], self.ACCOUNTS):
            self._live_gaming()
            secrets.delete("youtube_oauth:gaming")
            secrets.put(youtube.KEY, {"client_id": "c", "client_secret": "s", "refresh_token": "r", "access_token": "at",
                                      "expires_at": time.time() + 3000})  # only the DEFAULT account's token exists
            g = self.add("g4", "gamer")
            self.db.update_clip(g, status="scheduled")
            pid = self.db.schedule(g, "youtube", dbm.now(), tv.FAKE.channel_id, "gaming")
            publisher.step(self.db, self.cfg, self.root, self.db.post(pid))
            self.assertEqual(tv.FAKE.videos, {}, "the default account's token must never be used for 'gaming'")
            self.assertEqual(self.db.post(pid)["state"], "held")
            self.assertTrue(self.db.get("paused"))
            # now connect the gaming token: it publishes, to the gaming post only
            self.db.set("paused", False)
            secrets.put("youtube_oauth:gaming", {"client_id": "c", "client_secret": "s", "refresh_token": "r",
                                                 "access_token": "at2", "expires_at": time.time() + 3000})
            for _ in range(4):  # tick() retries held posts each pass
                publisher.step(self.db, self.cfg, self.root, self.db.post(pid))
            self.assertEqual(self.db.post(pid)["state"], "published", self.db.post(pid)["error"])
            self.assertEqual(len(tv.FAKE.videos), 1)
            meta = list(tv.FAKE.sessions.values())[0]["meta"]
            self.assertIn("#GamerClips", meta["snippet"]["title"])
            sub = self.db.one("SELECT * FROM submissions WHERE post_id=?", pid)
            self.assertEqual(sub["state"], "pending")
            secrets.delete("youtube_oauth:gaming")

    def test_expected_id_pins_the_account(self):
        accounts = [dict(a) for a in self.ACCOUNTS]
        accounts[2]["expected_id"] = "UC_SOMEONE_ELSE"
        with Env([gamer_campaign()], accounts):
            self._live_gaming()
            secrets.put("youtube_oauth:gaming", {"client_id": "c", "client_secret": "s", "refresh_token": "r",
                                                 "access_token": "at2", "expires_at": time.time() + 3000})
            with self.assertRaises(publisher.Stop):
                publisher.verify_account(self.db, "youtube", "gaming")
            self.assertTrue(self.db.get("paused"))
            secrets.delete("youtube_oauth:gaming")

    def test_same_moment_is_not_queued_twice(self):
        with Env([], self.ACCOUNTS[:2]):
            a = self.add("d1", start=100, url="https://kick.com/video/x")
            b = self.add("d2", start=110, url="https://kick.com/video/x")  # re-cut of the same moment
            self.assertEqual(a, b)
            c = self.add("d3", start=300, url="https://kick.com/video/x")  # a different moment
            self.assertNotEqual(a, c)
            self.assertEqual(len(self.db.clips()), 2)

    def test_old_database_is_migrated(self):
        import sqlite3
        root = tv.make_root()
        con = sqlite3.connect(root / "vault.db")
        con.executescript("CREATE TABLE clips(id TEXT PRIMARY KEY, file TEXT NOT NULL, sha256 TEXT UNIQUE, created_at TEXT,"
                          " status TEXT NOT NULL);"
                          "CREATE TABLE posts(id INTEGER PRIMARY KEY AUTOINCREMENT, clip_id TEXT NOT NULL, platform TEXT NOT NULL,"
                          " account_id TEXT, scheduled_at TEXT, state TEXT NOT NULL, attempts INTEGER DEFAULT 0, remote_id TEXT,"
                          " url TEXT, session TEXT, error TEXT, published_at TEXT, public INTEGER, updated_at TEXT,"
                          " UNIQUE(clip_id, platform));"
                          "INSERT INTO clips(id,file,status) VALUES('old','x.mp4','approved');")
        con.commit(); con.close()
        db = dbm.open_db(root)
        self.assertEqual(db.clip("old")["campaign_id"], "tjr")
        self.assertIn("account_key", db.one("SELECT * FROM posts WHERE 1=0") or
                      {r["name"]: 1 for r in db.q("PRAGMA table_info(posts)")})


class AudienceSlots(unittest.TestCase):
    SPEC = [{"zone": "America/New_York", "times": ["08:30"]}, {"zone": "Europe/London", "times": ["13:00"]}]

    def at(self, d):
        return [t.strftime("%H:%M") for t in schedule.audience_slots(
            self.SPEC, datetime.fromisoformat(d + "T00:00:00+00:00"), days=0, min_gap_minutes=0)
            if t.date().isoformat() == d]

    def test_follows_us_and_uk_daylight_saving(self):
        self.assertEqual(self.at("2026-03-05"), ["18:30", "19:00"])  # EST, GMT
        self.assertEqual(self.at("2026-03-10"), ["18:00", "18:30"])  # US moved (Mar 8), UK not yet
        self.assertEqual(self.at("2026-04-02"), ["17:30", "18:00"])  # both on summer time
        self.assertEqual(self.at("2026-11-03"), ["18:30", "19:00"])  # both back on standard time

    def test_windows_and_gap(self):
        st = datetime(2026, 12, 7, 0, 0, tzinfo=timezone.utc)
        s = schedule.audience_slots(self.SPEC, st, days=0, windows=[["18:45", "23:00"]])
        self.assertEqual([t.strftime("%H:%M") for t in s if t.date().isoformat() == "2026-12-07"], ["19:00"])
        s = schedule.audience_slots(self.SPEC, st, days=0, min_gap_minutes=45)
        self.assertEqual([t.strftime("%H:%M") for t in s if t.date().isoformat() == "2026-12-07"], ["18:30"])


if __name__ == "__main__":
    unittest.main()
