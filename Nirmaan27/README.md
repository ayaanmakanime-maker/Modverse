# NIRMAAN ’27: Cinematic Reel

This is a 22-second 9:16 promotional film for NIRMAAN ’27, the National-Level AI & Workflow Automation Hackathon. It
is organised by SPARC (Smart Process Automation & Research Club), SVKM’s NMIMS MPSTME Mumbai, in collaboration with
SheBuilds. There is also a 27-second registration cut with a QR end card, and a recomposed 16:9 version.

> **What kind of film this is:** a stylised 3D motion-design film rendered in WebGL. It is **not** a photorealistic
> live-action commercial.
>
> The student is an **intentionally silhouetted rear-view CG figure**. This is the brief's fallback when no photoreal
> human footage is available, and it is not presented as real footage. To make the same story as a photoreal
> commercial, replace the room and student shots (01, 02 and the background of 04/05) with filmed or licensed footage.
> The panels, typography, celestial section and CTA can stay as they are.

## Deliverables (`exports/`)

| File | What it is |
|---|---|
| `Nirmaan27_Cinematic_Reel.mp4` | 1080×1920, 30 fps, 660 frames (22.0 s), H.264 High yuv420p, Rec.709, AAC 320 kbps 48 kHz stereo, faststart |
| `Nirmaan27_Registration_Extended.mp4` | The same film plus a 5 s end card (810 frames, 27.0 s). The end card has the wordmark, ₹20,000, the online/offline dates, a **verified** registration QR (stationary), Register Now, @sparc_mpstme and the logos. |
| `Nirmaan27_Landscape.mp4` | 1920×1080 recomposition (not a centre crop): a wider camera framing and a split CTA layout |
| `Nirmaan27_Cover.png` | 1080×1920 poster frame (the CTA, 21.6 s) |
| `Nirmaan27_ContactSheet.png` | QA frames at 0.5, 2, 4, 5.5, 7, 8.5, 10, 11.5, 13, 14.5, 16, 17.5, 19 and 21 s |
| `Nirmaan27_Project.blend` | Blender 4.0 **layout / previs** scene generated from the same config. It has the room, desk, laptop, lamp, props, silhouette, glasses and lights. The 1080×1920 camera and the six panels are keyframed per frame (0–524) from the exact camera/orbit functions the film uses, and the panel and screen faces are packed as textures. The film itself was **not** rendered in Blender; see "Why WebGL" below. `blender/renders/previs_f0300.png` is a Cycles test render of the file. |
| `Nirmaan27_Source.zip` | Everything needed to rebuild: config, Remotion source, scripts, Blender script, assets (no `node_modules`) |
| `QA_RESULTS.json` | Machine-checked results: ffprobe, loudness, full decode, black segments, QR decode and drift |

## Reference-format cut (`exports/format/`)

This cut follows the shot order, timing and framing of the reference reel you supplied. The reference is 16:9,
21.8 s, and your copy had no sound. Only its structure is reused: every word, logo, object and note here is
NIRMAAN's own, and none of the reference's branding, text, footage or audio is used. **16:9 is the main version**,
like the reference; a 9:16 version is also provided. Each has a 22 s cut and a 27 s registration cut ending on the
verified QR end card.

| Time | Reference shot | This cut |
|---|---|---|
| 0–3.5 s | Top-down macro of a dark keyboard; keys light up to spell a phrase | The backlight dims, then keys light one by one, each with a press and a bell note, until they read **NIRMAAN / 2027** |
| 3.5–5 s | Product still life, "Calling all *…*" | Gold trophy, silver AI chip and a cut crystal on a dark glossy surface, with "Calling all *Builders*" |
| 5–7 s | Glasses macro with the screen reflected in the lens; a big word changes 3 times | The film's glasses macro, with CALLING ALL BUILDERS → **DEVELOPERS → DESIGNERS → INNOVATORS** |
| 7–15 s | Locked-off wide shot: a person at a desk with a warm lamp, tall cards circling them | The six NIRMAAN panels glide round the student and rest with him framed between two of them. One panel every 1.33 s, beat locked to it, whooshes panned right to left. |
| 15–18 s | Angled laptop close-up; the dashboard on screen becomes the product name | The editor and workflow graph become **NIRMAAN ’27**, with National-Level AI & Workflow Automation *Hackathon.* |
| 18–19 s | Big italic tagline on the screen | Build Beyond *Boundaries* |
| 19–22 s | Brand lockup, call to action, web address, fade to black | निर्माण wordmark, January 2027 · Build Beyond *Boundaries*, **Register Now**, unstop.com · @sparc_mpstme, SPARC × SheBuilds and NMIMS MPSTME logos |

