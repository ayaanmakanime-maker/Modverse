"""Burned-in subtitles (ASS) built only from words in TJR's transcribed audio.

Short phrases, white Montserrat Bold with a black outline, one muted-yellow
emphasis word at most per phrase, kept inside Instagram's safe area and below
the face. Phrases ease in (subtitles.animate = "pop", 90 ms; "none" turns it off); never flashing.
"""
from __future__ import annotations

import re
from pathlib import Path

from .categories import HYPO
from .util import hex_to_ass

EMPHASIS = {
    "never", "always", "biggest", "worst", "best", "only", "money", "million", "millions", "discipline",
    "patience", "patient", "mistake", "mistakes", "lost", "lose", "losing", "profit", "profitable", "risk",
    "rules", "rule", "consistent", "consistency", "emotions", "emotional", "fear", "greed", "quit",
    "everything", "nothing", "nobody", "truth", "secret", "liquidity", "funded", "blew", "broke",
    "hardest", "easy", "simple", "insane", "crazy", "stop", "important", "key", "free", "freedom",
    "plan", "strategy", "process", "journal", "confidence", "ego", "revenge", "overtrading",
}
TRADING_TERMS = {"tjr", "fvg", "ict", "nq", "es", "smt", "nasdaq", "s&p", "futures", "stop", "liquidity"}


MONEY_RE = re.compile(r"^\$?\d[\d,.]*(k|K|grand)?$|^\$")
LOSS_W = {"lost", "lose", "losing", "down", "loss", "red", "liquidated", "blew", "minus"}
GAIN_W = {"made", "make", "making", "up", "profit", "green", "won", "win", "banked", "plus", "paid"}


def money_kind(words: list[dict], k: int, hypo: bool = False) -> str | None:
    """'gain' / 'loss' for a money figure he says right after a win/loss verb, else None.
    With hypo=True, 'hypo' for an amount he only could/would have made (never highlighted)."""
    core = words[k]["w"].strip(".,!?\"'")
    if not (core.startswith("$") or (MONEY_RE.match(core) and k + 1 < len(words)
                                     and words[k + 1]["w"].lower().strip(".,!?") in {"k", "grand", "thousand", "dollars"})):
        return None
    before = " ".join(x["w"] for x in words[max(0, k - 8):k]).lower()
    if HYPO.search(before):
        return "hypo" if hypo else None  # "could have made $300,000": not money he had, so no colour
    for j in range(k - 1, max(-1, k - 5), -1):
        w = re.sub(r"[^\w]", "", words[j]["w"].lower())
        if w in LOSS_W:
            return "loss"
        if w in GAIN_W:
            return "gain"
    return None


def chunk(words: list[dict], max_words: int, max_chars: int) -> list[list[dict]]:
    chunks, cur = [], []
    for w in words:
        if cur:
            text_len = len(" ".join(x["w"] for x in cur + [w]))
            prev = cur[-1]
            brk = (len(cur) >= max_words or bool(w.get("teaser")) != bool(prev.get("teaser")) or text_len > max_chars or w["s"] - prev["e"] > 0.4
                   or w.get("seg") != prev.get("seg")
                   or re.search(r"[.?!]$", prev["w"]) or (re.search(r"[,;:]$", prev["w"]) and len(cur) >= 2))
            if brk:
                chunks.append(cur)
                cur = []
        cur.append(w)
    if cur:
        chunks.append(cur)
    return chunks


def _display(word: str) -> str:
    w = re.sub(r"[.,;:]+$", "", word)
    return w.replace("\\", "").replace("{", "(").replace("}", ")")


def _emph_index(ch: list[dict]) -> int | None:
    best, best_rank = None, 0
    for k, w in enumerate(ch):
        core = re.sub(r"[^\w$%&]", "", w["w"].lower())
        rank = 3 if re.search(r"\d", core) else 2 if core in EMPHASIS else 1 if core in TRADING_TERMS else 0
        if rank > best_rank:
            best, best_rank = k, rank
    return best


def wrap_headline(text: str, width: int = 24) -> str:
    """Up to 3 balanced lines (no lone word on the last line); never truncated, since a cut
    headline can change its meaning."""
    words = text.split()
    greedy, cur = [], ""
    for w in words:
        if cur and len(cur) + 1 + len(w) > width:
            greedy.append(cur); cur = w
        else:
            cur = f"{cur} {w}".strip()
    greedy.append(cur)
    n = len(greedy)
    best, best_cost = greedy, None
    if 1 < n <= 3:
        import itertools
        for cuts in itertools.combinations(range(1, len(words)), n - 1):
            lines = [" ".join(words[a:b]) for a, b in zip((0,) + cuts, cuts + (len(words),))]
            if max(len(x) for x in lines) > width:
                continue
            cost = max(len(x) for x in lines) - min(len(x) for x in lines)
            if best_cost is None or cost < best_cost:
                best, best_cost = lines, cost
    return "\\N".join(_display(x) for x in best)


