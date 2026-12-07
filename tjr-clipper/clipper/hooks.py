"""Five accurate on-screen headline options per clip, scored, best first.

Where options come from (no invented facts, ever):
  1. money   - a dollar figure he says with its own verb: "lost $70,000" -> "TJR lost $70,000 live".
               "up"/"down" stay "up"/"down" (unrealised); "sim"/"demo"/"paper" accounts are labelled.
  2. frames  - headline templates that only apply when his words contain the matching idea
               ("spoke too soon" -> "TJR spoke too soon live"); each template has a trigger regex.
  3. quotes  - his own short, cleanly transcribed lines, in quotation marks.
  4. topic   - a neutral fallback ("TJR on trading psychology").
  5. local LLM (optional, Ollama) - suggestions are kept only if every number in them is a figure
     he says and no win/loss verb contradicts what he said.

Each option is scored for curiosity, emotion, readability, accuracy, relevance and broad appeal
(0-1 each). Scores are editorial heuristics, not predictions.
"""
from __future__ import annotations

import json
import re

from . import categories, safety, story

FRAMES = [
    ("TJR spoke too soon live", r"\bspoke (way )?too soon\b"),
    ("He celebrated way too early", r"\b(spoke (way )?too soon|celebrat\w* (way )?too early|jinx\w*)\b"),
    ("TJR regretted that instantly", r"\b(i )?(regret\w*|shouldn'?t have)\b"),
    ("TJR fat-fingered a trade live", r"\bfat ?finger\w*"),
    ("TJR got humbled by the market", r"\bhumbl\w*"),
    ("TJR can't believe what just happened", r"\b(i )?can'?t believe\b"),
    ("Why most traders lose, according to TJR", r"\bmost (traders|people)\b[^.?!]{0,60}\b(lose|fail|blow)"),
    ("The harsh truth about day trading", r"\b(the )?(harsh |honest )?(truth|reality)\b[^.?!]{0,40}\btrad"),
    ("TJR's advice for new traders", r"\b(new|beginner|young) traders?\b"),
    ("TJR's biggest trading mistake", r"\b(my )?biggest mistake\b"),
    ("This is why you use a stop-loss", r"\bstop ?-?loss\b"),
    ("TJR on discipline vs. emotions", r"\bdisciplin\w*\b.*\bemotion|\bemotion\w*\b.*\bdisciplin"),
    ("TJR on revenge trading", r"\brevenge\b"),

    ("TJR stopped out live on stream", r"\bstopped out\b"),
    ("TJR explains why patience pays", r"\bpatien\w*\b"),
    ("Why TJR won't chase this trade", r"\b(chase|chasing|fomo)\b"),
    ("TJR reveals how he really trades", r"\bmy (strategy|setup|rules|model)\b"),
]
TOPIC_LINE = {"funny": "TJR's live reaction on stream", "financial_drama": "TJR talks money live on stream",
              "psychology": "TJR on trading psychology", "lifestyle_motivation": "TJR on money and lifestyle",
              "education": "How TJR reads the market"}
CURIOUS = re.compile(r"(\$\d|\bwhy\b|\bhow\b|\bwhat\b|\?|\bnobody\b|\btruth\b|\bmistake\b|\bregret|\btoo (soon|early)\b|"
                     r"\breveals?\b|\breally\b|\bsays it all\b)", re.I)
EMOTIVE = re.compile(r"(\blost\b|\bloss\b|\bmade\b|\bdown\b|\bup \$|\bhumbled\b|\bregret|\bcan'?t believe\b|\breaction\b|"
                     r"\bharsh\b|\bbiggest\b|\bstopped out\b|\bfat-?fingered\b|\bcelebrated\b)", re.I)


