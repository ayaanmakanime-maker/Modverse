"""Editing director: one visual treatment per kind of moment, chosen from what is said.

Every treatment keeps the same honest frame (his whole trading screen plus his webcam, face shown
once), because the chart is the context; what changes is pacing and emphasis:

    funny / financial_drama  push-ins on his reaction (exclamations, money lines, laughter),
                             punch on alternate cuts, green/red money subtitles
    psychology / motivation  gentler push-ins on emphatic lines, steady pacing
    education                no push-ins: the chart stays the star, steady framing

No effects are invented: push-ins land only where his own words or voice react.
"""
from __future__ import annotations

import re

STYLES = {
    "funny": {"screen_punch": True, "screen_punch_zoom": 1.05, "reaction_zoom": 1.12, "max_reactions": 4},
    "financial_drama": {"screen_punch": True, "screen_punch_zoom": 1.04, "reaction_zoom": 1.12, "max_reactions": 3},
    "psychology": {"screen_punch": True, "screen_punch_zoom": 1.03, "reaction_zoom": 1.07, "max_reactions": 2},
    "lifestyle_motivation": {"screen_punch": True, "screen_punch_zoom": 1.04, "reaction_zoom": 1.08, "max_reactions": 2},
    "education": {"screen_punch": False, "reaction_zoom": 1.0, "max_reactions": 0},
}
REACT = re.compile(r"(!|\b(no way|oh my god|holy|let'?s go+|what|bro what|are you serious|nooo+|why|please)\b|\$\d)", re.I)


def style(category: str | None, cfg: dict) -> dict:
    name = category if category in STYLES else "education"
    if not cfg.get("edit", {}).get("director", True):
        name = "education"
    st = dict(STYLES[name])
    return {"name": name, "edit": {k: v for k, v in st.items() if k != "max_reactions"},
            "max_reactions": st["max_reactions"], "money_colors": True}


def reactions(words: list[dict], st: dict, min_gap: float = 5.0) -> list[float]:
    """Times (edited timeline, seconds) of his most reactive lines, at most `max_reactions`, spaced."""
    if not st["max_reactions"]:
        return []
    hits = []
    for k, w in enumerate(words):
        if w.get("teaser"):
            continue
        window = " ".join(x["w"] for x in words[k:k + 3])  # so "no way" / "oh my god" match from their first word
        m = REACT.search(window)
        if m and m.start() < len(w["w"]):
            hits.append(w["s"])
    out = []
    for t in hits:
        if t > 1.0 and all(abs(t - o) >= min_gap for o in out):
            out.append(t)
        if len(out) >= st["max_reactions"]:
            break
    return out
