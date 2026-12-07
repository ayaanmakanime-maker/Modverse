"""End-to-end integration run of the multi-platform path, on real footage, with nothing published.

    .venv/bin/python tests/integration_hub.py --footage PATH_TO_AUTHORISED_VIDEO.mp4

What it does (all local, DRY_RUN):
  1. serves the footage from a fake "campaign Google Drive folder" on 127.0.0.1 that only answers
     requests carrying the right Bearer token, with HTTP Range support, and counts the bytes it sends,
  2. writes a throwaway campaign (a copy of TJR's terms) whose only source is that Drive folder, plus a
     publishing-account file, in a temporary campaigns folder,
  3. ./hub.sh discover -> the Drive adapter lists the folder through the (fake) Drive API,
  4. ./hub.sh process  -> the real clipping pipeline in a subprocess: FFmpeg streaming through the
     localhost auth proxy (chunked analysis copy, full-quality sections only), transcription, moment
     ranking, reframing, subtitles, render, QC; the clips land in the vault's review queue,
  5. checks the token never reached the report, the logs or the stored records, that temp files were
     deleted and that less than the whole file was downloaded at full quality,
  6. approves the clips in a scratch vault, schedules them (US/UK hours), runs a simulated day of the
     scheduler, and reads the dashboard's JSON for the campaign.
It is not part of the unit suite (it needs real footage, the speech model and a few minutes).
Not a test of YouTube/Twitch/Drive themselves: those need your credentials (docs/MULTI_PLATFORM.md).
"""
from __future__ import annotations

import argparse
import http.server
import json
import os
import re
import shutil
import sys
import tempfile
import threading
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
TOKEN = "e2e-" + os.urandom(8).hex()
STATS = {"bytes": 0, "requests": 0, "denied": 0, "ranges": 0}


