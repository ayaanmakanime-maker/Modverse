"""The Cut FINALE PART 1 campaign runner (Measure Twice, presented by The Home Depot).

Separate from the TJR pipeline: it reuses the subject tracking (reframe) and the frame-accurate
cutter (render.cut_intermediate) but has its own documentary preset, captions, compliance gate,
duplicate index, posting queue and manual Content Rewards submission queue.

Nothing here posts, submits or connects an account. Queues are files for you to approve.
"""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
from datetime import date, datetime, timedelta
from difflib import SequenceMatcher
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np

from .util import TOOL_DIR

CAMPAIGN_ID = "the_cut_finale"
ROOT = TOOL_DIR / "campaigns" / CAMPAIGN_ID
LABEL = "THE CUT — FINALE PART 1"

# palette: white, charcoal, subtle orange
WHITE, CHARCOAL, ORANGE = "#FFFFFF", "#1E1F22", "#F28A2E"
OW, OH = 1080, 1920
# Instagram Reels UI: top bar ~220 px, caption/buttons ~420 px at the bottom, action icons ~140 px on the right
SAFE = {"top": 230, "bottom": OH - 430, "left": 70, "right": OW - 150}
FIT_TOP, FIT_H = 400, 1080         # fitted square panel for wide build shots
LABEL_Y, HOOK_Y, FIT_CAP_Y = 290, 430, 1340
FULL_CAP_Y = 1380                   # captions under a full-width 16:9 panel (panel spans ~656-1264)
CHIP_Y = 346                        # context chip for first-time viewers, under the label
HOOK_SECONDS = 3.6

RUBRIC = {"hook": 20, "curiosity": 15, "visual": 15, "story": 15, "retention": 15,
          "diy_appeal": 10, "authenticity": 5, "shareability": 5}
MIN_PICK_SCORE = 82
COMPETITORS = ["Lowe's", "Lowes", "Menards", "Ace Hardware", "Harbor Freight", "Amazon"]
SPOILER_WORDS = re.compile(r"\b(wins?|won|winner|winning|eliminat\w*|champion|takes? (it|home)|"
                           r"first place|1st place|points?|scorecard|advances?|goes home)\b", re.I)


# ------------------------------------------------------------------ scoring

def score(c: dict) -> int:
    """Weighted 0-100 from 0-10 criterion marks. Compliance is a separate pass/fail gate."""
    return int(round(sum(RUBRIC[k] * float(c["marks"][k]) / 10 for k in RUBRIC)))


def pick(cands: list[dict], n: int = 3, min_score: int = MIN_PICK_SCORE, max_overlap: float = 0.0) -> list[dict]:
    """Best n compliant candidates that don't overlap each other. Fewer rather than filler."""
    out = []
    for c in sorted(cands, key=lambda c: -c["score"]):
        if c["score"] < min_score or c.get("compliance_gate") != "PASS":
            continue
        if any(_overlap(c["segments"], o["segments"]) > max_overlap for o in out):
            continue
        out.append(c)
        if len(out) == n:
            break
    return out


def _overlap(a: list, b: list) -> float:
    inter = sum(max(0.0, min(e1, e2) - max(s1, s2)) for s1, e1 in a for s2, e2 in b)
    return inter / max(1e-6, min(sum(e - s for s, e in a), sum(e - s for s, e in b)))


def in_spoiler_zone(segments: list, zone: list) -> bool:
    return any(s < zone[1] and e > zone[0] for s, e in segments)


# ------------------------------------------------------------------ words

def clip_words(words: list[dict], segments: list, min_p: float = 0.3, keep: list[float] = ()) -> list[dict]:
    """Transcript words inside the segments, re-timed onto the edited timeline. Words the
    recogniser is unsure of are dropped rather than guessed (never invent dialogue); `keep` lists
    start times of low-confidence words that other evidence confirms (e.g. an on-screen board)."""
    out, acc = [], 0.0
    kept = {round(k, 1) for k in keep}
    for k, (s, e) in enumerate(segments):
        for w in words:
            sure = w.get("p", 1) >= min_p or round(w["s"], 1) in kept
            if (w["s"] >= s - 0.02 and w["e"] <= e + 0.05 and sure and len(w["w"]) > 1 and w["w"][0] in "-,"
                    and out and out[-1].get("seg") == k):  # Whisper splits "A-frame", "$80,000": rejoin
                out[-1] = {**out[-1], "w": out[-1]["w"] + w["w"], "e": round(min(e, w["e"]) - s + acc, 3)}
                continue
            if w["s"] >= s - 0.02 and w["e"] <= e + 0.05 and sure and w["w"].strip("-"):
                out.append({**w, "s": round(max(0.0, w["s"] - s) + acc, 3), "e": round(min(e, w["e"]) - s + acc, 3),
                            "seg": k})  # a subtitle never runs across a cut
        acc += e - s
    return out


# ------------------------------------------------------------------ render

def _ass_color(hexs: str, alpha: int = 0) -> str:
    h = hexs.lstrip("#")
    return f"&H{alpha:02X}{h[4:6]}{h[2:4]}{h[0:2]}".upper()


def out_time(segments: list, t: float) -> float | None:
    """Where source time `t` lands on the edited timeline (first segment that contains it)."""
    acc = 0.0
    for s, e in segments:
        if s - 0.05 <= t <= e + 0.05:
            return acc + max(0.0, t - s)
        acc += e - s
    return None


def write_ass(words: list[dict], path: Path, duration: float, hook: str, y_for_time,
              emphasis: set[str] | None = None, font: str = "Montserrat", context: str = "",
              cards: list[tuple[float, float, str]] = (), hook_seconds: float = HOOK_SECONDS,
              label: str | None = None, label_y: int = LABEL_Y, chip_y: int = CHIP_Y, hook_y: int | None = None,
              cap_size: int = 74, max_words: int = 4, max_chars: int = 22, title: str = "",
              title_y: int = 300, title_size: int = 70) -> list[str]:
    """Captions (max 2 lines, 1 keyword in orange), the persistent label, and the hook.
    For viewers who have never seen the show: an optional context chip under the label for the
    whole clip (the stakes), and story cards (who is who, what just changed) in the hook slot."""
    from .subtitles import _display, chunk, wrap_headline
    W, C, O = _ass_color(WHITE), _ass_color(CHARCOAL), _ass_color(ORANGE)
    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {OW}
