# QC report — SPARC: Engineer the Future

## How this was checked

**Measured with tools:**
- ffprobe, ffmpeg `ebur128`, `blackdetect` and `freezedetect`.
- A per-frame watermark correlation over all 2377 frames.
- OpenFilm `film look --full` and the OpenMontage slideshow-risk score.
- faster-whisper ASR of the narration.

**Inspected visually (rendered frames actually viewed):**
- A contact sheet of the whole picture every 2 s (40 frames).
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
| Frames / duration | 2377 / 79.233 s ✘ **over the 60–75 s brief by 4.2 s** (waived, see below) | 2377 / 79.233 s ✘ (waived) |
| Video | H.264 High, yuv420p, BT.709 tagged ✔ (4.87 Mb/s, 48.3 MB) | H.264 High, yuv420p, BT.709 ✔ (45.3 MB) |
| Audio | AAC-LC 48 kHz stereo 316 kb/s ✔ | same ✔ |
| A/V length match | Δ 0.3 ms ✔ | ✔ |
| Integrated loudness | **−14.0 LUFS** ✔ (target −14 ± 0.5) | −14.0 LUFS ✔ |
| True peak | **−1.5 dBTP** ✔ (≤ −1) | −1.5 dBTP ✔ |
| Loudness range | 2.8 LU | 2.8 LU |
| Watermark on every frame | **2377/2377** ✔ (min correlation 0.9793, mean 0.9886; worst frame 274) | 2377/2377 ✔ |
| Frozen stretches (> 1.2 s) | none ✔ | — |

**Mix:**
- Voice stem −16.2 LUFS against the ducked music bed at −30.0 LUFS (about 14 dB apart); the music is ducked 8 dB under speech with 60 ms attack and 380 ms release.
- The SFX bus dips 3 dB under speech. There are 99 SFX cues, each anchored to a narration sync mark (`sfx_cues.json`).
- Master: two-pass linear `loudnorm` plus a true-peak limiter.

**Narration:**
- Voice: `en-US-BrianMultilingualNeural` at its natural rate (1.0), with longer pauses between sentences and a softer polish chain (gentle de-ess, −1.5 dB air shelf, 2:1 compression). It replaced the faster, brighter Andrew read at 1.10× after the request for a soothing voice.
- It was picked from a five-voice audition (Andrew, Brian, Christopher, Eric, Steffan) by measured pace, pitch steadiness and brightness: Brian had the narrowest pitch movement (2.7 semitones) at an unhurried 154 wpm, and Microsoft tags it as "approachable, casual, sincere" (`reports/voice_auditions.json`). The audition takes are in `voiceover/auditions/soothing/` to swap by ear via `voice.voice` in the config.
- 48 kHz / 24-bit mono at −16 LUFS (stem).
- ASR word error rate is 0.00 on all 12 beats; "SPARC" is heard as "Spark" and MPSTME is spelled out.

**Subtitles (SRT):**
- 30 phrase cues; at most 2 lines and at most 30 characters per line; no overlaps.
- Minimum cue length 0.88 s. The fastest cue is 19.6 characters/s, inside the usual 17–20 cps guideline now that the read is slower.
- The burn-in skips the six S7 cues (b11–b12), because that narration is already on screen word for word as kinetic type. The SRT still contains every spoken line.

**Flagged and reviewed:**
- **blackdetect** reported 19.77–20.70 s, 21.73–21.97 s, 22.90–23.07 s and 67.33–67.87 s. None is black: the frames show the S4 brain network drawing on (with its subtitle) and the S6→S7 transition dot, all with the corner watermark. They are dim by design and fall under the 2% bright-pixel threshold. Inspected at 19.9, 20.4, 21.85, 23.0 and 67.5 s.
- **OpenFilm "white flash"** at 1.7 s only (the S1 match cut, a single coloured accent flash; the S3 hit is no longer flagged at the new timing). It does not repeat, well within the ≤ 3 flashes/s photosensitivity guideline. Kept on purpose.

**Slideshow risk (OpenMontage):** 0.33, verdict "strong". The only flag is that 80% of shots are procedural 3D, which is accurate.

## Revision passes

