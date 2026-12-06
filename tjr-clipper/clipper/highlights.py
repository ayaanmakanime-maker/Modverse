"""Find, score and edit-plan the strongest standalone moments.

Scores are transparent heuristics over TJR's own words (optionally blended with
a local Ollama model). They estimate, they don't predict views. The only edits
made are removal of dead air between words: no reordering, no word removal.
"""
from __future__ import annotations

import re
import struct
from difflib import SequenceMatcher
from pathlib import Path

import numpy as np

from . import categories, safety, story

TERMINAL = re.compile(r"[.?!]['\"]?$")
DANGLING_START = {"and", "but", "so", "because", "which", "that", "it", "this", "they", "he", "she",
                  "also", "or", "then", "those", "these", "them", "him", "her", "its", "it's", "there"}
FILLER = {"um", "uh", "like", "yeah", "okay", "ok", "alright", "right", "so", "and", "mm", "hmm", "anyway"}

HOOK_PATTERNS = [
    r"\bthe (biggest|number one|#1|worst|best|only|real|hardest|first) ",
    r"\b(nobody|no one) (tells|talks|knows|wants)", r"\bmost (traders|people|beginners|of you)\b",
    r"\b(never|stop|don't|do not) ", r"\bthe truth\b", r"\bsecret\b", r"\bmistakes?\b",
    r"\bhere'?s (why|what|the thing|how)\b", r"\bi (lost|blew|made|quit|failed|almost|was broke|remember)\b",
    r"\blet me tell you\b", r"\bthe reason\b", r"\bif you\b", r"\bwhy\b", r"\bhonestly\b",
    r"\b(crazy|insane|wild)\b", r"\bwhat (happened|would you)\b", r"\byou (need|have) to\b",
]
NUMBER_RE = re.compile(r"(\$\s?\d|\d+\s?(k|grand|thousand|million|percent|%)|\b\d{2,}\b)", re.I)
DEIXIS = [r"\bthis chart\b", r"\bright here\b", r"\bas you can see\b", r"\blook at (this|that)\b",
          r"\bover here\b", r"\bthis candle\b", r"\bon (the|my) screen\b", r"\blike i (said|mentioned)\b",
          r"\bas i (said|mentioned)\b", r"\bearlier\b", r"\bgoing back to\b", r"\bthis (one|level|line) here\b",
          r"\bsee (this|that|how)\b", r"\bwe (just|already) (saw|talked)\b"]
ARC = [r"\band then\b", r"\bturns out\b", r"\bwhat happened\b", r"\bone (time|day)\b", r"\bi remember\b",
       r"\bwhen i was\b", r"\bat the end of the day\b", r"\bthat's why\b", r"\bthe (lesson|point) (is|was)\b",
       r"\bwhich is why\b", r"\bthe moral\b", r"\bso basically\b", r"\bthe key\b"]
PAYOFF = [r"\bthat's (why|the|what|how)\b", r"\bat the end of the day\b", r"\bthe (lesson|point|key)\b",
          r"\bwhich is why\b", r"\bremember (that|this)\b", r"\bthat's it\b"]
FUN = [r"\bhaha\b", r"\blol\b", r"\blmao\b", r"\bbro\b", r"\bdude\b", r"\bcrazy\b", r"\binsane\b",
       r"\bfunny\b", r"\bjoke\b", r"\blaugh", r"\bliterally\b", r"\bbruh\b", r"\bno way\b", r"\boh my god\b",
       r"\bwhat the\b", r"\bhilarious\b", r"\bridiculous\b", r"\bwild\b", r"\bdumb\b", r"\bstupid\b"]
TOPICS = {
    "trading psychology": ["fear", "greed", "emotion", "emotional", "mindset", "psychology", "revenge",
                           "fomo", "overtrading", "overtrade", "ego", "patience", "patient", "tilt", "confidence"],
    "beginner mistakes": ["mistake", "mistakes", "beginner", "beginners", "new traders", "blew", "blown",
                          "lost", "wrong", "losing", "gamble", "gambling"],
    "discipline and motivation": ["discipline", "disciplined", "grind", "consistent", "consistency", "quit",
                                  "give up", "work", "habit", "routine", "goal", "goals", "dream"],
    "lifestyle": ["car", "house", "travel", "family", "wife", "kids", "life", "rich", "freedom", "job",
                  "college", "parents", "gym", "dubai", "watch", "vacation"],
    "trading lessons": ["risk", "stop loss", "rule", "rules", "lesson", "strategy", "plan", "journal",
                        "position size", "funded", "prop firm", "backtest", "entry", "setup", "liquidity"],
    "personal story": ["i remember", "when i was", "one time", "my first", "years ago", "back then", "story"],
    "surprising take": ["actually", "truth", "honestly", "nobody", "most people", "90%", "unpopular",
                        "controversial", "myth", "lie"],
}


