# Quality report: You Wake Up in the Afterlife

## Output specifications (measured with ffprobe on the delivered files; raw output in `probe.json`)
| | Afterlife_Final.mp4 | Afterlife_OriginalAudio_Master.mkv | Afterlife_Subtitled.mp4 | Afterlife_Preview.mp4 |
|---|---|---|---|---|
| Resolution | 1080x1920 | 1080x1920 | 1080x1920 | 540x960 |
| Frame rate | 24 fps | 24 fps | 24 fps | 24 fps |
| Frames | 2638 | 2638 (same stream as the MP4) | 2638 | 2638 |
| Video | H264 High, yuv420p | H264 High, yuv420p | H264 High, yuv420p | H264 High, yuv420p |
| Duration (container) | 109.917 s | 109.940 s | 109.917 s | 109.917 s |
| Audio | AAC 48 kHz, 2 ch, 294 kb/s | MP3 48 kHz, 2 ch (the source stream, copied) | AAC 48 kHz, 2 ch, 294 kb/s | AAC 48 kHz, 2 ch, 199 kb/s |
| Audio duration | 109.888 s | 109.888 s (+1105 priming samples) | 109.888 s | 109.888 s |
| Size | 95.0 MB | 92.8 MB | 90.2 MB | 18.3 MB |

- **Frame count:** 2638 frames at 24 fps, which is 109.917 s of picture. The audio is 109.888 s, so the last picture
  frame (frame 2637, which starts at 109.875 s) covers the audio's final 13 ms. In the MP4s picture and audio both start at 0 (for the MKV, see the audio section).
- **Watermark:** none, and there is no end card, logo or call to action.
- **Video encoding:** the 2638 frames were rendered and encoded at CRF 14 (`-tune animation`), which gave 406 MB at
  29.6 Mb/s. The 12 Hz film grain is what costs the bits. To keep every committed file under GitHub's 100 MB limit, that
  master was re-encoded once, two-pass, to 6.6 Mb/s (H.264 High, yuv420p). This is the stream in the Final MP4 and the
  MKV. The subtitled MP4 is encoded once from it with the subtitles burned in. Flat colour survives this well; the grain
  is a little softer than in the CRF 14 render.

## Audio: preserved, not processed
- The source is `audio.mp3`: MP3, 48 kHz stereo, 128 kb/s, 109.888 s, sha256 `d1c27eea…0629b9`. The file is read-only
  in the project and its hash was checked before and after packaging: unchanged.
- The method was to render the film silent (2638 frames) and mux it with ffmpeg afterwards. Nothing was trimmed, faded,
  normalised, mixed or added: no voiceover, music or effects.
- In `Afterlife_OriginalAudio_Master.mkv` the MP3 stream is **copied, not re-encoded**. Its packets hash identically to
  the source's (verified: `master_audio_packets_identical_to_source` in `probe.json`).
- MP3 begins with an encoder delay of 1105 priming samples (23.0 ms), which an MP3 file flags but Matroska cannot.
  ffmpeg keeps sync by starting the MKV's video track 0.023 s later, so frame 0 coincides with the first real audio
  sample. The measured sync error is 0.02 ms. Decoding the MKV's audio yields those 1105 priming samples followed by
  exactly the source's decoded audio, bit for bit (verified: `master_audio_decoded_identical_after_encoder_delay`).
- I cross-correlated the decoded audio of `Afterlife_Final.mp4` (AAC) against the source: the offset is 0 samples, so it
  starts exactly in sync. Its 109.888 s duration matches the source to the sample.
- `Afterlife_Final.mp4` and `Afterlife_Subtitled.mp4` carry AAC-LC at 320 kb/s and 48 kHz, encoded once from the original
  MP3, because MP3-in-MP4 plays unreliably on phones and social platforms. Use the MKV when the exact original stream
  matters.

## Scenes
- There are **35 scenes**, as specified (S01–S35), cut to the word timings of the recording. The boundaries are in
  `config/afterlife.json`, and every scene with its words and action is in `Afterlife_Storyboard.md`.
- Speech ends at 104.16 s. S35 (104.4–109.888 s) is the closing image: Ari opens the curtains and lifts the phone to
  his ear, the leaf rises, and the camera pulls back. It ends on the image, with no end card or fade to a title.

## Art direction and techniques (after the override)
The brief was overridden mid-production to "a traditional-looking, hand-drawn 2D animated film". The first prototype
(low-poly 3D puppets with a pixel upscale) was **discarded entirely**. None of its code or frames is in the film.

| Requirement | How it is met |
|---|---|
| Hand-drawn look, organic linework | Every line is a brush stroke: a smoothed spline with taper and pressure variation, in a dark warm ink (`#1B120F`), never a uniform vector stroke |
| Frame-by-frame animation | Each frame is drawn from scratch. Characters change drawings on twos (12 a second) and on threes (8 a second) for quiet moments: the night bus (S11), Maya asleep (S12, S29), the held silence (S16), the standing mourners (S26) and the office time-lapse (S10); poses are keyframed with eases and holds |
| Line boil | The ink jitter is re-seeded on every new drawing, so outlines shimmer like traced cels; painted backgrounds stay still, as in cel production |
| Expressive acting | There are 14 expressions (brows, lids, gaze, mouth shapes) and full-body acting: shrugs, a head shake, hands to heart and mouth, kneeling, sitting down beside someone, reaching and stopping, and pulling curtains apart |
| Depth through 2D only | Multiplane layers move at different parallax rates under a flat camera (no rotation, no 3D). Overlap, painted light shafts, glows, cast shadows and soft focus on the background planes create depth |
| Lighting and shadow | Cel shading with a terminator from each shot's light direction, rim lines from the back light, and one motivated practical light per interior (lamp, doorway, chandelier, window) |
| Colour treatment | A colour script per section (warm ivory afterlife, slate and teal for work and regret, greens turning blue, charcoal funeral, cream morning), with a grade, vignette and 12 Hz grain per scene |
| Storytelling | Match cuts for ages (S09) and for the coin becoming the sun (S20 into S21); the eye ECU bookends S01 and S32; the camera falls through a tear into sky and ocean (S28); callbacks show the moments he missed (S29); the blue-leaf motif runs throughout |
| Not used | 3D models, Blender, Three.js, WebGL, 3D camera moves, Pixar-style or photoreal rendering, stock imagery, AI-generated images, browser screen recording |

