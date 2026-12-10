# Repository integration report

All three repositories were cloned at the pinned commits below, and their docs and licences were read. Each was run through an adapter in `scripts/adapters/` or `scripts/stage14_assemble.py`; none of their code was modified. Everything below says what each repository actually did in this production and what it did not do.

| Repository | Commit | Licence | Status |
|---|---|---|---|
| [OpenFilm](https://github.com/openfilm/OpenFilm) | `c856eb8` (2026-12-08); CLI `openfilm@0.5.4` via `npx -y openfilm@latest` | MIT | **Used**: final compositing timeline + render |
| [OpenMontage](https://github.com/OpenMontageInc/OpenMontage) | `d56b9ab` (2026-12-09) | AGPL-3.0 | **Used**: stock-footage search across its free source adapters; slideshow-risk QA |
| [MoneyPrinterTurbo](https://github.com/harry0703/MoneyPrinterTurbo) | `b70e72c` (2026-12-09) | MIT | **Used**: narration (its voice service, Edge TTS) and word boundaries |

## MoneyPrinterTurbo: voice-over

**Setup**
- Installed with `uv sync` into the repository's own venv.
- `config.toml` was created from its example. No keys: the Edge TTS voice needs none.

**What ran**
- `scripts/adapters/mpt_tts.py`, run with MoneyPrinterTurbo's interpreter.
- It calls `app.services.voice.tts()` once per narration beat (voice `en-US-BrianMultilingualNeural` at rate 0.93, slightly under its natural pace, chosen for a soothing read after a five-voice audition, see `reports/voice_auditions.json`).
- It also calls `voice.create_subtitle()`.
- The word boundaries from its `SubMaker` (154 words) drive every scene cut and sync mark (`voiceover/words.json` → `scenes/sparc/timeline.json`).

**One runtime patch**
- The environment's HTTPS proxy needs its CA bundle. `edge_tts` builds its SSL context from `certifi`, so the adapter points `certifi.where()` at that bundle before importing.
- TLS verification stays on, and no repository file is changed.

**Not used**
- MoneyPrinterTurbo's video pipeline. Its LLM script writer isn't needed because the script was supplied. Its Pexels/Pixabay footage needs API keys, which were not requested per the brief. Its MoviePy compositor isn't used because the picture is rendered in Remotion.

**Verified**
- faster-whisper ASR of every take: WER 0.00 on all 12 beats (`reports/voice_asr.json`).
- "SPARC" is spoken as "Spark", and MPSTME letter by letter, via the `say:` field.

## OpenMontage: footage search + slideshow-risk QA

**Setup**
- Installed into its own venv.

**Footage search**
- `scripts/adapters/om_footage_search.py` imports `tools.video.stock_sources` and queries every source adapter that works without a key: archive.org, Openverse, Wikimedia Commons, NASA, Library of Congress and Coverr.
- Each storyboard slot is searched, with a 25 s timeout per call and incremental results.
- It found 78 candidates. None was used; `reports/MEDIA_MANIFEST.md` gives each reason.
- 11 sources report "needs key" and were skipped as the brief requires.

**Slideshow-risk QA**
- `scripts/adapters/om_slideshow_risk.py` runs `lib/slideshow_risk.score_slideshow_risk` on `storyboard/shot_plan.json`, a 20-shot plan.
- Result: average 0.33, verdict **strong**. The one flag is repetition 2.0, "procedural_3d at 80 %", which is true: no live footage was available.
- The scorer reads the plan's metadata, not the rendered pixels. The pixels were reviewed separately (`reports/QC_REPORT.md`).

**Not used**
- OpenMontage's own composition and render pipelines.
- Its paid and keyed generators.

**Licence**
- OpenMontage is AGPL-3.0. It was run as a separate tool, nothing from it is distributed, and the reel contains no OpenMontage code or assets.

## OpenFilm: final assembly

**What ran**
- `project_files/openfilm/film.html` is the finishing timeline (1080×1920 viewport). It has three tracks:
  1. `watermark.png` (the official logo mark on its light plate) from 0 to the last frame, on the top track. It has no fades, so it cannot disappear in a transition.
  2. The Remotion picture render, full frame.
  3. The mastered mix.
- `npx -y openfilm@latest film render --out cache/render/SPARC_openfilm.mov --fps 30` renders it to a ProRes 4444 intermediate.
- From that intermediate, `stage14_assemble.py` encodes `SPARC_NO_SUBTITLES.mp4` (x264 CRF 16, High, BT.709). Burning in the styled subtitles then gives `SPARC_PURPLE_FINAL.mp4`.
- OpenFilm's own guidance is never to draw subtitles in a page, and its caption track is built from a word-timed `.vtt` inside Studio. So the styled subtitles are burned with ffmpeg/libass after the OpenFilm render. `subtitles/SPARC_SUBTITLES.vtt` is provided for anyone who wants to use them in OpenFilm Studio.

**What it caught**
- OpenFilm's `film.ready` check refused the first timeline: the master audio was 16 ms shorter than the picture.
- `stage10_music.py` and `stage11_sound.py` now take their length from the picture's frame count.

**Result of the final run** (`reports/assembly.json`)
- `film render` completed: 2236 frames, 74.533 s at 30 fps, 1080×1920, ProRes 4444, in 320 s.
- Its sound was compared with the master it was given. The difference is 41.3 dB below the master and the length differs by -0.3 ms, so OpenFilm passed the mix through unchanged. The delivery file muxes that same WAV as AAC 320k.
- `film look <final>.mp4 --full` watched every frame of the delivered reel. It flagged two "white flashes", at 1.7 s and 18.4 s. Both are the intended single accent flashes: the S1 match cut and the S3 EXECUTE hit. See `QC_REPORT.md`.
- The ffmpeg fallback path (`stage14_assemble.py --ffmpeg`) exists but **was not needed**: the deliverables came from the OpenFilm path.

## Technologies

| Area | Tools |
|---|---|
| Picture | Remotion 4.0.548 + three.js 0.180 (React Three Fiber), headless Chromium (ANGLE), x264 |
| Voice | MoneyPrinterTurbo voice service → Microsoft Edge neural TTS; ffmpeg EQ/compression; faster-whisper ASR check |
| Score and SFX | NumPy/SciPy synthesis written for this film |
| Mix and master | ffmpeg `loudnorm` (two-pass, linear) + `alimiter`, verified with `ebur128` |
| Subtitles | Own phrase segmenter → SRT / VTT / ASS; libass burn-in with Manrope Bold |
| Compositing | OpenFilm 0.5.4; ffmpeg for the delivery encode |
| QA | ffprobe, ebur128, per-frame watermark correlation, blackdetect/freezedetect, OpenMontage slideshow-risk, frame contact sheets |

**Cost: $0.** No paid API, credit, subscription or paid generator was used.
