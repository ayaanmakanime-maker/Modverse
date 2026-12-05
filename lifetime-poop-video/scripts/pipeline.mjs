// One command rebuilds the whole production from source:
//
//   npm run build                 (= node scripts/pipeline.mjs)
//   npm run build -- --skip-render   audio, subtitles and QC only (no frames / MP4)
//   npm run build -- --skip-qc       skip the Whisper intelligibility check
//
// Steps (each one is cached or deterministic, so re-runs are quick until the render):
//   0. checks: Node >= 20, FFmpeg/FFprobe on PATH, npm dependencies, Python venv (numpy + scipy)
//   1. facts    verify every on-screen number from the model assumptions  -> src/data/facts.json
//   2. voices   Kokoro TTS lines, word timings, lip-sync, timeline          -> public/audio/voice, timeline.json
//   3. audio    procedural SFX, ambience, music (Python)                    -> public/audio/stems
//   4. mix      FFmpeg mix + master to -14 LUFS                             -> master.wav, soundtrack, stems/*.flac
//   5. srt      subtitles from the word timings                             -> *_Subtitles.srt
//   6. qc       Whisper word-error-rate on every line and on the final mix  -> out/voice-qc.json
//   7. render   Remotion + Three.js frames                                  -> out/frames
//   8. encode   H.264/AAC MP4 (< 100 MB) + automated QC                     -> *_Final.mp4, out/final-qc.json
import fs from "node:fs";
import path from "node:path";
import { spawnSync } from "node:child_process";
import { checkFFmpeg } from "./lib/bin.mjs";

const ROOT = path.resolve(import.meta.dirname, "..");
const has = (f) => process.argv.includes(f);
const npm = process.platform === "win32" ? "npm.cmd" : "npm";
const run = (label, cmd, args) => {
  const t0 = Date.now();
  console.log(`\n=== ${label} ===`);
  const r = spawnSync(cmd, args, { cwd: ROOT, stdio: "inherit" });
  if (r.status !== 0) { console.error(`\n${label} failed (exit ${r.status})`); process.exit(r.status ?? 1); }
  console.log(`--- ${label}: ${((Date.now() - t0) / 1000).toFixed(0)} s`);
};

if (Number(process.versions.node.split(".")[0]) < 20) throw new Error("Node 20 or newer is required");
checkFFmpeg();
if (!fs.existsSync(path.join(ROOT, "node_modules/remotion"))) run("npm install", npm, ["install"]);
const node = process.execPath;
run("1. facts", node, ["scripts/verify-facts.mjs"]);
run("2. voices (Kokoro TTS)", node, ["scripts/generate-voices.mjs"]);
run("3. procedural audio (Python)", node, ["scripts/run-python.mjs", "audio/build_audio.py"]);
run("4. mix + master", node, ["scripts/mix-audio.mjs"]);
run("5. subtitles", node, ["scripts/make-srt.mjs"]);
if (!has("--skip-qc")) run("6. voice QC (Whisper)", node, ["scripts/verify-voices.mjs"]);
if (!has("--skip-render")) {
  run("7. render frames (Remotion + Three.js)", node, ["scripts/render-video.mjs"]);
  run("8. encode + QC", node, ["scripts/encode.mjs", "--target-mb", "94"]);
}
console.log("\nDone. Deliverables are in the project folder (see README.md).");
