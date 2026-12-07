"""YouTube Shorts via the official YouTube Data API v3 and YouTube Analytics API (stdlib only).

One-time: you create an OAuth client ("Desktop app") in your own Google Cloud project, then
`./vault.sh connect youtube` opens Google's consent page in your browser, where you pick the Google
account that owns the clipping channel. Tokens go to the Keychain.

Important platform rule: videos uploaded through an API project that has not passed Google's API
compliance audit are locked to PRIVATE. `verify()` reads the real status after every upload; a
locked video is reported, never counted as published.
"""
from __future__ import annotations

import base64
import hashlib
import json
import os
import secrets as pysecrets
import time
import urllib.parse
from pathlib import Path

from . import acct, net, secrets

AUTH = os.environ.get("TJR_YT_AUTH", "https://accounts.google.com/o/oauth2/v2/auth")
TOKEN = os.environ.get("TJR_YT_TOKEN", "https://oauth2.googleapis.com/token")
API = os.environ.get("TJR_YT_API", "https://www.googleapis.com/youtube/v3")
UPLOAD = os.environ.get("TJR_YT_UPLOAD", "https://www.googleapis.com/upload/youtube/v3/videos")
ANALYTICS = os.environ.get("TJR_YT_ANALYTICS", "https://youtubeanalytics.googleapis.com/v2/reports")
SCOPES = ["https://www.googleapis.com/auth/youtube.upload", "https://www.googleapis.com/auth/youtube.readonly",
          "https://www.googleapis.com/auth/yt-analytics.readonly"]
KEY = "youtube_oauth"
COST = {"insert": 1600, "list": 1, "analytics": 0}  # conservative; daily default quota is 10,000 units


class AuthError(Exception):
    pass


# ------------------------------------------------------------------ OAuth (installed app + PKCE)

def pkce() -> tuple[str, str]:
    verifier = base64.urlsafe_b64encode(pysecrets.token_bytes(48)).rstrip(b"=").decode()
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()
    return verifier, challenge


def auth_url(client_id: str, redirect: str, challenge: str, state: str) -> str:
    return AUTH + "?" + urllib.parse.urlencode({
        "client_id": client_id, "redirect_uri": redirect, "response_type": "code", "scope": " ".join(SCOPES),
        "access_type": "offline", "prompt": "select_account consent", "code_challenge": challenge,
        "code_challenge_method": "S256", "state": state, "include_granted_scopes": "true"})


def exchange(client: dict, code: str, redirect: str, verifier: str) -> dict:
    tok = net.post(TOKEN, data={"code": code, "client_id": client["client_id"], "client_secret": client["client_secret"],
                                "redirect_uri": redirect, "grant_type": "authorization_code", "code_verifier": verifier})
    if "refresh_token" not in tok:
        raise AuthError("Google returned no refresh token; remove the app's access at myaccount.google.com/permissions and connect again.")
    rec = {"client_id": client["client_id"], "client_secret": client["client_secret"],
           "refresh_token": tok["refresh_token"], "access_token": tok["access_token"],
           "expires_at": time.time() + int(tok.get("expires_in", 3600)) - 60, "scope": tok.get("scope", "")}
    secrets.put(acct.secret("youtube"), rec)
    return rec


def token() -> str:
    rec = secrets.get(acct.secret("youtube"))
    if not rec:
        raise AuthError("YouTube is not connected. Run ./vault.sh connect youtube")
    if rec.get("access_token") and rec.get("expires_at", 0) > time.time():
        return rec["access_token"]
    try:
        tok = net.post(TOKEN, data={"client_id": rec["client_id"], "client_secret": rec["client_secret"],
                                    "refresh_token": rec["refresh_token"], "grant_type": "refresh_token"})
    except net.HTTPError as e:
        raise AuthError(f"YouTube token refresh failed ({e.status}); reconnect with ./vault.sh connect youtube") from None
    rec.update(access_token=tok["access_token"], expires_at=time.time() + int(tok.get("expires_in", 3600)) - 60)
    secrets.put(acct.secret("youtube"), rec)
    return rec["access_token"]


def _h() -> dict:
    return {"Authorization": f"Bearer {token()}"}


# ------------------------------------------------------------------ account

def channel() -> dict:
    """The channel the stored token belongs to (what uploads would go to)."""
    r = net.get(f"{API}/channels", params={"part": "snippet,contentDetails,status", "mine": "true"}, headers=_h())
    items = r.get("items") or []
    if not items:
        raise AuthError("That Google account has no YouTube channel.")
    c = items[0]
    sn = c["snippet"]
    return {"id": c["id"], "title": sn.get("title"), "handle": sn.get("customUrl"),
            "thumbnail": ((sn.get("thumbnails") or {}).get("default") or {}).get("url"),
            "uploads": c.get("contentDetails", {}).get("relatedPlaylists", {}).get("uploads"),
            "long_uploads": (c.get("status") or {}).get("longUploadsStatus")}


# ------------------------------------------------------------------ upload

def body(meta: dict) -> dict:
    return {
        "snippet": {"title": meta["title"][:100], "description": meta["description"][:4900],
                    "tags": meta.get("tags", [])[:30], "categoryId": meta.get("category_id", "24"),
                    "defaultLanguage": "en", "defaultAudioLanguage": "en"},
        "status": {"privacyStatus": meta.get("privacy", "public"), "selfDeclaredMadeForKids": False,
                   "embeddable": True, "license": "youtube", "containsSyntheticMedia": False},
        "paidProductPlacementDetails": {"hasPaidProductPlacement": bool(meta.get("paid_promotion", True))},
    }


