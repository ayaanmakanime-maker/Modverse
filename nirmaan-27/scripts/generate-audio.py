"""NIRMAAN '27 audio: voice-over, original score, sound design and the mixes.

    .venv/bin/python scripts/generate-audio.py vo      # per-scene narration, measured and placed (writes src/audio/voiceover.json)
    .venv/bin/python scripts/generate-audio.py music   # original 120 BPM score (assets/audio/score.wav + stems)
    .venv/bin/python scripts/generate-audio.py sfx     # sound design bus (assets/audio/sfx.wav + reports/sfx_cues.json)
    .venv/bin/python scripts/generate-audio.py mix     # final mix (voice + music + sfx) and music-only mix, -14 LUFS / <= -1 dBTP
    .venv/bin/python scripts/generate-audio.py all

Everything is generated here: the narration comes from Microsoft Edge's online neural TTS (free, no key; see the licence
note in reports/ATTRIBUTION_AND_LICENSES.md), the score and every sound effect are synthesised from oscillators and noise
(scripts/audio/sfx.py), so there is no third-party music or sample. To use a recorded voice instead, put a 48 kHz WAV per
line at assets/audio/vo_override/<scene>.wav and run `vo` again: the takes are measured and placed the same way.
Timing and wording live in src/config/production.json.
"""
from __future__ import annotations

import asyncio
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts/audio"))
import sfx as S  # noqa: E402

P = json.loads((ROOT / "src/config/production.json").read_text())
FPS = P["fps"]
TOTAL = P["durationInFrames"] / FPS  # 44.000 s exactly
SR = 48000
N = int(round(TOTAL * SR))
SCN = {s["id"]: (s["from"] / FPS, s["to"] / FPS) for s in P["scenes"]}
AUD = ROOT / "assets/audio"
TAKES = AUD / "vo_takes"
REP = ROOT / "reports"
for d in (AUD, TAKES, REP, ROOT / "src/audio"):
    d.mkdir(parents=True, exist_ok=True)


def run(cmd: list[str]) -> str:
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"failed: {' '.join(cmd)}\n{r.stderr[-1500:]}")
    return r.stdout + r.stderr


def ffprobe_dur(path: Path) -> float:
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)]).strip())


def ebur(path: Path) -> dict:
    out = run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"])
    s = out[out.rfind("Summary:"):]
    g = lambda k: float(re.search(rf"{k}:\s+(-?[\d.]+|-inf)", s).group(1).replace("-inf", "-120"))
    return {"integrated_lufs": g("I"), "lra_lu": g("LRA"), "true_peak_dbtp": g("Peak")}


# ------------------------------------------------------------------ voice-over
def tts(text: str, voice: str, rate: str, out: Path):
    # The session's HTTPS goes through a proxy whose CA is in a bundle; edge_tts builds its SSL context from certifi.
    bundle = os.environ.get("SSL_CERT_FILE") or "/root/.ccr/ca-bundle.crt"
    if os.path.exists(bundle):
        import certifi
        certifi.where = lambda: bundle
    import edge_tts

    async def go():
        for attempt in range(4):
            try:
                await edge_tts.Communicate(text, voice, rate=rate).save(str(out))
                if out.stat().st_size > 1000:
                    return
            except Exception as e:  # dropped connections happen: retry
                err = e
        raise SystemExit(f"TTS failed: {err}")
    asyncio.run(go())


def load_trim(src: Path, dst: Path) -> float:
    """Decode to 48 kHz mono, trim edge silence (-45 dB), 8 ms / 30 ms fades; return the ffprobe-measured duration."""
    af = ("silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03,areverse,"
          "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse,"
          "afade=t=in:d=0.008,areverse,afade=t=in:d=0.03,areverse")
    run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-af", af, "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s24le", str(dst)])
    return ffprobe_dur(dst)


