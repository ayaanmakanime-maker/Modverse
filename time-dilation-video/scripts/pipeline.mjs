// One command for the whole production:
//   npm install && npm run build
// narration (Kokoro TTS) -> intelligibility QC (Whisper) -> score + SFX -> FFmpeg mix/master
// -> Remotion frame render -> FFmpeg final encode + QC  =>  Time_Dilation_Final.mp4
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";

const ROOT = path.resolve(import.meta.dirname, "..");
if (!fs.existsSync(path.join(ROOT, "node_modules/remotion"))) {
  console.log("Installing dependencies (npm install)...");
  execFileSync("npm", ["install", "--no-audit", "--no-fund"], { stdio: "inherit", cwd: ROOT });
}
for (const bin of ["ffmpeg", "ffprobe"]) {
  try { execFileSync(bin, ["-version"], { stdio: "ignore" }); } catch { throw new Error(`${bin} not found: install FFmpeg (e.g. apt-get install -y ffmpeg)`); }
}
const step = (name, script, args = []) => {
  console.log(`\n=== ${name} ===`);
  const t0 = Date.now();
  execFileSync(process.execPath, [path.join(ROOT, "scripts", script), ...args], { stdio: "inherit", cwd: ROOT });
  console.log(`(${((Date.now() - t0) / 1000).toFixed(0)} s)`);
};

step("1/6 Narration: Kokoro TTS, word timings, scene timeline", "generate-narration.mjs");
step("2/6 Score and sound effects (procedural)", "generate-audio-bed.mjs");
step("3/6 Mix and master (FFmpeg: ducking, EQ, loudness)", "mix-audio.mjs");
step("4/6 Narration QC (Whisper transcription vs. script)", "verify-narration.mjs");
step("5/6 Render frames (Remotion + Three.js)", "render-video.mjs");
step("6/6 Final encode + QC (FFmpeg)", "encode.mjs", ["--target-mb", "92"]);
console.log("\nDone: Time_Dilation_Final.mp4");
