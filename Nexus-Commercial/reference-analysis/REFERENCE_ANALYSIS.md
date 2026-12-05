# Reference Video Analysis

**Source:** `reference.mp4` (copied read-only from the upload; never modified)
**Subject of reference:** a 69-second launch promo for a creative/marketing agency ("Halmarr"). A presenter talks to camera; kinetic typography, UI cards, a 3D globe and a desktop-monitor showcase are cut in around him. The upload's filename mentions a bathroom-shelf roundup, but the content is this agency promo.

> Nothing from the reference is reused: no branding, presenter footage, narration, music, or assets.
> What is carried forward is *craft*: the palette logic, type pairing, motion grammar, editing rhythm and composition habits.

## 1. Technical properties (ffprobe)

| Property | Value |
|---|---|
| Resolution | 736 × 414 (16:9, a web-downscaled copy of a 1080p master) |
| Frame rate | 29.97 fps (30000/1001) |
| Duration | 68.77 s, 2,061 frames |
| Video | H.264, ~514 kb/s |
| Audio | AAC stereo 44.1 kHz, ~64 kb/s |
| Integrated loudness | **−22.4 LUFS**, LRA 3.2 LU |

## 2. Method

* `ffmpeg -vf fps=2` → 138 frames in `frames/` (0.5 s interval).
* Five 6×5 contact sheets in `contact-sheets/sheet_01…05.jpg`.
* Dense sheets at 5–10 fps around four transitions (`dense_open.jpg`, `dense_type.jpg`, `dense_cut.jpg`, `dense_end.jpg`) to read motion mechanics frame by frame.
* Scene-change detection (`select='gt(scene,0.25)'`) → 32 cut points.
* Full-resolution key frames in `scenes/`.
* Palette quantisation (PIL median-cut) on representative frames, plus pixel probes of gradient regions.
* Audio: `silencedetect`, `ebur128`, a spectrogram (`audio/spectrum.png`) and a waveform.

All observations below come from those extracted images and measurements. I did not watch real-time playback; motion was read from dense frame sampling.

## 3. Structure and editing rhythm

Detected cuts (s): 2.34 · 4.30 · 7.37 · 10.51 · 12.91 · 14.65 · 16.62 · 20.39 · 26.39 · 29.03 · 30.63 · 32.97 · 35.07 · 36.54 · 37.07 · 38.07 · 38.57 · 40.27 · 41.21 · 43.28 · 45.81 · 48.78 · 49.82 · 51.55 · 54.82 · 57.29 · 59.36 · 62.03

* **Mean shot length ≈ 2.2 s**, ranging from 0.5 s (rapid monitor-screen swaps around 36–38 s) to 6 s (the dark kinetic-type cards).
* **Inside a shot, something changes every 0.4–0.9 s**: a word lands, a card slides, a chart bar grows. Shots never sit still, but each one adds only **one or two new elements at a time**.
* There are three alternating "worlds", and switching between them sets the rhythm:
  1. **Dark gradient type cards**: near-black field with a violet/orange glow and a single line of text (0–2.3 s, 26–30.6 s, 33.0–35.0 s, 55–57 s, 59.4–62.0 s, 63.4–68.8 s).
  2. **Light lavender "lab" scenes**: a white/lavender field with blueprint grid lines, a 3D globe, and white UI cards with crop-mark corners (7.4–12.9 s, 19–23 s, 49.8–51.5 s).
  3. **Presenter / environment shots**: talking head with overlaid type; the desktop monitor in a sunlit room (35–41 s).
* Pacing builds to a fast middle (monitor montage, 0.5–1 s per screen) and then slows sharply. The last 6 s are one restrained lock-up held over silence (3.7 s of silence at the end).

## 4. Colour palette (measured)

