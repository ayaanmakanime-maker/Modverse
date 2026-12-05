# How Much Poop and Pee Do You Produce Before You Die?

A 3D animated comedy-science short for Reels / Shorts / TikTok: 1080×1920, 60 fps, about 2 min 58 s,
stereo, mastered to −14 LUFS. Everything is free and runs locally: **Remotion + React + TypeScript +
Three.js** for the picture, **Kokoro TTS** for the voices, **Python (NumPy/SciPy)** for the
procedural score and sound effects, and **FFmpeg** for mixing, mastering and encoding. There are no
paid APIs, no accounts and no stock assets.

## Deliverables (this folder)

| File | What |
| --- | --- |
| `Your_Lifetime_Poop_And_Pee_Final.mp4` | The film: H.264 High + AAC 256 kb/s, BT.709, faststart, < 100 MB |
| `Your_Lifetime_Poop_And_Pee_Subtitles.srt` | Closed captions (speaker labels, ≤ 2 lines × 42 chars), timed to the word |
| `Your_Lifetime_Poop_And_Pee_Soundtrack.wav` | Final stereo mix, 48 kHz / 16-bit |
| `stems/` | narration, dialogue, music, sfx, ambience (FLAC, 48 kHz) for re-mixing |
| `public/audio/voice/` | Every voice line as its own WAV (numbered, scene, line, character) |
| `REFERENCES.md` | Source paper, assumptions, every number derived |
| `LICENSES.md` | Licences and asset provenance |
| `SOCIAL.md` | Title options, description, hashtags |
| `src/`, `scripts/`, `audio/` | The editable project |

## One command

```bash
cd lifetime-poop-video
npm run build      # installs dependencies if needed, then runs the whole pipeline
```

Requirements: Node 20+, Python 3.10+ and FFmpeg on `PATH` (macOS: `brew install node python ffmpeg`).
The first run creates `.venv` with numpy + scipy and downloads the Kokoro-82M and Whisper-small ONNX
models from Hugging Face (free, no key). On a MacBook Air the render uses ANGLE on the Apple GPU
(Metal) and 2–3 browser tabs, picked from free memory. Set `RENDER_CONCURRENCY=1` on an 8 GB
machine if it runs short of memory.

| Step | Command | Output |
| --- | --- | --- |
| 1 | `npm run facts` | Checks every on-screen number from the assumptions (mass vs mass, volume vs volume) → `src/data/facts.json` |
| 2 | `npm run voices` | Kokoro TTS, 9 characters, 51 lines, word timings from the model's own phoneme durations, lip-sync envelopes → `src/data/timeline.json` (the single source of truth for picture, captions and sound) |
| 3 | `npm run audio` | Procedural SFX (~50 types, ~490 cues), room ambiences and a 12-section score, all placed from the timeline → `public/audio/stems/` |
| 4 | `npm run mix` | Voice EQ / de-ess / compression, music carved at 2–4 kHz and sidechain-ducked under speech, two-pass loudness normalisation and true-peak limiting |
| 5 | `npm run srt` | Subtitles from the word timings |
| 6 | `npm run qc:voices` | Whisper transcribes every line and the final mix; word error rate vs the script → `out/voice-qc.json` |
| 7 | `npm run render` | Remotion renders the frames (Three.js/WebGL) → `out/frames/` |
| 8 | `npm run encode` | MP4 + automated QC (format, frame count, duration, black/frozen frames, silence, loudness) → `out/final-qc.json` |

`npm run build -- --skip-render` rebuilds only the audio, subtitles and QC. Steps are cached or
deterministic (seeded noise), so re-runs are fast until the render.

Other commands:

* `npm run studio`: interactive Remotion Studio with sound.
* `npm run preview -- out/sheet.png hook:3 pool:6.5 140`: a contact sheet of stills, given as scene:seconds or absolute seconds.
* `npm run check`: type-check.

## Editing

* **Words**: `scripts/script.mjs`. `{Shown|spoken}` displays one thing and pronounces another
  (e.g. `{40,880 litres|forty thousand eight hundred and eighty litres}`). Named beats such as
  `button: "l3.w:Activate"` tie animation and sound cues to words, so edits re-time everything.
* **Cast and voices**: `CAST` in `scripts/script.mjs` (Kokoro voice, speed, pitch, label colour).
* **Scenes**: `src/scenes/S01Hook.tsx` … `S12Finale.tsx`. Shared 3D building blocks live in
  `src/components/three/` (toon characters, props, stage with lights, DOF and bloom), and the
  captions and overlays in `src/components/`.
* **Sound**: effects in `audio/sfx.py`, instruments and sequencer in `audio/music.py`, and the
  cue sheet, ambiences and per-scene music in `audio/build_audio.py`.

## Production notes

* **Picture**: PBR materials with a RoomEnvironment probe, PCF shadows, fog, instancing (273
  bathtubs, 5,200 bottles, burger and poop piles), a three.js EffectComposer pass for depth of
  field and bloom, dynamic camera paths, and DOM overlays pinned to 3D points.
* **Captions**: bold white with an outline, numbers in yellow, a pop on punchlines, at most
  two lines, kept clear of the platform UI.
* **Voices**: distinct Kokoro stock voices per character (no real person is imitated). Old
  Bob is pitched down with a gentle wobble. Characters are panned to where they stand.
* **Sound**: every effect is placed on a picture event, and none are random filler. The music
  changes style per scene and drops out right before punchlines. Each room has its own reverb
  send. Moving sources (fleeing customers, the sprinting lifeguard) use a Doppler renderer
  with real propagation delay. The finale ends in a tape-stop as the world is flushed.

## Verification results

See `out/voice-qc.json` and `out/final-qc.json` after a build. Results for the committed render:

| Check | Result |
| --- | --- |
| Format | H.264 High, 1080×1920, 60 fps, yuv420p BT.709, 10,679 frames, 3.9 Mb/s; AAC 48 kHz stereo |
| Duration / size | 177.98 s (2:58); 92.9 MB |
| Loudness | −14.0 LUFS integrated, −1.4 dBTP true peak (after AAC); master WAV −14.0 LUFS / −1.5 dBTP, LRA 6 LU |
| Picture | no black segments, no frozen stretches ≥ 2 s; all 12 scenes spot-checked at full resolution |
| Audio | no silences ≥ 1.5 s; audio and video streams both 177.98 s |
| Speech (Whisper small.en) | voice lines 1.5 % WER, final mix 2.7 % WER over 401 words; the remaining "errors" are spelling and number formatting (e.g. "3700 and 38") |
| Facts | every on-screen number recomputed from the assumptions by `npm run facts` |

QC caught and fixed during production: old Bob's line came out as a full-scale burst (FFmpeg's
biquad filters after `vibrato` went unstable, so the EQ now runs first). Line-initial words were
swallowed at the fast narration pace ("Your body" → "Our body"), fixed with a short TTS run-up
and energy-aware trimming. "SUVs" was mispronounced. Fireworks were masking old Bob's line in
the mix, so they are now pushed back under it.

## Science

The numbers come from **Rose et al. (2015)**: median 128 g of faeces and 1.42 L of urine per
person per day. The film assumes 80 years × 365 days at the adult rate (children produce less;
this is shown on screen). Totals: **3,737.6 kg** of faeces and **40,880 L** of urine. All
comparisons and their arithmetic are in `REFERENCES.md`. The master prompt's narration was trimmed
a little to fit the 3-minute limit. The character dialogue is verbatim.
