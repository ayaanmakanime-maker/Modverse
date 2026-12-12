"""Stage 11 - sound design, mix and master.

* SFX cue sheet anchored to the narration's sync marks (timeline.json) -> reports/sfx_cues.json
* SFX bus, music bus ducked under the voice (sidechain from the voice envelope), voice on top
* Master: two-pass ffmpeg loudnorm to -14 LUFS integrated / -1 dBTP, then verified with ebur128
Outputs: output/SPARC_AUDIO_MASTER.wav (48 kHz / 24-bit stereo), output/SPARC_VOICEOVER.wav,
assets/sound_effects/SPARC_SFX_BUS.wav, assets/music/SPARC_MUSIC_DUCKED.wav, reports/audio_qc.json
"""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts/audio"))
import sfx as S  # noqa: E402
import sfx_sparc as X  # noqa: E402

CFG = yaml.safe_load((ROOT / "configuration/sparc.yaml").read_text())
A = CFG["audio"]
SR = S.SR
TL = json.loads((ROOT / "scenes/sparc/timeline.json").read_text())
FPS = TL["fps"]
TOTAL = TL["durationInFrames"] / TL["fps"]  # exactly the picture length
M = {k: v / FPS for k, v in TL["marks"].items()}
SC = {s["id"]: s["start_s"] for s in TL["scenes"]}
N = int(round(TOTAL * SR))
WORDS = json.loads((ROOT / "voiceover/words.json").read_text())

# ----------------------------------------------------------------- cue sheet
# (time_s, sound, kwargs, gain_db, align) ; align "start" or "end" (risers end on the hit)
CUES: list[tuple] = []


def cue(t, name, gain_db=-6.0, align="start", note="", **kw):
    CUES.append({"t": round(float(t), 3), "sound": name, "kw": kw, "gain_db": gain_db, "align": align, "note": note})


f = 1 / FPS
# S1 hook - circuit macro, headline, match cut to the sensor
cue(0.0, "impact", -8, sub_hz=(60, 32), bright=0.4, verb=0.35, seed=1, note="cold open sub hit")
cue(0.05, "data_stream", -20, dur=1.6, f_lo=600, f_hi=2400, rate=18, seed=2, note="current along the PCB traces")
cue(M["s1_headline"], "swish", -16, seed=3, note="headline rise")
cue(M["s1_sensor"], "riser", -14, align="end", dur=0.8, seed=4, note="into match cut")
cue(M["s1_sensor"], "whoosh", -12, dur=0.6, seed=5, note="match cut PCB -> sensor")
cue(M["s1_sensor"] + 0.1, "zap", -20, dur=0.25, seed=6)
# S2 smart room
cue(M["s2_walk_in"] + 0.15, "steps", -18, n=4, interval=0.48, seed=7, p0=-0.5, p1=-0.1, note="person walks in")
cue(M["s2_detect"], "beep", -14, f=1975, dur=0.07, n_beeps=2, gap=0.05, pan_pos=-0.35, note="motion sensor detects")
cue(M["s2_detect"], "ping", -20, f=1975, pan_pos=-0.35)
cue(M["s2_signal"], "data_stream", -16, dur=(M["s2_lights_on"] - M["s2_signal"]), f_lo=900, f_hi=2800, rate=30, pan0=-0.4, pan1=0.4, seed=8, note="signal sensor->controller->lights")
cue(M["s2_lights_on"] - 0.03, "relay", -10, seed=9, note="lights switch on")
cue(M["s2_lights_on"], "hum", -22, dur=2.0, mode="on", note="lights power up")
cue(M["s2_lights_on"], "shimmer", -22, dur=1.6, root_hz=1174.7, seed=10)
cue(M["s2_thermo"] - 0.1, "click", -16, seed=11, note="thermostat engages")
for k in range(4):
    cue(M["s2_thermo"] + 0.25 + k * (M["s2_comfort"] + 0.2 - M["s2_thermo"] - 0.25) / 4, "beep", -22, f=2637 - 120 * k, dur=0.04, pan_pos=0.35, note="26 -> 22")
