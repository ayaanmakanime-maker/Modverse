# Nexus Commercial + reusable video production engine

This folder holds two things:

1. **A reusable, topic-independent video production engine.** It is built on Remotion, React, TypeScript, Three.js/R3F, Kokoro TTS and FFmpeg. Everything runs locally and uses no paid services.
2. **"Nexus — Work differently."** A 68-second cinematic SaaS commercial made with the engine. It is directed from a reference video's style, not copied from it.
3. **The Instagram Reel cut.** A 41-second 9:16 edit with a sharper, faster presenter voice and full sound design (synthesised SFX + ambience). See `projects/nexus-reel/REEL_NOTES.md`.

```
output/Nexus_Commercial_Final.mp4                     landscape master (1920×1080, 30 fps, H.264 + AAC, yuv420p, voice only)
output/Nexus_Reel_1080x1920.mp4                       Instagram Reel (1080×1920, 30 fps, H.264 + AAC, voice + SFX + ambience, −14 LUFS)
previews/nexus/Nexus_Preview_540p.mp4                 landscape preview
previews/nexus-reel/Nexus_Reel_Preview_540x960.mp4    reel preview
QUALITY_REPORT.md                                     QA: problems found, changes made, limitations, technical validation
```

## Quick start

```bash
npm ci                                   # Remotion, React, Three.js (pinned versions)
python3.12 -m venv .venv && .venv/bin/pip install "kokoro==0.9.4" soundfile scipy numpy faster-whisper
sudo apt-get install -y espeak-ng ffmpeg # phonemizer backend for Kokoro, and media tools

npx tsx cli/vs.ts help
npm run studio                           # Remotion Studio (interactive timeline)
```

Kokoro needs Python ≤ 3.12. The renderer uses the system Chromium headless shell (`REMOTION_BROWSER` overrides it) with `gl=angle`, so WebGL works headless.

## CLI (`vs`)

`vs` means `npx tsx cli/vs.ts` (or `npm run vs -- <command>`).

| Task | Command |
|---|---|
| Create a project from a topic | `vs new acme --topic "…" --brand Acme --duration 45 --aspect 16:9 --voice voices/cinematic-baritone.json` |
| Import a reference video | `vs import-reference path/to/ref.mp4 --name ref2` (read-only copy, measured analysis, draft `styles/ref2.json`) |
| Select a style | `vs style acme styles/ref2.json` |
| Generate narration | `vs narration acme --qa` (sentence by sentence, or as multi-sentence "takes"; cached; Whisper pronunciation check with automatic retry) |
| Sound design | `vs mix acme` (word-anchored SFX cue sheet + ambience bed + ducking → mastered mix; `render` runs it automatically when `audio.sfxCues` is set) |
| Regenerate some lines | `vs narration acme --only s03_x,s04_y --qa` |
| Change the voiceover | `vs voice acme voices/other.json` |
| Modify the duration | `vs duration acme 60` (retimes pacing; every scene retimes itself from the audio) |
| Generate a storyboard | `vs storyboard acme` → `storyboard/acme/STORYBOARD.md` + keyframe sheet |
| Render a preview | `vs preview acme` (540p). Use `--animatic` for the topic-independent timing animatic. |
| Render one scene | `vs scene nexus S06 [--full] [--narration]` (`--narration` also re-voices that scene) |
| Render the final video | `vs render nexus` (final render, then QA) |
| QA any file | `vs qa nexus --file output/Nexus_Commercial_Final.mp4` |
| Inspect frames | `vs stills nexus --frames 300,900,1500 --scale 0.5` (contact sheet) |
| Export variants | `vs export nexus --format landscape` · `--format portrait` (blocked until the landscape master passes QA; renders `nexus-reel`) |

## Engine modules

