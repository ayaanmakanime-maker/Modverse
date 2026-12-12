# QC report — SPARC: Engineer the Future

## How this was checked

**Measured with tools:**
- ffprobe, ffmpeg `ebur128`, `blackdetect` and `freezedetect`.
- A per-frame watermark correlation over all 2596 frames.
- OpenFilm `film look --full` and the OpenMontage slideshow-risk score.
- faster-whisper ASR of the narration.

**Inspected visually (rendered frames actually viewed):**
- A contact sheet of the whole picture every 2 s (43 frames).
- A 2 s contact sheet of the subtitled final (37 frames).
- Half-resolution key frames.
- Full-resolution crops of the subtitle band at the four busiest moments.
- The watermark corner, the cover, and the frames that blackdetect and OpenFilm flagged.
- Full-resolution crops of the new characters' faces (S2, S6 personas) and a 10-frame walk-cycle strip (S2 walk-in).

**Not done:** nobody listened to the audio, including the new voice, which was chosen from measurements (see below), not by ear. The music, SFX and mix were judged by measurement only: loudness, voice-to-music ratio, a spectrogram and waveform (`reports/audio/master_overview.png`) and the cue timings. A listening pass by a person is still recommended.

## Technical results (`qc.json`, `audio_qc.json`, `subtitles_qc.json`)

| Check | SPARC_PURPLE_FINAL.mp4 | SPARC_NO_SUBTITLES.mp4 |
|---|---|---|
| Resolution / fps | 1080×1920 / 30/1 ✔ | 1080×1920 / 30/1 ✔ |
| Frames / duration | 2596 / 86.533 s ✘ **over the 60–75 s brief by 11.5 s** (waived, see below) | 2596 / 86.533 s ✘ (waived) |
| Video | H.264 High, yuv420p, BT.709 tagged ✔ (4.83 Mb/s, 52.2 MB) | H.264 High, yuv420p, BT.709 ✔ (49.6 MB) |
| Audio | AAC-LC 48 kHz stereo 316 kb/s ✔ | same ✔ |
| A/V length match | Δ 0.3 ms ✔ | ✔ |
| Integrated loudness | **−14.0 LUFS** ✔ (target −14 ± 0.5) | −14.0 LUFS ✔ |
| True peak | **−1.5 dBTP** ✔ (≤ −1) | −1.5 dBTP ✔ |
| Loudness range | 2.9 LU | 2.9 LU |
| Watermark on every frame | **2596/2596** ✔ (min correlation 0.9792, mean 0.9886; worst frame 288) | 2596/2596 ✔ (min 0.9794) |
| Frozen stretches (> 1.2 s) | none ✔ | — |

**Mix:**
- Voice stem −16.2 LUFS against the ducked music bed at −29.4 LUFS (about 13 dB apart); the music is ducked 8 dB under speech with 60 ms attack and 380 ms release.
- The SFX bus dips 3 dB under speech. There are 106 SFX cues, each anchored to a narration sync mark (`sfx_cues.json`).
- Master: two-pass linear `loudnorm` plus a true-peak limiter.

**Narration:**
- Voice: `en-US-BrianMultilingualNeural` at rate 0.93, slightly under its natural pace (about 131 words per minute including in-line pauses, down from 140 at 1.0), with longer pauses between sentences and a softer polish chain (gentle de-ess, −1.5 dB air shelf, 2:1 compression). It replaced the faster, brighter Andrew read at 1.10× after the request for a soothing voice.
- It was picked from a five-voice audition (Andrew, Brian, Christopher, Eric, Steffan) by measured pace, pitch steadiness and brightness: Brian had the narrowest pitch movement (2.7 semitones) at an unhurried 154 wpm, and Microsoft tags it as "approachable, casual, sincere" (`reports/voice_auditions.json`). The audition takes are in `voiceover/auditions/soothing/` to swap by ear via `voice.voice` in the config.
- 48 kHz / 24-bit mono at −16 LUFS (stem).
- ASR word error rate is 0.00 on all 12 beats; "SPARC" is heard as "Spark" and MPSTME is spelled out.