def stage_vo():
    v = P["voice"]
    margin = v["margin_s"]
    placed, report = [], []
    for i, line in enumerate(P["lines"]):
        a, b = SCN[line["scene"]]
        start = a + line["offset_s"]
        room = b - margin - start
        say = line.get("say", line["text"])
        override = AUD / "vo_override" / f"{line['scene']}.wav"
        wav = TAKES / f"{i + 1:02d}_{line['scene']}.wav"
        rate = line.get("rate", v["rate"])
        if override.exists():
            dur = load_trim(override, wav)
            rate = "recorded"
        else:
            # synthesise at the configured rate; if the take does not fit its scene, speed up in 1% steps (up to voice.max_rate)
            r = int(rate.strip("%+"))
            while True:
                mp3 = TAKES / f"{i + 1:02d}_{line['scene']}.mp3"
                key = TAKES / f"{i + 1:02d}_{line['scene']}.key"
                k = f"{say}|{v['voice']}|{r:+d}%"
                if not (mp3.exists() and key.exists() and key.read_text() == k):
                    tts(say, v["voice"], f"{r:+d}%", mp3)
                    key.write_text(k)
                dur = load_trim(mp3, wav)
                if dur <= room or r + 1 > int(v.get("max_rate", "+16%").strip("%+")):
                    break
                r += 1
            rate = f"{r:+d}%"
        fits = dur <= room + 1e-6
        report.append({"scene": line["scene"], "text": line["text"], "said": say, "rate": rate, "start_s": round(start, 3),
                       "end_s": round(start + dur, 3), "duration_ffprobe_s": round(dur, 3), "scene_window_s": [a, b],
                       "room_s": round(room, 3), "fits": fits})
        print(f"{line['scene']:12s} {dur:5.2f}s in {room:5.2f}s  rate {rate:>5s}  {'ok' if fits else 'DOES NOT FIT'}")
        placed.append((start, wav))
    if not all(r["fits"] for r in report):
        sys.exit("a line does not fit its scene: shorten it in src/config/production.json")
    for x, y in zip(report, report[1:]):
        assert x["end_s"] < y["start_s"], "voice-over lines overlap"

    # assemble, then a gentle broadcast polish: HPF, presence, de-ess, 2:1 compression, level -16 LUFS (stem)
    track = np.zeros(N, np.float32)
    for start, wav in placed:
        x, sr = sf.read(wav, dtype="float32")
        i = int(round(start * SR))
        track[i:i + len(x)] += x[: N - i]
    raw = AUD / "vo_raw.wav"
    sf.write(raw, track, SR, subtype="PCM_24")
    chain = ("highpass=f=85,equalizer=f=250:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1.2:g=1.5,"
             "deesser=i=0.35:m=0.5:f=0.55,acompressor=threshold=-20dB:ratio=2:attack=8:release=120:makeup=2,"
             "loudnorm=I=-16:TP=-2:LRA=9")
    run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-af", chain, "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s24le",
         "-t", f"{TOTAL:.6f}", str(AUD / "voiceover.wav")])

    # word timings + intelligibility check with faster-whisper (local model)
    words_out = []
    try:
        from faster_whisper import WhisperModel
        model = WhisperModel("small.en", device="cpu", compute_type="int8")
        for r, (start, wav) in zip(report, placed):
            x, sr = sf.read(wav, dtype="float32")
            x16 = signal.resample_poly(x, 1, 3).astype(np.float32)  # 48 kHz -> 16 kHz for Whisper
            segs, _ = model.transcribe(x16, language="en", word_timestamps=True, beam_size=5)
            ws = [w for s in segs for w in s.words]
            heard = " ".join(w.word.strip() for w in ws)
            r["asr"] = heard
            norm = lambda s: re.sub(r"[^a-z0-9 ]", "", s.lower().replace("-", " ")).split()
            ref, hyp = norm(r["said"]), norm(heard)
            d = np.zeros((len(ref) + 1, len(hyp) + 1), int)
            d[:, 0], d[0, :] = range(len(ref) + 1), range(len(hyp) + 1)
            for ii in range(1, len(ref) + 1):
                for jj in range(1, len(hyp) + 1):
                    d[ii, jj] = min(d[ii - 1, jj] + 1, d[ii, jj - 1] + 1, d[ii - 1, jj - 1] + (ref[ii - 1] != hyp[jj - 1]))
            r["wer"] = round(d[-1, -1] / max(1, len(ref)), 3)
            words_out.append([{"w": w.word.strip(), "start": round(start + w.start, 3), "end": round(start + w.end, 3)} for w in ws])
            print(f"   ASR {r['wer']:.2f}  {heard}")
    except ImportError:
        words_out = [[] for _ in placed]
    cues = {"fps": FPS, "lines": [{**{k: r[k] for k in ("scene", "text", "start_s", "end_s")}, "words": w} for r, w in zip(report, words_out)]}
    (ROOT / "src/audio/voiceover.json").write_text(json.dumps(cues, indent=1))
    (REP / "voiceover_fit.json").write_text(json.dumps({"voice": v["voice"], "lines": report, "stem": ebur(AUD / "voiceover.wav")}, indent=2))
    print("voiceover ->", AUD / "voiceover.wav")


