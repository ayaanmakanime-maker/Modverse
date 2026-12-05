# Nexus Commercial — quality report

**Deliverable:** `output/Nexus_Commercial_Final.mp4`
**Preview:** `previews/nexus/Nexus_Preview_540p.mp4`

## 1. How quality was checked

All visual judgements below come from **rendered frames that were opened and looked at**. Three methods were used:

- **Development stills.** Each scene was rendered at specific frames with `vs stills` and inspected, usually at half resolution and at full resolution for detail. This happened after every significant change, across roughly 25 inspection rounds.
- **Dense preview review.** The full 540p preview was sampled at **one frame per second** (69 frames in 6 contact sheets, `previews/nexus/qa-preview/`). Every sheet was inspected.
- **Final master review.** The 1080p master was sampled every 2 s (`previews/nexus/qa-final/`) and inspected. Section 5 has the technical validation.

What was **not** possible: watching the film in real time. Motion smoothness, timing feel and lip-to-word sync were judged from frame sequences, the easing design and frame-accurate word timestamps, not from live playback. A human viewing pass is recommended before release.

## 2. Problems found and changes made

### Voiceover

| Problem (how it was found) | Change |
|---|---|
| The final /s/ of "Your tasks." was clipped. The ASR check heard "your task". | Silence trim keeps a 0.14 s tail after the last measured word end; threshold lowered to −55 dB. |
| "Meet Nexus" ran together. ASR heard "Mate Nexus" or "mightn't access". | Added a pronunciation-only field `say: "Meet, Nexus."`. The display text is unchanged. |
| First assemblies ran 57 s, then 74 s, outside the 60–70 s target. | Pacing set to speedScale 1.0 and gapScale 1.05, with lead-in 0.8 s and end hold 3.0 s, giving **68.27 s**. |
| Whole-file ASR heard "Naxus" and "Bring conversations". | The same sentences transcribe correctly as isolated slices, and Kokoro's phonemes are /nˈɛksəs/. This is long-context ASR drift, not a voice error, so it is documented rather than "fixed". |

### Brand and 3D

| Problem | Change |
|---|---|
| SVG gradients on the vertical pillars rendered empty: a zero-width bounding box gives `objectBoundingBox` gradients nothing to map to. | Capsules rebuilt from rotated rects. |
| The symbol disappeared on the light "lab" world. | Added an ink `tone="light"` variant. |
| The 3D mark read as plastic, then as black metal, then as flat grey. | Custom PMREM studio environment (softboxes plus frontal scrim), pillowed bevel, local key light, and NeutralToneMapping. ACES tone mapping pushed the brand violet toward blue. |

### Scenes (each found in rendered frames)

| Scene | Problem | Change |
|---|---|---|
| S01 | The descender of "Building" was clipped by its mask, and "hard." collided with line 1. | Mask padding added; line 2 moved down and right and resized. |
| S02 | Captions ran off the frame edges. Panels were half cropped at the edges because the camera was too close. | Camera pulled back (z −900 → −730) with a smaller pan; panels raised. Captions clamp inside the frame, and "ideas." sits beside its panel. |
| S03 | Small tool icons read as bokeh particles ("AI slop"). | Reduced to 9 recognisable, larger icons on a closer ring, with notification badges. |
| S05 | An empty band in the dashboard grid, and the cursor clicked beside the checkbox. | Added a Timeline card (fixed rows); the cursor is anchored to the row's checkbox. |
| S06 | The UI was slightly small for a 1080p read. | Bays scaled 1.06× with a slow push. |
| S07 | The modules bunched into a flat horizontal strip because the camera was almost level with the ring. | Camera raised to about 27° looking down; wider elliptical ring. |
| S07 | Depth of field made 4 of 6 modules unreadable on "sync", and the threads showed through the translucent cards. | Aperture cut by about 65% (max blur 4 px); cards made opaque. |
| S08 | About 0.6 s of empty frame between the dissolving notifications and the calm "Today" card. | Calm card brought in 10 frames earlier, overlapping the last dissolves. |
| S08→S09 | About 1 s of dead, empty field, then a muddy grey frame where the dawn dimmed through the vignette. | The dawn and "More clarity." hold until S09's 10-frame dissolve, giving a clean cut to night on "Because". |
| S09 | The "more." echoes were invisible: a faint horizontal smear behind the word. | Echoes now stack vertically as outlined serif copies (a pile of "more"), then collapse. |
| S10 | The lockup and tagline were under-scaled, leaving the lower frame empty. | Symbol, wordmark and tagline enlarged by about 15%; lockup re-centred. |
| All statement type | **Found after delivery (user report):** descenders (g, y, p) were sliced flat in "something great", "managing everything", "productivity", "doing" and "making". The gradient-lit text uses `background-clip: text`, which paints only inside the element box. At `line-height: 1` the descenders hang about 0.2 em below that box. My frame reviews missed it: at half-resolution contact-sheet scale the flat cut reads like a short descender. | `litText` extends its box by 0.3 em and cancels the extension with a −0.22 em margin (no layout change). Verified on full-resolution crops of frames 100, 235, 1680 and 1790; master and preview re-rendered. |
| S09 | The "room" hairline was drawn through the word "making" instead of in the gap. | Removed. |
| Delivery | The master was full-range `yuvj420p` (JPEG frames). | Renderer sets `colorSpace: bt709`, giving limited-range `yuv420p`. |