PlayResY: {OH}
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,{font},{cap_size},{W},{W},{C},&H50000000,-1,0,0,0,100,100,0,0,1,6,1.2,5,90,170,0,1
Style: Label,{font},34,{W},{W},{_ass_color(CHARCOAL, 0x20)},{_ass_color(CHARCOAL, 0x20)},-1,0,0,0,100,100,2,0,3,12,0,5,60,60,0,1
Style: Hook,{font},66,{W},{W},{_ass_color(CHARCOAL, 0x18)},{_ass_color(CHARCOAL, 0x18)},-1,0,0,0,100,100,0,0,3,18,0,5,90,170,0,1
Style: Chip,{font},32,{W},{W},{_ass_color(ORANGE, 0x10)},{_ass_color(ORANGE, 0x10)},-1,0,0,0,100,100,1,0,3,10,0,5,60,60,0,1
Style: Title,{font},{title_size},{W},{W},{C},&H00000000,-1,0,0,0,100,100,0,0,1,0,0,5,70,70,0,1
Style: Card,{font},42,{W},{W},{_ass_color(CHARCOAL, 0x18)},{_ass_color(CHARCOAL, 0x18)},-1,0,0,0,100,100,1,0,3,14,0,5,90,170,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

    def t(x: float) -> str:
        x = max(0.0, x)
        h, r = divmod(x, 3600)
        m, s = divmod(r, 60)
        return f"{int(h)}:{int(m):02d}:{s:05.2f}"

    emphasis = {e.lower() for e in (emphasis or set())}
    lines, shown = [], []
    chunks = chunk(words, max_words, max_chars)  # 4 words / 22 chars -> never more than 2 lines at 74 px
    cx = (SAFE["left"] + SAFE["right"]) // 2
    for k, ch in enumerate(chunks):
        start = ch[0]["s"]
        nxt = chunks[k + 1][0]["s"] if k + 1 < len(chunks) else duration
        end = min(nxt, ch[-1]["e"] + 0.5, duration)
        if end - start < 0.3:
            end = min(nxt, start + 0.3, duration)
        parts = []
        for w in ch:
            d = _display(w["w"])
            key = re.sub(r"[^a-z0-9$]", "", w["w"].lower())
            parts.append(f"{{\\c{O}}}{d}{{\\c{W}}}" if key in emphasis else d)
        lines.append(f"Dialogue: 0,{t(start)},{t(end)},Cap,,0,0,0,,{{\\an5\\pos({cx},{int(y_for_time((start + end) / 2))})"
                     f"\\fad(60,0)\\fscx94\\fscy94\\t(0,90,\\fscx100\\fscy100)}}{' '.join(parts)}")
        shown.append(" ".join(_display(w["w"]) for w in ch))
    # persistent label (whenever text is on screen = the whole clip), orange rule under it
    lines.insert(0, f"Dialogue: 2,{t(0)},{t(duration)},Label,,0,0,0,,{{\\an5\\pos({cx},{label_y})}}"
                    f"{{\\c{O}}}■{{\\c{W}}} {LABEL if label is None else label}")
    hook_y = hook_y if hook_y is not None else HOOK_Y + (60 if context else 0)
    if hook:
        lines.insert(1, f"Dialogue: 2,{t(0)},{t(min(hook_seconds, duration))},Hook,,0,0,0,,"
                        f"{{\\an5\\pos({cx},{hook_y})\\fad(80,200)}}{wrap_headline(hook, width=20)}")
    if context:
        lines.insert(1, f"Dialogue: 2,{t(0)},{t(duration)},Chip,,0,0,0,,{{\\an5\\pos({cx},{chip_y})}}{context}")
    if title:  # persistent title for the whole clip (in the title band above the picture)
        from .subtitles import wrap_headline as _wrap
        ttl = re.sub(r"\*([^*]+)\*", lambda m: f"{{\\c{O}}}{m.group(1)}{{\\c{W}}}", _wrap(title, width=22))
        lines.insert(0, f"Dialogue: 3,{t(0)},{t(duration)},Title,,0,0,0,,{{\\an5\\pos({OW // 2},{title_y})}}{ttl}")
    for at, dur, text in cards:
        if at < duration:
            lines.append(f"Dialogue: 2,{t(at)},{t(min(at + dur, duration))},Card,,0,0,0,,"
                         f"{{\\an5\\pos({cx},{hook_y})\\fad(120,160)}}{wrap_headline(text, width=30)}")
    path.write_text(header + "\n".join(lines) + "\n")
    return shown


