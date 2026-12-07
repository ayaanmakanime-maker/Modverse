"""Twitch: discovery through the official Helix API with an app access token (client credentials).

  GET /helix/users?login=        broadcaster id
  GET /helix/videos?user_id=&type=archive   past broadcasts (VODs)
  GET /helix/clips?broadcaster_id=&started_at=   viewer-made clips: view_count + vod_offset mark the
                                 moments chat thought were worth clipping (used to rank VOD moments)
  GET /helix/clips/downloads     clip files, ONLY with a user token (editor:manage:clips or
                                 channel:manage:clips) of the broadcaster or one of their editors

Helix has no endpoint for downloading VODs, so a VOD is processed only from campaign-provided
footage (library / Drive) matched to it. Rate limits: the Ratelimit-* headers are honoured by the
shared HTTP helper (it waits for Ratelimit-Reset on 429).
"""
from __future__ import annotations

import math
import time
from datetime import datetime, timedelta, timezone

from .. import env
from .base import AdapterError, Media, NeedsCredentials, SourceItem, http_json, twitch_duration

HELIX = "https://api.twitch.tv/helix"
TOKEN_URL = "https://id.twitch.tv/oauth2/token"
_app: dict = {}
_ledger: list = [None]  # the hub's daily request counter while discover() runs


def _creds() -> tuple[str, str]:
    cid, sec = env.get("TWITCH_CLIENT_ID"), env.get("TWITCH_CLIENT_SECRET")
    if not cid or not sec:
        raise NeedsCredentials("TWITCH_CLIENT_ID / TWITCH_CLIENT_SECRET are not set (Twitch app; see docs/MULTI_PLATFORM.md)")
    return cid, sec


def app_token(opener=None) -> str:
    if _app.get("token") and _app.get("exp", 0) > time.time() + 60:
        return _app["token"]
    cid, sec = _creds()
    j, _ = http_json(TOKEN_URL, method="POST", data={"client_id": cid, "client_secret": sec,
                                                      "grant_type": "client_credentials"}, opener=opener)
    if not j.get("access_token"):
        raise AdapterError("Twitch did not return an app access token")
    _app.update(token=j["access_token"], exp=time.time() + int(j.get("expires_in", 3600)))
    return _app["token"]


def _get(path: str, params: dict, opener=None, user: bool = False) -> dict:
    cid, _ = _creds()
    tok = env.get("TWITCH_USER_TOKEN") if user else app_token(opener)
    if _ledger[0] is not None:
        _ledger[0].spend("twitch", 1)
    j, _ = http_json(f"{HELIX}/{path}", params, headers={"Client-Id": cid, "Authorization": f"Bearer {tok}"}, opener=opener)
    return j


def user_id(login: str, opener=None) -> dict:
    d = _get("users", {"login": login.lower()}, opener).get("data") or []
    if not d:
        raise AdapterError(f"Twitch user {login} not found")
    return {"id": d[0]["id"], "login": d[0]["login"], "name": d[0].get("display_name")}


