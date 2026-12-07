"""Content Rewards campaigns as configuration: one JSON file per campaign in campaigns/.

Add a creator or campaign by copying campaigns/_example.json to campaigns/<id>.json; no code
changes. A campaign is worked on only while it is *eligible*:

  - enabled, and permission to clip its sources is confirmed with quoted evidence,
  - creators from your country may join (creator_eligibility confirmed),
  - not expired, budget not exhausted, rules page not saying it closed.

When any of that cannot be confirmed the campaign is skipped for processing and publishing, and
the dashboard says why. `priority()` orders eligible campaigns: open to Indian creators, worldwide
audiences, low minimums and the engagement your posts actually got on it so far.

    python -m clipper.campaigns            list campaigns with eligibility and priority
    python -m clipper.campaigns check ID   full check of one campaign (re-reads its rules page)
"""
from __future__ import annotations

import argparse
import copy
import json
import math
import os
import sys
from datetime import date, datetime
from pathlib import Path

from .util import TOOL_DIR

DIR = Path(os.environ["CLIPPER_CAMPAIGNS_DIR"]) if os.environ.get("CLIPPER_CAMPAIGNS_DIR") else TOOL_DIR / "campaigns"
MY_COUNTRY = "IN"
PLATFORMS = ("kick", "youtube", "twitch", "gdrive", "direct", "library")
REQUIRED = ("id", "name", "creator", "permission", "creator_eligibility", "sources", "approved_sources",
            "payout", "audience", "caption", "duration")


# per-campaign selection settings a campaign file may set (e.g. gameplay creators who are rarely on camera)
AUDIO_KEYS = ("music_enabled", "sfx_enabled")
HIGHLIGHT_KEYS = ("min_face_presence", "min_score", "max_overlap")


class CampaignError(Exception):
    pass


def _validate(c: dict, path: Path) -> list[str]:
    errs = [f"missing '{k}'" for k in REQUIRED if k not in c]
    if errs:
        return errs
    if c["id"] != path.stem:
        errs.append(f"id '{c['id']}' must match the file name '{path.stem}'")
    for s in c["sources"]:
        if s.get("platform") not in PLATFORMS:
            errs.append(f"unknown source platform {s.get('platform')!r} (use one of {', '.join(PLATFORMS)})")
    p = c["payout"]
    for k in ("rate_per_1k_usd", "min_payout_usd", "max_payout_usd", "min_views"):
        if p.get(k) is not None and (not isinstance(p[k], (int, float)) or p[k] < 0):
            errs.append(f"payout.{k} must be a number >= 0")
    d = c["duration"]
    if not (isinstance(d.get("min"), (int, float)) and isinstance(d.get("max"), (int, float)) and 5 <= d["min"] < d["max"] <= 180):
        errs.append("duration needs min < max, between 5 and 180 seconds")
    if not c["caption"].get("required_hashtags"):
        errs.append("caption.required_hashtags is empty")
    if c.get("expires"):
        try:
            date.fromisoformat(c["expires"])
        except ValueError:
            errs.append("expires must be YYYY-MM-DD")
    wm = c.get("watermark")
    if wm and not (TOOL_DIR / wm.get("file", "")).exists() and not Path(str(wm.get("file", ""))).expanduser().exists():
        errs.append(f"watermark file not found: {wm.get('file')}")
    return errs


def load_all(folder: Path | None = None) -> dict[str, dict]:
    folder = folder or DIR
    out = {}
    for p in sorted(folder.glob("*.json")):
        if p.name.startswith("_") or p.name == "accounts.json":
            continue
        try:
            c = json.loads(p.read_text())
        except ValueError as e:
            raise CampaignError(f"{p.name}: not valid JSON ({e})") from None
        errs = _validate(c, p)
        if errs:
            raise CampaignError(f"{p.name}: " + "; ".join(errs))
        c["_file"] = str(p)
        out[c["id"]] = c
    return out


