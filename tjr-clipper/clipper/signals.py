"""Moment detection beyond the transcript rubric: what kind of moment it is, how it sounds, how much
happens on screen, and where viewers themselves pointed (clips, comment timestamps).

Signals per candidate window (all from the source itself, nothing generated):
  moment types   funny reaction, unexpected event, streamer rage, gaming highlight, shocking
                 statement, emotional, argument/debate, educational insight, high energy,
                 curiosity/story: phrase patterns in his words + the audio's shape
  audio          loudness vs the stream's own baseline (peaks, bursts), speech rate
  visual         scene changes and on-screen motion from the low-res analysis copy;
                 face presence/expressiveness (YuNet landmarks) on the full-quality section
  engagement     viewer-made Twitch clips (vod_offset, view_count), YouTube comment timestamps

`rank()` blends them into `predicted` (0-100) = how likely the moment holds a short-form viewer,
and orders candidates by it. The rubric `score` is kept as is, so existing quality bars (min_score,
auto-publish bar) mean the same as before. Weights live in config.json "signals".
"""
from __future__ import annotations

import math
import re
import subprocess
from pathlib import Path

import numpy as np

PROFANITY = re.compile(r"\b(fuck\w*|shit\w*|damn|hell|wtf|bullshit)\b", re.I)
TYPES = {
    "funny_reaction": [r"\b(ha){2,}\b", r"\b(lol|lmao|lmfao|rofl)\b", r"\bi'?m (dead|dying|crying)\b", r"\bthat'?s hilarious\b",
                       r"\bbro what\b", r"\bi can'?t (even|breathe)\b", r"\bstop it\b", r"\bnah+\b"],
    "unexpected_event": [r"\bwhat the\b", r"\bno way\b", r"\bwait,? what\b", r"\bout of nowhere\b", r"\bdid (that|he|she|it|you) just\b",
                         r"\bholy\b", r"\boh my (god|gosh)\b", r"\bare you serious\b", r"\bi did ?n'?t expect\b"],
    "streamer_rage": [r"\bare you (kidding|joking|serious)\b", r"\bi'?m (so )?(pissed|done|tilted|furious|losing it)\b",
                      r"\bthis is (bullshit|ridiculous|insane|unbelievable)\b", r"\bwhy (does|is) this always\b", r"\bi hate (this|it)\b"],
    "gaming_highlight": [r"\b(clutch|ace|headshot|one ?tap|team ?wipe|boss|gg|victory|ranked|1v\d|no ?scope|carried|speedrun|world record)\b",
                         r"\b(kill(ed|s)?|died|respawn|loot|raid)\b"],
    "shocking_statement": [r"\bthe truth is\b", r"\bnobody (talks|tells|knows)\b", r"\bi('?ve| have) never (told|said)\b",
                           r"\bunpopular opinion\b", r"\bhot take\b", r"\b(million|billion)\b", r"\bi lost (everything|it all)\b",
                           r"\bthey don'?t want you to know\b"],
    "emotional": [r"\bi love (you|this|that)\b", r"\bproud of\b", r"\bi miss\b", r"\b(cried|crying|tears)\b", r"\bgrateful\b",
                  r"\bmeans (a lot|everything)\b", r"\bmy (mom|dad|mother|father|family|brother|sister)\b", r"\bthank you so much\b"],
    "argument_debate": [r"\byou'?re wrong\b", r"\bthat'?s not true\b", r"\bno,? no,? no\b", r"\blisten to me\b", r"\bi disagree\b",
                        r"\bargu(e|ing|ment)\b", r"\bchat,? (you'?re|is) wrong\b", r"\bdebate\b", r"\bhow (can|could) you say\b"],
    "educational": [r"\bthe reason (is|why)\b", r"\bhere'?s (how|why|what)\b", r"\bstep (one|1|two|2)\b", r"\bthe (rule|key|secret) (is|to)\b",
                    r"\bif you want to\b", r"\bwhat you (need|want|have) to do\b", r"\bbiggest mistake\b", r"\bthe way (it|this) works\b"],
    "curiosity_story": [r"\blet me tell you\b", r"\bso (one time|yesterday|last (week|night|year))\b", r"\bguess what\b",
                        r"\byou won'?t believe\b", r"\bstory time\b", r"\bwhat happened (was|next)\b", r"\bthe craziest\b",
                        r"\bremember when\b"],
}
LABELS = {"funny_reaction": "Funny reaction", "unexpected_event": "Unexpected event", "streamer_rage": "Streamer rage",
          "gaming_highlight": "Gaming highlight", "shocking_statement": "Shocking statement", "emotional": "Emotional moment",
          "argument_debate": "Argument / debate", "educational": "Educational insight", "high_energy": "High energy",
          "curiosity_story": "Curiosity / story"}
