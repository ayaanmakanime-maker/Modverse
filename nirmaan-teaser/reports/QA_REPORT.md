# NIRMAAN ’27: The Reveal. QA report (16 s cut)

The file checked is `renders/NIRMAAN_27_TEASER_FINAL.mp4`. Automated checks are in `scripts/validate-video.py`, with
results in `reports/validation.json`. All hard checks pass.

## Changes from the 10 s cut (on request: "kinda fast, give it time, more time before the opening, mysterious music")

- **Length:** 10 s (600 frames) became 16 s (960 frames). The animation runs on a story clock (`storyMap` in
  `timeline.json`):
  - The first 1.6 s plays about 5× slower: a dark, breathing opening before any text appears.
  - Each scene is stretched about 1.5×, so every line and logo has time to arrive.
  - The half-second impact stays at 1:1, so it still hits hard.
  - The finished poster holds for about 4 s at the end.
- **Music:** the electronic soundscape is replaced by an original, mysterious cinematic score in D minor (see Audio).

## File (measured with ffprobe / ffmpeg on the exported MP4)

| Check | Result |
|---|---|
| Container / codec | MP4, H.264 (High), yuv420p, BT.709 tags, faststart |
| Resolution / aspect | 1080 × 1920, SAR 1:1, DAR 9:16 |
| Frame rate | 60/1 real and average; constant spacing of 0.01667 s from packet timestamps |
| Frames / duration | **960 frames, 16.000 s.** The scene windows (270 + 180 + 210 + 300) sum to 960. |
| Audio | AAC 48 kHz stereo, 16.000 s |
| Loudness | −14.3 LUFS integrated; true peak −1.2 dBTP (≤ −1 required); no clipped samples |
| Black frames | None. The first frame is not black: mean luma 22.5, and it moves. |
| Freezes | None |

## Story and sync (real time)

- **0–4.5 s, mystery.**
  - A dark violet space with a distant golden energy source. For the first 1.6 s only the light, drifting
    particles and a slow camera push.
  - SOMETHING BIG emerges at about 1.7 s and IS COMING. at about 2.4 s. Both lines are fully readable from about
    3 s and are absorbed into the light at about 4 s.
- **4.5–7.5 s, build-up.**
  - The source opens into the violet and gold ribbons; metallic fragments glint through them.
  - SPARC PRESENTS is small.
  - The ribbons and fragments converge, and at 7.2 s light and sound drop away.
- **7.500 s, reveal.**
  - The audio impact onset measures 7.5021 s, on frame 450.
  - Frame 450's mean luma jumps from 8.9 to 179, the golden burst. The frame before it is dark (8.9).
  - The original निर्माण artwork emerges, then ’27, NIRMAAN ’27 and BUILD BEYOND BOUNDARIES.
- **11–16 s, January.**
  - The title glides up.
  - COMING THIS / JANUARY / 2027 appears, with the NMIMS | MPSTME, SPARC × SheBuilds and partner rows.
  - Everything is fully visible by about 12.3 s and holds unchanged to the last frame (a final glint with the echo
    at 15.3 s). The last frame is the cover.

## Audio

The score is original, synthesised in `scripts/generate-audio.py`, with no samples or licensed music:

| Time | Element |
|---|---|
| 0 s | low D drone + dark strings: Dm(add9) → B♭maj7♯11 → Gm(add9) → A7♭9, in a crescendo |
| 0.5 s | faint clock tick |
| 1.67 s | celesta motif D A F E / D A B♭ A, then an accelerating ostinato |
| 3.6 s | heartbeat, 64 → 132 BPM |
| 4.5 s | whoosh |
| 5.5 s | string tremolo riser, cut at 7.2 s |
| 7.5 s | impact with a low D braam |
| 7.7 s | shimmer |
| 9.0 s | the motif again, low, on a soft piano-like tone |
| 11.0 s | B♭maj9 → open Dsus2 with a rising arpeggio |
| 15.28 s | the motif's echo, ringing out at 16.000 s |

Short-term RMS in the mastered mix (`reports/audio_qc.json`):

| Moment | Level |
|---|---|
| 0–1.5 s opening | −21.6 dBFS |
| 1.7–3.6 s motif | −18.5 dBFS |
| 6.7–7.2 s riser | −12.6 dBFS |
| **7.23–7.44 s near-silence** | **−75.5 dBFS** (on the encoded AAC: −69.9 dBFS) |
| **7.5–7.8 s impact** | **−6.3 dBFS**, the loudest moment |
| 9–11 s title theme | −13.7 dBFS |
| 11–15 s resolve | −17.1 dBFS |
| 15.3–16 s echo | −16.8 dBFS |

- **The crescendo is measured.** Short-term loudness rises steadily from about −26 LUFS at 0 s to −12 LUFS at
  6.5 s, then the silence, then −8 at the impact.
- **Mastering change.** FFmpeg's loudnorm silently switched to dynamic compression and flattened this crescendo,
  so mastering is now a static gain to −14 LUFS plus a true-peak limiter.
- **Limits of this check.** I can't listen to audio. These are measurements and a spectrogram inspection, not a
  listening test.

## Frames inspected

**QA frames.** I looked at these at full size and at a 390 px-wide phone size. They are the brief's QA moments (1,
3, 4.5, 6 and 8.5 s of the original design) mapped to the same moments in this cut, and stored in
`reports/qa_frames/`:

| Time | Frame | What it shows |
|---|---|---|
| 2.8 s | f167 | SOMETHING BIG; IS COMING. still arriving |
| 6.0 s | f360 | ribbons, fragments, SPARC PRESENTS |
| 8.0 s | f480 | निर्माण ’27 just after the reveal |
| 10.25 s | f615 | title with NIRMAAN ’27 and the tagline |
| 13.86 s | f832 | the full poster |

**Other checks:**

- The storyboard (12 frames from the final).
- Half-size stills across the whole timeline.
- The frames around the impact, 446–452.

**Defect found and fixed in this pass.** On the stretched clock, the frame just before the impact (449) fell
between two design frames and already showed part of the flash. I added a story-map knot that pins frame 449 to the
last dark design frame, so the burst starts exactly on frame 450. Validation confirms it: luma 8.9 on frame 449,
then 179 on frame 450.

## Brand checks

These still hold, verified on the final frames:

- NIRMAAN is the hero, and SPARC appears only as SPARC PRESENTS and the organiser logo.
- The only text is the approved lines plus official logos.
- There are no people, voiceover, watermark, registration details, prizes, hashtags, or dates beyond January 2027.

Safe zones (content inside x 80–920, y 200–1570): the safe box was drawn on the final frame. The title group's
bright pixels span x 99–906, and every other element sits inside the box. The ribbons and particles cross the
margins only as background.

## Known limitations

- **The title is extracted from a 1265 × 729 JPEG poster.** It is sharp on screen, but its edges carry the poster's
  soft shading. An original title file from the organisers would be cleaner; put it at
  `public/title/nirmaan_title_original.png`.
- **SheBuilds, Dr. Rashel and i-FOC** are cleaned poster cut-outs, because no official high-resolution files were
  available. i-FOC's tiny tagline is soft.
- **"(Documentation Partner)" under Notion is left out**, because of the approved-text rule.
- **The impact flash** is deliberately bright on frames 450–451 and clears over about six frames.
- **The 16 s length** follows the change request. The original brief specified exactly 10 s. To return to 10 s,
  set the story map back to identity, `durationInFrames` to 600, and the cues to their original frames.
- **Rendering used software WebGL** in headless Chromium (`npm run render:final`, concurrency 2) on 4 CPUs. A full
  render took 5 min 25 s.
