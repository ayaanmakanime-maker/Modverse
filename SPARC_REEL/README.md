# SPARC — Engineer the Future

A 74.5 s, 1080×1920, 30 fps Instagram reel for SPARC (Smart Process Automation & Research Club, NMIMS MPSTME). It is built by a reusable 20-stage pipeline driven by one config file.

## Deliverables (`output/`)

| File | What |
|---|---|
| `SPARC_PURPLE_FINAL.mp4` | Final reel with subtitles burned in (H.264 High, yuv420p, BT.709 + AAC 320k 48 kHz) |
| `SPARC_NO_SUBTITLES.mp4` | Same reel without subtitles (watermark kept) |
| `SPARC_COVER.png` | Reel cover: "ENGINEER THE FUTURE" / "THE AUTOMATION CLUB OF MPSTME" |
| `SPARC_LOGO_TRANSPARENT.png`, `SPARC_LOGO_SYMBOL.png` | Official logo with the background removed (full lock-up / symbol only) |
| `SPARC_VOICEOVER.wav` | Narration alone (48 kHz / 24-bit) |
| `SPARC_AUDIO_MASTER.wav` | Full mix: voice + original score + SFX, −14 LUFS / ≤ −1 dBTP |
| `SPARC_SUBTITLES.srt` | Phrase-level subtitles, every spoken line |
| `SPARC_INSTAGRAM_CAPTION.md` | Caption, hashtags, 3 alternative hooks |

## Reports (`reports/`)

- `QC_REPORT.md`: technical QC, self-evaluation and revision passes. Data is in `qc.json`, `audio_qc.json`, `subtitles_qc.json` and `slideshow_risk.json`.
- `REPO_INTEGRATION.md`: what OpenFilm, OpenMontage and MoneyPrinterTurbo were actually used for.
- `MEDIA_MANIFEST.md`: every asset and its licence, plus every stock candidate found and why it was rejected (`media_manifest.json`).
- `sfx_cues.json`: the sound-design cue sheet.
- `voice_asr.json`: ASR check of the narration.
- `logo/`: logo processing fidelity report.

## Layout

```
configuration/   sparc.yaml (central config), scenes.yaml (scene cuts + sync marks as narration word anchors)
scenes/          Remotion + three.js scenes (sparc/S1S2_Room.tsx … S7_Cta.tsx), timeline.json
scripts/         stageNN_*.py, render.ts, adapters/ (MoneyPrinterTurbo, OpenMontage), audio/ (synth SFX)
storyboard/      storyboard.md, shot_plan.json, scene_timeline.md
voiceover/       SPARC_VOICEOVER.wav, words.json (word timings), beats.json
subtitles/       .srt, .vtt, styled .ass
assets/          branding/, fonts/ (OFL), music/ (score + stems), sound_effects/
project_files/   openfilm/film.html (final compositing timeline)
repositories/    pinned clones (git-ignored; stage 01 recreates them)
```

## Re-render

```bash
./run_pipeline.sh            # all 20 stages
./run_pipeline.sh 9 17       # picture → score → mix → subtitles → watermark → assembly → cover → QC
```

- **Change the words:** edit `voice.beats` in `configuration/sparc.yaml`, then run stages 6–17. Scene timings follow the new narration automatically, through the word anchors in `scenes.yaml`.
- **Change a scene:** edit `scenes/sparc/S*.tsx`, then preview with `npx tsx scripts/render.ts stills <frames> --scale 0.5 --out cache/stills` and run stages 9 and 14–17.
- **Change the mix:** edit `audio:` in the config (`music_gain_db`, `duck_db`, `target_lufs`), then run stages 11 and 14–17.
- **Change the watermark:** edit `branding.watermark` (x, y, width, plate), then run stages 13–17.

Requirements:
- Node 22 and ffmpeg ≥ 6 with libass.
- Chromium (headless shell).
- Python 3.12 venv in `.venv`: numpy, scipy, pillow, opencv-python-headless, pyyaml, soundfile, fonttools.
- MoneyPrinterTurbo's own venv (`uv sync`) for the voice.

There is no GPU requirement; a full picture render takes about 10 minutes on 4 CPUs.