# ------------------------------------------------------------------ cue helpers
def _words():
    return json.loads((ROOT / "src/audio/voiceover.json").read_text())["lines"]


def w(scene: str, word: str, n: int = 1, fallback: float = 0.5) -> float:
    """Absolute time (s) of the n-th word in a scene's line that starts with `word` (same rule as wordAt in timeline.ts)."""
    line = next(l for l in _words() if l["scene"] == scene)
    nz = lambda x: re.sub(r"[^a-z0-9]", "", x.lower())
    hits = [x for x in line["words"] if nz(x["w"]).startswith(nz(word))]
    if len(hits) >= n:
        return round(hits[n - 1]["start"] * FPS) / FPS
    return line["start_s"] + fallback * (line["end_s"] - line["start_s"])


def sf_(scene: str, frame: float) -> float:
    """Scene-relative frame -> absolute seconds."""
    return SCN[scene][0] + frame / FPS


def accents() -> dict:
    return {
        "title": w("reveal", "nirm", fallback=0.7) - 8 / FPS,
        "solve": w("challenge", "solve"), "build": w("challenge", "build"), "automate": w("challenge", "compete") - 8 / FPS,
        "win": w("rewards", "cash") - 10 / FPS, "finale": w("timeline", "grand") - 6 / FPS,
    }


# ------------------------------------------------------------------ music
def stage_music():
    import score
    st = score.compose(TOTAL, accents())
    (AUD / "stems").mkdir(exist_ok=True)
    sf.write(AUD / "score.wav", st["mix"].astype(np.float32), SR, subtype="PCM_24")
    for k in ("drums", "bass", "harmony", "lead"):
        v = st[k]
        sf.write(AUD / "stems" / f"{k}.wav", (v / (np.abs(v).max() + 1e-9) * 0.7).astype(np.float32), SR, subtype="PCM_16")
    print("score ->", AUD / "score.wav", f"{len(st['mix']) / SR:.3f}s")


