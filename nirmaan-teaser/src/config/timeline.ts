/**
 * Timing at 60 fps. Two clocks:
 *  - real frames: what the viewer sees and hears. Scene windows and the audio/visual sync cues in timeline.json are
 *    real frames, and the audio generator (scripts/generate-audio.py) reads the same file, so picture and sound
 *    stay locked.
 *  - story frames: the animation's design clock. Every animation time in T below is a story frame. timeline.json's
 *    storyMap maps real -> story piecewise-linearly: a slow dark opening (the first 1.6 s plays about 5x slower),
 *    each scene stretched about 1.5x so every element has time to arrive, and the 0.5 s impact kept at 1:1 so it
 *    still lands hard.
 * Components read the story clock with useStoryFrame(); film grain keeps the real frame.
 */
import { useCurrentFrame } from "remotion";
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
/** Sync cues, in real frames. */
export const CUE = tl.cues;

const MAP = tl.storyMap as [number, number][];
function pw(x: number, from: 0 | 1, to: 0 | 1) {
  if (x <= MAP[0][from]) return MAP[0][to] + (x - MAP[0][from]);
  for (let i = 1; i < MAP.length; i++) {
    const a = MAP[i - 1], b = MAP[i];
    if (x <= b[from]) return a[to] + ((x - a[from]) / (b[from] - a[from])) * (b[to] - a[to]);
  }
  const l = MAP[MAP.length - 1];
  return l[to] + (x - l[from]);
}
/** real frame -> story frame (fractional) */
export const toStory = (real: number) => pw(real, 0, 1);
/** story frame -> real frame (fractional) */
export const toReal = (story: number) => pw(story, 1, 0);
/** The story clock: use this instead of useCurrentFrame() for every animation. */
export const useStoryFrame = () => toStory(useCurrentFrame());
const S = (realCue: number) => Math.round(toStory(realCue));
/** The construction's lock events (a beam group snaps into place), as story frames. Each one is also a note in the
 * score: scripts/generate-audio.py reads the same list from timeline.json. */
export const LOCKS: number[] = tl.locks.map((r) => toStory(r));

/** Animation timings (story frames). */
export const T = {
  // Scene 1: something is coming (opens in darkness)
  ignite: S(CUE.ignite), // the light ignites out of the dark, with a metal strike (real 0.8 s)
  compass: 11, // a compass draws construction circles around the light
  guides: 14, // straightedge guide lines through the light
  blueprint: S(CUE.blueprint), // the tower's blueprint sketches itself, bottom up (real 2.4 s)
  blueprintEnd: 116,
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
  keystone: toStory(CUE.keystone), // the last piece locks; a light pulse runs up the finished structure
  dark: S(CUE.silence), // near-silence and near-darkness
  // Scene 3: the reveal
  impact: S(CUE.impact),
  sweep: S(CUE.shimmer), // light sweep across the title, with the metallic shimmer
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
  allIn: 444, // everything fully visible (real 12.3 s)
  echo: S(CUE.echo), // final glint with the echo
} as const;
