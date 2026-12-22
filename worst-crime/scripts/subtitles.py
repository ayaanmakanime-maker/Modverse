"""Build the subtitle files from the word timings of the untouched audio.

The words are the resolved transcript of audio.mp3 (analysis/transcript.json lists every place where the two speech
models disagreed and which reading was used). They are split into the reader's own phrases; each phrase is timed from
its first word to its last and held a little after the last word so it can be read.
"5-8-10" is shown as 5:8-10, read here as a verse reference; that reading is an interpretation.

Writes:
  renders/CRIME_Subtitles.srt   plain SRT for players and platforms
  renders/crime_subs.ass        the burned-in style: Bangers, white with a heavy dark ink outline, lower third
"""
import json, re, difflib, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
LINES = [
    "The worst crime in all of mankind.",
    "They caught this man,",
    "we all know who he is.",
    "It was the strangest thing we'd all seen in years.",
    "They arrested him on his way to the gym,",
    "and there's a lot of confusion about what he did.",
    "See, he slept with that girl,",
    "and she had his kid,",
    "and the kid didn't know who his father is,",
    "and the good book states that's a hell of a sin.",
    "A man must provide, that's 5:8-10.",
    "It was the prettiest court,",
    "an all-female jury,",
    "and a lot of us said, that's a stitch-up, surely,",
    "but the female judge and all the law girlies,",
    "the verdict arrived in just one minute thirty.",
    "And all my brothers, we cried at the sentence.",
    "They rushed through the bill with such evil intention,",
    "said, from this day forth, all men who are dads",
    "who do not give up all that they have,",
    "in blood, sweat, and tears, and physical pain,",
    "to raise a child in God's good name,",
    "must live out their lives in permanent shame,",
    "must risk their health and be labelled insane,",
    "for feeling the burden of an unwanted life",
    "is a dangerous promise to make.",
    "And his wife shall not be responsible or held in contempt.",
    "And at this part, a chill to my spine was sent",
    "when they chose castration as punishment.",
    "If he can't raise a child or can't close his legs,",
    "then his right to create is forfeit, she said.",
    "And with tears in his eyes, he said,",
    "I'm sorry, but don't tell me what to do with my body.",
    "Then the lights came on,",
    "and the walls collapsed,",
    "and the audience cheered,",
    "and everyone clapped,",
    "and the all-woman jury sat back and relaxed,",
    "and some pregnant woman sat right at the back.",
    "She turned to the camera",
    "with blood in her hands,",
    "said, your body is yours?",
    "Oh, you do understand.",
]
SPELL = {}


def norm(w):
    w = re.sub(r"[^a-z0-9']", "", w.lower().replace("’", "'"))
    return SPELL.get(w, w)


def build():
    words = json.load(open(ROOT / "analysis/word_timestamps.json"))["words"]
    end = json.load(open(ROOT / "config/film.json"))["scenes"][-1]["end"]
    wt = [norm(w["w"]) for w in words]
    toks, owner = [], []
    for i, line in enumerate(LINES):
        for w in line.split():
            toks.append(norm(w)); owner.append(i)
    # every transcript word must be on screen: the lines are the transcript, re-broken
    assert [t for t in toks if t] == [t for t in wt if t], [(a, b) for a, b in zip([t for t in toks if t], [t for t in wt if t]) if a != b][:5]
    sm = difflib.SequenceMatcher(a=toks, b=wt, autojunk=False)
    first, last = {}, {}
    for a, b, n in sm.get_matching_blocks():
        for k in range(n):
            i = owner[a + k]
            first.setdefault(i, words[b + k]["s"]); last[i] = words[b + k]["e"]
    cues = [[max(0.0, first[i] - 0.06), last[i] + 0.4, line] for i, line in enumerate(LINES)]
    for i in range(len(cues) - 1):  # never overlap the next line; keep each on screen at least 0.8 s where there is room
        cues[i][1] = min(max(cues[i][1], cues[i][0] + 0.8), cues[i + 1][0] - 0.04)
    cues[-1][1] = min(cues[-1][1] + 0.4, end - 0.5)
    return cues


def wrap(line, most=26):
    """Lines over 26 characters break in two at the most even point, preferring a comma."""
    w = line.split()
    if len(line) <= most or len(w) < 3:
        return [line]
    keep = {("one", "minute"), ("law", "girlies"), ("good", "book"), ("close", "his"), ("5:8-10.", "")}  # never split these
    ok = [i for i in range(1, len(w)) if (w[i - 1].lower(), w[i].strip(",.?").lower()) not in keep]
    best = min(ok, key=lambda i: abs(len(" ".join(w[:i])) - len(" ".join(w[i:]))) - (10 if w[i - 1].endswith(",") else 0))
    return [" ".join(w[:best]), " ".join(w[best:])]


def ts_srt(t):
    ms = round(t * 1000); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def ts_ass(t):
    cs = round(t * 100); h, cs = divmod(cs, 360000); m, cs = divmod(cs, 6000); s, cs = divmod(cs, 100)
    return f"{h}:{m:02}:{s:02}.{cs:02}"


def main():
    cues = build()
    out = ROOT / "renders"; out.mkdir(exist_ok=True)
    srt = "\n".join(f"{i + 1}\n{ts_srt(s)} --> {ts_srt(e)}\n{chr(10).join(wrap(t))}\n" for i, (s, e, t) in enumerate(cues))
    (out / "CRIME_Subtitles.srt").write_text(srt, encoding="utf-8")
    # 1080x1920 script space; alignment 2 = bottom centre. MarginV 300 keeps the text above the phone UI zone of a reel.
    # Outline colour is the film's ink (#120c1f, written BGR in ASS).
    head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Line,Bangers,112,&H00FFFFFF,&H00FFFFFF,&H001F0C12,&H96000000,0,0,0,0,100,100,2,0,1,9,4,2,60,60,280,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    nl = "\\N"  # ASS hard line break
    ev = "".join(f"Dialogue: 0,{ts_ass(s)},{ts_ass(e)},Line,,0,0,0,,{nl.join(wrap(t))}\n" for s, e, t in cues)
    (out / "crime_subs.ass").write_text(head + ev, encoding="utf-8")
    print(f"{len(cues)} cues, {cues[0][0]:.2f}-{cues[-1][1]:.2f}s")


if __name__ == "__main__":
    main()
