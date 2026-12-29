# FLEX RAJA — Episode 01: अपनी मैयत में प्लस वन

An 87-second vertical Hindi reel. Strictly 2D: every frame is drawn as paint and ink shapes on a flat canvas (TypeScript + Skia). There is no 3D, no stock footage, no AI-generated picture and no browser recording in it.

**Finished film:** `output/FLEX_RAJA_Ep01_1080x1920_24fps.mp4` — 1080×1920, 24 fps, 2088 frames, H.264 yuv420p + AAC, faststart. Composition name: `Flex01`.

## Render it again

```bash
npm install
npm run cues       # chosen voice takes -> dry WAVs + data/ep01.cues.json (timing, lips, captions, effects)
npm run mix        # voices + effects + rooms + drums -> audio/mix/ep01_mix.wav
npm run preview    # half-size picture, about 2 minutes on 4 cores
npm run render     # full-size silent picture, about 5 minutes on 4 cores
npm run package    # two-pass encode with sound (about 2 minutes), ffprobe check, .srt
npm run check      # types, timeline gaps, black or frozen frames, flashes, words, audio offset
npx tsx src/render/render.ts still --f 672 --scale 1 --out renders/f672.png    # one frame
```

Python tools need a virtual environment at `.venv` (`numpy scipy soundfile pillow`; plus `faster-whisper praat-parselmouth distillmos torch` only to judge new takes) and `ffmpeg`. Recording new takes needs a second environment at `.venv-vox` (Python 3.11, `voxcpm`) and about 7 GB of free memory.

## The voices are synthetic

All Hindi lines are computer speech, not actors. They were made with VoxCPM2 (Apache 2.0). Each speaker was invented from a written description (`data/voices.json`); no real person was recorded or copied. Every line then has its own acting directions, and several takes were recorded for each.

```bash
.venv-vox/bin/python scripts/voice/act.py cast 0 1 raghu 3     # audition three invented voices for a character
.venv-vox/bin/python scripts/voice/act.py act 0 1 C09 6        # six takes of one line
.venv/bin/python scripts/voice/judge.py takes C09              # words, naturalness and pitch movement of each take
```

Then put the chosen take in `data/ep01.script.json` and run `npm run cues`.

**To use real actors:** record a line, save it over `audio/ep01/<cue>.wav` (48 kHz mono, same length or shorter), then run `npm run mix`, `npm run render`, `npm run package`. If the new reading has a different rhythm, edit that cue's `visemes` and `env` in `data/ep01.cues.json`, which drive the mouth. Do not run `npm run cues` afterwards: it rebuilds the synthetic lines.

**If only the sound changes** (an effect or a level): `npm run mix`, then `.venv/bin/python scripts/package.py --sound`. It keeps the finished picture and takes seconds.

## Where things are

| Path | What |
|---|---|
| `script/Flex_Raja.md` | your script, all seven episodes |
| `data/ep01.shots.json` | the 31 shots and how long each one lasts |
| `data/voices.json` | who the characters are, and how every line should be played |
| `data/ep01.script.json` | editable cue sheet: takes, placing, captions, directions, effects |
| `data/ep01.cues.json` | generated from it, read by picture and sound |
| `src/cast/body.ts`, `src/cast/act.ts` | the jointed bodies, and the acting system: key poses joined with anticipation, overshoot and follow-through |
| `src/cast`, `src/props`, `src/sets`, `src/fx/portal.ts` | shared for later episodes: characters, props, places, the photo-jump effect |
| `src/episodes/ep01/part1.ts … part5.ts` | the drawing of the 31 shots |
| `scripts/sound/sfx.py` | all 50 sound effects, synthesised |
| `audio/ep01/`, `output/stems/` | dry voices; lossless stems (voice, effects, ambience, drums) |
| `storyboard/` | turnarounds, expressions, sets, thumbnail sheet |
| `docs/QUALITY_REPORT.md` | what was checked, and what is not perfect |