| Role | Measured value(s) | Notes |
|---|---|---|
| Base black | `#02000A`, `#040010`, `#060015` | Never pure black: always a blue/violet-tinted black. |
| Deep violet shadow | `#0B002C`, `#180031`, `#1E0042` | Mid-field of the dark cards. |
| Electric indigo bloom | `#3C00AD`, `#16005C`, `#280056` | Low, wide glow at the bottom edge. Reads as a light source below frame. |
| Magenta-violet | `#5D1287`, `#310353` | Where indigo and warm overlap. |
| Warm ember | `#671E27`, `#411606`, `#360F15` | **Signature move:** an orange-red ember in the bottom-left corner opposing the violet. It adds warmth and stops the purple looking like a default "tech gradient". |
| Lavender light field | `#F5EFFE`, `#FAF7FE`, `#E6DDF5`, `#E6D8FB` | Light scenes: near-white with a violet tint. |
| Saturated violet UI | `#B487D9`, `#A141BF`, `#7A3FE0`-ish accents | Chart fills and accents on light scenes. |
| Accent word | electric blue-violet ≈ `#4B3BFF` | Used for one word (e.g. "Clarity") to mark the payoff. |
| Type colour (dark) | lavender-white ≈ `#E9E0FF` → white | Type is rarely pure white; it picks up a lavender cast from the glow. |

**Lighting logic:** every dark frame has a single, low, off-centre light source (indigo/violet) and a second warm counter-light (ember) in the opposite lower corner. The top 40–50 % of the frame is near-black so type sits in negative space. Glows drift slowly (a few % of frame width per second) so static type cards still feel alive.

## 5. Typography

Two families, always in contrast:

1. **Geometric grotesk, light to regular weight, tight negative tracking** (≈ −0.03 to −0.05 em). Used for statements: "Introducing Halmarr", "It explains nothing", "Across a lot of tools", "GTM Funnel". Closest open match: **Manrope 300–400** (Inter for UI text).
2. **Condensed high-contrast italic serif** (a Didone/transitional italic): "Hard", "Real Time", "Dedication", "Distribution", "Sharpest way", "next great product", "Everything that's part of your". Closest open match: **Instrument Serif Italic**. Used for emotional or emphatic words, at the same size as the sans or larger.
3. **Spaced italic serif capitals** for a single dramatic word ("C L O S E", tracking ≈ +0.35 em) over a faint grid.

Rules observed:

* Scale is extreme. Opening words fill ~120 % of frame width (cropped by the frame edges), then the same line resolves to ~40 % width. Typical statement size is ~8–10 % of frame height.
* Mixed-family lockups are **stacked and offset**, not centred: "We've / *Engineered* / *one of the*" steps diagonally; "Script / **First** / *because*" overlaps with tight leading (≈ 0.8).
* A single **accent word** is set apart by colour ("Clarity" in electric indigo) or by a solid highlight block behind it ("customers" on a violet rectangle).
* Sentence case throughout. No all-caps sans. No drop shadows; legibility comes from the dark negative space and a soft bottom vignette.

## 6. Motion grammar (from the dense frame sequences)

* **Blur-to-focus word reveals.** Each word arrives with heavy Gaussian blur (~20–30 px at 1080p), drops to sharp over ~8–12 frames, and its opacity rises a little ahead of the blur. Words are staggered every ~3–5 frames (see "Across · a · lot · of · tools").
* **Directional motion blur on large moves.** The giant "Introducing" slides left at speed with horizontal smear, then the scene "pulls back" to a small, sharp, centred line. It feels like a camera truck plus a zoom-out, not a 2D slide.
* **Exit by tracking.** Lines leave by widening their letter spacing ("Across a  lot  of  tools") while blurring and fading. Words drift apart instead of fading in place.
* **Exit by defocus.** Most type cards end in a full-frame defocus to black, which hides the cut.
* **Ease profile.** Strong ease-out (expo-like) on arrivals. Long, slow settles of 0.5–1 s with ~2–3 % residual drift. No bounce, no overshoot springs.
* **Continuous micro-drift.** Held elements keep moving slowly (scale +2–4 % over the shot, slow glow movement), so nothing is fully static.
* **UI cards** enter one at a time, sliding from below or the right on a grid. Numbers count up ("20% → 34%"), chart bars grow, and crop-mark corners frame the focus card.
* **Globe** rotates slowly while avatar "+100$" chips pop in across its surface: data attached to a 3D object.
* **Monitor montage** is a locked camera on a desk in a sunlit room, where only the screen content changes at 0.5–1 s intervals. The environment provides realism and the screen carries the information.
* **Logo end card:** the CTA button appears first, small, then scales up with a soft glow behind it. Brand symbol and wordmark resolve together, then everything dims softly to the end.

