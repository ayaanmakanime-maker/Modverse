"""Stage 12 - subtitles from the narration's word timings (voiceover/words.json).

* Phrase-level cues: <= 2 lines, <= max_chars_per_line per line, broken at sentence / clause boundaries.
* output/SPARC_SUBTITLES.srt  - complete transcript (every spoken line), for upload as Instagram captions.
* subtitles/SPARC_SUBTITLES.vtt - same cues (OpenFilm reads a .vtt beside the audio).
* subtitles/SPARC_SUBTITLES.ass - burn-in style: Manrope Bold, white, the word being spoken lit in
  SPARC purple (#B44CFF; "SPARC" itself in the magenta accent), dark outline, centred at band_center_y.
  The burn-in skips cues whose words are already on screen verbatim as kinetic type (S7 lines b11/b12),
  so the same sentence never appears twice in one frame. That rule is recorded in reports/subtitles_qc.json.
"""
import json
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
CFG = yaml.safe_load((ROOT / "configuration/sparc.yaml").read_text())
SUB = CFG["subtitles"]
W, H = CFG["video"]["width"], CFG["video"]["height"]
MAXC = SUB["max_chars_per_line"]
WORDS = json.loads((ROOT / "voiceover/words.json").read_text())
ON_SCREEN_VERBATIM = {b["id"] for b in CFG["voice"]["beats"] if b["text"].startswith("SPARC. Innovate")} | ({"b11"} if any(b["id"] == "b11" and b["text"].startswith("The future") for b in CFG["voice"]["beats"]) else set())  # S7 kinetic titles = narration

# restore punctuation the word aligner drops
for i, w in enumerate(WORDS[:-1]):
    if w["text"] == "SPARC" and WORDS[i + 1]["text"] == "the" and w["beat"] == "b05":
        w["text"] = "SPARC —"


FUNC = {"a", "an", "the", "and", "or", "to", "of", "into", "at", "with", "can", "that", "same", "we", "our", "your", "you",
        "is", "in", "on", "for", "from", "how", "what", "does", "an", "entire", "where", "just", "don't", "it's", "isn't"}


def lines_for(text: str):
    """Split into <= 2 balanced lines of <= MAXC chars (never ending a line on a function word); None if it can't fit."""
    if len(text) <= MAXC:
        return [text]
    toks = text.split(" ")
    best = None
    for k in range(1, len(toks)):
        a, b = " ".join(toks[:k]), " ".join(toks[k:])
        if len(a) <= MAXC and len(b) <= MAXC:
            score = abs(len(a) - len(b)) - (12 if re.search(r"[,;:—]$", a) else 0) + (25 if toks[k - 1].lower() in FUNC else 0)
            if best is None or score < best[0]:
                best = (score, [a, b])
    return best[1] if best else None


def seg_cost(ws, last_in_sentence):
    text = " ".join(x["text"] for x in ws)
    if lines_for(text) is None:
        return None
    c = 30.0
    end = ws[-1]["text"]
    if not last_in_sentence:
        if re.search(r"[,;:—]$", end):
            c -= 22
        elif end.lower() in FUNC:
            c += 45
        else:
            c += 8
    if len(ws) == 1:
        c += 30
    dur = ws[-1]["end"] - ws[0]["start"]
    if dur < 1.0:
        c += 40 * (1.0 - dur) + 15
    return c


def split_sentence(ws):
    """Minimum-cost partition of one sentence into cues that each fit two lines."""
    n = len(ws)
    best = [0.0] + [float("inf")] * n
    back = [0] * (n + 1)
    for j in range(1, n + 1):
        for i in range(max(0, j - 16), j):
            c = seg_cost(ws[i:j], j == n)
            if c is not None and best[i] + c < best[j]:
                best[j], back[j] = best[i] + c, i
    out, j = [], n
    while j > 0:
        out.append(ws[back[j]:j])
        j = back[j]
    return out[::-1]


def phrases():
    sents, cur = [], []
    for i, w in enumerate(WORDS):
        if cur and (cur[-1]["beat"] != w["beat"] or w["start"] - cur[-1]["end"] > 0.45):
            sents.append(cur)
            cur = []
        cur.append(w)
        if re.search(r"[.?!]$", w["text"]):
            sents.append(cur)
            cur = []
    if cur:
        sents.append(cur)
    return [seg for s in sents for seg in split_sentence(s)]


