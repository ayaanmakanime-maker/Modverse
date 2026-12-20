# You Wake Up in the Afterlife

A 110-second vertical (1080x1920, 24 fps) animated short set to the supplied poem recording, made as a traditional-looking
hand-drawn 2D film. Ari wakes up in the afterlife, tells three kind strangers his life wasn't special, and is shown otherwise.
Then he wakes up in his own bed.

The audio is the supplied `audio.mp3`, untouched: no edits, voiceover, music or effects were added. The picture was rendered
silent and the audio muxed on afterwards. The master MKV carries the original MP3 stream byte for byte.

## Deliverables (`deliverables/`)
| File | What it is |
|---|---|
| `Afterlife_Final.mp4` | 1080x1920, 24 fps, H.264 High (6.6 Mb/s), AAC 320 kb/s from the original audio, no watermark |
| `Afterlife_OriginalAudio_Master.mkv` | The same picture with the original MP3 stream copied in unchanged |
| `Afterlife_Subtitled.mp4` | The final with the poem burned in: Lora Bold, white, centred, lower third (~y 1500) |
| `Afterlife_Preview.mp4` | 540x960 preview of the final cut |
| `Afterlife_Thumbnail.png` | A full-resolution frame from the film |
| `Afterlife_Storyboard.md` | All 35 scenes: timing, words, action, a still from the final render |
| `Afterlife_Subtitles.srt` | The poem as subtitles, every word kept, profanity included |
| `Afterlife_Source_Code.zip` | This project's source, scripts, config and analysis |
| `Quality_Report.md` | Specs, checks, methods, what matches the reference and what doesn't |
| `probe.json` | ffprobe of every video deliverable and the audio-identity checks |

Character sheets are in `storyboard/character_sheets/`; QA contact sheets are in `qa/`.

## How it is made
Everything on screen is drawn by code, frame by frame, on a Skia 2D canvas (`@napi-rs/canvas`). There are no 3D models, no
WebGL, no 3D camera and no images from elsewhere.

- `src/draw/brush.ts` holds the ink and paint primitives: Catmull-Rom smoothed, tapered strokes with line boil (the jitter
  seed is the drawing number) and cel-shaded fills lit from a per-shot light direction.
- `src/draw/paint.ts` holds the background painting tools: gradients, mottled paint, paper texture, light shafts, glows
  and leaves.
- `src/characters/char2d.ts` is the 2D character construction. A head is drawn from construction lines with a faceted
  terminator, then eyes, brows, nose, mouth and hair. Limbs are built from joint angles, so a pose is a set of numbers.
  Hands are drawn in eight shapes and outfits in ten types. `cast.ts` holds the designs for Ari at five ages, Noor, Oma,
  Sela and the supporting cast.
- `src/animation/` holds the pose library, the 14 expressions, and keyframe tracks with easing. Characters move on twos
  (12 drawings a second), or on threes for quiet moments; the camera and paint layers move on ones.
- `src/scenes/act1.ts` … `act5.ts` are the 35 scenes. Each scene is a function of time; cue times come from the word
  timings of the audio (`config/afterlife.json`). `base.ts` holds the multiplane camera, so layers slide at different rates.
  `kit.ts` holds the shared shot helpers.
- `src/sets/` holds the painted locations: the hall, office, flat, park, chapel, bedroom and others.
- `src/render/` renders the frames. `frame.ts` composites a frame with its dissolve, colour grade, vignette and 12 Hz grain.
  `render.ts` drives the four render workers, each piping raw frames to its own x264 segment, then joins the segments by
  stream copy. `sheets.ts` draws the character sheets.
- `scripts/subtitles.py` builds the subtitles, `scripts/package.py` muxes and verifies, and `src/utilities/analyse_audio.py`
  does the audio analysis.

## Rebuild
```bash
npm install                      # @napi-rs/canvas, tsx, typescript
npm run sheets                   # character sheets -> storyboard/character_sheets/
npm run preview                  # 540x960 silent preview -> renders/preview_silent.mp4 (~2 min on 4 cores)
npm run final                    # 1080x1920 silent master -> renders/final/afterlife_silent.mp4 (~7 min on 4 cores)
npm run package                  # mux, subtitles, thumbnail, storyboard, checks -> deliverables/
npx tsx src/render/render.ts times --t 12.5,63.0 --scale 0.3 --out renders/check.png   # stills at chosen times
npx tsx src/render/render.ts around                                                    # both sides of every cut
```
You need Node 20+, ffmpeg built with libx264 and libass, and Python 3. The Lora Bold TTF that libass uses is in
`assets/fonts/ttf/`; it was converted from the OFL web font.

## Sources and licences
- The poem recording is the client's `audio.mp3`; its sha256 is in `analysis/audio.sha256`.
- The fonts are Lora and Caveat Brush, under the SIL Open Font License (`assets/fonts/*-OFL.txt`).
- The style reference was studied from its public cover image and three platform thumbnails only. No footage from it is
  used (see `Quality_Report.md`).
