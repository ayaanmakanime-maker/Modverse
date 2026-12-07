"""Storytelling: pick moments that work as a short story, and open them on a hook.

A good Reel here has
  1. a hook in the first seconds (his strongest line),
  2. a setup -> tension -> payoff arc that a non-trader can follow,
  3. an ending that lands (a punchline, a conclusion or a pause), not a cut mid-thought.

`story_parts` scores 2-3 for a window of sentences. `cold_open` finds a line from later in the
same moment that hooks harder than the opening line; the edit then plays that line first as a
teaser and the full moment follows, so the line is heard again in its real context. Only TJR's
own words are used, nothing is reordered inside the story, and nothing is cut from it.
"""
from __future__ import annotations

import re

from . import safety
from .categories import HYPO

SETUP = [r"\bso (i|we|basically)\b", r"\bi was\b", r"\bwhen i\b", r"\bimagine\b", r"\bone (time|day)\b",
         r"\b(yesterday|this morning|last (week|night|year))\b", r"\bback (in|when|then)\b", r"\bi remember\b",
         r"\bhere'?s the thing\b", r"\blet me tell you\b", r"\bthe (story|thing) is\b", r"\bif i was\b",
         r"\bi (had|saw|got|went|bought|decided)\b"]
TENSION = [r"\bbut\b", r"\bproblem\b", r"\blost\b", r"\blosing\b", r"\bmistakes?\b", r"\bwrong\b",
           r"\bstopped out\b", r"\bliquidat", r"\bscared\b", r"\bnervous\b", r"\bdown \$?\d", r"\bblew\b",
           r"\bmissed\b", r"\balmost\b", r"\bstruggl", r"\bbroke\b", r"\bfail", r"\bworst\b", r"\bpain",
           r"\bhard(est)?\b", r"\bno way\b", r"\bupset\b", r"\bmiserable\b", r"\bpressure\b", r"\brisk",
           r"\binstead\b", r"\bexcept\b", r"\bthe catch\b", r"\bnobody\b", r"\bnever\b"]
RESOLVE = [r"\bthat'?s (why|the|what|how|it)\b", r"\bat the end of the day\b", r"\bthe (lesson|point|key|moral)\b",
           r"\bwhich is why\b", r"\b(so )?now i\b", r"\bnow i (don'?t|do|can|have)\b", r"\blearn(ed|t)\b",
           r"\bended up\b", r"\bturned (out|into)\b", r"\bmade it\b", r"\b(took|take) (profit|the win)\b",
           r"\blet'?s go\b", r"\bbottom line\b", r"\bpoint is\b", r"\bremember (that|this)\b", r"\bthat'?s life\b",
           r"\bi don'?t need\b", r"\bevery single\b", r"\bthe reason\b"]
CONNECTOR = {"and", "but", "so", "because", "which", "then", "or", "also", "plus", "like"}
JARGON = [r"\bfvgs?\b", r"\bfair value gaps?\b", r"\border blocks?\b", r"\bbos\b", r"\bchoch\b", r"\bsmt\b",
          r"\bliquidity (sweep|grab|pool)s?\b", r"\bdisplacement\b", r"\bimbalances?\b", r"\bvwap\b",
          r"\bfib(onacci)?\b", r"\bbreaker( block)?s?\b", r"\bmitigation\b", r"\bpremium\b", r"\bdiscount\b",
          r"\bifvg\b", r"\bdeviation\b", r"\bconsequent encroachment\b", r"\bpd arrays?\b", r"\bdol\b"]
STOP = set("""a an the and or but so to of in on at for with from by is are was were be been am i you he she it we
they me my your our their this that these those there here what when where who why how just like really
yeah okay um uh not no do did does don't can't i'm it's that's gonna going get got have has had would could
should will about into out up down then than them him her its also very much more some any all one two bro
literally actually right know think mean thing things""".split())
HOOK_WORDS = [r"\b(never|nobody|no one|everyone|every single|always)\b", r"\b(secret|truth|honestly|crazy|insane|wild)\b",
              r"\b(rich|broke|million|money|lost|made)\b", r"\bif you\b", r"\byou (need|have|should|will)\b",
              r"\bwhy\b", r"\bthe (biggest|only|worst|best|real|first)\b", r"\bi (lost|made|quit|bought|would)\b",
              r"\bthat'?s (why|how)\b", r"\beasy\b", r"\bdream",
              r"\bno way\b", r"\bcan'?t believe\b", r"\boh my god\b", r"\bi (lose|lost|blew|fat fingered)\b",
              r"\bliquidat", r"\b(horrible|terrible|unreal|ridiculous|unbelievable)\b", r"\bzero chance\b",
              r"\b(lambo|koenigsegg|ferrari|mansion|private jet)\b", r"\bracks\b", r"\bup \$?\d", r"\bdown \$?\d"]