DEFAULT_WEIGHTS = {"rubric": 0.55, "audio": 0.15, "moment": 0.12, "engagement": 0.10, "visual": 0.08}


# ------------------------------------------------------------------ per-second tracks

class Tracks:
    """Per-second arrays over the whole source: loudness (dB), words, scene cuts, motion, hints."""

    def __init__(self, audio, words: list[dict], duration: float, scene_times: list[float] | None = None,
                 motion: np.ndarray | None = None, hints: list[dict] | None = None):
        n = max(1, int(math.ceil(duration or (words[-1]["e"] if words else 1))))
        self.n = n
        db = np.full(n, -90.0)
        if audio is not None:
            sr = audio.sr
            x = audio.x
            for k in range(min(n, len(x) // sr + 1)):
                seg = x[k * sr:(k + 1) * sr].astype(np.float32)
                if len(seg):
                    rms = float(np.sqrt(np.mean(seg * seg))) / 32768.0
                    db[k] = 20 * math.log10(rms + 1e-6)
        self.db = db
        voiced = db[db > -60]
        self.base = float(np.median(voiced)) if len(voiced) else -30.0
        self.spread = float(np.median(np.abs(voiced - self.base))) * 1.4826 if len(voiced) else 6.0
        self.spread = max(2.0, self.spread)
        wc = np.zeros(n)
        for w in words:
            k = int(w["s"])
            if 0 <= k < n:
                wc[k] += 1
        self.words = wc
        spoken = wc[wc > 0]
        self.rate = float(np.median(spoken)) if len(spoken) else 2.5
        sc = np.zeros(n)
        for t in scene_times or []:
            if 0 <= int(t) < n:
                sc[int(t)] += 1
        self.scenes = sc
        self.motion = motion if motion is not None and len(motion) else None
        self.hints = hints or []

    def window(self, s: float, e: float) -> dict:
        a, b = max(0, int(s)), min(self.n, max(int(s) + 1, int(math.ceil(e))))
        db = self.db[a:b]
        z = (db - self.base) / self.spread
        peak = float(np.percentile(z, 90)) if len(z) else 0.0
        burst = float((z > 2.0).mean()) if len(z) else 0.0
        rate = float(self.words[a:b].sum() / max(1, b - a)) / max(0.5, self.rate)
        out = {"loud_peak_z": round(peak, 2), "loud_bursts": round(burst, 3), "speech_rate_x": round(rate, 2),
               "scene_changes": int(self.scenes[a:b].sum())}
        if self.motion is not None:
            m = self.motion[a:min(b, len(self.motion))]
            out["motion"] = round(float(m.mean()) if len(m) else 0.0, 2)
        hits = [h for h in self.hints if s - 5 <= h["t"] <= e + 5]
        out["engagement"] = round(min(1.0, sum(h.get("weight", 0.5) for h in hits)), 3)
        out["engagement_why"] = [h.get("why") for h in hits][:3]
        return out


def visual_tracks(video: Path) -> tuple[np.ndarray | None, list[float]]:
    """One decode of the low-res analysis copy (2 fps, 64x36 gray): on-screen motion per second
    (mean absolute frame difference, 0-255) and scene-change times (difference spikes).
    (None, []) for audio-only sources."""
    w, h = 64, 36
    try:
        p = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-an", "-vf", f"fps=2,scale={w}:{h},format=gray",
                            "-f", "rawvideo", "-"], capture_output=True, timeout=1800)
    except Exception:
        return None, []
    k = len(p.stdout) // (w * h)
    if p.returncode != 0 or k < 3:
        return None, []
    f = np.frombuffer(p.stdout[:k * w * h], np.uint8).reshape(k, h, w).astype(np.int16)
    d = np.abs(np.diff(f, axis=0)).mean(axis=(1, 2))
    per_sec = d[: (len(d) // 2) * 2].reshape(-1, 2).mean(axis=1) if len(d) >= 2 else d
    thr = max(25.0, float(np.median(d) + 6 * (np.median(np.abs(d - np.median(d))) * 1.4826 + 0.5)))
    scenes = [round((i + 1) / 2, 2) for i in np.nonzero(d > thr)[0]]
    return per_sec, scenes


# ------------------------------------------------------------------ moment types

def moment_types(text: str, sig: dict) -> dict:
    """Score (0-1) per moment type from his words and the audio shape of the window."""
    t = text.lower()
    n_words = max(1, len(t.split()))
    out = {}
    for k, pats in TYPES.items():
        hits = sum(len(re.findall(p, t)) for p in pats)
        out[k] = min(1.0, hits / 2.0)
    prof = len(PROFANITY.findall(t)) / n_words
    loud = max(0.0, min(1.0, sig.get("loud_peak_z", 0) / 3.0))
    out["streamer_rage"] = min(1.0, out["streamer_rage"] + 0.5 * min(1.0, prof * 15) * loud)
    out["funny_reaction"] = min(1.0, out["funny_reaction"] + 0.3 * sig.get("loud_bursts", 0) * 3)
    out["unexpected_event"] = min(1.0, out["unexpected_event"] * (0.7 + 0.3 * loud) + 0.2 * loud * (sig.get("scene_changes", 0) > 0))
    out["high_energy"] = round(min(1.0, 0.6 * loud + 0.4 * max(0.0, min(1.0, sig.get("speech_rate_x", 1) - 0.8))), 3)
    out["curiosity_story"] = min(1.0, out["curiosity_story"] + 0.1 * t.count("?"))
    return {k: round(v, 3) for k, v in out.items()}


def rank(cands: list[dict], tracks: Tracks, cfg: dict, top: int = 400) -> list[dict]:
    """Add signals + `predicted` to the best `top` windows (by rubric) and order them by it."""
    w = {**DEFAULT_WEIGHTS, **((cfg.get("signals") or {}).get("weights") or {})}
    head, tail = cands[:top], cands[top:]
    for c in head:
        sig = tracks.window(c["s"], c["e"])
        types = moment_types(c.get("text") or "", sig)
        best = max(types, key=types.get)
        audio = 100 * max(0.0, min(1.0, 0.6 * max(0.0, sig["loud_peak_z"]) / 3 + 0.4 * min(1.0, sig["loud_bursts"] * 4)))
        visual = None
        if "motion" in sig or sig["scene_changes"]:
            visual = 100 * min(1.0, 0.5 * min(1.0, sig.get("motion", 0) / 12) + 0.5 * min(1.0, sig["scene_changes"] / 4))
        parts = {"rubric": float(c.get("score") or 0), "audio": audio, "moment": 100 * types[best],
                 "engagement": 100 * sig["engagement"], "visual": visual}
        used = {k: v for k, v in parts.items() if v is not None}
        tot_w = sum(w[k] for k in used)
        c["predicted"] = round(sum(w[k] * v for k, v in used.items()) / tot_w, 1)
        c["signals"] = {**sig, "moment_type": best if types[best] >= 0.25 else None,
                        "moment_scores": {k: v for k, v in types.items() if v > 0}, "parts": {k: round(v, 1) for k, v in used.items()}}
        if c["signals"]["moment_type"]:
            c.setdefault("reasons", []).append(f"{LABELS[best].lower()} ({types[best]:.2f})")
        if sig["engagement"] > 0:
            c.setdefault("reasons", []).append("viewers pointed here: " + "; ".join(x for x in sig["engagement_why"] if x))
    head.sort(key=lambda c: c.get("predicted", 0), reverse=True)
    return head + tail


# ------------------------------------------------------------------ face expressiveness (full quality)

def face_activity(video: Path, every: float = 0.5, max_frames: int = 160) -> dict:
    """Face presence and expressiveness on a fetched section: how often a face is visible, how much
    its landmarks move (mouth width vs eye distance: talking, laughing, shouting) and how much the
    head moves. A proxy for visible reactions, not an emotion classifier."""
    import cv2

    from .reframe import FaceDetector
    cap = cv2.VideoCapture(str(video))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    step = max(1, int(round(fps * every)))
    det = FaceDetector()
    ratios, centers, seen, total, i = [], [], 0, 0, 0
    while total < max_frames:
        ok = cap.grab()
        if not ok:
            break
        if i % step == 0:
            ok, frame = cap.retrieve()
            if not ok:
                break
            total += 1
            faces = []
            if det.yunet is not None:
                h, w = frame.shape[:2]
                scale = 960 / w if w > 960 else 1.0
                small = cv2.resize(frame, (int(w * scale), int(h * scale))) if scale != 1.0 else frame
                det.yunet.setInputSize((small.shape[1], small.shape[0]))
                _, fs = det.yunet.detect(small)
                faces = list(fs) if fs is not None else []
            if faces:
                f = max(faces, key=lambda f: f[2] * f[3])
                seen += 1
                if len(f) >= 14:
                    eye = math.dist((f[4], f[5]), (f[6], f[7])) or 1.0
                    mouth = math.dist((f[10], f[11]), (f[12], f[13]))
                    ratios.append(mouth / eye)
                centers.append((f[0] + f[2] / 2, f[1] + f[3] / 2, f[2]))
        i += 1
    cap.release()
    expr = float(np.std(ratios)) if len(ratios) > 3 else 0.0
    move = 0.0
    if len(centers) > 3:
        c = np.array(centers)
        move = float(np.mean(np.abs(np.diff(c[:, :2], axis=0))) / max(1.0, float(np.median(c[:, 2]))))
    return {"face_presence": round(seen / total, 3) if total else 0.0, "expressiveness": round(min(1.0, expr * 6), 3),
            "head_motion": round(min(1.0, move * 4), 3), "samples": total}
