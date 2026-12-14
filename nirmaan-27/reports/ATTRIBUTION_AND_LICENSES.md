# NIRMAAN ’27 reel — attribution and licences

## What is in the picture

| Element | Source | Status |
|---|---|---|
| NMIMS \| MPSTME lockup (reveal, CTA, cover) | Official vector artwork from page 1 of MPSTME's own 2025-26 placement brochure (`assets/originals/mpstme_placement_brochure_2025-26.pdf`, from engineering.nmims.edu), rendered at 600 dpi (`assets/originals/nmims_mpstme_lockup_official.png`). It is shown full colour on a white rounded plate, the same way NMIMS presents it on its own dark brochure covers. It is not recoloured or redrawn, only scaled. It replaced the poster crop, which was ~180 px wide, blurry and carried orange bleed from the poster gradient. | Belongs to SVKM's NMIMS; used to identify the host institution. |
| SPARC (white), SheBuilds, Unstop, Notion (+ "Documentation Partner"), Dr. Rashel, I-Foc logos | Cut from the supplied event poster (`assets/originals/nirmaan27_event_poster.jpg`) by `scripts/prepare-assets.py`. The background is removed and the image upscaled 2× (Lanczos); a recomposite-error check is kept per logo in `reports/logo_fidelity.json`. Shapes, colours and proportions are not redrawn. | Supplied by the organisers. The logos belong to their owners and appear only to identify the organiser, the institution and the event partners. |
| SPARC official logo | `assets/originals/sparc_logo_official.jpg`, as supplied (white page keyed out only) | Supplied by SPARC. In the reel the poster's white variant is used on dark backgrounds. |
| निर्माण, all typography | Set live in Chromium (HarfBuzz shaping) with the fonts below | — |
| 3D scenes, particles, ribbons, backdrops, icons' placement | Written for this project (three.js / GLSL / React) | Original |
| Line icons | Lucide (`lucide-react`) | ISC |
| QR code | Generated at render time from the registration URL with `qrcode` (error correction M) | MIT library; the code itself is data |

The reel contains no stock footage, stock photos, AI-generated images or video, people, faces, avatars or mascots, and
no watermark.

## Fonts (all SIL Open Font License 1.1, via @fontsource)

| Font | Use |
|---|---|
| Tiro Devanagari Hindi | निर्माण wordmark |
| Noto Serif Devanagari | Devanagari fallback |
| Cinzel | NIRMAAN ’27, tagline, ’27 |
| Inter | Headlines, body, cards |
| JetBrains Mono | Small technical labels |

The OFL allows embedding the fonts in a video. The font files are redistributed in `public/fonts` and `assets/fonts`
under the same licence.

## Audio

| Element | Source | Licence / note |
|---|---|---|
| Score | `scripts/audio/score.py`: an original composition (A minor, 120 BPM) synthesised from oscillators and noise. No samples, loops or third-party music. | Original work made for this reel |
| Sound effects | `scripts/audio/sfx.py`: synthesised whooshes, impacts, risers, shimmers, ticks. Cue sheet: `reports/sfx_cues.json` | Original |
| Voice-over | Microsoft Edge "Read Aloud" neural TTS, voice `en-IN-NeerjaExpressiveNeural`, through the open-source `edge-tts` client. Free and keyless. No real person's voice was cloned. | **Caveat:** the service is Microsoft's online TTS. Its terms for commercial redistribution of the output are not published as an open licence. For a non-commercial student-club promotion this is normally fine. If you need certainty, replace the voice: record a human reading of the same lines into `assets/audio/vo_override/<scene>.wav` and run `generate-audio.py vo` and `mix`. |

## Software

| Package | Version | Licence |
|---|---|---|
| Remotion (`remotion`, `@remotion/cli`, `@remotion/bundler`, `@remotion/renderer`) | 4.0.548 | Remotion License: free for individuals, non-profits and companies of up to 3 employees. A university student club qualifies. Larger companies need a company licence (remotion.pro). |
| `@remotion/three` | 4.0.548 | MIT |
| three.js | 0.180.0 | MIT |
| @react-three/fiber | 9.8.2 | MIT |
| @react-three/drei | 10.7.9 | MIT |
| @react-three/postprocessing / postprocessing | 3.2.2 / 6.39.6 | MIT / Zlib. Installed; the effects are rendered with three's own `EffectComposer` instead, because these output black in headless software WebGL. |
| Motion (`motion`) | 15.0.2 | MIT. Cubic-bezier easings and spring curves. |
| GSAP | 3.15.1 | GSAP Standard "no charge" licence. A paused timeline seeked per frame drives the timeline scene. |
| lucide-react | 1.91.0 | ISC |
| qrcode | 1.5.4 | MIT |
| sharp | 0.35.6 | Apache-2.0 |
| React | 19.1.0 | MIT |
| FFmpeg | system | LGPL/GPL (used as a tool, not distributed) |
| edge-tts | 7.4.2 | LGPL-3.0 and MIT |
| faster-whisper (word timings and the intelligibility check) | 1.2.1 | MIT. Model `small.en` (MIT, OpenAI Whisper weights). |
| OpenCV (`opencv-python-headless`) | 5.1.0 | Apache-2.0. Logo inpainting and QR decoding. |
| zxing-cpp | — | Apache-2.0. Second QR decoder for the phone-size checks. |
| NumPy / SciPy / soundfile / Pillow / pyloudnorm | — | BSD / BSD / BSD-3 / MIT-CMU / MIT |
| OpenMontage (`lib/slideshow_risk.py`, read-only, from the earlier SPARC project) | — | AGPL-3.0. Run as a separate tool to score `storyboard/shot_plan.json`. None of its code is included in this project. |

No paid API, paid model or cloud GPU was used.
