# FLEX RAJA — Episode 01: अपनी मैयत में प्लस वन

A 56-second vertical Hindi reel. Strictly 2D: every frame is drawn as paint and ink shapes on a flat canvas (TypeScript + Skia). There is no 3D, no stock footage, no AI-generated picture and no browser recording in it.

**Finished film:** `output/FLEX_RAJA_Ep01_1080x1920_24fps.mp4` — 1080×1920, 24 fps, 1344 frames, H.264 yuv420p + AAC, faststart. Composition name: `Flex01`.

## Render it again

```bash
npm install
npm run cues       # chosen voice takes -> dry WAVs + data/ep01.cues.json (timing, lips, captions, effects)
npm run mix        # voices + effects + rooms + drums -> audio/mix/ep01_mix.wav
npm run preview    # half-size picture, about 2 minutes on 4 cores
npm run render     # full-size silent picture, about 4 minutes on 4 cores
npm run package    # two-pass encode with sound (about 2 minutes), ffprobe check, .srt
npm run check      # types, timeline gaps, black or frozen frames, flashes, words, audio offset
npx tsx src/render/render.ts still --f 672 --scale 1 --out renders/f672.png    # one frame
```

Python tools need a virtual environment at `.venv` (`numpy scipy soundfile pillow`; plus `chatterbox-tts faster-whisper praat-parselmouth` only if you record or judge new takes) and `ffmpeg`.

## The voices are synthetic

All Hindi lines are computer speech, not actors. They were made with Chatterbox Multilingual (MIT licence), speaking from reference voices that were themselves built from Kokoro-82M (Apache 2.0) and reshaped. No real person was recorded or copied.

**To use real actors:** record a line, save it over `audio/ep01/<cue>.wav` (48 kHz mono, same length or shorter), then run `npm run mix`, `npm run render`, `npm run package`. If the new reading has a different rhythm, edit that cue's `visemes` and `env` in `data/ep01.cues.json`, which drive the mouth. Do not run `npm run cues` afterwards: it rebuilds the synthetic lines.

**If only the sound changes** (an effect or a level): `npm run mix`, then `.venv/bin/python scripts/package.py --sound`. It keeps the finished picture and takes seconds.

## Where things are

| Path | What |
|---|---|
| `script/Flex_Raja.md` | your script, all seven episodes |
| `data/ep01.script.json` | editable cue sheet: takes, frames, captions, directions, effects |
| `data/ep01.cues.json` | generated from it, read by picture and sound |
| `src/cast`, `src/props`, `src/sets`, `src/fx/portal.ts` | shared for later episodes: characters, props, places, the photo-jump effect |
| `src/episodes/ep01/part1.ts … part5.ts` | the 30 shots |
| `scripts/sound/sfx.py` | all 45 sound effects, synthesised |
| `audio/ep01/`, `output/stems/` | dry voices; lossless stems (voice, effects, ambience, drums) |
| `storyboard/` | turnarounds, expressions, sets, thumbnail sheet |
| `docs/QUALITY_REPORT.md` | what was checked, and what is not perfect |
