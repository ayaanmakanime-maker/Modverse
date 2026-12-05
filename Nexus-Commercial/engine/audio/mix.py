#!/usr/bin/env python3
"""
Sound-design mixer: voice + word-anchored SFX + ambience bed → mastered stereo mix.

  python engine/audio/mix.py --project nexus-reel

Reads projects/<slug>/project.json (audio.sfxCues, audio.mixLoudness), the measured timeline.json and
the cue sheet. Every cue is anchored to a spoken word ("s04_meet:nexus"), so a re-voiced or re-timed
project re-mixes without hand edits. The bed and SFX are sidechain-ducked under the voice, then the
sum is normalised to the platform target (Reels: -14 LUFS, -1 dBTP) with a true-peak limiter.

Outputs: audio/<slug>/stems/{voice,sfx,bed}.wav, audio/<slug>/mix.wav (+ copy in assets/audio/<slug>/),
audio/<slug>/mix_report.json (cue list with resolved times, loudness of stems and mix).

Cue fields: at (anchor), offset (frames), sfx (name in engine/audio/sfx.py), args (kwargs), gain (dB),
align ("start" | "end" | "peak"), pan (-1..1, optional), duck (bool, default true).
Anchors: "<segment>:<word>" (word frame), "<segment>:<word>@end" (word end), "frame:<n>", "seg:<segment>@end".
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import sfx as S  # noqa: E402

SR = S.SR
WORD = re.compile(r"[A-Za-z0-9]+(?:['’][A-Za-z0-9]+)*")


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        sys.exit(f"command failed: {' '.join(cmd)}\n{p.stderr[-2000:]}")
    return p.stderr


def measure(path: Path) -> dict:
    err = run(["ffmpeg", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"])
    tail = err[err.rindex("Summary:"):]
    get = lambda key: float(re.search(rf"{key}:\s+(-?[\d.]+|-inf)", tail).group(1).replace("-inf", "-200"))
    return {"integrated_lufs": get("I"), "lra_lu": get("LRA"), "true_peak_dbtp": get("Peak")}


class Anchors:
    def __init__(self, tl: dict):
        self.fps = tl["fps"]
        self.segs = {s["id"]: s for s in tl["segments"]}
        self.total = tl["durationInFrames"]

    def frame(self, a: str) -> float:
        if a.startswith("frame:"):
            return float(a[6:])
        if a == "end":
            return float(self.total)
        if a.startswith("seg:"):
            sid, _, what = a[4:].partition("@")
            s = self.segs[sid]
            return float(s["endFrame"] if what == "end" else s["startFrame"])
        sid, _, rest = a.partition(":")
        word, _, mod = rest.partition("@")
        s = self.segs.get(sid)
        if s is None:
            sys.exit(f"cue anchor {a!r}: no segment {sid!r}")
        for w in s["words"]:
            if WORD.findall(w["w"].lower()) == WORD.findall(word.lower()):
                return w["end"] * self.fps if mod == "end" else float(w["frame"])
        sys.exit(f"cue anchor {a!r}: word {word!r} not in {sid} ({' '.join(w['w'] for w in s['words'])})")


def place(bus: np.ndarray, x: np.ndarray, at_sample: int, gain_db: float):
    g = 10 ** (gain_db / 20)
    a = max(0, at_sample)
    skip = a - at_sample
    b = min(len(bus), at_sample + len(x))
    if b > a:
        bus[a:b] += x[skip: skip + (b - a)] * g


def envelope_db(v: np.ndarray, attack=0.015, release=0.28) -> np.ndarray:
    """Voice level follower (dBFS), fast attack / slow release, for sidechain ducking."""
    hop = 240
    frames = len(v) // hop + 1
    pad = np.pad(v, (0, frames * hop - len(v)))
    rms = np.sqrt((pad.reshape(frames, hop) ** 2).mean(axis=1) + 1e-12)
    a_c, r_c = np.exp(-hop / (attack * SR)), np.exp(-hop / (release * SR))
    out = np.empty_like(rms)
    s = 0.0
    for i, x in enumerate(rms):
        c = a_c if x > s else r_c
        s = c * s + (1 - c) * x
        out[i] = s
    db = 20 * np.log10(out + 1e-9)
    return np.repeat(db, hop)[: len(v)]


def duck_gain(env_db: np.ndarray, depth_db: float, floor=-48.0, knee=14.0) -> np.ndarray:
    amt = np.clip((env_db - floor) / knee, 0, 1)
    return 10 ** (-depth_db * amt / 20)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    ap.add_argument("--no-sfx", action="store_true")
    ap.add_argument("--no-bed", action="store_true")
    a = ap.parse_args()

    pdir = ROOT / "projects" / a.project
    proj = json.loads((pdir / "project.json").read_text())
    tl = json.loads((pdir / "timeline.json").read_text())
    cues_doc = json.loads((ROOT / proj["audio"]["sfxCues"]).read_text())
    target = proj["audio"].get("mixLoudness", {"integrated_lufs": -14, "true_peak_dbtp": -1.0})
    A = Anchors(tl)
    fps = tl["fps"]
    n = int(round(tl["durationInFrames"] / fps * SR))

    # voice (mono → centre)
    v, sr = sf.read(ROOT / tl["audio"], dtype="float64")
    if v.ndim > 1:
        v = v.mean(axis=1)
    if sr != SR:
        v = signal.resample_poly(v, SR, sr)
    v = np.pad(v, (0, max(0, n - len(v))))[:n]
    voice = np.stack([v, v], axis=1)
    env_db = envelope_db(v)

    out_dir = ROOT / "audio" / a.project
    stems = out_dir / "stems"
    stems.mkdir(parents=True, exist_ok=True)
    report = {"cues": []}

    # ---- sfx bus
    sfx_bus = np.zeros((n, 2))
    sfx_dry_noduck = np.zeros((n, 2))
    if not a.no_sfx:
        for i, c in enumerate(cues_doc["cues"]):
            fn = S.REGISTRY[c["sfx"]]
            args = dict(c.get("args", {}))
            if "seed" in fn.__code__.co_varnames and "seed" not in args:
                args["seed"] = cues_doc.get("seed", 1) * 1000 + i
            x = fn(**args).astype(np.float64)
            fr = A.frame(c["at"]) + c.get("offset", 0)
            s = int(round(fr / fps * SR))
            align = c.get("align", "start")
            if align == "end":
                s -= len(x)
            elif align == "peak":
                s -= int(len(x) * args.get("peak", 0.6))
            if "pan" in c:
                p = c["pan"]
                x = x * np.array([np.cos((p + 1) * np.pi / 4), np.sin((p + 1) * np.pi / 4)]) * 1.4142
            place(sfx_bus if c.get("duck", True) else sfx_dry_noduck, x, s, c.get("gain", -12))
            report["cues"].append({"sfx": c["sfx"], "at": c["at"], "t_s": round(s / SR, 3), "dur_s": round(len(x) / SR, 3), "gain": c.get("gain", -12)})
        # shared space: a short hall send so the foley sits in one room
        send = cues_doc.get("reverbSend", 0.12)
        wet = S.add_verb(sfx_bus + sfx_dry_noduck, wet=1.0, dur=1.5, seed=77)[:n] - (sfx_bus + sfx_dry_noduck)
        sfx_g = duck_gain(env_db, cues_doc.get("sfxDuck_db", 3.5))[:, None]
        sfx_bus = sfx_bus * sfx_g + sfx_dry_noduck + send * wet * sfx_g

    # ---- bed
    bed = np.zeros((n, 2))
    if not a.no_bed and "bed" in cues_doc:
        B = cues_doc["bed"]
        secs = [{**s, "start": A.frame(s["start"]) / fps + s.get("startOffset_s", 0), "end": A.frame(s["end"]) / fps + s.get("endOffset_s", 0)} for s in B["sections"]]
        bed = S.bed(n / SR, secs, seed=B.get("seed", 11), air_db=B.get("air_db", -24)).astype(np.float64)[:n]
        tail = int(B.get("fadeOut_s", 1.6) * SR)
        bed[-tail:] *= np.linspace(1, 0, tail)[:, None] ** 2
        bed *= 10 ** (B.get("gain_db", -20) / 20)
        bed *= duck_gain(env_db, B.get("duck_db", 8.0))[:, None]

    sfx_gain = 10 ** (cues_doc.get("sfxBus_db", 0) / 20)
    # phones can't reproduce < 40 Hz; content there only costs headroom
    sfx_bus = S.butter(sfx_bus, "highpass", 40, order=4) * sfx_gain
    for name, x in (("voice", voice), ("sfx", sfx_bus), ("bed", bed)):
        sf.write(stems / f"{name}.wav", x.astype(np.float32), SR, subtype="FLOAT")
        report[f"stem_{name}"] = measure(stems / f"{name}.wav") if np.abs(x).max() > 0 else None

    mix = voice + sfx_bus + bed
    raw = out_dir / "mix_raw.wav"
    sf.write(raw, mix.astype(np.float32), SR, subtype="FLOAT")
    m0 = measure(raw)
    gain = target["integrated_lufs"] - m0["integrated_lufs"]
    lim = 10 ** ((target["true_peak_dbtp"] - 0.4) / 20)
    out = out_dir / "mix.wav"
    run(["ffmpeg", "-y", "-v", "error", "-i", str(raw), "-af",
         f"volume={gain:.3f}dB,aresample=192000,alimiter=limit={lim:.4f}:attack=1.5:release=80:level=false,aresample=48000",
         "-ar", "48000", "-c:a", "pcm_s24le", str(out)])
    raw.unlink()
    report["mix"] = measure(out)
    report["target"] = target
    pub = ROOT / "assets" / "audio" / a.project / "mix.wav"
    pub.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(out, pub)
    (out_dir / "mix_report.json").write_text(json.dumps(report, indent=2))
    print(f"mix → {out.relative_to(ROOT)}  {report['mix']}  ({len(report['cues'])} cues)")
    for k in ("voice", "sfx", "bed"):
        print(f"  stem {k:5s} {report[f'stem_{k}']}")


if __name__ == "__main__":
    main()
