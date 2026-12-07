"""Persistent state for publishing: one SQLite file next to the clips (TJR_Clips/vault.db).

Tables
  clips        every finished clip offered for publishing (unique id = sha256 of the MP4)
  posts        one row per (clip, platform): the upload state machine
  submissions  one row per published post: Content Rewards submission + its 30-minute deadline
  metrics      analytics snapshots (24h / 72h / 7d / latest) per post
  payments     money actually received (entered by you; never estimated)
  events       activity log shown on the dashboard
  settings     mode, pause/emergency stop, bound account ids, campaign snapshot, approvals
  source_items content the hub discovered on each campaign's sources, and how far it got

The upload state machine never re-sends a video after an ambiguous failure without first checking
the platform for it (see publisher.reconcile), so a network error can't create a duplicate post.
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS clips(
  id TEXT PRIMARY KEY, file TEXT NOT NULL, sha256 TEXT UNIQUE, created_at TEXT, status TEXT NOT NULL,
  vod_id TEXT, source_url TEXT, source_title TEXT, source_date TEXT, source_start REAL, source_end REAL,
  duration REAL, category TEXT, score REAL, rubric TEXT, qc_status TEXT, qc_flags TEXT, text TEXT,
  headline TEXT, hooks TEXT, money TEXT, mood TEXT, style TEXT, thumbnail TEXT,
  ig_caption TEXT, yt_title TEXT, yt_description TEXT, yt_tags TEXT, approved_at TEXT, note TEXT
);
CREATE TABLE IF NOT EXISTS posts(
  id INTEGER PRIMARY KEY AUTOINCREMENT, clip_id TEXT NOT NULL, platform TEXT NOT NULL,
  account_id TEXT, scheduled_at TEXT, state TEXT NOT NULL, attempts INTEGER DEFAULT 0,
  remote_id TEXT, url TEXT, session TEXT, error TEXT, published_at TEXT, public INTEGER,
  updated_at TEXT, UNIQUE(clip_id, platform)
);
CREATE TABLE IF NOT EXISTS submissions(
  id INTEGER PRIMARY KEY AUTOINCREMENT, post_id INTEGER UNIQUE NOT NULL, url TEXT, state TEXT NOT NULL,
  deadline_at TEXT, submitted_at TEXT, ref TEXT, eligible_views INTEGER, earnings_usd REAL,
  confirmed_usd REAL, note TEXT, updated_at TEXT
);
CREATE TABLE IF NOT EXISTS metrics(
  id INTEGER PRIMARY KEY AUTOINCREMENT, post_id INTEGER NOT NULL, bucket TEXT NOT NULL, taken_at TEXT,
  views INTEGER, likes INTEGER, comments INTEGER, shares INTEGER, saves INTEGER, avg_view_pct REAL,
  avg_view_sec REAL, subs_gained INTEGER, geo TEXT, raw TEXT, UNIQUE(post_id, bucket)
);
CREATE TABLE IF NOT EXISTS payments(
  id INTEGER PRIMARY KEY AUTOINCREMENT, received_at TEXT, amount_usd REAL, fees_usd REAL, note TEXT
);
CREATE TABLE IF NOT EXISTS events(
  id INTEGER PRIMARY KEY AUTOINCREMENT, at TEXT, level TEXT, kind TEXT, message TEXT, data TEXT
);
CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE IF NOT EXISTS source_items(
  uid TEXT PRIMARY KEY, campaign_id TEXT NOT NULL, platform TEXT NOT NULL, source_key TEXT, item_id TEXT, title TEXT,
  url TEXT, published_at TEXT, duration REAL, kind TEXT, stats TEXT, hints TEXT, media_status TEXT, note TEXT,
  extra TEXT, status TEXT NOT NULL, media_ref TEXT, attempts INTEGER DEFAULT 0, last_error TEXT, clips INTEGER,
  discovered_at TEXT, updated_at TEXT, processed_at TEXT
);
CREATE INDEX IF NOT EXISTS posts_due ON posts(state, scheduled_at);
"""