| Module | Where |
|---|---|
| Reference video analysis | `engine/analysis/analyze_reference.py` (cuts, shot rhythm, k-means palette, levels, motion energy, loudness, contact sheets, draft style JSON) and `reference-analysis/REFERENCE_ANALYSIS.md` (the completed study of this reference) |
| Style profiles | `styles/reference-style.json` (palette, typography, composition, animation, transitions, lighting, editing rhythm, camera, density, motion principles). Add more with `vs import-reference`. |
| Voiceover pipeline | `engine/voice/generate_voiceover.py` + `voices/cinematic-baritone.json` (default voice), `voices/reel-presenter.json` (social presenter). `engine/voice/audition.py` measures candidate voices (pitch, pitch movement, presence, rate, ASR). |
| Sound design | `engine/audio/sfx.py` (procedural SFX library and harmonic ambience bed) + `engine/audio/mix.py` (word-anchored cue sheet, sidechain ducking, platform loudness, true-peak limiting) |
| Formats | `src/engine/scene/format.ts` (`useFormat()`: orientation, platform safe area; scenes re-compose for 9:16 instead of cropping) |
| Audio sync | `src/engine/audio/timeline.ts`: scenes ask for *"the frame the word 'hard' is spoken"* (`useScene().w(seg, word)`) |
| Storyboard generator | `vs storyboard` (from `projects/<slug>/scenes.json` + the measured timeline), `src/engine/scene/Animatic.tsx` |
| Typography | `src/engine/typography/` (local fonts, blur-to-focus word reveals, mask reveals, count-ups) |
| Motion graphics | `src/engine/motion/` (easing library, keyframes, deterministic noise and drift) |
| Camera | `src/engine/camera/` (perspective 2.5D camera, Layer3D with depth sort and depth of field, projected overlays) |
| 3D | `src/engine/three/Stage3D.tsx` (R3F stage, custom PMREM studio environment, neutral tone mapping, studio rig) |
| Lighting | `src/engine/lighting/fields.tsx` (night and day light fields, grain, vignette, light sweeps) |
| Transitions | `src/engine/transitions/` (defocus, directional motion blur, whip, fade windows) |
| Charts | `src/engine/charts/` (line, bar, ring, path draw-on) |
| Product demo kit | `src/engine/product/kit.tsx` (icon set, avatars, toggles, checkboxes, cursor, crop marks, chips) |
| Asset management | `assets/` (fonts with OFL licences, textures, branding, audio render copies) is served as Remotion's `publicDir` and referenced by `staticFile()`. Projects declare `customAssets` in `project.json`. |
| QA pipeline | `cli/lib/qa.ts` (codec, pixel format, size, fps, duration, EBU R128 loudness, true peak, black and freeze detection, sampled contact sheets) |
| Final rendering | `cli/lib/render.ts` (bundle once, `renderMedia` H.264 CRF 16 / x264 slow / AAC 320k / yuv420p) |

### Project configuration (`projects/<slug>/project.json`)

Fields: topic, brand (name, tagline, product description, colours), audience, objective, language, voice, pacing, target duration, aspect ratio, resolution, fps, style profile, tone, audio preferences (voice only or SFX + ambience with a cue sheet, mix loudness target, lead-in, end hold), custom assets, composition id and variant, and output paths. The script (`script.json`), the scene direction (`scenes.json`) and the generated `timeline.json` sit next to it.

### Anti-template policy

The engine supplies *capabilities*, never a template film. `vs new` writes a `CREATIVE_BRIEF.md` checklist (the single idea, a metaphor native to the product, what must differ from previous projects). The animatic is only a timing tool. Each project's scenes are directed in `src/projects/<slug>/`. Nexus is built on *subtraction*: scattered light resolves into one source.

## The Nexus film

| | |
|---|---|
| Brand | `projects/nexus/BRAND_GUIDELINES.md`, `assets/branding/*.svg`, `src/projects/nexus/brand/` (2D and 3D symbol) |
| Script | `projects/nexus/FINAL_SCRIPT.md` (verbatim from the brief, with delivery direction and measured timings) |
| Storyboard and timing | `storyboard/nexus/STORYBOARD.md`, `projects/nexus/scenes.json`, `projects/nexus/timeline.json` |
| Style frames | `storyboard/nexus/style-frames/` |
| Voiceover | `audio/nexus/voiceover.wav` (48 kHz / 24-bit mono, −16 LUFS, −1.3 dBTP). Auditions are in `audio/auditions/`. |
| Scenes | `src/projects/nexus/scenes/S01…S10` |

The reference video (`reference.mp4`) is analysed locally and kept read-only. It is git-ignored so third-party footage is not redistributed.

## The Instagram Reel

`projects/nexus-reel/` is the 9:16 cut. Its notes are in `REEL_NOTES.md`; its script is a "takes" version of the same text; its sound design cue sheet is `sfx.json`. It renders the same scene components as the film through the `NexusReel` composition (`variant: "reel"`), with portrait layouts and timing derived from its own faster read.
