# Time Dilation: Why Time Is an Illusion of Perspective

A ~2-minute vertical (1080×1920, 60 fps) cinematic explainer for Reels / Shorts,
produced entirely with free, local tools: **Remotion + React + TypeScript + Three.js**
for visuals, **Kokoro TTS** for narration, and **FFmpeg** for mixing, mastering and the final encode.

Output: `Time_Dilation_Final.mp4`

## One command

```bash
cd time-dilation-video
npm run build        # installs dependencies if needed, then runs the full pipeline
```

Requires Node 20+ and FFmpeg on `PATH`. The first run downloads the Kokoro-82M
and Whisper-small ONNX models from Hugging Face (free, no account or API key).

| Step | Script | What it does |
| --- | --- | --- |
| 1 | `generate-narration.mjs` | Kokoro TTS (voice `am_michael`), one WAV per scene. Word timings come from the model's own phoneme durations (timestamped ONNX export); scene lengths, captions and animation cues are derived from them, and the speed auto-fits the film into ~2 minutes. |
| 2 | `generate-audio-bed.mjs` | Procedurally synthesised ambient score (per-scene chord pads, sub drone, shimmer, reverb) and SFX (whooshes, riser, impacts, clock ticks, chime). |
| 3 | `mix-audio.mjs` | FFmpeg: voice EQ / de-ess / compression, music sidechain-ducked under the voice (about −11 dB), two-pass loudness normalisation to −14 LUFS / −1.5 dBTP. |
| 4 | `verify-narration.mjs` | QC: transcribes every scene and the final mix with Whisper and reports word error rate against the script. |
| 5 | `render-video.mjs` | Remotion renders all frames (Three.js on SwiftShader, so no GPU needed). |
| 6 | `encode.mjs` | FFmpeg final encode (H.264 High, BT.709, AAC) plus automated QC: format, frame count, duration, black/frozen-frame detection, loudness. |

Other commands: `npm run studio` (interactive preview), `npm run preview -- out/sheet.png 12 40.5 80`
(contact sheet of stills at the given seconds), `npm run check` (type-check).

## Structure

```
scripts/narration-script.mjs   narration text ({Δt|delta t} = shown | spoken)
src/data/timeline.json         generated: scenes, word timings, captions
src/Video.tsx                  scene sequencing, cross-fades, captions, vignette
src/scenes/*.tsx               the seven scenes
src/components/three/          starfield, nebula, Earth, spacecraft, grids, black hole
src/components/overlay.tsx     clocks, KaTeX equations, cards, labels
src/lib/textures.ts            procedurally baked textures (nebula, Earth, clouds)
```

## Scientific notes

* Special relativity: Δt = γΔτ with γ = 1/√(1 − v²/c²). Values shown: γ(0.5c) = 1.15,
  γ(0.9c) = 2.29, γ(0.99c) = 7.09, γ(0.999c) = 22.37. The hook's 1 year vs 10 years
  corresponds to γ ≈ 10 (v ≈ 0.995c).
* The light clock uses v = 0.6c, an exact 3-4-5 triangle (γ = 1.25). The derivation is
  (cΔt/2)² = (cΔτ/2)² + (vΔt/2)².
* The film never says a moving observer feels their own clock slow down: every comparison
  is labelled by frame, and scene 2 states the symmetry (each clock ticks normally for its owner).
* General relativity: Δτ = Δt √(1 − 2GM/(rc²)) for a static clock outside a non-rotating,
  uncharged (Schwarzschild) black hole, relative to a distant observer. Rates shown:
  r = 4 rₛ → 0.87×, 1.25 rₛ → 0.45×, 1.01 rₛ → 0.10×.
* GPS: about +45 µs/day (gravity, GR) and −7 µs/day (speed, SR) give a net ≈ +38 µs/day
  relative to ground clocks. 38 µs × c ≈ 11 km of range error per day if uncorrected.
