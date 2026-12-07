"""Direct authorised video URLs: files the campaign/creator published for clippers (a CDN link, a
press-kit file, a JSON or RSS feed of new uploads). Only hosts listed in the campaign's
approved_sources.direct_hosts are read; nothing behind a login is attempted.
"""
from __future__ import annotations

import re
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

from .base import AdapterError, Media, SourceItem, http_json, url_id

VIDEO_EXT = re.compile(r"\.(mp4|m4v|mov|mkv|webm|m3u8|ts)(\?|$)", re.I)


def _host_ok(url: str, campaign: dict) -> bool:
    host = urllib.parse.urlsplit(url).hostname or ""
    allowed = [h.lower() for h in campaign["approved_sources"].get("direct_hosts") or []]
    return any(host == h or host.endswith("." + h) for h in allowed)


def _feed(url: str, opener=None) -> list[dict]:
    """JSON feed ([{url,title,published_at}] or {"items": [...]}) or RSS/Atom with enclosures."""
    if url.lower().endswith(".json") or "json" in url.lower():
        j, _ = http_json(url, opener=opener)
        rows = j.get("items", j) if isinstance(j, dict) else j
        return [{"url": r.get("url") or r.get("media_url"), "title": r.get("title"), "published_at": r.get("published_at")}
                for r in rows if isinstance(r, dict)]
    req = urllib.request.Request(url, headers={"User-Agent": "TJRVault-clipper/2.0"})
    raw = (opener or urllib.request.urlopen)(req, timeout=30).read()
    root = ET.fromstring(raw)
    out = []
    for it in root.iter():
        if it.tag.split("}")[-1] not in ("item", "entry"):
            continue
        enc = next((e for e in it.iter() if e.tag.split("}")[-1] in ("enclosure", "content", "link")
                    and VIDEO_EXT.search(e.get("url") or e.get("href") or "")), None)
        if enc is None:
            continue
        title = next((e.text for e in it if e.tag.split("}")[-1] == "title"), None)
        pub = next((e.text for e in it if e.tag.split("}")[-1] in ("pubDate", "published", "updated")), None)
        out.append({"url": enc.get("url") or enc.get("href"), "title": title, "published_at": pub})
    return out


def discover(campaign: dict, source: dict, ledger=None, limit: int = 50, opener=None) -> list[SourceItem]:
    rows = [{"url": u, "title": None, "published_at": None} for u in source.get("urls") or []]
    if source.get("feed"):
        if not _host_ok(source["feed"], campaign):
            raise AdapterError(f"feed host is not in approved_sources.direct_hosts: {source['feed']}")
        rows += _feed(source["feed"], opener)
    items = []
    for r in rows[:limit]:
        u = r.get("url")
        if not u:
            continue
        if not _host_ok(u, campaign):
            raise AdapterError(f"{urllib.parse.urlsplit(u).hostname} is not in approved_sources.direct_hosts for {campaign['id']}")
        items.append(SourceItem(
            campaign_id=campaign["id"], platform="direct", source_key=f"direct:{urllib.parse.urlsplit(u).hostname}",
            item_id=url_id(u), title=r.get("title") or urllib.parse.unquote(u.rsplit("/", 1)[-1].split("?")[0]),
            url=u, published_at=r.get("published_at"), kind="file", media_status="ready"))
    return items


def media(item: SourceItem) -> Media:
    return Media(kind="stream", url=item.url, evidence=f"campaign-approved host {item.source_key.split(':', 1)[1]}")