# ------------------------------------------------------------------ sound design
def cue_sheet() -> list[dict]:
    C: list[dict] = []

    def cue(t, sound, gain_db=-12.0, align="start", note="", **kw):
        C.append({"t": round(float(t), 3), "sound": sound, "gain_db": gain_db, "align": align, "note": note, "kw": kw})

    A = accents()
    # 1 hook
    cue(0.0, "impact", -13, sub_hz=(55, 30), bright=0.25, verb=0.4, seed=1, note="cold open sub")
    cue(0.0, "swell", -16, dur=3.4, root_hz=55.0, seed=2, note="tension bed")
    cue(sf_("hook", 40), "whoosh", -17, dur=1.3, f0=260, f1=2200, f2=600, seed=3, note="particle launches through the network")
    for k, word in enumerate(("what", "your", "could")):
        cue(w("hook", word) - 3 / FPS, "swish", -21, seed=4 + k, note=f"text: {word}")
    cue(w("hook", "everything") - 6 / FPS, "pop", -18, pitch=520, note="EVERYTHING lands")
    cue(sf_("hook", 206), "riser", -15, align="end", dur=1.4, f0=250, f1=5000, seed=8, note="into the energy wave")
    cue(sf_("hook", 208), "impact", -6, sub_hz=(62, 30), bright=0.8, verb=0.3, seed=9, note="bass impact + energy wave")
    # 2 reveal
    cue(sf_("reveal", 2), "whoosh", -16, dur=1.3, f0=300, f1=2600, f2=800, seed=10, note="ribbons draw")
    cue(sf_("reveal", 78), "shimmer", -18, dur=1.8, root_hz=880.0, seed=11, note="ribbons meet: infinity")
    cue(w("reveal", "spark"), "tick", -22, pitch=4200, note="SPARC PRESENTS")
    cue(w("reveal", "she"), "pop", -24, pitch=900, note="SheBuilds logo")
    cue(A["title"], "impact", -9, sub_hz=(70, 34), bright=0.9, verb=0.35, seed=12, note="title: निर्माण ’27")
    cue(A["title"] + 0.1, "shimmer", -16, dur=2.0, root_hz=1318.5, seed=13, note="metallic sweep")
    cue(sf_("reveal", 268), "whoosh", -14, dur=0.7, seed=14, note="exit flare")
    # 3 hackathon
    cue(sf_("hackathon", 0), "suck", -18, dur=0.5, seed=15, note="land on the board")
    cue(w("hackathon", "national") - 4 / FPS, "ticks", -22, n=10, dur=0.5, seed=16, note="label")
    cue(w("hackathon", "ai") - 4 / FPS, "impact", -11, sub_hz=(80, 40), bright=0.6, verb=0.2, seed=17, note="AI")
    cue(w("hackathon", "workflow") - 4 / FPS, "rise_pops", -20, n=6, dur=0.5, seed=18, note="energy reaches the workflow nodes")
    cue(w("hackathon", "automation") - 4 / FPS, "rise_pops", -20, n=8, dur=0.6, f0=640, f1=1280, seed=19)
    cue(sf_("hackathon", 300) - 0.02, "riser", -15, align="end", dur=1.0, seed=20, note="zoom into the node")
    cue(sf_("hackathon", 236), "whoosh", -14, dur=1.1, f0=200, f1=3200, f2=500, seed=21, note="camera dive")
    # 4 challenge
    cue(sf_("challenge", 0), "shimmer", -18, dur=1.2, root_hz=1174.7, seed=22, note="flare out of the node")
    for k, key in enumerate(("solve", "build", "automate")):
        t = A[key] - 4 / FPS if key != "automate" else A[key]
        cue(t, "toggle", -16, seed=23 + k, note=key.upper())
        cue(t, "swish", -20, seed=30 + k)
    cue(sf_("challenge", 40), "ticks", -26, n=24, dur=4.5, f_lo=2500, f_hi=6000, seed=33, note="data packets between panels")
    cue(sf_("challenge", 328), "swish", -14, dur=0.5, seed=34, note="light-sweep exit")
    # 5 rewards
    cue(sf_("rewards", 10), "swell", -16, dur=1.6, root_hz=110.0, seed=35, note="trophy rises")
    cue(A["win"], "impact", -9, sub_hz=(66, 33), bright=1.0, verb=0.4, seed=36, note="WIN BIG.")
    cue(A["win"] + 0.12, "shimmer", -15, dur=1.8, root_hz=1568.0, seed=37, note="gold glint")
    for k, (word, n) in enumerate((("cash", 1), ("internships", 1), ("in", 2), ("exclusive", 1))):
        cue(w("rewards", word, n), "chime", -24, notes=(1046.5 * (1 + 0.12 * k), 1568.0), gap=0.05, dur=0.6, seed=38 + k, note=f"reward card: {word}")
    cue(sf_("rewards", 300), "riser", -16, align="end", dur=0.9, seed=42, note="beam climbs")
    # 6 timeline
    cue(sf_("timeline", 0), "whoosh", -17, dur=0.8, f0=500, f1=3000, f2=900, seed=43, note="light path")
    cue(sf_("timeline", 18), "click", -20, note="ROUND 1 card")
    cue(w("timeline", "january") - 6 / FPS, "toggle", -16, seed=44, note="DEADLINE card (orange pulse)")
    cue(w("timeline", "january") - 6 / FPS + 1.25, "click", -20, seed=45, note="RESULTS card")
    cue(A["finale"], "impact", -12, sub_hz=(74, 37), bright=0.7, verb=0.35, seed=46, note="GRAND FINALE card")
    cue(A["finale"] + 0.15, "chime", -17, notes=(1318.5, 1760.0), seed=47)
    # 7 eligibility
    cue(w("eligibility", "solo") - 4 / FPS, "pop", -18, pitch=640, note="solo module lights")
    cue(w("eligibility", "team") - 4 / FPS, "whoosh", -17, dur=0.9, seed=48, note="modules glide in")
    cue(w("eligibility", "team") + 46 / FPS, "click", -14, tone_hz=1600, note="modules lock")
    cue(w("eligibility", "colleges") - 6 / FPS, "shimmer", -21, dur=1.2, root_hz=987.8, seed=49)
    cue(w("eligibility", "skill") - 6 / FPS, "shimmer", -21, dur=1.2, root_hz=1318.5, seed=50)
    cue(sf_("eligibility", 266), "riser", -13, align="end", dur=1.5, seed=51, note="into the energy wave")
    cue(sf_("eligibility", 268), "impact", -8, sub_hz=(60, 30), bright=0.8, verb=0.35, seed=52, note="energy wave")
    # 8 CTA
    cue(sf_("cta", 0), "shimmer", -17, dur=2.0, root_hz=880.0, seed=53, note="call to action resolves")
    cue(sf_("cta", 264), "swish", -15, dur=0.9, f0=900, f1=5200, seed=54, note="closing light sweep")
    cue(42.0, "impact", -8, sub_hz=(65, 32), bright=0.7, verb=0.5, seed=55, note="final resolve (on the bar)")
    return C


