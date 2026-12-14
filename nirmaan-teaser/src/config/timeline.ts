/**
 * Timing (frames at 60 fps). Scene windows and the audio/visual sync cues live in timeline.json, which the audio
 * generator (scripts/generate-audio.py) reads too, so picture and sound can never drift apart.
 * Every other animation time is in T below, in absolute frames.
 */
import tl from "./timeline.json";

export const FPS = tl.fps;
export const W = tl.width;
export const H = tl.height;
export const DURATION = tl.durationInFrames;
export type SceneId = "mystery" | "buildup" | "reveal" | "january";
export const SCENES = Object.fromEntries(tl.scenes.map((s) => [s.id, { ...s, dur: s.to - s.from }])) as Record<
  SceneId,
  { id: SceneId; name: string; from: number; to: number; dur: number }
>;
export const CUE = tl.cues;

/** Animation timings (absolute frames). */
export const T = {
  // Scene 1: something is coming
  line1: 22, // "SOMETHING BIG" emerges
  line2: 46, // "IS COMING."
  textOut: 100, // absorbed into the light as the camera pushes on
  sourceFlare: 112, // the energy source opens into the ribbons
  // Scene 2: the build-up
  ribbonsIn: 116,
  presents: 146, // SPARC PRESENTS
  presentsOut: 212,
  shardsIn: 150,
  converge: 214, // ribbons and fragments rush to the centre
  dark: CUE.silence, // near-silence and near-darkness
  // Scene 3: the reveal
  impact: CUE.impact,
  sweep: CUE.shimmer, // light sweep across the title, with the metallic shimmer
  tick: 258, // ’27
  nameEn: 292, // NIRMAAN ’27
  tagline: 312, // BUILD BEYOND BOUNDARIES
  // Scene 4: January 2027
  settle: 390, // title glides up into its poster position (30 frames)
  coming: 410, // after the glide, so the lines never cross the tagline
  january: 416,
  year: 422,
  logosTop: 398,
  logosCollab: 408,
  partners: 418,
  allIn: 444, // everything fully visible (7.4 s)
  echo: CUE.echo, // final glint with the echo
} as const;