### Refinement passes (Phases F and G)

1. **Pass 1, after the first preview:** S08→S09 dead frame, S10 scale, and pixel format. Each fix was re-rendered and inspected (frames 1560–1578 and 1960).
2. **Pass 2, full-resolution detail review:** S07 depth of field and card opacity (frame 1334 inspected before and after). S06 legibility confirmed at 1080p (frame 940). The style frames (`storyboard/nexus/style-frames/`) were re-rendered from the refined build.

## 3. Reference fidelity versus originality

The reference's grammar was adopted: violet-tinted blacks, a floor bloom with a warm ember counter-light, light sans statements with one italic-serif emphasis word, blur-to-focus word arrivals, track-out exits, defocus transitions, a lavender "day" interface world with grid and crop marks, a mean shot of about 2 s, and a long end hold.

None of the reference's branding, presenter, narration, footage or assets is used. All UI, data, logo, copy and 3D are original. Presenter shots were deliberately not reproduced; the product UI carries those moments instead.

**Lesson for the QA pipeline:** typographic defects need full-resolution crops of every text line, not only contact sheets. Section 5's validation was re-run on the corrected render.

## 4. Known limitations

- **No real-time viewing** (see section 1).
- **Synthetic voice.** The baritone is a blend of Kokoro's stock voices (onyx 75 % + echo 25 %, F0 ≈ 93 Hz), processed with EQ, compression and de-essing. It is deep, calm and natural for local TTS, but a trained ear will still hear synthesis, mainly in prosody on long lines. No pitch shift was applied (the profile documents why).
- **2.5D interfaces.** UI panels are CSS-3D planes under a real perspective camera, with depth sorting and depth of field. Only the Nexus symbol is true WebGL PBR geometry. This was a deliberate choice for crisp text, but the panels have no thickness.
- **Portrait version:** produced after the landscape master was validated, as the Instagram Reel cut (section 6).
- **ASR long-context drift** in whole-file transcription (see section 2). Per-sentence transcription is correct for all 21 lines (`audio/nexus/asr_report.json`).
- **Fonts.** Wordmark SVGs use live text (Manrope). Outline them before print use.

## 5. Technical validation (final master)

Measured by `vs qa nexus` (`cli/lib/qa.ts`) on the delivered file. Raw output: `previews/nexus/qa-final/qa.json`.

| Check | Result | Spec | |
|---|---|---|---|
| Container / video codec | MP4, H.264 High | H.264 | PASS |
| Pixel format | yuv420p (tv range, BT.709 tagged) | yuv420p | PASS |
| Resolution | 1920 × 1080 | 1920 × 1080 | PASS |
| Frame rate | 30.000 fps (2049 frames) | 30 fps | PASS |
| Duration | 68.31 s | about 60–70 s | PASS |
| Audio | AAC-LC, 48 kHz stereo, 317 kb/s | AAC | PASS |
| Integrated loudness | −16.0 LUFS (LRA 3.9 LU) | about −16 LUFS | PASS |
| True peak | −4.3 dBTP | ≤ −1 dBTP | PASS |
| Unintended black frames | none (blackdetect, 0.25 s) | none | PASS |
| Frozen video | none (freezedetect, >1.2 s) | none except end hold | PASS |
| Audio/video sync | Delivered audio cross-correlated against `audio/nexus/voiceover.wav`: **0-sample lag** | in sync | PASS |
| Watermark / music / SFX | none: the voice master is the only audio source in the composition | voice only | PASS |
| File size | 91.9 MB (about 10.4 Mb/s video, CRF 16, x264 slow) | | |

**Note on true peak.** The voice master peaks at −1.3 dBTP. Remotion places the mono voice into both stereo channels with an equal-power pan (−3 dB per channel). The stereo programme still measures −16.0 LUFS, so perceived loudness is unchanged, and the per-channel true peak is −4.3 dBTP.

**Preview** (`previews/nexus/Nexus_Preview_540p.mp4`, re-rendered from the refined build): 960 × 540, the same 10 checks all PASS. Frames were sampled at 1 fps for review (`previews/nexus/qa-preview/`).

**Engine checks run this session:**
- `vs new` → `vs narration --qa` → `vs stills --animatic` on a throwaway topic: both lines passed ASR (WER 0), loudness −16.0 LUFS and −1.3 dBTP, and the animatic words landed on their measured frames. The test project was then deleted.
- `analyze_reference.py` on the reference: mean shot 2.29 s, against 2.2 s from the manual study.
- `vs storyboard nexus` regenerated `storyboard/nexus/STORYBOARD.md` and its keyframes.
- `tsc --noEmit` is clean.

## 6. Instagram Reel cut (9:16, sound design, presenter voice)

