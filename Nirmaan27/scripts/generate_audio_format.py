#!/usr/bin/env python3
"""
Original score for the reference-format cut (config/nirmaan27.json -> format), synthesised like the main reel's score
(oscillators and noise only; nothing from the reference, which arrived without sound; no narration).
Cue sheet, seconds (frames / 30):
  0.0 low pulse + dark pad | 1.20-2.87 one bell note + key click per lit key (NIRMAAN, 2027)
  3.3 riser -> 3.5 product shot: soft impact + shimmer | 4.85 whoosh -> 5.0 glasses macro
  5.0 / 5.67 / 6.33 word hits | 6.6 riser -> 7.0 beat drop, 1.333 s bars locked to the carousel, panel whooshes R -> L
  14.6 riser -> 15.0 cut to the laptop: impact, keys | 16.07 title hit | 18.0 tagline swell | 19.07 lockup chimes
  21.5 ring-out (22 s cut) | extended: 22.0 resolution, 22.8 QR bell
Masters: assets/audio/nirmaan27_format_22s.wav and nirmaan27_format_extended_27s.wav, -14 LUFS, true peak <= -1 dBTP.
"""
from __future__ import annotations

import json, sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent / "audio"))
import sfx  # noqa: E402
from sfx import SR, butter, pan, stereo  # noqa: E402
from generate_audio import CFG, FPS, NOTE, OUT, Score, master  # noqa: E402

FMT = CFG["format"]
SH = {k: (v[0] / FPS, v[1] / FPS) for k, v in FMT["shots"].items()}
FPP = FMT["framesPerPanel"]
O0 = FMT["shots"]["orbit"][0]
L0 = FMT["shots"]["laptop"][0]
KEY_T = [(36 + 5 * k) / FPS for k in range(len(FMT["keysRows"][0]))] + [(74 + 4 * k) / FPS for k in range(len(FMT["keysRows"][1]))]
BAR = FPP / FPS  # one bar per panel
BEAT0 = SH["orbit"][0]
GLIDE_T = [(O0 + 4 + FPP * (k + 0.5)) / FPS for k in range(6)]  # each panel starts to glide
TITLE, TAG, LOCK = (L0 + 32) / FPS, (L0 + 90) / FPS, (L0 + 122) / FPS


def hz(*names):
    return [NOTE[n] for n in names]


