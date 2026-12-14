# NIRMAAN ’27: The Reveal. QA report

The file checked is `renders/NIRMAAN_27_TEASER_FINAL.mp4`. Automated checks are in `scripts/validate-video.py`, with
results in `reports/validation.json`. All hard checks pass.

## File (measured with ffprobe / ffmpeg on the exported MP4)

| Check | Result |
|---|---|
| Container / codec | MP4, H.264 (High), yuv420p, BT.709 tags, faststart |
| Resolution / aspect | 1080 × 1920, SAR 1:1, DAR 9:16 |
| Frame rate | 60/1 real and average; constant spacing of 0.01667 s from packet timestamps |
| Frames / duration | **600 frames, 10.000 s.** The scene windows (120 + 120 + 150 + 210) sum to 600. |
| Audio | AAC 48 kHz stereo, 10.000 s |
| Loudness | −14.1 LUFS integrated; true peak −1.3 dBTP (≤ −1 required); no clipped samples |
| Black frames | None (blackdetect d=0.05, pix_th 0.06). The first frame is not black: mean luma 22.5, and it moves (the energy source pulses, particles drift). |
| Freezes | None |

## Story and sync

- **0–2 s, mystery.**
  - Dark violet space, a distant golden energy source with an anamorphic streak, drifting particles, a slow camera
    push.
  - SOMETHING BIG / IS COMING. is carved out of the darkness by a travelling band of light. It is fully readable by
    about 1.4 s and absorbed into the light at 1.9 s.
- **2–4 s, build-up.**
  - The source opens into two ribbons (electric violet, and orange to champagne gold) that spiral around each other
    and tighten towards the centre.
  - Metallic gold fragments (arcs and bars) glint through them and never form readable letters.
  - SPARC PRESENTS is small, at 28 px with wide tracking.
  - At 3.8 s light and sound drop away.
- **4.000 s, reveal.**
  - The audio impact onset measures 4.0021 s, within one frame of frame 240.
  - Frame 240's mean luma jumps from 8.9 to 179, the controlled golden light burst.
  - The ribbons are thrown apart, and the poster's own निर्माण artwork emerges from the light. A specular sweep
    crosses the letters with the metallic shimmer (4.2 s). Then come ’27, NIRMAAN ’27 and BUILD BEYOND BOUNDARIES.
- **6.5–10 s, January.**
  - The title glides into its poster position.
  - COMING THIS / JANUARY / 2027 appears, with JANUARY in metallic champagne gold.
  - NMIMS | MPSTME, SPARC × SheBuilds and the partners Unstop, Notion, Dr. Rashel and i-FOC appear.
  - Everything is fully visible by frame 444 (7.4 s) and holds unchanged to the last frame.
  - A final glint sweeps the title with the echo at 9.5 s. There is no fade to black, and the last frame is the
    cover.

## Audio windows (from `reports/audio_qc.json`)

| Moment | Level |
|---|---|
| 0–0.5 s rumble | −14.9 dBFS RMS (−18 LUFS momentary) |
| 3.3–3.8 s riser | −11.8 dBFS RMS (−13 LUFS momentary) |
| **3.83–3.94 s near-silence** | **−55.5 dBFS RMS** |
| **4.0–4.3 s impact** | **−8.0 dBFS RMS**: the loudest moment (−9.5 LUFS momentary) |
| 6.5–9 s resolve | −17.7 dBFS RMS |
| 9.5–10 s echo | −19.2 dBFS RMS, and it rings out exactly at 10.000 s |

All cues come from `src/config/timeline.json`, the same file the animation uses:

| Cue | Time |
|---|---|
| Rumble | 0.0 s |
| Texture | 0.5 s |
| Pulse | 1.5 s |
| Whoosh | 2.0 s |
| Riser | 2.5 s |
| Silence | 3.8 s |
| Impact | 4.0 s |
| Shimmer | 4.2 s |
| Resolve | 6.5 s |
| Echo | 9.5 s |

I can't listen to audio. The checks above are measurements (loudness, RMS windows, onset timing, waveform and
spectrogram), not a listening test.

## Frames inspected

- **Brief's QA frames:** 1, 3, 4.5, 6 and 8.5 s, pulled from the final MP4 into `reports/qa_frames/`. I looked at
  them at full size (1080 × 1920) and at a 390 px-wide phone size.
- **Earlier preview pass:** the storyboard sheet (12 frames from the final), stills of every scene, the impact frames
  240–262 and the glide frames 404–444.

Defects found during the review and fixed before the final render:

1. The energy source's streak was a hard-edged bar. It now uses a soft glow texture.
2. The ribbons were overblown in the build-up. I reduced their glow and the bloom.
3. The impact flash produced several near-white frames and a flat cream disc. It is now a golden light expansion that
   clears in about 6 frames, with a thin shock ring.
4. A muddy brown disc sat behind the title and JANUARY. The source's core glow kept burning after the impact; it now
   switches off at 4.0 s.
5. During the title's glide, COMING THIS overlapped the tagline. The glide is now shorter and the lines start after it.
6. The title was too small to dominate. It is now 670 px wide; on the final frame it and JANUARY are the two largest
   elements.
7. Near-camera particles became large blobs over the text. The particle field moved back.

Brand checks, verified on the final frames:

- NIRMAAN is the hero; the title is the largest element on every frame from 4.0 s.
- SPARC appears only as SPARC PRESENTS in the build-up, and as the organiser logo on the end card, at the same size
  as SheBuilds.
- The Devanagari is the poster's original artwork, so its shaping is exactly the organisers' own (न + ि, र्म with
  reph, ा, ण).
- The only text is the approved lines plus official logos. There is no description, no registration, no prizes, no
  hashtags and no dates beyond January 2027.
- There are no characters, humans, avatars, voiceover, stock footage, watermark or credits.

Safe zones (left 80, right 160, top 200, bottom 350, so content must stay inside x 80–920 and y 200–1570): I drew the
safe box on the final frame, which shows every element, and measured the bright title pixels.

- **First check failed.** The निर्माण ’27 group spanned x 110–927, so the ’27 was 7 px past the right margin.
- **Fix.** The group is now centred on the safe area (x 500) rather than at x 516, and the title art is 670 px wide
  rather than 680. I then re-rendered and measured again. The group now spans x 99–906, inside the margins.

All the other elements sit well inside the box: the NMIMS plate starts at y 212, and the partner row ends far above
y 1570. The ribbons and particles may cross the margins; they are background.

## Known limitations

- **The title is extracted from a 1265 × 729 JPEG poster.** It sits at about 0.7× its source scale on screen, so it
  is sharp. Its edges carry the poster's own soft shading, and in a few places a faint trace of the dark bevel
  outline.
  - An original title file from the organisers (PNG or vector) would be cleaner. To use one, put it at
    `public/title/nirmaan_title_original.png`.
- **SheBuilds, Dr. Rashel and i-FOC** have no official high-resolution source, so they are cleaned poster cut-outs.
  i-FOC's tiny tagline is soft.
- **"(Documentation Partner)" under Notion is left out.** The brief limits on-screen text to the approved lines. It
  can be added back in `JanuaryAnnouncement.tsx` if the organisers want it.
- **Rendering used software WebGL** (SwiftShader / ANGLE) in headless Chromium (`npm run render:final`, concurrency 2) on 4 CPUs. A full render takes about 4 minutes.