def get(cid: str, folder: Path | None = None) -> dict:
    allc = load_all(folder)
    if cid not in allc:
        raise CampaignError(f"no campaign '{cid}' in {folder or DIR}")
    return allc[cid]


# ------------------------------------------------------------------ eligibility

def eligibility(c: dict, today: date | None = None, rules_snapshot: dict | None = None,
                country: str = MY_COUNTRY) -> dict:
    """{'process': bool, 'publish': bool, 'reasons': [...blocking], 'warnings': [...]}"""
    today = today or date.today()
    why, warn = [], []
    if not c.get("enabled", True):
        why.append("campaign is disabled in its config file")
    perm = c.get("permission") or {}
    if not perm.get("confirmed") or not (perm.get("evidence") or "").strip():
        why.append("permission to clip its sources is not confirmed (permission.confirmed + quoted evidence)")
    ce = c.get("creator_eligibility") or {}
    countries = [x.upper() for x in ce.get("countries") or []]
    if not ce.get("confirmed"):
        why.append("creator-country eligibility is not confirmed")
    elif not ("WORLDWIDE" in countries or country.upper() in countries):
        why.append(f"creators from {country} are not eligible ({', '.join(countries) or 'no countries listed'})")
    if c.get("expires"):
        left = (date.fromisoformat(c["expires"]) - today).days
        if left < 0:
            why.append(f"campaign expired on {c['expires']}")
        elif left <= 2:
            warn.append(f"campaign ends in {left} day(s)")
    else:
        warn.append("no expiry date configured")
    b = c.get("budget") or {}
    if b.get("remaining_usd") is not None and b["remaining_usd"] <= 0:
        why.append("campaign budget is used up")
    elif b.get("remaining_usd") is None:
        warn.append("remaining budget unknown")
    rs = rules_snapshot or {}
    terms = rs.get("terms") or {}
    if terms.get("closed"):
        why.append("its rules page says the campaign is closed or out of budget")
    if rs.get("assisted_restricted"):
        why.append("its rules page restricts AI-assisted editing")
    if rs and not rs.get("fetched") and not terms:
        warn.append("rules page could not be read")
    if not any(s.get("enabled", True) for s in c.get("sources") or []):
        why.append("no enabled sources")
    ok = not why
    return {"process": ok, "publish": ok, "reasons": why, "warnings": warn}


def priority(c: dict, learned: dict | None = None) -> float:
    """Higher first. Open to you + worldwide audience + low minimums + proven engagement."""
    p, a = c.get("payout") or {}, c.get("audience") or {}
    s = 0.0
    countries = [x.upper() for x in (c.get("creator_eligibility") or {}).get("countries") or []]
    s += 25 if MY_COUNTRY in countries else 20 if "WORLDWIDE" in countries else 0
    s += 20 if a.get("worldwide") else 10 * min(1.0, len(a.get("eligible_countries") or []) / 5)
    mv = p.get("min_views")
    s += 15 * (1 - min(mv, 20000) / 20000) if mv is not None else 5
    mp = p.get("min_payout_usd")
    s += 10 * (1 - min(mp, 20) / 20) if mp is not None else 3
    rate = p.get("rate_per_1k_usd")
    s += 15 * min(1.0, rate / 2.0) if rate else 0
    perf = (learned or {}).get(c["id"])
    if perf and perf.get("n", 0) >= 3:  # only real numbers, and only once there are a few posts
        s += 15 * min(1.0, perf["mean_log_views"] / 5.0)
    b = c.get("budget") or {}
    if b.get("remaining_usd") is not None and b.get("total_usd"):
        if b["remaining_usd"] / b["total_usd"] < 0.1:
            s -= 15
    if c.get("expires"):
        if (date.fromisoformat(c["expires"]) - date.today()).days <= 2:
            s -= 10
    return round(s, 1)


