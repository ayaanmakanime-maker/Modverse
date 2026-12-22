# The Worst Crime in All of Mankind

A 90-second vertical (1080x1920, 24 fps) animated short set to the supplied recording of the poem.
A man is tried for getting a girl pregnant, by a court that takes his body as the penalty. He says "don't tell me what to do with
my body". Then the lights come on, the court turns out to be a stage set, and a pregnant woman in the back row turns to the camera.

The look is inspired by *Across the Spider-Verse* and is strictly 2D: brush ink, halftone dots, misregistered colour, comic panels,
mixed frame rates, and a different print style for each part of the poem. Only that visual language is borrowed. No Spider-Verse
character, suit, logo, footage or music is in it. No reference file was supplied, so the style comes from general knowledge and a web
search, not from measurement; `analysis/style_notes.md` says what was borrowed and lists the sources.

The audio is the supplied mp3, kept as `audio.mp3` and untouched. Nothing was trimmed, mixed or added.
The picture was rendered silent and the audio muxed on afterwards.

## Deliverables (`deliverables/`)
| File | What it is |
|---|---|
| `CRIME_Final.mp4` | 1080x1920, 24 fps, H.264, AAC from the original audio, no watermark, no subtitles |
| `CRIME_Subtitled.mp4` | The same film with the poem burned in as subtitles (Bangers, lower third) |
| `CRIME_OriginalAudio_Master.mkv` | The same picture with the original MP3 stream copied in unchanged |
| `CRIME_Preview.mp4` | 540x960 preview |
| `CRIME_Thumbnail.png` | A full-resolution frame from the film |
| `CRIME_Storyboard.md` | All 39 scenes: timing, words, action, a still from the final render |
| `CRIME_Subtitles.srt` | The poem as subtitles, every word kept |
| `CRIME_Source_Code.zip` | This project's source, scripts, config and analysis |
| `Quality_Report.md` | Specs, checks, what was found and fixed, open questions |
| `probe.json` | ffprobe of every video deliverable and the audio-identity checks |

QA contact sheets made from the final render are in `qa/`; character sheets are in `storyboard/character_sheets/`.

## The cast
The poem names nobody. "Adam" and "Eve" are working names in the source code; they never appear on screen.

| | Design |
|---|---|
| **Adam** (the accused) | Dark quiff with violet lights, stubble, saffron hoodie over a white tee |
| **Eve** (the woman at the back) | Long dark hair, saffron cardigan over a pale top, pregnant |
| **The judge** | Powdered wig, red lips and collar, black robe, gold earrings |
| **The law girlies** | Three lawyers in crimson, violet and teal suits |
| **The jury** | Twelve women, each with her own face, hair and clothes |
| **The brothers** | Four big men in gym vests |
| **The girl, the kid, the wife** | A dark bob and pink dress; the child with the crayon drawing; an afro, sunglasses and a pool ring |

Saffron belongs to Adam and Eve only. Red belongs to the court until the last shots, when it is on Eve's hands.

## How it is made
Everything on screen is drawn by code, frame by frame, on a 2D canvas (`@napi-rs/canvas`, Skia). There are no 3D models, no
Blender, no WebGL, no 3D camera and no images from elsewhere. Depth comes only from overlapping flat layers moving at
different rates, drawn perspective, light and shadow.

- `src/draw/ink.ts` is the print kit: tapered brush ink with line boil, off-register fills, halftone ramps, frame-wide tone,
  hatching, bursts, watercolour washes, splats, drips and lettering.
- `src/draw/people.ts` and `src/draw/figure.ts` draw the people: heads that turn, eyes, mouths, hair, clothes, hands in six
  poses, busts and full figures. `src/draw/cast.ts` holds the designs.
- `src/scenes/act1.ts` … `act4.ts` are the 39 scenes. Each is a function of time, and its cues are word timings from the audio
  (`config/film.json`). `base.ts` holds the 2D multiplane camera and the frame-rate rules; `sets.ts` the sets.
- `src/render/frame.ts` is the print post-process: colour plates that split towards the frame edges, whole-plate slips and sliced
  glitches on hits, paper tooth, grain. `render.ts` drives four workers and joins their segments by stream copy.
- `scripts/` holds the audio analysis, the timeline builder, the subtitles, packaging and the QA scans.

## Rebuild
```bash
npm install
npm run preview                  # 540x960 silent preview -> renders/preview_silent.mp4
npm run final                    # 1080x1920 silent render -> renders/final/crime_silent.mp4
npm run package                  # mux, subtitles, thumbnail, storyboard, checks -> deliverables/
sh scripts/sheet.sh 3 0.3 S01,S02 S37    # contact sheets of chosen scenes -> renders/
npx tsx src/render/render.ts times --t 69.4,82.6 --cols 2 --scale 0.5 --out renders/stills.png
```
You need Node 20+, ffmpeg built with libx264 and libass, and Python 3 (the audio analysis also needs faster-whisper and numpy;
the QA scripts need Pillow and numpy).

## Sources and licences
- The recording is the client's mp3; its sha256 is in `analysis/audio.sha256`.
- Fonts: Bangers and Anton (SIL Open Font License), Permanent Marker and Special Elite (Apache License 2.0). Licence texts are in `assets/fonts/`.
