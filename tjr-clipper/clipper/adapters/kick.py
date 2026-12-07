"""Kick: the existing, working acquisition path, unchanged. Discovery reuses daily.discover (the
public VOD list of kick.com/<channel>); processing stays with ./daily.sh (pipeline: "daily") or the
existing yt-dlp section downloader in clipper.cli (pipeline: "hub")."""
from __future__ import annotations

from datetime import datetime, timezone

from .base import AdapterError, Media, SourceItem


def discover(campaign: dict, source: dict, ledger=None, limit: int = 20, opener=None) -> list[SourceItem]:
    from .. import daily
    ch = source["channel"]
    if ch.lower() not in [c.lower() for c in campaign["approved_sources"].get("kick_channels") or []]:
        raise AdapterError(f"kick.com/{ch} is not in approved_sources.kick_channels for {campaign['id']}")
    try:
        vods = daily.discover(ch, limit)
    except Exception as e:
        raise AdapterError(f"Kick refused the VOD list ({str(e).splitlines()[0][:160]})") from None
    daily_pipeline = source.get("pipeline", "daily") == "daily"
    out = []
    for v in vods:
        pub = f"{v['date']}T00:00:00Z" if v.get("date") else None
        out.append(SourceItem(
            campaign_id=campaign["id"], platform="kick", source_key=f"kick:{ch}", item_id=v["id"], title=v["title"],
            url=v["url"], published_at=pub, duration=float(v.get("duration") or 0), kind="vod",
            media_status="daily_pipeline" if daily_pipeline else "ready",
            note="made by ./daily.sh (3 Reels a day)" if daily_pipeline else "",
            extra={"category": v.get("category")}))
    return out


def media(item: SourceItem) -> Media:
    return Media(kind="downloader", url=item.url, evidence="existing Kick acquisition (public VOD, no DRM)")
