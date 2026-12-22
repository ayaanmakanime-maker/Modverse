import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
export const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");
const J = (p: string) => JSON.parse(readFileSync(join(ROOT, p), "utf8"));
export type SceneCfg = { id: string; start: number; end: number; line: string };
export const CFG = J("config/film.json") as { fps: number; frames: number; duration_s: number; render: { workers: number; crf_final: number; crf_preview: number; grain: number }; scenes: SceneCfg[]; cues: Record<string, number>; speech: [number, number][] };
export const FPS = CFG.fps, NFRAMES = CFG.frames;
const onFrame = (x: number) => Math.round(x * FPS) / FPS; // every cut lands exactly on a frame
export const SCENE_CFG = CFG.scenes.map((s) => ({ ...s, start: onFrame(s.start), end: onFrame(s.end) }));
const ENV: number[] = J("analysis/envelope.json").dbfs;
/** Loudness 0..1 of the recording at time t. */
export const loud = (t: number) => Math.max(0, Math.min(1, ((ENV[Math.max(0, Math.min(ENV.length - 1, Math.floor(t * 24 + 1e-6)))] ?? -60) + 24) / 15));
/** Mouth opening for a drawn speaker: only while a word is being spoken, shaped by loudness. */
export function talk(t: number) {
  const w = CFG.speech.find(([a, b]) => t >= a - 0.02 && t < b);
  if (!w) return 0;
  const u = (t - w[0]) / Math.max(0.12, w[1] - w[0]);
  return Math.max(0.12, loud(t) * (0.35 + 0.75 * Math.sin(Math.PI * Math.min(1, u * 0.85 + 0.12))));
}
export const cue = (n: string) => {
  if (!(n in CFG.cues)) throw new Error(`unknown cue ${n}`);
  return CFG.cues[n];
};
