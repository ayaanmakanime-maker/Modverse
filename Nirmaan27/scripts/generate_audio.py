#!/usr/bin/env python3
"""
Original score and sound design for the NIRMAAN '27 cinematic reel, synthesised from oscillators and noise
(no samples, nothing taken from the reference reel, no narration). Builds two masters:
  assets/audio/nirmaan27_reel_22s.wav      22 s reel
  assets/audio/nirmaan27_extended_27s.wav  27 s registration cut (same score, extended end-card coda)
Cue sheet (config/nirmaan27.json -> audio.cues), seconds:
  0.0 pulse | 0.4 keys + room | 2.5 whoosh (match cut) | 4.3 shimmer (particles) | 5.0 impact (panels unfold)
  6.5 beat (half-time, 1.5 s bars locked to the orbit) | 6.5-15.5 six panel whooshes panned with the orbit
  15.5 reverse riser | 17.2 bass impact | 17.4 near-silence | 17.5 celestial reveal | 20.0 chime | 22.0 resolution
Mastered with a static gain + true-peak limiter to -14 LUFS integrated, true peak <= -1 dBTP.
"""
from __future__ import annotations

import json, re, subprocess, sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal

sys.path.insert(0, str(Path(__file__).parent / "audio"))
import sfx  # noqa: E402
from sfx import SR, butter, pan, pink, stereo  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
CFG = json.loads((ROOT / "config/nirmaan27.json").read_text())
CUE = CFG["audio"]["cues"]
FPS = CFG["video"]["fps"]
OUT = ROOT / "assets/audio"
OUT.mkdir(parents=True, exist_ok=True)
NOTE = {n: 440.0 * 2 ** ((i - 57) / 12) for i, n in enumerate(f"{p}{o}" for o in range(0, 8) for p in ("C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"))}
hz = lambda *ns: [NOTE[n] for n in ns]

# orbit timing (frames, from config) -> panel transition times: the stair moves during s in [0.56, 1] of each 45-frame step
O0, O1 = CFG["shots"][3]["from"], CFG["shots"][3]["to"]
SEG = (O1 - O0) / CFG["orbit"]["panels"]
WHOOSH_T = [(O0 + SEG * (k + 0.56)) / FPS for k in range(6)]  # whoosh starts as the panel starts to move
BAR = 1.5  # one bar per panel (160 bpm, half-time feel)