NUMBER_RE = re.compile(r"(\$\s?\d|\d+\s?(k|grand|thousand|million|percent|%)|\b\d{2,}\b)", re.I)


def _n(patterns: list[str], text: str) -> int:
    return sum(len(re.findall(p, text)) for p in patterns)


def _content(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z']{4,}", text.lower()) if w not in STOP}


def story_parts(sents: list[dict], i: int, j: int) -> dict:
    """Arc, ending and coherence (0-1 each), plus how easy the window is to follow."""
    win = sents[i:j + 1]
    n = len(win)
    texts = [s["text"].lower() for s in win]
    third = max(1, n // 3)
    head, mid_tail, tail = " ".join(texts[:third]), " ".join(texts[third:]), " ".join(texts[-third:])
    has_setup = _n(SETUP, head) > 0
    has_tension = _n(TENSION, " ".join(texts)) > 0
    has_resolve = _n(RESOLVE, tail) > 0 or tail.count("!") > 0
    arc = 0.2 * has_setup + 0.35 * has_tension + 0.35 * has_resolve
    if has_tension and has_resolve and _n(TENSION, head + " " + mid_tail) > 0:
        arc += 0.1  # tension comes before the payoff
    arc = min(1.0, arc)

    last = win[-1]
    nxt = sents[j + 1] if j + 1 < len(sents) else None
    pause_after = (nxt["s"] - last["e"]) if nxt else 3.0
    nxt_first = re.sub(r"[^\w']", "", nxt["words"][0]["w"].lower()) if nxt else ""
    continues = bool(nxt is not None and float(pause_after) < 0.6 and nxt_first in CONNECTOR)
    ending = (0.3 * bool(re.search(r"[.?!]['\"]?$", last["text"].strip()))
              + 0.3 * min(1.0, pause_after / 0.9)
              + 0.2 * (not continues)
              + 0.2 * bool(_n(RESOLVE, last["text"].lower()) or "!" in last["text"] or len(last["words"]) <= 8))

    sets = [_content(t) for t in texts]
    linked = 0
    for k in range(1, n):
        if sets[k] & set().union(*sets[:k]):
            linked += 1
    coherence = 1.0 if n == 1 else 0.3 + 0.7 * linked / (n - 1)

    dur = max(1.0, last["e"] - win[0]["s"])
    jargon = _n(JARGON, " ".join(texts)) / (dur / 60)
    easy = max(0.0, 1.0 - 0.12 * jargon)
    reasons = []
    if has_tension and has_resolve:
        reasons.append("has a setup, tension and a payoff")
    if ending >= 0.8:
        reasons.append("ends on a clean beat")
    if continues:
        reasons.append("story continues past the end")
    return {"arc": round(arc, 3), "ending": round(ending, 3), "coherence": round(coherence, 3),
            "easy": round(easy, 3), "continues": continues, "reasons": reasons, "resolve": bool(has_resolve),
            "story": round(0.4 * arc + 0.35 * ending + 0.25 * coherence, 3)}


def duration_fit(dur: float, sweet_spot=(35, 75)) -> float:
    lo, hi = sweet_spot
    if lo <= dur <= hi:
        return 1.0
    return max(0.6, 1.0 - 0.012 * (lo - dur if dur < lo else dur - hi))


def line_hook(text: str, n_words: int) -> float:
    t = text.lower()
    s = 0.15 + min(0.45, 0.15 * _n(HOOK_WORDS, t))
    if NUMBER_RE.search(t):
        s += 0.12
    if text.strip().endswith(("?", "!")):
        s += 0.1
    if 5 <= n_words <= 16:
        s += 0.15
    return min(1.0, s)


SELF = {"I", "I'm", "I've", "I'll", "I'd", "TJR"}


def clauses(sent: dict) -> list[dict]:
    """Split a transcript sentence where Whisper ran two sentences together (a capitalised word
    mid-sentence starts a new one)."""
    words, out, cur = sent["words"], [], []
    for k, w in enumerate(words):
        tok = w["w"].strip("\"'(")
        if cur and k > 0 and tok[:1].isupper() and tok not in SELF and tok.rstrip(",.?!") not in SELF:
            out.append(cur); cur = []
        cur.append(w)
    if cur:
        out.append(cur)
    return [{"s": c[0]["s"], "e": c[-1]["e"], "words": c, "text": " ".join(x["w"] for x in c)} for c in out]


ELLIPSIS = re.compile(r"(\.\.\.|\u2026)['\"]?$")
END = re.compile(r"[.?!]['\"]?$")


def ends_sentence(word: dict) -> bool:
    """A real sentence end: "means." or "me?", not a trail-off like "that..."."""
    return bool(END.search(word["w"])) and not ELLIPSIS.search(word["w"])


def is_whole(sents: list[dict], k: int, clause: dict) -> bool:
    """True when `clause` is one of his sentences from its first word to its last: not the tail
    of a sentence he trailed off ("that... I could have made like $300,000") and not the middle
    of a run-on. Used for anything shown or quoted on its own (teaser, title, caption)."""
    words = sents[k]["words"]
    i0 = next((n for n, w in enumerate(words) if w is clause["words"][0]), 0)
    prev = words[i0 - 1] if i0 > 0 else (sents[k - 1]["words"][-1] if k > 0 else None)
    first = clause["words"][0]
    starts = (prev is None or ends_sentence(prev)
              or (first["s"] - prev["e"] > 1.0 and first["w"].lstrip("\"'(")[:1].isupper()))
    return starts and ends_sentence(clause["words"][-1])


def cold_open(sents: list[dict], i: int, j: int, opening_hook: float, cfg: dict) -> dict | None:
    """A complete, clean line from the later part of the moment that hooks harder than the
    opening line. Returns {s, e, text, score} or None (the moment already opens strong)."""
    c = cfg.get("story", {})
    if not c.get("cold_open", True):
        return None
    best = None
    first_k = i + max(2, (j - i + 1) // 3)
    for k in range(first_k, j + 1):
        for s in clauses(sents[k]):
            words = s["words"]
            dur = s["e"] - s["s"]
            first = re.sub(r"[^\w']", "", words[0]["w"].lower())
            if not (c.get("teaser_min", 1.5) <= dur <= c.get("teaser_max", 5.5) and 4 <= len(words) <= 18):
                continue
            if first in CONNECTOR or first in {"it", "this", "that", "they", "he", "she", "um", "uh", "yeah"}:
                continue
            if not safety.clean_sentence(s["text"]) or not is_whole(sents, k, s):
                continue  # never open on half of one of his sentences
            if HYPO.search(s["text"]) and re.search(r"\$|\d", s["text"]):
                continue  # "could have made $300,000" out of context reads like money he made
            probs = [w.get("p", 1) for w in words]
            if sum(probs) / len(probs) < 0.6 or min(probs) < 0.2:
                continue  # don't open on words we're unsure we heard right
            sc = line_hook(s["text"], len(words))
            if best is None or sc > best["score"]:
                best = {"s": s["s"], "e": s["e"], "text": s["text"].strip(), "score": round(sc, 3), "k": k}
    if best and best["score"] >= c.get("teaser_min_hook", 0.5) and best["score"] >= opening_hook + c.get("teaser_margin", 0.15):
        return best
    return None


def apply_cold_open(edit: dict, teaser: dict, all_words: list[dict], fps: int, pad: float = 0.12,
                    tail: float = 0.25) -> dict:
    """Prepend the teaser line to an edit plan; the story itself is untouched."""
    tw = [w for w in all_words if w["s"] >= teaser["s"] - 0.01 and w["e"] <= teaser["e"] + 0.01]
    if not tw:
        return edit
    s0 = round((tw[0]["s"] - pad) * fps) / fps
    e0 = round((tw[-1]["e"] + tail) * fps) / fps
    nxt = [w for w in all_words if w["s"] > tw[-1]["e"]]
    if nxt:
        e0 = min(e0, round((nxt[0]["s"] - 0.05) * fps) / fps)
    d = round(e0 - s0, 3)
    words = [{**w, "s": round(w["s"] - s0, 3), "e": round(min(w["e"], e0) - s0, 3), "teaser": True} for w in tw]
    words += [{**w, "s": round(w["s"] + d, 3), "e": round(w["e"] + d, 3)} for w in edit["words"]]
    out = dict(edit)
    out["segments"] = [[s0, e0]] + [list(x) for x in edit["segments"]]
    out["words"] = words
    out["duration"] = round(edit["duration"] + d, 3)
    out["cold_open"] = {"source": [s0, e0], "duration": d, "text": teaser["text"],
                        "replayed_at": round(teaser["s"] - edit["segments"][0][0] + d, 2)}
    return out
