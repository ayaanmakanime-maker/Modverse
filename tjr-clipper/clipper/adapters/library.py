"""Campaign-provided footage library: a local folder (e.g. a synced Drive/Dropbox folder) or a JSON
manifest of files/URLs the campaign gave you. Files are processed in place and never deleted.

A manifest row may name the platform video it is the source file for, so a discovered YouTube or
Twitch VOD can be processed from the authorised copy:
  [{"path": "~/Footage/ep12.mp4", "title": "...", "youtube_id": "dQw4w9WgXcQ", "twitch_video_id": "123"}]
"""
from __future__ import annotations

import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path

from .base import AdapterError, Media, SourceItem, http_json, url_id

EXTS = {".mp4", ".m4v", ".mov", ".mkv", ".webm"}


def _rows(source: dict, opener=None) -> list[dict]:
    rows = []
    if source.get("path"):
        root = Path(os.path.expanduser(source["path"]))
        if not root.is_dir():
            raise AdapterError(f"library folder not found: {root}")
        for p in sorted(root.rglob("*")):
            if p.suffix.lower() in EXTS and p.is_file() and not p.name.startswith("."):
                st = p.stat()
                rows.append({"path": str(p), "title": p.stem,
                             "published_at": datetime.fromtimestamp(st.st_mtime, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                             "size": st.st_size})
    m = source.get("manifest")
    if m:
        if re.match(r"https?://", m):
            j, _ = http_json(m, opener=opener)
        else:
            j = json.loads(Path(os.path.expanduser(m)).read_text())
        rows += j.get("items", j) if isinstance(j, dict) else j
    return rows


def discover(campaign: dict, source: dict, ledger=None, limit: int = 200, opener=None) -> list[SourceItem]:
    items = []
    for r in _rows(source, opener)[:limit]:
        loc = os.path.expanduser(r.get("path") or "") or r.get("url")
        if not loc:
            continue
        ident = url_id(f"{loc}|{r.get('size')}")
        items.append(SourceItem(
            campaign_id=campaign["id"], platform="library", source_key=f"library:{source.get('path') or source.get('manifest')}",
            item_id=ident, title=r.get("title") or Path(loc).stem, url=loc, published_at=r.get("published_at"),
            kind="file", media_status="ready",
            extra={k: r[k] for k in ("youtube_id", "twitch_video_id", "path", "url") if r.get(k)}))
    return items


def media(item: SourceItem) -> Media:
    loc = item.extra.get("path") or item.url
    if re.match(r"https?://", loc):
        return Media(kind="stream", url=loc, evidence="campaign footage library (manifest URL)")
    if not Path(loc).exists():
        raise AdapterError(f"library file is gone: {loc}")
    return Media(kind="file", url=loc, evidence="campaign footage library")


def find_match(items: list[SourceItem], platform: str, video_id: str, title: str | None = None) -> SourceItem | None:
    """The library file that is the authorised copy of a YouTube/Twitch video."""
    key = {"youtube": "youtube_id", "twitch": "twitch_video_id"}.get(platform)
    for it in items:
        if key and it.extra.get(key) == video_id:
            return it
    for it in items:  # file named after the video id
        if video_id and (video_id in Path(it.url).name or video_id in (it.title or "")
                         or video_id in str(it.extra.get("name") or "")):
            return it
    if title:
        norm = lambda s: re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()
        t = norm(title)
        for it in items:
            if t and norm(it.title) == t:
                return it
    return None
