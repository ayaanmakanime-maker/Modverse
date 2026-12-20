# Visual style guide

## What makes the reference look the way it does (verified from the cover at full resolution)
1. **Pixel-art rendering at ~4x scale.** Edges step in 3-4 px blocks with no anti-aliasing, so the image is effectively
   ~270x480 px scaled up.
2. **Flat faceted shading.** Each surface is cut into hard-edged planes of 3-4 tones, like a low-poly model rendered
   flat.
3. **Warm skin against cold rooms.** The skin is browns and mauves (`#B7815D`, `#683C30`, `#3F2A2B`). The surroundings are
   slate and teal (`#2C3C41`, `#50615D`, `#17222C`) with near-black shadows (`#0C151D`, `#020306`).
4. **One motivated practical light.** A ceiling lamp throws a translucent light cone. A small saturated accent (a red
   indicator light, a red tie) stands out against the cold.
5. **Texture.** Fine monochrome grain inside the flat colours and a few dust specks; no painterly brushwork.
6. **Rim lines.** 1-px pale-gold lines on the edges that face the back light.
7. **Subtitles.** Smooth (not pixelated) white bold serif, centred in the lower third.

## How this film reproduces it (after the art-direction override: traditional 2D only)
The first prototype used low-poly 3D puppets and a nearest-neighbour pixel upscale. Both were **discarded** when the
brief was overridden to "a traditional-looking, hand-drawn 2D animated film" with no 3D models, 3D geometry or 3D camera.
The film is now built like this:
- **Drawn, not modelled.** Every character is a 2D drawing built each frame from brush strokes (Catmull-Rom smoothed,
  tapered, pressure-varied ink) and flat cel fills. Faces keep the reference's faceted look: a hard-edged terminator
  splits each face into light and shadow planes, with almond eyes, a heavy lid band, thick brows and comma-curl hair.
- **Line boil.** The ink is re-drawn on every new drawing (the jitter seed is the drawing number), so lines shimmer
  like traced cels; painted backgrounds do not boil, as in traditional production.
- **Cadence.** Characters are animated on twos (12 drawings a second) and quiet moments on threes (8 a second);
  the camera and paint layers move on ones (24 fps).
- **Depth from 2D only.** Multiplane layers (backgrounds, mid-ground, characters, foreground) slide at different rates
  under a flat camera; there are no 3D rotations. Light comes from cel shading, painted shafts, glows and cast shadows.
- **Finish.** Paper texture and mottled paint in the backgrounds, a colour grade per scene, a vignette and 12 Hz film grain.
- **Pixel look not reproduced.** The reference's ~4x pixel stepping is a digital artefact that contradicts
  "organic linework", so the film is drawn anti-aliased at full 1080x1920 (documented in Quality_Report.md).
- Subtitles (subtitled version only) are drawn by libass in **Lora Bold**, centred at about y = 1500.

## Colour script for this film (adapted to the verified palette)
| Section | Palette |
|---|---|
| Afterlife (S01-S08, S15-S17, S24-S25, S30) | Warm ivory `#E9DFC8`, muted gold `#C9A45C`, soft umber shadows `#5B4636`; turns cold and pale on "pale and cold" |
| Work and regret (S09-S14) | The reference's own cold slate/teal with grey and muted brown; harsh office tubes |
| Childhood and trees (S18-S19) | Natural greens `#5E8C4A` and warm sun; leaves turn **deep blue `#2F5FB3`** |
| Realisation (S20-S23, S31) | Warmer and more colourful: amber sunset, kitchen light |
| Funeral (S26-S28) | Charcoal `#1E2024`, muted black; the only colour is the blue leaf and blue flowers |
| Final awakening (S32-S35) | Soft morning light: cream walls, pale gold sun, green tree |

**Motif:** one small blue leaf (`#3E7BD6` with a pale vein). It appears at the opening (on the brow, S01), drifting past
in S05, in the trees (S19, S28), as the blue flower at the funeral (S27), in his palms (S30) and at the window (S34-S35).