def render_cues(C):
    bus = np.zeros((N + SR * 4, 2))
    for c in C:
        x = S.REGISTRY[c["sound"]](**c["kw"]).astype(float)
        if x.ndim == 1:
            x = np.stack([x, x], 1)
        t = c["t"] - (len(x) / SR if c["align"] == "end" else 0)
        i = int(round(t * SR))
        if i < 0:
            x, i = x[-i:], 0
        bus[i:i + len(x)] += x * 10 ** (c["gain_db"] / 20)
    return bus[:N]


def stage_sfx():
    C = cue_sheet()
    bus = render_cues(C)
    sf.write(AUD / "sfx.wav", bus.astype(np.float32), SR, subtype="FLOAT")
    (REP / "sfx_cues.json").write_text(json.dumps(C, indent=1, ensure_ascii=False))
    print(f"sfx -> {AUD / 'sfx.wav'}  ({len(C)} cues)")


# ------------------------------------------------------------------ mixes
MIX = {"duck_db": 9.0, "music_db": -4.0, "sfx_db": -1.0, "voice_db": 0.0, "lufs": -14.0, "tp": -1.0}


def voice_env():
    g = np.zeros(N)
    for line in _words():
        for x in line["words"]:
            a, b = int((x["start"] - 0.06) * SR), int((x["end"] + 0.05) * SR)
            g[max(0, a):min(N, b)] = 1.0
    k = int(0.3 * SR)
    edges = np.flatnonzero(np.diff(np.r_[0, g, 0]) != 0)
    for s0, e0 in zip(edges[1::2][:-1], edges[2::2]):
        if e0 - s0 < k:
            g[s0:e0] = 1.0
    out = np.zeros(N)
    a_c, r_c = np.exp(-1 / (0.06 * SR)), np.exp(-1 / (0.38 * SR))
    y, blk = 0.0, 64
    for i in range(0, N, blk):
        tgt = g[i:i + blk].max()
        y = tgt + (y - tgt) * (a_c if tgt > y else r_c) ** blk
        out[i:i + blk] = y
    return out