def _norm(w: str) -> str:
    return re.sub(r"[^\w'%$&]", "", w.lower())


def sentences(words: list[dict], max_gap: float = 1.0) -> list[dict]:
    out, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        nxt = words[i + 1] if i + 1 < len(words) else None
        if TERMINAL.search(w["w"]) or nxt is None or nxt["s"] - w["e"] > max_gap or len(cur) > 60:
            out.append({"s": cur[0]["s"], "e": cur[-1]["e"], "words": cur,
                        "text": " ".join(x["w"] for x in cur)})
            cur = []
    return out


def _count(patterns: list[str], text: str) -> int:
    return sum(len(re.findall(p, text)) for p in patterns)


def score_window(sents: list[dict], i: int, j: int, w_cfg: dict, sweet_spot=(35, 75)) -> dict:
    window = sents[i:j + 1]
    words = [w for s in window for w in s["words"]]
    text = " ".join(s["text"] for s in window).lower()
    first = window[0]["text"].lower()
    first_words = [_norm(w["w"]) for w in window[0]["words"]]
    dur = window[-1]["e"] - window[0]["s"]
    reasons = []

    # Opening hook
    hook = 0.2
    if first.rstrip().endswith("?"):
        hook += 0.2; reasons.append("opens with a question")
    hp = _count(HOOK_PATTERNS, first)
    if hp:
        hook += min(0.4, 0.2 * hp); reasons.append("strong opening line")
    if NUMBER_RE.search(first):
        hook += 0.1
    if 4 <= len(first_words) <= 18:
        hook += 0.15
    if " you" in f" {first}":
        hook += 0.05
    w0 = window[0]["words"][0]["w"].lstrip("\"'(")
    dangling = bool(first_words) and (first_words[0] in DANGLING_START or (w0[:1].islower() and first_words[0] != "i"))
    filler_start = bool(first_words) and first_words[0] in FILLER
    if dangling:
        hook -= 0.3
    elif filler_start:
        hook -= 0.15
    hook = max(0.0, min(1.0, hook))

    # Retention
    pace = len(words) / max(dur, 1e-6)
    pace_score = max(0.0, 1 - abs(pace - 2.9) / 1.6)
    gaps = sum(max(0.0, b["s"] - a["e"]) for a, b in zip(words, words[1:]) if b["s"] - a["e"] > 0.6)
    silence_score = max(0.0, 1 - 3 * gaps / dur)
    arc = min(1.0, 0.35 * _count(ARC, text))
    last = window[-1]["text"].lower()
    payoff = 0.6 if _count(PAYOFF, last) else 0.0
    ends_clean = bool(TERMINAL.search(window[-1]["text"]))
    retention = 0.4 * pace_score + 0.2 * silence_score + 0.2 * arc + 0.1 * payoff + 0.1 * ends_clean
    if payoff:
        reasons.append("ends on a clear takeaway")

    # Entertainment
    fun = _count(FUN, text) + text.count("!")
    entertainment = min(1.0, 0.15 + fun / max(1.0, dur / 10) * 0.6)
    if fun >= 2:
        reasons.append("energetic / funny language")

    # Standalone clarity
    clarity = 1.0
    if dangling:
        clarity -= 0.4
    deixis = _count(DEIXIS, text)
    rubric_mode = "payoff" in w_cfg  # 100-point editorial rubric (see categories.rubric)
    story_mode = "story" in w_cfg or rubric_mode
    # The full trading screen is visible in the story layout, so chart references are fine there.
    clarity -= min(0.2, 0.05 * deixis) if story_mode else min(0.5, 0.15 * deixis)
    if not ends_clean:
        clarity -= 0.2
    clarity = max(0.0, clarity)

    # Shareability + topic
    hits = {t: sum(text.count(k) for k in kws) for t, kws in TOPICS.items()}
    topic = max(hits, key=hits.get) if any(hits.values()) else "trading talk"
    n_topics = sum(1 for v in hits.values() if v)
    share = min(1.0, 0.15 + 0.2 * n_topics + 0.05 * sum(hits.values()) / max(1.0, dur / 15))
    if hits.get(topic):
        reasons.append(f"topic: {topic}")

    parts = {"hook": hook, "retention": retention, "entertainment": entertainment,
             "clarity": clarity, "shareability": share}
    sp = None
    if story_mode:
        sp = story.story_parts(sents, i, j)
        parts["story"] = sp["story"]
        parts["clarity"] = 0.7 * clarity + 0.3 * sp["easy"]
        reasons += sp["reasons"]
    full_text = " ".join(s["text"] for s in window)
    cat = None
    if rubric_mode:
        cat = categories.classify(full_text)
        emo = categories.emotion(full_text, dur)
        broad = {"funny": 1.0, "financial_drama": 1.0, "psychology": 0.85, "lifestyle_motivation": 0.9,
                 "education": 0.45}[cat["category"]]
        rp = {"hook": hook,
              "retention": 0.5 * retention + 0.3 * sp["arc"] + 0.2 * sp["coherence"],
              "entertainment": min(1.0, 0.55 * entertainment + 0.45 * emo
                                   + 0.1 * (cat["category"] in ("funny", "financial_drama"))),
              "appeal": 0.4 * clarity + 0.3 * sp["easy"] + 0.3 * broad,
              "payoff": min(1.0, 0.6 * sp["ending"] + 0.25 * sp["resolve"] + 0.15 * bool(payoff))}
        rub = categories.rubric(rp)
        parts.update(rp)
        parts.pop("story", None)
        total = rub["total"]
    else:
        rub = None
        total = 100 * sum(parts[k] * w_cfg.get(k, 0) for k in parts)
    if story_mode:
        total -= 20 * (1 - story.duration_fit(dur, sweet_spot))
    safe = safety.screen(full_text, dur)
    total -= safe["penalty"]
    return {"i": i, "j": j, "s": window[0]["s"], "e": window[-1]["e"], "duration": dur,
            "score": round(total, 1), "parts": {k: round(100 * v) for k, v in parts.items()},
            "topic": topic, "topic_hits": hits.get(topic, 0), "text": full_text, "reasons": reasons,
            "exclude": safe["exclude"], "safety_flags": safe["flags"], "hook_line": round(hook, 3),
            "story": sp, "category": cat and cat["category"], "secondary_category": cat and cat["secondary"],
            "money": cat["money"] if cat else [], "rubric": rub and rub["points"],
            "flags": (["needs on-screen context (references a chart/visual)"] if deixis else [])
                     + (["opens mid-thought"] if dangling else [])}


