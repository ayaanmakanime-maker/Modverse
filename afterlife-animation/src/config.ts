/** Central configuration (config/afterlife.json): timings, cues, cadence, palette, render and subtitle settings. */
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
export const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");
export const CFG = JSON.parse(readFileSync(join(ROOT, "config/afterlife.json"), "utf8"));
export const FPS: number = CFG.render.fps;
export const DURATION: number = CFG.audio.duration_s;
export const NFRAMES = Math.ceil(DURATION * FPS - 1e-9); // 2638 frames = 109.917 s >= audio
export const CUES: Record<string, number> = CFG.cues;
export const SCN: Record<string, { start: number; end: number; name: string; spoken: string }> = Object.fromEntries(
  CFG.scenes.map((s: { id: string }) => [s.id, s]),
);
export const cue = (n: string) => {
  const v = CUES[n];
  if (v === undefined) throw new Error(`unknown cue ${n}`);
  return v;
};
