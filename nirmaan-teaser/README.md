# NIRMAAN ’27: The Reveal (16-second teaser)

A cinematic Instagram Reels teaser that builds suspense and then reveals the NIRMAAN ’27 identity, announcing
January 2027 without saying what the event is.

- **Format:** 1080 × 1920 (9:16), 60 fps, exactly 960 frames (16.000 s), H.264 MP4 with AAC stereo.
- **Story:** Mystery (0–4.5 s, with a slow dark opening before any text) → Build-up (4.5–7.5 s) → Surprise reveal
  on a bass impact at exactly 7.500 s (7.5–11 s) → January 2027 (11–16 s, with a long hold on the final poster).
- **Pacing:** the first cut was 10 s. It was lengthened on request so every element has time to arrive. The
  animation is designed on a "story clock" that `timeline.json`'s `storyMap` maps to real time:
  - the first 1.6 s plays about 5× slower;
  - each scene is stretched about 1.5×;
  - the half-second impact stays at 1:1, so it still hits hard.
- **Music:** an original, mysterious cinematic score in D minor, synthesised from scratch. It runs drone, dark
  strings and a celesta motif, then a heartbeat and riser, silence, the impact, the title theme and an open ending.
- **How it's made:** procedural motion graphics in Remotion (React + TypeScript), three.js / React Three Fiber,
  custom GLSL ribbons, Motion easing and springs, and FFmpeg. Every value is a function of the frame, so renders are
  deterministic.
- **Content:** no people, characters, voiceover, stock footage or AI imagery. No samples or licensed music.
- **The title is the poster's own artwork.** निर्माण is the original metallic Devanagari lettering, cut out of the
  supplied poster. It is never redrawn, and only the light around it is animated.

## Deliverables (`renders/`)

| File | What |
|---|---|
| `NIRMAAN_27_TEASER_FINAL.mp4` | The teaser: 1080×1920, 60 fps, 960 frames (16 s), H.264 + AAC 320 kb/s, faststart |
| `NIRMAAN_27_TEASER_PREVIEW.mp4` | 540×960 lightweight preview with the same audio |
| `NIRMAAN_27_TEASER_COVER.png` | The final frame, designed to work as the poster / Reels cover |
| `NIRMAAN_27_STORYBOARD.png` | 3 frames from each of the 4 scenes, pulled from the final file |

The reports are in `reports/`:

- `QA_REPORT.md`
- `ATTRIBUTION_AND_LICENSES.md`
- `validation.json`
- `audio_qc.json`
- `title_extraction.json`
- `logo_fidelity.json`
- `qa_frames/`: frames at about 2.8, 6.0, 8.0, 10.25 and 13.86 s, at full size and phone size. These are the brief's
  1, 3, 4.5, 6 and 8.5 s moments, mapped to the 16 s cut.

## Project structure

```
nirmaan-teaser/
  assets/originals/   supplied poster + official SPARC logo; official NMIMS|MPSTME, Unstop, Notion artwork (never modified)
  assets/logos/       prepared logos + the extracted title artwork
  assets/fonts/       OFL fonts (Cinzel, Sora, Montserrat, Noto Sans Devanagari)
  assets/audio/       teaser_mix.wav (mastered) + stems/
  public/             files served to Remotion (title/, logos/, fonts/, audio/)
  src/
    config/theme.ts       palette, fonts, safe zones, centre line
    config/brand.ts       ALL on-screen text, logo files, final layout positions
    config/timeline.json  frame count, scene windows and sync cues (real frames), plus storyMap (real -> story clock)
    config/timeline.ts    every animation time (T), in story frames; toStory/toReal; useStoryFrame()
    components/World.tsx         the continuous 3D world: energy source, ribbons, metallic fragments, particles, camera
    components/TitleLockup.tsx   the hero lockup built on the original title artwork
    components/                  Stage3D (canvas + bloom/vignette/FXAA), fx3d, MetallicText, Kinetic, Overlays, fonts
    scenes/Mystery.tsx  BuildUp.tsx  NirmaanReveal.tsx  JanuaryAnnouncement.tsx
    NirmaanTeaser.tsx  Root.tsx  index.ts
  scripts/
    prepare-assets.py      title extraction, logos (via logo_pipeline.py), fonts
    generate-audio.py      the synthesised score + mastering (audio/sfx.py is the sound library)
    render.ts              render CLI (stills / video)
    package-deliverables.py, validate-video.py
  renders/  reports/
```

## Setup

You need Node 20+, Python 3.11+ and FFmpeg.

```bash
npm install
python3 -m venv .venv && .venv/bin/pip install -r scripts/requirements.txt
npm run assets        # title + logos + fonts
npm run audio         # score -> assets/audio/teaser_mix.wav (and public/audio)
```

## Preview and render

```bash
npm run studio                                    # Remotion Studio, scrub with sound
npx tsx scripts/render.ts stills 150 360 480 615 959 --scale 0.5    # quick stills -> renders/stills
npm run render:preview                            # half-size picture
npm run render:final                              # full picture (concurrency 2: safe on a MacBook Air)
npm run package                                   # mux audio, preview, cover, storyboard, QA frames
npm run validate                                  # automated QA -> reports/validation.json
```

The picture is rendered muted and the mastered audio is muxed in by `package`, so the audio is never re-encoded twice.

How long a full render takes:

- **This build machine** (4 CPUs, software WebGL, concurrency 2): about 5½ minutes.
- **A MacBook Air:** expect a similar or shorter time with hardware WebGL. If WebGL misbehaves there, set
  `REMOTION_GL=swangle`.

## Making changes

- **Text:** everything is in `TEXT` in `src/config/brand.ts`. The teaser deliberately shows only the approved lines.
- **Logos:** files and sizes are in `LOGOS` (`brand.ts`), and the final-frame positions in `LAYOUT`. Logos are only
  ever scaled uniformly. To use a better official file, put it in `public/logos/` and update its `w`/`h`.
- **Timing:**
  - Animation times are in `T` (`src/config/timeline.ts`), in story frames.
  - Overall pacing is controlled by `storyMap` in `timeline.json`: pairs of [real frame, story frame]. For example,
    move a knot later to give a scene more time.
  - Audio-synced moments are in `cues` in `timeline.json`, in real frames: drone, motif, heartbeat, whoosh, riser,
    silence, impact, shimmer, resolve and echo.
  - If you move the impact, keep a knot one frame before it, so the frame before the flash stays dark.
  - After changing a cue or the map, rerun `npm run audio` so the music follows.
- **Colours and fonts:** `src/config/theme.ts`.
- **Title artwork:** `scripts/prepare-assets.py` cuts it out of `assets/originals/nirmaan27_event_poster.jpg`.
  - If the organisers have the original title file (for example a PNG or vector), save it as
    `public/title/nirmaan_title_original.png` and update `TITLE_ART` in `brand.ts`.
  - If the title art is ever missing, Noto Sans Devanagari is loaded as a typographic fallback.
- **Duration:** the composition is exactly 960 frames (`durationInFrames` in `timeline.json`). The validator fails
  if the file has any other frame count. The last `storyMap` knot must be at that frame.