MIGRATIONS = (
    ("clips", "campaign_id", "TEXT DEFAULT 'tjr'"),
    ("clips", "source_platform", "TEXT"),
    ("clips", "item_uid", "TEXT"),
    ("clips", "predicted", "REAL"),
    ("posts", "account_key", "TEXT DEFAULT 'default'"),
    ("submissions", "reviewed_at", "TEXT"),
)
INDEXES = """
CREATE INDEX IF NOT EXISTS clips_campaign ON clips(campaign_id, status);
CREATE INDEX IF NOT EXISTS posts_account ON posts(platform, account_key, scheduled_at);
"""

MODES = ("DRY_RUN", "MANUAL_APPROVAL", "AUTOMATIC")
CLIP_STATES = ("pending_review", "approved", "rejected", "scheduled", "published", "failed", "archived")
SUBMISSION_STATES = ("pending", "submitted", "approved", "rejected", "missed", "simulated")
POST_STATES = ("scheduled", "uploading", "processing", "published", "failed", "cancelled", "simulated", "held")


def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse(ts: str | None) -> datetime | None:
    if not ts:
        return None
    return datetime.strptime(ts, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


class DB:
    def __init__(self, path: Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.c = sqlite3.connect(str(self.path), timeout=30, isolation_level=None)
        self.c.row_factory = sqlite3.Row
        self.c.execute("PRAGMA journal_mode=WAL")
        self.c.execute("PRAGMA busy_timeout=30000")
        self.c.executescript(SCHEMA)
        self._migrate()

    def _migrate(self) -> None:
        """Columns added for multi-campaign, multi-account publishing (older vault.db files get them
        on first open; existing rows read as the TJR campaign on the default accounts)."""
        for table, col, decl in MIGRATIONS:
            have = {r[1] for r in self.c.execute(f"PRAGMA table_info({table})")}
            if col not in have:
                self.c.execute(f"ALTER TABLE {table} ADD COLUMN {col} {decl}")
        self.c.executescript(INDEXES)

    def close(self) -> None:
        try:
            self.c.close()
        except Exception:
            pass

    def __del__(self):
        self.close()

    # ------------------------------------------------------------ basics
    @contextmanager
    def tx(self):
        self.c.execute("BEGIN IMMEDIATE")
        try:
            yield self.c
            self.c.execute("COMMIT")
        except Exception:
            self.c.execute("ROLLBACK")
            raise

    def q(self, sql: str, *args) -> list[dict]:
        return [dict(r) for r in self.c.execute(sql, args).fetchall()]

    def one(self, sql: str, *args) -> dict | None:
        r = self.c.execute(sql, args).fetchone()
        return dict(r) if r else None

    def x(self, sql: str, *args) -> int:
        cur = self.c.execute(sql, args)
        return cur.lastrowid

    # ------------------------------------------------------------ settings
    def get(self, key: str, default=None):
        r = self.one("SELECT value FROM settings WHERE key=?", key)
        return json.loads(r["value"]) if r else default

    def set(self, key: str, value) -> None:
        self.x("INSERT INTO settings(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
               key, json.dumps(value))

    def mode(self) -> str:
        m = self.get("mode", "DRY_RUN")
        return m if m in MODES else "DRY_RUN"

    # ------------------------------------------------------------ log
    def event(self, kind: str, message: str, level: str = "info", **data) -> None:
        self.x("INSERT INTO events(at,level,kind,message,data) VALUES(?,?,?,?,?)", now(), level, kind, message,
               json.dumps(data, default=str) if data else None)

    # ------------------------------------------------------------ clips
    def add_clip(self, rec: dict) -> tuple[str, bool]:
        """Insert a clip (id = first 16 hex of its sha256). Returns (id, created)."""
        digest = rec.get("sha256") or sha256(Path(rec["file"]))
        cid = digest[:16]
        if self.one("SELECT id FROM clips WHERE sha256=?", digest):
            return cid, False
        cols = {k: (json.dumps(v, ensure_ascii=False) if isinstance(v, (list, dict)) else v) for k, v in rec.items()}
        cols.update(id=cid, sha256=digest, created_at=cols.get("created_at") or now(),
                    status=cols.get("status") or "pending_review")
        keys = [k for k in cols if k in CLIP_COLUMNS]
        self.x(f"INSERT INTO clips({','.join(keys)}) VALUES({','.join('?' * len(keys))})", *[cols[k] for k in keys])
        return cid, True

    def update_clip(self, cid: str, **kv) -> None:
        kv = {k: (json.dumps(v, ensure_ascii=False) if isinstance(v, (list, dict)) else v) for k, v in kv.items()
              if k in CLIP_COLUMNS}
        if kv:
            self.x(f"UPDATE clips SET {','.join(k + '=?' for k in kv)} WHERE id=?", *kv.values(), cid)

    def clip(self, cid: str) -> dict | None:
        r = self.one("SELECT * FROM clips WHERE id=?", cid)
        return _decode(r) if r else None

    def clips(self, status: str | None = None) -> list[dict]:
        rows = self.q("SELECT * FROM clips WHERE status=? ORDER BY created_at", status) if status else \
            self.q("SELECT * FROM clips ORDER BY created_at DESC")
        return [_decode(r) for r in rows]

    # ------------------------------------------------------------ posts
    def post(self, pid: int) -> dict | None:
        return self.one("SELECT * FROM posts WHERE id=?", pid)

    def post_for(self, cid: str, platform: str) -> dict | None:
        return self.one("SELECT * FROM posts WHERE clip_id=? AND platform=?", cid, platform)

    def schedule(self, cid: str, platform: str, when: str, account_id: str | None,
                 account_key: str = "default") -> int | None:
        """Create the (clip, platform) post once; UNIQUE(clip_id, platform) makes it idempotent, so a
        clip can never be posted twice on one platform, whichever account it is routed to."""
        try:
            return self.x("INSERT INTO posts(clip_id,platform,account_id,account_key,scheduled_at,state,updated_at) "
                          "VALUES(?,?,?,?,?,?,?)", cid, platform, account_id, account_key, when, "scheduled", now())
        except sqlite3.IntegrityError:
            return None

    def set_post(self, pid: int, **kv) -> None:
        kv["updated_at"] = now()
        self.x(f"UPDATE posts SET {','.join(k + '=?' for k in kv)} WHERE id=?", *kv.values(), pid)

    def due(self, at: str) -> list[dict]:
        return self.q("SELECT * FROM posts WHERE state IN ('scheduled','uploading','processing') AND scheduled_at<=? "
                      "ORDER BY scheduled_at", at)

    # ------------------------------------------------------------ submissions
    def open_submission(self, pid: int, url: str, deadline: str) -> int | None:
        try:
            return self.x("INSERT INTO submissions(post_id,url,state,deadline_at,updated_at) VALUES(?,?,?,?,?)",
                          pid, url, "pending", deadline, now())
        except sqlite3.IntegrityError:
            return None

    def set_submission(self, sid: int, **kv) -> None:
        kv["updated_at"] = now()
        self.x(f"UPDATE submissions SET {','.join(k + '=?' for k in kv)} WHERE id=?", *kv.values(), sid)


CLIP_COLUMNS = {"id", "file", "sha256", "created_at", "status", "vod_id", "source_url", "source_title", "source_date",
                "source_start", "source_end", "duration", "category", "score", "rubric", "qc_status", "qc_flags", "text",
                "headline", "hooks", "money", "mood", "style", "thumbnail", "ig_caption", "yt_title", "yt_description",
                "yt_tags", "approved_at", "note", "campaign_id", "source_platform", "item_uid", "predicted"}
JSON_COLS = ("rubric", "qc_flags", "hooks", "money", "yt_tags")


def _decode(r: dict) -> dict:
    for k in JSON_COLS:
        if r.get(k):
            try:
                r[k] = json.loads(r[k])
            except (TypeError, ValueError):
                pass
    return r


def open_db(root: Path) -> DB:
    return DB(Path(root) / "vault.db")
