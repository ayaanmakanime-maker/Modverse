// FFmpeg / FFprobe binaries: the system ones on PATH (e.g. `brew install ffmpeg` on macOS,
// `apt-get install ffmpeg` on Linux), or FFMPEG / FFPROBE environment overrides.
import { execFileSync } from "node:child_process";
const has = (bin) => { try { execFileSync(bin, ["-version"], { stdio: "ignore" }); return true; } catch { return false; } };
export const FFMPEG = process.env.FFMPEG || "ffmpeg";
export const FFPROBE = process.env.FFPROBE || "ffprobe";
export function checkFFmpeg() {
  for (const b of [FFMPEG, FFPROBE]) if (!has(b)) throw new Error(`${b} not found. Install FFmpeg (macOS: brew install ffmpeg; Linux: apt-get install ffmpeg).`);
}