**Subtitles (SRT):**
- 32 phrase cues; at most 2 lines and at most 30 characters per line; no overlaps.
- Minimum cue length 0.92 s. The fastest cue is 18.2 characters/s, inside the usual 17–20 cps guideline now that the read is slower.
- The burn-in skips the six S7 cues (b11–b12), because that narration is already on screen word for word as kinetic type. The SRT still contains every spoken line.

**Flagged and reviewed:**
- **blackdetect** reported 22.23–23.17 s, 24.30–24.53 s, 25.57–25.77 s and 74.03–74.53 s. None is black: the frames show the S4 brain network drawing on (with its subtitle) and the S6→S7 transition dot, all with the corner watermark. They are dim by design and fall under the 2% bright-pixel threshold. The same frames were inspected in the previous cut (21.4–24.6 s and 72.9 s there); this cut only shifts them 1.4 s later, and the frame at 22.5 s was re-checked.
- **OpenFilm "white flash"** at 1.7 s only (the S1 match cut, a single coloured accent flash; the S3 hit is no longer flagged at the new timing). It does not repeat, well within the ≤ 3 flashes/s photosensitivity guideline. Kept on purpose.

- **Subtitle over cards, about 0.5 s around 15.8 s.** As the camera pulls back from the first workflow card, "running entire workflows:" passes over the lower cards. It stays legible thanks to its outline, so it was kept.

**Slideshow risk (OpenMontage):** 0.33, verdict "strong". The only flag is that 80% of shots are procedural 3D, which is accurate.

## Revision passes

| Pass | Found in rendered frames / tools | Change |
|---|---|---|
| Before the full render (style frames) | PCB die blown out; sensor unlit; door off-frame; floor hot spots; weak lights-on contrast; thermostat clipped; car and robot shots unreadable; S5 camera too close; solder bloom; S6 persona camera blocked; DetectBox labels invisible (back faces) | Redesigned die and IHS; local key light; door moved into the back wall; rougher floor; stronger and darker light states; chase cam; hero arm with offset factory; pulled-back S5 camera; reduced bloom; persona camera inside the circle; flip-able labels |
| 1 (full render) | S3: white ceiling strips ran through the "AUTOMATED MANUFACTURING" label. S6: blown magenta floor with a hard horizon line. Audio: music 25 dB under the voice (too buried). OpenFilm: master 16 ms shorter than the picture | Strips dimmed to violet and raised; S6 floor replaced by a radially fading pool, key light 9→5.5, neon fill 2.6→1.6; music −9→−1.5 dB gain, duck 9→8 dB; audio length taken from the picture's frame count |
| 2 | All technical checks pass; subtitles legible at full resolution over the busiest backgrounds; flags reviewed above | No further change |
| 3 (user feedback) | The watermark sat large over the picture; the people were faceless, uniform mannequins that moved stiffly; the voice was fast and bright | **Watermark:** moved to the top-left corner and shrunk from a large plate to a 104 px logo on a small 98×64 px plate (9.6% of the frame width), still on every frame. **Characters:** new body with faces (eyes with iris, pupil and catch-light, blinking at irregular intervals, small gaze shifts, brows, nose, soft smile), hair, seven skin tones, varied clothes; a single smooth torso with rounded shoulders; breathing and idle weight shift; a gait with knee bend, pelvis and torso counter-rotation, natural arm swing; walks ease in and out and turn smoothly instead of starting, stopping and pivoting instantly. Checked on full-resolution face crops and a walk-cycle strip. **Voice:** soothing re-record (above) |
| 4 (user feedback) | The voice still felt slightly fast | Rate 1.0 → 0.93 (S7 lines 0.90 / 0.88) and every sentence pause 0.1 s longer; all scenes, music, SFX and subtitles re-timed to the new words. The film is now 85.1 s |
| 5 (user feedback) | The reel leaned on robotics (factory arms, a self-driving car, a robot arm, a rover); the club should read as workflow automation first | Two narration lines changed at the user's request: "powering entire factories, autonomous vehicles and robots" → "running entire workflows: approvals, reports and data that move on their own", and "From robotics and artificial intelligence" → "From workflow automation and artificial intelligence" (WER 0). S3 rebuilt as 3D workflow shots: a form-to-report workflow building node by node with parallel workflows in depth, a purchase request passing checks and stamped APPROVED, a self-building weekly report, and a pull-back over running workflows; title now TRIGGER. DECIDE. EXECUTE. S5: the laptop types a workflow script, the hologram is a workflow, the robot station is now a visual workflow editor that builds and runs, and the AI camera sorts invoices, requests and reports. SFX re-cued (node ticks, check beeps, stamp, data streams); cover background now the running-workflows shot; caption and hashtags refocused. Film is 86.5 s |

