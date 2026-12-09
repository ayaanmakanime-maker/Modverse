import { ease as E, Ease } from "./easing";

/** Clamped tween from frame f0..f1 mapping to a..b with an easing curve. */
export function tween(frame: number, f0: number, f1: number, a = 0, b = 1, easing: Ease = E.expoOut): number {
  if (f1 === f0) return frame >= f1 ? b : a;
  const t = (frame - f0) / (f1 - f0);
  if (t <= 0) return a;
  if (t >= 1) return b;
  return a + (b - a) * easing(t);
}

/** Progress 0..1 between two frames. */
export const prog = (frame: number, f0: number, f1: number, easing: Ease = E.linear) => tween(frame, f0, f1, 0, 1, easing);

/** Multi-keyframe interpolation: keys = [[frame, value, easeIntoThisKey?], ...]. */
export function keys(frame: number, k: Array<[number, number, Ease?]>): number {
  if (frame <= k[0][0]) return k[0][1];
  for (let i = 1; i < k.length; i++) {
    const [f1, v1, e] = k[i];
    const [f0, v0] = k[i - 1];
    if (frame <= f1) return tween(frame, f0, f1, v0, v1, e ?? E.cinematic);
  }
  return k[k.length - 1][1];
}

export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const clamp = (v: number, lo = 0, hi = 1) => Math.min(hi, Math.max(lo, v));

/** In-then-out envelope: rises over [a,b], holds, falls over [c,d]. */
export function envelope(frame: number, a: number, b: number, c: number, d: number, ein: Ease = E.expoOut, eout: Ease = E.exit) {
  if (frame < c) return tween(frame, a, b, 0, 1, ein);
  return tween(frame, c, d, 1, 0, eout);
}

/** Stagger helper: start frame for item i. */
export const stagger = (start: number, i: number, step: number) => start + i * step;

/** Interpolate two hex colours. */
export function mixColor(a: string, b: string, t: number): string {
  const pa = parseInt(a.slice(1), 16), pb = parseInt(b.slice(1), 16);
  const ch = (p: number, s: number) => (p >> s) & 255;
  const m = (s: number) => Math.round(lerp(ch(pa, s), ch(pb, s), clamp(t)));
  return `rgb(${m(16)}, ${m(8)}, ${m(0)})`;
}
