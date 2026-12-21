# Quality report: While I've Got You

## Output specifications (measured with ffprobe on the delivered files; raw output in `probe.json`)
| | WIGY_Final.mp4 | WIGY_OriginalAudio_Master.mkv | WIGY_Subtitled.mp4 | WIGY_Preview.mp4 |
|---|---|---|---|---|
| Resolution | 1080x1920 | 1080x1920 | 1080x1920 | 540x960 |
| Frame rate | 24 fps | 24 fps | 24 fps | 24 fps |
| Frames | 2431 | 2431 (same stream as the MP4) | 2431 | 2431 |
| Video | H.264 High, yuv420p, 7.2 Mb/s | H.264 High, yuv420p (same stream) | H.264 High, yuv420p, 5.5 Mb/s | H.264 High, yuv420p |
| Duration (container) | 101.292 s | 101.315 s | 101.292 s | 101.292 s |
| Audio | AAC-LC 48 kHz mono, 178 kb/s | MP3 48 kHz mono, 192 kb/s (the source stream, copied) | AAC-LC 48 kHz mono, 178 kb/s | AAC-LC 48 kHz mono, 177 kb/s |
| Audio duration | 101.257 s | 101.257 s (+1105 priming samples) | 101.257 s | 101.257 s |
| Size | 93.3 MB | 93.5 MB | 72.4 MB | 18.1 MB |

- **Frame count:** 2431 frames at 24 fps is 101.292 s of picture. The audio is 101.257 s, so the last frame (frame 2430,
  which starts at 101.250 s) covers the audio's final 7 ms. In the MP4s, picture and audio both start at 0 (for the MKV, see the audio section).
- **Watermark:** none. There is no end card, logo, title or call to action.
- **Video encoding:** the frames were rendered and encoded at CRF 14 (`-tune animation`), which gave 181 MB at 14.3 Mb/s.
  The 12 Hz grain is what costs the bits. To keep every committed file under GitHub's 100 MB limit, that render was
  re-encoded once, two-pass, to 7.2 Mb/s (H.264 High, yuv420p). That is the stream in the Final MP4 and the MKV. The
  subtitled MP4 is encoded once from it with the subtitles burned in (CRF 16, capped at the same rate). Flat colour holds
  up well at this rate.
- **AAC bitrate:** 320 kb/s was requested; ffmpeg's AAC encoder used 178 kb/s for this mono speech recording.

## Audio: preserved, not processed
- The source is `While_Ive_Got_You.mp3`, kept in the project as `audio.mp3`: MP3, 48 kHz mono, 192 kb/s, 101.257 s,
  sha256 `ee5d94bb…9730e8a`. The file is read-only in the project, and its hash was checked before and after packaging: unchanged.
- The method was to render the film silent and mux it with ffmpeg afterwards. Nothing was trimmed, faded, normalised,
  mixed or added: no voiceover, music or effects.
- In `WIGY_OriginalAudio_Master.mkv` the MP3 stream is **copied, not re-encoded**. Its packets hash identically to the
  source's (verified: `master_audio_packets_identical_to_source` in `probe.json`).
- MP3 begins with an encoder delay, here 1105 priming samples (23.0 ms). An MP3 file flags it, but Matroska cannot. ffmpeg keeps
  sync by starting the MKV's video track 0.023 s later, so frame 0 coincides with the first real audio sample. The measured
  sync error is 0.02 ms. Decoding the MKV's audio yields those 1105 priming samples followed by exactly the source's decoded
  audio, bit for bit (verified: `master_audio_decoded_identical_after_encoder_delay`).
- I cross-correlated the decoded audio of the Final, Subtitled and Preview MP4s against the source. The offset is 0 samples
  for all three, so they start exactly in sync.
- The MP4s carry AAC-LC, encoded once from the original MP3, because MP3-in-MP4 plays unreliably on phones and social
  platforms. Use the MKV when the exact original stream matters.

## Timing and story
- The narration was transcribed with faster-whisper (medium.en, word timestamps) and cross-checked with distil-large-v3
  (`analysis/`). Four transcription errors were corrected: "3" → "Three", "well" → "while" (49.6 s),
  "defense" → "defence", "airplanes" → "aeroplanes".
- There are **36 scenes**, all hard cuts, timed to the words (`config/film.json`). The mean shot is 2.8 s; the shortest
  is 0.92 s (S08, "He laughs") and the longest 4.83 s (S21, the apology).
- Speech ends at 96.06 s. S36 (96.67 s to the end) plays under the music: the hall light comes on over both brothers.
- Mouths move only inside each character's quoted lines (Sam, Dad and Robbie, 13 windows). They follow the recording's
  loudness envelope at 12 Hz; everywhere else the faces act without lip movement under the narration.