def loudnorm_json(path):
    p = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", f"loudnorm=I={MIX['lufs']}:TP={MIX['tp'] - 0.5}:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True)
    return json.loads(re.findall(r"\{[^{}]*\"input_i\"[^{}]*\}", p.stderr, re.S)[-1])


def master(pre: Path, out: Path) -> dict:
    lim = f"alimiter=limit={10 ** ((MIX['tp'] - 0.4) / 20):.4f}:attack=1:release=60:level=false"
    m = loudnorm_json(pre)
    lin = (f"loudnorm=I={MIX['lufs']}:TP={MIX['tp'] - 0.5}:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
           f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(pre), "-af", f"{lin},{lim},aresample=48000", "-t", f"{TOTAL:.3f}", "-c:a", "pcm_s24le", str(out)])
    q = ebur(out)
    for _ in range(3):  # the limiter can pull the integrated level down a little: nudge and re-limit
        if abs(q["integrated_lufs"] - MIX["lufs"]) <= 0.2 and q["true_peak_dbtp"] <= MIX["tp"]:
            break
        tmp = out.with_suffix(".tmp.wav")
        run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(out), "-af", f"volume={MIX['lufs'] - q['integrated_lufs']:.2f}dB,{lim}", "-c:a", "pcm_s24le", str(tmp)])
        tmp.replace(out)
        q = ebur(out)
    q.update({"file": str(out.relative_to(ROOT)), "duration_s": round(sf.info(out).duration, 4), "sample_rate": sf.info(out).samplerate, "channels": sf.info(out).channels,
              "pass_loudness": abs(q["integrated_lufs"] - MIX["lufs"]) <= 0.5, "pass_true_peak": q["true_peak_dbtp"] <= MIX["tp"]})
    return q


def stage_mix():
    def load(p):
        x, sr = sf.read(p, always_2d=True)
        assert sr == SR, p
        if x.shape[1] == 1:
            x = np.repeat(x, 2, 1)
        return np.pad(x, ((0, max(0, N - len(x))), (0, 0)))[:N]

    voice, music, sfxb = load(AUD / "voiceover.wav"), load(AUD / "score.wav"), load(AUD / "sfx.wav")
    env = voice_env()
    db = lambda v: 10 ** (v / 20)
    music_d = music * db(MIX["music_db"]) * db(-MIX["duck_db"] * env)[:, None]
    sfx_d = sfxb * db(MIX["sfx_db"]) * db(-3 * env)[:, None]
    tail = np.ones(N)
    t0 = int((TOTAL - 0.6) * SR)
    tail[t0:] = np.linspace(1, 0, N - t0) ** 2  # the ring-out reaches silence exactly at 44.000 s
    full = (voice * db(MIX["voice_db"]) + music_d + sfx_d) * tail[:, None]
    mus = (music * db(MIX["music_db"]) + sfxb * db(MIX["sfx_db"])) * tail[:, None]
    tmpd = ROOT / ".cache"
    tmpd.mkdir(exist_ok=True)
    qc = {"settings": MIX}
    for name, x in (("mix_final", full), ("mix_music_only", mus)):
        pre = tmpd / f"{name}_pre.wav"
        sf.write(pre, (x / max(1.0, np.abs(x).max() / 0.98)).astype(np.float32), SR, subtype="FLOAT")
        qc[name] = master(pre, AUD / f"{name}.wav")
    (REP / "audio_qc.json").write_text(json.dumps(qc, indent=2))
    pub = ROOT / "public/audio"
    pub.mkdir(parents=True, exist_ok=True)
    import shutil
    shutil.copy(AUD / "mix_final.wav", pub / "mix_final.wav")
    print(json.dumps(qc, indent=1))


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    stages = {"vo": stage_vo, "music": stage_music, "sfx": stage_sfx, "mix": stage_mix}
    for k in (stages if what == "all" else [what]):
        stages[k]()
