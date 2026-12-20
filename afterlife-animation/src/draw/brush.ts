/**
 * Hand-drawn 2D toolkit. Everything is drawn in screen pixels (1080x1920) from local drawings mapped through 2D affine
 * transforms. Lines are filled variable-width brush strokes (pressure taper + slight wobble). "Boil" re-jitters the
 * control points for every new drawing (every 2 frames), like redrawn pencil lines. Shapes get flat fills, hard-edged
 * cel shadows, an optional rim light and an organic outline that is heavier on the shadow side.
 */
import type { SKRSContext2D } from "@napi-rs/canvas";
import { hash, noise1 } from "../utilities/math";

export type G = SKRSContext2D;
export type Pt = [number, number];
export const W = 1080, H = 1920;

export class Xf {
  constructor(public a = 1, public b = 0, public c = 0, public d = 1, public e = 0, public f = 0) {}
  static T(x: number, y: number) { return new Xf(1, 0, 0, 1, x, y); }
  static R(r: number) { const c = Math.cos(r), s = Math.sin(r); return new Xf(c, s, -s, c, 0, 0); }
  static S(x: number, y = x) { return new Xf(x, 0, 0, y, 0, 0); }
  /** this * o (apply o first, then this) */
  mul(o: Xf) {
    return new Xf(this.a * o.a + this.c * o.b, this.b * o.a + this.d * o.b, this.a * o.c + this.c * o.d, this.b * o.c + this.d * o.d,
      this.a * o.e + this.c * o.f + this.e, this.b * o.e + this.d * o.f + this.f);
  }
  t(x: number, y: number) { return this.mul(Xf.T(x, y)); }
  r(rad: number) { return this.mul(Xf.R(rad)); }
  s(x: number, y = x) { return this.mul(Xf.S(x, y)); }
  p(p: Pt): Pt { return [this.a * p[0] + this.c * p[1] + this.e, this.b * p[0] + this.d * p[1] + this.f]; }
  ps(ps: Pt[]): Pt[] { return ps.map((q) => this.p(q)); }
  get scale() { return Math.sqrt(Math.abs(this.a * this.d - this.b * this.c)); }
  get flip() { return this.a * this.d - this.b * this.c < 0; }
}

/** Global drawing state for the current frame. */
export const DS = { drawing: 0, light: [-0.55, -0.8] as Pt, boil: 1 };

export const lerpP = (a: Pt, b: Pt, t: number): Pt => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];
export const addP = (a: Pt, b: Pt): Pt => [a[0] + b[0], a[1] + b[1]];

/** Centripetal-ish Catmull-Rom sampling. round 0 = polygon, 1 = full spline. */
export function smooth(pts: Pt[], closed: boolean, n = 6, round = 1): Pt[] {
  if (pts.length < 3 || round <= 0) return closed ? [...pts] : [...pts];
  const out: Pt[] = [];
  const N = pts.length;
  const get = (i: number) => (closed ? pts[((i % N) + N) % N] : pts[Math.max(0, Math.min(N - 1, i))]);
  const segs = closed ? N : N - 1;
  for (let i = 0; i < segs; i++) {
    const p0 = get(i - 1), p1 = get(i), p2 = get(i + 1), p3 = get(i + 2);
    for (let k = 0; k < n; k++) {
      const t = k / n, t2 = t * t, t3 = t2 * t;
      const x = 0.5 * (2 * p1[0] + (-p0[0] + p2[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3);
      const y = 0.5 * (2 * p1[1] + (-p0[1] + p2[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3);
      const lx = p1[0] + (p2[0] - p1[0]) * t, ly = p1[1] + (p2[1] - p1[1]) * t;
      out.push([lx + (x - lx) * round, ly + (y - ly) * round]);
    }
  }
  if (!closed) out.push(pts[N - 1]);
  return out;
}
/** Re-drawn line jitter: control points move a little with every new drawing. */
export function boil(pts: Pt[], amp: number, seed: number): Pt[] {
  if (amp <= 0) return pts;
  const d = DS.drawing;
  return pts.map((p, i) => [p[0] + (hash(seed * 7.31 + i * 1.37 + d * 3.17) - 0.5) * 2 * amp, p[1] + (hash(seed * 3.77 + i * 2.11 + d * 5.29) - 0.5) * 2 * amp]);
}
export function pathOf(g: G, pts: Pt[], closed = true) {
  g.beginPath();
  pts.forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])));
  if (closed) g.closePath();
}

