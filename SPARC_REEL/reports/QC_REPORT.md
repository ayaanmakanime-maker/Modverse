# QC report — SPARC: Engineer the Future

## How this was checked

**Measured with tools:**
- ffprobe, ffmpeg `ebur128`, `blackdetect` and `freezedetect`.
- A per-frame watermark correlation over all 1331 frames.
- OpenFilm `film look --full` and the OpenMontage slideshow-risk score.
- faster-whisper ASR of the narration.

**Inspected visually (rendered frames actually viewed):**
- This cut (44.4 s): 20 half-resolution stills across all seven scenes (frames 20–1300), and the frames of the subtitled final that blackdetect flagged (15.9, 37.5 and 37.9 s).
- Earlier cuts, for scenes this cut kept: 2 s contact sheets of the picture and the subtitled final, full-resolution crops of the subtitle band at the busiest moments, the watermark corner, the cover, full-resolution face crops (S2, S6 personas) and a 10-frame walk-cycle strip (S2 walk-in).

**Not done:** nobody listened to the audio, including the new voice, which was chosen from measurements (see below), not by ear. The music, SFX and mix were judged by measurement only: loudness, voice-to-music ratio, a spectrogram and waveform (`reports/audio/master_overview.png`) and the cue timings. A listening pass by a person is still recommended.

## Technical results (`qc.json`, `audio_qc.json`, `subtitles_qc.json`)