def _money_options(text: str) -> list[dict]:
    out = []
    facts = [f for f in categories.money_facts(text) if f["first_person"]]
    for f in sorted(facts, key=lambda f: -f["amount"])[:2]:
        amt, verb, sim = f["pretty"], f["verb"], " on a sim account" if f["simulated"] else ""
        if f["kind"] == "loss":
            if verb in ("lost", "lose", "losing", "loss", "liquidated", "blew", "stopped out"):
                txt = [f"TJR lost {amt} live{sim}", f"He just lost {amt} live{sim}"]
            else:
                txt = [f"TJR was down {amt} live{sim}"]
        else:
            if verb in ("made", "won", "banked", "secured", "took", "paid"):
                txt = [f"TJR made {amt} live{sim}", f"He just made {amt} live{sim}"]
            else:
                txt = [f"TJR was up {amt} live{sim}"]
        out += [{"text": t, "source": "money", "accuracy": 1.0} for t in txt]
    return out


def _quote_options(sents: list[dict], i: int, j: int) -> list[dict]:
    out = []
    for k in range(i, j + 1):
        for cl in story.clauses(sents[k]):
            words = cl["words"]
            if not 4 <= len(words) <= 9 or not story.is_whole(sents, k, cl):
                continue  # whole sentences only, never a fragment or the tail of one
            probs = [w.get("p", 1) for w in words]
            if sum(probs) / len(probs) < 0.7 or min(probs) < 0.35:
                continue
            t = cl["text"].strip()
            first = re.sub(r"[^\w']", "", words[0]["w"].lower())
            toks = [re.sub(r"[^\w']", "", w["w"].lower()) for w in words]
            if any(a == b for a, b in zip(toks, toks[1:])) or len(set(toks)) < len(toks) - 1:
                continue  # stutters / repeats read badly on screen
            if toks[-1] in {"bro", "gang", "the", "of", "a", "to", "and", "it", "on", "like", "so", "dude"}:
                continue
            if first in story.CONNECTOR or not safety.clean_sentence(t):
                continue
            t = re.sub(r"\s+", " ", t).strip(" ,;:-")
            t = t[0].upper() + t[1:]
            if not re.search(r"[.?!]$", t):
                t += "."
            out.append({"text": f"“{t.rstrip('.')}”", "source": "quote", "accuracy": 0.95,
                        "_hook": story.line_hook(t, len(words))})
    out.sort(key=lambda o: o["_hook"], reverse=True)
    seen, uniq = set(), []
    for o in out:
        key = o["text"].lower()
        if key not in seen:
            seen.add(key); uniq.append(o)
    return uniq[:3]


def _frame_options(text: str) -> list[dict]:
    t = text.lower()
    out = [{"text": h, "source": "frame", "accuracy": 0.9} for h, rx in FRAMES if re.search(rx, t)]
    if re.search(r"(\bno way\b|\boh my god\b|\bholy\b|\bare you serious\b)", t):
        out.append({"text": "TJR's reaction says it all", "source": "frame", "accuracy": 0.75, "generic": True})
    return out


def _llm_options(text: str, cfg: dict) -> list[dict]:
    lcfg = cfg.get("highlights", {}).get("llm", {})
    if not lcfg.get("enabled"):
        return []
    try:
        from . import llm
        prompt = ("Write 5 short headlines (4-10 words each) for a vertical clip of trader TJR, based ONLY on "
                  "this transcript. No invented numbers, quotes or outcomes. No emojis. Return a JSON list of "
                  f"strings.\n\nTranscript: {text[:2500]}")
        raw = llm.complete(prompt, lcfg)
        items = json.loads(re.search(r"\[.*\]", raw or "", re.S).group(0)) if raw else []
    except Exception:
        return []
    facts = categories.money_facts(text)
    said = {round(f["amount"]) for f in facts}
    out = []
    for h in items[:8]:
        if not isinstance(h, str) or not 4 <= len(h.split()) <= 10:
            continue
        nums = [categories.parse_amount(m) for m in re.findall(r"\$\s?\d[\d,.]*\s?(?:k|K|M|million)?", h)]
        if any(n is None or round(n) not in said for n in nums):
            continue  # a figure he never said
        if re.search(r"\b(lost|loss|down)\b", h, re.I) and not any(f["kind"] == "loss" for f in facts) and nums:
            continue
        if re.search(r"\b(made|won|profit|up)\b", h, re.I) and not any(f["kind"] == "gain" for f in facts) and nums:
            continue
        content = {w for w in re.findall(r"[a-z']{4,}", h.lower()) if w not in story.STOP and w != "tjr"}
        said_words = set(re.findall(r"[a-z']{4,}", text.lower()))
        if len(content & said_words) < min(2, len(content)):
            continue  # must be about things he actually talks about in this moment
        out.append({"text": h.strip().rstrip("."), "source": "llm", "accuracy": 0.75})
    return out