def clips(broadcaster_id: str, days: int = 7, opener=None, limit: int = 100) -> list[dict]:
    start = (datetime.now(timezone.utc) - timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")
    out, after = [], None
    while len(out) < limit:
        p = {"broadcaster_id": broadcaster_id, "started_at": start, "first": min(100, limit - len(out))}
        if after:
            p["after"] = after
        j = _get("clips", p, opener)
        out += j.get("data") or []
        after = (j.get("pagination") or {}).get("cursor")
        if not after or not j.get("data"):
            break
    return out


def discover(campaign: dict, source: dict, ledger=None, limit: int = 20, opener=None) -> list[SourceItem]:
    _ledger[0] = ledger
    try:
        return _discover(campaign, source, limit, opener)
    finally:
        _ledger[0] = None


def _discover(campaign: dict, source: dict, limit: int, opener) -> list[SourceItem]:
    login = source["channel"].lower()
    if login not in [x.lower() for x in campaign["approved_sources"].get("twitch_logins") or []]:
        raise AdapterError(f"twitch.tv/{login} is not in approved_sources.twitch_logins for {campaign['id']}")
    u = user_id(source["channel"], opener)
    vids = _get("videos", {"user_id": u["id"], "type": "archive", "first": min(100, limit)}, opener).get("data") or []
    cl = clips(u["id"], days=int(source.get("clip_days", 7)), opener=opener)
    by_vod: dict[str, list] = {}
    for c in cl:
        if c.get("video_id") and c.get("vod_offset") is not None:
            by_vod.setdefault(c["video_id"], []).append(c)
    top = max([c.get("view_count") or 0 for c in cl] + [1])
    items = []
    for v in vids:
        hints = [{"t": float(c["vod_offset"]) + float(c.get("duration") or 0) / 2,
                  "weight": round(0.3 + 0.7 * math.log1p(c.get("view_count") or 0) / math.log1p(top), 3),
                  "why": f"Twitch clip '{c.get('title', '')[:40]}' ({c.get('view_count', 0)} views)"}
                 for c in by_vod.get(v["id"], [])]
        items.append(SourceItem(
            campaign_id=campaign["id"], platform="twitch", source_key=f"twitch:{u['login']}", item_id=v["id"],
            title=v.get("title") or v["id"], url=v.get("url") or f"https://www.twitch.tv/videos/{v['id']}",
            published_at=v.get("published_at") or v.get("created_at"), duration=twitch_duration(v.get("duration")),
            kind="vod", stats={"viewCount": v.get("view_count")}, hints=hints,
            media_status="needs_authorised_media",
            note="Helix has no VOD download; needs campaign-provided footage for this VOD",
            extra={"broadcaster_id": u["id"]}))
    if source.get("media") == "twitch_clips":
        can = bool(env.get("TWITCH_USER_TOKEN") and env.get("TWITCH_EDITOR_ID"))
        for c in sorted(cl, key=lambda c: -(c.get("view_count") or 0))[:limit]:
            items.append(SourceItem(
                campaign_id=campaign["id"], platform="twitch", source_key=f"twitch:{u['login']}", item_id=f"clip-{c['id']}",
                title=c.get("title") or c["id"], url=c.get("url"), published_at=c.get("created_at"),
                duration=float(c.get("duration") or 0), kind="clip", stats={"viewCount": c.get("view_count")},
                hints=[{"t": float(c.get("duration") or 0) / 2, "weight": 1.0, "why": "viewer-made clip"}],
                media_status="ready" if can else "needs_authorised_media",
                note="" if can else "clip files need TWITCH_USER_TOKEN + TWITCH_EDITOR_ID of an editor of this channel",
                extra={"broadcaster_id": u["id"], "clip_id": c["id"], "video_id": c.get("video_id"),
                       "vod_offset": c.get("vod_offset")}))
    return items


def clip_media(item: SourceItem, opener=None) -> Media:
    """Official clip download URL (temporary). Needs an editor/broadcaster user token."""
    editor = env.get("TWITCH_EDITOR_ID")
    if not (env.get("TWITCH_USER_TOKEN") and editor):
        raise NeedsCredentials("Twitch clip downloads need TWITCH_USER_TOKEN and TWITCH_EDITOR_ID of the broadcaster "
                               "or one of their editors (scope editor:manage:clips or channel:manage:clips)")
    j = _get("clips/downloads", {"editor_id": editor, "broadcaster_id": item.extra["broadcaster_id"],
                                 "clip_id": item.extra["clip_id"]}, opener, user=True)
    d = (j.get("data") or [{}])[0]
    url = d.get("landscape_download_url") or d.get("portrait_download_url")
    if not url:
        raise AdapterError("Twitch returned no download URL for this clip (not accessible to this editor)")
    return Media(kind="stream", url=url, evidence="Twitch Get Clips Download (editor-authorised)")
