"""Brand-safety screen for candidate moments (campaign: never portray TJR in a negative light,
no hate farming, no reputation-damaging edits).

- exclude: slurs, mocking people for their name/ethnicity/looks. These never become clips.
- penalize + flag for review: gambling talk (incl. slot-machine terms), sponsor/promo-code plugs,
  insults aimed at viewers/people, heavy profanity. The daily runner never picks gambling or sponsor moments.
"""
from __future__ import annotations

import re

SLURS = [r"\bretard(ed|s)?\b", r"\bfag(got|s)?\b", r"\bn[i1]gg", r"\btrann(y|ies)\b", r"\bchink", r"\bspic\b",
         r"\bkike\b", r"\bpaki\b"]
MOCKING = [r"\b(person|people|anyone|guy|guys|girl|girls|nobody|no one)\b[^.?!]{0,25}\b(named|called)\b",
           r"\b(chinese|asian|indian|mexican|black|white) (cheeks|grip\w*|ass)\b",
           r"\b(smell|smells) like (shit|ass)\b", r"\bugly as\b"]
INSULTS = [r"\bidiots?\b", r"\bdumbass(es)?\b", r"\bmorons?\b", r"\bnumb ?nuts\b", r"\blosers?\b", r"\bclowns?\b",
           r"\bbrain ?dead\b", r"\bstupid (people|ass)\b", r"\bpieces? of shit\b"]
GAMBLING = [r"\bgambl(e|ing|er)\b", r"\bcasino\b", r"\bstake\.com\b", r"\bon stake\b", r"\bslots?\b", r"\bblackjack\b",
            r"\broulette\b", r"\bsports ?bet", r"\bparlay\b", r"\bcrash game\b",
            # slot-machine talk (streams titled "trading" sometimes switch to slots)
            r"\bwilds?\b", r"\bsticky\b", r"\bscatters?\b", r"\bfree spins?\b", r"\bspins?\b", r"\bbonus (buy|buys|round)\b",
            r"\bbonus(es)?\b", r"\bmax win\b", r"\bmultipliers?\b", r"\bjackpot\b", r"\bverses\b", r"\bbet (size|volume)\b",
            r"\bplace (a |the )?bet\b", r"\bwe'?re due\b", r"\bso due\b",
            # the MOON betting app (1000x leverage "trading")
            r"\b(on|in|use|using|open) moon\b", r"\b1000 ?x\b"]
# Sponsor / affiliate plugs: a third-party ad inside a campaign clip (and it isn't TJR's story)
SPONSOR = [r"\b(my|promo|discount|affiliate) code\b", r"\buse code\b", r"\bcode [a-z]*tjr\b", r"\blink (is )?in (my |the )?bio\b",
           r"\b(lucid|apex|topstep|tradeify|alpha futures|funded ?next|take ?profit trader|my ?funded ?futures|mffu)\b",
           r"\bsponsor(ed)?\b", r"\b\d+ ?% off\b"]
# Claims about real people (gossip, crimes, affairs) and drug talk: a clip can't verify them, and
# they put TJR (and the campaign) at reputational and defamation risk. Never clipped.
ALLEGATIONS = [r"\b(chinese |russian )?spy\b", r"\bhave sex with\b", r"\bhad sex with\b", r"\baffair\b",
               r"\bcheat(ed|ing) on (his|her)\b", r"\b(is|was) a (scammer|fraud|criminal|pedo\w*)\b",
               r"\bgo(es|ing)? to jail\b", r"\barrested\b"]
DRUGS = [r"\b(roids|royds|steroids?|peptides?|trt|cocaine|coke|xanax|adderall|weed|edibles?)\b"]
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
    if any(re.search(p, t) for p in ALLEGATIONS):
        res["exclude"] = "claims about a real person (gossip/allegation: defamation and negative-light risk)"
        return res
    if any(re.search(p, t) for p in DRUGS):
        res["exclude"] = "drug or steroid talk (negative light)"
        return res
    ins = sum(len(re.findall(p, t)) for p in INSULTS)
    if ins:
        res["penalty"] += min(15, 8 * ins)
        res["flags"].append("insults people/viewers: may portray TJR negatively")
    gam = sum(len(re.findall(p, t)) for p in GAMBLING)
    if gam:
        res["penalty"] += 15
        res["flags"].append("gambling reference: negative-light risk and Instagram may limit reach")
    if any(re.search(p, t) for p in SPONSOR):
        res["penalty"] += 15
        res["flags"].append("sponsor / promo-code plug: a third-party ad, not TJR's story")
    prof = len(PROFANITY.findall(t))
    per_min = prof / max(duration / 60, 0.25)
    if per_min > 6:
        res["penalty"] += min(10, per_min)
        res["flags"].append(f"heavy profanity ({prof} in {duration:.0f}s): Instagram may limit reach")
    return res


def clean_sentence(s: str) -> bool:
    t = s.lower()
    return not (PROFANITY.search(t) or any(re.search(p, t) for p in SLURS + MOCKING + INSULTS))
