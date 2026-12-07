"""Shared pieces for source adapters: the item record, HTTP with retries/rate limits, quota ledger.

Adapters only *discover* (official APIs / public listings) and *resolve media* from access the
campaign or creator authorised. They never bypass DRM, logins, paywalls or bot checks; a refusal
is reported, not worked around.
"""
from __future__ import annotations

import hashlib
import json
import random
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import asdict, dataclass, field
from pathlib import Path

UA = "TJRVault-clipper/2.0"


class AdapterError(Exception):
    """A source could not be read (with a reason a person can act on)."""


class NeedsCredentials(AdapterError):
    pass


@dataclass
class Media:
    """How to read the footage. `headers` carry credentials and are never stored or logged."""
    kind: str                      # "stream" (ffmpeg reads url), "file" (local path), "downloader" (existing yt-dlp path)
    url: str
    headers: dict = field(default_factory=dict)
    expires_at: float | None = None
    evidence: str = ""

    def public(self) -> dict:
        u = scrub(self.url)
        return {"kind": self.kind, "url": u, "has_auth": bool(self.headers), "evidence": self.evidence}


@dataclass
class SourceItem:
    campaign_id: str
    platform: str
    source_key: str                 # e.g. "youtube:@TJRTrades"
    item_id: str                    # platform id (video id, clip id, Drive file id, url hash)
    title: str
    url: str                        # page URL (or file path) shown to you
    published_at: str | None = None # ISO 8601 UTC
    duration: float | None = None   # seconds
    kind: str = "video"             # vod | video | clip | file
    stats: dict = field(default_factory=dict)       # views/likes/comments the platform reports
    hints: list = field(default_factory=list)       # [{"t": seconds, "weight": 0..1, "why": "..."}]
    media_status: str = "unresolved"                # ready | needs_authorised_media | discovery_only | daily_pipeline
    note: str = ""
    extra: dict = field(default_factory=dict)

    @property
    def uid(self) -> str:
        return f"{self.campaign_id}:{self.platform}:{self.item_id}"

    def to_row(self) -> dict:
        d = asdict(self)
        d["uid"] = self.uid
        return d


def url_id(url: str) -> str:
    return hashlib.sha1(url.encode()).hexdigest()[:16]


def scrub(s: str) -> str:
    """Remove API keys / tokens from URLs and messages before they are logged or stored."""
    s = re.sub(r"([?&](key|access_token|token|sig|signature|client_secret|X-Amz-Signature|Expires)=)[^&\s\"']+",
               r"\1***", s or "", flags=re.I)
    return re.sub(r"(Bearer\s+)[A-Za-z0-9._\-]+", r"\1***", s)


class Ledger:
    """Per-day API usage (e.g. YouTube quota units), persisted as JSON so restarts keep counting."""

    def __init__(self, path: Path | None, limits: dict | None = None):
        self.path = Path(path) if path else None
        self.limits = limits or {}
        self.data = json.loads(self.path.read_text()) if self.path and self.path.exists() else {}

    def _day(self, api: str) -> str:
        # YouTube's quota resets at midnight Pacific time
        off = -8 * 3600 if api == "youtube" else 0
        return time.strftime("%Y-%m-%d", time.gmtime(time.time() + off))

    def used(self, api: str) -> int:
        return int(self.data.get(api, {}).get(self._day(api), 0))

    def spend(self, api: str, units: int) -> None:
        lim = self.limits.get(api)
        if lim is not None and self.used(api) + units > lim:
            raise AdapterError(f"{api} daily quota budget reached ({self.used(api)}/{lim} units); try after the reset")
        d = self.data.setdefault(api, {})
        day = self._day(api)
        d[day] = int(d.get(day, 0)) + units
        for k in sorted(d)[:-3]:
            d.pop(k, None)
        if self.path:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self.path.write_text(json.dumps(self.data))