- The subtitles are the transcript in 46 phrases, every word kept, profanity included ("bastards", "shit", "fucking").
  The SRT and the burned-in version use the same timings.

## Measured checks on the delivered files
| Check | Result |
|---|---|
| Cadence (frame differencing of `WIGY_Final.mp4` at 135x240) | **On twos throughout.** At most 12 new drawings a second; 55 seconds have exactly 12 and the rest are holds. No drawing changes on an odd frame, and no drawing lasts a single frame. |
| Edge scan (every frame, outer 3 px against the band inside) | No unpainted or dark strips at any edge |
| Audio sync | MKV 0.02 ms; the three MP4s 0 samples |
| Source audio | sha256 unchanged after packaging |
| Sizes | Every file is under 95 MB |

One defect was found and fixed during the checks. Scene start times are stored in the config rounded to 4 decimals
(4.1667 s for frame 100), so ten cuts landed one frame late and left a one-frame drawing at the cut. The loader now snaps
every scene boundary to the frame grid. After the fix, every cut lands on a drawing boundary (the result above).

## Review passes (what was inspected and changed)
Everything here was inspected on rendered frames: the 2 fps contact sheets and the boundary sheet (`qa/`) for the
preview and for the final, plus full-resolution stills of individual shots.

1. **Before the first full render:** stills and per-act contact sheets of all 36 scenes. Fixes: the aisle floor (a dark
   band at the bottom of S04), Dad's hand coming from the wrong side in S17, Dad hidden in S18, a blank page in the
   calendar flip (S19), the four-pack too low in S25, the clipped "last call" text in S31, and Sam unable to reach the
   bulb in S36.
2. **Preview, pass 1:** young Dad's wave went out of frame in S22 (he and the ladder moved left, and the pan was shortened).
   Dad's mug in S20 was hidden behind his fist; he now holds it by the handle. Robbie's mug arm stuck out straight and the
   mug was cut off by the frame edge in S32 and S35; it is now held at his chest. Dad's portrait in S01 showed only the
   top of his head at the bottom of the frame; it is now a head-and-shoulders portrait.
3. **Preview, pass 2:** S26 was too still for 3.5 s. Dad now drums his fingers and glances at the phone that doesn't ring.
   The photo on his study wall was a faceless placeholder; it is now a photo of his two boys. Then the final render and
   the frame-grid fix above.

## How the film matches the reference type (`analysis/reference_style.md`)
| Reference trait (measured or observed) | In this film |
|---|---|
| 9:16, 24 fps, on twos | 1080x1920, 24 fps, every drawing held for two frames, camera included |
| A hard cut every 3–4 s, no dissolves | 36 hard cuts in 101 s, mean 2.8 s; the only fade is the last 0.7 s |
| Thick dark-navy outlines scaled to shot size | `#15152b` ink, about 5 px in wide shots to 13 px in close-ups at 1080 wide |
| Flat fills with one hard cel shade | Every form: skin, clothes, furniture, props |
| Chibi faces: almond eyes with a big iris, a highlight and a blue dot; bar brows; hatched blush | Same construction, on a new cast with new designs |
| Gradient night skies with star dots and sparkles; cream clouds | Dad's sky: an armchair on a cream cloud bank under a big moon; the night road |
| A small recurring motif | A white paper aeroplane: on Dad's side table, gliding past the moon, on the four-pack in the empty seat |
| Lettering only on props, no subtitles in the main cut | Phone screens, the "7 LIGHTING" sign, the calendar, the "ENERGY SAVING" pack. Subtitles exist only in the separate Subtitled version. |
| Depth from overlapping flat layers | A multiplane camera (parallax rates 0.45–1.0), one-point drawn perspective in the aisle, cast shadows and glows. No 3D. |

**Where it differs:**
- The reference is 720x1280; this film is 1080x1920.
- This film cuts a little faster (a 2.8 s mean shot against 3–4 s), because the narration packs more beats into less time.
- The reference opens and closes on a matching close-up. This film bookends by place instead: Dad's empty armchair in his dark
  front room at the start, and the hall lit warm at the end, with the bulb from the first line coming on.

## Constraints
- Strictly 2D. There is no Blender, 3D model, WebGL, Three.js, 3D camera or rotation, and nothing photographic or generated by an image model.
- No footage, characters or audio from the reference. Its characters (the Afterlife cast) do not appear.
- No paid service or API was used. The tools are Node, Skia (`@napi-rs/canvas`), ffmpeg, faster-whisper running locally, and OFL fonts.
