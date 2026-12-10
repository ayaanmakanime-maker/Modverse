# QC report — SPARC: Engineer the Future

## How this was checked

**Measured with tools:**
- ffprobe, ffmpeg `ebur128`, `blackdetect` and `freezedetect`.
- A per-frame watermark correlation over all 2236 frames.
- OpenFilm `film look --full` and the OpenMontage slideshow-risk score.
- faster-whisper ASR of the narration.

**Inspected visually (rendered frames actually viewed):**
- 1 fps contact sheets of the whole picture (75 frames).
- A 2 s contact sheet of the subtitled final (37 frames).
- Half-resolution key frames.
- Full-resolution crops of the subtitle band at the four busiest moments.
- The watermark corner, the cover, and the frames that blackdetect and OpenFilm flagged.

**Not done:** nobody listened to the audio. The music, SFX and mix were judged by measurement only: loudness, voice-to-music ratio, a spectrogram and waveform (`reports/audio/master_overview.png`) and the cue timings. A listening pass by a person is still recommended.

## Technical results (`qc.json`, `audio_qc.json`, `subtitles_qc.json`)

| Check | SPARC_PURPLE_FINAL.mp4 | SPARC_NO_SUBTITLES.mp4 |
|---|---|---|
| Resolution / fps | 1080×1920 / 30/1 ✔ | 1080×1920 / 30/1 ✔ |
| Frames / duration | 2236 / 74.533 s ✔ (60–75 s) | 2236 / 74.533 s ✔ |
| Video | H.264 High, yuv420p, BT.709 tagged ✔ (4.9 Mb/s, 45.8 MB) | H.264 High, yuv420p, BT.709 ✔ (43.2 MB) |
| Audio | AAC-LC 48 kHz stereo 316 kb/s ✔ | same ✔ |
| A/V length match | Δ 0.3 ms ✔ | ✔ |
| Integrated loudness | **−14.0 LUFS** ✔ (target −14 ± 0.5) | −14.0 LUFS ✔ |
| True peak | **−1.5 dBTP** ✔ (≤ −1) | −1.5 dBTP ✔ |
| Loudness range | 3.2 LU | 3.2 LU |
| Watermark on every frame | **2236/2236** ✔ (min correlation 0.968, mean 0.996; worst frame 1206) | 2236/2236 ✔ |
| Frozen stretches (> 1.2 s) | none ✔ | — |

**Mix:**
- Voice sits ~16.6 dB above the music while speaking; the music is ducked 8 dB under speech with 60 ms attack and 380 ms release.
- The SFX bus dips 3 dB under speech. There are 99 SFX cues, each anchored to a narration sync mark (`sfx_cues.json`).
- Master: two-pass linear `loudnorm` plus a true-peak limiter.

**Narration:**
- 48 kHz / 24-bit mono at −16 LUFS (stem).
- ASR word error rate is 0.00 on all 12 beats; "SPARC" is heard as "Spark" and MPSTME is spelled out.

**Subtitles (SRT):**
- 29 phrase cues; at most 2 lines and at most 30 characters per line; no overlaps.
- Minimum cue length 0.8 s. The fastest cue is 22.9 characters/s ("But what does joining SPARC mean for you?", spoken quickly), above the usual 17–20 cps guideline; nearly the same words are on screen as the S6 title.
- The burn-in skips the six S7 cues (b11–b12), because that narration is already on screen word for word as kinetic type. The SRT still contains every spoken line.

**Flagged and reviewed:**
- **blackdetect** reported 18.70–19.37 s and 63.57–63.80 s. These are not black: the frames show the circuit brain drawing on under the subtitle, and the S6→S7 transition dot. Both are dim reveals, under the 2% bright-pixel threshold. Inspected.
- **OpenFilm "white flash"** at 1.7 s and 18.4 s. These are single coloured accent flashes, the S1 match cut and the S3 EXECUTE hit. Average luma peaks at 93/255 and 54/255. They do not repeat, which is well within the ≤ 3 flashes/s photosensitivity guideline. Kept on purpose.

**Slideshow risk (OpenMontage):** 0.33, verdict "strong". The only flag is that 80% of shots are procedural 3D, which is accurate.