def score(h: dict, text: str) -> dict:
    t = h["text"]
    words = t.strip("“”").split()
    n = len(words)
    readability = 1.0 if 4 <= n <= 10 else 0.6 if n <= 13 else 0.3
    readability -= 0.1 * sum(1 for w in words if len(w) > 12)
    curiosity = min(1.0, 0.35 + 0.3 * len(CURIOUS.findall(t)))
    emotion = min(1.0, 0.3 + 0.35 * len(EMOTIVE.findall(t)))
    content = {w for w in re.findall(r"[a-z']{4,}", t.lower()) if w not in story.STOP and w != "tjr"}
    tw = set(re.findall(r"[a-z']{4,}", text.lower()))
    relevance = 0.5 + 0.5 * (len(content & tw) / max(1, len(content)))
    appeal = 1.0 - 0.4 * bool(re.search("|".join(story.JARGON), t.lower()))
    parts = {"curiosity": curiosity, "emotion": emotion, "readability": max(0.0, readability),
             "accuracy": h["accuracy"], "relevance": relevance, "appeal": appeal}
    w = {"curiosity": .22, "emotion": .2, "readability": .15, "accuracy": .23, "relevance": .1, "appeal": .1}
    total = 100 * sum(parts[k] * w[k] for k in w) - (10 if h.get("generic") else 0)  # fits any clip: fallback only
    return {**{k: v for k, v in h.items() if not k.startswith("_")},
            "score": round(total, 1),
            "parts": {k: round(v, 2) for k, v in parts.items()}}


def headlines(c: dict, sents: list[dict], cfg: dict, n: int = 5) -> list[dict]:
    text = c["text"]
    opts = _money_options(text) + _frame_options(text) + _quote_options(sents, c["i"], c["j"]) + _llm_options(text, cfg)
    who = (((cfg.get("campaign") or {}).get("creator") or {}).get("name") or "TJR").strip()
    opts.append({"text": TOPIC_LINE.get(c.get("category") or "", "TJR live on stream"), "source": "topic", "accuracy": 0.85})
    if who != "TJR":  # another creator: their name in place of TJR's, no he/his guesses, no trading-only lines
        opts = [{**o, "text": re.sub(r"\bTJR\b", who, o["text"])} for o in opts
                if o.get("source") != "frame" and not re.search(r"\b(he|his|him)\b", o["text"], re.I)]
        opts = [o if o.get("source") != "topic" else {**o, "text": f"{who} reacts live on stream"} for o in opts]
    scored, seen = [], set()
    for o in opts:
        k = re.sub(r"\W+", " ", o["text"].lower()).strip()
        if k in seen:
            continue
        seen.add(k)
        scored.append(score(o, text))
    scored.sort(key=lambda h: h["score"], reverse=True)
    # keep variety: at most two options from one source
    out, per = [], {}
    for h in scored:
        if per.get(h["source"], 0) < 2 or len(scored) <= n:
            out.append(h); per[h["source"]] = per.get(h["source"], 0) + 1
        if len(out) >= n:
            break
    return out