**Deliverable:** `output/Nexus_Reel_1080x1920.mp4`. Design notes: `projects/nexus-reel/REEL_NOTES.md`.

### How it was checked

- **Layouts.** Every scene was rendered as portrait stills at its key frames and inspected (about 12 rounds). Each round led to changes, listed below.
- **Preview.** The 540 × 960 preview was sampled at 1 frame per second (41 frames, `previews/nexus-reel/qa-preview/`). Every sheet was inspected.
- **Final master.** Inspected with full-resolution crops of every text line (the lesson from the descender bug), plus a safe-area check.
- **Audio.** Checked by measurement only:
  - loudness of each stem over time
  - spectrum
  - Whisper transcription of the finished mix (0 % word error, the same as the voice alone)
- **Not done:** no one has listened to the mix or watched the reel in real time. A listen on a phone speaker and on headphones is recommended before posting.

### Problems found in reel renders, and the changes made

| Where | Problem (seen in rendered frames) | Change |
|---|---|---|
| Contact sheets | Portrait frames were tiled into 16:9 cells, so frames overlapped. | Tile size now follows the frame's aspect ratio. |
| S02 | With the faster read, the statement was still on screen when the first tool panel and its caption landed on it. | The statement exits 14 frames before "tasks" whenever the read is tight. |
| S03→S04 | The collapse into a point started after S03 had already cut away: the clutter froze, then S04 popped in. | The collapse is timed to finish 4 frames before "Meet". |
| S05 | At the landscape scale the app's interface text was about 11 px on a 1080-wide frame. | The camera frames the main column and AI panel at 1.1×, then drifts to the modules as they dock. |
| S06 | The stacked cards sat high, and the camera left bay 2 before the bars and insight line had drawn. | Re-spaced into the safe area at 1.1×. In the tight read, bay 2's dots, bars and line run faster, and the truck waits for the line. The cursor skips the manual click, which also fixed a step that showed as checked when it shouldn't have. |
| S08 | Beat 2's notifications slid over "Less switching." | Beat 1 exits earlier; beats 1 and 2 overlap only as a blur dissolve. The notifications are centred. |
| S09 | The "more." echoes had no time before "It's about", and "It's" overlapped "productivity". | The echoes run at double speed; line 1 fades by "It's"; line spacing evened out. |
| Mix | The ambience bed sat 29 LU under the voice (inaudible), and the impacts put energy below 40 Hz, where phones can't play it. | Bed raised to sit 18.6 LU under the voice (median while speaking); impacts end at 46 Hz or higher; the SFX bus is high-passed at 40 Hz; the end-card logo hit was lowered 4 dB. |

### Landscape film unchanged

Every reel adaptation is gated on portrait or on "tight" word gaps, and the landscape timeline meets none of those conditions:

| Gap | Landscape (frames) | Tight below (frames) |
|---|---|---|
| automate − insights | 76 | 60 |
| "Less" − "switching" | 44 | 36 |
| "It's" − "more" | 54 | 30 |
| S02 exit | binds only when "tasks" − statement end < 20 | landscape is 27 |

### Technical validation (reel master)

Measured by `vs qa nexus-reel` on the delivered file. Raw output: `previews/nexus-reel/qa-final/qa.json`.

| Check | Result | Spec | |
|---|---|---|---|
| Container / video codec | MP4, H.264 High | H.264 | PASS |
| Pixel format | yuv420p (tv range, BT.709) | yuv420p | PASS |
| Resolution | 1080 × 1920 | 1080 × 1920 (9:16) | PASS |
| Frame rate | 30.000 fps (1241 frames) | 30 fps | PASS |
| Duration | 41.39 s | timeline ± 0.2 s | PASS |
| Audio | AAC-LC, 48 kHz stereo, 317 kb/s | AAC | PASS |
| Integrated loudness | −14.1 LUFS (LRA 2.0 LU) | −14 LUFS (Reels) | PASS |
| True peak | −1.4 dBTP | ≤ −1 dBTP | PASS |
| Unintended black frames | none | none | PASS |
| Frozen video | none | none except end hold | PASS |
| Audio/video sync | delivered audio cross-correlated against `audio/nexus-reel/mix.wav`: **0 ms lag** | in sync | PASS |
| Speech intelligibility in the mix | Whisper WER **0 %** on the full mix (the voice stem alone is also 0 %) | no masking | PASS |
| Text rendering | full-resolution crops of every statement line, the tagline and the UI cards: descenders (g, y, p) intact, UI text crisp | | PASS |
| File size | 57.4 MB (about 10.8 Mb/s video) | | |

**Preview** (`previews/nexus-reel/Nexus_Reel_Preview_540x960.mp4`): the same 10 automated checks all PASS. 41 frames at 1 fps were inspected (`previews/nexus-reel/qa-preview/`).

**Landscape regression check after the reel changes:** 12 frames spanning every modified scene were re-rendered from the current code and compared with the delivered landscape master. Each re-rendered frame matched the master best at the same frame number (PSNR 35–44 dB, the level expected from H.264 against a lossless still), and the difference images show no shifted elements. The landscape film is unchanged.
