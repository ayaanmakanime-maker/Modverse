/** Scene timing (frames, 60 fps) and narration cue times, from src/config/production.json + src/audio/voiceover.json. */
import production from "./production.json";
import vo from "../audio/voiceover.json";

export const FPS = production.fps;
export const W = production.width;
export const H = production.height;
export const DURATION = production.durationInFrames;

export type SceneId = "hook" | "reveal" | "hackathon" | "challenge" | "rewards" | "timeline" | "eligibility" | "cta";
export const SCENES = Object.fromEntries(
  production.scenes.map((s) => [s.id, { ...s, dur: s.to - s.from }]),
) as Record<SceneId, { id: SceneId; name: string; from: number; to: number; dur: number }>;

type Word = { w: string; start: number; end: number };
const LINES = vo.lines as { scene: SceneId; text: string; start_s: number; end_s: number; words: Word[] }[];

/** Narration line of a scene, in frames relative to the scene start. */
export function voLine(scene: SceneId) {
  const l = LINES.find((x) => x.scene === scene)!;
  const f0 = SCENES[scene].from;
  return { start: Math.round(l.start_s * FPS) - f0, end: Math.round(l.end_s * FPS) - f0, text: l.text };
}

/**
 * Frame (relative to the scene start) at which the n-th occurrence of a spoken word begins (or ends, with edge "end").
 * Falls back to a proportional position in the line if the recogniser spelled the word differently.
 */
export function wordAt(scene: SceneId, word: string, opts: { n?: number; edge?: "start" | "end"; fallback?: number } = {}) {
  const l = LINES.find((x) => x.scene === scene)!;
  const f0 = SCENES[scene].from;
  const norm = (s: string) => s.toLowerCase().replace(/[^a-z0-9]/g, "");
  const hits = l.words.filter((w) => norm(w.w).startsWith(norm(word)));
  const hit = hits[(opts.n ?? 1) - 1];
  if (hit) return Math.round((opts.edge === "end" ? hit.end : hit.start) * FPS) - f0;
  const p = opts.fallback ?? 0.5;
  return Math.round((l.start_s + p * (l.end_s - l.start_s)) * FPS) - f0;
}