def ranked(learned: dict | None = None, rules: dict | None = None, folder: Path | None = None) -> list[dict]:
    out = []
    for c in load_all(folder).values():
        e = eligibility(c, rules_snapshot=(rules or {}).get(c["id"]))
        out.append({**c, "_eligibility": e, "_priority": priority(c, learned)})
    return sorted(out, key=lambda c: (not c["_eligibility"]["process"], -c["_priority"]))


# ------------------------------------------------------------------ per-campaign settings

def overlay(cfg: dict, c: dict) -> dict:
    """The pipeline config with this campaign's sources, captions, durations and watermark."""
    out = copy.deepcopy(cfg)
    out["authorized_sources"] = {**out.get("authorized_sources", {}), **c["approved_sources"]}
    cap = c["caption"]
    out["caption"] = {**out.get("caption", {}), "credit": cap.get("credit") or c["creator"].get("credit"),
                      "disclosure": cap.get("disclosure") or out["caption"].get("disclosure"),
                      "required_hashtag": cap["required_hashtags"][0],
                      "extra_required_hashtags": cap["required_hashtags"][1:]}
    allowed = {k: v for k, v in (c.get("highlights") or {}).items() if k in HIGHLIGHT_KEYS}
    out["highlights"] = {**out["highlights"], **allowed, "min_duration": c["duration"]["min"],
                         "max_duration": c["duration"]["max"]}
    if c.get("edit"):  # e.g. {"no_face_layout": "motion_crop"} for gameplay creators
        out["edit"] = {**out["edit"], **c["edit"]}
    if c.get("audio"):  # e.g. {"music_enabled": false} when the game audio is the moment
        out["audio"] = {**out["audio"], **{k: v for k, v in c["audio"].items() if k in AUDIO_KEYS}}
    out["campaign"] = {k: v for k, v in c.items() if not k.startswith("_")}
    return out


def rules_key(c: dict) -> str:
    return "_campaign_rules" if c["id"] == "tjr" else f"_rules_{c['id']}"


def estimate_usd(c: dict, views: int | None) -> float | None:
    """Upper-bound earning for one post: nothing below the view minimum; capped at the max."""
    p = c.get("payout") or {}
    rate = p.get("rate_per_1k_usd")
    if rate is None or views is None:
        return None
    if p.get("min_views") and views < p["min_views"]:
        return 0.0
    est = views / 1000 * rate
    if p.get("max_payout_usd"):
        est = min(est, p["max_payout_usd"])
    return round(est, 2)


def min_payout_progress(c: dict, estimated_usd: float) -> dict:
    mp = (c.get("payout") or {}).get("min_payout_usd")
    if not mp:
        return {"min_payout_usd": None, "progress": None}
    return {"min_payout_usd": mp, "progress": round(min(1.0, estimated_usd / mp), 3)}


# ------------------------------------------------------------------ CLI

def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", nargs="?", default="list", choices=["list", "check"])
    ap.add_argument("id", nargs="?")
    a = ap.parse_args(argv)
    try:
        rows = ranked()
    except CampaignError as e:
        print(f"Campaign config error: {e}")
        return 2
    if a.command == "check":
        from . import rules
        from .util import load_config, output_root
        c = get(a.id)
        root = output_root(load_config())
        snap = rules.check(root, url=c.get("rules_url"), key=rules_key(c)) if c.get("rules_url") else {}
        e = eligibility(c, rules_snapshot=snap)
        print(json.dumps({"id": c["id"], "eligibility": e, "priority": priority(c),
                          "rules_page": {k: snap.get(k) for k in ("fetched", "changed", "terms", "error")}}, indent=1))
        return 0 if e["process"] else 1
    for c in rows:
        e = c["_eligibility"]
        state = "ELIGIBLE" if e["process"] else "BLOCKED"
        print(f"{c['id']:<14} {state:<9} priority {c['_priority']:>5}  {c['name']}")
        for r in e["reasons"]:
            print(f"    - blocked: {r}")
        for w in e["warnings"]:
            print(f"    - note: {w}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