class Score:
    def __init__(self, total: float, extended: bool):
        self.total, self.ext = total, extended
        self.N = int(round(total * SR))
        self.t = np.arange(self.N) / SR
        self.rng = np.random.default_rng(2027)
        self.layers: dict[str, np.ndarray] = {}

    def buf(self):
        return np.zeros((self.N, 2))

    def at(self, buf, x, start, gain_db=0.0):
        if x.ndim == 1:
            x = np.stack([x, x], 1) * 0.7071
        s = int(round(start * SR))
        if s >= self.N:
            return
        x = x[: self.N - s]
        buf[s: s + len(x)] += x * 10 ** (gain_db / 20)

    def win(self, a, b, fi=0.05, fo=0.05):
        t = self.t
        up = np.clip((t - a) / max(fi, 1e-4), 0, 1)
        dn = np.clip((b - t) / max(fo, 1e-4), 0, 1)
        return (0.5 - 0.5 * np.cos(np.pi * up)) * (0.5 - 0.5 * np.cos(np.pi * dn))

    # ---------------------------------------------------------------- instruments
    def pad(self, chords, cutoff, detune=0.006, voices=3):
        """Warm analogue-style pad: detuned saws per note through a moving low-pass."""
        y = np.zeros(self.N)
        for a, b, notes in chords:
            w = self.win(a, b, 0.6, 0.8)
            seg = np.zeros(self.N)
            for i, f in enumerate(notes):
                for v in range(voices):
                    d = (v - (voices - 1) / 2) * detune
                    seg += signal.sawtooth(2 * np.pi * f * (1 + d) * self.t + 1.3 * i + 7 * v)
            y += seg * w
        y = sfx.lowpass_sweep(y, cutoff, 0.5)
        return butter(y, "highpass", 60)

    def bell(self, f, dur=2.2, bright=1.0):
        n = int(dur * SR); tt = np.arange(n) / SR
        y = np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.8) + 0.35 * bright * np.sin(2 * np.pi * f * 2 * tt) * np.exp(-tt / 0.3)
        y += 0.15 * bright * np.sin(2 * np.pi * f * 4.07 * tt) * np.exp(-tt / 0.07)
        return y * np.minimum(1, tt / 0.002)

    def kick(self, dur=0.5):
        n = int(dur * SR); tt = np.arange(n) / SR
        body = np.sin(2 * np.pi * np.cumsum(42 + 110 * np.exp(-tt / 0.035)) / SR) * np.exp(-tt / 0.22)
        click = butter(self.rng.standard_normal(n), "bandpass", [1800, 7000]) * np.exp(-tt / 0.003) * 0.35
        return np.tanh((body + click) * 1.6)

    def clap(self, dur=0.4):
        n = int(dur * SR); tt = np.arange(n) / SR
        bursts = sum(np.exp(-np.maximum(tt - k * 0.011, 0) / 0.006) * (tt >= k * 0.011) for k in range(3))
        tail = np.exp(-tt / 0.12)
        y = butter(self.rng.standard_normal(n), "bandpass", [900, 5200]) * (0.7 * bursts + 0.4 * tail)
        return y

    def hat(self, dur=0.08, open_=False):
        n = int((0.35 if open_ else dur) * SR); tt = np.arange(n) / SR
        return butter(self.rng.standard_normal(n), "highpass", 7000) * np.exp(-tt / (0.12 if open_ else 0.018))

    def sub(self, f, dur):
        n = int(dur * SR); tt = np.arange(n) / SR
        e = np.minimum(1, tt / 0.01) * np.minimum(1, (dur - tt) / 0.08).clip(0, 1)
        return (np.sin(2 * np.pi * f * tt) + 0.25 * np.tanh(3 * np.sin(2 * np.pi * f * tt))) * e

    def typing(self, a, b):
        """Soft laptop keystrokes (room-distance): low thock + small click, humanised timing."""
        y = self.buf()
        tt = a
        while tt < b:
            n = int(0.06 * SR); x = np.arange(n) / SR
            k = butter(self.rng.standard_normal(n), "bandpass", [1200, 4500]) * np.exp(-x / 0.004) * 0.6
            k += np.sin(2 * np.pi * (180 + 60 * self.rng.random()) * x) * np.exp(-x / 0.012) * 0.5
            self.at(y, pan(k, self.rng.uniform(-0.25, 0.25)), tt, self.rng.uniform(-6, 0))
            tt += self.rng.choice([0.07, 0.09, 0.11, 0.13, 0.18, 0.32], p=[0.2, 0.25, 0.2, 0.15, 0.12, 0.08])
        return y

    # ---------------------------------------------------------------- layers
    def build(self):
        t, L = self.t, self.layers
        end = self.total
        # 0.0 pulse: a slow heartbeat sub under the macro, fading as the room opens
        p = self.buf()
        for k, tt in enumerate(np.arange(CUE["pulse"], 5.0, 0.75)):
            g = -2 - 2.5 * k * (k > 4)
            self.at(p, self.sub(46, 0.32) * np.exp(-np.arange(int(0.32 * SR)) / SR / 0.12), tt, g)
            self.at(p, self.sub(46, 0.22) * np.exp(-np.arange(int(0.22 * SR)) / SR / 0.08), tt + 0.22, g - 6)
        L["pulse"] = p
        # 0.4 room tone + keys (until the panels lift the student's eyes)
        room = butter(pink(self.N, self.rng), "bandpass", [80, 900]) * self.win(CUE["keys"], CUE["silence"], 0.8, 0.05)
        L["room"] = stereo(room, 0.5)
        L["keys"] = self.typing(CUE["keys"], CUE["reveal"] - 0.2)
        # pad: mysterious D minor colour, opening as the story builds; hopeful turn after the reveal
        chords = [(0.0, 5.0, hz("D3", "A3", "E4", "F4")), (5.0, 6.5, hz("Bb2", "F3", "D4", "A4")),
                  (6.5, 8.0, hz("D3", "A3", "C4", "F4")), (8.0, 9.5, hz("Bb2", "F3", "D4", "A4")),
                  (9.5, 11.0, hz("F3", "C4", "E4", "A4")), (11.0, 12.5, hz("C3", "G3", "D4", "E4")),
                  (12.5, 14.0, hz("D3", "A3", "C4", "F4")), (14.0, 15.5, hz("Bb2", "F3", "D4", "A4")),
                  (15.5, CUE["silence"], hz("A2", "E3", "C#4", "G4"))]
        cutoff = 350 + 2400 * np.clip((t - 1.0) / 14.0, 0, 1) ** 1.3 + 1500 * np.clip((t - 15.5) / 1.7, 0, 1)
        L["pad"] = stereo(self.pad(chords, cutoff), 0.8) * (self.win(0.0, CUE["silence"], 1.2, 0.03) * (0.25 + 0.75 * np.clip((t - 0.5) / 6.0, 0, 1)))[:, None]
        # bell motif under the macro: the four notes of the hook (D F A E), mirrored like the lens
        m = self.buf()
        for k, (nt, tt) in enumerate(zip(hz("D5", "F5", "A5", "E5", "D5", "F5", "C6", "A5"), [0.45, 0.95, 1.45, 2.05, 2.95, 3.45, 3.95, 4.5])):
            self.at(m, pan(self.bell(nt), [-0.35, 0.35][k % 2]), tt, -3 if k < 4 else -6)
        L["motif"] = sfx.add_verb(m, 0.35, 2.2)[: self.N]
        # 2.5 match-cut whoosh, 4.3 shimmer + rising pops (particles), riser into 5.0
        fx = self.buf()
        self.at(fx, sfx.whoosh(0.9, 300, 2800, 600, peak=0.62, direction=1, seed=3), CUE["whoosh"] - 0.55, -2)
        self.at(fx, sfx.shimmer(1.6, NOTE["D6"], seed=5), CUE["shimmer"], -5)
        self.at(fx, sfx.rise_pops(9, 0.55, 600, 1400, seed=6), CUE["shimmer"] + 0.05, -10)
        self.at(fx, sfx.riser(0.7, 400, 5000, seed=7), CUE["reveal"] - 0.7, -7)
        L["fx"] = fx
        # 5.0 reveal impact + six staggered unfolding swishes
        imp = self.buf()
        self.at(imp, sfx.impact(2.4, (70, 34), seed=11, bright=0.9, verb=0.3), CUE["reveal"], 0)
        for i in range(6):
            self.at(imp, sfx.swish(0.3, 1500 + 200 * i, 6000, seed=20 + i, direction=1 if i % 2 else -1), CUE["reveal"] + 0.02 + i * 4 / FPS, -9)
        L["reveal"] = imp
        # 6.5 beat: half-time, one bar per panel; ends into the reverse riser
        beat, bass = self.buf(), self.buf()
        roots = hz("D2", "Bb1", "F2", "C2", "D2", "Bb1")
        for b in range(6):
            t0 = CUE["beat"] + b * BAR
            self.at(beat, self.kick(), t0, 0)
            self.at(beat, self.kick(), t0 + 0.5625, -4 if b % 2 else -60)
            self.at(beat, self.clap(), t0 + 0.75, -5)
            for h in range(8):
                self.at(beat, pan(self.hat(), 0.3), t0 + h * 0.1875, -16 + (3 if h % 2 else 0))
            self.at(beat, pan(self.hat(open_=True), -0.3), t0 + 1.3125, -15)
            self.at(bass, self.sub(roots[b], BAR - 0.02), t0, -2)
            self.at(bass, self.sub(roots[b] * 2, 0.18), t0 + 1.125, -10)
        L["beat"] = beat * self.win(CUE["beat"] - 0.01, CUE["riser"] + 0.05, 0.01, 0.1)[:, None]
        L["bass"] = bass
        # arpeggiated plucks over the orbit (16ths), following the chords
        arp = self.buf()
        arpn = [hz("D4", "F4", "A4", "C5"), hz("D4", "F4", "Bb4", "A4"), hz("C4", "F4", "A4", "E5"), hz("C4", "E4", "G4", "D5"), hz("D4", "F4", "A4", "C5"), hz("D4", "F4", "Bb4", "A4")]
        for b in range(6):
            for s in range(16):
                f = arpn[b][s % 4] * (2 if s >= 8 and s % 3 == 0 else 1)
                n = int(0.25 * SR); x = np.arange(n) / SR
                pl = signal.sawtooth(2 * np.pi * f * x) * np.exp(-x / 0.06)
                self.at(arp, pan(butter(pl, "lowpass", 3200), 0.5 * np.sin(s * 0.9)), CUE["beat"] + b * BAR + s * 0.09375, -14 + (2 if s % 4 == 0 else 0))
        L["arp"] = sfx.add_verb(arp, 0.25, 1.4)[: self.N] * self.win(CUE["beat"], CUE["riser"], 0.01, 0.2)[:, None]
        # panel whooshes panned with the orbit: each panel passes left -> right in front of the camera
        wh = self.buf()
        for k, tt in enumerate(WHOOSH_T):
            n = int(0.75 * SR)
            mono = sfx.whoosh(0.75, 280, 2400, 700, peak=0.55, direction=1, seed=40 + k).mean(1)
            self.at(wh, pan(mono, np.linspace(-0.85, 0.85, n)), tt - 0.1, -4)
        L["panel_whoosh"] = wh
        # 15.5 reverse riser (reversed cymbal swell) into the 17.2 bass impact
        rv = self.buf()
        n = int((CUE["impact"] - CUE["riser"]) * SR); x = np.arange(n) / SR
        cym = butter(self.rng.standard_normal(n), "highpass", 4000) * np.exp(-x[::-1] / 0.45)
        tone = np.sin(2 * np.pi * np.cumsum(110 * 2 ** (3 * x / x[-1])) / SR) * (x / x[-1]) ** 3
        self.at(rv, stereo(cym * 0.8 + tone * 0.35, 0.7), CUE["riser"], -2)
        self.at(rv, sfx.suck(0.9, seed=51), CUE["impact"] - 0.9, -8)
        L["reverse"] = rv
        hit = self.buf()
        self.at(hit, sfx.impact(1.6, (60, 28), seed=61, bright=0.6, verb=0.15), CUE["impact"], 0)
        L["bass_impact"] = hit
        # 17.4 near-silence: everything before it is gated (25 ms) to a faint room tail
        # 17.5 celestial: choir-like formant pad + airy shimmer, a deep bloom, the diamond-ring ting
        cel = self.buf()
        cchords = [(CUE["celestial"], 20.0, hz("D3", "A3", "D4", "F4", "A4")), (20.0, end if self.ext else 22.0, hz("Bb2", "F3", "D4", "F4", "C5"))]
        if self.ext:
            cchords[-1] = (20.0, 22.0, hz("Bb2", "F3", "D4", "F4", "C5"))
            cchords.append((22.0, end, hz("D3", "A3", "D4", "F#4", "A4")))  # the resolution: D major
        else:
            cchords[-1] = (20.0, 21.2, hz("Bb2", "F3", "D4", "F4", "C5"))
            cchords.append((21.2, end, hz("D3", "A3", "D4", "F#4", "A4")))
        vox = self.pad(cchords, np.full(self.N, 2600.0), detune=0.004, voices=3)
        vox = sum(g * butter(vox, "bandpass", [fc * 0.85, fc * 1.15]) for fc, g in ((730, 1.0), (1090, 0.5), (2440, 0.2)))
        cel += stereo(vox, 0.9) * self.win(CUE["celestial"], end + 1, 0.9, 0.1)[:, None]
        self.at(cel, sfx.swell(3.0, NOTE["D2"], seed=71), CUE["celestial"] - 0.1, -3)
        self.at(cel, sfx.shimmer(2.4, NOTE["A6"], seed=72), CUE["celestial"] + 0.2, -8)
        ring = (CFG["shots"][5]["from"] + 12 + 32) / FPS  # eclipse diamond ring
        self.at(cel, pan(self.bell(NOTE["D7"], 2.5, 0.6), 0.3), ring, -6)
        self.at(cel, sfx.shimmer(1.4, NOTE["D6"], seed=73), ring + 0.25, -9)  # light sweep on the wordmark
        self.at(cel, sfx.chime((NOTE["D6"], NOTE["A6"]), 0.09, 1.6, seed=74), CUE["chime"], -4)
        self.at(cel, pan(self.bell(NOTE["F5"], 2.5), -0.2), CUE["chime"] + 0.75, -10)
        if self.ext:
            self.at(cel, sfx.chime((NOTE["A5"], NOTE["D6"], NOTE["F#6"]), 0.08, 2.0, seed=75), 22.0, -5)
            self.at(cel, pan(self.bell(NOTE["D5"], 3.0, 0.5), 0.0), 22.0 + 14 / FPS + 0.2, -9)  # the QR arriving
            self.at(cel, sfx.swell(4.0, NOTE["D2"], seed=76), 22.0, -8)
        else:
            self.at(cel, sfx.swell(1.2, NOTE["D2"], seed=77), 21.0, -6)
        L["celestial"] = sfx.add_verb(cel, 0.3, 2.6)[: self.N]

    def mix(self):
        gains = {"pulse": -15, "room": -28, "keys": -20, "pad": -16, "motif": -16, "fx": -8, "reveal": -5, "beat": -9,
                 "bass": -11, "arp": -17, "panel_whoosh": -11, "reverse": -9, "bass_impact": -3, "celestial": -8}
        pre_silence = {"pulse", "room", "keys", "pad", "motif", "fx", "reveal", "beat", "bass", "arp", "panel_whoosh", "reverse", "bass_impact"}
        t = self.t
        gate = 1 - np.clip((t - CUE["silence"]) / 0.025, 0, 1)
        gate = np.maximum(gate, 10 ** (-42 / 20) * np.exp(-np.maximum(t - CUE["silence"], 0) / 0.4) * (t >= CUE["silence"]))
        out = self.buf()
        for k, x in self.layers.items():
            x = x[: self.N]
            x = x / (np.abs(x).max() + 1e-9) * 10 ** (gains[k] / 20)
            if k in pre_silence:
                x = x * gate[:, None]
            out += x
        tail = 0.9 if not self.ext else 1.6
        out *= np.clip((self.total - t) / tail, 0, 1)[:, None] ** 1.5  # ring out exactly at the last frame
        return out


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr[-1500:])
    return r.stdout + r.stderr


