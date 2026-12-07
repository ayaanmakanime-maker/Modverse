"""Publishing accounts: which channel/account a post goes to, and where its credentials live.

The registry is campaigns/accounts.json (no secrets in it). The account with key "default" is the
connection you already made with `./vault.sh connect youtube|instagram`: its token and confirmed id
keep their original names (youtube_oauth / bound_youtube ...), so nothing you set up before changes.
Another account, e.g. key "gaming", keeps its token as "youtube_oauth:gaming" and its confirmed id
as "bound_youtube:gaming".

A clip is routed only to an enabled account whose `campaigns` list contains the clip's campaign,
and each account posts at most its own per-day limit. If an account lists `expected_id`, the live
token must belong to exactly that channel/account id or publishing stops.
"""
from __future__ import annotations

import contextlib
import contextvars
import json
import os
from pathlib import Path

from ..util import TOOL_DIR

FILE = (Path(os.environ["CLIPPER_CAMPAIGNS_DIR"]) if os.environ.get("CLIPPER_CAMPAIGNS_DIR")
        else TOOL_DIR / "campaigns") / "accounts.json"
DEFAULT = "default"
PLATFORMS = ("youtube", "instagram")
_active: contextvars.ContextVar[str] = contextvars.ContextVar("vault_account", default=DEFAULT)


class AccountError(Exception):
    pass


def active() -> str:
    return _active.get()


@contextlib.contextmanager
def use(key: str | None):
    """Every token read/write inside this block uses account `key`."""
    tok = _active.set(key or DEFAULT)
    try:
        yield
    finally:
        _active.reset(tok)


def _suffix(key: str | None) -> str:
    key = key or DEFAULT
    return "" if key == DEFAULT else f":{key}"


def secret(platform: str, key: str | None = None) -> str:
    """Name of the stored token for `platform` on account `key` (default: the active account)."""
    return f"{platform}_oauth{_suffix(key if key is not None else active())}"


def bound(platform: str, key: str | None = None) -> str:
    return f"bound_{platform}{_suffix(key if key is not None else active())}"


def tested(platform: str, key: str | None = None) -> str:
    return f"tested_{platform}{_suffix(key if key is not None else active())}"


def cr_setting(campaign_id: str | None) -> str:
    """Where the Content Rewards join confirmation for a campaign is kept (TJR keeps its old name)."""
    cid = campaign_id or "tjr"
    return "content_rewards" if cid == "tjr" else f"content_rewards:{cid}"


def registry(path: Path | None = None) -> list[dict]:
    """All accounts from accounts.json; the two default accounts exist even without the file."""
    p = Path(path) if path else FILE
    rows = json.loads(p.read_text()).get("accounts", []) if p.exists() else []
    seen, out = set(), []
    for r in rows:
        if r.get("platform") not in PLATFORMS:
            raise AccountError(f"accounts.json: unknown platform {r.get('platform')!r}")
        k = (r["platform"], r.get("key") or DEFAULT)
        if k in seen:
            raise AccountError(f"accounts.json: {k[0]} account '{k[1]}' is listed twice")
        if not str(k[1]).replace("-", "").replace("_", "").isalnum():
            raise AccountError(f"accounts.json: account key '{k[1]}' may use only letters, digits, - and _")
        seen.add(k)
        per = r.get("per_day") or [3, 5]
        if not (isinstance(per, list) and len(per) == 2 and 1 <= per[0] <= per[1] <= 25):
            raise AccountError(f"accounts.json: {k[0]}/{k[1]} per_day must be [min, max] with 1 <= min <= max")
        out.append({"key": k[1], "platform": k[0], "campaigns": list(r.get("campaigns") or ["tjr"]),
                    "per_day": per, "enabled": r.get("enabled", True), "expected_id": r.get("expected_id"),
                    "label": r.get("label") or ("TJR Vault" if k[1] == DEFAULT else k[1])})
    for pf in PLATFORMS:
        if (pf, DEFAULT) not in seen:
            out.append({"key": DEFAULT, "platform": pf, "campaigns": ["tjr"], "per_day": [3, 5], "enabled": True,
                        "expected_id": None, "label": "TJR Vault"})
    return out


def get(platform: str, key: str | None, path: Path | None = None) -> dict | None:
    return next((a for a in registry(path) if a["platform"] == platform and a["key"] == (key or DEFAULT)), None)


def for_campaign(platform: str, campaign_id: str | None, path: Path | None = None) -> list[dict]:
    cid = campaign_id or "tjr"
    return [a for a in registry(path) if a["platform"] == platform and a["enabled"] and cid in a["campaigns"]]


def daily_cap(account: dict, target: int) -> int:
    """The configured clips_per_day, kept inside this account's [min, max]."""
    lo, hi = account["per_day"]
    return max(lo, min(hi, int(target)))