cue(M["s2_comfort"] + 0.3, "chime", -18, notes=(1174.7, 1760.0), pan_pos=0.3, seed=12, note="comfort reached")
cue(M["s2_leave"] + 0.1, "steps", -19, n=3, interval=0.4, seed=13, p0=-0.1, p1=-0.5, note="person leaves")
cue(M["s2_lights_off"] - 0.03, "relay", -11, seed=14, note="everything switches off")
cue(M["s2_lights_off"], "hum", -20, dur=0.9, mode="off")
# S3 automation montage
cue(SC["S3"], "whoosh", -11, dur=0.7, seed=15, note="cut to chip")
cue(M["s3_chip"], "zap", -15, dur=0.4, seed=16, note="processor wakes")
cue(M["s3_chip"] + 0.1, "data_stream", -19, dur=0.7, seed=17)
cue(M["s3_flows"], "swish", -13, seed=18, note="cut to workflow graph")
for k in range(5):
    cue(M["s3_flows"] + 0.12 + 0.17 * k, "tick", -20, pitch=2400 + 180 * k, pan_pos=(-0.3, 0, -0.2, 0.2, 0)[k], note="workflow nodes appear")
cue(M["s3_flows"] + 0.4, "data_stream", -20, dur=0.9, seed=19, note="packets along connectors")
cue(M["s3_approvals"], "whoosh", -13, dur=0.5, seed=22, note="cut to approval")
cue(M["s3_approvals"] + 0.17, "beep", -19, f=1760, dur=0.05, note="budget check")
cue(M["s3_approvals"] + 0.33, "beep", -19, f=2093, dur=0.05, note="policy check")
cue(M["s3_approvals"] + 0.5, "clunk", -13, seed=23, note="APPROVED stamp")
cue(M["s3_reports"] + 0.27, "swish", -15, seed=24, direction=-1, note="cut to report")
cue(M["s3_reports"] + 0.35, "data_stream", -19, dur=1.0, f_lo=900, f_hi=3000, rate=34, seed=20, note="report builds")
cue(M["s3_data"], "whoosh", -12, dur=0.9, f0=250, f1=2200, f2=400, seed=21, note="pull back: data in motion")
cue(M["s3_data"] + 0.2, "data_stream", -21, dur=1.4, seed=27)
cue(M["s3_trigger"], "beep", -16, f=1760, dur=0.06, note="TRIGGER.")
cue(M["s3_trigger"], "swish", -15, seed=25)
cue(M["s3_decide"], "data_stream", -17, dur=0.35, rate=50, seed=26, note="DECIDE.")
cue(M["s3_decide"], "swish", -15, seed=27, direction=-1)
cue(M["s3_execute"], "impact", -7, sub_hz=(80, 38), seed=28, note="EXECUTE. flash")
cue(M["s3_execute"], "clunk", -14, seed=29)
# S4 circuit brain -> microprocessor -> infinity -> logo
cue(M["s4_brain"], "suck", -14, align="end", dur=0.6, seed=30, note="into the brain")
cue(M["s4_brain"], "ticks", -18, n=22, dur=1.2, seed=31, note="neurons fire")
cue(M["s4_chip"], "zap", -16, dur=0.3, seed=32, note="chip appears")
cue(M["s4_chip"], "pop", -16, pitch=880)
cue(M["s4_trail"], "whoosh", -12, dur=1.4, f0=300, f1=3200, f2=900, peak=0.5, width=0.9, seed=33, note="infinity trail draws")
cue(M["s4_trail"] + 0.2, "data_stream", -20, dur=1.1, f_lo=800, f_hi=3200, rate=26, seed=34)
cue(M["s4_logo"], "riser", -11, align="end", dur=1.1, seed=35, note="into logo reveal")
cue(M["s4_logo"], "impact", -6, sub_hz=(70, 34), seed=36, verb=0.38, note="LOGO REVEAL")
cue(M["s4_logo"], "shimmer", -14, dur=2.4, seed=37)
cue(M["s4_name"], "swish", -18, seed=38, note="name line")
cue(M["s4_nmims"], "toggle", -16, seed=39, note="NMIMS | MPSTME")
# S5 what we do - lab bench
cue(M["s5_explore"], "whoosh", -12, dur=0.7, seed=40, note="EXPLORE. / cut to lab")
cue(M["s5_explore"] + 0.3, "typing", -21, dur=1.8, seed=41, pan_pos=-0.2, note="laptop code")
cue(M["s5_ideas"], "swish", -16, seed=42)
cue(M["s5_experiment"], "pop", -13, pitch=740, note="EXPERIMENT.")
cue(M["s5_experiment"], "swish", -15, seed=43, direction=-1)
cue(M["s5_experiment"] + 0.6, "data_stream", -21, dur=0.9, seed=58, note="editor runs the workflow")
cue(M["s5_ai"], "beep", -20, f=2093, dur=0.05, n_beeps=3, gap=0.04, note="AI reads the documents")
cue(M["s5_automate"], "pop", -13, pitch=880, note="AUTOMATE.")
cue(M["s5_automate"] + 0.1, "relay", -18, seed=44, note="smart system switches")
cue(M["s5_build"], "pop", -13, pitch=1046, note="BUILD.")
cue(M["s5_build"] + 0.2, "sizzle", -20, dur=1.5, seed=45, note="soldering")
cue(M["s5_workshops"], "whoosh", -14, dur=0.9, seed=46, note="pull-back to workshop")
cue(M["s5_solve"], "chime", -19, notes=(1174.7, 1568.0), seed=47)
# S6 benefits
if "s6_question" in M:
  cue(M["s6_question"], "whoosh", -11, dur=0.8, seed=48, note="WHAT DOES SPARC MEAN FOR YOU?")
  cue(M["s6_question"] + 0.1, "swell", -14, dur=2.6, seed=49)
