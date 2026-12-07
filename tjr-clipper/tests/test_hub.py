"""Hub orchestration: discovery states, media linking, dry run, ingest, failures and secret handling.
The clipping subprocess is replaced by a stub here; tests/integration_hub.py runs the real one."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

import test_adapters as ta  # fake YouTube/Twitch/Drive server + a test video
import test_vault as tv     # vault test environment (TJR_VAULT_HOME etc.)

from clipper import campaigns, hub
from clipper.util import load_config, slugify
from clipper.vault import acct, db as dbm

REAL = Path(campaigns.__file__).resolve().parent.parent / "campaigns"


def campaign(cid="lib", **over):
    c = json.loads((REAL / "_example.json").read_text())
    c.pop("_comment", None)
    c.update({"id": cid, "name": "Library test", "enabled": True, "creator": {"name": "Creator", "credit": "@creator"},
              "permission": {"confirmed": True, "evidence": "campaign page: 'clip any upload from @creator'"},
              "creator_eligibility": {"countries": ["worldwide"], "confirmed": True, "evidence": "none stated"},
              "rules_url": None, "expires": "2099-01-01", "budget": {"total_usd": 100, "remaining_usd": 50}})
    c.update(over)
    return c


class Hub(unittest.TestCase):
    def setUp(self):
        ta.S.calls.clear(); ta.S.fail.clear()
        ta.setenv(YOUTUBE_API_KEY="YTKEY")
        self.dir = Path(tempfile.mkdtemp(dir=ta.TMP))
        self.lib = self.dir / "footage"
        self.lib.mkdir()
        shutil.copy(ta.VIDEO, self.lib / "vid1 full stream.mp4")  # the authorised copy of YouTube video vid1
        self.camp = campaign(sources=[
            {"platform": "youtube", "channel": "@creator", "enabled": True, "media": "campaign_library"},
            {"platform": "library", "path": str(self.lib), "enabled": True, "match_only": True}])
        (self.dir / "lib.json").write_text(json.dumps(self.camp))
        (self.dir / "accounts.json").write_text(json.dumps({"accounts": []}))
        self.old = (campaigns.DIR, acct.FILE)
        campaigns.DIR, acct.FILE = self.dir, self.dir / "accounts.json"
        self.root = tv.make_root()
        self.cfg = load_config(None)
        self.db = dbm.open_db(self.root)
        self._run = hub.subprocess.run

    def tearDown(self):
        campaigns.DIR, acct.FILE = self.old
        hub.subprocess.run = self._run

    def states(self):
        return {r["item_id"]: r["status"] for r in self.db.q("SELECT item_id, status FROM source_items")}

    def test_discover_links_videos_to_authorised_footage(self):
        rep = hub.discover(self.root, self.cfg)
        st = self.states()
        self.assertEqual(st["vid1"], "queued", "vid1 has an authorised file in the library")
        self.assertEqual(st["vid2"], "needs_media")
        self.assertEqual(list(st.values()).count("discovered"), 1, "the library file itself is match-only")
        note = self.db.one("SELECT note FROM source_items WHERE item_id='vid2'")["note"]
        self.assertIn("vid2", note)
        self.assertGreater(rep["new"], 0)
        # vid2's file turns up later: the next discovery queues it; vid1 keeps its state
        shutil.copy(ta.VIDEO, self.lib / "vid2.mp4")
        self.db.x("UPDATE source_items SET status='done' WHERE item_id='vid1'")
        rep2 = hub.discover(self.root, self.cfg)
        st = self.states()
        self.assertEqual(st["vid2"], "queued"); self.assertEqual(st["vid1"], "done")
        self.assertEqual(rep2["new"], 1, "only the new library file is new")

    def test_blocked_campaign_is_not_discovered(self):
        c = campaign(permission={"confirmed": False, "evidence": ""}, sources=self.camp["sources"])
        (self.dir / "lib.json").write_text(json.dumps(c))
        rep = hub.discover(self.root, self.cfg)
        self.assertFalse(rep["campaigns"][0]["eligible"])
        self.assertEqual(self.db.q("SELECT * FROM source_items"), [])
        self.assertEqual([x for x in ta.S.calls if x[0].startswith("/yt/")], [], "no API call for a blocked campaign")

    def test_dry_run_changes_nothing(self):
        hub.discover(self.root, self.cfg, dry=True)
        self.assertEqual(self.db.q("SELECT * FROM source_items"), [])
        hub.discover(self.root, self.cfg)
        hub.subprocess.run = lambda *a, **k: self.fail("dry run must not start the pipeline")
        out = hub.process(self.root, self.cfg, dry=True, limit=5)
        self.assertEqual([w["uid"] for w in out["would_process"]], ["lib:youtube:vid1"])
        self.assertEqual(out["would_process"][0]["media"]["kind"], "file")
        self.assertEqual(self.states()["vid1"], "queued")

    def _stub(self, rc=0, err="", seen=None):
        root = self.root

        def run(cmd, env=None, cwd=None, capture_output=None, text=None):
            if seen is not None:
                seen.append((cmd, env))
            if rc:
                return subprocess.CompletedProcess(cmd, rc, "", err)
            uid = cmd[cmd.index("--item-uid") + 1]
            item = uid.split(":")[-1]
            fn = f"{slugify(item, 30)}_01_test.mp4"
            (root / "finished_clips").mkdir(exist_ok=True)
            (root / "finished_clips" / fn).write_bytes(os.urandom(50_000))
            clip = {"filename": fn, "source_url": cmd[3], "source_start": 5.0, "source_end": 25.0, "duration": 20.0,
                    "category": "funny", "score": 78, "qc": {"status": "READY FOR HUMAN REVIEW", "flags": []},
                    "text": "That was the cleanest entry of the week. I can't believe it worked.",
                    "headline": "The cleanest entry of the week", "hooks": [], "campaign": "lib", "item_uid": uid,
                    "predicted": 71.2}
            flagged = {**clip, "filename": "flagged_" + fn, "source_start": 60.0, "source_end": 80.0,
                       "qc": {"status": "NEEDS ATTENTION", "flags": ["check: a word"]}}
            test = {**clip, "filename": "test_" + fn, "source_start": 120.0, "source_end": 140.0,
                    "qc": {"status": "TEST ONLY - DO NOT POST", "flags": []}}
            for x in (flagged, test):
                (root / "finished_clips" / x["filename"]).write_bytes(os.urandom(40_000))
            (root / "reports" / f"{slugify(item, 30)}.json").write_text(json.dumps(
                {"video_id": item, "item_uid": uid, "campaign": "lib", "test_footage": False,
                 "clips": [clip, flagged, test]}))
            return subprocess.CompletedProcess(cmd, 0, "done", "")
        return run

    def test_process_ingests_clips_for_review(self):
        hub.discover(self.root, self.cfg)
        seen = []
        hub.subprocess.run = self._stub(seen=seen)
        out = hub.process(self.root, self.cfg, limit=5)
        self.assertTrue(out["processed"][0]["ok"], out)
        self.assertEqual(self.states()["vid1"], "done")
        clips = self.db.clips("pending_review")
        self.assertEqual(len(clips), 2, "READY and NEEDS ATTENTION go to review; test outputs never do")
        self.assertEqual(sorted(x["qc_status"] for x in clips), ["NEEDS ATTENTION", "READY FOR HUMAN REVIEW"])
        c = next(x for x in clips if x["qc_status"].startswith("READY"))
        self.assertEqual((c["campaign_id"], c["item_uid"], c["source_platform"]), ("lib", "lib:youtube:vid1", "youtube"))
        self.assertIn("#creator", c["yt_title"]); self.assertIn("@creator", c["ig_caption"]); self.assertNotIn("#TJR", c["ig_caption"])
        cmd, env = seen[0]
        self.assertIn("--media-url", cmd); self.assertIn("--campaign", cmd)
        self.assertNotIn("CLIPPER_MEDIA_HEADERS", env, "a local file needs no credentials")
        self.assertEqual(self.db.mode(), "DRY_RUN", "processing never changes the publishing mode")

    def test_drive_token_goes_by_env_never_argv(self):
        ta.setenv(GOOGLE_DRIVE_TOKEN=ta.SECRET)
        c = campaign("drv", sources=[{"platform": "gdrive", "folder_id": "FOLDER", "enabled": True}],
                     approved_sources={"drive_folders": ["FOLDER"]})
        (self.dir / "drv.json").write_text(json.dumps(c))
        (self.dir / "lib.json").unlink()
        hub.discover(self.root, self.cfg)
        seen = []
        hub.subprocess.run = self._stub(seen=seen)
        hub.process(self.root, self.cfg, limit=1)
        cmd, env = seen[0]
        self.assertNotIn(ta.SECRET, " ".join(cmd))
        self.assertEqual(json.loads(env["CLIPPER_MEDIA_HEADERS"]), {"Authorization": f"Bearer {ta.SECRET}"})
        blob = json.dumps(self.db.q("SELECT * FROM source_items")) + json.dumps(self.db.q("SELECT * FROM events"))
        self.assertNotIn(ta.SECRET, blob)

    def test_failures_retry_then_stop_and_hide_keys(self):
        hub.discover(self.root, self.cfg)
        hub.subprocess.run = self._stub(rc=1, err="Could not open https://x.test/v.mp4?key=AIzaSECRET&alt=media")
        for k in range(3):
            hub.process(self.root, self.cfg, limit=1)
        r = self.db.one("SELECT status, attempts, last_error FROM source_items WHERE item_id='vid1'")
        self.assertEqual((r["status"], r["attempts"]), ("failed", 3))
        self.assertNotIn("AIzaSECRET", r["last_error"])
        hub.main(["retry", "lib:youtube:vid1", "--out", str(self.root)])
        self.assertEqual(self.states()["vid1"], "queued")


if __name__ == "__main__":
    unittest.main()
