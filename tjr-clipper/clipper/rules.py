"""Re-reads the campaign rules page on every run.

- Warns when the page changed since the last run, so you re-read it.
- If the page starts restricting AI tools/editing (beyond the existing ban on AI-*generated*
  content), the software-assisted steps are switched off automatically and the run falls back
  to manual mode.
"""
from __future__ import annotations

import hashlib
import html
import re
import time
import urllib.request
from pathlib import Path

from .util import read_json, write_json

RULES_URL = "https://reachclipping.com/TJR"
ASSIST_RESTRICTION = [
    r"\b(AI|A\.I\.|artificial intelligence)\b[^.]{0,60}\b(edit|editing|editor|tool|caption|subtitle|clipper|clipping|"
    r"transcri|auto)",
    r"\b(no|not|ban|banned|prohibit|forbidden)\b[^.]{0,30}\b(auto[- ]?clip|ai[- ]?clip|opus ?clip|automated)",
]


def _page_text(raw: str) -> str:
    raw = re.sub(r"(?is)<(script|style|noscript)[^>]*>.*?</\1>", " ", raw)
    raw = re.sub(r"(?s)<[^>]+>", " ", raw)
    return re.sub(r"\s+", " ", html.unescape(raw)).strip()


def terms(text: str) -> dict:
    """Payout terms and deadlines as the page states them right now (None when not found)."""
    def num(rx):
        m = re.search(rx, text, re.I)
        g = next((x for x in m.groups() if x), None) if m else None
        return float(g.replace(",", "")) if g else None
    t = {"rate_per_1k_usd": num(r"\$\s?(\d+(?:\.\d+)?)\s*(?:per|/)\s*1\s?k"),
         "min_views": num(r"(\d[\d,]*)\s*(?:-|\s)?view minimum|minimum[^.]{0,40}?(\d[\d,]*)\s*views"),
         "max_payout_usd": num(r"\$\s?(\d[\d,]*)\s*(?:max(?:imum)?)|max(?:imum)?[^.$]{0,30}\$\s?(\d[\d,]*)"),
         "min_payout_usd": num(r"\$\s?(\d+(?:\.\d+)?)\s*min(?:imum)?\b|min(?:imum)?[^.$]{0,30}\$\s?(\d+(?:\.\d+)?)"),
         "submit_within_minutes": num(r"within\s*(\d+)\s*minutes"),
         "platforms": sorted({p for p in ("TikTok", "Instagram", "YouTube") if re.search(p, text, re.I)}),
         "japanese_banned": bool(re.search(r"japanese", text, re.I)),
         "reposts_banned": bool(re.search(r"repost", text, re.I)),
         "closed": bool(re.search(r"\b(campaign (has )?(ended|closed|paused)|budget (is )?(exhausted|spent|depleted)|no longer accepting)\b", text, re.I))}
    if t["min_views"] is None:
        m = re.search(r"(\d[\d,]*)\s*(?:-|\s)?view", text, re.I)
        t["min_views"] = float(m.group(1).replace(",", "")) if m else None
    return t


def check(root: Path, url: str | None = None, key: str = "_campaign_rules") -> dict:
    """Re-read a campaign's rules page (TJR's by default). `key` names its snapshot file."""
    url = url or RULES_URL
    snap_path = root / "reports" / f"{key}.json"
    prev = read_json(snap_path) if snap_path.exists() else None
    res = {"url": url, "checked_at": time.strftime("%Y-%m-%d %H:%M"), "fetched": False,
           "changed": False, "ai_sentences": [], "assisted_restricted": False}
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (rules check)"})
        with urllib.request.urlopen(req, timeout=20) as r:
            text = _page_text(r.read().decode("utf-8", "ignore"))
        res["fetched"] = True
    except Exception as e:
        res["error"] = str(e)[:200]
        if prev:
            res.update({k: prev[k] for k in ("ai_sentences", "assisted_restricted", "terms") if k in prev})
            res["note"] = f"could not reach the rules page; using the copy from {prev.get('checked_at')}"
        return res
    digest = hashlib.sha256(text.encode()).hexdigest()
    sentences = re.split(r"(?<=[.!?])\s+", text)
    res["ai_sentences"] = [s.strip()[:240] for s in sentences if re.search(r"\b(AI|A\.I\.|artificial intelligence)\b", s)]
    res["assisted_restricted"] = any(
        re.search(p, s, re.I) for s in res["ai_sentences"] + sentences for p in ASSIST_RESTRICTION
        if "generated" not in s.lower() or re.search(r"edit|tool|caption|subtitle|transcri", s, re.I))
    res["changed"] = bool(prev and prev.get("hash") != digest)
    res["terms"] = terms(text)
    write_json(snap_path, {**res, "hash": digest})
    return res
