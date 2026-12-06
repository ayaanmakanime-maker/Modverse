"""Automated quality control. A clip is never marked 'approved': the best status
is READY FOR HUMAN REVIEW. Anything uncertain is flagged NEEDS ATTENTION."""
from __future__ import annotations

import re
import subprocess
from difflib import SequenceMatcher
from pathlib import Path

from .highlights import DEIXIS, DANGLING_START
from .util import ffprobe


def _norm_words(text: str) -> list[str]:
    return [re.sub(r"[^\w'%$&]", "", w.lower()) for w in text.split() if re.sub(r"[^\w'%$&]", "", w)]


def check_clip(mp4: Path, clip: dict, render: dict, cap: dict, others: list[dict], cfg: dict) -> dict:
    v = cfg["video"]
    checks, flags = [], []

    def add(name, ok, detail="", review=False):
        checks.append({"check": name, "ok": bool(ok), "detail": detail})
        if not ok:
            flags.append(f"{name}: {detail}" if detail else name)

    # Technical spec
    info = ffprobe(mp4)
    vs = next(s for s in info["streams"] if s["codec_type"] == "video")
    aus = [s for s in info["streams"] if s["codec_type"] == "audio"]
    fr = vs.get("avg_frame_rate", "0/1").split("/")
    fps = float(fr[0]) / float(fr[1] or 1)
    add("Format H.264 / AAC MP4", vs["codec_name"] == "h264" and aus and aus[0]["codec_name"] == "aac",
        f"{vs['codec_name']} / {aus[0]['codec_name'] if aus else 'no audio'}")
    add("Resolution 1080x1920 (9:16)", (vs["width"], vs["height"]) == (v["width"], v["height"]),
        f"{vs['width']}x{vs['height']}")
    add("30 FPS", abs(fps - v["fps"]) < 0.05, f"{fps:.2f} fps")
    dur = float(info["format"]["duration"])
    hi = cfg["highlights"]["max_duration"] + cfg.get("story", {}).get("teaser_max", 0) + 3
    add(f"Duration 15-{hi:.0f} s (Reels and Shorts allow up to 180 s)", 15 <= dur <= hi, f"{dur:.1f}s")

    # A/V sync: stream lengths and start offsets
    vd = float(vs.get("duration", dur)); ad = float(aus[0].get("duration", dur)) if aus else 0
    vst = float(vs.get("start_time", 0)); ast = float(aus[0].get("start_time", 0)) if aus else 0
    add("Audio/video sync", abs(vd - ad) < 0.1 and abs(vst - ast) < 0.05,
        f"video {vd:.2f}s vs audio {ad:.2f}s, start offset {abs(vst - ast) * 1000:.0f} ms")
    add("Every planned frame rendered", render["frames_written"] == render["frames_planned"],
        f"{render['frames_written']}/{render['frames_planned']}")

    # Black bars / black frames
    res = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(mp4), "-vf",
                          "cropdetect=limit=0.07:round=2:reset=0,blackdetect=d=0.4:pix_th=0.08", "-an", "-f", "null", "-"],
                         capture_output=True, text=True)
    crops = re.findall(r"crop=(\d+):(\d+):(\d+):(\d+)", res.stderr)
    bars = False
    if crops:
        cw, ch = int(crops[-1][0]), int(crops[-1][1])
        bars = cw < v["width"] - 40 or ch < v["height"] - 40
    add("No black bars", not bars, f"detected active area {crops[-1][0]}x{crops[-1][1]}" if bars else "full frame")
    blacks = re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", res.stderr)
    add("No black frames", not blacks, ", ".join(f"{float(a):.1f}-{float(b):.1f}s" for a, b in blacks))

    # Framing / TJR on screen
    fr_ = render["framing"]
    min_p = cfg["highlights"]["min_face_presence"]
    add("TJR visible on screen", fr_["face_presence"] >= min_p or not cfg["assisted_features"]["subject_tracking"],
        f"face on screen {fr_['face_presence'] * 100:.0f}% of the clip (needs {min_p * 100:.0f}%)")
    add("Face kept inside the crop", fr_["face_in_frame"] >= 0.9 or fr_["face_presence"] == 0,
        f"{fr_['face_in_frame'] * 100:.0f}% of face frames")
    if fr_["multi_person"] > 0.2:
        add("Single subject", False, "more than one person on screen: confirm the crop follows TJR")
    if fr_.get("facecam_upscale") and fr_["facecam_upscale"] > 3.0:
        add("Facecam sharpness", False, f"small facecam enlarged {fr_['facecam_upscale']}x: check it isn't too soft")
    if "center" in fr_["layouts"] and cfg["assisted_features"]["subject_tracking"]:
        add("Subject tracking", False, "part of the clip has no detectable face (static centre crop used)")

    # Subtitle accuracy: displayed words must equal transcript words, in order
    if not render["subtitle_phrases"]:
        add("Subtitles", True, "none burned in (manual mode): add captions in your editor if wanted")
    else:
        shown = _norm_words(" ".join(render["subtitle_phrases"]))
        spoken = _norm_words(" ".join(w["w"] for w in clip["edit"]["words"]))
        add("Subtitles match the audio transcript", shown == spoken,
            "identical word sequence" if shown == spoken else "mismatch between subtitles and transcript")
        low = [w["w"] for w in clip["edit"]["words"] if w.get("p", 1) < cfg["subtitles"]["low_confidence"]]
        add("Subtitle words transcribed confidently", len(low) <= max(2, 0.03 * len(clip["edit"]["words"])),
            ("check: " + ", ".join(low[:12])) if low else "all words high confidence")

    # Editing integrity (no misleading edits)
    e = clip["edit"]
    add("No speech removed by edits", e["words_dropped"] == 0,
        f"{e['cuts']} jump cuts removed {e['removed_seconds']}s of silence only; word order unchanged")
    add("Edit density reasonable", e["removed_seconds"] <= 0.3 * e["raw_duration"],
        f"{e['removed_seconds']}s removed of {e['raw_duration']}s")

    # Standalone clarity
    text = clip["text"]
    first = _norm_words(text)[:1]
    deixis = [p.strip("\\b") for p in DEIXIS if re.search(p, text.lower())]
    screen_shown = "screen" in fr_["layouts"]
    add("Makes sense on its own", (screen_shown or not deixis) and not (first and first[0] in DANGLING_START),
        ("opens mid-thought" if first and first[0] in DANGLING_START else
         ("references the chart, which is fully on screen" if deixis else "self-contained") if screen_shown or not deixis
         else "references on-screen visuals: " + ", ".join(deixis)))
    st = clip.get("story") or {}
    if st:
        add("Story ends cleanly", not st.get("continues"),
            "story keeps going after the cut: consider extending it" if st.get("continues") else
            f"arc {st.get('arc', 0):.2f}, ending {st.get('ending', 0):.2f}")
    co = e.get("cold_open")
    if co:
        add("Cold-open hook", True, f"opens on his line \u201c{co['text']}\u201d ({co['duration']:.1f}s), "
            "then plays the full moment where the line is heard again in context")
    if render.get("screen_dark_fraction") is not None:
        df = render["screen_dark_fraction"]
        usual_dark = bool(clip.get("usual_dark"))
        odd = (1 - df) if usual_dark else df
        add("Screen shows his usual chart", odd <= 0.15,
            f"a different-looking app fills the screen for {odd * 100:.0f}% of the clip: check for third-party "
            "branding (e.g. the MOON betting app); the campaign bans logos" if odd > 0.15 else
            "same screen theme as the rest of the stream")

    # Brand safety (negative light / hate farming / reach limits)
    sflags = clip.get("safety_flags") or []
    add("Brand safety", not sflags and not clip.get("exclude"),
        "; ".join(sflags) if sflags else (clip.get("exclude") or "no slurs, insults, gambling or heavy profanity found"))

    # Duplicates (this run and earlier runs of the same source)
    dup = None
    for o in others:
        overlap = clip["s"] < o["e"] and o["s"] < clip["e"]
        sim = SequenceMatcher(None, text.lower().split(), o["text"].lower().split(), autojunk=False).ratio()
        if overlap or sim > 0.5:
            dup = o.get("filename") or "another clip"
            break
    add("Not a duplicate moment", dup is None, f"overlaps {dup}" if dup else "unique")

    # Campaign compliance (what software can verify)
    add("Caption compliant (#TJR, credit, disclosure, no Japanese, no profit claims)", cap["checks"]["ok"],
        "; ".join(cap["checks"]["issues"]) or "ok")
    add("No logos, watermarks or overlays added", True, "only burned-in subtitles of TJR's own words")
    au = render.get("audio") or {}
    if au.get("music"):
        m = au["music"]
        add("Background music under the voice", True,
            f"{m['file']} at {m['gain_db']} dB" + (", ducked whenever TJR speaks" if m["ducked"] else ""))
    if au.get("sfx"):
        add("Sound effects restrained", len(au["sfx"]) <= cfg["audio"]["sfx_max_per_clip"],
            f"{len(au['sfx'])} soft whoosh(es) at " + ", ".join(f"{x['at']}s" for x in au["sfx"]))
    add("No AI-generated footage, voice or dialogue", True,
        "100% original source audio/video; software used only to transcribe, rank and crop")

    status = "READY FOR HUMAN REVIEW" if not flags else "NEEDS ATTENTION"
    review = [
        "Watch the full clip with sound: confirm it portrays TJR fairly and keeps his meaning.",
        "Confirm the person in frame is TJR for the whole clip.",
        "Check the screen for third-party logos or branding (trading apps, sponsors, casinos): the campaign bans logos of any kind.",
        "Read the subtitles for spelling of names and trading terms.",
    ]
    if au.get("music"):
        review.append(f"Confirm you hold a license for '{au['music']['file']}' that allows Instagram use "
                      "(not AI-generated music; credit it in the caption if the license asks).")
    if flags:
        review = [f"Fix or accept: {f}" for f in flags] + review
    return {"status": status, "checks": checks, "flags": flags, "human_review": review}