def start_upload(path: Path, meta: dict) -> str:
    """Open a resumable session; returns its URI (persist it before sending bytes)."""
    size = Path(path).stat().st_size
    resp = net.request("POST", UPLOAD, params={"uploadType": "resumable",
                                               "part": "snippet,status,paidProductPlacementDetails"},
                       json_body=body(meta), raw=True,
                       headers={**_h(), "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(size)})
    uri = resp.headers.get("Location")
    if not uri:
        raise RuntimeError("YouTube did not return an upload session")
    return uri


def resume_upload(uri: str, path: Path, chunk: int = 8 << 20) -> str:
    """Send (or finish sending) the file to a resumable session. Returns the video id."""
    size = Path(path).stat().st_size
    offset = upload_offset(uri, size)
    if isinstance(offset, str):
        return offset  # already complete
    with open(path, "rb") as f:
        while True:
            f.seek(offset)
            data = f.read(chunk)
            end = offset + len(data) - 1
            try:
                r = net.request("PUT", uri, data=data, headers={**_h(), "Content-Length": str(len(data)),
                                                                "Content-Range": f"bytes {offset}-{end}/{size}"})
                return r["id"]
            except net.HTTPError as e:
                if e.status != 308:
                    raise
            nxt = upload_offset(uri, size)
            if isinstance(nxt, str):
                return nxt
            offset = nxt


def upload_offset(uri: str, size: int):
    """Bytes the server already has (int), or the video id (str) if the upload is complete."""
    try:
        r = net.request("PUT", uri, data=b"", headers={**_h(), "Content-Range": f"bytes */{size}", "Content-Length": "0"})
        return r.get("id") or 0
    except net.HTTPError as e:
        if e.status == 308:
            rng = e.headers.get("Range") or e.headers.get("range")
            return _range_end(rng) if rng else 0
        if e.status == 404:
            raise RuntimeError("YouTube upload session expired") from None
        raise


def _range_end(rng: str) -> int:
    try:
        return int(rng.split("-")[-1]) + 1
    except ValueError:
        return 0


def verify(video_id: str) -> dict:
    r = net.get(f"{API}/videos", params={"part": "status,processingDetails,snippet", "id": video_id}, headers=_h())
    items = r.get("items") or []
    if not items:
        return {"exists": False}
    st = items[0].get("status", {})
    pr = items[0].get("processingDetails", {})
    return {"exists": True, "privacy": st.get("privacyStatus"), "upload": st.get("uploadStatus"),
            "rejection": st.get("rejectionReason") or st.get("failureReason"),
            "processing": pr.get("processingStatus"), "public": st.get("privacyStatus") == "public"
            and st.get("uploadStatus") in ("processed", "uploaded"),
            "url": f"https://www.youtube.com/shorts/{video_id}"}


def find_by_marker(marker: str, uploads_playlist: str | None = None, limit: int = 25) -> str | None:
    """A recent upload carrying our private tag (duplicate guard after an ambiguous failure)."""
    pl = uploads_playlist or channel()["uploads"]
    r = net.get(f"{API}/playlistItems", params={"part": "contentDetails", "playlistId": pl, "maxResults": limit},
                headers=_h())
    ids = [i["contentDetails"]["videoId"] for i in r.get("items", [])]
    if not ids:
        return None
    v = net.get(f"{API}/videos", params={"part": "snippet", "id": ",".join(ids)}, headers=_h())
    for it in v.get("items", []):
        if marker in (it["snippet"].get("tags") or []):
            return it["id"]
    return None


# ------------------------------------------------------------------ analytics

def stats(video_id: str, start: str, end: str) -> dict:
    """Per-video totals and country split from the YouTube Analytics API."""
    h = _h()
    base = {"ids": "channel==MINE", "startDate": start, "endDate": end, "filters": f"video=={video_id}"}
    m = net.get(ANALYTICS, params={**base, "metrics": "views,engagedViews,likes,comments,shares,averageViewDuration,"
                                                      "averageViewPercentage,subscribersGained"}, headers=h)
    if m.get("rows") is None:  # engagedViews not available on every channel: retry without it
        m = net.get(ANALYTICS, params={**base, "metrics": "views,likes,comments,shares,averageViewDuration,"
                                                          "averageViewPercentage,subscribersGained"}, headers=h)
    cols = [c["name"] for c in m.get("columnHeaders", [])]
    row = dict(zip(cols, (m.get("rows") or [[None] * len(cols)])[0]))
    g = net.get(ANALYTICS, params={**base, "metrics": "views", "dimensions": "country", "sort": "-views",
                                   "maxResults": 25}, headers=h)
    geo = {r[0]: r[1] for r in g.get("rows") or []}
    return {"views": row.get("views"), "engaged_views": row.get("engagedViews"), "likes": row.get("likes"),
            "comments": row.get("comments"), "shares": row.get("shares"),
            "avg_view_sec": row.get("averageViewDuration"), "avg_view_pct": row.get("averageViewPercentage"),
            "subs_gained": row.get("subscribersGained"), "geo": geo}


def save_client(path: Path) -> dict:
    """Read the client_secret JSON downloaded from Google Cloud (Desktop app)."""
    d = json.loads(Path(path).read_text())
    c = d.get("installed") or d.get("web") or d
    if not c.get("client_id") or not c.get("client_secret"):
        raise AuthError("That file isn't a Google OAuth client (need client_id and client_secret).")
    return {"client_id": c["client_id"], "client_secret": c["client_secret"]}
