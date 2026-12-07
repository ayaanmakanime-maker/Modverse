"""Instagram caption per clip: accurate opener, short description, CTA, credit,
paid disclosure, #TJR plus 3-5 relevant hashtags. Natural American English, no
profit promises. The opener quotes TJR's own words from the clip, so it can't
misstate what the clip says.
"""
from __future__ import annotations

import re
from difflib import SequenceMatcher

from . import safety
from .util import JAPANESE_RE

TOPIC_LINES = {
    "trading psychology": "TJR on the mental side of trading.",
    "beginner mistakes": "TJR breaks down a mistake a lot of newer traders make.",
    "discipline and motivation": "TJR on discipline and staying consistent.",
    "lifestyle": "TJR on life outside the charts.",
    "trading lessons": "A trading lesson from TJR that's worth hearing more than once.",
    "personal story": "TJR shares a story from his own journey.",
    "surprising take": "A take from TJR that a lot of traders might not expect.",
    "trading talk": "TJR talking trading, straight from the source.",
}
TOPIC_TAGS = {
    "trading psychology": ["#tradingpsychology", "#daytrading", "#tradingmindset", "#futurestrading"],
    "beginner mistakes": ["#daytrading", "#tradingtips", "#beginnertrader", "#futurestrading"],
    "discipline and motivation": ["#discipline", "#daytrading", "#tradingmindset", "#traderlife"],
    "lifestyle": ["#traderlife", "#daytrader", "#entrepreneur", "#daytrading"],
    "trading lessons": ["#daytrading", "#tradingtips", "#futurestrading", "#riskmanagement"],
    "personal story": ["#traderlife", "#daytrading", "#tradingjourney", "#tradingmindset"],
    "surprising take": ["#daytrading", "#tradingtips", "#traderlife", "#tradingmindset"],
    "trading talk": ["#daytrading", "#futurestrading", "#tradingtips", "#traderlife"],
}
CTAS = [
    "Would you have handled it the same way? Tell me below.",
    "Save this for your next trading session.",
    "Send this to the trader who needs to hear it.",
    "Agree or disagree? Drop your take below.",
    "Follow for more TJR clips.",
    "Which part hit hardest for you?",
]
BANNED = [r"guarantee", r"risk[- ]free", r"get rich", r"easy money", r"can'?t lose", r"100% win",
          r"sure thing", r"passive income", r"financial advice", r"make \$?\d+ (a|per) day"]


def _same(a: str, b: str) -> bool:
    norm = lambda x: re.sub(r"[^\w$ ]", "", x.lower()).strip()
    return bool(a and b) and SequenceMatcher(None, norm(a), norm(b)).ratio() > 0.8


def _quote(text: str, words_hint: list[str], avoid: str = "") -> str:
    """Best quotable sentence (TJR's own words, no profanity/insults), trimmed at a word boundary.
    `avoid`: the headline, so the caption doesn't open with the same line twice."""
    sents = [x.strip() for x in re.split(r"(?<=[.?!])\s+", text.strip()) if x.strip() and not _same(x, avoid)]

    def good(s):
        n = len(s.split())
        return 6 <= n <= 24 and not re.match(r"^(and|but|so|because|which|it|this|that|um|uh|yeah)\b", s, re.I)
    def ok(s):
        return safety.clean_sentence(s) and not any(re.search(p, s, re.I) for p in BANNED)
    pick = (next((s for s in sents if good(s) and ok(s)), None)
            or next((s for s in sents if ok(s) and len(s.split()) >= 4), None))
    if not pick:
        return ""
    if len(pick) > 140:
        pick = pick[:137].rsplit(" ", 1)[0] + "..."
    pick = pick.strip().strip('"')
    return pick[0].upper() + pick[1:] if pick else pick


def source_line(title: str | None) -> str:
    """Neutral, always-accurate description from the source's own title."""
    if not title:
        return "From TJR."
    t = title.strip()
    if t.isupper():
        t = t.title()
    t = re.sub(r"\bTjr\b", "TJR", t)
    kind = "stream" if re.search(r"\blive\b|stream", t, re.I) else "video"
    return f"From TJR's {kind} \u201c{t}\u201d."


def build(clip: dict, index: int, cfg: dict, llm_line: str | None = None, music_credit: str | None = None,
          source_title: str | None = None) -> dict:
    c = cfg["caption"]
    topic = clip["topic"]
    teaser = (clip.get("teaser_text") or "").strip().rstrip(",")
    head = (clip.get("headline") or "").strip("\u201c\u201d\"")
    q = (teaser[0].upper() + teaser[1:]) if teaser and safety.clean_sentence(teaser) and not _same(teaser, head) \
        else _quote(clip["text"], [], avoid=head)
    opener = f"\u201c{q}\u201d" if q else "TJR, unfiltered."
    # Topic blurbs only when the clip clearly is about that topic; otherwise a neutral, factual line.
    strong = clip.get("topic_hits", 0) >= 3 and topic in TOPIC_LINES
    desc = llm_line or (TOPIC_LINES[topic] if strong else source_line(source_title))
    if clip.get("headline"):
        h = clip["headline"].rstrip(".")
        end = "" if h.endswith(("?", "!", "\u201d", '"')) else "."
        desc = f"{h}{end}\n{source_line(source_title)}"
    cta = CTAS[index % len(CTAS)]
    tags = [c["required_hashtag"]] + TOPIC_TAGS.get(topic, TOPIC_TAGS["trading talk"])[:4]
    music = f"\n\U0001F3B5 {music_credit}" if music_credit else ""
    body = (f"{opener}\n\n{desc}\n\n{cta}\n\n\U0001F3A5 {c['credit']}{music}\n{c['disclosure']}\n\n" + " ".join(tags))
    return {"caption": body, "hashtags": tags, "checks": check(body, cfg)}


def check(caption: str, cfg: dict) -> dict:
    req = cfg["caption"]["required_hashtag"]
    issues = []
    if req.lower() not in [t.lower() for t in re.findall(r"#\w+", caption)]:
        issues.append(f"missing {req}")
    if JAPANESE_RE.search(caption):
        issues.append("contains Japanese characters")
    for p in BANNED:
        if re.search(p, caption, re.I):
            issues.append(f"risky claim: '{p}'")
    extra = [t for t in re.findall(r"#\w+", caption) if t.lower() not in (req.lower(), "#ad")]
    if not 3 <= len(extra) <= 5:
        issues.append(f"{len(extra)} extra hashtags (want 3-5)")
    if cfg["caption"]["credit"].lower() not in caption.lower():
        issues.append("missing credit")
    if "#ad" not in caption.lower():
        issues.append("missing paid disclosure")
    return {"ok": not issues, "issues": issues}