| Check | SPARC_PURPLE_FINAL.mp4 | SPARC_NO_SUBTITLES.mp4 |
|---|---|---|
| Resolution / fps | 1080×1920 / 30/1 ✔ | 1080×1920 / 30/1 ✔ |
| Frames / duration | 1331 / 44.367 s ✔ (target 30–45 s, the user's "up to 45 seconds") | 1331 / 44.367 s ✔ |
| Video | H.264 High, yuv420p, BT.709 tagged ✔ (5.49 Mb/s, 30.5 MB) | H.264 High, yuv420p, BT.709 ✔ (28.8 MB) |
| Audio | AAC-LC 48 kHz stereo 309 kb/s ✔ | same ✔ |
| A/V length match | Δ 0.3 ms ✔ | ✔ |
| Integrated loudness | **−14.0 LUFS** ✔ (target −14 ± 0.5) | −14.0 LUFS ✔ |
| True peak | **−1.5 dBTP** ✔ (≤ −1) | −1.5 dBTP ✔ |
| Loudness range | 2.8 LU | 2.8 LU |
| Watermark on every frame | **1331/1331** ✔ (min correlation 0.979, mean 0.9886; worst frame 137) | 1331/1331 ✔ (min 0.9793) |
| Frozen stretches (> 1.2 s) | none ✔ | — |

**Mix:**
- Voice stem −16.1 LUFS against the ducked music bed at −29.6 LUFS (about 13.5 dB apart); the music is ducked 8 dB under speech with 60 ms attack and 380 ms release.
- The SFX bus dips 3 dB under speech. There are 89 SFX cues, each anchored to a narration sync mark (`sfx_cues.json`).
- Master: two-pass linear `loudnorm` plus a true-peak limiter.

**Narration:**
- Voice: `en-US-BrianMultilingualNeural` at rate 0.95 (S7 tagline 0.90), still under its natural pace (about 138 words per minute while speaking; the previous cut was 0.93 and 131 wpm), with longer pauses between sentences and a softer polish chain (gentle de-ess, −1.5 dB air shelf, 2:1 compression). It replaced the faster, brighter Andrew read at 1.10× after the request for a soothing voice.
- It was picked from a five-voice audition (Andrew, Brian, Christopher, Eric, Steffan) by measured pace, pitch steadiness and brightness: Brian had the narrowest pitch movement (2.7 semitones) at an unhurried 154 wpm, and Microsoft tags it as "approachable, casual, sincere" (`reports/voice_auditions.json`). The audition takes are in `voiceover/auditions/soothing/` to swap by ear via `voice.voice` in the config.
- 48 kHz / 24-bit mono at −16 LUFS (stem).
- 85 words in 8 beats; speech ends at 42.15 s, followed by a 2.2 s logo hold.
- ASR word error rate is 0.00 on all 8 beats; "SPARC" is heard as "Spark" and MPSTME is spelled out.

**Subtitles (SRT):**
- 17 phrase cues; at most 2 lines and at most 29 characters per line; no overlaps.
- Minimum cue length 0.91 s. The fastest cue is 16.5 characters/s, inside the usual 17–20 cps guideline.
- The burn-in skips the four S7 tagline cues (b08), so 13 are burned in, because that narration is already on screen word for word as kinetic type. The SRT still contains every spoken line.

**Flagged and reviewed:**
- **blackdetect** reported 15.63–16.60 s, 17.47–17.73 s, 18.77–18.97 s and 37.37–38.13 s. None is black: frames at 15.9, 37.5 and 37.9 s were viewed and show the S4 brain network drawing on and the S7 infinity trail drawing in, each with its subtitle and the corner watermark. They are dim by design and fall under the 2% bright-pixel threshold.
- **OpenFilm `look --full`** flagged nothing on this cut.
- **Persona label crossover, about 4 frames around 35.3 s.** "ASPIRING ENGINEER" is still fading out as "SIMPLY CURIOUS" fades in. Brief and kept.

**Slideshow risk (OpenMontage):** 0.33, verdict "strong". The only flag is that 82% of shots are procedural 3D, which is accurate.

## Revision passes

| Pass | Found in rendered frames / tools | Change |
|---|---|---|
| Before the full render (style frames) | PCB die blown out; sensor unlit; door off-frame; floor hot spots; weak lights-on contrast; thermostat clipped; car and robot shots unreadable; S5 camera too close; solder bloom; S6 persona camera blocked; DetectBox labels invisible (back faces) | Redesigned die and IHS; local key light; door moved into the back wall; rougher floor; stronger and darker light states; chase cam; hero arm with offset factory; pulled-back S5 camera; reduced bloom; persona camera inside the circle; flip-able labels |
| 1 (full render) | S3: white ceiling strips ran through the "AUTOMATED MANUFACTURING" label. S6: blown magenta floor with a hard horizon line. Audio: music 25 dB under the voice (too buried). OpenFilm: master 16 ms shorter than the picture | Strips dimmed to violet and raised; S6 floor replaced by a radially fading pool, key light 9→5.5, neon fill 2.6→1.6; music −9→−1.5 dB gain, duck 9→8 dB; audio length taken from the picture's frame count |
| 2 | All technical checks pass; subtitles legible at full resolution over the busiest backgrounds; flags reviewed above | No further change |
| 3 (user feedback) | The watermark sat large over the picture; the people were faceless, uniform mannequins that moved stiffly; the voice was fast and bright | **Watermark:** moved to the top-left corner and shrunk from a large plate to a 104 px logo on a small 98×64 px plate (9.6% of the frame width), still on every frame. **Characters:** new body with faces (eyes with iris, pupil and catch-light, blinking at irregular intervals, small gaze shifts, brows, nose, soft smile), hair, seven skin tones, varied clothes; a single smooth torso with rounded shoulders; breathing and idle weight shift; a gait with knee bend, pelvis and torso counter-rotation, natural arm swing; walks ease in and out and turn smoothly instead of starting, stopping and pivoting instantly. Checked on full-resolution face crops and a walk-cycle strip. **Voice:** soothing re-record (above) |
| 4 (user feedback) | The voice still felt slightly fast | Rate 1.0 → 0.93 (S7 lines 0.90 / 0.88) and every sentence pause 0.1 s longer; all scenes, music, SFX and subtitles re-timed to the new words. The film is now 85.1 s |
| 5 (user feedback) | The reel leaned on robotics (factory arms, a self-driving car, a robot arm, a rover); the club should read as workflow automation first | Two narration lines changed at the user's request: "powering entire factories, autonomous vehicles and robots" → "running entire workflows: approvals, reports and data that move on their own", and "From robotics and artificial intelligence" → "From workflow automation and artificial intelligence" (WER 0). S3 rebuilt as 3D workflow shots: a form-to-report workflow building node by node with parallel workflows in depth, a purchase request passing checks and stamped APPROVED, a self-building weekly report, and a pull-back over running workflows; title now TRIGGER. DECIDE. EXECUTE. S5: the laptop types a workflow script, the hologram is a workflow, the robot station is now a visual workflow editor that builds and runs, and the AI camera sorts invoices, requests and reports. SFX re-cued (node ticks, check beeps, stamp, data streams); cover background now the running-workflows shot; caption and hashtags refocused. Film is 86.5 s |
| 6 (user feedback) | "Keep it concise to up to 45 seconds" | Script condensed from 12 beats to 8 (see below). Voice rate 0.93 → 0.95, sentence gaps 0.35–0.8 s, lead-in 1.4 s, tail 2.2 s. The S6 benefits sequence and the S7 "future / create" titles were removed (S6 and S7 now skip them when those narration marks are absent), the S6 persona circle and the S7 logo and CTA were re-timed, the music, 89 SFX cues and subtitles were re-cut to the new words, and the duration check was changed from 60–75 s to 30–45 s with no waiver. Rendered frames re-checked; film is 44.4 s |

**Narration in this cut (pass 6):**
> Imagine a room that lights up as you walk in, and switches off when you leave. Now imagine that intelligence running entire workflows: approvals, reports and data that move on their own. That's automation. At SPARC, we don't just explore the future. We build it. Welcome to SPARC — the Smart Process Automation and Research Club of MPSTME. From workflow automation and AI to smart systems and hands-on workshops. Coding enthusiast, aspiring engineer or simply curious? There's a place for you here. SPARC. Innovate. Automate. Elevate.

## Self-evaluation (honest)

| Criterion | Weight | Score | Notes |
|---|---|---|---|
| Brief and script fidelity | 15 | 12 | At the user's request the script was condensed to fit 45 s: the benefits paragraph, "Here, curiosity meets technology…", "The future isn't something we wait for…" and the temperature phrase were cut, and two lines were shortened. The kept lines, the pronunciations, the 7-scene order, the end hold and the tagline follow the brief. The brief's own 60–75 s length was replaced by the user's ≤ 45 s. The S1 headline "WHAT IF TECHNOLOGY COULD THINK AHEAD?" is an added line |
| Logo and brand | 15 | 14 | Logo pixels untouched; small corner watermark verified on every frame; palette held, magenta kept as an accent. The mid-film logo card leaves the lower half of the frame empty (the subtitles fill part of it) |
| Visual quality | 20 | 16 | Consistent grade, lit 3D, purposeful camera. The people now have faces, eyes and natural idle and walking motion, but they are still stylised low-detail figures and the props are simple geometry: a polished motion-design piece, not live-action |
| Editing and pacing | 10 | 9 | Every cut and accent sits on a narration word; match cuts PCB → sensor, room controller → MCU, brain + chip → logo; no slideshow look |
| Voice | 10 | 8.5 | Calm, unhurried read with longer pauses, as requested; WER 0. Chosen by measurement, not by ear; still a synthetic voice |
| Music and SFX | 10 | 7 | Original score that follows the arc, with 89 synced cues and verified ducking. **Not checked by listening**, so scored conservatively |
| Subtitles | 5 | 5 | Clean breaks, legible, every cue within 20 cps |
| Technical spec and QC | 10 | 10 | Every measured check passes, including the 30–45 s duration window; no waivers (`all_pass_strict: true`) |
| Honesty, licensing, deliverables | 5 | 5 | Every asset accounted for; nothing generic presented as SPARC's or MPSTME's; no invented handles, links or achievements |
| **Total** | **100** | **86.5** | **Below the 95 target** |

**What would close the gap:**
- Real SPARC or MPSTME footage of members, projects and workshops, cut into S5 and S6. This is the largest gain; nothing here can substitute for it honestly.
- A human or properly licensed voice.
- A listening pass on the mix by a person.
- Higher-fidelity human models.

Passes 3–6 were the user's feedback rounds. The remaining points need assets I don't have or a listening review I can't do; they aren't fixable defects in the render.

## Limitations

- **Corner watermark and Instagram's interface.** The logo sits at the top-left. In the Reels player, the top edge also carries the "Reels" label and camera icon, which may overlap it slightly on some phones.

- **Voice licensing.** The narration uses Microsoft's free Edge read-aloud TTS through MoneyPrinterTurbo. Microsoft publishes no commercial licence for that endpoint. For a club's non-commercial recruitment reel this is commonly done, but it is not guaranteed.
  - Zero-risk swap: set `voice.engine` to the configured Kokoro fallback (Apache-2.0), or record a member's voice into `voiceover/SPARC_VOICEOVER.wav`.
  - Then run stages 7 and 10–17.
- **No live footage.** No official footage was supplied, free stock needs keys or carries share-alike or attribution terms, and the free candidates didn't fit (see `MEDIA_MANIFEST.md`). Every visual is original 3D or motion graphics.
- **Instagram recompresses uploads.** The 4.9 Mb/s CRF 16 master gives it clean input; dark gradients may still band slightly after Instagram's encode.
- **No handle, link or QR code** appears, because none was supplied.