def _fit_frame(frame: np.ndarray, cam_x: float, bg_cache: dict) -> np.ndarray:
    """Wide build shot: square window (following the subject) on a dimmed, blurred charcoal ground."""
    import cv2
    H, W = frame.shape[:2]
    cw = min(W, H * FIT_H / OW)
    x0 = int(np.clip(cam_x - cw / 2, 0, W - cw))
    panel = cv2.resize(frame[:, x0:x0 + int(cw)], (OW, FIT_H), interpolation=cv2.INTER_AREA)
    small = cv2.resize(frame, (OW // 16, OH // 16), interpolation=cv2.INTER_AREA)
    bg = cv2.resize(cv2.GaussianBlur(small, (0, 0), 2.5), (OW, OH), interpolation=cv2.INTER_LINEAR)
    char = np.array([0x22, 0x1F, 0x1E], dtype=np.float32)  # BGR charcoal
    bg = (bg.astype(np.float32) * 0.28 + char * 0.72).astype(np.uint8)
    bg[FIT_TOP:FIT_TOP + FIT_H] = panel
    return bg


def _band_frame(frame: np.ndarray, cx: float, band: int, square: bool = False) -> np.ndarray:
    """Title-band layout: a charcoal band on top for the title, the picture under it, so no text
    ever sits on a face. Close shots fill the space under the band (a crop following `cx`); wide
    shots ("fit") show a square window, also following `cx`."""
    import cv2
    H, W = frame.shape[:2]
    canvas = np.empty((OH, OW, 3), np.uint8)
    canvas[:] = (0x22, 0x1F, 0x1E)
    ph = OW if square else OH - band
    cw = min(W, H * OW / ph)
    x0 = int(np.clip(cx - cw / 2, 0, W - cw))
    panel = cv2.resize(frame[:, x0:x0 + int(cw)], (OW, ph), interpolation=cv2.INTER_AREA)
    canvas[band:band + ph] = panel
    return canvas


def _full_frame(frame: np.ndarray) -> np.ndarray:
    """A full-width graphic (e.g. the scoreboard): the whole 16:9 frame, uncropped, centred on the
    same dimmed charcoal ground, so nothing on it is cut off."""
    import cv2
    H, W = frame.shape[:2]
    ph = int(round(OW * H / W / 2) * 2)
    panel = cv2.resize(frame, (OW, ph), interpolation=cv2.INTER_AREA)
    small = cv2.resize(frame, (OW // 16, OH // 16), interpolation=cv2.INTER_AREA)
    bg = cv2.resize(cv2.GaussianBlur(small, (0, 0), 2.5), (OW, OH), interpolation=cv2.INTER_LINEAR)
    char = np.array([0x22, 0x1F, 0x1E], dtype=np.float32)
    bg = (bg.astype(np.float32) * 0.28 + char * 0.72).astype(np.uint8)
    y0 = (OH - ph) // 2
    bg[y0:y0 + ph] = panel
    return bg


def choose_layouts(analysis: dict, frames: list, n: int, min_face: float = 0.12, min_run: int = 36) -> list[str]:
    """Per moment: the tracked 9:16 crop only while a clearly visible face sits inside that crop;
    otherwise the fitted wide panel. Smoothed so the layout never flickers (runs >= 1.5 s)."""
    H = analysis["H"]
    pts, vals = [], []
    for fi, faces in analysis["samples"]:
        if fi >= n:
            break
        x0, _, cw, _ = frames[fi][1]
        ok = any(f[3] / H >= min_face and x0 <= f[0] + f[2] / 2 <= x0 + cw for f in faces)
        pts.append(fi); vals.append(1.0 if ok else 0.0)
    if not pts:
        return ["fit"] * n
    v = np.interp(np.arange(n), pts, vals)
    k = 31
    v = np.convolve(np.pad(v, k // 2, mode="edge"), np.ones(k) / k, mode="valid")[:n]
    lay = ["track" if x > 0.5 else "fit" for x in v]
    # merge short runs into the previous layout
    i = 0
    while i < n:
        j = i
        while j < n and lay[j] == lay[i]:
            j += 1
        if j - i < min_run and i > 0:
            lay[i:j] = [lay[i - 1]] * (j - i)
        i = j
    return lay


def wide_targets(analysis: dict, n: int) -> np.ndarray:
    """Per-frame crop centre for wide shots shown full screen: the middle of everyone the detector
    sees (small faces included), else where the movement is, held steady within each shot."""
    W = analysis["W"]
    act = {a[0]: a for a in analysis.get("action", [])}
    pts, xs = [], []
    for fi, faces in analysis["samples"]:
        if fi >= n:
            break
        if faces:
            wts = np.array([f[3] for f in faces], dtype=float)
            xs.append(float(np.sum([(f[0] + f[2] / 2) * w for f, w in zip(faces, wts)]) / wts.sum())); pts.append(fi)
        elif fi in act and act[fi][2] > 1.5:
            xs.append(act[fi][1]); pts.append(fi)
    out = np.full(n, W / 2)
    cuts = sorted(set(analysis["cuts"] + [n]))
    for a, b in zip(cuts, cuts[1:]):
        sel = [(p, x) for p, x in zip(pts, xs) if a <= p < b]
        if not sel:
            continue
        tgt = np.interp(np.arange(a, b), [p for p, _ in sel], [x for _, x in sel])
        c, path = tgt[0], np.empty(b - a)
        for k, t in enumerate(tgt):  # dead zone + slow follow: a steady operator, not a jittery crop
            if abs(t - c) > 0.05 * W:
                c += (t - c - np.sign(t - c) * 0.05 * W) * 0.08
            path[k] = c
        out[a:b] = path
    return out


def cut_segments(source: Path, segments: list, out: Path, fps: str) -> None:
    """Frame-accurate cuts with one input seek per segment, so far-apart moments (a cold open from
    later in the episode) don't decode everything between them. Joins with 8 ms audio fades."""
    args, parts, cat = [], [], ""
    for i, (s, e) in enumerate(segments):
        args += ["-ss", f"{max(0.0, s - 2):.3f}", "-t", f"{e - s + 3:.3f}", "-i", str(source)]
        off, ln = min(2.0, s), e - s
        parts.append(f"[{i}:v]fps={fps},format=yuv420p,trim=start={off:.4f}:end={off + ln:.4f},setpts=PTS-STARTPTS[v{i}]")
        parts.append(f"[{i}:a]aresample=48000,atrim=start={off:.4f}:end={off + ln:.4f},asetpts=PTS-STARTPTS,"
                     f"afade=t=in:d=0.008,afade=t=out:st={max(0.0, ln - 0.008):.4f}:d=0.008[a{i}]")
        cat += f"[v{i}][a{i}]"
    parts.append(f"{cat}concat=n={len(segments)}:v=1:a=1[v][a]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", *args, "-filter_complex", ";".join(parts), "-map", "[v]", "-map", "[a]",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-c:a", "pcm_s16le", "-ac", "2", str(out)],
                   check=True)


def render(source: Path, cand: dict, words: list[dict], out_mp4: Path, cover: Path, work: Path,
           fps: str = "24000/1001", crf: int = 18) -> dict:
    """1080x1920 H.264/AAC. Talking heads: tracked 9:16 crop. Wide or multi-person shots: fitted square panel."""
    import cv2
    from . import reframe
    from .render import _esc, _loudnorm_filter
    work.mkdir(parents=True, exist_ok=True)
    inter = work / (out_mp4.stem + "_cut.mkv")
    cut_segments(source, cand["segments"], inter, fps)
    fnum = eval(fps) if "/" in fps else float(fps)  # noqa: S307 - our own constant
    analysis = reframe.analyze(inter, sample_every=5)
    fplan = reframe.plan(analysis, [0], {"layout": "track", "punch_in_zoom": 1.0}, OW, OH)
    n = len(fplan["frames"])
    lay = choose_layouts(analysis, fplan["frames"], n)
    # Full screen by default (you asked for it on 2026-12-08): every shot fills the 9:16 frame, the
    # crop following the people. "auto" brings back the fitted panel for wide shots; "fit" forces it.
    layout = cand.get("layout", "track")
    wide = None
    if layout == "track":  # full screen: close shots follow the face, wide shots frame the people
        wide = wide_targets(analysis, n)
        lay = ["wide" if x == "fit" else "track" for x in lay]
    elif layout == "fit":
        lay = ["fit"] * n
    # per-segment override, e.g. a full-width graphic such as the scoreboard: {"8": "fit"}
    starts = np.cumsum([0] + [e - s for s, e in cand["segments"]]) * fnum
    for k, v in (cand.get("segment_layouts") or {}).items():
        a, b = int(starts[int(k)]), int(starts[int(k) + 1])
        lay[a:min(b, n)] = [v] * (min(b, n) - a)
    # per-shot override in source seconds, e.g. [[695.82, 701.66, "fit"], [687.0, 695.82, "x0.58"]]:
    # "x0.58" = a fixed 9:16 crop centred at 58% of the frame width (a guest the face tracker misses)
    for s0, e0, v in cand.get("layout_spans", []):
        for k, (ss, ee) in enumerate(cand["segments"]):
            lo, hi = max(s0, ss), min(e0, ee)
            if hi > lo:
                a, b = int(starts[k] + (lo - ss) * fnum), int(starts[k] + (hi - ss) * fnum)
                lay[a:min(b, n)] = [v] * (max(0, min(b, n) - a))

    band = int(cand.get("title_band", 0))  # px of title band above the picture (0 = none)
    fb = fplan["face_bottom_p90"]
    y_track = int(min(SAFE["bottom"] - 50, max(1220, (fb or 1150) + 110)))
    if cand.get("caption_y"):  # e.g. a guest framed high in the shot: captions on the chest, not the face
        y_track = int(cand["caption_y"])

    def y_for_time(tt: float) -> int:
        k = lay[min(n - 1, max(0, int(tt * fnum)))]
        if band:
            return y_track
        return FIT_CAP_Y if k == "fit" else (FULL_CAP_Y if k == "full" else y_track)

    dur = n / fnum
    ass = work / (out_mp4.stem + ".ass")
    cards = []
    for c in cand.get("cards", []):
        at = out_time(cand["segments"], c["at"])
        if at is not None:
            cards.append((at, c.get("for", 2.6), c["text"]))
    shown = write_ass(words, ass, dur, cand.get("hook", ""), y_for_time, set(cand.get("emphasis", [])),
                      context=cand.get("context", ""), cards=cards,
                      hook_seconds=cand.get("hook_seconds", HOOK_SECONDS), label=cand.get("label"),
                      hook_y=cand.get("hook_y"), label_y=cand.get("label_y", LABEL_Y),
                      chip_y=cand.get("chip_y", CHIP_Y), title=cand.get("title", ""),
                      title_y=cand.get("title_y", 300), title_size=cand.get("title_size", 70))
    fonts = TOOL_DIR / "assets"
    vgraph = f"[0:v]ass='{_esc(ass)}':fontsdir='{_esc(fonts)}',format=yuv420p[v]"
    agraph = f"[1:a]{_loudnorm_filter(inter, -14)},aresample=48000[a]"
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{OW}x{OH}", "-r", fps,
           "-i", "-", "-i", str(inter), "-filter_complex", f"{vgraph};{agraph}", "-map", "[v]", "-map", "[a]",
           "-t", f"{dur:.3f}", "-c:v", "libx264", "-preset", "slow", "-crf", str(crf), "-profile:v", "high",
           "-level", "4.1", "-r", fps, "-g", "48", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
           "-movflags", "+faststart", "-map_metadata", "-1", str(out_mp4)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    cap = cv2.VideoCapture(str(inter))
    sharp, i, bg_cache = [], 0, {}
    try:
        while i < n:
            ok, frame = cap.read()
            if not ok:
                break
            ins = fplan["frames"][i]
            if band and lay[i] in ("track", "wide", "fit") or band and lay[i].startswith("x"):
                if lay[i] == "wide":
                    cxs = wide[i]
                elif lay[i].startswith("x"):
                    cxs = float(lay[i][1:]) * frame.shape[1]
                else:
                    x, _, w, _ = ins[1]
                    cxs = x + w / 2
                out = _band_frame(frame, cxs, band, square=lay[i] == "fit")
            elif lay[i] == "track":
                out = reframe.compose(frame, ins, OW, OH)
            elif lay[i] == "full":
                out = _full_frame(frame)
            elif lay[i].startswith("x"):
                Hh, Ww = frame.shape[:2]
                cw = Hh * OW / OH
                x0 = float(np.clip(float(lay[i][1:]) * Ww - cw / 2, 0, Ww - cw))
                out = reframe.compose(frame, ("center", (x0, 0.0, cw, float(Hh))), OW, OH)
            elif lay[i] == "wide":
                Hh, Ww = frame.shape[:2]
                cw = Hh * OW / OH
                x0 = float(np.clip(wide[i] - cw / 2, 0, Ww - cw))
                out = reframe.compose(frame, ("center", (x0, 0.0, cw, float(Hh))), OW, OH)
            else:
                x, _, w, _ = ins[1]
                out = _fit_frame(frame, x + w / 2, bg_cache)
            if i % 12 == 0 and 0.15 * n <= i <= 0.7 * n:
                g = cv2.cvtColor(cv2.resize(out, (270, 480)), cv2.COLOR_BGR2GRAY)
                sharp.append((cv2.Laplacian(g, cv2.CV_64F).var(), i))
            if i == 0 or (sharp and sharp[-1][1] == i and sharp[-1][0] >= max(s for s, _ in sharp)):
                cv2.imwrite(str(cover), out, [cv2.IMWRITE_JPEG_QUALITY, 92])
            proc.stdin.write(out.tobytes())
            i += 1
    finally:
        cap.release()
        proc.stdin.close()
        err = proc.stderr.read().decode(errors="ignore")
        proc.wait()
    if proc.returncode != 0:
        raise RuntimeError("encode failed: " + err[-800:])
    return {"frames": i, "duration_s": round(dur, 2), "layouts": {**{k: lay.count(k) for k in ("track", "wide", "fit", "full")},
                                                     "fixed": sum(x.startswith("x") for x in lay)},
            "subtitle_phrases": shown, "cover_frame": max(sharp)[1] if sharp else 0}


# ------------------------------------------------------------------ captions + compliance

CTA = "Watch the full Finale Part 1 on the Measure Twice YouTube channel."
# Rotated so no two posts carry the same wording; every variant keeps the required references.
FRAMES = ["From The Cut \u2014 Finale Part 1, presented by The Home Depot.",
          "Finale Part 1 of The Cut, presented by The Home Depot.",
          "The Cut, Finale Part 1 \u2014 presented by The Home Depot."]
CTAS = [CTA, "The whole Finale Part 1 episode is on the Measure Twice YouTube channel.",
        "Catch all of Finale Part 1 on Measure Twice over on YouTube."]


def build_caption(c: dict, camp: dict, variant: int = 0) -> str:
    cap = camp["caption"]
    tags = " ".join(cap["required_hashtags"] + c.get("extra_tags", []))
    return (f"{c['caption_line']}\n\n{FRAMES[variant % 3]} {CTAS[(variant // 3 + variant) % 3]} {cap['credit']}\n\n"
            f"{cap['disclosure']}\n\n{tags}")


def check_caption(text: str, camp: dict, others: list[str] = ()) -> list[str]:
    errs = []
    cap = camp["caption"]
    for t in cap["required_hashtags"]:
        if t.lower() not in text.lower():
            errs.append(f"missing {t}")
    if cap["credit"].lower() not in text.lower():
        errs.append(f"missing {cap['credit']}")
    if "finale part 1" not in text.lower():
        errs.append("missing the Finale Part 1 reference")
    if "measure twice" not in text.lower() or "youtube" not in text.lower():
        errs.append("missing the call to watch on the Measure Twice YouTube channel")
    if re.search(r"(?<!The )Home Depot", text):
        errs.append("says 'Home Depot' without 'The'")
    for comp in COMPETITORS:
        if re.search(rf"\b{re.escape(comp)}\b", text, re.I):
            errs.append(f"names a competitor ({comp})")
    if SPOILER_WORDS.search(text):
        errs.append(f"possible spoiler/prediction word: '{SPOILER_WORDS.search(text).group(0)}'")
    if re.search(r"guarantee|will go viral|100% approved", text, re.I):
        errs.append("makes a guarantee")
    for o in others:
        if SequenceMatcher(None, text, o).ratio() > 0.85:
            errs.append("caption is too similar to another post's")
    return errs


def compliance(c: dict, camp: dict, caption: str, render_info: dict | None, probe: dict | None,
               dup: dict | None, captions_so_far: list[str] = ()) -> dict:
    """PASS / FAIL / UNVERIFIED per rule. Anything a machine can't truly confirm stays UNVERIFIED."""
    R = {}

    def put(k, ok, note=""):
        R[k] = {"status": ok, "note": note}

    zone = camp.get("spoiler_zone_s") or [1e9, 1e9]
    put("finale_part1_footage_only", "PASS" if c.get("source") == "F1" else "FAIL",
        "F1_Rough 03 verified as Ep. 5 / Finals Pt. 1 by content and runtime (rough cut: see report)")
    put("no_results_spoilers", "FAIL" if in_spoiler_zone(c["segments"], zone) else "PASS",
        f"stays clear of the judging/scorecard zone {zone[0] // 60:.0f}:{zone[0] % 60:02.0f} onward")
    put("rough_cut_marks", "PASS" if not c.get("rough_marks") else "FAIL", "no 'Temp VO' or editor placeholders in range")
    errs = check_caption(caption, camp, captions_so_far)
    put("caption_rules", "PASS" if not errs else "FAIL", "; ".join(errs) or "tags, credit, CTA, disclosure, The Home Depot wording")
    hook_errs = [e for e in check_caption(c.get("hook", "") + " #measuretwice #thecut @measuretwicechannel Finale Part 1 Measure Twice YouTube", camp)
                 if "missing" not in e]
    put("hook_truthful_no_spoiler", "PASS" if not hook_errs and c.get("hook_evidence") else "FAIL",
        c.get("hook_evidence", "no transcript/visual evidence recorded") + ("; " + "; ".join(hook_errs) if hook_errs else ""))
    if probe:
        okfmt = probe["width"] == OW and probe["height"] == OH and probe["vcodec"] == "h264" and probe["acodec"] == "aac"
        put("format_1080x1920_h264_aac", "PASS" if okfmt else "FAIL", f"{probe['width']}x{probe['height']} {probe['vcodec']}/{probe['acodec']}")
        d = camp["duration"]
        put("duration", "PASS" if d["min"] <= probe["duration"] <= d["max"] else "FAIL", f"{probe['duration']:.1f}s (allowed {d['min']}-{d['max']})")
    else:
        put("format_1080x1920_h264_aac", "UNVERIFIED", "not rendered")
        put("duration", "UNVERIFIED", "not rendered")
    put("no_added_logos_watermarks", "PASS", "renderer adds only text (label, hook, captions)")
    put("no_ai_footage_voice_music", "PASS", "original episode picture and audio only; no music or effects added")
    put("subtitles_match_audio", "UNVERIFIED",
        "auto-transcribed (Whisper small.en, words under 30% confidence dropped, never replaced); needs your listen-through")
    put("duplicate_check", "PASS" if dup and not dup.get("duplicate_of") else ("FAIL" if dup else "UNVERIFIED"),
        (f"matches {dup['duplicate_of']}" if dup and dup.get("duplicate_of") else "hash, perceptual hash, overlap and transcript checked") if dup else "not indexed")
    put("tier1_audience_30pct", "UNVERIFIED", "depends on the posting account's audience; Tier 1 definition not confirmed")
    put("account_mapping", "UNVERIFIED", "no The Cut Instagram account connected yet")
    st = [v["status"] for v in R.values()]
    overall = "FAIL" if "FAIL" in st else ("PASS_WITH_UNVERIFIED" if "UNVERIFIED" in st else "PASS")
    return {"overall": overall, "checks": R}


def probe(mp4: Path) -> dict:
    p = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(mp4)],
                                  capture_output=True, text=True, check=True).stdout)
    v = next(s for s in p["streams"] if s["codec_type"] == "video")
    a = next((s for s in p["streams"] if s["codec_type"] == "audio"), {})
    return {"width": v["width"], "height": v["height"], "vcodec": v["codec_name"], "acodec": a.get("codec_name"),
            "duration": float(p["format"]["duration"]), "fps": v["r_frame_rate"], "bytes": int(p["format"]["size"])}


# ------------------------------------------------------------------ duplicates

def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def phash_seq(path: Path, n: int = 8) -> list[str]:
    """n evenly spaced 64-bit difference hashes of the picture (robust to re-encodes)."""
    import cv2
    cap = cv2.VideoCapture(str(path))
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) or 1
    out = []
    for k in range(n):
        cap.set(cv2.CAP_PROP_POS_FRAMES, int((k + 0.5) * total / n))
        ok, f = cap.read()
        if not ok:
            continue
        g = cv2.resize(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (9, 8), interpolation=cv2.INTER_AREA)
        bits = (g[:, 1:] > g[:, :-1]).flatten()
        out.append(f"{int(''.join('1' if b else '0' for b in bits), 2):016x}")
    cap.release()
    return out


def _ham(a: str, b: str) -> int:
    return bin(int(a, 16) ^ int(b, 16)).count("1")


def phash_similarity(a: list[str], b: list[str]) -> float:
    if not a or not b:
        return 0.0
    return float(np.mean([min(_ham(x, y) for y in b) <= 10 for x in a]))


def text_similarity(a: str, b: str) -> float:
    wa, wb = re.findall(r"[a-z0-9']+", a.lower()), re.findall(r"[a-z0-9']+", b.lower())
    return SequenceMatcher(None, wa, wb).ratio() if wa and wb else 0.0


class DupIndex:
    """Persistent duplicate index (JSON, no media): exact hash, perceptual hash, source overlap, transcript."""

    def __init__(self, path: Path):
        self.path = path
        self.items = json.loads(path.read_text())["items"] if path.exists() else []

    def check(self, entry: dict) -> dict:
        for o in self.items:
            if o["id"] == entry["id"] or o.get("superseded_by"):
                continue
            why = []
            if o.get("sha256") and o["sha256"] == entry.get("sha256"):
                why.append("identical file")
            if entry.get("segments") and o.get("segments") and _overlap(entry["segments"], o["segments"]) > 0.3:
                why.append("source overlap > 30%")
            ps = phash_similarity(entry.get("phash", []), o.get("phash", []))
            if ps >= 0.6:
                why.append(f"picture {ps:.0%} alike")
            ts = text_similarity(entry.get("transcript", ""), o.get("transcript", ""))
            if ts >= 0.6:
                why.append(f"transcript {ts:.0%} alike")
            if why:
                return {"duplicate_of": o["id"], "why": why}
        return {"duplicate_of": None, "why": []}

    def add(self, entry: dict) -> dict:
        res = self.check(entry)
        self.items = [o for o in self.items if o["id"] != entry["id"]] + [{**entry, "dup": res}]
        return res

    def supersede(self, old_id: str, new_id: str) -> None:
        for o in self.items:
            if o["id"] == old_id:
                o["superseded_by"] = new_id

    def save(self):
        self.path.write_text(json.dumps({"items": self.items}, indent=1))


# ------------------------------------------------------------------ posting queue

# Slots chosen for US + UK viewers; each is written in its home time zone so DST is handled by zoneinfo.
SLOTS = [("Europe/London", 12, 30, "UK lunch / US East early morning"),
         ("America/New_York", 12, 30, "US lunch / UK evening"),
         ("America/New_York", 19, 30, "US evening")]
USER_TZ = "Asia/Kolkata"


def slot_times(day: date, per_day: int = 3) -> list[dict]:
    out = []
    for tz, h, m, why in SLOTS[:per_day]:
        local = datetime(day.year, day.month, day.day, h, m, tzinfo=ZoneInfo(tz))
        out.append({"utc": local.astimezone(ZoneInfo("UTC")).strftime("%Y-%m-%dT%H:%MZ"),
                    "anchor": f"{h:02d}:{m:02d} {tz}", "why": why,
                    "new_york": local.astimezone(ZoneInfo("America/New_York")).strftime("%a %H:%M %Z"),
                    "london": local.astimezone(ZoneInfo("Europe/London")).strftime("%a %H:%M %Z"),
                    "you_ist": local.astimezone(ZoneInfo(USER_TZ)).strftime("%a %d %b %H:%M IST")})
    return sorted(out, key=lambda s: s["utc"])


def build_queue(originals: list[dict], provided: list[dict], start: date, per_day: int = 3) -> dict:
    """Alternate original edit / provided clip, 2-3 a day. Everything waits for your approval."""
    seq, oi, pi = [], 0, 0
    while oi < len(originals) or pi < len(provided):
        if oi < len(originals):
            seq.append(originals[oi]); oi += 1
        if pi < len(provided):
            seq.append(provided[pi]); pi += 1
    rows, day, k = [], start, 0
    while k < len(seq):
        for s in slot_times(day, per_day):
            if k >= len(seq):
                break
            rows.append({**seq[k], "slot": s, "status": "awaiting_approval", "platform": "instagram_reels",
                         "account": "thecut (not connected)", "keep_up_until": (day + timedelta(days=28)).isoformat()})
            k += 1
        day += timedelta(days=1)
    left = len(provided) - pi
    last_orig = max((i for i, r in enumerate(rows) if r["kind"] == "original"), default=-1)
    flags = ["All provided clips are scheduled: after the last one, only new original edits can fill slots."
             if left == 0 else f"{left} provided clips not scheduled"]
    if 0 <= last_orig < len(rows) - 1:
        flags.append(f"Original edits run out after slot {last_orig + 1}; the last {len(rows) - 1 - last_orig} slots are provided clips "
                     "back to back. Render more originals to keep the alternation.")
    return {"mode": "PREVIEW / MANUAL_APPROVAL", "rows": rows,
            "provided_exhausted_after": rows[-1]["slot"]["utc"] if rows else None, "flag": " ".join(flags)}


def estimate_earnings(eligible_views: int | None, cpm: float = 2.0) -> float | None:
    return None if eligible_views is None else round(eligible_views * cpm / 1000, 2)


# ------------------------------------------------------------------ CLI

def _load(p: Path, default=None):
    return json.loads(p.read_text()) if p.exists() else default


def _rad_case(words: list[dict]) -> list[dict]:
    """'glad rad' / 'bad rad' are names on the show's wheel: capitalise them (case only, no new words)."""
    out = [dict(w) for w in words]
    for i, w in enumerate(out):
        k = re.sub(r"[^a-z]", "", w["w"].lower())
        nxt = re.sub(r"[^a-z]", "", out[i + 1]["w"].lower()) if i + 1 < len(out) else ""
        if k == "rad" or (k in ("glad", "bad") and nxt == "rad"):
            w["w"] = w["w"][0].upper() + w["w"][1:]
    return out


GLOSSARY = ("The Cut, Measure Twice, The Home Depot, woodworking, builders, swing, plywood, lumber, miter saw, "
            "table saw, jigsaw, router, sander, drill, impact driver, clamps, 2x4, stud, rafter, joist, finals, judges, deadline")


def cmd_transcribe(paths: list[Path], root: Path = ROOT) -> None:
    """Local Whisper (cached in transcripts/), with a woodworking glossary instead of the TJR trading one."""
    from . import transcribe
    from .util import read_json
    cfg = read_json(TOOL_DIR / "config.json")
    cfg["transcription"]["glossary"] = GLOSSARY
    (root / "work").mkdir(exist_ok=True)
    for p in paths:
        vid = re.sub(r"[^a-z0-9]+", "_", p.stem.lower()).strip("_")
        d = transcribe.transcribe(p, root, vid, cfg)
        print(f"{vid}: {len(d['words'])} words", flush=True)


def retire(root: Path, old: str, new: str) -> None:
    """Move an older cut of the same story out of the queue folders into */superseded/."""
    for sub, ext in (("output/original", ".mp4"), ("output/covers", ".jpg"), ("captions", ".txt")):
        f = root / sub / f"{old}{ext}"
        if f.exists():
            (f.parent / "superseded").mkdir(exist_ok=True)
            f.rename(f.parent / "superseded" / f.name)
    (root / "reports" / "superseded.json").write_text(json.dumps(
        {**_load(root / "reports" / "superseded.json", {}), old: new}, indent=1))


def cmd_render(ids: list[str] | None, root: Path = ROOT) -> list[dict]:
    from . import campaigns
    camp = campaigns.get(CAMPAIGN_ID)
    cd = _load(root / "candidates" / "candidates.json")
    words = _load(root / "transcripts" / "f1_rough_03_261019_original.json")["words"]
    src = root / "assets" / "original" / "F1_Rough_03_261019_original.mp4"
    if not src.exists():
        raise SystemExit(f"missing source {src}: download Frame.io asset 1 first (see the delivery report)")
    ids = ids or cd["picked"]
    byid = {c["id"]: c for c in cd["candidates"]}
    idx = DupIndex(root / "reports" / "dedupe_index.json")
    caps = [p.read_text() for p in sorted((root / "captions").glob("*.txt"))]
    done = []
    existing = {p.stem.split("_", 5)[-1]: int(p.stem.split("_")[4]) for p in (root / "output" / "original").glob("the_cut_finale_part1_*.mp4")}
    nxt = max(existing.values(), default=0) + 1
    for cid in ids:
        c = byid[cid]
        if c["slug"] in existing:
            n = existing[c["slug"]]
        else:
            n, nxt = nxt, nxt + 1
        name = f"the_cut_finale_part1_{n:03d}_{c['slug']}"
        if c.get("supersedes"):  # a re-edit of the same story: retire the old cut (kept, never queued twice)
            retire(root, c["supersedes"], name)
            idx.supersede(c["supersedes"], name)
        mp4, cover = root / "output" / "original" / f"{name}.mp4", root / "output" / "covers" / f"{name}.jpg"
        ws = _rad_case(clip_words(words, c["segments"], keep=c.get("keep_low_conf", [])))
        print(f"[{cid}] rendering {name} ({c['duration_s']}s)", flush=True)
        info = render(src, c, ws, mp4, cover, root / "work")
        cap_path = root / "captions" / f"{name}.txt"
        if cap_path.exists():
            caps = [x for x in caps if x != cap_path.read_text()]
        caption = build_caption(c, camp, n - 1)
        cap_path.write_text(caption + "\n")
        pr = probe(mp4)
        transcript = " ".join(w["w"] for w in ws)
        dup = idx.add({"id": name, "kind": "original", "sha256": sha256(mp4), "phash": phash_seq(mp4),
                       "segments": c["segments"], "transcript": transcript})
        rep = compliance(c, camp, caption, info, pr, dup, caps)
        caps.append(caption)
        low = [w for w in ws if w.get("p", 1) < 0.3]
        rep.update({"clip": name, "candidate": cid, "title": c["title"], "score": c["score"], "source_ranges": c["timestamps"],
                    "hook": c["hook"], "hook_evidence": c["hook_evidence"], "render": {k: v for k, v in info.items() if k != "subtitle_phrases"},
                    "probe": pr, "low_confidence_words_kept": [f"{w['w']} @ {w['s']:.1f}s" for w in low],
                    "subtitle_phrases": info["subtitle_phrases"], "transcript": transcript,
                    "estimated_earnings": "eligible views x $0.002 (no views yet; nothing estimated)"})
        (root / "reports" / f"{name}_compliance.json").write_text(json.dumps(rep, indent=1))
        done.append(rep)
        print(f"[{cid}] {rep['overall']}  {pr['width']}x{pr['height']} {pr['duration']:.1f}s", flush=True)
    idx.save()
    return done


# Provided clips are from earlier episodes: the caption points to Finale Part 1 without claiming the clip is from it.
PROVIDED_FRAMES = ["A moment from The Cut, presented by The Home Depot.", "The Cut, presented by The Home Depot.",
                   "Seen on The Cut (presented by The Home Depot).", "From earlier in The Cut, presented by The Home Depot."]
PROVIDED_CTAS = ["The Finale Part 1 is out now: watch the full episode on the Measure Twice YouTube channel.",
                 "Finale Part 1 just landed on the Measure Twice YouTube channel. Go watch the whole thing.",
                 "Now streaming: Finale Part 1, full episode on Measure Twice's YouTube channel."]


def cmd_provided(root: Path = ROOT) -> list[dict]:
    """Stage provided clips unmodified (hard links, hash-checked), caption them, index them for duplicates."""
    import os
    from . import campaigns
    camp = campaigns.get(CAMPAIGN_ID)
    cat = _load(root / "reports" / "provided_catalogue.json")
    idx = DupIndex(root / "reports" / "dedupe_index.json")
    caps = [p.read_text() for p in sorted((root / "captions").glob("*.txt")) if "provided" not in p.name]
    out = []
    for n, c in enumerate(cat["clips"], 1):
        src = root / "assets" / "provided" / c["file"]
        ext = src.suffix.lower()
        name = f"the_cut_finale_provided_{n:03d}_{c['slug']}"
        dst = root / "output" / "provided" / f"{name}{ext}"
        if dst.exists():
            dst.unlink()
        try:
            os.link(src, dst)
        except OSError:
            import shutil
            shutil.copy2(src, dst)
        same = sha256(dst) == c["sha256"]
        tx = _load(root / "transcripts" / (re.sub(r"[^a-z0-9]+", "_", src.stem.lower()).strip("_") + ".json"), {})
        transcript = " ".join(w["w"] for w in tx.get("words", []))
        dup = idx.add({"id": name, "kind": "provided", "sha256": c["sha256"], "phash": phash_seq(dst), "transcript": transcript})
        v = n + 2
        caption = (f"{c['caption_line']}\n\n{PROVIDED_FRAMES[v % len(PROVIDED_FRAMES)]} "
                   f"{PROVIDED_CTAS[(v // len(PROVIDED_FRAMES) + v) % len(PROVIDED_CTAS)]} {camp['caption']['credit']}\n\n"
                   f"{camp['caption']['disclosure']}\n\n{' '.join(camp['caption']['required_hashtags'])}")
        errs = check_caption(caption, camp, caps)
        caps.append(caption)
        (root / "captions" / f"{name}.txt").write_text(caption + "\n")
        status = c["status"]
        if status == "queue" and dup["duplicate_of"]:
            status = "hold_duplicate"
        if status == "queue" and errs:
            status = "hold_caption"
        checks = {"unmodified_sha256_match": "PASS" if same else "FAIL",
                  "caption_rules": "PASS" if not errs else "FAIL: " + "; ".join(errs),
                  "duplicate_check": "PASS" if not dup["duplicate_of"] else f"FLAG: like {dup['duplicate_of']} ({', '.join(dup['why'])})",
                  "finale_part1_footage": "NO (provided campaign clip; posted as delivered)",
                  "vertical_9x16": "PASS" if c["video"].split()[1] in ("1080x1920", "2160x3840", "720x1280") else "CHECK",
                  "tier1_audience_30pct": "UNVERIFIED", "account_mapping": "UNVERIFIED"}
        out.append({**c, "staged_as": str(dst.relative_to(root)), "name": name, "queue_status": status, "checks": checks, "dup": dup})
    idx.save()
    (root / "reports" / "provided_compliance.json").write_text(json.dumps(out, indent=1))
    return out


def cmd_queue(start: date, per_day: int = 3, root: Path = ROOT) -> dict:
    picked = {c["slug"] for c in _load(root / "candidates" / "candidates.json", {}).get("candidates", [])
              if c["id"] in _load(root / "candidates" / "candidates.json", {}).get("picked", [])}
    # the current picks (best stories) go out first, then the rest in order
    origs = sorted((root / "output" / "original").glob("*.mp4"),
                   key=lambda p: (p.stem.split("_", 5)[-1] not in picked, p.name))
    prov = _load(root / "reports" / "provided_compliance.json", [])
    o = [{"id": p.stem, "kind": "original", "file": str(p.relative_to(root)), "caption": f"captions/{p.stem}.txt",
          "cover": f"output/covers/{p.stem}.jpg"} for p in origs]
    p = [{"id": c["name"], "kind": "provided", "file": c["staged_as"], "caption": f"captions/{c['name']}.txt", "cover": None}
         for c in prov if c["queue_status"] == "queue"]
    q = build_queue(o, p, start, per_day)
    q["held"] = [{"id": c["name"], "status": c["queue_status"], "why": c["why"] if c["queue_status"] != "hold_duplicate" else
                  (c["why"] if "Same story" in c["why"] else f"like {c['dup']['duplicate_of']}")} for c in prov if c["queue_status"] != "queue"]
    (root / "publishing_queue" / "queue.json").write_text(json.dumps(q, indent=1))
    sub = [{"post": r["id"], "kind": r["kind"], "platform": "instagram", "reel_url": None, "status": "post_first",
            "submit_to": "Content Rewards: The Cut FINALE PART 1 - Standard CLIPPING (manual)", "submitted_at": None,
            "keep_up_until": r["keep_up_until"]} for r in q["rows"]]
    (root / "submission_queue" / "submissions.json").write_text(json.dumps(
        {"mode": "MANUAL: you submit each Reel link yourself after it is live", "rows": sub}, indent=1))
    an = {"note": "Fill in from Instagram Insights / Content Rewards only. Nothing here is estimated or invented.",
          "cpm_usd": 2.0, "formula": "estimated_usd = eligible_views * 0.002",
          "rows": [{"post": r["id"], "views": None, "eligible_views": None, "tier1_share": None, "estimated_usd": None,
                    "retention_ok_until": r["keep_up_until"]} for r in q["rows"]]}
    (root / "analytics" / "performance.json").write_text(json.dumps(an, indent=1))
    return q


DAILY_MIN_SCORE = 90


def daily_next(n: int = 3, root: Path = ROOT, min_score: int = DAILY_MIN_SCORE) -> list[dict]:
    """The next unsent stories scoring >= min_score, best first. Nothing below the bar is ever
    padded in: if the bank runs short, fewer come back (the run says so)."""
    cd = _load(root / "candidates" / "candidates.json", {})
    sent = {x["id"] for x in _load(root / "reports" / "daily_deliveries.json", [])}
    bank = sorted((c for c in cd.get("candidates", []) if c.get("score", 0) >= min_score and not c.get("retired")
                   and c["id"] not in sent and c.get("compliance_gate") != "FAIL"), key=lambda c: -c["score"])
    out = []
    for c in bank[:n]:
        f = next(iter(sorted((root / "output" / "original").glob(f"the_cut_finale_part1_*_{c['slug']}.mp4"))), None)
        name = f.stem if f else None
        out.append({"id": c["id"], "score": c["score"], "title": c["hook"], "rendered": bool(f),
                    "file": str(f) if f else None, "caption_file": str(root / "captions" / f"{name}.txt") if name else None,
                    "caption": (root / "captions" / f"{name}.txt").read_text().strip() if name else None})
    return out


def daily_mark(ids: list[str], root: Path = ROOT) -> None:
    p = root / "reports" / "daily_deliveries.json"
    sent = _load(p, [])
    for i in ids:
        if i not in {x["id"] for x in sent}:
            sent.append({"id": i, "sent_on": date.today().isoformat()})
    p.write_text(json.dumps(sent, indent=1) + "\n")


def main(argv=None) -> int:
    import argparse
    ap = argparse.ArgumentParser(prog="python -m clipper.thecut", description="The Cut FINALE PART 1 campaign runner (never posts)")
    sp = ap.add_subparsers(dest="cmd", required=True)
    r = sp.add_parser("render", help="render the picked candidates (or --ids)")
    r.add_argument("--ids", default=None, help="comma-separated candidate ids, e.g. c05,c14,c22")
    t = sp.add_parser("transcribe", help="transcribe the episode and provided clips (cached)")
    t.add_argument("files", nargs="*", help="default: assets/original/* and assets/provided/*")
    sp.add_parser("provided", help="stage provided clips unmodified, caption + index them")
    q = sp.add_parser("queue", help="build the approval queue, submission queue and analytics sheet")
    q.add_argument("--start", default=None, help="first posting day YYYY-MM-DD (default: tomorrow)")
    q.add_argument("--per-day", type=int, default=3, choices=(2, 3))
    dl = sp.add_parser("daily", help="next unsent stories scoring >= 90 (JSON), or --mark ids once sent")
    dl.add_argument("--n", type=int, default=3)
    dl.add_argument("--mark", default=None, help="comma-separated candidate ids that were handed out")
    a = ap.parse_args(argv)
    if a.cmd == "daily":
        if a.mark:
            daily_mark(a.mark.split(","))
            print("marked sent:", a.mark)
        else:
            print(json.dumps(daily_next(a.n), indent=1, ensure_ascii=False))
        return 0
    if a.cmd == "transcribe":
        files = [Path(f) for f in a.files] or sorted((ROOT / "assets" / "original").glob("*.mp4")) + sorted(
            f for f in (ROOT / "assets" / "provided").iterdir() if f.suffix.lower() in (".mp4", ".mov"))
        cmd_transcribe(files)
    elif a.cmd == "render":
        cmd_render(a.ids.split(",") if a.ids else None)
    elif a.cmd == "provided":
        for c in cmd_provided():
            print(f"{c['queue_status']:15s} {c['name']}")
    else:
        start = date.fromisoformat(a.start) if a.start else date.today() + timedelta(days=1)
        qq = cmd_queue(start, a.per_day)
        for row in qq["rows"]:
            print(f"{row['slot']['you_ist']:>22s} | {row['slot']['new_york']:>14s} | {row['slot']['london']:>14s} | {row['kind']:8s} {row['id']}")
        print(qq["flag"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