class FormatScore(Score):
    def build(self):
        t, L = self.t, self.layers
        end = self.total
        # low pulse under the keyboard and the glasses
        p = self.buf()
        for k, tt in enumerate(np.arange(0.0, SH["orbit"][0] - 0.3, 0.75)):
            self.at(p, self.sub(46, 0.32) * np.exp(-np.arange(int(0.32 * SR)) / SR / 0.12), tt, -2 - (2 if 3.4 < tt < 5 else 0))
            self.at(p, self.sub(46, 0.22) * np.exp(-np.arange(int(0.22 * SR)) / SR / 0.08), tt + 0.22, -8)
        L["pulse"] = p
        # pad: D minor colour; opens through the orbit, warms for the brand, resolves to D major at the lockup
        chords = [(0.0, 3.5, hz("D3", "A3", "E4", "F4")), (3.5, 5.0, hz("Bb2", "F3", "D4", "A4")), (5.0, 7.0, hz("D3", "A3", "C4", "F4"))]
        roots_names = [("D3", "A3", "C4", "F4"), ("Bb2", "F3", "D4", "A4"), ("F3", "C4", "E4", "A4"), ("C3", "G3", "D4", "E4"), ("D3", "A3", "C4", "F4"), ("Bb2", "F3", "D4", "A4")]
        for b, nm in enumerate(roots_names):
            chords.append((BEAT0 + b * BAR, BEAT0 + (b + 1) * BAR, hz(*nm)))
        chords += [(15.0, TITLE, hz("A2", "E3", "C#4", "G4")), (TITLE, TAG, hz("Bb2", "F3", "D4", "F4", "C5")), (TAG, LOCK, hz("G2", "D3", "Bb3", "F4", "A4")),
                   (LOCK, end, hz("D3", "A3", "D4", "F#4", "A4"))]
        cutoff = 380 + 2200 * np.clip((t - 1.0) / 13.0, 0, 1) ** 1.2 + 600 * np.clip((t - 15.0) / 4, 0, 1)
        L["pad"] = stereo(self.pad(chords, cutoff), 0.8) * (0.3 + 0.7 * np.clip((t - 0.3) / 5.0, 0, 1))[:, None]
        # keyboard: one bell per lit key, rising through D minor pentatonic, plus the key's own click
        keys = self.buf()
        notes = hz("D5", "F5", "G5", "A5", "C6", "D6", "F6", "A5", "C6", "D6", "A6")
        for k, tt in enumerate(KEY_T):
            self.at(keys, pan(self.bell(notes[k % len(notes)], 1.6, 0.7), (k % 7 - 3) * 0.1), tt, -4 if k < 7 else -7)
            self.at(keys, pan(sfx.click(0.05, seed=200 + k, tone_hz=2400).mean(1), (k % 7 - 3) * 0.1), tt - 0.02, -6)
        L["keys"] = sfx.add_verb(keys, 0.3, 2.0)[: self.N]
        # transitions: riser into the product, whoosh into the macro, word hits, riser into the drop
        fx = self.buf()
        self.at(fx, sfx.riser(0.55, 500, 6000, seed=7), SH["product"][0] - 0.55, -6)
        self.at(fx, sfx.impact(1.8, (80, 40), seed=11, bright=0.8, verb=0.3), SH["product"][0], -3)
        self.at(fx, sfx.shimmer(1.4, NOTE["D6"], seed=5), SH["product"][0] + 0.05, -6)
        self.at(fx, sfx.whoosh(0.7, 300, 2800, 600, peak=0.6, direction=1, seed=3), SH["macro"][0] - 0.45, -3)
        for k in range(3):
            tw = SH["macro"][0] + k * (SH["macro"][1] - SH["macro"][0]) / 3
            self.at(fx, self.kick(0.45), tw, -6 + k)
            self.at(fx, sfx.tick(5200 - 600 * k, 0.04, seed=30 + k), tw, -8)
            self.at(fx, pan(self.bell(hz("A4", "C5", "D5")[k], 1.2, 0.5), 0.0), tw, -10)
        self.at(fx, sfx.riser(0.5, 400, 5000, seed=8), SH["orbit"][0] - 0.5, -6)
        self.at(fx, sfx.riser(0.45, 400, 5000, seed=9), 15.0 - 0.45, -7)
        self.at(fx, sfx.impact(2.0, (66, 32), seed=12, bright=0.7, verb=0.25), 15.0, -3)
        L["fx"] = fx
        # 7.0 beat: half-time, one bar per panel, stops at the cut to the laptop
        beat, bass = self.buf(), self.buf()
        roots = hz("D2", "Bb1", "F2", "C2", "D2", "Bb1")
        q = BAR / 4
        for b in range(6):
            t0 = BEAT0 + b * BAR
            self.at(beat, self.kick(), t0, 0)
            self.at(beat, self.kick(), t0 + 1.5 * q, -4 if b % 2 else -60)
            self.at(beat, self.clap(), t0 + 2 * q, -5)
            for h in range(8):
                self.at(beat, pan(self.hat(), 0.3), t0 + h * q / 2, -16 + (3 if h % 2 else 0))
            self.at(beat, pan(self.hat(open_=True), -0.3), t0 + 3.5 * q, -15)
            self.at(bass, self.sub(roots[b], BAR - 0.02), t0, -2)
            self.at(bass, self.sub(roots[b] * 2, 0.18), t0 + 3 * q, -10)
        L["beat"] = beat * self.win(BEAT0 - 0.01, 15.0, 0.01, 0.06)[:, None]
        L["bass"] = bass * self.win(BEAT0 - 0.01, 15.0, 0.01, 0.06)[:, None]
        # arpeggio over the orbit
        arp = self.buf()
        arpn = [hz("D4", "F4", "A4", "C5"), hz("D4", "F4", "Bb4", "A4"), hz("C4", "F4", "A4", "E5"), hz("C4", "E4", "G4", "D5"), hz("D4", "F4", "A4", "C5"), hz("D4", "F4", "Bb4", "A4")]
        for b in range(6):
            for s in range(16):
                f = arpn[b][s % 4] * (2 if s >= 8 and s % 3 == 0 else 1)
                n = int(0.22 * SR); x = np.arange(n) / SR
                pl = signal.sawtooth(2 * np.pi * f * x) * np.exp(-x / 0.055)
                self.at(arp, pan(butter(pl, "lowpass", 3200), 0.5 * np.sin(s * 0.9)), BEAT0 + b * BAR + s * q / 4, -14 + (2 if s % 4 == 0 else 0))
        L["arp"] = sfx.add_verb(arp, 0.25, 1.4)[: self.N] * self.win(BEAT0, 15.0, 0.01, 0.15)[:, None]
        # panel whooshes: each glide passes right -> left in front of the camera
        wh = self.buf()
        for k, tt in enumerate(GLIDE_T):
            if tt > 14.9:
                continue
            n = int(0.7 * SR)
            mono = sfx.whoosh(0.7, 280, 2400, 700, peak=0.55, direction=1, seed=40 + k).mean(1)
            self.at(wh, pan(mono, np.linspace(0.8, -0.8, n)), tt - 0.05, -4)
        L["panel_whoosh"] = wh
        # laptop: a few keystrokes on the dashboard, then the brand moments
        L["typing"] = self.typing(15.1, TITLE - 0.15)
        br = self.buf()
        self.at(br, sfx.impact(1.8, (60, 30), seed=61, bright=0.5, verb=0.2), TITLE, -4)
        self.at(br, sfx.chime((NOTE["D6"], NOTE["A6"]), 0.09, 1.4, seed=74), TITLE + 0.02, -6)
        self.at(br, sfx.swell(2.0, NOTE["D2"], seed=71), TAG - 0.2, -5)
        self.at(br, sfx.shimmer(1.6, NOTE["A6"], seed=72), TAG, -8)
        self.at(br, sfx.chime((NOTE["A5"], NOTE["D6"], NOTE["F#6"]), 0.08, 2.0, seed=75), LOCK, -4)
        self.at(br, pan(self.bell(NOTE["D5"], 2.8, 0.6), 0.0), LOCK + 0.5, -9)
        if self.ext:
            self.at(br, sfx.chime((NOTE["D6"], NOTE["F#6"], NOTE["A6"]), 0.08, 2.0, seed=76), 22.0, -6)
            self.at(br, pan(self.bell(NOTE["A5"], 3.0, 0.5), 0.0), 22.0 + 24 / FPS, -9)  # the QR arriving
            self.at(br, sfx.swell(4.0, NOTE["D2"], seed=77), 22.0, -9)
        L["brand"] = sfx.add_verb(br, 0.3, 2.6)[: self.N]

    def mix(self):
        gains = {"pulse": -15, "pad": -16, "keys": -11, "fx": -7, "beat": -9, "bass": -11, "arp": -17, "panel_whoosh": -11, "typing": -22, "brand": -7}
        t = self.t
        out = self.buf()
        for k, x in self.layers.items():
            x = x[: self.N]
            out += x / (np.abs(x).max() + 1e-9) * 10 ** (gains[k] / 20)
        # the 22 s cut fades with the picture (21.5 -> 22.0); the extended cut rings out over its last 1.6 s
        if self.ext:
            out *= np.clip((self.total - t) / 1.6, 0, 1)[:, None] ** 1.5
        else:
            out *= np.clip((self.total - t) / 0.7, 0, 1)[:, None] ** 1.5
        return out


