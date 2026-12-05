# Nexus: Instagram Reel cut (9:16)

**Deliverable:** `output/Nexus_Reel_1080x1920.mp4`. It is 1080 × 1920, 30 fps, H.264 + AAC stereo, about 41 s, mixed to −14 LUFS / −1 dBTP for Reels.

**Preview:** `previews/nexus-reel/Nexus_Reel_Preview_540x960.mp4`.

```bash
vs narration nexus-reel --qa   # re-voice (reel-presenter voice, take-based synthesis)
vs mix nexus-reel              # sound design: SFX + ambience + voice → audio/nexus-reel/mix.wav
vs render nexus-reel           # mix → render → QA (also: vs export nexus --format portrait)
```

The reel is its own project. It has its own read, timing, layouts and mix. It is not a crop of the landscape master. The scenes are the same React components; they switch layout through `useFormat()` (`src/engine/scene/format.ts`) and adapt their choreography to the faster read. The landscape film is unchanged: every reel-only branch is gated on portrait or on "tight" timing, and the landscape timeline never meets the tight condition.

## 1. Voice: sharper, faster, more conversational

| | Landscape film | Reel |
|---|---|---|
| Voice | `cinematic-baritone` (onyx 75 % + echo 25 %) | `reel-presenter` (fenrir 60 % + puck 40 %) |
| Median F0 | 93 Hz | 136 Hz |
| Pitch movement | 3.0 st SD | 4.3 st SD |
| Presence (2–6 kHz energy share) | 0.012 | 0.106 |
| Rate | 103 wpm | 143 wpm |
| Duration | 68.3 s | 41.3 s |
| ASR word error | 0 | 0 (all 15 units) |

**How the voice was chosen.** `engine/voice/audition.py` synthesised the same test line with 10 candidate voices and blends. It measured pitch, pitch movement, presence, brightness, rate and Whisper intelligibility for each (`audio/auditions/reel/auditions.json`; the clips are next to it). Fenrir + puck had the most pitch movement (5.2 st) at a clear, mid-range pitch with good presence, which is what "a real person talking" sounds like next to a narrator's flat read. **The choice was made from these measurements, not by listening.** The audition clips are there so a person can confirm it.

**Takes, not sentences.** Sentences that belong together are synthesised as one utterance and split back by word timing:
- "Your tasks, your meetings, your data, your ideas."
- "Everything connected, everything in sync."
- "Because productivity… it's about making room…"

The model then carries intonation across them, the way a person reads a list, instead of resetting pitch on every line. The script keeps per-sentence ids, so scenes still sync to exact words. Performance presets:

| Preset | Speed | Gap after (s) |
|---|---|---|
| list | 1.18 | 0.10 |
| reveal | 1.04 | 0.42 |
| ending | 1.02 | 0.55 |

**Sharpness in the processing chain:** +3.5 dB presence at 3.8 kHz, an air shelf, −2.5 dB of 290 Hz mud, de-essing, faster compression (3.2:1, 4 ms attack) and a short 11/17 ms early-reflection "room", so it sounds like a voice in a space, not in a vacuum.

## 2. Sound design