def candidates(transcript: dict, cfg: dict) -> list[dict]:
    h = cfg["highlights"]
    sents = sentences(transcript["words"])
    out = []
    for i in range(len(sents)):
        for j in range(i, len(sents)):
            dur = sents[j]["e"] - sents[i]["s"]
            if dur > h["max_duration"]:
                break
            if dur >= h["min_duration"]:
                out.append(score_window(sents, i, j, h["weights"], h.get("sweet_spot", (35, 75))))
    lower_vocab = {re.sub(r"[^\w']", "", w["w"]) for w in transcript["words"] if w["w"][:1].islower()}
    _taint_neighbors(out, lower_vocab)
    out.sort(key=lambda c: c["score"], reverse=True)
    return out


COMMON_CAPS = {"I", "I'm", "I've", "I'll", "I'd", "TJR", "Bro", "Dude", "Yeah", "Okay", "Oh", "God", "Nasdaq", "ES",
               "NQ", "Twitter", "YouTube", "Instagram", "Kick", "Like", "So", "And", "But", "The", "What", "Why"}


def _taint_neighbors(cands: list[dict], lower_vocab: set, reach: float = 120.0) -> None:
    """A bit that mocks someone often spans several windows: exclude neighbours that name the same people.
    A "name" is a capitalised word that never appears in lowercase anywhere in the source."""
    bad = [c for c in cands if c["exclude"] and c["exclude"].startswith("mocks")]
    if not bad:
        return
    for c in cands:
        if c["exclude"]:
            continue
        for b in bad:
            if c["s"] < b["e"] + reach and b["s"] < c["e"] + reach:
                names = {re.sub(r"'s$", "", w) for w in re.findall(r"\b[A-Z][a-z]{2,}(?:'s)?\b", b["text"])} - COMMON_CAPS
                names = {n for n in names if n.lower() not in lower_vocab}
                if any(re.search(rf"\b{re.escape(n)}", c["text"]) for n in names if len(n) > 2):
                    c["exclude"] = f"continues a segment that was excluded ({b['exclude']})"
                    break


def _similar(a: str, b: str) -> float:
    return SequenceMatcher(None, a.lower().split(), b.lower().split(), autojunk=False).ratio()


def pick(cands: list[dict], limit: int, previous: list[dict] | None = None, margin: float = 3.0) -> list[dict]:
    """Greedy non-overlapping, non-repetitive selection (also against earlier runs)."""
    taken: list[dict] = []
    prev = previous or []
    for c in cands:
        if len(taken) >= limit:
            break
        if c.get("exclude"):
            continue
        clash = any(c["s"] < t["e"] + margin and t["s"] < c["e"] + margin for t in taken + prev)
        if clash or any(_similar(c["text"], t["text"]) > 0.5 for t in taken + prev):
            continue
        taken.append(c)
    return taken