def make_server(footage: Path):
    size = footage.stat().st_size
    fid = "1E2eFoLder_file01"

    class H(http.server.BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _auth(self) -> bool:
            if self.headers.get("Authorization") != f"Bearer {TOKEN}":
                STATS["denied"] += 1
                self.send_response(401); self.end_headers()
                return False
            return True

        def do_HEAD(self):
            self.do_GET(head=True)

        def do_GET(self, head=False):
            STATS["requests"] += 1
            if not self._auth():
                return
            path = self.path.split("?")[0]
            if path == "/drive/v3/files":
                body = json.dumps({"files": [{"id": fid, "name": "TJR live day trading (campaign footage).mp4",
                                              "mimeType": "video/mp4", "size": str(size),
                                              "createdTime": "2026-11-30T15:00:00Z",
                                              "videoMediaMetadata": {"durationMillis": "240026"}}]}).encode()
                self.send_response(200); self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
                return
            if path == f"/drive/v3/files/{fid}" and "alt=media" in self.path:
                m = re.match(r"bytes=(\d*)-(\d*)", self.headers.get("Range") or "")
                a, b = 0, size - 1
                if m:
                    STATS["ranges"] += 1
                    a = int(m.group(1) or 0)
                    b = min(size - 1, int(m.group(2))) if m.group(2) else size - 1
                    self.send_response(206); self.send_header("Content-Range", f"bytes {a}-{b}/{size}")
                else:
                    self.send_response(200)
                self.send_header("Content-Type", "video/mp4"); self.send_header("Accept-Ranges", "bytes")
                self.send_header("Content-Length", str(b - a + 1)); self.end_headers()
                if head:
                    return
                with open(footage, "rb") as fh:
                    fh.seek(a)
                    left = b - a + 1
                    try:
                        while left > 0:
                            chunk = fh.read(min(1 << 16, left))
                            if not chunk:
                                break
                            self.wfile.write(chunk)
                            STATS["bytes"] += len(chunk)
                            left -= len(chunk)
                    except (BrokenPipeError, ConnectionResetError):
                        pass
                return
            self.send_response(404); self.end_headers()

    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, fid


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--footage", required=True, help="an authorised video (e.g. a section of a TJR Kick VOD)")
    ap.add_argument("--clips", type=int, default=2)
    ap.add_argument("--keep", action="store_true")
    a = ap.parse_args()
    footage = Path(a.footage).resolve()
    work = Path(tempfile.mkdtemp(prefix="hub_e2e_"))
    camp_dir, root, home = work / "campaigns", work / "root", work / "home"
    for d in (camp_dir, root / "reports", root / "work", root / "daily", home):
        d.mkdir(parents=True, exist_ok=True)
    os.environ.update(CLIPPER_CAMPAIGNS_DIR=str(camp_dir), TJR_VAULT_HOME=str(home), TJR_VAULT_FILE_SECRETS="1",
                      GOOGLE_DRIVE_TOKEN=TOKEN)
    os.environ.pop("GOOGLE_DRIVE_API_KEY", None)
    srv, fid = make_server(footage)
    base = f"http://127.0.0.1:{srv.server_port}"

    tjr = json.loads((HERE / "campaigns" / "tjr.json").read_text())
    camp = {**tjr, "id": "e2e_tjr", "name": "E2E copy of the TJR campaign (local test)", "rules_url": None,
            "sources": [{"platform": "gdrive", "folder_id": "E2E_FOLDER", "enabled": True}],
            "approved_sources": {**tjr["approved_sources"], "drive_folders": ["E2E_FOLDER"]},
            "permission": {"confirmed": True, "evidence": "Local test: footage is a section of TJR's own Kick VOD, which "
                           "the TJR campaign authorises ('Content may be sourced from any video/stream/clip featuring TJR')."},
            "expires": "2099-12-31", "budget": {"total_usd": 100000, "remaining_usd": 100000}}
    (camp_dir / "e2e_tjr.json").write_text(json.dumps(camp))
    (camp_dir / "accounts.json").write_text(json.dumps({"accounts": [
        {"key": "default", "platform": "youtube", "campaigns": ["e2e_tjr"], "per_day": [3, 5]},
        {"key": "default", "platform": "instagram", "campaigns": ["e2e_tjr"], "per_day": [3, 5]}]}))

    from clipper import hub
    from clipper.adapters import gdrive
    from clipper.util import load_config
    from clipper.vault import dashboard, db as dbm, publisher
    gdrive.API = f"{base}/drive/v3"
    cfg = load_config(None)
    cfg["hub"] = {**(cfg.get("hub") or {}), "clips_per_item": a.clips}
    cfg_path = work / "config.json"
    cfg_path.write_text(json.dumps(cfg))
    results = {}

    # 3. discover
    t0 = time.time()
    d = hub.discover(root, cfg)
    db = dbm.open_db(root)
    items = db.q("SELECT uid, status, note, duration FROM source_items")
    results["discover"] = {"new": d["new"], "items": items, "blockers": d["blockers"]}
    assert len(items) == 1 and items[0]["status"] == "queued", items

    # 4. process (real pipeline in a subprocess)
    t1 = time.time()
    p = hub.process(root, cfg, limit=1, cfg_path=str(cfg_path))
    results["process"] = p
    results["process_seconds"] = round(time.time() - t1)
    it = db.one("SELECT * FROM source_items")
    assert it["status"] == "done", (it["status"], it["last_error"])

    # 5. checks: token, temp files, bandwidth
    rep = next(r for r in (root / "reports").glob("*.json") if not r.name.startswith("_"))
    blob = rep.read_text() + json.dumps(db.q("SELECT * FROM source_items")) + json.dumps(db.q("SELECT * FROM events")) + \
        json.dumps(db.q("SELECT * FROM clips"))
    for log in (root / "work").glob("*.log"):
        blob += log.read_text(errors="ignore")
    assert TOKEN not in blob, "the Drive token leaked into a report, log or record"
    run = json.loads(rep.read_text())
    leftovers = [str(x) for x in (root / "tmp").glob("*")] if (root / "tmp").exists() else []
    results["checks"] = {
        "token_in_records": False, "auth_denied_requests": STATS["denied"], "range_requests": STATS["ranges"],
        "bytes_served_mb": round(STATS["bytes"] / 1e6, 1), "file_mb": round(footage.stat().st_size / 1e6, 1),
        "acquisition": run.get("acquisition"), "temp_left": leftovers,
        "validation": run["validation"]["evidence"]}
    assert not leftovers, leftovers
    assert STATS["bytes"] <= footage.stat().st_size * 1.05 + 2e6, \
        f"{STATS['bytes'] / 1e6:.1f} MB fetched for a {footage.stat().st_size / 1e6:.1f} MB file: read more than once"

    # 6. vault: review queue -> approve -> schedule -> simulated day -> dashboard JSON
    clips = db.clips("pending_review")
    results["clips"] = [{k: c.get(k) for k in ("id", "campaign_id", "duration", "score", "predicted", "qc_status",
                                               "headline", "yt_title", "source_platform")} for c in clips]
    assert clips, "no clip reached the review queue"
    for c in clips:
        assert c["campaign_id"] == "e2e_tjr" and "#TJR" in c["yt_title"] and "#ad" in c["ig_caption"]
        db.update_clip(c["id"], status="approved")
    assert db.mode() == "DRY_RUN"
    start = datetime.now(timezone.utc)
    n = publisher.plan(db, cfg, start)
    t = start
    while t < start + timedelta(hours=48):
        publisher.tick(root, cfg, offline=True, at=t)
        t += timedelta(minutes=15)
    posts = db.q("SELECT platform, account_key, scheduled_at, state, url FROM posts ORDER BY scheduled_at")
    subs = db.q("SELECT state, COUNT(*) n FROM submissions GROUP BY state")
    results["schedule"] = {"planned": n, "posts": posts, "submissions": subs}
    assert all(p_["state"] == "simulated" for p_ in posts) and posts
    panel = dashboard.campaigns_panel(db, cfg)["campaigns"]
    e2e = next(c for c in panel if c["id"] == "e2e_tjr")
    results["dashboard"] = {"clips": e2e["clips"], "items": e2e["items"], "accounts": e2e["accounts"],
                            "earnings": e2e["earnings"]}
    results["total_seconds"] = round(time.time() - t0)
    print(json.dumps(results, indent=1, default=str))
    out = HERE / "TJR_Clips" / "reports" / "_integration_hub_last.json"
    if out.parent.exists():
        out.write_text(json.dumps(results, indent=1, default=str))
    srv.shutdown()
    if not a.keep:
        shutil.rmtree(work, ignore_errors=True)
    else:
        print(f"kept: {work}")
    print("INTEGRATION OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
