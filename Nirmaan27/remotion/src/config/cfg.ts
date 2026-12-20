/** Central configuration: every event fact, colour, timing and layout value comes from config/nirmaan27.json. */
import raw from "../../../config/nirmaan27.json";

export const CFG = raw;
export const EVENT = raw.event;
export const COPY = raw.copy;
export const PANELS = raw.panels;
export const C = raw.brand.colors;
export const LOGOS = raw.brand.logos;
export const FPS = raw.video.fps;
export const W = raw.video.width;
export const H = raw.video.height;
export const DURATION = raw.video.durationInFrames;
export const DURATION_EXT = raw.video.extendedDurationInFrames;
export const SAFE = raw.video.safe;
export const ORBIT = raw.orbit;

type ShotId = "hook" | "question" | "reveal" | "orbit" | "collapse" | "celestial" | "cta" | "endcard";
export const SHOT = Object.fromEntries(raw.shots.map((s) => [s.id, s])) as Record<ShotId, (typeof raw.shots)[number]>;
export const sec = (s: number) => Math.round(s * FPS);
/** Audio cue times (seconds) converted to frames. */
export const CUE = Object.fromEntries(Object.entries(raw.audio.cues).map(([k, v]) => [k, v * FPS])) as Record<keyof typeof raw.audio.cues, number>;

export const SANS = "Inter, sans-serif";
export const SERIF = "'Cormorant Garamond', serif";

export const rgba = (hex: string, a: number) => {
  const n = parseInt(hex.slice(1), 16);
  return `rgba(${(n >> 16) & 255},${(n >> 8) & 255},${n & 255},${a})`;
};

/** Reference-format cut (shot order and timing of the user-supplied reference, NIRMAAN content). */
export const FMT = raw.format;
type FmtShot = keyof typeof raw.format.shots;
export const FS = Object.fromEntries(Object.entries(raw.format.shots).map(([k, v]) => [k, { from: v[0], to: v[1] }])) as Record<FmtShot, { from: number; to: number }>;
export const fmtShot = (f: number): FmtShot => (Object.keys(FS) as FmtShot[]).find((k) => f >= FS[k].from && f < FS[k].to) ?? "endcard";