| File | What it is |
|---|---|
| `Nirmaan27_Format_16x9.mp4` | 1920×1080, 30 fps, 660 frames (22.0 s) |
| `Nirmaan27_Format_16x9_Registration.mp4` | The same cut plus the 5 s QR end card: 810 frames (27.0 s) |
| `Nirmaan27_Format_9x16.mp4` / `…_9x16_Registration.mp4` | 1080×1920 versions with the framing redone for vertical |
| `Nirmaan27_Format_Cover.png`, `…_ContactSheet_16x9.png`, `…_ContactSheet_9x16.png`, `QA_RESULTS_FORMAT.json` | Cover, QA sheets and measured results |

How it is built:
- `remotion/compositions/Format.tsx` re-times the film's existing shots by remapping frames for their subtree
  (Sequence / Freeze).
- The new sets are `components/Keyboard.tsx` (keyboard) and `components/Product.tsx` (still life). The screen sequence
  is in `components/formatScreen.ts` and the type in `components/FormatOverlays.tsx`.
- `components/mode.ts` switches the camera (`camFormat`) and the orbit to the format cut's timing. That timing lives in
  `config/nirmaan27.json → format`.
- The score is `scripts/generate_audio_format.py`. Packaging and checks are `scripts/package_format.py`.

FORMAT_QA_PLACEHOLDER

## The film

| # | Shot | Time | Frames | What happens |
|---|---|---|---|---|
| 01 | Hook | 0–2.5 s | 0–74 | 95 mm macro on thin gold glasses. The curved lenses reflect the laptop's workflow graph, code and gold lines through a custom reflection shader (reflection vector intersected with the screen plane), plus the lamp and rim highlights. The face stays in shadow. "CALLING ALL BUILDERS." at 0.4 s. |
| 02 | Question | 2.5–5 s | 75–149 | Match cut to the screen over the shoulder, then the camera pulls back to reveal the room: desk, laptop, warm brass lamp on the right, notebook, pen, phone, mug, chair, night window, shelf, dust. "WHAT WILL / YOU **BUILD?**" (BUILD larger, in gold). At 4.3 s particles leave the screen and draw a panel outline. |
| 03 | Reveal | 5–6.5 s | 150–194 | Impact. The outline becomes the first panel and the other five unfold out of the screen, staggered. They open on the far side of the ring and sweep round to their places as the camera pulls out. |
| 04 | Signature Orbit | 6.5–15.5 s | 195–464 | Six smoked-glass panels with gold edges orbit the student while the camera travels the other way round the ring. There is true depth occlusion with the student and the room, and focus racks to the hero panel. Each panel glides to the hero spot, dwells about 1 s (readable for about 1.3 s), then hands over: one full revolution relative to the camera. |
| 05 | Collapse | 15.5–17.5 s | 465–524 | The panels become light streams that spiral into the laptop. The screen flares, then goes dark. "ONE STAGE. / LIMITLESS POSSIBILITIES." Bass impact at 17.2 s, near-silence at 17.4 s. |
| 06 | Celestial | 17.5–20 s | 525–599 | Push through the dark screen into a violet galaxy. An eclipse's corona swells into a diamond ring and dissolves into the original निर्माण wordmark. BUILD BEYOND BOUNDARIES in Cormorant Garamond. |
| 07 | CTA | 20–22 s | 600–659 | National-Level AI & Automation Hackathon / JANUARY 2027 / REGISTER ON UNSTOP / @sparc_mpstme, with SPARC × SheBuilds and the NMIMS MPSTME lockup |
| + | End card (extended only) | 22–27 s | 660–809 | ₹20,000 Cash Prize, Online Round 1–23 January 2027, Offline Round 30 January 2027, the QR (fades in over 22.8–23.2 s, then never moves), Register Now, @sparc_mpstme, logos |

**The six panels.** They share one design system: label, index, a live mini animation, headline, subtitle and footer.
- **The Prize:** ₹20,000 / Cash Prize. A real 3D gold trophy turns in front of the panel, over rays, with a light
  sweep across the amount.