for i, k in enumerate(k for k in ("s6_b1", "s6_b2", "s6_b3", "s6_b4", "s6_b5", "s6_b6") if k in M):
    cue(M[k], "pop", -14, pitch=587.3 * 2 ** (i * 2 / 12), pan_pos=-0.3, note=f"benefit {i + 1}")
    cue(M[k], "tick", -22, pitch=6000)
cue(M["s6_coder"], "swish", -15, seed=50, note="persona: coder")
cue(M["s6_coder"] + 0.15, "typing", -20, dur=1.4, seed=51)
cue(M["s6_engineer"], "swish", -15, seed=52, direction=-1, note="persona: engineer")
cue(M["s6_engineer"] + 0.15, "servo", -17, dur=0.55, seed=53)
cue(M["s6_curious"], "swish", -15, seed=54, note="persona: curious")
cue(M["s6_curious"] + 0.2, "zap", -21, dur=0.3, seed=55, note="sparks")
cue(M["s6_place"], "shimmer", -15, dur=2.2, root_hz=880.0, seed=56, note="THERE'S A PLACE FOR YOU")
cue(M["s6_place"], "swell", -16, dur=2.2, root_hz=87.31, seed=57)
# S7 climax
if "s7_future" in M:
  cue(M["s7_future"], "whoosh", -12, dur=0.8, seed=58, note="THE FUTURE ISN'T...")
  cue(M["s7_create"], "riser", -12, align="end", dur=1.2, seed=59)
  cue(M["s7_create"], "impact", -8, sub_hz=(74, 36), seed=60, note="WE CREATE. flash")
