"""Instagram Reels via Meta's official Instagram API with Instagram Login (stdlib only).

Needs a Professional (Business or Creator) Instagram account and a Meta developer app of your own
with the Instagram product, permissions instagram_business_basic, instagram_business_content_publish
and instagram_business_manage_insights. In Development mode an app can publish to accounts that
hold a role on the app (add your clipping account as an Instagram tester), without App Review.

Upload: resumable upload of the local MP4 straight to Meta (rupload.facebook.com), so no public
web hosting is needed. Then the container is polled until FINISHED and published; the permalink is
read back. Tokens are long-lived (60 days) and refreshed automatically.

Limits: 100 API-published posts per 24 h per account (checked before every upload). Per-Reel
audience country is not available through the API (only account-level demographics), so the 50%
country rule still has to be checked in the app's Insights.
"""
from __future__ import annotations

import os
import time
import urllib.parse
from pathlib import Path

from . import acct, net, secrets

VER = os.environ.get("TJR_IG_VER", "v21.0")
GRAPH = os.environ.get("TJR_IG_GRAPH", "https://graph.instagram.com")
RUPLOAD = os.environ.get("TJR_IG_RUPLOAD", "https://rupload.facebook.com/ig-api-upload")
OAUTH = os.environ.get("TJR_IG_OAUTH", "https://www.instagram.com/oauth/authorize")
TOKEN = os.environ.get("TJR_IG_TOKEN", "https://api.instagram.com/oauth/access_token")
SCOPES = "instagram_business_basic,instagram_business_content_publish,instagram_business_manage_insights"
KEY = "instagram_oauth"


class AuthError(Exception):
    pass


def auth_url(app_id: str, redirect: str, state: str) -> str:
    return OAUTH + "?" + urllib.parse.urlencode({"client_id": app_id, "redirect_uri": redirect,
                                                 "response_type": "code", "scope": SCOPES, "state": state,
                                                 "force_reauth": "true"})


def exchange(app: dict, code: str, redirect: str) -> dict:
    code = code.split("#")[0]
    short = net.post(TOKEN, data={"client_id": app["app_id"], "client_secret": app["app_secret"],
                                  "grant_type": "authorization_code", "redirect_uri": redirect, "code": code})
    long = net.get(f"{GRAPH}/access_token", params={"grant_type": "ig_exchange_token",
                                                    "client_secret": app["app_secret"],
                                                    "access_token": short["access_token"]})
    return store(app, long["access_token"], long.get("expires_in", 5184000))


def store(app: dict | None, access_token: str, expires_in: int = 5184000) -> dict:
    rec = {**(app or {}), "access_token": access_token, "expires_at": time.time() + int(expires_in)}
    secrets.put(acct.secret("instagram"), rec)
    return rec


def token() -> str:
    rec = secrets.get(acct.secret("instagram"))
    if not rec:
        raise AuthError("Instagram is not connected. Run ./vault.sh connect instagram")
    left = rec.get("expires_at", 0) - time.time()
    if left < 0:
        raise AuthError("The Instagram token expired; reconnect with ./vault.sh connect instagram")
    if left < 10 * 86400:  # refresh well before the 60 days run out (allowed once the token is 24 h old)
        try:
            r = net.get(f"{GRAPH}/refresh_access_token", params={"grant_type": "ig_refresh_token",
                                                                 "access_token": rec["access_token"]})
            rec.update(access_token=r["access_token"], expires_at=time.time() + int(r.get("expires_in", 5184000)))
            secrets.put(acct.secret("instagram"), rec)
        except net.HTTPError:
            pass
    return rec["access_token"]


def account() -> dict:
    """The professional account the stored token belongs to."""
    r = net.get(f"{GRAPH}/{VER}/me", params={"fields": "user_id,username,account_type,profile_picture_url,name",
                                             "access_token": token()})
    return {"id": str(r.get("user_id") or r.get("id")), "username": r.get("username"), "name": r.get("name"),
            "account_type": r.get("account_type"), "picture": r.get("profile_picture_url")}