- **The Challenge:** AI & Automation / Solve real industry problems. An Input → AI Model → Decision → Action workflow
  draws itself, with data packets travelling.
- **The Opportunity:** Internships / Take your skills further. A résumé card, portfolio tiles and a climbing progress
  line. No company names.
- **The Team:** 1–3 Members / Go solo or build together. Three builders join into a constellation.
- **The Invitation:** Open to All / Any college. Any stream. Any year. 35 real Indian city coordinates link to Mumbai.
  This is an abstract network: no border is drawn.
- **The Rewards:** Exclusive Swag / From Notion & Unstop. Illustrative merch, the Notion and Unstop logos, and the badge
  "Special prize for the best all-girl team".

**Orbit maths** (`remotion/components/orbit.ts`):
- angle: θᵢ = camera azimuth + HERO − 2πi/6 + phase(t)
- phase(t) is a stair with a constant drift, so panel k reaches the hero spot at the start of step k
- bob: 0.035·sin(2θ + φᵢ)
- radius: 1.55 m (it opens from 0.95 m during the reveal)
- panel size: 0.64 × 0.98 m
- facing: 85 % toward the camera, 15 % along the ring normal

The colour mix stays mostly dark: deep space and midnight, purple light, gold kept for accents (edges, prize, BUILD,
the CTA), and little white.

**Sound.** An original synthesised score, built to the brief's cue sheet:

| Time | Cue |
|---|---|
| 0 | pulse |
| 0.4 | keys and room |
| 2.5 | whoosh |
| 4.3 | shimmer |
| 5.0 | impact |
| 6.5 | beat begins (bars locked to the orbit) |
| 7.3, 8.8, 10.3, 11.8, 13.3, 14.8 | panel whooshes, panned left to right |
| 15.5 | reverse riser |
| 17.2 | bass impact |
| 17.4 | near-silence |
| 17.5 | celestial reveal |
| 20.0 | chime |
| 21.2–22 | resolution |

The extended mix resolves to D major at 22.0 s, with chimes as the end card and QR arrive. There is no narration.

## QA (all values measured on the delivered files; see `exports/QA_RESULTS.json`)

| Check | Reel | Extended | Landscape |
|---|---|---|---|
| Resolution / fps / frames | 1080×1920 / 30 / 660 | 1080×1920 / 30 / 810 | 1920×1080 / 30 / 660 |
| Duration | 22.000 s | 27.000 s | 22.000 s |
| Codec / pixel format / colour | H.264 High, yuv420p, bt709 primaries/transfer/matrix | same | same |
| Audio | AAC 48 kHz stereo | same | same |
| Loudness (EBU R128, after AAC) | −14.1 LUFS, true peak −2.7 dBTP | −14.1 LUFS, −2.7 dBTP | −14.1 LUFS, −2.7 dBTP |
| Plays end to end (full decode, no errors) | yes | yes | yes |
| faststart (moov before mdat) | yes | yes | yes |
| Black segments | 17.37–17.67 s only: the intended dark screen / entry into space | same | 17.37–17.80 s (same moment) |
| QR decodes to the exact registration URL | — | yes at 23.3, 24.0, 25.0, 26.0 and 26.9 s; corner drift 0.0 px (stationary) | — |

Visual checks were made on rendered frames (`previews/qa/`, `previews/stills/`):
- All six panels appear, and each is centred and fully readable at least once. The contact sheet shows Prize at 7.0 s,
  Challenge 8.5, Opportunity 10.0, Team 11.5, Invitation 13.0 and Rewards 14.5.
- Every text and logo element sits inside the safe area: top 200, bottom 350, left 80, right 150. See
  `previews/qa/safe_*.png`, which have the safe box drawn on. Only 3D panels in motion cross it.
- Landscape frames at 0.5, 4, 5.5, 8.5, 13, 16, 18.5 and 21 s were checked (`previews/qa/land_sheet.png`).
- ₹20,000, the dates, the event name, the organiser logos and the handle were all checked on full-resolution frames.

**Revision passes**, made on rendered stills and a full half-resolution preview (`previews/preview_v1_half.mp4`):
1. Rebuilt the macro so the lens actually reflects the screen. This needed the camera height and the lenses'
   pantoscopic tilt.
