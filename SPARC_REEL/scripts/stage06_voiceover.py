"""Stage 06 - voice-over.

For each narration beat in configuration/sparc.yaml:
  * synthesise it with MoneyPrinterTurbo's voice service (Edge TTS) through scripts/adapters/mpt_tts.py,
    which also returns MoneyPrinterTurbo's word boundaries,
  * decode to 48 kHz mono, trim edge silence, gentle de-click fades,
  * place it on the timeline: lead-in, then each beat followed by its configured gap.
Then: light voice EQ/compression, level to -16 LUFS (final loudness is set in the mix),
faster-whisper ASR check per beat, and write
  voiceover/SPARC_VOICEOVER.wav, voiceover/words.json (absolute word times, display spelling),
  voiceover/beats.json, reports/voice_asr.json.

Run with an interpreter that has faster-whisper + soundfile + pyyaml (Nexus-Commercial/.venv).
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
import yaml

ROOT = Path(__file__).resolve().parents[1]
CFG = yaml.safe_load((ROOT / "configuration/sparc.yaml").read_text())
SR = CFG["voice"]["sample_rate"]
MPT_PY = ROOT / "repositories/MoneyPrinterTurbo/.venv/bin/python"
TAKES = ROOT / "voiceover/takes"
TAKES.mkdir(parents=True, exist_ok=True)

DISPLAY = {"spark": "SPARC", "m": None}  # tts spelling -> display spelling


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode:
        sys.exit(f"failed: {' '.join(map(str, cmd))}\n{r.stderr[-2000:]}")
    return r.stdout


def synth(beat: dict, force=False) -> tuple[np.ndarray, list[dict]]:
    v = CFG["voice"]
    mp3 = TAKES / f"{beat['id']}.mp3"
    txt = TAKES / f"{beat['id']}.txt"
    say = beat.get("say", beat["text"])
    key = f"{say}|{beat.get('rate', v['rate'])}|{v['voice']}"
    if force or not mp3.exists() or not txt.exists() or txt.read_text() != key:
        txt.write_text(key)
        (TAKES / f"{beat['id']}.say.txt").write_text(say)
        for attempt in range(4):  # Edge TTS occasionally drops a connection: retry
            r = subprocess.run([str(MPT_PY), str(ROOT / "scripts/adapters/mpt_tts.py"), "--voice", v["voice"], "--rate",
                                str(beat.get("rate", v["rate"])), "--text-file", str(TAKES / f"{beat['id']}.say.txt"), "--out", str(mp3)], capture_output=True, text=True)
            if r.returncode == 0:
                break
        else:
            sys.exit(f"TTS failed for {beat['id']}: {r.stderr[-800:]}")
        if False:
          run([str(MPT_PY), str(ROOT / "scripts/adapters/mpt_tts.py"), "--voice", v["voice"], "--rate",
             str(v["rate"]), "--text-file", str(txt), "--out", str(mp3)])
    wav = TAKES / f"{beat['id']}.wav"
    run(["ffmpeg", "-y", "-v", "error", "-i", str(mp3), "-ac", "1", "-ar", str(SR), "-c:a", "pcm_f32le", str(wav)])
    y, _ = sf.read(wav, dtype="float32")
    words = json.loads((TAKES / f"{beat['id']}.mp3.words.json").read_text())
    return y, words


def trim(y: np.ndarray, thr_db=-50):
    env = np.abs(y)
    k = int(0.01 * SR)
    env = np.convolve(env, np.ones(k) / k, "same")
    idx = np.where(env > 10 ** (thr_db / 20))[0]
    if not len(idx):
        return y, 0.0
    a = max(0, idx[0] - int(0.03 * SR))
    b = min(len(y), idx[-1] + int(0.12 * SR))
    seg = y[a:b].copy()
    f = int(0.004 * SR)
    seg[:f] *= np.linspace(0, 1, f)
    seg[-f * 4:] *= np.linspace(1, 0, f * 4)
    return seg, a / SR


def display_words(say_words: list[dict], text: str) -> list[dict]:
    """Map TTS words (Spark, M P S T M E) back onto the script spelling (SPARC, MPSTME)."""
    out, i = [], 0
    while i < len(say_words):
        w = dict(say_words[i])
        t = w["text"]
        if t == "M" and [x["text"].strip(".,") for x in say_words[i:i + 6]] == list("MPSTME"):
            last = say_words[i + 5]
            w = {"text": "MPSTME" + (last["text"][1:] if len(last["text"]) > 1 else ""), "start": w["start"], "end": last["end"]}
            i += 6
            out.append(w)
            continue
        w["text"] = re.sub(r"^Spark", "SPARC", t)
        out.append(w)
        i += 1
    # punctuation comes from the script, word by word
    script = text.replace("—", " — ").split()
    script = [s for s in script if s != "—"]
    if len(script) == len(out):
        for w, s in zip(out, script):
            w["text"] = s
    return out


def main():
    force = "--force" in sys.argv
    v = CFG["voice"]
    t = v["lead_in_s"]
    pieces, beats, words = [], [], []
    for beat in v["beats"]:
        y, bw = synth(beat, force)
        seg, off = trim(y)
        start = t
        for w in display_words(bw, beat["text"]):
            words.append({"beat": beat["id"], "text": w["text"], "start": round(start + w["start"] - off, 3),
                          "end": round(start + w["end"] - off, 3)})
        pieces.append((start, seg))
        dur = len(seg) / SR
        beats.append({"id": beat["id"], "scene": beat["scene"], "text": beat["text"], "start": round(start, 3),
                      "end": round(start + dur, 3), "duration": round(dur, 3)})
        t = start + dur + beat["gap_after"]
    total = t + v["tail_s"]
    out = np.zeros(int(total * SR) + 1, np.float32)
    for start, seg in pieces:
        i = int(round(start * SR))
        out[i:i + len(seg)] += seg

    raw = TAKES / "voice_raw.wav"
    sf.write(raw, out, SR, subtype="FLOAT")
    dst = ROOT / "voiceover/SPARC_VOICEOVER.wav"
    # voice polish: 80 Hz high-pass, a little low-mid cut, presence lift, gentle compression, -16 LUFS
    chain = v.get("polish") or ("highpass=f=80,equalizer=f=280:t=q:w=1.1:g=-2,equalizer=f=3600:t=q:w=1.2:g=2,"
             "equalizer=f=9500:t=q:w=0.9:g=1,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=2,"
             "loudnorm=I=-16:TP=-1.5:LRA=8:linear=true")
    run(["ffmpeg", "-y", "-v", "error", "-i", str(raw), "-af", chain, "-ar", str(SR), "-ac", "1",
         "-c:a", "pcm_s24le", str(dst)])
    (ROOT / "voiceover/words.json").write_text(json.dumps(words, indent=1))
    (ROOT / "voiceover/beats.json").write_text(json.dumps({"duration": round(total, 3), "beats": beats}, indent=1))
    print(f"voice: {dst}  total {total:.2f}s  speech end {beats[-1]['end']:.2f}s  words {len(words)}")
    for b in beats:
        print(f"  {b['id']} {b['scene']} {b['start']:6.2f}-{b['end']:6.2f}  {b['text'][:60]}")
    if "--no-asr" not in sys.argv:
        asr_check(beats)


def norm(s):
    s = s.lower().replace("sparc", "spark").replace("m p s t m e", "mpstme").replace("mps-tme", "mpstme")
    return re.sub(r"[^a-z0-9 ]+", " ", s.replace("-", " ")).split()


def asr_check(beats):
    from faster_whisper import WhisperModel
    m = WhisperModel("small.en", device="cpu", compute_type="int8")
    y, _ = sf.read(ROOT / "voiceover/SPARC_VOICEOVER.wav", dtype="float32")
    res = []
    for b in beats:
        a, e = int((b["start"] - 0.05) * SR), int((b["end"] + 0.1) * SR)
        seg = y[a:e]
        seg16 = np.interp(np.arange(0, len(seg), SR / 16000), np.arange(len(seg)), seg).astype(np.float32)
        segs, _ = m.transcribe(seg16, language="en", beam_size=5)
        heard = " ".join(s.text.strip() for s in segs)
        ref, hyp = norm(b["text"]), norm(heard)
        # word error rate (Levenshtein on words)
        d = np.arange(len(hyp) + 1)
        for i, r in enumerate(ref, 1):
            prev, d[0] = d.copy(), i
            for j, h in enumerate(hyp, 1):
                d[j] = min(prev[j] + 1, d[j - 1] + 1, prev[j - 1] + (r != h))
        wer = d[-1] / max(1, len(ref))
        res.append({"id": b["id"], "wer": round(float(wer), 3), "heard": heard})
        print(f"  ASR {b['id']} wer={wer:.2f}  {heard}")
    (ROOT / "reports").mkdir(exist_ok=True)
    (ROOT / "reports/voice_asr.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
