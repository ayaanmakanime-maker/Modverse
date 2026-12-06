"""Brand-safety screen for candidate moments (campaign: never portray TJR in a negative light,
no hate farming, no reputation-damaging edits).

- exclude: slurs, mocking people for their name/ethnicity/looks. These never become clips.
- penalize + flag for review: gambling talk, insults aimed at viewers/people, heavy profanity.
"""
from __future__ import annotations

import re

SLURS = [r"\bretard(ed|s)?\b", r"\bfag(got|s)?\b", r"\bn[i1]gg", r"\btrann(y|ies)\b", r"\bchink", r"\bspic\b",
         r"\bkike\b", r"\bpaki\b"]
MOCKING = [r"\b(person|people|anyone|guy|guys|girl|girls|nobody|no one)\b[^.?!]{0,25}\b(named|called)\b",
           r"\b(smell|smells) like (shit|ass)\b", r"\bugly as\b"]
INSULTS = [r"\bidiots?\b", r"\bdumbass(es)?\b", r"\bmorons?\b", r"\bnumb ?nuts\b", r"\blosers?\b", r"\bclowns?\b",
           r"\bbrain ?dead\b", r"\bstupid (people|ass)\b", r"\bpieces? of shit\b"]
GAMBLING = [r"\bgambl(e|ing|er)\b", r"\bcasino\b", r"\bstake\.com\b", r"\bon stake\b", r"\bslots?\b", r"\bblackjack\b",
            r"\broulette\b", r"\bsports ?bet", r"\bparlay\b", r"\bcrash game\b"]
PROFANITY = re.compile(r"\b(fuck\w*|shit\w*|bitch\w*|ass(hole)?s?|damn|dick\w*|pussy|cunt)\b", re.I)


def screen(text: str, duration: float) -> dict:
    t = text.lower()
    res = {"exclude": None, "penalty": 0.0, "flags": []}
    if any(re.search(p, t) for p in SLURS):
        res["exclude"] = "contains a slur"
        return res
    if any(re.search(p, t) for p in MOCKING):
        res["exclude"] = "mocks someone by name/appearance (negative light / hate-farming risk)"
        return res
    ins = sum(len(re.findall(p, t)) for p in INSULTS)
    if ins:
        res["penalty"] += min(15, 8 * ins)
        res["flags"].append("insults people/viewers: may portray TJR negatively")
    gam = sum(len(re.findall(p, t)) for p in GAMBLING)
    if gam:
        res["penalty"] += 15
        res["flags"].append("gambling reference: negative-light risk and Instagram may limit reach")
    prof = len(PROFANITY.findall(t))
    per_min = prof / max(duration / 60, 0.25)
    if per_min > 6:
        res["penalty"] += min(10, per_min)
        res["flags"].append(f"heavy profanity ({prof} in {duration:.0f}s): Instagram may limit reach")
    return res


def clean_sentence(s: str) -> bool:
    t = s.lower()
    return not (PROFANITY.search(t) or any(re.search(p, t) for p in SLURS + MOCKING + INSULTS))
