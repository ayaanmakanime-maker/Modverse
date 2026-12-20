"""Build the subtitle files from the word timings of the untouched audio.

The words are the transcript of audio.mp3 (analysis/transcript.json), every word kept, profanity included.
They are split into the poem's own lines (" / " joins two quick lines into one two-line cue); each line is timed from its first word to its last
(analysis/word_timestamps.json), held a little after the last word so it can be read.

Writes:
  renders/Afterlife_Subtitles.srt   plain SRT for players and platforms
  renders/afterlife_subs.ass        the burned-in style: Lora Bold, white, centred, lower third (~y 1500/1920)
"""
import json, re, difflib, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
LINES = [
    "You wake up in the afterlife",
    "They say, hey, how did it go?",
    "You blink away the haze",
    "The banner reads, welcome home",
    "And they say, come on child, tell us",
    "We're all dying to know",
    "You say, ah, I'm not the one to ask",
    "Wasn't that special?",
    "They gasp in shock, the music stops",
    "Turn all pale and cold",
    "They say, I think you're just overwhelmed",
    "You'll realise in a moment",
    "You say, nah, I mean it was kind of shit",
    "I was born, I lived, got old",
    "Just working every fucking day",
    "Bought the dream they sold",
    "And never had a penny spare",
    "Barely owned a home",
    "Always felt so undermined",
    "Like something had been stolen",
    "And that prick from work or school",
    "Or ex or dad, someone",
    "You know, always twisting knives",
    "Little cuts and adding salt",
    "So you asked me how I lived? / I didn't",
    "There you fucking go",
    "The silence is profound",
    "Almost lasts an hour",
    "They say, oh my child, oh my heart",
    "Did you not see your power?",
    "They say, what about the trees?",
    "The trees we painted just for you",
    "Did you not love the trees?",
    "Should we have made them blue?",
    "Should we have made you rich and worshipped?",
    "Then what would you do?",
    "Would it have made the sun set softer?",
    "Then would you be soothed?",
    "Did we not give you friends to love",
    "And love to lie with you?",
    "You speak only of objects and anger",
    "Things that can't belong to you",
    "And disavow your heart and soul",
    "The only things that do",
    "You say you didn't live",
    "Okay, no, no, no / Then tell me who",
    "Is everyone they're mourning for",
    "Dressed in black for who?",
    "In tears and strength of beauty",
    "In that ancient shade of blue",
    "Blue within the sky and ocean",
    "You've been grieving just for you",
    "You say, I'm sorry you were distracted",
    "And missed all of the clues",
    "Your life was not a treasure hunt",
    "The treasure was in you",
    "To offer to the world",
    "To help them make it through",
    "You wake up in your bed",
    "Finally coming to",
    "And maybe you forget",
    "But I guess that's up to you",
]

norm = lambda w: re.sub(r"[^a-z0-9']", "", w.lower().replace("’", "'"))


def build():
    words = json.load(open(ROOT / "analysis/word_timestamps.json"))["words"]
    wt = [norm(w["w"]) for w in words]
    toks, owner = [], []
    for i, line in enumerate(LINES):
        for w in line.split():
            toks.append(norm(w)); owner.append(i)
    # every transcript word must be on screen: the lines are the transcript, re-broken
    assert [t for t in toks if t] == [t for t in wt if t], "subtitle words differ from the transcript"
    sm = difflib.SequenceMatcher(a=toks, b=wt, autojunk=False)
    first, last = {}, {}
    for a, b, n in sm.get_matching_blocks():
        for k in range(n):
            i = owner[a + k]
            first.setdefault(i, words[b + k]["s"]); last[i] = words[b + k]["e"]
    cues = []
    for i, line in enumerate(LINES):
        s, e = first[i], last[i]
        cues.append([max(0.0, s - 0.06), e + 0.45, line])
    for i in range(len(cues) - 1):  # never overlap the next line; keep each on screen at least 0.9 s
        cues[i][1] = min(max(cues[i][1], cues[i][0] + 0.9), cues[i + 1][0] - 0.04)
    cues[-1][1] = min(cues[-1][1] + 0.6, 109.8)
    return cues


def wrap(line, most=5):
    """Lines over five words break in two at the most even point, preferring a comma."""
    out = []
    for part in line.split(" / "):
        w = part.split()
        if len(w) <= most:
            out.append(part); continue
        best = min(range(2, len(w) - 1), key=lambda i: (abs(len(" ".join(w[:i])) - len(" ".join(w[i:]))) - (12 if w[i - 1].endswith(",") else 0)))
        out += [" ".join(w[:best]), " ".join(w[best:])]
    return out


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
    (out / "Afterlife_Subtitles.srt").write_text(srt, encoding="utf-8")
    # 1080x1920 script space; alignment 2 = bottom centre. MarginV 382 puts a single line's centre near y 1500; a second line grows upward.
    head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Poem,Lora,66,&H00FFFFFF,&H00FFFFFF,&H00141010,&H96000000,-1,0,0,0,100,100,0,0,1,2.6,2,2,110,110,382,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = "".join(f"Dialogue: 0,{ts_ass(s)},{ts_ass(e)},Poem,,0,0,0,,{{\\fad(90,90)}}{'\\N'.join(wrap(t))}\n" for s, e, t in cues)
    (out / "afterlife_subs.ass").write_text(head + ev, encoding="utf-8")
    print(f"{len(cues)} cues, {cues[0][0]:.2f}-{cues[-1][1]:.2f}s")


if __name__ == "__main__":
    main()