def http_json(url: str, params: dict | None = None, headers: dict | None = None, retries: int = 4,
              timeout: float = 30, method: str = "GET", data: dict | None = None, opener=None) -> tuple[dict, dict]:
    """GET/POST JSON with retries on 429/5xx/network errors (exponential backoff + jitter, honouring
    Retry-After and Twitch's Ratelimit-Reset). Returns (json, response headers)."""
    if params:
        url += ("&" if "?" in url else "?") + urllib.parse.urlencode(params, doseq=True)
    body = urllib.parse.urlencode(data).encode() if data else None
    h = {"User-Agent": UA, "Accept": "application/json", **(headers or {})}
    if body:
        h["Content-Type"] = "application/x-www-form-urlencoded"
    open_ = opener or urllib.request.urlopen
    last = None
    for attempt in range(retries + 1):
        req = urllib.request.Request(url, data=body, headers=h, method=method)
        try:
            with open_(req, timeout=timeout) as r:
                txt = r.read().decode("utf-8", "ignore")
                return (json.loads(txt) if txt else {}), dict(r.headers or {})
        except urllib.error.HTTPError as e:
            txt = e.read().decode("utf-8", "ignore") if hasattr(e, "read") else ""
            hdr = dict(e.headers or {})
            if e.code in (401, 403) and attempt == 0 and "quota" not in txt.lower() and "rateLimit" not in txt:
                raise AdapterError(f"HTTP {e.code} from {urllib.parse.urlsplit(url).netloc}: "
                                   f"{scrub(_api_message(txt))[:200]}") from None
            if e.code in (429, 500, 502, 503, 504) or (e.code == 403 and "rateLimit" in txt):
                wait = _retry_after(hdr, attempt)
                last = AdapterError(f"HTTP {e.code} from {urllib.parse.urlsplit(url).netloc} (retried {attempt + 1}x)")
                if attempt < retries:
                    time.sleep(wait)
                    continue
                raise last from None
            raise AdapterError(f"HTTP {e.code} from {urllib.parse.urlsplit(url).netloc}: "
                               f"{scrub(_api_message(txt))[:200]}") from None
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            last = AdapterError(f"network error reaching {urllib.parse.urlsplit(url).netloc}: {scrub(str(e))[:120]}")
            if attempt < retries:
                time.sleep(_retry_after({}, attempt))
                continue
            raise last from None
    raise last or AdapterError("request failed")


def _retry_after(h: dict, attempt: int) -> float:
    lower = {k.lower(): v for k, v in h.items()}
    if lower.get("retry-after", "").isdigit():
        return min(60.0, float(lower["retry-after"]))
    reset = lower.get("ratelimit-reset")
    if reset and reset.isdigit():
        return max(0.5, min(60.0, int(reset) - time.time()))
    return min(30.0, (2 ** attempt) * 0.5 + random.random() * 0.5)


def _api_message(txt: str) -> str:
    try:
        j = json.loads(txt)
        e = j.get("error")
        if isinstance(e, dict):
            return e.get("message") or json.dumps(e)[:200]
        return j.get("message") or str(e or txt)[:200]
    except ValueError:
        return txt[:200]


def iso_duration(s: str | None) -> float | None:
    """ISO 8601 'PT1H2M3S' (YouTube) -> seconds."""
    if not s:
        return None
    m = re.match(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+(?:\.\d+)?)S)?$", s)
    if not m:
        return None
    d, h, mi, se = (float(x) if x else 0.0 for x in m.groups())
    return d * 86400 + h * 3600 + mi * 60 + se


def twitch_duration(s: str | None) -> float | None:
    """Twitch '3h8m33s' / '3m21s' -> seconds."""
    if not s:
        return None
    m = re.match(r"(?:(\d+)h)?(?:(\d+)m)?(?:(\d+)s)?$", s)
    if not m or not any(m.groups()):
        return None
    h, mi, se = (int(x) if x else 0 for x in m.groups())
    return h * 3600 + mi * 60 + se


TIMESTAMP = re.compile(r"(?<![\d:])(?:(\d{1,2}):)?(\d{1,2}):(\d{2})(?![\d:])")


def comment_timestamps(text: str) -> list[float]:
    """'12:34' / '1:02:03' mentioned in a comment -> seconds."""
    out = []
    for h, m, s in TIMESTAMP.findall(text or ""):
        if int(s) < 60 and (not h or int(m) < 60):
            out.append(int(h or 0) * 3600 + int(m) * 60 + int(s))
    return out
