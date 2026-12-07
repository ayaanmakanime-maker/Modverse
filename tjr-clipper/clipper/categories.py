"""What kind of moment is this, and how good is it, in plain editorial terms.

Five content categories (the daily mix is drawn across them, see `mix`):
    funny               reactions, banter, jokes, disbelief
    financial_drama     real wins/losses he talks about live ("I just lost $70,000")
    psychology          fear, greed, discipline, patience, ego, tilt
    lifestyle_motivation money, cars, family, grind, freedom, success
    education           setups, levels, risk, how he trades

`money_facts` pulls the dollar amounts he actually says, with the verb he used (lost / down / made /
up), so headlines and subtitle colours can never claim more than he said: "up $5K" stays unrealised,
"made $5K" is realised, and "sim"/"demo"/"paper" accounts are marked as such.

Scores are editorial heuristics over his own words, not predictions of views.
"""
from __future__ import annotations

import math
import re

CATEGORIES = ["funny", "financial_drama", "psychology", "lifestyle_motivation", "education"]
LABELS = {"funny": "Funny moment", "financial_drama": "Financial drama", "psychology": "Trading psychology",
          "lifestyle_motivation": "Lifestyle & motivation", "education": "Trading education"}
DEFAULT_MIX = {"funny": 0.30, "financial_drama": 0.25, "psychology": 0.20, "lifestyle_motivation": 0.15,
               "education": 0.10}

PATTERNS = {
    "funny": [r"\bhaha+\b", r"\blol\b", r"\blmao\b", r"\bbruh\b", r"\bno way\b",
              r"\boh my god\b", r"\bwhat the\b", r"\bjoke|joking\b", r"\bfunny\b", r"\blaugh", r"\bi'?m dead\b",
              r"\bhilarious\b", r"\bridiculous\b", r"\bstupid\b", r"\bdumb\b", r"\bshut up\b",
              r"\bholy\b", r"\bbro what\b", r"\bare you serious\b", r"\bcrazy\b", r"\bwild\b"],
    "financial_drama": [r"\blost\b", r"\blose\b", r"\bdown \$?\d", r"\bup \$?\d", r"\bmade \$?\d", r"\bracks\b",
                        r"\bgrand\b", r"\bliquidat", r"\bstopped out\b", r"\bblew\b", r"\bp ?(&|and) ?l\b",
                        r"\bprofit\b", r"\bpayout\b", r"\bgreen day\b", r"\bred day\b", r"\bbiggest (win|loss)\b",
                        r"\$\s?\d"],
    "psychology": [r"\bfear\b", r"\bgreed", r"\bemotion", r"\bmindset\b", r"\bpsycholog", r"\brevenge\b",
                   r"\bfomo\b", r"\bovertrad", r"\bego\b", r"\bpatien", r"\btilt", r"\bdisciplin",
                   r"\bconfiden", r"\bfrustrat", r"\bimpulsive\b", r"\bgamble|gambling\b", r"\bhuman nature\b",
                   r"\bstick to\b", r"\byour (plan|rules|analysis|strategy)\b"],
    "lifestyle_motivation": [r"\bcar\b", r"\bhouse\b", r"\btravel", r"\bfamily\b", r"\bwife\b", r"\bkids?\b",
                             r"\bgym\b", r"\brich\b", r"\bfreedom\b", r"\bdream", r"\bgrind", r"\bwork hard",
                             r"\bquit (my|your) job\b", r"\bcollege\b", r"\bsuccess", r"\bmillionaire\b",
                             r"\bwatch\b", r"\bvacation\b", r"\blife\b", r"\bparents?\b", r"\bnever give up\b",
                             r"\bgoals?\b", r"\bbelieve\b"],
    "education": [r"\bsetup\b", r"\bentry\b", r"\bliquidity\b", r"\bfvgs?\b", r"\bfair value gap",
                  r"\border blocks?\b", r"\bstructure\b", r"\brisk to reward\b", r"\br ?r\b", r"\bstop ?loss\b",
                  r"\btake profit\b", r"\bcandles?\b", r"\blevels?\b", r"\bsupport\b", r"\bresistance\b",
                  r"\bhigher (high|low)s?\b", r"\blower (high|low)s?\b", r"\bsession\b", r"\bnq\b", r"\bes\b",
                  r"\bnasdaq\b", r"\btimeframe\b", r"\bbacktest", r"\bposition siz"],
}
EMOTION = [r"\bno way\b", r"\boh my god\b", r"\bholy\b", r"\bi can'?t believe\b", r"\bunbelievable\b",
           r"\bpain(ful)?\b", r"\bhurts?\b", r"\bsick\b", r"\blet'?s go+\b", r"\bnooo+\b", r"\bplease\b",
           r"\bi swear\b", r"\bscared\b", r"\bnervous\b", r"\bangry\b", r"\bmad\b", r"\bupset\b",
           r"\bhappy\b", r"\bproud\b", r"\bregret"]

AMOUNT = re.compile(
    r"(?P<amt>\$\s?\d[\d,]*(?:\.\d+)?\s?(?:k|K|m|M|million|thousand|grand)?|\b\d[\d,]*(?:\.\d+)?\s?(?:k|K|grand|thousand|million)\b(?: dollars)?)")
LOSS = re.compile(r"\b(lost|lose|losing|down|loss|red|liquidated|blew|stopped out|gave back|minus)\b", re.I)
GAIN = re.compile(r"\b(made|make|making|up|profit|green|won|win|banked|secured|took|plus|paid)\b", re.I)
SIM = re.compile(r"\b(sim|simulated|demo|paper|eval(uation)?|practice)\b", re.I)


def _n(patterns: list[str], text: str) -> int:
    return sum(len(re.findall(p, text)) for p in patterns)