def main():
    report = {}
    for name, total, ext in (("nirmaan27_format_22s", CFG["video"]["durationInFrames"] / FPS, False), ("nirmaan27_format_extended_27s", CFG["video"]["extendedDurationInFrames"] / FPS, True)):
        s = FormatScore(total, ext)
        s.build()
        mix = s.mix()
        pre = OUT / f"{name}.pre.wav"
        sf.write(pre, (mix / max(1.0, np.abs(mix).max() / 0.98)).astype(np.float32), SR, subtype="FLOAT")
        q = master(pre, OUT / f"{name}.wav", total)
        pre.unlink()
        y, _ = sf.read(OUT / f"{name}.wav", always_2d=True)
        rms = lambda a, b: round(float(20 * np.log10(np.sqrt(np.mean(y[int(a * SR): int(b * SR)] ** 2)) + 1e-12)), 1)
        q["windows_dbfs_rms"] = {"0-3.5 keyboard": rms(0, 3.5), "3.5-5 product": rms(3.5, 5), "5-7 macro": rms(5, 7), "7-15 orbit": rms(7, 15), "15-19 laptop": rms(15, 19), "19-21.5 lockup": rms(19, 21.5)}
        report[name] = q
    (OUT / "audio_qc_format.json").write_text(json.dumps(report, indent=1))
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
