#!/usr/bin/env python3
"""Voiceover generation pipeline (topic-independent).

project.json -> script.json + voice profile
  -> Kokoro synthesis per segment (cached by content hash)
  -> silence trim + word timestamps
  -> optional Whisper pronunciation QA (auto-retry with a speed nudge)
  -> assembly with directed pauses, edge fades and per-delivery gain
  -> FFmpeg mastering chain from the voice profile + two-pass loudness normalisation
  -> audio/<slug>/voiceover.wav and projects/<slug>/timeline.json (frame-accurate)

Usage:
  python engine/voice/generate_voiceover.py --project projects/nexus/project.json [--only id,id] [--qa]
        [--voice voices/other.json] [--speed-scale 1.0] [--gap-scale 1.0]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

ROOT = Path(__file__).resolve().parents[2]
KOKORO_SR = 24000


def load_json(p: Path) -> dict:
    return json.loads(p.read_text())


def deep_merge(a: dict, b: dict) -> dict:
    out = dict(a)
    for k, v in b.items():
        out[k] = deep_merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out


# ---------------------------------------------------------------- synthesis
_pipe = None
_voice_pack = None


def kokoro(voice: dict):
    global _pipe, _voice_pack
    if _pipe is None:
        from kokoro import KPipeline  # heavy import, lazy
        _pipe = KPipeline(lang_code=voice.get("lang_code", "a"), repo_id=voice.get("model", "hexgrad/Kokoro-82M"))
        blend = voice["blend"]
        total = sum(blend.values())
        _voice_pack = sum(_pipe.load_voice(name) * (w / total) for name, w in blend.items())
    return _pipe, _voice_pack


def synth(text: str, voice: dict, speed: float):
    pipe, pack = kokoro(voice)
    chunks, words, offset = [], [], 0.0
    for r in pipe(text, voice=pack, speed=speed):
        a = r.audio.numpy().astype(np.float32)
        for t in r.tokens or []:
            if t.start_ts is None or t.end_ts is None or not re.search(r"\w", t.text):
                continue
            words.append({"w": t.text, "start": offset + float(t.start_ts), "end": offset + float(t.end_ts)})
        chunks.append(a)
        offset += len(a) / KOKORO_SR
    return np.concatenate(chunks), words


def trim(audio: np.ndarray, words: list, thresh_db: float, pad_s: float = 0.03, tail_pad_s: float = 0.14):
    """Trim silence. The tail pad is generous so quiet trailing fricatives (the final /s/) survive."""
    thr = 10 ** (thresh_db / 20)
    win = int(0.01 * KOKORO_SR)
    env = np.sqrt(np.convolve(audio ** 2, np.ones(win) / win, mode="same"))
    idx = np.where(env > thr)[0]
    if len(idx) == 0:
        return audio, words
    s = max(0, idx[0] - int(pad_s * KOKORO_SR))
    last_word = int(max([w["end"] for w in words], default=0) * KOKORO_SR)
    e = min(len(audio), max(idx[-1], last_word) + int(tail_pad_s * KOKORO_SR))
    shift = s / KOKORO_SR
    dur = (e - s) / KOKORO_SR
    w2 = [{**w, "start": max(0.0, w["start"] - shift), "end": min(dur, w["end"] - shift)} for w in words]
    return audio[s:e], w2


# ---------------------------------------------------------------- QA (ASR)
_asr = None


def asr_check(audio: np.ndarray, text: str) -> tuple[float, str]:
    global _asr
    from faster_whisper import WhisperModel
    if _asr is None:
        _asr = WhisperModel("small.en", device="cpu", compute_type="int8")
    y = resample_poly(audio, 16000, KOKORO_SR).astype(np.float32)
    segs, _ = _asr.transcribe(y, beam_size=5, language="en")
    heard = " ".join(s.text.strip() for s in segs)
    norm = lambda s: re.sub(r"[^a-z' ]", " ", s.lower().replace("’", "'")).split()
    ref, hyp = norm(text), norm(heard)
    # word error rate via edit distance
    d = np.zeros((len(ref) + 1, len(hyp) + 1), dtype=int)
    d[:, 0] = range(len(ref) + 1)
    d[0, :] = range(len(hyp) + 1)
    for i in range(1, len(ref) + 1):
        for j in range(1, len(hyp) + 1):
            d[i, j] = min(d[i - 1, j] + 1, d[i, j - 1] + 1, d[i - 1, j - 1] + (ref[i - 1] != hyp[j - 1]))
    return d[-1, -1] / max(1, len(ref)), heard


# ---------------------------------------------------------------- mastering
def ffmpeg_chain(voice: dict) -> str:
    parts = []
    for f in voice["processing"]["chain"]:
        params = ":".join(f"{k}={v}" for k, v in f["params"].items())
        parts.append(f"{f['filter']}={params}" if params else f["filter"])
    ps = voice["processing"].get("pitch_shift_semitones", 0)
    if ps:
        ratio = 2 ** (ps / 12)
        parts.insert(0, f"asetrate={48000 * ratio:.0f},aresample=48000,atempo={1 / ratio:.5f}")
    return ",".join(parts)


def run(cmd: list[str]) -> str:
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        sys.exit(f"command failed: {' '.join(cmd)}\n{p.stderr[-2000:]}")
    return p.stderr


def master(raw: Path, out: Path, voice: dict) -> dict:
    L = voice["loudness"]
    chain = ffmpeg_chain(voice)
    pre = raw.with_name("voiceover_processed.wav")
    run(["ffmpeg", "-y", "-v", "error", "-i", str(raw), "-af", chain, "-ar", "48000", "-c:a", "pcm_f32le", str(pre)])
    ln = f"loudnorm=I={L['integrated_lufs']}:TP={L['true_peak_dbtp']}:LRA={L['lra']}"
    err = run(["ffmpeg", "-y", "-i", str(pre), "-af", ln + ":print_format=json", "-f", "null", "-"])
    m = json.loads(err[err.rindex("{"): err.rindex("}") + 1])
    second = (f"{ln}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
              f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    # final safety limiter keeps true peak under target even if loudnorm falls back to dynamic mode
    lim = f"alimiter=limit={10 ** ((L['true_peak_dbtp'] - 0.3) / 20):.4f}:attack=2:release=60:level=false"
    run(["ffmpeg", "-y", "-v", "error", "-i", str(pre), "-af", f"{second},aresample=192000,{lim},aresample=48000",
         "-ar", "48000", "-c:a", "pcm_s24le", str(out)])
    pre.unlink(missing_ok=True)
    return measure(out)


def measure(path: Path) -> dict:
    err = run(["ffmpeg", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"])
    tail = err[err.rindex("Summary:"):]
    get = lambda key: float(re.search(rf"{key}:\s+(-?[\d.]+)", tail).group(1))
    return {"integrated_lufs": get("I"), "lra_lu": get("LRA"), "true_peak_dbtp": get("Peak")}


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    ap.add_argument("--only", default="", help="comma-separated segment ids to regenerate")
    ap.add_argument("--voice", default="", help="override voice profile path")
    ap.add_argument("--qa", action="store_true", help="Whisper pronunciation check with automatic retry")
    ap.add_argument("--speed-scale", type=float, default=None)
    ap.add_argument("--gap-scale", type=float, default=None)
    args = ap.parse_args()

    proj_path = (ROOT / args.project).resolve()
    proj = load_json(proj_path)
    slug = proj["slug"]
    script = load_json(ROOT / proj["narration"]["script"])
    voice = load_json(ROOT / (args.voice or proj["narration"]["voice"]))
    voice = deep_merge(voice, proj["narration"].get("voiceOverrides", {}))
    pacing = proj["narration"].get("pacing", {})
    speed_scale = args.speed_scale if args.speed_scale is not None else pacing.get("speedScale", 1.0)
    gap_scale = args.gap_scale if args.gap_scale is not None else pacing.get("gapScale", 1.0)
    fps = proj["video"]["fps"]

    seg_dir = ROOT / "audio" / slug / "narration-segments"
    seg_dir.mkdir(parents=True, exist_ok=True)
    only = {s for s in args.only.split(",") if s}
    perf = voice["performance"]

    qa_report = []
    # A "unit" is what Kokoro synthesises in one call: a single segment, or a connected take — several
    # consecutive segments sharing `take`, spoken as one breath so the intonation flows across lines
    # like a real presenter (instead of a full-stop reset on every line). Word timestamps split the
    # take back into its segments, so scene sync is unchanged.
    units = []
    for seg in script["segments"]:
        if seg.get("take") and units and units[-1][0].get("take") == seg["take"]:
            units[-1].append(seg)
        else:
            units.append([seg])

    word_re = re.compile(r"[A-Za-z0-9]+(?:['’][A-Za-z0-9]+)*")
    placed = []  # (segments, audio, [words per segment], gap_after)
    for unit in units:
        first = unit[0]
        uid = first["take"] if len(unit) > 1 else first["id"]
        d = perf.get(first.get("delivery", ""), {})
        speed = round(first.get("speed", d.get("speed", voice["base_speed"])) * speed_scale, 4)
        say = " ".join(sg.get("say", sg["text"]) for sg in unit)
        text = " ".join(sg["text"] for sg in unit)
        key = hashlib.sha1(json.dumps([say, voice["blend"], voice["model"], speed,
                                       voice["processing"]["trim_silence_db"], "trim2"]).encode()).hexdigest()[:12]
        wav, meta_p = seg_dir / f"{uid}.wav", seg_dir / f"{uid}.json"
        cached = meta_p.exists() and wav.exists() and load_json(meta_p).get("key") == key
        if cached and not (only & ({sg["id"] for sg in unit} | {uid})):
            audio, _ = sf.read(wav, dtype="float32")
            meta = load_json(meta_p)
        else:
            audio, words = synth(say, voice, speed)
            audio, words = trim(audio, words, voice["processing"]["trim_silence_db"])
            meta = {"key": key, "id": uid, "segments": [sg["id"] for sg in unit], "text": text, "speed": speed, "words": words}
            if args.qa:
                wer, heard = asr_check(audio, text)
                tries = 0
                while wer > 0 and tries < 3:  # nudge speed: Kokoro is deterministic per input
                    tries += 1
                    s2 = round(speed * (1 + 0.03 * tries * (-1) ** tries), 4)
                    a2, w2 = synth(say, voice, s2)
                    a2, w2 = trim(a2, w2, voice["processing"]["trim_silence_db"])
                    wer2, heard2 = asr_check(a2, text)
                    if wer2 < wer:
                        audio, words, wer, heard, speed = a2, w2, wer2, heard2, s2
                        meta.update(words=words, speed=speed)
                meta["asr"] = {"heard": heard, "wer": round(wer, 3), "retries": tries}
            sf.write(wav, audio, KOKORO_SR, subtype="PCM_24")
            meta_p.write_text(json.dumps(meta, indent=2))
            print(f"  synth {uid:<16} {len(audio) / KOKORO_SR:5.2f}s speed={speed}"
                  + (f"  ASR wer={meta['asr']['wer']} '{meta['asr']['heard']}'" if "asr" in meta else ""), flush=True)
        if "asr" in meta:
            qa_report.append({"id": uid, **meta["asr"]})
        # split the unit's words back into its segments
        counts = [len(word_re.findall(sg.get("say", sg["text"]))) for sg in unit]
        words = meta["words"]
        if sum(counts) != len(words):
            sys.exit(f"take {uid}: {len(words)} timed words but the text has {sum(counts)}; "
                     "check `say` spellings or split the take")
        per, i = [], 0
        for c in counts:
            per.append(words[i:i + c])
            i += c
        gain = 10 ** (first.get("gain_db", d.get("gain_db", 0.0)) / 20)
        last = unit[-1]
        dl = perf.get(last.get("delivery", ""), {})
        gap = last.get("gap_after_s", dl.get("gap_after_s", 0.4)) * gap_scale
        placed.append((unit, audio * gain, per, gap))

    # ---- assemble
    lead = proj["audio"].get("leadIn_s", 0.5)
    hold = proj["audio"].get("endHold_s", 2.5)
    fade = int(voice["processing"].get("edge_fade_ms", 12) / 1000 * KOKORO_SR)
    t = lead
    pieces, timeline = [np.zeros(int(lead * KOKORO_SR), np.float32)], []
    for unit, audio, per, gap in placed:
        a = audio.copy()
        if len(a) > 2 * fade:
            ramp = np.linspace(0, 1, fade, dtype=np.float32)
            a[:fade] *= ramp
            a[-fade:] *= ramp[::-1]
        dur = len(a) / KOKORO_SR
        for k, (seg, words) in enumerate(zip(unit, per)):
            s0 = t if k == 0 else t + words[0]["start"] - 0.03
            s1 = t + dur if k == len(unit) - 1 else t + words[-1]["end"] + 0.08
            timeline.append({
                "id": seg["id"], "scene": seg.get("scene"), "text": seg["text"], "delivery": seg.get("delivery"),
                "take": seg.get("take"), "start": round(s0, 4), "end": round(s1, 4),
                "words": [{"w": w["w"], "start": round(t + w["start"], 4), "end": round(t + w["end"], 4)} for w in words],
            })
        pieces += [a, np.zeros(int(gap * KOKORO_SR), np.float32)]
        t += dur + gap
    # last gap replaced by end hold
    pieces[-1] = np.zeros(int(hold * KOKORO_SR), np.float32)
    total = timeline[-1]["end"] + hold
    raw = np.concatenate(pieces)
    raw48 = resample_poly(raw, 2, 1).astype(np.float32)

    out_dir = ROOT / "audio" / slug
    raw_p = out_dir / "voiceover_raw.wav"
    sf.write(raw_p, raw48, 48000, subtype="FLOAT")
    final = out_dir / "voiceover.wav"
    stats = master(raw_p, final, voice)
    raw_p.unlink()
    # copy into the Remotion public dir for rendering
    pub = ROOT / "assets" / "audio" / slug
    pub.mkdir(parents=True, exist_ok=True)
    shutil.copy(final, pub / "voiceover.wav")

    for s in timeline:
        s["startFrame"] = round(s["start"] * fps)
        s["endFrame"] = round(s["end"] * fps)
        for w in s["words"]:
            w["frame"] = round(w["start"] * fps)
    manifest = {
        "project": slug, "fps": fps, "duration_s": round(total, 3), "durationInFrames": int(np.ceil(total * fps)),
        "voice": voice["id"], "blend": voice["blend"], "audio": "audio/" + slug + "/voiceover.wav",
        "loudness": stats, "segments": timeline,
    }
    (ROOT / "projects" / slug / "timeline.json").write_text(json.dumps(manifest, indent=2))
    if qa_report:
        (ROOT / "audio" / slug / "asr_report.json").write_text(json.dumps(qa_report, indent=2))
    print(f"voiceover: {final.relative_to(ROOT)}  duration={total:.2f}s  "
          f"I={stats['integrated_lufs']} LUFS  TP={stats['true_peak_dbtp']} dBTP  LRA={stats['lra_lu']} LU")


if __name__ == "__main__":
    main()
