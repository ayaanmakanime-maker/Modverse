"""Platform metadata for one clip: a YouTube Shorts title/description/tags and an Instagram caption.

Built only from the clip's own transcript, its fact-checked headline options (clipper.hooks) and the
source stream's title. Every set carries #TJR, the creator credit and the paid-clip disclosure, and
is checked to be unique against every clip already in the queue.
"""
from __future__ import annotations

import re
from difflib import SequenceMatcher

from .. import captions
from ..categories import LABELS

YT_TAGS = {
    "funny": ["trading funny", "trader reaction", "day trading live"],
    "financial_drama": ["trading loss", "day trading live", "futures trading"],
    "psychology": ["trading psychology", "trading mindset", "discipline"],
    "lifestyle_motivation": ["trader lifestyle", "motivation", "financial freedom"],
    "education": ["day trading for beginners", "futures trading", "trading strategy"],
}
IG_TAGS = {
    "funny": ["#daytrading", "#traderlife", "#tradinghumor"],
    "financial_drama": ["#daytrading", "#futurestrading", "#riskmanagement"],
    "psychology": ["#tradingpsychology", "#tradingmindset", "#discipline"],
    "lifestyle_motivation": ["#traderlife", "#motivation", "#financialfreedom"],
    "education": ["#daytrading", "#futurestrading", "#tradingstrategy"],
}
CONTEXT = {
    "funny": "TJR reacting live on stream.",
    "financial_drama": "A real moment from TJR's live trading stream.",
    "psychology": "TJR on the mental side of trading.",
    "lifestyle_motivation": "TJR on money, work and life.",
    "education": "TJR walks through his thinking on the chart.",
}
QUESTION = {
    "funny": "Ever had a trading day like this?",
    "financial_drama": "What would you have done here?",
    "psychology": "Do you agree with him?",
    "lifestyle_motivation": "Do you agree?",
    "education": "Would you take this trade?",
}


def _stream(title: str | None, date: str | None) -> str:
    if not title:
        return "From TJR's Kick stream" + (f" ({date})" if date else "") + "."
    t = title.strip()
    if t.isupper():
        t = t.title().replace("Tjr", "TJR").replace("F***", "F***")
    return f"From TJR's Kick stream “{t}”" + (f" ({date})" if date else "") + "."


def _sim(a: str, b: str) -> float:
    return SequenceMatcher(None, a.lower(), b.lower()).ratio()


def _pick_headline(clip: dict, taken: list[str]) -> str:
    # written titles first; a quote of his is a title only when nothing else fits
    hooks_ = clip.get("hooks") or []
    opts = [h["text"] for h in hooks_ if h.get("source") != "quote"] + \
        [h["text"] for h in hooks_ if h.get("source") == "quote"]
    if clip.get("headline"):
        opts.insert(0, clip["headline"])
    opts.append(f"TJR: {LABELS.get(clip.get('category') or '', 'live trading').lower()} moment")
    for o in opts:
        if all(_sim(o, t) < 0.85 for t in taken):
            return o
    return opts[0] + f" ({clip.get('source_date') or 'live'})"


def _campaign(cfg: dict) -> dict | None:
    """The campaign this clip belongs to, unless it is TJR's (whose wording stays as it was)."""
    c = cfg.get("campaign")
    return c if c and c.get("id") != "tjr" else None


def _required(cfg: dict) -> list[str]:
    cc = cfg["caption"]
    return [cc["required_hashtag"]] + list(cc.get("extra_required_hashtags") or [])


def build_generic(clip: dict, cfg: dict, existing: list[dict]) -> dict:
    """Metadata for another creator's campaign: its creator name, credit, disclosure and hashtags."""
    c, cc = cfg["campaign"], cfg["caption"]
    who = captions.creator_of(cfg)
    req = _required(cfg)
    others = [e for e in existing if e.get("id") != clip.get("id") and e.get("status") != "rejected"]
    suffix = " " + " ".join(req) + " #shorts"
    taken = [(e.get("yt_title") or "").replace(suffix, "") for e in others]
    hooks_ = clip.get("hooks") or []
    opts = ([clip["headline"]] if clip.get("headline") else []) + \
        [h["text"] for h in hooks_ if h.get("source") != "quote"] + [f"{who}: a moment from the stream"]
    head = next((o for o in opts if all(_sim(o, t) < 0.85 for t in taken)),
                opts[0] + f" ({clip.get('source_date') or 'live'})").strip("\u201c\u201d\"")
    title = head + suffix
    if len(title) > 100:
        title = head[:100 - len(suffix) - 1].rsplit(" ", 1)[0] + suffix
    q = captions._quote(clip.get("text") or "", [])
    quote = f"\u201c{q}\u201d" if q and _sim(q, head) < 0.85 else ""
    src = captions.source_line(clip.get("source_title"), who)
    disclosure = cc.get("disclosure") or f"Paid clipping content: I'm compensated through a {who} clipping campaign. #ad"
    if "#ad" not in disclosure.lower():
        disclosure += " #ad"
    pool = list(dict.fromkeys(((c.get("caption") or {}).get("hashtags") or []) + captions.GENERIC_TAGS))
    extra = [t for t in pool if t.lower() not in {r.lower() for r in req}][:3]
    credit = cc.get("credit") or who
    description = "\n".join([head, "", *( [quote] if quote else []), src, "",
                             f"Credit: {credit}", disclosure, "", " ".join(req + extra + ["#shorts"])])
    tags = [who, f"{who} clips", f"{who} highlights"] + [t.lstrip("#") for t in extra] + [f"tjrvault-{clip.get('id', '')}"]
    ig = "\n".join([head, "", *( [quote] if quote else []), src, "",
                    f"Credit: {credit}", disclosure, "", " ".join(req + extra)])
    return {"yt_title": title, "yt_description": description, "yt_tags": tags, "ig_caption": ig,
            "check": captions.check(ig, cfg), "headline_used": head}


