"""Small HTTP helpers on the standard library (no extra packages). Errors carry the status code and
a short body excerpt with any token-looking values removed."""
from __future__ import annotations

import json
import re
import urllib.error
import urllib.parse
import urllib.request

UA = "TJRVault/1.0"


class HTTPError(Exception):
    def __init__(self, status: int, body: str, url: str, headers=None):
        self.status, self.body, self.url, self.headers = status, body, url, headers or {}
        super().__init__(f"HTTP {status} from {urllib.parse.urlsplit(url).netloc}: {scrub(body)[:300]}")


def scrub(s: str) -> str:
    s = re.sub(r"(access_token|refresh_token|client_secret|code)=[^&\s\"]+", r"\1=***", s or "")
    return re.sub(r"\"(access_token|refresh_token|client_secret)\"\s*:\s*\"[^\"]+\"", r'"\1":"***"', s)


def request(method: str, url: str, *, params: dict | None = None, data: bytes | dict | None = None,
            json_body=None, headers: dict | None = None, timeout: float = 60, raw: bool = False):
    if params:
        url += ("&" if "?" in url else "?") + urllib.parse.urlencode(params)
    h = {"User-Agent": UA, **(headers or {})}
    body = None
    if json_body is not None:
        body = json.dumps(json_body).encode(); h.setdefault("Content-Type", "application/json; charset=UTF-8")
    elif isinstance(data, dict):
        body = urllib.parse.urlencode(data).encode(); h.setdefault("Content-Type", "application/x-www-form-urlencoded")
    elif data is not None:
        body = data
    req = urllib.request.Request(url, data=body, headers=h, method=method)
    try:
        resp = urllib.request.urlopen(req, timeout=timeout)
    except urllib.error.HTTPError as e:
        raise HTTPError(e.code, e.read().decode(errors="ignore"), url, dict(e.headers or {})) from None
    if raw:
        return resp
    txt = resp.read().decode(errors="ignore")
    try:
        return json.loads(txt) if txt else {}
    except ValueError:
        return {"_text": txt}


def get(url: str, **kw):
    return request("GET", url, **kw)


def post(url: str, **kw):
    return request("POST", url, **kw)
