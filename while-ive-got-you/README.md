# While I've Got You

A 101-second vertical (1080x1920, 24 fps) animated short set to the supplied recording `While_Ive_Got_You.mp3`.
Three years after his dad dies, Sam gets a phone call from him in the lighting aisle of a DIY shop. They have about a minute.
Then the line goes dead. On the drive home he pulls over and rings his little brother, Robbie, for the first time in six months.

It is made in the *type* of the supplied reference `Afterlife_Mobile.mp4`: flat 2D vector animation with thick navy ink, flat fills
with one hard cel shade, chibi characters with big shiny eyes and hatched blush, limited animation on twos, a hard cut every few
seconds, gradient night skies and one small recurring motif. The characters, story and every drawing are new. Nothing from the
reference (footage, characters or audio) is used. What was measured in the reference is in `analysis/reference_style.md`.

The audio is the supplied `audio.mp3` (a copy of `While_Ive_Got_You.mp3`), untouched. No edits, voiceover, music or effects were
added. The picture was rendered silent and the audio muxed on afterwards. The master MKV carries the original MP3 stream byte for byte.

## Deliverables (`deliverables/`)
| File | What it is |
|---|---|
| `WIGY_Final.mp4` | 1080x1920, 24 fps, H.264 High, AAC from the original audio, no watermark, no subtitles |
| `WIGY_OriginalAudio_Master.mkv` | The same picture with the original MP3 stream copied in unchanged |
| `WIGY_Subtitled.mp4` | The final with the narration burned in: Fredoka SemiBold, white with a navy outline, lower third |
| `WIGY_Preview.mp4` | 540x960 preview of the final cut |
| `WIGY_Thumbnail.png` | A full-resolution frame from the film (S20, "while I've got you, son") |
| `WIGY_Storyboard.md` | All 36 scenes: timing, words, action, a still from the final render |
| `WIGY_Subtitles.srt` | The narration as subtitles, every word kept, profanity included, British spelling |
| `WIGY_Source_Code.zip` | This project's source, scripts, config and analysis |
| `Quality_Report.md` | Specs, checks, methods, what matches the reference and what doesn't |
| `probe.json` | ffprobe of every video deliverable and the audio-identity checks |

Character sheets are in `storyboard/character_sheets/`. QA contact sheets made from the delivered MP4 are in `qa/`.

## The cast
| | Design |
|---|---|
| **Sam** (the son, "you") | Curly brown hair, mustard jacket over a cream tee, charcoal trousers, white trainers with red soles |
| **Dad** | Bald with grey side hair, round glasses, grey moustache, green cardigan over a pale-blue shirt, tan trousers |
| **Young Dad** | Dark parted hair and moustache, orange aircraft-engineer overalls |
| **Robbie** (the little brother) | Rust beanie with a cream band and pompom, sandy hair, freckles, purple hoodie |

The recurring motif is a white paper aeroplane: Dad repaired aeroplanes for 30 years.

## How it is made
Everything on screen is drawn by code, frame by frame, on a 2D canvas (`@napi-rs/canvas`, Skia). There are no 3D models, no
Blender, no WebGL, no 3D camera and no images from elsewhere. Depth comes only from overlapping flat layers moving at different
parallax rates, drawn perspective (the aisle), cast shadows and glows.

- `src/draw/flat.ts` is the drawing kit: ink outlines (`#15152b`) with round joins, flat fills, one hard-edged cel shade per form,
  smooth Catmull-Rom shapes, gradients, glows, star dots and four-point sparkles, hatched blush and hand-lettered text.
- `src/characters/rig.ts` builds a chibi character from a design and a pose. Arms use two-bone IK with an elbow preference,
  the head turns, tilts and nods, and the face has 7 eye shapes, 6 brows and 10 mouths. Mouths follow the narration's
  loudness inside each character's quoted lines. `cast.ts` holds the four designs.
- `src/props/props.ts` and `src/sets/sets.ts` hold the props (phones, bulbs, the rotary phone and its curly cord, the CRT, the
  keyboard, the calendar, the airliner, the car) and the sets (the shop wall and aisle, Dad's sky, his front room and study,
  Sam's flat, the hangar, the night road, the car, Robbie's kitchen and the hall).
- `src/scenes/act1.ts` … `act4.ts` are the 36 scenes. Each scene is a function of time; its cue times come from the word
  timings of the audio (`config/film.json`). `base.ts` holds the multiplane camera and puts every scene, camera included,
  on twos (12 drawings a second). `kit.ts` holds the shared shot helpers.
- `src/render/` composites each frame with its grade, vignette and 12 Hz grain. `render.ts` drives four workers, each
  piping raw frames to its own x264 segment, then joins the segments by stream copy. `sheets.ts` draws the character sheets.
- `scripts/analyse_audio.py` does the audio analysis (Whisper word timings, loudness envelope, pauses, waveform) and
  `scripts/make_config.py` builds the timeline. `scripts/subtitles.py` builds the subtitles, `scripts/package.py` muxes and
  verifies, `scripts/qa_sheets.py` makes the contact sheets and `scripts/edge_scan.py` checks the frame edges.

## Rebuild
```bash
npm install                      # @napi-rs/canvas, tsx, typescript, the fonts
npm run sheets                   # character sheets -> storyboard/character_sheets/
npm run preview                  # 540x960 silent preview -> renders/preview_silent.mp4 (~40 s on 4 cores)
npm run final                    # 1080x1920 silent master -> renders/final/wigy_silent.mp4 (~3 min on 4 cores)
npm run package                  # mux, subtitles, thumbnail, storyboard, checks -> deliverables/ (~7 min)
npx tsx src/render/render.ts still --t 12.5,63.0 --scale 0.5 --dir renders/stills   # stills at chosen times
npx tsx src/render/render.ts around                                                  # both sides of every cut
```
You need Node 20+, ffmpeg built with libx264 and libass, and Python 3 (the audio analysis also needs faster-whisper and
numpy; the QA sheets need Pillow). The Fredoka TTF that libass uses is in `assets/fonts/ttf/`; it was converted from the OFL web font.

## Sources and licences
- The recording is the client's `While_Ive_Got_You.mp3`, kept as `audio.mp3`; its sha256 is in `analysis/audio.sha256`.
- The fonts are Fredoka and Patrick Hand, under the SIL Open Font License (`assets/fonts/*-OFL.txt`).
- The style reference is the client's `Afterlife_Mobile.mp4`. It was studied, not used: no frame, character or sound from it is in this film.