def publishing_limit(ig_id: str) -> dict:
    r = net.get(f"{GRAPH}/{VER}/{ig_id}/content_publishing_limit", params={"fields": "config,quota_usage",
                                                                           "access_token": token()})
    d = (r.get("data") or [{}])[0]
    return {"used": d.get("quota_usage"), "total": (d.get("config") or {}).get("quota_total")}


def create_container(ig_id: str, caption: str, cover_offset_ms: int | None = None) -> dict:
    params = {"media_type": "REELS", "upload_type": "resumable", "caption": caption, "share_to_feed": "true",
              "access_token": token()}
    if cover_offset_ms is not None:
        params["thumb_offset"] = str(int(cover_offset_ms))
    r = net.post(f"{GRAPH}/{VER}/{ig_id}/media", data=params)
    return {"id": r["id"], "uri": r.get("uri") or f"{RUPLOAD}/{VER}/{r['id']}"}


def upload(container: dict, path: Path) -> None:
    size = Path(path).stat().st_size
    with open(path, "rb") as f:
        data = f.read()
    r = net.request("POST", container["uri"], data=data, timeout=600,
                    headers={"Authorization": f"OAuth {token()}", "offset": "0", "file_size": str(size),
                             "Content-Type": "application/octet-stream"})
    if r.get("success") is False:
        raise RuntimeError(f"Instagram upload refused: {net.scrub(str(r))[:200]}")


def container_status(cid: str) -> dict:
    r = net.get(f"{GRAPH}/{VER}/{cid}", params={"fields": "status_code,status", "access_token": token()})
    return {"code": r.get("status_code"), "detail": r.get("status")}


def wait_ready(cid: str, timeout: float = 900, every: float = 10) -> dict:
    t0 = time.time()
    while True:
        st = container_status(cid)
        if st["code"] in ("FINISHED", "PUBLISHED", "ERROR", "EXPIRED"):
            return st
        if time.time() - t0 > timeout:
            return {"code": "TIMEOUT", "detail": st}
        time.sleep(every)


def publish(ig_id: str, cid: str) -> str:
    r = net.post(f"{GRAPH}/{VER}/{ig_id}/media_publish", data={"creation_id": cid, "access_token": token()})
    return r["id"]


def media(media_id: str) -> dict:
    r = net.get(f"{GRAPH}/{VER}/{media_id}", params={"fields": "id,permalink,shortcode,timestamp,caption,media_type,media_product_type",
                                                     "access_token": token()})
    return r


def find_by_caption(ig_id: str, caption: str, limit: int = 25) -> str | None:
    """A recent post with exactly this caption (duplicate guard after an ambiguous failure)."""
    r = net.get(f"{GRAPH}/{VER}/{ig_id}/media", params={"fields": "id,caption", "limit": limit, "access_token": token()})
    for m in r.get("data", []):
        if (m.get("caption") or "").strip() == caption.strip():
            return m["id"]
    return None


def stats(media_id: str) -> dict:
    out = {}
    for metric in ("views", "reach", "likes", "comments", "shares", "saved", "ig_reels_avg_watch_time",
                   "total_interactions"):
        try:
            r = net.get(f"{GRAPH}/{VER}/{media_id}/insights", params={"metric": metric, "access_token": token()})
            v = (r.get("data") or [{}])[0].get("values", [{}])[0].get("value")
            out[metric] = v
        except net.HTTPError:
            out[metric] = None
    return {"views": out.get("views"), "likes": out.get("likes"), "comments": out.get("comments"),
            "shares": out.get("shares"), "saves": out.get("saved"),
            "avg_view_sec": (out["ig_reels_avg_watch_time"] / 1000) if out.get("ig_reels_avg_watch_time") else None,
            "reach": out.get("reach"), "geo": None}