def ebur(path: Path) -> dict:
    out = run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"])
    s = out[out.rfind("Summary:"):]
    g = lambda k: float(re.search(rf"{k}:\s+(-?[\d.]+|-inf)", s).group(1).replace("-inf", "-120"))
    return {"integrated_lufs": g("I"), "lra_lu": g("LRA"), "true_peak_dbtp": g("Peak")}


def master(pre: Path, out: Path, total: float) -> dict:
    target, tpmax = CFG["audio"]["lufs"], CFG["audio"]["truePeakMax"]
    lim = f"alimiter=limit={10 ** ((tpmax - 2.0) / 20):.4f}:attack=1:release=80:level=false"  # headroom for AAC overshoot
    q0 = ebur(pre)  # static gain + true-peak limiter (loudnorm would flatten the drop into the silence)
    run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(pre), "-af", f"volume={target - q0['integrated_lufs']:.2f}dB,{lim},aresample=48000", "-t", f"{total:.3f}", "-c:a", "pcm_s24le", str(out)])
    q = ebur(out)
    for _ in range(5):
        if abs(q["integrated_lufs"] - target) <= 0.2 and q["true_peak_dbtp"] <= tpmax - 1.4:
            break
        tmp = out.with_suffix(".tmp.wav")
        run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(out), "-af", f"volume={target - q['integrated_lufs']:.2f}dB,{lim}", "-c:a", "pcm_s24le", str(tmp)])
        tmp.replace(out)
        q = ebur(out)
    info = sf.info(out)
    q.update({"duration_s": round(info.duration, 4), "sample_rate": info.samplerate, "channels": info.channels})
    return q