export type StrokeOpt = { w: number; col: string; taper?: [number, number]; closed?: boolean; seed?: number; wobble?: number; boil?: number; round?: number; shadowSide?: number; alpha?: number };
/** A brush stroke: filled ribbon with pressure taper and slight width wobble. */
export function stroke(g: G, ctrl: Pt[], o: StrokeOpt) {
  if (ctrl.length < 2 || o.w <= 0.05) return;
  const seed = o.seed ?? 1;
  const pts0 = boil(ctrl, (o.boil ?? 0.9) * DS.boil, seed);
  const pts = ctrl.length >= 3 ? smooth(pts0, !!o.closed, 7, o.round ?? 1) : pts0;
  if (o.closed) pts.push(pts[0]);
  const n = pts.length;
  const L: number[] = [0];
  for (let i = 1; i < n; i++) L.push(L[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
  const tot = L[n - 1] || 1;
  const [ta, tb] = o.taper ?? (o.closed ? [0, 0] : [0.25, 0.3]);
  const left: Pt[] = [], right: Pt[] = [];
  const lx = DS.light[0], ly = DS.light[1];
  for (let i = 0; i < n; i++) {
    const a = pts[Math.max(0, i - 1)], b = pts[Math.min(n - 1, i + 1)];
    let nx = -(b[1] - a[1]), ny = b[0] - a[0];
    const nl = Math.hypot(nx, ny) || 1;
    nx /= nl; ny /= nl;
    const u = L[i] / tot;
    let w = o.w;
    if (ta > 0 && u < ta) w *= 0.25 + 0.75 * Math.sin((u / ta) * Math.PI / 2);
    if (tb > 0 && u > 1 - tb) w *= 0.25 + 0.75 * Math.sin(((1 - u) / tb) * Math.PI / 2);
    w *= 1 + (o.wobble ?? 0.18) * noise1(L[i] / 26 + seed * 3.1 + DS.drawing * 0.37, seed);
    if (o.shadowSide) {
      // heavier line where the outline faces away from the light
      const k = -(nx * lx + ny * ly);
      w *= 1 + o.shadowSide * Math.max(-0.4, k);
    }
    const hw = Math.max(0.2, w / 2);
    left.push([pts[i][0] + nx * hw, pts[i][1] + ny * hw]);
    right.push([pts[i][0] - nx * hw, pts[i][1] - ny * hw]);
  }
  g.fillStyle = o.col;
  const al = g.globalAlpha;
  if (o.alpha !== undefined) g.globalAlpha = al * o.alpha;
  g.beginPath();
  left.forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])));
  for (let i = right.length - 1; i >= 0; i--) g.lineTo(right[i][0], right[i][1]);
  g.closePath();
  g.fill();
  // round caps
  if (!o.closed) {
    const w0 = Math.hypot(left[0][0] - right[0][0], left[0][1] - right[0][1]) / 2;
    const w1 = Math.hypot(left[n - 1][0] - right[n - 1][0], left[n - 1][1] - right[n - 1][1]) / 2;
    g.beginPath(); g.arc(pts[0][0], pts[0][1], w0, 0, Math.PI * 2); g.fill();
    g.beginPath(); g.arc(pts[n - 1][0], pts[n - 1][1], w1, 0, Math.PI * 2); g.fill();
  }
  g.globalAlpha = al;
}

export type ShapeOpt = {
  fill: string;
  line?: string;
  lw?: number;
  seed?: number;
  round?: number;
  boil?: number;
  shade?: { col: string; off: Pt } | null;
  rim?: { col: string; off: Pt; w: number } | null;
  extra?: (g: G, path: Pt[]) => void; // drawn clipped inside the shape (folds, texture, facets)
  alpha?: number;
  lineAlpha?: number;
  noLine?: boolean;
};
/** Closed filled shape with cel shadow, rim light, interior details and an organic outline. Returns the sampled path. */
export function shape(g: G, ctrl: Pt[], o: ShapeOpt): Pt[] {
  const seed = o.seed ?? 1;
  const b = boil(ctrl, (o.boil ?? 0.8) * DS.boil, seed);
  const path = smooth(b, true, 6, o.round ?? 1);
  const al = g.globalAlpha;
  if (o.alpha !== undefined) g.globalAlpha = al * o.alpha;
  g.save();
  pathOf(g, path);
  g.fillStyle = o.shade ? o.shade.col : o.fill;
  g.fill();
  if (o.shade || o.rim || o.extra) {
    g.clip();
    if (o.shade) {
      g.fillStyle = o.fill;
      pathOf(g, path.map((p) => [p[0] + o.shade!.off[0], p[1] + o.shade!.off[1]] as Pt));
      g.fill();
    }
    if (o.extra) o.extra(g, path);
    if (o.rim) {
      g.strokeStyle = o.rim.col;
      g.lineWidth = o.rim.w;
      pathOf(g, path.map((p) => [p[0] + o.rim!.off[0], p[1] + o.rim!.off[1]] as Pt));
      g.stroke();
    }
  }
  g.restore();
  g.globalAlpha = al;
  if (!o.noLine && o.line && (o.lw ?? 0) > 0) {
    if (o.lineAlpha !== undefined) g.globalAlpha = al * o.lineAlpha;
    stroke(g, b, { w: o.lw!, col: o.line, closed: true, seed: seed + 11, round: o.round ?? 1, shadowSide: 0.8, boil: 0, wobble: 0.22 });
    g.globalAlpha = al;
  }
  return path;
}

/** Light-relative offsets for cel shading: `off` shifts the lit copy towards the light. */
export function shadeOff(px: number): Pt {
  return [DS.light[0] * px, DS.light[1] * px];
}
export function rimOff(px: number): Pt {
  return [-DS.light[0] * px, -DS.light[1] * px];
}

/** Colour helpers (hex <-> rgb, darken/mix) for flat painted palettes. */
export function rgbOf(h: string): [number, number, number] {
  if (h.startsWith("rgb")) {
    const m = h.match(/[\d.]+/g)!.map(Number);
    return [m[0], m[1], m[2]];
  }
  const n = parseInt(h.replace("#", ""), 16);
  return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
}
export const hexOf = (c: number[]) => "#" + c.slice(0, 3).map((v) => Math.round(Math.max(0, Math.min(255, v))).toString(16).padStart(2, "0")).join("");
export function shadeCol(h: string, k: number, toward: string = "#2A1E2E", mix = 0.25): string {
  const a = rgbOf(h), t = rgbOf(toward);
  return hexOf(a.map((v, i) => (v * k) * (1 - mix) + t[i] * k * mix));
}
export function mixCol(a: string, b: string, t: number): string {
  const A = rgbOf(a), B = rgbOf(b);
  return hexOf(A.map((v, i) => v + (B[i] - v) * t));
}
export function rgba(h: string, a: number) {
  const c = rgbOf(h);
  return `rgba(${c[0] | 0},${c[1] | 0},${c[2] | 0},${a})`;
}
