/**
 * Motion engine: easing curves.
 *
 * Deliberately not one curve for everything. Each named curve has a job:
 *  - expoOut      fast arrival, long settle (the reference's signature arrival)
 *  - quintOut     slightly softer arrival for secondary elements
 *  - cinematic    asymmetric in-out for camera moves (gentle start, long glide)
 *  - anticipate   tiny pull-back before the move (anticipation, no overshoot)
 *  - settle       arrival with a sub-1% follow-through, no visible bounce
 *  - linear       for continuous drift only
 */
export type Ease = (t: number) => number;

const clamp01 = (t: number) => (t < 0 ? 0 : t > 1 ? 1 : t);

/** CSS-style cubic-bezier, solved with Newton-Raphson + bisection fallback. */
export function bezier(x1: number, y1: number, x2: number, y2: number): Ease {
  const cx = 3 * x1, bx = 3 * (x2 - x1) - cx, ax = 1 - cx - bx;
  const cy = 3 * y1, by = 3 * (y2 - y1) - cy, ay = 1 - cy - by;
  const sx = (t: number) => ((ax * t + bx) * t + cx) * t;
  const sy = (t: number) => ((ay * t + by) * t + cy) * t;
  const dx = (t: number) => (3 * ax * t + 2 * bx) * t + cx;
  return (x: number) => {
    x = clamp01(x);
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
  linear: ((t) => clamp01(t)) as Ease,
  expoOut: ((t) => { t = clamp01(t); return t === 1 ? 1 : 1 - Math.pow(2, -10 * t); }) as Ease,
  quintOut: ((t) => 1 - Math.pow(1 - clamp01(t), 5)) as Ease,
  cubicOut: ((t) => 1 - Math.pow(1 - clamp01(t), 3)) as Ease,
  quadInOut: ((t) => { t = clamp01(t); return t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2; }) as Ease,
  expoIn: ((t) => { t = clamp01(t); return t === 0 ? 0 : Math.pow(2, 10 * t - 10); }) as Ease,
  quartIn: ((t) => Math.pow(clamp01(t), 4)) as Ease,
  /** Camera glide: soft start, long decelerating tail. */
  cinematic: bezier(0.45, 0.0, 0.12, 1.0),
  /** Symmetric, heavy in-out for match moves. */
  heavyInOut: bezier(0.76, 0.0, 0.24, 1.0),
  /** Editorial type arrival — like expoOut but with a gentler first frames. */
  typeIn: bezier(0.16, 0.84, 0.3, 1.0),
  /** Exit acceleration. */
  exit: bezier(0.55, 0.0, 0.85, 0.35),
  /** Anticipation: dips ~4% below 0 before moving (no overshoot at the end). */
  anticipate: ((t) => {
    t = clamp01(t);
    const a = 0.18;
    if (t < a) return -0.035 * Math.sin((Math.PI * t) / a);
    return 1 - Math.pow(1 - (t - a) / (1 - a), 4);
  }) as Ease,
  /** Arrival with ~0.6% follow-through then settle. */
  settle: ((t) => { t = clamp01(t); const base = 1 - Math.pow(1 - t, 4); return base + Math.sin(t * Math.PI) * 0.006 * t; }) as Ease,
} as const;