def main():
    report = {}
    for name, total, ext in (("nirmaan27_reel_22s", CFG["video"]["durationInFrames"] / FPS, False), ("nirmaan27_extended_27s", CFG["video"]["extendedDurationInFrames"] / FPS, True)):
        s = Score(total, ext)
        s.build()
        mix = s.mix()
        pre = OUT / f"{name}.pre.wav"
        sf.write(pre, (mix / max(1.0, np.abs(mix).max() / 0.98)).astype(np.float32), SR, subtype="FLOAT")
        q = master(pre, OUT / f"{name}.wav", total)
        pre.unlink()
        y, _ = sf.read(OUT / f"{name}.wav", always_2d=True)
        rms = lambda a, b: round(float(20 * np.log10(np.sqrt(np.mean(y[int(a * SR): int(b * SR)] ** 2)) + 1e-12)), 1)
        q["windows_dbfs_rms"] = {"0-2.5 macro": rms(0, 2.5), "5.0-5.4 reveal impact": rms(5.0, 5.4), "6.5-15.5 orbit": rms(6.5, 15.5),
                                 "17.2-17.4 bass impact": rms(17.2, 17.4), "17.42-17.5 near-silence": rms(17.42, 17.5), "17.5-20 celestial": rms(17.5, 20)}
        q["panel_whoosh_s"] = [round(x, 3) for x in WHOOSH_T]
        report[name] = q
    (OUT / "audio_qc.json").write_text(json.dumps(report, indent=1))
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