## Revision passes

| Pass | Found in rendered frames / tools | Change |
|---|---|---|
| Before the full render (style frames) | PCB die blown out; sensor unlit; door off-frame; floor hot spots; weak lights-on contrast; thermostat clipped; car and robot shots unreadable; S5 camera too close; solder bloom; S6 persona camera blocked; DetectBox labels invisible (back faces) | Redesigned die and IHS; local key light; door moved into the back wall; rougher floor; stronger and darker light states; chase cam; hero arm with offset factory; pulled-back S5 camera; reduced bloom; persona camera inside the circle; flip-able labels |
| 1 (full render) | S3: white ceiling strips ran through the "AUTOMATED MANUFACTURING" label. S6: blown magenta floor with a hard horizon line. Audio: music 25 dB under the voice (too buried). OpenFilm: master 16 ms shorter than the picture | Strips dimmed to violet and raised; S6 floor replaced by a radially fading pool, key light 9→5.5, neon fill 2.6→1.6; music −9→−1.5 dB gain, duck 9→8 dB; audio length taken from the picture's frame count |
| 2 (final) | All technical checks pass; subtitles legible at full resolution over the busiest backgrounds; flags reviewed above | No further change |

## Self-evaluation (honest)

| Criterion | Weight | Score | Notes |
|---|---|---|---|
| Brief and script fidelity | 15 | 14 | Exact narration, pronunciations, 7 scenes with the requested overlays and order, 3.1 s end hold and final impact. The S1 headline "WHAT IF TECHNOLOGY COULD THINK AHEAD?" is an added line |
| Logo and brand | 15 | 14 | Logo pixels untouched; watermark verified on every frame; palette held, magenta kept as an accent. The mid-film logo card leaves the lower half of the frame empty (the subtitles fill part of it) |
| Visual quality | 20 | 15 | Consistent grade, lit 3D, purposeful camera. The people are stylised mannequins and the props are simple geometry, so it reads as a polished motion-design piece, not live-action |
| Editing and pacing | 10 | 9 | Every cut and accent sits on a narration word; match cuts PCB → sensor, room controller → MCU, brain + chip → logo; no slideshow look |
| Voice | 10 | 8 | Clear, confident, unhurried, WER 0. Still a synthetic voice |
| Music and SFX | 10 | 7 | Original score that follows the arc, with 99 synced cues and verified ducking. **Not checked by listening**, so scored conservatively |
| Subtitles | 5 | 4.5 | Clean breaks and legible. One cue runs 22.9 cps |
| Technical spec and QC | 10 | 10 | Every measured check passes |
| Honesty, licensing, deliverables | 5 | 5 | Every asset accounted for; nothing generic presented as SPARC's or MPSTME's; no invented handles, links or achievements |
| **Total** | **100** | **86.5** | **Below the 95 target** |

**What would close the gap:**
- Real SPARC or MPSTME footage of members, projects and workshops, cut into S5 and S6. This is the largest gain; nothing here can substitute for it honestly.
- A human or properly licensed voice.
- A listening pass on the mix by a person.
- Higher-fidelity human models.

I stopped after two passes instead of a third. The remaining points need assets I don't have or a listening review I can't do; they aren't fixable defects in the render.

## Limitations

- **Voice licensing.** The narration uses Microsoft's free Edge read-aloud TTS through MoneyPrinterTurbo. Microsoft publishes no commercial licence for that endpoint. For a club's non-commercial recruitment reel this is commonly done, but it is not guaranteed.
  - Zero-risk swap: set `voice.engine` to the configured Kokoro fallback (Apache-2.0), or record a member's voice into `voiceover/SPARC_VOICEOVER.wav`.
  - Then run stages 7 and 10–17.
- **No live footage.** No official footage was supplied, free stock needs keys or carries share-alike or attribution terms, and the free candidates didn't fit (see `MEDIA_MANIFEST.md`). Every visual is original 3D or motion graphics.
- **Instagram recompresses uploads.** The 4.9 Mb/s CRF 16 master gives it clean input; dark gradients may still band slightly after Instagram's encode.
- **No handle, link or QR code** appears, because none was supplied.