def build(clip: dict, cfg: dict, existing: list[dict]) -> dict:
    if _campaign(cfg):
        return build_generic(clip, cfg, existing)
    cat = clip.get("category") or "education"
    cc = cfg["caption"]
    # rejected clips are never posted, so their wording is free to reuse
    others = [e for e in existing if e.get("id") != clip.get("id") and e.get("status") != "rejected"]
    taken_titles = [e.get("yt_title") or "" for e in others]
    taken_open = [(e.get("ig_caption") or "").split("\n", 1)[0] for e in others]

    raw_head = _pick_headline(clip, [t.replace(" #TJR #shorts", "") for t in taken_titles])
    head = raw_head.strip("“”\"")
    title = f"{head} #TJR #shorts"
    if len(title) > 100:
        title = head[:100 - len(" #TJR #shorts") - 1].rsplit(" ", 1)[0] + " #TJR #shorts"

    # opening line: a reviewed opener if one exists, else his own confidently transcribed lines
    # (hook quotes are confidence-filtered), and only then the best plain sentence
    quotes = ([clip["opener"].strip("“”").rstrip(".")] if clip.get("opener") else []) + \
        [h["text"].strip("“”") for h in (clip.get("hooks") or []) if h.get("source") == "quote"]
    q = captions._quote(clip.get("text") or "", [])
    quotes += [q] if q else []
    opener = next((f"“{x.rstrip('.?!')}{'?' if x.endswith('?') else '.'}”" for x in quotes
                   if _sim(x, head) < 0.85 and all(_sim(x, t.strip("“”")) < 0.85 for t in taken_open)), None)
    if raw_head[:1] not in "\u201c\"":  # a written title leads; his whole sentence follows
        line2 = f"{opener} " if opener else ""
        opener = head  # a title, so no full stop
    else:
        line2 = f"{head}. " if opener else ""  # never the same sentence twice
        opener = opener or f"{head}."
    stream = _stream(clip.get("source_title"), clip.get("source_date"))
    disclosure = "Unofficial fan page | Paid clipping content: I'm compensated through a TJR clipping campaign. #ad"

    description = "\n".join([
        opener, "", f"{line2}{CONTEXT[cat]}", stream, "",
        "🎥 Credit: TJR (kick.com/tjr, @TJRTrades)", disclosure, "", "#TJR #TJRTrades #trading #shorts"])
    tags = ["TJR", "TJR trading", "TJRTrades", "day trading", "trading"] + YT_TAGS[cat] + [f"tjrvault-{clip.get('id', '')}"]

    ig_tags = ["#TJR", "#TJRTrades"] + IG_TAGS[cat][:3]
    ig = "\n".join([
        opener, "", f"{line2}{QUESTION[cat]}", stream, "",
        "Follow for more TJR highlights.", f"Credit: {cc['credit']}", disclosure, "", " ".join(ig_tags)])
    chk = captions.check(ig, cfg)
    return {"yt_title": title, "yt_description": description, "yt_tags": tags, "ig_caption": ig,
            "check": chk, "headline_used": head}


def validate(meta: dict, cfg: dict) -> list[str]:
    """Hard rules checked again right before publishing (an edited caption must still comply)."""
    issues = list(captions.check(meta["ig_caption"], cfg)["issues"])
    for field in ("yt_title", "yt_description"):
        present = [t.lower() for t in re.findall(r"#\w+", meta[field])]
        for tag in _required(cfg):
            if tag.lower() not in present:
                issues.append(f"{field} missing {tag}")
        if captions.JAPANESE_RE.search(meta[field]):
            issues.append(f"{field} contains Japanese characters")
    if "#ad" not in meta["yt_description"].lower():
        issues.append("YouTube description missing the paid disclosure")
    if len(meta["yt_title"]) > 100:
        issues.append("YouTube title over 100 characters")
    if re.search(r"guarantee|get rich|100% win|risk[- ]free", meta["ig_caption"] + meta["yt_description"], re.I):
        issues.append("financial promise in the text")
    return issues