2. Kept the face in shadow, and turned the over-lit "mannequin" into a dark silhouette with a thin violet / warm rim.
3. Tamed a blown-out notebook under the lamp.
4. Stopped panels flying through the camera during the reveal.
5. Re-centred the hero position so no hero panel is cut off.
6. Lengthened each panel's dwell.
7. Routed the collapse push over the student's head, and darkened the hands.
8. Removed the eclipse's square corona artefact and the over-bright flare.
9. Made the galaxy visible, and stopped its core from washing out the CTA.
10. Gave the CTA spacing room under the tagline. Fixed a centring bug on the end-card logos.
11. Fixed a NaN in the fade envelope that showed blurred text before its fade-in. Frames 520–659 and the end card were
    re-rendered and spliced frame-accurately.
12. Re-mastered the audio for AAC true-peak headroom.

## Limitations (stated plainly)

- No photoreal human, eyes or blinks; the subject is a silhouette by design (see the top).
- The Instagram reference was **not** fetched or viewed. The brief's written description was the only input from it.
- The India visual is an abstract network of real city coordinates, not a map.
- The `.blend` is a layout / previs scene, not the render source. Its lighting is approximate, and it has no particles,
  streams or celestial section.
- Rendered in software WebGL (SwiftShader) on a 4-CPU machine with no GPU: about 1 s per frame at 1080×1920.

### Why WebGL and not Blender for the final render

No GPU was available. A Cycles render of 660 frames at 1080×1920 with depth of field and glass would take many hours
on 4 CPUs. The WebGL pipeline renders the whole film in about 9 minutes, deterministically from the frame number. That
allowed several full revision passes.

## Rebuild

```bash
# once
cd remotion && npm install            # Remotion, three.js, R3F
python3 -m venv ../.venv && ../.venv/bin/pip install numpy scipy soundfile pillow opencv-python-headless qrcode fonttools brotli
# QR (fails if the decode does not match the URL)
../.venv/bin/python ../scripts/make_qr.py
# score: assets/audio/nirmaan27_reel_22s.wav + nirmaan27_extended_27s.wav (-14 LUFS)
../.venv/bin/python ../scripts/generate_audio.py
# picture (masters at CRF 14 in exports/work)
npx tsx scripts/render.ts video ../exports/work/reel_video.mp4 --crf 14 --concurrency 4
npx tsx scripts/render.ts video ../exports/work/endcard_video.mp4 --comp Extended --range 660-809 --crf 14 --concurrency 4
npx tsx scripts/render.ts video ../exports/work/landscape_video.mp4 --comp Landscape --crf 14 --concurrency 4
# stills: npx tsx scripts/render.ts stills 205,240,630 --scale 0.5 --out ../previews/stills/x
# deliverables + validation (delivery encode CRF 17 capped at 25 Mbps, AAC 320k, faststart)
../.venv/bin/python ../scripts/package_and_validate.py
# Blender previs scene (+ a Cycles test frame). Panel/screen face textures in blender/textures/ are stills of the
# PanelFace0..5 and ScreenFace compositions, e.g.: npx tsx scripts/render.ts stills 0 --comp PanelFace0 --scale 1 --out /tmp/tex
npx tsx scripts/export-scene.ts && blender -b -P ../blender/scripts/build_scene.py -- --render-frame 300
```

If you only kept `reel_video.mp4`, delete `exports/work/reel_patch_520_659.mp4` first: without it, the packager uses
the full master.

## Structure

```
config/nirmaan27.json        every event fact, colour, timing, cue and layout value (single source of truth)
assets/{logos,fonts,qr,audio}
remotion/src                 entry, compositions registry, config loader, animation + font helpers
remotion/components          Stage (post: DOF, bloom, grade, grain), camera, orbit maths, room, student, glasses, celestial, overlays
remotion/panels              panel faces (canvas) and the 3D panels, trophy, outline particles, streams
remotion/compositions        Film (reel / extended / landscape), Faces (texture exports)
remotion/scripts             render CLI, scene export for Blender
scripts                      make_qr.py, generate_audio.py (+ audio/sfx.py), package_and_validate.py, sheet.py
blender/{scripts,scenes,textures,renders}
previews                     stills from every revision pass, preview_v1_half.mp4, qa/ (contact frames, safe-area overlays, QR frames)
exports                      deliverables
```

Event facts come only from the brief. Nothing was added: no extra sponsors, benefits, deadlines, prize amounts or
claims.
