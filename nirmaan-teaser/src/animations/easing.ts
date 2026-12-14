/**
 * Easing and springs. Curves come from Motion (motiondivision/motion): cubicBezier, backOut, circOut, anticipate and
 * the physical spring generator, sampled at the Remotion frame, so every value is a pure function of the frame.
 */
import { anticipate, backOut, circInOut, circOut, cubicBezier, spring } from "motion";

export type Ease = (t: number) => number;

export const ease = {
  linear: (t: number) => t,
  /** Apple-like long-tail deceleration for arrivals. */
  out: cubicBezier(0.16, 1, 0.3, 1) as Ease,
  /** Expressive arrival for headlines. */
  outExpo: cubicBezier(0.19, 1, 0.22, 1) as Ease,
  inOut: cubicBezier(0.65, 0, 0.35, 1) as Ease,
  /** Camera moves: soft start, long settle. */
  cinematic: cubicBezier(0.45, 0.05, 0.15, 1) as Ease,
  in: cubicBezier(0.55, 0, 1, 0.45) as Ease,
  backOut: backOut as Ease,
  circOut: circOut as Ease,
  circInOut: circInOut as Ease,
  anticipate: anticipate as Ease,
};

const springCache = new Map<string, ReturnType<typeof spring>>();
/**
 * Restrained physical spring from Motion, evaluated at `frames` after its start (0 before it starts).
 * Defaults are critically-damped-ish: a little life, no wobble.
 */
export function springAt(frames: number, fps: number, o: { stiffness?: number; damping?: number; mass?: number } = {}) {
  if (frames <= 0) return 0;
  const key = `${o.stiffness ?? 140}|${o.damping ?? 22}|${o.mass ?? 1}`;
  let g = springCache.get(key);
  if (!g) {
    g = spring({ keyframes: [0, 1], stiffness: o.stiffness ?? 140, damping: o.damping ?? 22, mass: o.mass ?? 1 });
    springCache.set(key, g);
  }
  return g.next((frames / fps) * 1000).value as number;
}
