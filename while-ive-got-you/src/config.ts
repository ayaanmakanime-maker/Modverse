/** Central configuration (config/film.json): timeline, word cues, dialogue windows, render settings. */
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
export const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");
export const CFG = JSON.parse(readFileSync(join(ROOT, "config/film.json"), "utf8"));
export const FPS: number = CFG.render.fps;
export const NFRAMES: number = CFG.render.frames; // 2431 frames = 101.29 s >= audio (101.257 s)
export const CUES: Record<string, number> = CFG.cues;
/** Snap a time to the frame grid: config/film.json stores times rounded to 4 decimals (4.1667 for frame 100). */
const onFrame = (x: number) => Math.round(x * FPS) / FPS;
export const SCN: Record<string, { start: number; end: number; name: string; spoken: string }> = Object.fromEntries(
  CFG.scenes.map((s: { id: string; start: number; end: number }) => [s.id, { ...s, start: onFrame(s.start), end: onFrame(s.end) }]),
);
export const cue = (n: string) => {
  const v = CUES[n];
  if (v === undefined) throw new Error(`unknown cue ${n}`);
  return v;
};
const ENV: number[] = JSON.parse(readFileSync(join(ROOT, "analysis/envelope.json"), "utf8")).dbfs;
const DIALOGUE: { who: string; from: number; to: number }[] = CFG.dialogue;
/** Mouth opening 0..1 for a character at absolute time t: follows the narration's loudness inside that character's quoted lines. */
export function talk(who: string, t: number): number {
  const d = DIALOGUE.find((x) => x.who === who && t >= x.from - 0.04 && t <= x.to + 0.04);
  if (!d) return 0;
  const db = ENV[Math.max(0, Math.min(ENV.length - 1, Math.floor(t * 12)))];
  return Math.max(0, Math.min(1, (db + 34) / 18));
}