Every sound is synthesised in `engine/audio/sfx.py` (numpy/scipy), so there are no samples, no licences and no paid services:
- whooshes and swishes (band sweeps through pink noise, stereo pass-by)
- risers and reverse "sucks"
- impacts (sub drop, transient, body, hall tail)
- glass shimmers and chimes (generic two-note chimes, not any platform's notification sound)
- interface foley: pops, clicks, data ticks, toggle
- a warm low swell

**101 cues** live in `projects/nexus-reel/sfx.json`. Each is anchored to a spoken word (`"s04_meet:nexus"`, offset in frames), so a re-voiced or re-timed project re-mixes without hand edits. The main moments:

| Moment | Sound |
|---|---|
| "hard." | low hit after a soft riser |
| Tools arrive on "tasks / meetings / data / ideas" | a swish plus a pitched pop each, panned to the panel's side |
| "Scattered… competing for your attention" | a spread whoosh, data ticks and four soft notification chimes, then a reverse suck into the point of light |
| "Meet Nexus" | three swishes converge, then the logo lock hit with a shimmer as the light sweeps the mark |
| Workspace | docking pops as modules land, a chime on "together", a push-in whoosh into the meeting |
| AI in action | highlight ticks and action-row pops; camera trucks get directional whooshes; data-point ticks and rising pops as the bars grow; toggle click; four ascending pops as the automation pulse passes each step; a chime on the result |
| "Everything connected / in sync" | thread zips, a riser into "sync", then a soft hit and shimmer as the sync ring leaves the core |
| "Less switching / less noise / more clarity" | app-switcher ticks, a suck into the Nexus tile, notification pops that dissolve, a calm chime, and an airy riser into the bright "clarity" shimmer |
| Thesis | soft low hit on the cut to night; stuttered ticks for the "more." echoes; a wide whoosh as the line opens on "room"; a warm swell under "matters." |
| End card | riser, logo hit, light-sweep shimmer, a three-note chime on "Work differently." |

**Ambience bed.** A detuned-saw harmonic drone with an air layer. Its harmony and brightness follow the story:

| Section | Harmony | Brightness |
|---|---|---|
| Problem | D minor, adding a ♭9 rub as the tools scatter | closed filter |
| "Meet Nexus" onward | D major (add 9) | opens |
| Lab scenes | G/D | brightest |
| "Clarity" | an open high voicing | dawn-bright |
| Thesis | back to minor, low | dark |
| End card | resolves to D major | closes |

It is drone-based sound design, not a music track.

**Mix** (`engine/audio/mix.py`):
- The bed is side-chain ducked 8 dB under the voice; SFX are ducked 3.5 dB.
- SFX share a hall send so they sit in one room.
- The SFX bus is high-passed at 40 Hz, because phones can't reproduce sub-bass and it only costs headroom.
- The master is gain-normalised to −14 LUFS with a 4× oversampled true-peak limiter.

Measured from the stems, while the voice is speaking:
- The bed sits a median **18.6 LU** under the voice.
- SFX exceed the voice only in pauses (the end-card logo hit lands in the gap after "Nexus.").

**Masking check:** Whisper transcribes the full mix with **0 % word error**, the same as the voice alone (`audio/nexus-reel/mix_report.json` lists every cue's resolved time).

**Limitation:** the sound design was built and balanced from measurements (loudness per stem over time, spectrum, ASR on the mix), not by listening. A human listen on phone speakers and on headphones is recommended before posting.

## 3. Layouts (9:16)

Safe area: key content stays inside y 250–1500 and x 70–1010, clear of the Reels caption, buttons and header overlays.

| Scene | Portrait composition |
|---|---|
| S01 | Statement in three left-aligned lines: "Building / something great / is *hard.*" |
| S02/S03 | The tools stack vertically in the 3D space. The camera's vertical field of view widens (56.7° → 87.7°) so the panels keep their landscape pixel size. The icon ring becomes an upright ellipse; captions and notifications move into the safe area. |
| S04 | The Stage3D field of view is widened to keep the mark's pixel scale; the match move lands on the portrait sidebar position. |
| S05 | The 1600-px app is framed on its main column and AI panel, then drifts to the modules as they dock. |
| S06 | Each bay's cards stack vertically, connectors loop through the side margin, and the automation runs top to bottom. Trucks move one frame width. |
| S07 | The module ring stands upright: a tall ellipse facing the camera, three rows around the core. |
| S08 | A compact switcher; the notifications and the "Today" card are centred; "More / *clarity.*" is stacked. |
| S09 | The thesis is set in short stacked lines; "matters." gets its own line at 250 px. |
| S10 | A stacked lockup: the mark above, the wordmark under it (rising reveal), the tagline below. |

**Timing adaptations for the 40 % faster read** (all derived from the word timestamps):
- The S02 statement clears before the first tool lands.
- The S03 collapse finishes before "Meet".
- S06 holds bay 2 until the insight line draws, and compresses bars and dots (the cursor goes straight to the toggle).
- S08's switcher merge and dissolves are faster.
- S09's "more." echoes play at double speed and line 1 clears before "It's about".
