# NIRMAAN ’27: The Reveal. QA report (16 s cut, construction version)

The file checked is `renders/NIRMAAN_27_TEASER_FINAL.mp4`. Automated checks are in `scripts/validate-video.py`, with
results in `reports/validation.json`. All hard checks pass.

## What changed in this version (on request)

The request was to make the initial circle bigger, start with a dark scene, make the film symbolise the meaning of
निर्माण (construction, creation, building, formation), and make the music and build-up more surprising, not
generic.

- **Dark opening.** The film opens in darkness, with only a few faint motes. At 0.8 s the light ignites, about 1.7×
  bigger than before, with an ignition flash and a wider anamorphic streak.
- **The meaning of निर्माण, shown** (`src/components/Construction.tsx`):
  - **Drafting.** A compass draws two construction circles around the light, with a glowing pen point at each tip.
    A straightedge draws guide lines through it.
  - **The blueprint.** A twisting tower sketches itself bottom up in thin violet-white lines, under SOMETHING BIG /
    IS COMING.
  - **Building.** Gold steel beams fly in and lock onto the blueprint, floor by floor, with weld sparks at the
    joints. The camera slowly orbits, so the tower is seen rising in 3D. The 15 lock events are shared with the
    score.
  - **Formation.** The keystone spire drops in at 6.83 s, and a pulse of light runs up the finished structure.
    Then darkness. On the impact the structure becomes the light out of which निर्माण appears.
- **The music now builds the same way.** See Audio below.
- **Removed:** the floating gold fragments, the clock tick, the heartbeat and the generic noise riser.

## File (measured with ffprobe / ffmpeg on the exported MP4)

| Check | Result |
|---|---|
| Container / codec | MP4, H.264 (High), yuv420p, BT.709 tags, faststart |
| Resolution / aspect | 1080 × 1920, SAR 1:1, DAR 9:16 |
| Frame rate | 60/1 real and average; constant spacing of 0.01667 s from packet timestamps |
| Frames / duration | **960 frames, 16.000 s.** The scene windows (270 + 180 + 210 + 300) sum to 960. |
| Audio | AAC 48 kHz stereo, 16.000 s |
| Loudness | −14.0 LUFS integrated; true peak −1.3 dBTP (≤ −1 required); no clipped samples |
| Black frames | 0.00–0.82 s only, the intended dark opening. None anywhere else. |
| Freezes | None |

## Sync (measured)

| Moment | Picture | Sound |
|---|---|---|
| Ignition (frame 48) | mean luma 4.8 on frame 46 → 23.0 on frame 56 | anvil strike onset at 0.8031 s |
| Reveal (frame 450) | luma 14.2 on frame 449 → 179.3 on frame 450 | impact onset at 7.5025 s; the gap 7.23–7.44 s is −136 dBFS on the AAC, effectively digital silence |

The beam locks and the scale notes come from the same list (`locks` in `timeline.json`), so every ring that snaps
into place is its note.

## Audio

The score is original, synthesised in `scripts/generate-audio.py`, with no samples or licensed music:

| Time | Element |
|---|---|
| 0–0.8 s | sub breath, glassy whisper, the strike's own ring reversed into... |
| 0.8 s | a huge anvil strike (inharmonic plate modes) |
| 1.0–4.5 s | low D drone and dark strings rising out of the ring; compass and pencil strokes; the motif on struck steel beams (D A F E / D A B♭ A); distant pile-driving that gets closer |
| 4.55–6.83 s | **the tower plays itself** (see below) |
| 6.83 s | keystone strike, then the whole machine **tape-stops** (pitch and speed dive together) into silence at 7.2 s |
| 7.5 s | impact: sub drop, boom, low D braam, every note of the tower struck at once; a synthesised choir answers |
| 9.0 s | the motif on a soft piano-like tone |
| 11.0 s | choir + strings B♭maj9 → Dsus2, rising steel arpeggio |
| 15.28 s | the opening anvil strike returns as a ping-pong echo |

How the tower plays itself:

- Each ring that locks rings the next note of a rising D minor scale on steel (D3 E3 F3 G3 A3 B♭3 C4 D4), with a
  drum.
