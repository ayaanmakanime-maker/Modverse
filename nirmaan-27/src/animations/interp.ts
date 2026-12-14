/** Frame-driven interpolation helpers and seeded randomness (no wall clock, no Math.random). */
import { Ease, ease } from "./easing";

export const clamp = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const inv = (a: number, b: number, x: number) => clamp((x - a) / (b - a));

/** 0 -> 1 between frames a and b with an easing. */
export const tween = (f: number, a: number, b: number, e: Ease = ease.out) => e(inv(a, b, f));

/** Fade/slide envelope: in over [a,b], out over [c,d]. */
export const env = (f: number, a: number, b: number, c = Infinity, d = Infinity, ei: Ease = ease.out, eo: Ease = ease.in) =>
  Math.min(ei(inv(a, b, f)), 1 - eo(inv(c, d, f)));

/** Velocity of a tweened value (units per frame), used for motion blur. */
export const vel = (fn: (f: number) => number, f: number) => fn(f + 0.5) - fn(f - 0.5);

/** mulberry32: deterministic PRNG. */
export function rng(seed: number) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
export const hash = (n: number) => {
  const x = Math.sin(n * 127.1 + 311.7) * 43758.5453;
  return x - Math.floor(x);
};