cue(M["s7_logo"], "suck", -14, align="end", dur=0.7, seed=61)
cue(M["s7_logo"], "impact", -5, sub_hz=(66, 32), seed=62, verb=0.4, note="FINAL LOGO DROP")
cue(M["s7_logo"], "shimmer", -13, dur=2.6, seed=63)
for i, k in enumerate(("s7_innovate", "s7_automate", "s7_elevate")):
    cue(M[k], "pop", -12, pitch=(587.3, 740.0, 880.0)[i], pan_pos=(-0.3, 0, 0.3)[i], note=k)
    cue(M[k], "swish", -19, seed=64 + i)
cue(M["s7_cta"], "impact", -5, sub_hz=(58, 30), seed=67, verb=0.5, note="BE PART OF WHAT'S NEXT. final impact")
cue(M["s7_cta"], "shimmer", -16, dur=3.2, root_hz=698.5, seed=68)

REG = {**S.REGISTRY, **X.REGISTRY}


def render_cues():
    bus = np.zeros((N + SR * 4, 2))
    for c in CUES:
        x = REG[c["sound"]](**c["kw"]).astype(float)
        if x.ndim == 1:
            x = np.stack([x, x], 1)
        t = c["t"] - (len(x) / SR if c["align"] == "end" else 0)
        i = int(round(t * SR))
        if i < 0:
            x, i = x[-i:], 0
        bus[i:i + len(x)] += x * 10 ** (c["gain_db"] / 20)
    return bus[:N]


def voice_env():
    """Smoothed voice-activity envelope (0..1) from word timings: attack 60 ms, release 380 ms."""
    g = np.zeros(N)
    for w in WORDS:
        a, b = int((w["start"] - 0.06) * SR), int((w["end"] + 0.05) * SR)
        g[max(0, a):min(N, b)] = 1.0
    # bridge short gaps between words so the music doesn't pump inside a sentence
    k = int(0.3 * SR)
    on = np.flatnonzero(np.diff(np.r_[0, g, 0]) != 0)
    for s, e in zip(on[1::2][:-1], on[2::2]):
        if e - s < k:
            g[s:e] = 1.0
    out = np.zeros(N)
    a_c, r_c = np.exp(-1 / (0.06 * SR)), np.exp(-1 / (0.38 * SR))
    y = 0.0
    # one-pole attack/release in blocks (fast enough in numpy)
    blk = 64
    for i in range(0, N, blk):
        tgt = g[i:i + blk].max()
        c = a_c if tgt > y else r_c
        y = tgt + (y - tgt) * c ** blk
        out[i:i + blk] = y
    return out


