# Quality report: The Worst Crime in All of Mankind

## Output specifications (measured with ffprobe on the delivered files; raw output in `probe.json`)
| | CRIME_Final.mp4 | CRIME_OriginalAudio_Master.mkv | CRIME_Subtitled.mp4 | CRIME_Preview.mp4 |
|---|---|---|---|---|
| Resolution | 1080x1920 | 1080x1920 | 1080x1920 | 540x960 |
| Frame rate | 24 fps | 24 fps | 24 fps | 24 fps |
| Frames | 2155 | 2155 (same stream as the MP4) | 2155 | 2155 |
| Video | H.264 High, yuv420p, 8.1 Mb/s | same stream as the MP4 | H.264 High, yuv420p, 8.1 Mb/s | H.264 High, yuv420p, 2.3 Mb/s |
| Duration (container) | 89.792 s | 89.815 s | 89.792 s | 89.792 s |
| Audio | AAC 48 kHz stereo, 308 kb/s | the original MP3 stream, copied | AAC 48 kHz stereo, 308 kb/s | AAC 48 kHz stereo, 202 kb/s |
| Size | 94.3 MB | 92.3 MB | 94.4 MB | 27.7 MB |

- **Frame count:** 2155 frames at 24 fps is 89.792 s of picture. The audio decodes to 89.771 s, so the last frame covers its final moment.
- **Watermark:** none. There is no end card, logo or call to action. The only title is the billboard in the first shot.
- **Video encoding:** the frames were rendered at CRF 15, which gave 489 MB. Halftone dots and grain cost a lot of bits.
  To keep every committed file under GitHub's 100 MB limit, the Final and the Subtitled version were each encoded once from that
  render, two-pass, at 8107 kb/s. I compared x264's settings on four hard excerpts at this bitrate (none, film, animation) and
  used the best one, animation: SSIM 0.969 against the render on those excerpts. Over the whole Final, measured against the render: SSIM 0.964, PSNR 39.1 dB (lowest frame 33.1 dB).
- The full-quality render is not in the repository because of its size. `npm run final` rebuilds it (about 4.5 minutes on 4 cores).

## Audio: preserved, not processed
- The source is the supplied mp3, kept as `audio.mp3`, sha256 `1dd9c717…cec7e8a7` (in full in `analysis/audio.sha256`). The hash was checked before and after packaging: unchanged.
- The film was rendered silent and the audio muxed on. Nothing was trimmed, faded, normalised, mixed or added.
- In `CRIME_OriginalAudio_Master.mkv` the MP3 stream is **copied, not re-encoded**: its packets hash identically to the source's, and after the MP3's
  own 1105 priming samples it decodes to exactly the same audio (both checked, see `probe.json`). Sync error: 0.02 ms.
- The MP4s carry AAC, encoded once from the original MP3, because MP3 inside MP4 plays unreliably on phones and social platforms.
  I cross-correlated all three against the source: offset 0 samples.

## Transcript: what I heard and what to check
The poem was transcribed with faster-whisper and cross-checked with a second model. Where the two disagreed or made no sense, I chose:

| Heard by the models | Used |
|---|---|
| "averted to arrive in just one minute thirty" / "the verdict derives" | "the verdict arrived in just one minute thirty" |
| "I chilled to my spammers, sent" / "I'll chill to my spymor" | "a chill to my spine was sent" |
| "the ill woman jury" | "the all-woman jury" |
| "some impregnant woman" / "some un-pregnant woman" | "some pregnant woman" |
| "if you can't raise a child" | "if he can't raise a child" (both models scored it slightly higher) |

**Please check "5-8-10".** I read it as a verse, 5:8–10, after the line about the good book. 1 Timothy 5:8 is about a man who does not provide
for his household, which fits, but that is my interpretation. The tablet in S10 shows "5:8" and the subtitles say "5:8-10".
If the poem means something else, both are quick to change.

## Timing
- **39 scenes**, all hard cuts, timed to the words (`config/film.json`). The mean shot is 2.3 s; the shortest is 1.0 s (S05, the cuffs) and the longest 4.67 s (S39).
- The last words end at 86.3 s. The handprint holds and runs until the sound stops.

## Measured checks on the final render
| Check | Result |
|---|---|
| Motion (every frame against the one before) | Every scene moves; the longest still run is 3 frames (S02) |
| Mixed frame rates | Camera on ones, drawings on twos, some passages held on threes and fours |
| Edge scan (every frame, outer 3 px against the band inside) | Two short flags, 16.96–17.04 s and 34.38 s. Both are dark artwork (the floor under the book, the tunnel), not unpainted strips. |
| Flash screen (whole-frame luminance, counted the WCAG 2.3.1 way) | The busiest second has 2 general flashes (10.5 s, S06) and no second has more than 1 saturated-red flash. The limit is 3. This is a screen on frame averages, not a certified photosensitivity test. |
| Source audio | sha256 unchanged after packaging |
| Sizes | Every file is under 95 MB |

## Review passes (what was inspected and changed)
Everything here was inspected on rendered frames: contact sheets of all 39 scenes, 2 fps sheets and a sheet of both sides of every cut
(`qa/`), frame-by-frame strips of the fast moves, and full-resolution stills.

1. **Scene by scene, before the first preview.** Among others: a judge and gavel out of frame, a stopwatch that hid its own reading, clapping
   arms that crossed, blood that looked like a glove, a duplicate Adam among the fathers.
2. **First full preview.** The opening faded up from black; it now starts lit. The hand at the end reached the lens
   too small and too late; it now fills the frame. Eve's hands rose too fast to read. The falling walls dropped in three frames. The handprint had
   its thumb on the wrong side for the hand that made it. Adam's shadow in S02 had a face. The judge's scroll looked like a gift box.
3. **First final render.** Upper arms looked stuck onto the chest in S02, S07, S19, S28, S31, S32 and S34. Sleeves now run into the shoulder, and Adam's
   raised arm in S32 was redrawn. Stray lines in S28 became proper wail marks. The subtitles were enlarged for phones. Then the whole film was rendered again.

## Handling of the subject
- The poem speaks of castration and blood. Castration is shown as shears, a stem and two cherries. Blood is flat red ink. Nothing graphic is drawn.
- The film stages the poem's words and its twist. It adds no message, caption or slogan of its own.

## Style: inspired by, not taken from
- No reference file was supplied, so nothing about *Across the Spider-Verse* was measured. What I drew on is general knowledge and one web search, listed in `analysis/style_notes.md`.
- No character, suit, logo, web, footage, music or dialogue from the films is used. The cast is new.
- Strictly 2D: no 3D model, Blender, WebGL, Three.js or 3D camera, and nothing photographic or generated by an image model.
- No paid service or API was used. The tools are Node, Skia (`@napi-rs/canvas`), ffmpeg, faster-whisper running locally, and free fonts.

## Known limits
- Figures are jointed drawings with redrawn heads, hands and mouths, not full hand-drawn animation of every line.
- Mouths follow the loudness of the recording, not individual sounds.
- Fitting the film under 95 MB costs some of the fine paper grain, most in the watercolour shot (S07, about 13.8 s). I compared full-resolution crops there and on the gavel hit (30.0 s): lines, dots and colours hold.
- The first frame is a misprinted title that snaps into register. If a platform uses frame one as the cover, use `CRIME_Thumbnail.png` instead.
