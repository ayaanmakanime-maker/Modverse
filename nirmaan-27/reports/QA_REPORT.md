# NIRMAAN ’27 reel: QA report

**Final file:** `renders/NIRMAAN_27_FINAL_1080x1920.mp4` (75.0 MB). The machine-readable results are in
`reports/validation.json`, written by `scripts/validate-video.py`. All hard checks pass.

## Format (measured on the delivered file)

| Check | Result |
|---|---|
| Codec / pixel format / colour | H.264, yuv420p, BT.709 primaries, transfer and matrix tags |
| Resolution / aspect | 1080 × 1920, square pixels (SAR 1:1), display aspect 9:16: the Instagram Reels format |
| Frame rate | 60/1 for both r_frame_rate and avg_frame_rate; every packet timestamp step is 1/60 s, so constant frame rate |
| Frames / duration | **2640 frames, 44.000 s** (scene windows in `production.json` sum to 2640) |
| Audio | AAC 320 kb/s, 48 kHz, stereo, 44.000 s |
| Streaming | `+faststart` (moov atom at the front) |
| Black frames | none (ffmpeg blackdetect, d = 0.05 s, pix_th 0.06). The first render had a black opening; fixed, see below. |
| Freezes ≥ 1 s | none detected |

## Audio

| Check | FINAL | MUSIC_ONLY |
|---|---|---|
| Integrated loudness | −14.0 LUFS | −14.0 LUFS |
| True peak | −1.5 dBTP | −1.3 dBTP |
| Peak sample / clipping | −1.51 dBFS, no clipped samples | −1.34 dBFS, no clipped samples |
| Picture stream | — | identical to FINAL (stream MD5 match) |

**Voice-over fit.** Each line was measured with ffprobe after silence trimming (`reports/voiceover_fit.json`). Every
line fits inside its own scene window with at least 0.2 s of margin before the cut, and no two lines overlap.

| Scene | Line placed (s) | Room in scene (s) | Rate |
|---|---|---|---|
| Hook | 0.55 – 2.76 | 3.25 | +10% |
| Reveal | 4.25 – 8.32 | 4.55 | +8% |
| Hackathon | 9.45 – 12.82 | 4.35 | +10% |
| Challenge | 14.25 – 19.79 | 5.55 | +13% |
| Rewards | 20.25 – 24.73 | 4.55 | +10% |
| Timeline | 25.60 – 31.26 | 7.20 | +10% |
| Eligibility | 33.05 – 37.78 | 4.75 | +13% |
| CTA | 38.35 – 43.59 | 5.45 | +8% |

**Intelligibility under the music.** Whisper (`small.en`) transcribed the whole final mix and produced the same text
as the clean voice stem, word for word, apart from the brand names below. That means the ducked music (−9 dB under
speech) does not mask the narration.

## Content and branding

- **QR code:** generated from the exact registration URL in `src/config/event.ts`. It is on screen from the first CTA
  frame (2280) to the last (2639), above every overlay, in dark modules (about 8/255) on a white plate.
  - Decoded from the rendered MP4 at frames 2280, 2460 and 2639:
    - OpenCV at 1080 and 720 px wide: exact URL every time.
    - ZXing at 540 and 360 px wide: exact URL every time.
  - OpenCV alone does not decode at 540 px or smaller. That detector is weak on small modules, and those results are
    recorded as information only.
  - Stationary: across the CTA the QR region differs from its first frame by a mean of 0.47–0.84 of 255. That is
    H.264 noise plus the soft glow pulsing behind the plate's rounded corners. The code itself does not move, scale
    or fade.
- **Dates, rules, rewards:** every on-screen fact is read from `src/config/event.ts`, which matches the brief
  verbatim.
  - Inspected at full size in frames pulled from the final file: 1–23 JANUARY 2027 / ROUND 1 — ONLINE QUALIFIER,
    21 JANUARY 2027 / REGISTRATION DEADLINE, 24 JANUARY 2027 / ROUND 1 RESULTS, 30 JANUARY 2027 / ROUND 2 —
    ON-CAMPUS GRAND FINALE / 10:00 AM ONWARDS.
  - All four dates are on screen together from frame 1750, when the finale card fades in (fully opaque by about frame
    1765, its settle animation finished at 1804), to the end of the scene at 1979. That is 3.8 s together, all of it
    readable for the final 3 s.
  - Team size 1–3, solo, cross-college, all colleges across India and all skill levels: all present.
  - Rewards: cash prizes, in-kind prizes, internship opportunities, swag from Notion & Unstop. No amounts are shown,
    none are invented.
- **Devanagari:** निर्माण is set in Tiro Devanagari Hindi and shaped by Chromium/HarfBuzz. The reph on र्मा and the
  conjunct render correctly; I inspected it at full size in Scene 2 and the CTA.