## Matched reference traits
The reference video itself could not be inspected. Only its public cover frame and three platform thumbnails were
available, and no footage was downloaded or reused. The traits below are split by how sure they are.

**Verified from those four stills and reproduced:**
- 9:16 vertical, centred frontal framing, with characters filling most of the frame in close-ups.
- Faceted faces in about four flat tones of one skin hue, with hard planes at the jaw and cheekbones and no gradients on
  skin.
- Large almond eyes with light blue-grey irises, a single catchlight, a heavy black upper-lid band, eye-bag shadow facets
  and thick angular brows that do the acting.
- Near-black hair masses with comma-shaped curl strokes, and a pale-gold rim line from the back light.
- Warm skin against cold slate and teal rooms, one motivated practical light, and a small red accent (Mr Kell's tie, the
  stage carpet in S20, the flash of anger in S23).
- Fine monochrome grain.
- In the subtitled version: white bold serif (Lora Bold), centred, one short phrase per line, lower third at about
  y 1500, with a soft dark shadow and no box.

**Provisional (could not be measured from stills):** the animation cadence (twos and threes), the camera language (slow
motivated pushes and pull-backs), the transitions (mostly cuts, match cuts, short dissolves into memories) and the
editing rhythm. These are my artistic choices, not verified properties of the reference.

**Deliberately not reproduced:** the reference's chunky ~4x pixel stepping. The override asks for organic, hand-drawn
linework, which a pixel grid contradicts, so the film is drawn anti-aliased at full resolution. This is the main visual
difference from the reference.

## What was checked, and how
- **Preview (Stage F):** I rendered a 540x960 preview of the whole film and inspected it at 2 fps, which is 220 frames on
  four contact sheets. I inspected both sides of all 34 cuts on a boundary sheet. Consecutive-frame strips confirmed the
  cadence in three action shots: Noor's walk, the children's run and the curtains.
- **Edge scan:** a script read every one of the 2638 frames and flagged unpainted strips at the frame edges. The scan found
  eight, caused by camera moves exposing the edge of a painting. All eight were fixed with background extensions and a 3%
  overscan, and a re-scan came back clean. The only remaining hits are the intentional eyelids of the blink in S03.
- **Refinement pass 1:** the edge gaps; the S22 framing (Sam cut off at the left edge, teen Ari hidden behind the kitchen
  table, Maya's lean pointing away from Ari); Mum's arms; the S28 sky (flat ellipses replaced with painted cumulus); the
  S09 office background; and the S24 memory lights.
- **Refinement pass 2:** old Ari's hair clumps reading as spikes; S26's opening camera; and S35, where the curtains now
  follow Ari's fists instead of opening on their own.
- **Final (Stage H):** I inspected frames of the 1080x1920 render at every scene boundary and at 2 fps (`qa/`), and
  checked every deliverable with ffprobe.

## Limitations, stated plainly
- **Reference access.** As above, only four stills of the reference were available, so the motion traits are provisional.
- **Drawn by code.** The look is hand-drawn, but no human animator drew the frames. The drawings are generated from
  construction shapes and posed joints, so the acting is keyframed and eased rather than fully hand-timed. Hands are
  simplified (eight shapes), and some full-body poses are stiff next to drawn character animation, especially the
  seated Noor in her robe and the kneeling poses in S31.
- **Lip movement.** Nobody lip-syncs. The poem is narration; Noor's lines are carried by her acting, not mouth shapes.
- **Repetition.** The welcoming hall is used in several scenes (S03–S08, S15–S17, S24–S25, S30). This is by design, but
  it is the same painting each time.
- **Pixel trait.** Not reproduced, by choice (see above).
- **Transcript.** The subtitles follow the transcript of the recording, made with two speech models that were then
  compared. The words in these passages are uncertain:
  - ~4.9 s: subtitled as “The banner reads”; the second model heard “a banner reads”.
  - ~16.5 s: subtitled as “I think you're just overwhelmed / You'll realise in a moment”; the second model heard “I think he just overwhelmed / You're realised in a moment”.
  - ~73.2 s: subtitled as “Okay, no, no, no / Then tell me who / Is everyone they're mourning for”; the second model heard “okay, no, no, no, no, tell me who? / Is everyone then mourning for”.
  - ~78.6 s: both models heard “In tears and strength of beauty”; “strands” is possible.
  - ~83.6 s: subtitled as “You've been grieving just for you”; the second model heard “grieving just for you”.
  - ~85.1 s: subtitled as “You say, I'm sorry you were distracted”; the second model heard “See, I'm sorry you were distracted”.
