import timeline from "./timeline.json";

/** SPARC palette (configuration/sparc.yaml). Magenta is a selective accent only. */
export const C = {
  void: "#080514",
  deep: "#170D45",
  royal: "#30106B",
  violet: "#7028D9",
  neon: "#B44CFF",
  magenta: "#F21B60",
  white: "#F5F3FF",
  dim: "rgba(245,243,255,0.55)",
} as const;

export const F = {
  display: "'Space Grotesk', Manrope, sans-serif",
  sans: "Manrope, Inter, sans-serif",
  mono: "'JetBrains Mono', monospace",
} as const;

export const W = 1080;
export const H = 1920;
export const FPS = timeline.fps;
export const TOTAL = timeline.durationInFrames;
export type SceneId = "S1" | "S2" | "S3" | "S4" | "S5" | "S6" | "S7";
export const SCENES = Object.fromEntries(timeline.scenes.map((s) => [s.id, s])) as Record<SceneId, (typeof timeline.scenes)[number]>;
const MARKS = timeline.marks as Record<string, number>;

/** Absolute frame of a sync mark (from the recorded narration). */
export const mark = (k: string): number => {
  if (!(k in MARKS)) throw new Error(`unknown mark ${k}`);
  return MARKS[k];
};
/** Whether a sync mark exists (optional sections are dropped from shorter cuts). */
export const hasMark = (k: string): boolean => k in MARKS;
/** Mark relative to the start of a scene (scenes render inside <Sequence from=scene.from>). */
export const rel = (scene: SceneId, k: string) => mark(k) - SCENES[scene].from;

/** Instagram safe zones for a 1080x1920 reel. */
export const SAFE = { top: 220, bottom: 1920 - 400, left: 60, right: 1080 - 130, subtitleY: 1390 };