## 7. Composition

* Type is set **left-aligned at a ~5–8 % margin** or **dead-centre**. It is never placed arbitrarily.
* Light scenes use a **visible blueprint grid** (thin lines at ~1/6 of frame width) to suggest precision and a design-lab feel.
* UI cards are **white, softly rounded (~10 px at 1080p), with thin violet crop-marks** at the corners instead of heavy shadows.
* Visual density is low to medium: at most 3 cards, 5–6 chips, or one statement line on screen.
* Depth comes from the glow gradient (dark) or a lavender-to-violet vertical fade (light), not from drop shadows.

## 8. Audio

* The waveform and silence detection show **continuous audio from 0 to 65.1 s** (no gaps below −35 dB except one 0.19 s gap at 63.3 s). The spectrogram shows a steady low-frequency bed under the speech, so the reference uses **music under the voice**. It then has **3.7 s of silence at the end**, during the logo hold.
* Integrated loudness is −22.4 LUFS. The voice is the presenter's own, conversational and quick (~170–190 wpm, judged from type changes per second).
* **The brief overrides the audio approach**: voice only, no music or SFX. The reference's *timing* lessons are kept: type events land on stressed words, and the logo is held over silence.

## 9. What makes it look professionally produced

1. **Restraint.** One idea per moment, a lot of negative space, and only two typefaces.
2. **A considered palette with a warm counterpoint.** The ember against violet is what makes it read as designed rather than as a default gradient.
3. **Optical motion effects.** Blur, defocus and motion smear simulate a real lens and shutter; flat opacity fades are rare.
4. **Typographic contrast.** The italic serif carries emotion and the light grotesk carries information. Words are stacked and offset like an editorial layout.
5. **Strong ease-out curves and no bounce.** Motion arrives fast and settles slowly.
6. **Credible UI content.** Cards contain real-sounding metrics, labels, deltas and buttons, not lorem ipsum.
7. **Rhythmic world-switching.** Dark type cards, light data scenes and environment shots alternate, so the eye is reset every few seconds.
8. **Motivated transitions.** Defocus-out → focus-in, giant word → pull-back, monitor screen swap. Each one hides the cut through optics or continuity.

## 10. How this informs Nexus (adaptation decisions)

| Reference trait | Nexus adaptation |
|---|---|
| Presenter shots (~55 % of runtime) | **Not reproduced** (no presenter, by brief). Those slots go to product environments: a 3D desk monitor, a floating app UI in space, and a 3D Nexus symbol. |
| Dark violet + ember gradient | Kept as the brand's "night" world. Palette is mapped to the brief's colours (`#08070C`, `#211035`, `#7638E8`, `#AC74FF`, `#EEE5FF`) with an ember counter-light (`#7A2A1E` → `#C2552E`) taken from the reference. |
| Lavender lab scenes with grid | Kept as the "day" world for data and feature demos (Scene 06). |
| Manrope-style light grotesk + condensed italic serif | Manrope (sans) + Instrument Serif Italic (emphasis). Bodoni Moda is kept for the spaced-caps dramatic word. Inter is used for UI text. |
| Blur-to-focus word reveals, track-out exits | Implemented as reusable typography-engine primitives. |
| Giant word → pull-back | Used once, for the opening ("Building"), then retired so it doesn't repeat. |
| Monitor-on-desk montage | Re-imagined as an original **Three.js desk scene** with a PBR monitor and Nexus running on the screen. |
| Globe with avatar chips | Not copied. The "attachment of data to a 3D object" idea returns as Scene 07's connected workspace. |
| Music bed | Dropped (brief: voice only). The voice carries the rhythm, and visual beats are keyed to word timestamps. |
| End lock-up held over silence | Kept: the logo and tagline hold for ~2.5 s after the last word. |