def parse_amount(s: str) -> float | None:
    t = s.lower().replace("$", "").replace(",", "").replace("dollars", "").strip()
    m = re.match(r"(\d+(?:\.\d+)?)\s*(k|grand|thousand|m|million)?", t)
    if not m:
        return None
    v = float(m.group(1))
    mult = {"k": 1e3, "grand": 1e3, "thousand": 1e3, "m": 1e6, "million": 1e6}.get(m.group(2) or "", 1)
    return v * mult


def fmt_amount(v: float) -> str:
    if v >= 1e6:
        return f"${v / 1e6:.1f}M".replace(".0M", "M")
    return f"${v:,.0f}"


HYPO = re.compile(r"\b(could|would|should|might|may)(n't)? (have|'ve)\b|\b(could|would|should|might)'ve\b|"
                  r"\bif (i|we|you|it|this|that)\b|\b(gonna|going to|will|i'll|we'll|i'd|we'd)\b|\bpotentially\b")


def money_facts(text: str) -> list[dict]:
    """Dollar amounts he says, each with the verb next to it. Only amounts of $500+ with a clear
    gain/loss verb within 4 words before the amount count as a 'fact'."""
    out = []
    for m in AMOUNT.finditer(text):
        raw = m.group("amt").strip()
        v = parse_amount(raw)
        if v is None or v < 500:
            continue
        if not raw.startswith("$") and not re.search(r"(k|grand|thousand|million|dollars)", raw, re.I):
            continue
        before = text[max(0, m.start() - 40):m.start()]
        verb_win = " ".join(before.split()[-4:])
        lv, gv = LOSS.search(verb_win), GAIN.search(verb_win)
        if not (lv or gv):
            continue
        kind = "loss" if lv and (not gv or lv.start() > gv.start()) else "gain"
        verb = (lv if kind == "loss" else gv).group(1).lower()
        around = text[max(0, m.start() - 120):m.end() + 120]
        # "I lost $70,000" / "we're up 20 grand": he is talking about his own P&L (headline-safe)
        first_person = bool(re.search(r"\b(i|i'm|i've|i'd|we|we're|we've|my)\b(\s+\w+){0,2}\s*$", " ".join(before.split()[-5:]).lower())
                            ) and bool(re.search(r"\b(lost|lose|down|made|up|profit|won|banked|took|liquidated|blew)\s+(like\s+|about\s+|over\s+)?$", before.lower()))
        # "I could have made $300,000" / "if we hit TP I'll be up 70k": not money he made or lost
        hypothetical = bool(HYPO.search(" ".join(before.split()[-8:]).lower()))
        first_person = first_person and not hypothetical
        out.append({"amount": v, "text": raw, "pretty": fmt_amount(v), "kind": kind, "verb": verb,
                    "realised": not hypothetical and verb in {"lost", "made", "won", "banked", "secured", "took",
                                                              "liquidated", "blew", "stopped out", "paid"},
                    "hypothetical": hypothetical,
                    "simulated": bool(SIM.search(around)), "first_person": first_person, "pos": m.start()})
    return out


def classify(text: str) -> dict:
    t = text.lower()
    raw = {c: _n(p, t) for c, p in PATTERNS.items()}
    facts = money_facts(text)
    raw["financial_drama"] += 3 * len(facts)
    if "!" in text:
        raw["funny"] += min(3, text.count("!"))
    words = max(1, len(t.split()))
    dens = {c: v / (words / 100) for c, v in raw.items()}
    # the technical bucket only wins when it clearly dominates
    dens["education"] *= 0.7
    best = max(dens, key=dens.get)
    if dens[best] < 0.5:
        best = "psychology" if raw["psychology"] else "education" if raw["education"] else "funny"
    ranked = sorted(dens, key=dens.get, reverse=True)
    return {"category": best, "secondary": ranked[1] if ranked[0] == best else ranked[0],
            "density": {k: round(v, 2) for k, v in dens.items()}, "money": facts}


def emotion(text: str, dur: float) -> float:
    t = text.lower()
    e = _n(EMOTION, t) + text.count("!") + 2 * len(money_facts(text))
    return min(1.0, e / max(1.0, dur / 8) * 0.5)


def rubric(parts: dict) -> dict:
    """100-point editorial score: hook 30, retention 25, entertainment 20, appeal 15, payoff 10.
    `parts` holds 0-1 sub-scores."""
    w = {"hook": 30, "retention": 25, "entertainment": 20, "appeal": 15, "payoff": 10}
    pts = {k: round(w[k] * max(0.0, min(1.0, parts.get(k, 0))), 1) for k in w}
    return {"total": round(sum(pts.values()), 1), "points": pts}


# ---------------------------------------------------------------- category mix

def mix(perf: dict | None, base: dict | None = None, min_share: float = 0.05, strength: float = 0.5,
        prior_n: int = 8) -> dict:
    """Target share per category. Starts at the experimental 30/25/20/15/10 split; once real
    performance exists, shifts toward categories that beat the median, shrunk toward the prior
    (a category needs several posts before it moves much) and never below `min_share`, so every
    category keeps being tested."""
    base = dict(base or DEFAULT_MIX)
    if not perf:
        return base
    logs = {c: v["mean_log_views"] for c, v in perf.items() if v.get("n")}
    if len(logs) < 2:
        return base
    med = sorted(logs.values())[len(logs) // 2]
    out = {}
    for c, b in base.items():
        p = perf.get(c) or {}
        n = p.get("n", 0)
        lift = (p.get("mean_log_views", med) - med) * n / (n + prior_n)
        out[c] = b * math.exp(strength * lift)
    tot = sum(out.values())
    out = {c: max(min_share, v / tot) for c, v in out.items()}
    tot = sum(out.values())
    return {c: round(v / tot, 3) for c, v in out.items()}