def build_ass(words: list[dict], path: Path, scfg: dict, y_for_time, duration: float,
              out_w: int = 1080, out_h: int = 1920, headline: str | None = None,
              headline_y: int = 225, money_colors: bool = True) -> list[str]:
    """Write the .ass file; return the list of displayed phrases (for QC)."""
    white = hex_to_ass(scfg["text_color"])
    hl = hex_to_ass(scfg["highlight_color"])
    green = hex_to_ass(scfg.get("gain_color", "#3DDC84"))
    red = hex_to_ass(scfg.get("loss_color", "#FF4D4D"))
    kinds = {id(w): money_kind(words, k, hypo=True) for k, w in enumerate(words)}
    if not money_colors:
        kinds = {i: v for i, v in kinds.items() if v == "hypo"}
    outline = hex_to_ass(scfg["outline_color"])
    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {out_w}
PlayResY: {out_h}
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,{scfg['font']},{scfg['size']},{white},{white},{outline},&H64000000,-1,0,0,0,100,100,0,0,1,{scfg['outline']},1.5,5,90,90,0,1
Style: Head,{scfg['font']},{scfg.get('headline_size', 60)},{white},{white},&H40000000,&H00000000,-1,0,0,0,100,100,0,0,3,16,0,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

    def t(x: float) -> str:
        x = max(0.0, x)
        h, r = divmod(x, 3600)
        m, s = divmod(r, 60)
        return f"{int(h)}:{int(m):02d}:{s:05.2f}"

    chunks = chunk(words, scfg["max_words"], scfg["max_chars"])
    lines, shown = [], []
    for k, ch in enumerate(chunks):
        start = ch[0]["s"]
        nxt = chunks[k + 1][0]["s"] if k + 1 < len(chunks) else duration
        end = min(nxt, ch[-1]["e"] + 0.6, duration)
        if end - start < 0.3:
            end = min(nxt, start + 0.3, duration)
        plain = [w for w in ch if kinds.get(id(w)) != "hypo"]  # a hypothetical amount stays white
        e = _emph_index(plain)
        emph = ch.index(plain[e]) if e is not None else None
        parts = []
        money = {i: kinds.get(id(w)) for i, w in enumerate(ch) if kinds.get(id(w)) in ("gain", "loss")}
        for i, w in enumerate(ch):
            d = _display(w["w"])
            if i in money:
                col = green if money[i] == "gain" else red
                parts.append(f"{{\\c{col}}}{d}{{\\c{white}}}")
            elif i == emph and not money:
                parts.append(f"{{\\c{hl}}}{d}{{\\c{white}}}")
            else:
                parts.append(d)
        text = " ".join(parts)
        y = int(y_for_time((start + end) / 2))
        anim = ""
        if scfg.get("animate", "pop") == "pop":  # each phrase eases in: 92% -> 100% over 90 ms, short fade; no flashing
            anim = "\\fad(60,0)\\fscx92\\fscy92\\t(0,90,\\fscx100\\fscy100)"
        lines.append(f"Dialogue: 0,{t(start)},{t(end)},Cap,,0,0,0,,{{\\an5\\pos({out_w // 2},{y}){anim}}}{text}")
        shown.append(" ".join(_display(w["w"]) for w in ch))
    if headline:
        # A long headline would need 3 lines and spill onto the chart below the band: set it a size
        # smaller so it fits in 2 lines, and lift it if it still needs 3.
        text, fs, y = wrap_headline(headline), "", headline_y
        for scale, width in ((0.85, 28), (0.72, 33)):
            if text.count("\\N") < 2:
                break
            text = wrap_headline(headline, width=width)
            fs = f"\\fs{int(scfg.get('headline_size', 60) * scale)}"
        if text.count("\\N") >= 2:
            y -= 18 * (text.count("\\N") - 1)
        lines.insert(0, f"Dialogue: 1,{t(0)},{t(duration)},Head,,0,0,0,,{{\\an5\\pos({out_w // 2},{y}){fs}}}{text}")
    path.write_text(header + "\n".join(lines) + "\n")
    return shown