## Self-evaluation (honest)

| Criterion | Weight | Score | Notes |
|---|---|---|---|
| Brief and script fidelity | 15 | 12.5 | Narration word for word except the two lines the user asked to refocus on workflow automation; pronunciations, 7 scenes with the requested overlays and order, end hold and final impact. The S1 headline "WHAT IF TECHNOLOGY COULD THINK AHEAD?" is an added line. At 86.5 s it is 11.5 s over the 60–75 s brief, a trade-off for the slower voice the user asked for |
| Logo and brand | 15 | 14 | Logo pixels untouched; small corner watermark verified on every frame; palette held, magenta kept as an accent. The mid-film logo card leaves the lower half of the frame empty (the subtitles fill part of it) |
| Visual quality | 20 | 16 | Consistent grade, lit 3D, purposeful camera. The people now have faces, eyes and natural idle and walking motion, but they are still stylised low-detail figures and the props are simple geometry: a polished motion-design piece, not live-action |
| Editing and pacing | 10 | 9 | Every cut and accent sits on a narration word; match cuts PCB → sensor, room controller → MCU, brain + chip → logo; no slideshow look |
| Voice | 10 | 8.5 | Calm, unhurried read with longer pauses, as requested; WER 0. Chosen by measurement, not by ear; still a synthetic voice |
| Music and SFX | 10 | 7 | Original score that follows the arc, with 99 synced cues and verified ducking. **Not checked by listening**, so scored conservatively |
| Subtitles | 5 | 5 | Clean breaks, legible, every cue within 20 cps |
| Technical spec and QC | 10 | 9.5 | Every measured check passes except the duration window, which is waived with a reason in `qc.json` (`all_pass_strict: false`) |
| Honesty, licensing, deliverables | 5 | 5 | Every asset accounted for; nothing generic presented as SPARC's or MPSTME's; no invented handles, links or achievements |
| **Total** | **100** | **86.5** | **Below the 95 target** |

**What would close the gap:**
- Real SPARC or MPSTME footage of members, projects and workshops, cut into S5 and S6. This is the largest gain; nothing here can substitute for it honestly.
- A human or properly licensed voice.
- A listening pass on the mix by a person.
- Higher-fidelity human models.

Passes 3 and 4 were the user's feedback rounds. The remaining points need assets I don't have or a listening review I can't do; they aren't fixable defects in the render.

## Limitations

- **Length.** 86.5 s, over the 60–75 s brief. The calmer, slower voice reads the exact script at about 131 wpm. Fitting 75 s would need about 1.1× the original pace and shorter pauses (`configuration/sparc.yaml`, then stages 6–17), which would undo the requested pacing. Instagram accepts reels up to 3 minutes, so 85 s is fine to post.
- **Corner watermark and Instagram's interface.** The logo sits at the top-left. In the Reels player, the top edge also carries the "Reels" label and camera icon, which may overlap it slightly on some phones.

- **Voice licensing.** The narration uses Microsoft's free Edge read-aloud TTS through MoneyPrinterTurbo. Microsoft publishes no commercial licence for that endpoint. For a club's non-commercial recruitment reel this is commonly done, but it is not guaranteed.
  - Zero-risk swap: set `voice.engine` to the configured Kokoro fallback (Apache-2.0), or record a member's voice into `voiceover/SPARC_VOICEOVER.wav`.
  - Then run stages 7 and 10–17.
- **No live footage.** No official footage was supplied, free stock needs keys or carries share-alike or attribution terms, and the free candidates didn't fit (see `MEDIA_MANIFEST.md`). Every visual is original 3D or motion graphics.
- **Instagram recompresses uploads.** The 4.9 Mb/s CRF 16 master gives it clean input; dark gradients may still band slightly after Instagram's encode.
- **No handle, link or QR code** appears, because none was supplied.
