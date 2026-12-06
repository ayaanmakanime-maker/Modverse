"""Local speech-to-text with faster-whisper (free, offline after the first model download).

Output is word-level timestamps. Nothing here generates or alters speech; the
glossary only nudges spelling of trading terms the speaker actually says.
"""
from __future__ import annotations

import re
from pathlib import Path

import numpy as np

from .util import log, read_json, run, write_json

# Case-only normalisation of terms the speaker says. Never adds or swaps words.
CASE_FIXES = {
    "tjr": "TJR", "fvg": "FVG", "fvgs": "FVGs", "ict": "ICT", "nq": "NQ", "smt": "SMT",
    "nasdaq": "Nasdaq", "apex": "Apex", "topstep": "Topstep", "s&p": "S&P", "spy": "SPY",
    "cpi": "CPI", "fomc": "FOMC", "ai": "AI", "ceo": "CEO",
}
NON_SPEECH = re.compile(r"^[\[(].*[\])]$")


def extract_audio(video: Path, wav: Path) -> Path:
    if not wav.exists():
        log("Extracting audio track...")
        run(["ffmpeg", "-y", "-v", "error", "-i", str(video), "-vn", "-ac", "1", "-ar", "16000",
             "-c:a", "pcm_s16le", str(wav)])
    return wav


def normalize_words(words: list[dict]) -> list[dict]:
    """Rejoin numbers Whisper splits into two tokens ("$64" ",000." -> "$64,000."), so subtitles,
    headlines and money detection see the figure he actually said. Only joins; never changes text."""
    out: list[dict] = []
    for w in words:
        prev = out[-1] if out else None
        if prev and w["s"] - prev["e"] <= 0.35 and (
                (re.match(r"^[,.]\d", w["w"]) and re.search(r"\d$", prev["w"]))
                or (re.match(r"^\d{3}\b", w["w"]) and re.search(r"\d,$", prev["w"]))):
            out[-1] = {**prev, "w": prev["w"] + w["w"], "e": w["e"], "p": min(prev.get("p", 1), w.get("p", 1))}
            continue
        out.append(w)
    return out


def _fix_case(word: str) -> str:
    m = re.match(r"^(\W*)([\w&']+)(\W*)$", word)
    if not m:
        return word
    pre, core, post = m.groups()
    fixed = CASE_FIXES.get(core.lower())
    return f"{pre}{fixed}{post}" if fixed else word


def transcribe(video: Path, root: Path, vid: str, cfg: dict) -> dict:
    out = root / "transcripts" / f"{vid}.json"
    tcfg = cfg["transcription"]
    if out.exists():
        data = read_json(out)
        if data.get("model") == tcfg["model"]:
            log(f"Reusing transcript {out.name}")
            return {**data, "words": normalize_words(data["words"])}

    wav = extract_audio(video, root / "work" / f"{vid}.wav")
    from faster_whisper import WhisperModel  # type: ignore

    log(f"Transcribing locally with Whisper '{tcfg['model']}' (first run downloads the model)...")
    model = WhisperModel(tcfg["model"], device="auto", compute_type=tcfg.get("compute_type", "int8"))
    from .highlights import Audio
    pcm = np.asarray(Audio(wav).x, dtype=np.float32) / 32768.0
    segments, info = model.transcribe(
        pcm, language="en", beam_size=5, word_timestamps=True, vad_filter=True,
        vad_parameters={"min_silence_duration_ms": 500},
        initial_prompt=tcfg.get("glossary") or None, condition_on_previous_text=False,
    )
    words, segs = [], []
    last_report = 0.0
    for s in segments:
        seg_words = []
        for w in (s.words or []):
            text = w.word.strip()
            if not text or NON_SPEECH.match(text):
                continue
            item = {"w": _fix_case(text), "s": round(w.start, 3), "e": round(w.end, 3), "p": round(w.probability, 3)}
            words.append(item)
            seg_words.append(item)
        if seg_words:
            segs.append({"s": seg_words[0]["s"], "e": seg_words[-1]["e"],
                         "text": " ".join(x["w"] for x in seg_words)})
        if s.end - last_report > 120:
            last_report = s.end
            log(f"  transcribed {int(s.end // 60)} of {int(info.duration // 60)} min")

    data = {"model": tcfg["model"], "duration": info.duration, "language": info.language,
            "words": normalize_words(words), "segments": segs}
    write_json(out, data)
    _write_srt(segs, out.with_suffix(".srt"))
    out.with_suffix(".txt").write_text("\n".join(f"[{int(s['s']//60):02d}:{s['s']%60:04.1f}] {s['text']}" for s in segs))
    log(f"Transcript saved: {len(words)} words")
    return data


def _write_srt(segs: list[dict], path: Path) -> None:
    def t(x: float) -> str:
        h, r = divmod(x, 3600)
        m, s = divmod(r, 60)
        return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int((s % 1) * 1000):03d}"
    lines = []
    for i, s in enumerate(segs, 1):
        lines += [str(i), f"{t(s['s'])} --> {t(s['e'])}", s["text"], ""]
    path.write_text("\n".join(lines))
