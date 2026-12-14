# NIRMAAN ’27: The Reveal. Assets, attribution and licences

## Picture

| Element | Source | Status |
|---|---|---|
| **निर्माण title artwork** (the hero) | The poster's **original** metallic Devanagari title, cut out of `assets/originals/nirmaan27_event_poster.jpg` by `scripts/prepare-assets.py`. The process is: 2× Lanczos, background inpainted from the surrounding poster pixels, difference matting, and colour un-premultiplied. It keeps its own champagne-lavender gradient, bevel and shading. Orange/yellow background leaks at the bevel edges and tiny islands are removed. The lettering is never redrawn, re-shaped or recoloured; only the light around and across it (burst, reveal mask, bloom, specular sweep) is animated. Re-composite check: mean error 2.0/255, p99 25.7/255 (`reports/title_extraction.json`). | Supplied by the organisers. |
| ’27, NIRMAAN ’27, BUILD BEYOND BOUNDARIES | Set live in Cinzel (the poster's tagline is in a classical inscriptional serif of this kind). | Font licence below |
| NMIMS \| MPSTME lockup | Official vector artwork from page 1 of MPSTME's own 2025-26 placement brochure (from engineering.nmims.edu), rendered at 600 dpi. Shown full colour on a white rounded plate, as NMIMS does on its own dark covers. Only scaled. | Belongs to SVKM's NMIMS. Identifies the host institution. |
| SPARC logo | White treatment (as on the poster) built from the official full-resolution art `assets/originals/sparc_logo_official.jpg`. The page is keyed out; the shapes are the official ones. | Supplied by SPARC (organiser). |
| SheBuilds logo | The poster cut-out, upscaled 3× (premultiplied Lanczos) with tightened alpha edges. SheBuilds' own site only serves a 124 px file, smaller than the poster's copy. | Supplied by the organisers. Collaborator. |
| Unstop logo | Official vector from Unstop's CDN (`unstop-logo.svg`), shown reversed as on the poster. | Unstop's trademark. Partner. |
| Notion logo | Official notion.com files (`new-lockup.svg` wordmark in white + `block-sticker.svg` cube). | Notion's trademark. Partner. |
| Dr. Rashel, i-FOC logos | Poster cut-outs, upscaled 3× with tightened alpha edges. No official high-resolution source was found. i-FOC's tiny tagline stays soft because the poster has too few pixels for it. | Supplied by the organisers. Partners. |
| 3D ribbons, metallic fragments, energy source, particles, light effects | Written for this project: three.js / React Three Fiber / custom GLSL (`src/components/World.tsx`), CSS light effects (`TitleLockup.tsx`, `scenes/`). | Original |

All logos come from `scripts/logo_pipeline.py`, the same pipeline as the NIRMAAN ’27 reel. Its fidelity report is
`reports/logo_fidelity.json`.

The teaser contains:

- no people, characters, avatars, mascots or voiceover
- no stock footage or stock photos
- no AI-generated images or video
- no watermark

## Fonts (SIL Open Font License 1.1, via @fontsource)

| Font | Use |
|---|---|
| Sora | SOMETHING BIG / IS COMING., COMING THIS / JANUARY / 2027 |
| Montserrat | SPARC PRESENTS |
| Cinzel | ’27, NIRMAAN ’27, BUILD BEYOND BOUNDARIES |
| Noto Sans Devanagari | Loaded only as a fallback; the title uses the original artwork |

The OFL allows embedding the fonts in a video. The font files are redistributed in `public/fonts` and `assets/fonts`
under the same licence.

## Audio

| Element | Source | Licence |
|---|---|---|
| Whole score (music + sound design) | `scripts/generate-audio.py` + `scripts/audio/sfx.py` | Original work made for this teaser |

The score is an original piece in D minor about something being built. Every element is synthesised from
oscillators and noise in numpy/scipy:

- the opening sub breath and glassy whisper, the reversed ring and the anvil / steel-plate strike (inharmonic plate
  modes)
- the struck-steel-beam motif (free-free bar partials; D A F E | D A B♭ A, written for this teaser), pencil and
  compass strokes, and distant pile-driving
- the construction groove: steel notes on a rising D minor scale, drums, clamps, hydraulic hiss and a climbing bass
- a Shepard-Risset glissando, and the tape-stop
- the impact with its low D "braam", the struck structure chord, the metallic shimmer, and a choir (sawtooth voices
  through the formants of the vowel "a")
- the title theme on a soft piano-like tone, the strings' B♭maj9 → Dsus2, and the final anvil echo

There are no samples, loops, commercial music or voices. Mastering was done with FFmpeg: a static gain to
−14 LUFS (EBU R128) plus a true-peak limiter.

If you want to use a specific commercial track instead, add it in Instagram's own audio picker, which licenses
it for the platform. Do not burn it into this file.

## Software

| Package | Licence |
|---|---|
| Remotion (`remotion`, `@remotion/*`) | Remotion License: free for individuals, non-profits and companies with up to 3 employees. A student club qualifies; larger organisations need a company licence. |
| three.js | MIT |
| @react-three/fiber, @react-three/drei | MIT |
| Motion (motiondivision/motion) | MIT |
| GSAP | Standard "no charge" GSAP licence. It is installed with the shared toolkit (`src/animations/gsap.ts`), but the teaser itself is animated with `useCurrentFrame`, pure interpolation helpers (`src/animations/interp.ts`) and Motion easing curves and springs. |
| React | MIT |
| sharp (librsvg) | Apache-2.0 |
| FFmpeg | LGPL/GPL (used as a tool) |
| numpy, scipy, soundfile, Pillow, OpenCV, pyloudnorm | BSD / MIT / HPND / Apache-2.0 |

No paid APIs or services were used.