# ---------------------------------------------------------------- edit plan

class Audio:
    """Memory-mapped 16 kHz mono PCM wav for cheap energy checks."""

    def __init__(self, wav: Path):
        with open(wav, "rb") as f:
            head = f.read(4096)
        pos, offset, size = 12, None, None
        while pos < len(head) - 8:
            cid, csz = head[pos:pos + 4], struct.unpack("<I", head[pos + 4:pos + 8])[0]
            if cid == b"data":
                offset, size = pos + 8, csz
                break
            pos += 8 + csz
        if offset is None:
            raise ValueError("bad wav")
        total = (wav.stat().st_size - offset) // 2
        self.sr = 16000
        self.x = np.memmap(wav, dtype=np.int16, mode="r", offset=offset, shape=(min(total, size // 2 if size else total),))

    def rms(self, a: float, b: float) -> float:
        s, e = int(max(0, a) * self.sr), int(max(0, b) * self.sr)
        if e <= s:
            return 0.0
        seg = self.x[s:e].astype(np.float32)
        return float(np.sqrt(np.mean(seg * seg))) if len(seg) else 0.0

    def frames(self, a: float, b: float, hop: float = 0.01) -> np.ndarray:
        s, e = int(max(0, a) * self.sr), int(max(0, b) * self.sr)
        seg = self.x[s:e].astype(np.float32)
        n = int(hop * self.sr)
        k = len(seg) // n
        if k == 0:
            return np.zeros(0)
        return np.sqrt(np.mean(seg[:k * n].reshape(k, n) ** 2, axis=1))


def edit_plan(words: list[dict], audio: Audio, ecfg: dict, next_word_start: float | None,
              prev_word_end: float | None, fps: int = 30) -> dict:
    """Keep every word; drop only near-silent gaps longer than the threshold."""
    speech = np.median([audio.rms(w["s"], w["e"]) for w in words]) or 1.0
    quiet = 0.18 * speech
    pad = ecfg["pad_around_speech"]

    def extend_end(t: float, limit: float) -> float:
        fr = audio.frames(t, min(limit, t + 0.35))
        k = 0
        while k < len(fr) and fr[k] > quiet:
            k += 1
        return min(limit, t + k * 0.01 + pad)

    def extend_start(t: float, limit: float) -> float:
        fr = audio.frames(max(limit, t - 0.25), t)[::-1]
        k = 0
        while k < len(fr) and fr[k] > quiet:
            k += 1
        return max(limit, t - k * 0.01 - pad)

    lo = (prev_word_end + 0.05) if prev_word_end is not None else 0.0
    hi = (next_word_start - 0.08) if next_word_start is not None else words[-1]["e"] + 2
    segs = []
    start = extend_start(words[0]["s"], max(lo, words[0]["s"] - 0.4))
    kept_gaps = 0
    for a, b in zip(words, words[1:]):
        gap = b["s"] - a["e"]
        if gap > ecfg["trim_silences_over"]:
            if audio.rms(a["e"] + 0.1, b["s"] - 0.1) > 0.3 * speech:
                kept_gaps += 1  # laughter / reaction / non-speech sound: keep it
                continue
            end = extend_end(a["e"], b["s"])
            nstart = extend_start(b["s"], end)
            if nstart - end > 0.25:
                segs.append([start, end])
                start = nstart
    end = min(hi, words[-1]["e"] + ecfg["tail_breath"])
    end = max(end, extend_end(words[-1]["e"], hi))
    segs.append([start, end])

    # Snap to the frame grid so audio and video cut on identical boundaries.
    snapped = []
    for s, e in segs:
        s2, e2 = round(s * fps) / fps, round(e * fps) / fps
        if snapped and s2 - snapped[-1][1] < 0.2:
            snapped[-1][1] = e2
        elif e2 - s2 >= 1 / fps:
            snapped.append([s2, e2])

    # Remap word times to the edited timeline.
    offsets, acc = [], 0.0
    for s, e in snapped:
        offsets.append(acc)
        acc += e - s
    out_words = []
    for w in words:
        for (s, e), off in zip(snapped, offsets):
            if s - 0.05 <= w["s"] <= e:
                out_words.append({**w, "s": round(max(0.0, w["s"] - s) + off, 3),
                                  "e": round(min(w["e"], e) - s + off, 3)})
                break
    raw = snapped[-1][1] - snapped[0][0]
    return {"segments": snapped, "duration": round(acc, 3), "raw_duration": round(raw, 3),
            "removed_seconds": round(raw - acc, 2), "cuts": len(snapped) - 1,
            "kept_nonspeech_gaps": kept_gaps, "words": out_words,
            "words_dropped": len(words) - len(out_words)}