| Pass | Found in rendered frames / tools | Change |
|---|---|---|
| Before the full render (style frames) | PCB die blown out; sensor unlit; door off-frame; floor hot spots; weak lights-on contrast; thermostat clipped; car and robot shots unreadable; S5 camera too close; solder bloom; S6 persona camera blocked; DetectBox labels invisible (back faces) | Redesigned die and IHS; local key light; door moved into the back wall; rougher floor; stronger and darker light states; chase cam; hero arm with offset factory; pulled-back S5 camera; reduced bloom; persona camera inside the circle; flip-able labels |
| 1 (full render) | S3: white ceiling strips ran through the "AUTOMATED MANUFACTURING" label. S6: blown magenta floor with a hard horizon line. Audio: music 25 dB under the voice (too buried). OpenFilm: master 16 ms shorter than the picture | Strips dimmed to violet and raised; S6 floor replaced by a radially fading pool, key light 9→5.5, neon fill 2.6→1.6; music −9→−1.5 dB gain, duck 9→8 dB; audio length taken from the picture's frame count |
| 2 | All technical checks pass; subtitles legible at full resolution over the busiest backgrounds; flags reviewed above | No further change |
| 3 (user feedback) | The watermark sat large over the picture; the people were faceless, uniform mannequins that moved stiffly; the voice was fast and bright | **Watermark:** moved to the top-left corner and shrunk from a large plate to a 104 px logo on a small 98×64 px plate (9.6% of the frame width), still on every frame. **Characters:** new body with faces (eyes with iris, pupil and catch-light, blinking at irregular intervals, small gaze shifts, brows, nose, soft smile), hair, seven skin tones, varied clothes; a single smooth torso with rounded shoulders; breathing and idle weight shift; a gait with knee bend, pelvis and torso counter-rotation, natural arm swing; walks ease in and out and turn smoothly instead of starting, stopping and pivoting instantly. Checked on full-resolution face crops and a walk-cycle strip. **Voice:** soothing re-record (above); the film is now 79.2 s |

## Self-evaluation (honest)

| Criterion | Weight | Score | Notes |
|---|---|---|---|
| Brief and script fidelity | 15 | 13 | Exact narration, pronunciations, 7 scenes with the requested overlays and order, end hold and final impact. The S1 headline "WHAT IF TECHNOLOGY COULD THINK AHEAD?" is an added line. At 79.2 s it is 4.2 s over the 60–75 s brief, a trade-off for the slower voice |
| Logo and brand | 15 | 14 | Logo pixels untouched; small corner watermark verified on every frame; palette held, magenta kept as an accent. The mid-film logo card leaves the lower half of the frame empty (the subtitles fill part of it) |
| Visual quality | 20 | 16 | Consistent grade, lit 3D, purposeful camera. The people now have faces, eyes and natural idle and walking motion, but they are still stylised low-detail figures and the props are simple geometry: a polished motion-design piece, not live-action |
| Editing and pacing | 10 | 9 | Every cut and accent sits on a narration word; match cuts PCB → sensor, room controller → MCU, brain + chip → logo; no slideshow look |
| Voice | 10 | 8 | Calmer, natural-pace read with longer pauses, WER 0. Chosen by measurement, not by ear; still a synthetic voice |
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

The third pass was the user's feedback round. The remaining points need assets I don't have or a listening review I can't do; they aren't fixable defects in the render.

## Limitations

- **Length.** 79.2 s, over the 60–75 s brief. The calmer voice reads the exact script more slowly. To get back under 75 s: set the voice rate to about 1.06 and shorten the sentence gaps in `configuration/sparc.yaml`, then run stages 6–17. That makes the read less soothing.
- **Corner watermark and Instagram's interface.** The logo sits at the top-left. In the Reels player, the top edge also carries the "Reels" label and camera icon, which may overlap it slightly on some phones.

- **Voice licensing.** The narration uses Microsoft's free Edge read-aloud TTS through MoneyPrinterTurbo. Microsoft publishes no commercial licence for that endpoint. For a club's non-commercial recruitment reel this is commonly done, but it is not guaranteed.
  - Zero-risk swap: set `voice.engine` to the configured Kokoro fallback (Apache-2.0), or record a member's voice into `voiceover/SPARC_VOICEOVER.wav`.
  - Then run stages 7 and 10–17.
- **No live footage.** No official footage was supplied, free stock needs keys or carries share-alike or attribution terms, and the free candidates didn't fit (see `MEDIA_MANIFEST.md`). Every visual is original 3D or motion graphics.
- **Instagram recompresses uploads.** The 4.9 Mb/s CRF 16 master gives it clean input; dark gradients may still band slightly after Instagram's encode.
- **No handle, link or QR code** appears, because none was supplied.