def ffmpeg_json(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    m = re.findall(r"\{[^{}]*\"input_i\"[^{}]*\}", p.stderr, re.S)
    return json.loads(m[-1])


def ebur(path):
    p = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128=peak=true:framelog=quiet", "-f", "null", "-"], capture_output=True, text=True)
    s = p.stderr[p.stderr.rfind("Summary:"):]
    I = float(re.search(r"I:\s+(-?[\d.]+) LUFS", s).group(1))
    LRA = float(re.search(r"LRA:\s+(-?[\d.]+) LU", s).group(1))
    TP = float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", s).group(1))
    return {"integrated_lufs": I, "lra_lu": LRA, "true_peak_dbtp": TP}


def main():
    out = ROOT / "output"
    out.mkdir(exist_ok=True)
    cache = ROOT / "cache/audio"
    cache.mkdir(parents=True, exist_ok=True)

    voice, sr = sf.read(ROOT / "voiceover/SPARC_VOICEOVER.wav", always_2d=True)
    assert sr == SR
    voice = np.pad(voice[:, 0], (0, max(0, N - len(voice))))[:N]
    music, sr = sf.read(ROOT / "assets/music/SPARC_SCORE.wav", always_2d=True)
    music = np.pad(music, ((0, max(0, N - len(music))), (0, 0)))[:N]
    sfxb = render_cues()

    env = voice_env()
    duck = 10 ** (-A["duck_db"] * env / 20)
    music_d = music * 10 ** (A["music_gain_db"] / 20) * duck[:, None]
    sfx_d = sfxb * 10 ** (A.get("sfx_gain_db", 0) / 20) * 10 ** (-3 * env / 20)[:, None]  # SFX dip 3 dB under speech
    # gentle end fade on the music/sfx tail after the final impact so the ring-out decays naturally
    tail = np.ones(N)
    t0 = int((TOTAL - 0.8) * SR)
    tail[t0:] = np.linspace(1, 0, N - t0) ** 2
    mix = (np.stack([voice, voice], 1) * 10 ** (A.get("voice_gain_db", 0) / 20) + music_d + sfx_d) * tail[:, None]

    sf.write(ROOT / "assets/sound_effects/SPARC_SFX_BUS.wav", (sfxb / (np.abs(sfxb).max() + 1e-9) * 0.9).astype(np.float32), SR, subtype="PCM_24")
    sf.write(ROOT / "assets/music/SPARC_MUSIC_DUCKED.wav", music_d.astype(np.float32), SR, subtype="PCM_24")
    pre = cache / "premaster.wav"
    sf.write(pre, (mix / max(1.0, np.abs(mix).max() / 0.98)).astype(np.float32), SR, subtype="FLOAT")

    # two-pass loudnorm (linear) + true-peak limiter
    I, TP = A["target_lufs"], A["true_peak_dbtp"]
    m1 = ffmpeg_json(["ffmpeg", "-hide_banner", "-nostats", "-i", str(pre), "-af", f"loudnorm=I={I}:TP={TP - 0.5}:LRA=11:print_format=json", "-f", "null", "-"])
    lin = f"loudnorm=I={I}:TP={TP - 0.5}:LRA=11:measured_I={m1['input_i']}:measured_TP={m1['input_tp']}:measured_LRA={m1['input_lra']}:measured_thresh={m1['input_thresh']}:offset={m1['target_offset']}:linear=true"
    master = out / "SPARC_AUDIO_MASTER.wav"
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(pre), "-af",
                    f"{lin},alimiter=limit={10 ** ((TP - 0.4) / 20):.4f}:attack=1:release=60:level=false,aresample=48000",
                    "-c:a", "pcm_s24le", str(master)], check=True)
    qc = ebur(master)
    # iterate once on the integrated level if the limiter pulled it down
    if abs(qc["integrated_lufs"] - I) > 0.3:
        gain = I - qc["integrated_lufs"]
        tmp = cache / "master_adj.wav"
        subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(master), "-af",
                        f"volume={gain:.2f}dB,alimiter=limit={10 ** ((TP - 0.4) / 20):.4f}:attack=1:release=60:level=false",
                        "-c:a", "pcm_s24le", str(tmp)], check=True)
        shutil.move(tmp, master)
        qc = ebur(master)
    shutil.copy(ROOT / "voiceover/SPARC_VOICEOVER.wav", out / "SPARC_VOICEOVER.wav")

    qc.update({"target_lufs": I, "target_true_peak": TP, "pass_loudness": abs(qc["integrated_lufs"] - I) <= 0.5,
               "pass_true_peak": qc["true_peak_dbtp"] <= TP, "duration_s": sf.info(master).duration,
               "sample_rate": sf.info(master).samplerate, "channels": sf.info(master).channels,
               "duck_db": A["duck_db"], "music_gain_db": A["music_gain_db"], "n_sfx_cues": len(CUES)})
    (ROOT / "reports").mkdir(exist_ok=True)
    (ROOT / "reports/sfx_cues.json").write_text(json.dumps(CUES, indent=1))
    (ROOT / "reports/audio_qc.json").write_text(json.dumps(qc, indent=1))
    print(json.dumps(qc, indent=1))


if __name__ == "__main__":
    main()