def ts(t, sep=","):
    t = max(0.0, t)
    h, r = divmod(t, 3600)
    m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d}{sep}{int(round((s - int(s)) * 1000)):03d}".replace(f"{sep}1000", f"{sep}999")


def build():
    P = phrases()
    cues = []
    for i, p in enumerate(P):
        start = p[0]["start"] - 0.05
        end = max(p[-1]["end"] + 0.3, start + 0.8)
        if i + 1 < len(P):
            end = min(end, P[i + 1][0]["start"] - 0.06)
        text = " ".join(x["text"] for x in p)
        cues.append({"i": i + 1, "start": round(start, 3), "end": round(end, 3), "beat": p[0]["beat"], "lines": lines_for(text), "words": p})
    return cues


def hexass(h, alpha="00"):
    h = h.lstrip("#")
    return f"&H{alpha}{h[4:6]}{h[2:4]}{h[0:2]}".upper()


def main():
    cues = build()
    (ROOT / "subtitles").mkdir(exist_ok=True)
    (ROOT / "output").mkdir(exist_ok=True)
    srt = "\n".join(f"{c['i']}\n{ts(c['start'])} --> {ts(c['end'])}\n" + "\n".join(c["lines"]) + "\n" for c in cues)
    (ROOT / "output/SPARC_SUBTITLES.srt").write_text(srt)
    (ROOT / "subtitles/SPARC_SUBTITLES.srt").write_text(srt)
    vtt = "WEBVTT\n\n" + "\n".join(f"{ts(c['start'], '.')} --> {ts(c['end'], '.')}\n" + "\n".join(c["lines"]) + "\n" for c in cues)
    (ROOT / "subtitles/SPARC_SUBTITLES.vtt").write_text(vtt)

    white, hi, acc, ink = "#F5F3FF", SUB["highlight"], SUB["accent"], "#080514"
    size = SUB["size"]
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Manrope,{size},{hexass(white)},{hexass(white)},{hexass(ink, '30')},{hexass(ink, '70')},-1,0,0,0,100,100,0.5,0,1,3.2,2.5,5,80,80,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    skipped = []
    for c in cues:
        if c["beat"] in ON_SCREEN_VERBATIM:
            skipped.append({"cue": c["i"], "beat": c["beat"], "text": " / ".join(c["lines"])})
            continue
        ws = c["words"]
        # map words to lines
        n1 = len(c["lines"][0].split(" "))
        for k, w in enumerate(ws):
            a = c["start"] if k == 0 else w["start"]
            b = ws[k + 1]["start"] if k + 1 < len(ws) else c["end"]
            parts = []
            for j, x in enumerate(ws):
                t = x["text"]
                if j == k:
                    col = acc if t.startswith("SPARC") else hi
                    t = f"{{\\c{hexass(col)}\\3c{hexass('#170D45')}}}{t}{{\\c{hexass(white)}\\3c{hexass(ink)}}}"
                parts.append(t)
                if j == n1 - 1 and j < len(ws) - 1:
                    parts.append("\\N")
            txt = " ".join(parts).replace(" \\N ", "\\N")
            fade = "\\fad(90,0)" if k == 0 else ""
            ev.append(f"Dialogue: 0,{ts(a, '.')[:-1]},{ts(b, '.')[:-1]},Sub,,0,0,0,,{{\\an5\\pos({W // 2},{SUB['band_center_y']}){fade}}}{txt}")
    (ROOT / "subtitles/SPARC_SUBTITLES.ass").write_text(head + "\n".join(ev) + "\n")

    qc = {
        "cues_total": len(cues), "cues_burned": len(cues) - len(skipped), "skipped_in_burn_in": skipped,
        "max_lines": max(len(c["lines"]) for c in cues), "max_chars_per_line": max(len(l) for c in cues for l in c["lines"]),
        "min_duration_s": round(min(c["end"] - c["start"] for c in cues), 3),
        "max_cps": round(max(sum(len(l) for l in c["lines"]) / (c["end"] - c["start"]) for c in cues), 1),
        "overlaps": sum(1 for a, b in zip(cues, cues[1:]) if a["end"] > b["start"]),
    }
    (ROOT / "reports").mkdir(exist_ok=True)
    (ROOT / "reports/subtitles_qc.json").write_text(json.dumps(qc, indent=1))
    print(json.dumps(qc, indent=1))
    print(srt[:1600])


if __name__ == "__main__":
    main()
