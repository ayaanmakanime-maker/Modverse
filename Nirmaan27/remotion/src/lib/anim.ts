/** Frame-pure animation helpers: easing curves, interpolation and seeded randomness (no wall clock, no Math.random). */
export type Ease = (t: number) => number;

/** CSS-style cubic bezier easing (Newton iterations with a bisection fallback). */
export function bezier(x1: number, y1: number, x2: number, y2: number): Ease {
  const cx = 3 * x1, bx = 3 * (x2 - x1) - cx, ax = 1 - cx - bx;
  const cy = 3 * y1, by = 3 * (y2 - y1) - cy, ay = 1 - cy - by;
  const sx = (t: number) => ((ax * t + bx) * t + cx) * t;
  const sy = (t: number) => ((ay * t + by) * t + cy) * t;
  const dx = (t: number) => (3 * ax * t + 2 * bx) * t + cx;
  return (x: number) => {
    if (x <= 0) return 0;
    if (x >= 1) return 1;
    let t = x;
    for (let i = 0; i < 8; i++) {
      const e = sx(t) - x;
      if (Math.abs(e) < 1e-6) return sy(t);
      const d = dx(t);
      if (Math.abs(d) < 1e-6) break;
      t -= e / d;
    }
    let lo = 0, hi = 1;
    t = x;
    for (let i = 0; i < 30; i++) {
      const v = sx(t);
      if (Math.abs(v - x) < 1e-6) break;
      if (v < x) lo = t; else hi = t;
      t = (lo + hi) / 2;
    }
    return sy(t);
  };
}

export const ease = {
  linear: (t: number) => t,
  out: bezier(0.16, 1, 0.3, 1),
  outExpo: bezier(0.19, 1, 0.22, 1),
  inOut: bezier(0.65, 0, 0.35, 1),
  cinematic: bezier(0.45, 0.05, 0.15, 1),
  in: bezier(0.55, 0, 1, 0.45),
  inCubic: bezier(0.32, 0, 0.67, 0),
  sine: (t: number) => 0.5 - 0.5 * Math.cos(Math.PI * t),
};

export const clamp = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const inv = (a: number, b: number, x: number) => clamp((x - a) / (b - a));
export const smooth = (a: number, b: number, x: number) => {
  const t = inv(a, b, x);
  return t * t * (3 - 2 * t);
};
/** 0 -> 1 between frames a and b with an easing. */
export const tween = (f: number, a: number, b: number, e: Ease = ease.out) => e(inv(a, b, f));
/** Envelope: in over [a,b], out over [c,d]. */
export const env = (f: number, a: number, b: number, c = Infinity, d = Infinity, ei: Ease = ease.out, eo: Ease = ease.in) =>
  Math.min(ei(inv(a, b, f)), Number.isFinite(c) ? 1 - eo(inv(c, d, f)) : 1); // (no fade-out: avoid Inf - Inf = NaN)

export type V3 = [number, number, number];
export const v3lerp = (a: V3, b: V3, t: number): V3 => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];

/** mulberry32 */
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
/** Smooth 1D value noise in [-1, 1]. */
export const noise1 = (x: number, seed = 0) => {
  const i = Math.floor(x), f = x - i;
  const a = hash(i + seed * 101.3) * 2 - 1, b = hash(i + 1 + seed * 101.3) * 2 - 1;
  const u = f * f * (3 - 2 * f);
  return a + (b - a) * u;
};
