"""YouTube: discovery through the official YouTube Data API v3 (API key, read-only).

Quota (units/day, default 10,000): channels.list 1, playlistItems.list 1, videos.list 1,
commentThreads.list 1. search.list (100 units) is never used: new uploads come from the channel's
uploads playlist. Usage is counted in a ledger so a run stops before the daily budget is spent.

Media: the Data API does not serve video files. A discovered video is processed only from media the
campaign authorised: a matching file in the campaign's footage library / Drive folder
(media: "campaign_library"), or, if you set media: "existing_downloader" on the source, the same
downloader your manual ./clip.sh path already uses for this channel (YouTube's Terms restrict
downloading, so that choice is yours to make per campaign).
"""
from __future__ import annotations

from .. import env
from .base import AdapterError, Ledger, NeedsCredentials, SourceItem, comment_timestamps, http_json, iso_duration

API = "https://www.googleapis.com/youtube/v3"


def _key() -> str:
    k = env.get("YOUTUBE_API_KEY")
    if not k:
        raise NeedsCredentials("YOUTUBE_API_KEY is not set (YouTube Data API key; see docs/MULTI_PLATFORM.md)")
    return k


def _get(path: str, params: dict, ledger: Ledger | None, opener=None) -> dict:
    key = _key()  # missing credentials cost no quota
    if ledger:
        ledger.spend("youtube", 1)
    j, _ = http_json(f"{API}/{path}", {**params, "key": key}, opener=opener)
    return j


def channel(handle_or_id: str, ledger: Ledger | None = None, opener=None) -> dict:
    p = {"part": "snippet,contentDetails"}
    if handle_or_id.startswith("UC"):
        p["id"] = handle_or_id
    else:
        p["forHandle"] = handle_or_id if handle_or_id.startswith("@") else "@" + handle_or_id
    items = _get("channels", p, ledger, opener).get("items") or []
    if not items:
        raise AdapterError(f"YouTube channel {handle_or_id} not found")
    c = items[0]
    return {"id": c["id"], "title": c["snippet"].get("title"), "handle": c["snippet"].get("customUrl"),
            "uploads": c["contentDetails"]["relatedPlaylists"]["uploads"]}


def discover(campaign: dict, source: dict, ledger: Ledger | None = None, limit: int = 25, opener=None) -> list[SourceItem]:
    want = source["channel"].lower()
    approved = [h.lower() for h in campaign["approved_sources"].get("youtube_handles") or []] + \
        [c.lower() for c in campaign["approved_sources"].get("youtube_channel_ids") or []]
    if want not in approved and ("@" + want.lstrip("@")) not in approved:
        raise AdapterError(f"YouTube {source['channel']} is not in approved_sources.youtube_handles for {campaign['id']}")
    ch = channel(source["channel"], ledger, opener)
    pl = _get("playlistItems", {"part": "contentDetails", "playlistId": ch["uploads"], "maxResults": min(50, limit)},
              ledger, opener)
    ids = [i["contentDetails"]["videoId"] for i in pl.get("items") or []]
    if not ids:
        return []
    vids = _get("videos", {"part": "snippet,contentDetails,statistics,liveStreamingDetails", "id": ",".join(ids)},
                ledger, opener).get("items") or []
    out = []
    for v in vids:
        sn, st = v.get("snippet") or {}, v.get("statistics") or {}
        live = sn.get("liveBroadcastContent")
        if live in ("live", "upcoming"):
            continue  # only finished videos
        dur = iso_duration((v.get("contentDetails") or {}).get("duration"))
        media = source.get("media", "campaign_library")
        status = {"existing_downloader": "ready", "campaign_library": "needs_authorised_media"}.get(media, "discovery_only")
        out.append(SourceItem(
            campaign_id=campaign["id"], platform="youtube", source_key=f"youtube:{source['channel']}",
            item_id=v["id"], title=sn.get("title") or v["id"], url=f"https://www.youtube.com/watch?v={v['id']}",
            published_at=sn.get("publishedAt"), duration=dur, kind="short" if (dur or 0) <= 60 else "video",
            stats={k: int(st[k]) for k in ("viewCount", "likeCount", "commentCount") if st.get(k) is not None},
            media_status=status, extra={"channel_id": ch["id"], "channel_title": ch["title"], "media": media}))
    return out


def engagement_hints(video_id: str, ledger: Ledger | None = None, max_comments: int = 100, opener=None) -> list[dict]:
    """Timestamps viewers mention in top comments ("3:41 had me crying"), weighted by likes."""
    try:
        r = _get("commentThreads", {"part": "snippet", "videoId": video_id, "maxResults": min(100, max_comments),
                                    "order": "relevance", "textFormat": "plainText"}, ledger, opener)
    except AdapterError as e:
        if "disabled comments" in str(e).lower() or "commentsDisabled" in str(e):
            return []
        raise
    hints = []
    for t in r.get("items") or []:
        c = t["snippet"]["topLevelComment"]["snippet"]
        likes = int(c.get("likeCount") or 0)
        for sec in comment_timestamps(c.get("textOriginal") or c.get("textDisplay") or ""):
            hints.append({"t": float(sec), "weight": round(min(1.0, 0.3 + 0.1 * (likes ** 0.5)), 3),
                          "why": f"comment timestamp ({likes} likes)"})
    return hints