- **NMIMS | MPSTME lockup:** this is NMIMS's official vector artwork, taken from MPSTME's own 2025-26 brochure and
  rendered at 600 dpi.
  - It is shown full colour on a white plate, as NMIMS does on its dark covers, and is never recoloured or redrawn.
  - It is sharp at every size it appears: 127 px tall in the reveal, 96 px in the CTA, 116 px on the cover.
  - The earlier poster crop was blurry and had orange bleed under NMIMS; it is no longer used.
- **Other logos (sharpened):**
  - **Unstop and Notion** now come from the official vector files published by Unstop and Notion, shown as the poster
    shows them on a dark background.
  - **SPARC**'s white mark is built from the official full-resolution logo instead of the 168 px poster crop.
  - **"(Documentation Partner)"** is now live text.
  - **SheBuilds, Dr. Rashel and i-FOC** have no larger official source, so they are the poster cut-outs upscaled with
    tightened edges. Nothing is redrawn.
  - I inspected them on full-size stills of the reveal (frame 520), the CTA (frame 2600) and the cover, and again on
    frames 520, 900 and 2600 decoded from the final MP4.
  - No logo sits over foreground text, and the partner row stays inside the safe zones.
- **SPARC presence:** large in the reveal and the CTA. A subtle white SPARC mark sits top-left from 9.3 s to 37.9 s.
- **No people:** there are no humans, faces, avatars, mascots, stock footage or AI imagery. Eligibility uses abstract
  hexagonal modules. No watermark and no credits after the CTA.
- **Safe zones:** all text and logos are inside left 80 / right 160 / top 200 / bottom 350, checked on stills of every
  scene.

## Visual inspection that was actually done

- **Half-scale stills** of every scene while building, with fixes:
  - Hook: the particle was off frame and the glow was blown out.
  - Reveal: the backdrop and ribbons were too strong.
  - Hackathon: framing and the chip material.
  - Rewards: the podium was hidden and the award read as a plain pyramid; replaced with a lathe-turned trophy and
    reframed.
  - Timeline: the finale label overflowed its card.
  - Eligibility: the modules were oversized and blown out.
- **Master composition:** stills every second plus every scene boundary (59 frames), checked as a contact sheet for
  transitions and badge placement.
- **Phone size:** dense frames from scenes 4–8 downscaled to 390 px wide. Every headline, date, rule and the CTA are
  readable; the small "ORGANISED BY" and "PARTNERS" captions are tiny but secondary.
- **Final file, full size:** crops of the CTA (wordmark, logos, QR, registration column, partner row) and the Timeline,
  pulled from the delivered MP4.
- **Storyboard:** `renders/NIRMAAN_27_STORYBOARD.png` holds 24 frames, three per scene, pulled from the delivered MP4.

## Fixed after the first full render

The first render failed two checks:

1. **Black frames at 0–0.2 s.** The Hook opened on near-black before the spark appeared. The spark and its violet haze
   are now visible from frame 0.
2. **QR at phone thumbnail size.** With error correction M, the 214-character URL needed a version-11 code. It is now
   version 9 with error correction L, enlarged from 360 to 424 px.

Both were re-rendered and re-validated.

OpenMontage's slideshow-risk heuristic scored `storyboard/shot_plan.json` at 0.0, "strong"
(`reports/slideshow_risk.json`). That scorer reads the plan's metadata, not the pixels, so treat it as a structural
check only.

## Known limitations (honest)

- **Nobody has listened to the audio.** The checks are measurements only: loudness, true peak, clipping, the ASR
  comparison and a 120 BPM grid aligned to the cuts. Musical taste and the exact SFX balance still need a human pass.
- **Brand names in the voice-over.** Whisper hears "Spark MPS-TME and she builds present Nirmaar 27" and hears
  "Unstop" as "non-stop". These are recognition limits on proper nouns. The voice says "Spark, M P S T M E, She Builds,
  Nirmaan twenty-seven, Unstop", spelled phonetically in `production.json`. The on-screen text is always the correct
  spelling.
- **The voice is Microsoft Edge neural TTS** (`en-IN-NeerjaExpressiveNeural`), not a recorded person. See the licence
  caveat in `ATTRIBUTION_AND_LICENSES.md`. A recorded take can be dropped in through `assets/audio/vo_override/`.
- **Low-resolution logo source (three logos).** NMIMS | MPSTME, Unstop and Notion are now vector-sharp, and SPARC comes
  from its official full-resolution file. SheBuilds, Dr. Rashel and i-FOC still come from the 1265 × 729 poster, with
  cleaner edges than before. i-FOC's tiny "Impressive Feel of Comfort" tagline stays soft because the poster has too
  few pixels for it.
  - Official high-resolution files from those three partners would fix this. Put them in `assets/originals/` and point
    `LOGOS` in `src/config/event.ts` at them.
- **Software WebGL rendering.** Rendering ran in headless Chromium with SwiftShader/ANGLE at concurrency 3 on 4 CPUs,
  about 21 minutes for 2640 frames. A MacBook Air at the default concurrency of 2 will take longer.
- **Two first-pass deliverables are still in branch history.** The first-pass MP4s and a failing `validation.json`
  were committed once before the re-render. The files in the tree are the corrected ones.
