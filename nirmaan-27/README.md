# NIRMAAN ’27 — Build Beyond Boundaries · Instagram reel

A 44-second, 1080×1920, 60 fps reel for NIRMAAN ’27. It is a national-level AI & Workflow Automation Hackathon by
SPARC (MPSTME, NMIMS Mumbai), in collaboration with SheBuilds.

The film is entirely procedural: React/Remotion kinetic typography, three.js scenes and GLSL shaders. There is no
stock footage and no people, and no generated or third-party imagery beyond the official logos. These come from official vector or full-resolution files where they exist (NMIMS | MPSTME,
Unstop, Notion, SPARC), and otherwise from the supplied poster. The score and every sound effect are synthesised in `scripts/audio`.

| Deliverable | File |
|---|---|
| Final reel (voice + music + SFX) | `renders/NIRMAAN_27_FINAL_1080x1920.mp4` |
| Music + SFX only (no voice) | `renders/NIRMAAN_27_MUSIC_ONLY.mp4` |
| Light preview, 540×960 | `renders/NIRMAAN_27_PREVIEW.mp4` |
| Cover | `renders/NIRMAAN_27_COVER.png` |
| Storyboard (frames pulled from the final file) | `renders/NIRMAAN_27_STORYBOARD.png` |
| Instagram caption (registration, WhatsApp, email) | `renders/NIRMAAN_27_INSTAGRAM_CAPTION.md` |
| QA report / automated validation | `reports/QA_REPORT.md`, `reports/validation.json` |
| Attribution and licences | `reports/ATTRIBUTION_AND_LICENSES.md` |

## Structure

```
nirmaan-27/
  assets/originals/   poster, official SPARC logo, official NMIMS/MPSTME, Unstop and Notion artwork (never modified)
  assets/logos/       logos built by scripts/prepare-assets.py (*_hd = sharp versions used in the reel); also copied to public/logos
  assets/fonts/       OFL fonts used (also copied to public/fonts)
  assets/audio/       voiceover.wav, mix_final.wav, mix_music_only.wav (+ regenerable intermediates)
  public/             files served to Remotion (fonts, logos)
  src/
    config/production.json   single source of truth: fps, size, scene windows, voice lines and timing
    config/event.ts          every official fact (dates, team rules, rewards, URL, contacts), verbatim
    config/theme.ts          palette, fonts, Instagram safe zones
    config/timeline.ts       scene windows + wordAt(): animation cues locked to the narration's word timings
    audio/voiceover.json     measured line placement + word timestamps (written by generate-audio.py)
    animations/              easing (Motion cubic-bezier/springs), interpolation helpers, seekable GSAP timelines
    components/              Stage3D (ThreeCanvas + post-processing), fx3d, Chip, FlowBackdrop, Kinetic type,
                             MetallicText, Overlays (logos, QR, flares, waves, SPARC badge), fonts
    scenes/                  Hook, EventReveal, Hackathon, Challenge, Rewards, Timeline, Eligibility,
                             CallToAction, Cover
    NirmaanReel.tsx, Root.tsx, index.ts
  scripts/
    prepare-assets.py        logos (official vectors, poster cut-outs + fidelity check, sharp versions), font copy
    generate-audio.py        vo | music | sfx | mix | all
    audio/sfx.py, score.py   synthesised SFX library and the original score
    render.ts                Remotion renderer CLI (stills / video)
    package-deliverables.py  mux, preview, cover, storyboard
    validate-video.py        automated QA (format, frames, CFR, loudness, black frames, QR decode)
  storyboard/shot_plan.json  shot intents (scored with OpenMontage's slideshow-risk heuristic)
  renders/                   deliverables
  reports/                   QA, validation, audio, voice-fit, logo-fidelity, SFX cue sheet, licences
```

## Setup

```bash
npm install
python3 -m venv .venv && .venv/bin/pip install -r scripts/requirements.txt
```

Rendering uses Remotion's headless Chromium with software WebGL (`--gl=angle`). It needs no GPU.
`scripts/render.ts` picks `REMOTION_BROWSER` if it is set (or the container's preinstalled headless shell);
otherwise Remotion downloads its own browser. Set `REMOTION_GL` to change the GL backend (for example `REMOTION_GL=angle-egl`).

## Run

```bash
npm run studio                 # Remotion Studio: "NirmaanReel" + one "Scene-<Name>" composition per scene + "Cover"
npm run audio                  # voice-over (edge-tts) -> fit check -> score -> SFX -> mixes (-14 LUFS, <= -1 dBTP)
npm run stills -- 0-2639/120 --scale 0.5          # spot-check stills of the whole reel
npm run stills -- 0 120 --comp Scene-Rewards      # one scene on its own
npm run render:final           # 2640 frames, CRF 12, concurrency 2 (MacBook Air friendly; ~1 s/frame on 4 cores)
npm run package                # mux FINAL + MUSIC_ONLY, PREVIEW, COVER, STORYBOARD
npm run validate               # automated QA; exits non-zero on any failure
```

On a MacBook Air keep `--concurrency 2` (the default). Raise it on a machine with more cores
(`npx tsx scripts/render.ts video renders/parts/picture_full.mp4 --concurrency 4`). For a quick look at a single scene,
render a range: `--range 1200-1499`.

## Changing things

- **Dates, rules, rewards, link, contacts:** edit `src/config/event.ts`. Every on-screen fact, and the QR code, is
  read from it. The caption is a separate text file: update it by hand.
- **Voice-over wording or voice:** edit `voice.lines` in `src/config/production.json`. `text` is the meaning, and
  `say` is an optional pronunciation spelling. You can also change the `voice`, the `rate` or a line's `offset`. Then run
  `.venv/bin/python scripts/generate-audio.py all`.
  - The script measures each line with ffprobe. If a line is too long for its scene, it raises the rate up to
    `max_rate`; if the line still doesn't fit, the script stops.
  - It never lets two lines overlap.
  - It re-transcribes each line to write the word timings that the animation cues follow.
  - To use a recorded human voice, drop `assets/audio/vo_override/<scene>.wav` files in place and run `vo` again.
- **Colours and fonts:** edit `src/config/theme.ts`. The palette is the brief's: #10091F, #321273, #773AFF, #FF874F,
  #FFE0A3, #F8F5FF.
- **Logos:** replace the PNGs in `public/logos` (keep the names), or improve the source and run
  `npm run assets`. Sizes are listed in `LOGOS` in `src/config/event.ts`. Logos are only ever scaled, never redrawn or
  recoloured.
- **Scene timing:** edit `scenes` in `production.json`. The total must stay 2640 frames. Every scene's animations are
  relative to its own start, so the scenes stay independent.
- **Music balance / loudness:** edit `MIX` in `scripts/generate-audio.py` (duck depth, music/SFX level, targets).

## Determinism

Everything is a pure function of the Remotion frame. That covers camera keys, shader time uniforms, particle drift
(seeded), the GSAP timeline (paused and seeked) and the Motion springs (sampled analytically). Nothing uses the wall
clock, `requestAnimationFrame` or CSS transitions. The R3F canvas is advanced exactly once per frame by
`@remotion/three`.