- Each storey between is a pile-driver hit, with clamps and hydraulic hiss.
- The bass climbs with the rings.
- A Shepard-Risset glissando rises endlessly underneath and accelerates.

Short-term RMS in the mastered mix (`reports/audio_qc.json`):

| Moment | Level |
|---|---|
| 0–0.75 s darkness | −33.0 dBFS |
| 0.8–1.4 s ignition strike | −15.2 dBFS |
| 1.7–3.6 s motif + drafting | −19.0 dBFS |
| 4.55–6.83 s the tower | −13.0 dBFS |
| 6.86–7.2 s tape-stop | −12.7 dBFS |
| **7.23–7.44 s silence** | **digital silence** |
| **7.5–7.8 s impact** | **−7.9 dBFS** |
| 9–11 s title theme | −14.8 dBFS |
| 11–15 s resolve | −19.1 dBFS |
| 15.3–16 s echo | −20.7 dBFS |

Short-term loudness climbs through the construction from about −13 to −10 LUFS. Then comes the silence, then the
impact as the loudest moment.

I can't listen to audio. These are measurements plus a spectrogram inspection: the stepped scale, the Shepard
curves, the tape-stop dive and the silence gap are all visible where they should be. It is not a listening test.

## Frames inspected

These come from the final MP4. I looked at them at half size, at a 390 px phone size, and at full size for the QA
frames.

**Construction sequence:** frames at 0.30, 0.90, 1.10, 1.50, 2.50, 3.50, 4.33, 5.00, 5.50, 6.08, 6.58, 6.87, 7.08
and 7.33 s.

| Time | What it shows |
|---|---|
| 0.30 s | darkness |
| 0.90 s | the ignition flash |
| 1.10–1.50 s | the bigger light with the compass pen |
| 2.50 s | circles, guide lines and SOMETHING BIG |
| 3.50–4.33 s | the blueprint under the text |
| 5.00–6.58 s | beams locking floor by floor with sparks; SPARC PRESENTS readable on its dark plate |
| 6.87 s | keystone flash |
| 7.08 s | the energised tower |
| 7.33 s | the tower sinking into darkness |

**QA frames** (`reports/qa_frames/`): the brief's moments mapped to this cut, at 2.8, 6.0, 8.0, 10.25 and 13.86 s.

**Also checked:** the storyboard (12 frames).

**Fixed during this pass** (on test stills, before the final render):

- The camera was too close, so the tower overflowed the frame and its rise could not be followed. The camera now
  frames the whole tower and orbits it, then pushes in only after the keystone.
- The beams were too thick and too bright and turned the frame orange. They are now thinner, with lower emissive
  levels.
- SPARC PRESENTS was hard to read over the beams. Its dark plate is now stronger.

## Brand checks

These still hold:

- NIRMAAN is the hero, and SPARC appears only as SPARC PRESENTS and the organiser logo.
- The only text is the approved lines plus official logos.
- There are no people, voiceover, watermark, registration details, prizes, hashtags, or dates beyond January 2027.
- The tower is abstract geometry. It is not a real building or anyone's logo.

Safe zones: the end card is unchanged. The title group spans x 99–906, inside the 80–920 safe area. The tower and
ribbons are background and may cross the margins.

## Known limitations

- **The title is extracted from a 1265 × 729 JPEG poster.** It is sharp on screen, with the poster's soft shading at
  its edges. An original title file would be cleaner; put it at `public/title/nirmaan_title_original.png`.
- **SheBuilds, Dr. Rashel and i-FOC** are cleaned poster cut-outs, because no official high-resolution files were
  available. i-FOC's tiny tagline is soft.
- **"(Documentation Partner)" under Notion is left out**, because of the approved-text rule.
- **The impact flash** is deliberately bright on frames 450–451.
- **The 16 s length** follows the earlier change request. The original brief specified 10 s.
- **The violet ribbon passes through the tower during the build.** It reads as an energy core; it can be pushed
  outside by raising `R` in `ribbonState` (World.tsx).
- **Rendering** used software WebGL in headless Chromium (`npm run render:final`, concurrency 2) on 4 CPUs. A full
  render took 5 min 55 s.
