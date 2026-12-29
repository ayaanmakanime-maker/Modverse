/**
 * Going through a print. The face's four printing plates come apart, one frame prints in reverse, then ink splashes and paper
 * snaps. Everything is ink and paper: there is no glow and no round door. Bodies pass behind a torn paper mask.
 */
import { type G, type P, D, INK, at, brush, circ, curve, flat, hash, paint, plates, rgba, layerOf, scratch, stamp, tint, trace, mix } from "../core/paint";
export const CMYK = ["#00a9d6", "#F52879", "#ffc20e", "#21132E"];
/** Draw fn as separated plates. k 0..1 opens them; rev mirrors the whole print about x = 0 of the current space. */
export function separated(g: G, fn: (g: G) => void, k: number, ang = 0, rev = false) {
  const run = (q: G) => { if (rev) { q.save(); q.scale(-1, 1); fn(q); q.restore(); } else fn(q); };
  if (k <= 0.01 && !rev) { fn(g); return; }
  plates(g, layerOf(g, run), 46 * k, ang);
}
/** Printing-ink splash: four colours thrown outwards. t 0..1. */
export function splash(g: G, x: number, y: number, r: number, t: number, seed = 1, cols = CMYK) {
  if (t <= 0 || t >= 1) return; const e = 1 - Math.pow(1 - t, 3), n = 34;
  for (let i = 0; i < n; i++) {
    const a = (i / n) * 6.283 + hash(seed + i) * 0.4, sp = 0.45 + 0.75 * hash(seed + i * 3), d = r * e * sp, q = r * (0.03 + 0.09 * hash(seed + i * 5)) * (1 - t * 0.55), c = cols[i % cols.length], px = x + Math.cos(a) * d, py = y + Math.sin(a) * d + 260 * t * t * hash(seed + i * 7);
    const tail = r * 0.34 * (1 - e) * sp + q; flat(g, [[px + Math.cos(a) * q * 1.2, py + Math.sin(a) * q * 1.2], [px - Math.sin(a) * q, py + Math.cos(a) * q], [px - Math.cos(a) * tail * 2.4, py - Math.sin(a) * tail * 2.4], [px + Math.sin(a) * q, py - Math.cos(a) * q]], c, 1);
    if (i % 3 === 0) flat(g, circ(px + Math.cos(a) * q * 3.4, py + Math.sin(a) * q * 3.4, q * 0.45), c, 1);
  }
}
/** Ragged hole in paper, radius r, stretched by sx, sy. */
export const holePath = (x: number, y: number, r: number, seed = 1, sx = 1, sy = 1): P[] => Array.from({ length: 22 }, (_, i) => { const a = (i / 22) * 6.283, k = r * (i & 1 ? 0.86 : 1.06) * (0.92 + 0.18 * hash(seed + i)); return [x + Math.cos(a) * k * sx, y + Math.sin(a) * k * sy] as P; });
/** Paper flaps curling out from a tear. part: which side to draw (front flaps go over the actor). */
export function flaps(g: G, x: number, y: number, r: number, open: number, seed = 1, o: { sx?: number; sy?: number; part?: "all" | "front" | "back"; paper?: string; ink?: number } = {}) {
  const n = 11, sx = o.sx ?? 1, sy = o.sy ?? 1, pc = o.paper ?? "#fff4dc";
  for (let i = 0; i < n; i++) {
    const a = (i / n) * 6.283 + 0.12, w = 0.27 + 0.08 * hash(seed + i), front = Math.sin(a) > 0.05; if (o.part === "front" && !front) continue; if (o.part === "back" && front) continue;
    const L = r * (0.42 + 0.4 * hash(seed + i * 3)) * open, c = (q: number, rr: number): P => [x + Math.cos(q) * rr * sx, y + Math.sin(q) * rr * sy], b0 = c(a - w, r), b1 = c(a + w, r), tip = c(a + (hash(seed + i * 5) - 0.5) * 0.3, r + L), m0 = c(a - w * 0.8, r + L * 0.55), m1 = c(a + w * 0.8, r + L * 0.55);
    paint(g, [b0, m0, tip, m1, b1], pc, { ink: o.ink ?? 5, seed: seed + i, round: 0.35, sz: L * 0.7, sc: "#b99cc0", hc: "#ffffff", tex: 0.6 }); const t2 = c(a, r + L * 0.72); brush(g, [m0, [t2[0], t2[1]], m1], (o.ink ?? 5) * 0.5, { seed: seed + i + 40, col: "#8d7598" });
  }
}
/** Run fn, keeping only what falls inside (or outside) a closed path. */
export function masked(g: G, path: P[], fn: (g: G) => void, outside = false, round = 1) {
  g.save(); const p = curve(path, true, round); g.beginPath(); if (outside) { const m = g.getTransform(); const c = g.canvas, inv = (X: number, Y: number): P => { const d = m.a * m.d - m.b * m.c || 1, u = X - m.e, v = Y - m.f; return [(m.d * u - m.c * v) / d, (-m.b * u + m.a * v) / d]; }; const q = [inv(-9, -9), inv(c.width + 9, -9), inv(c.width + 9, c.height + 9), inv(-9, c.height + 9)]; q.forEach((r, i) => (i ? g.lineTo(r[0], r[1]) : g.moveTo(r[0], r[1]))); g.closePath(); }
  p.forEach((r, i) => (i ? g.lineTo(r[0], r[1]) : g.moveTo(r[0], r[1]))); g.closePath(); g.clip("evenodd"); fn(g); g.restore();
}
/** Torn scraps of paper tumbling. t in frames since the tear. */
export function scraps(g: G, x: number, y: number, t: number, n = 16, sp = 34, seed = 1) {
  if (t < 0) return; for (let i = 0; i < n; i++) { const a = hash(seed + i) * 6.283, v = sp * (0.5 + 0.9 * hash(seed + i * 3)), px = x + Math.cos(a) * v * t * 0.8, py = y + Math.sin(a) * v * t * 0.7 - 10 * t + 1.3 * t * t, r = 14 + 26 * hash(seed + i * 5); at(g, px, py, 1, t * (22 - 44 * hash(seed + i * 9)) + i * 40, () => paint(g, [[-r, -r * 0.5], [r * 0.5, -r * 0.7], [r, r * 0.3], [-r * 0.2, r * 0.6]], ["#fff4dc", "#19a08f", "#fff4dc", "#F52879"][i % 4], { ink: 4, seed: i, round: 0.1 })); }
}
export function shards(g: G, x: number, y: number, t: number, n = 14, sp = 46, seed = 3) {
  if (t < 0) return; for (let i = 0; i < n; i++) { const a = hash(seed + i) * 6.283, v = sp * (0.4 + hash(seed + i * 3)), px = x + Math.cos(a) * v * t, py = y + Math.sin(a) * v * t * 0.8 + 1.9 * t * t, r = 12 + 34 * hash(seed + i * 5); at(g, px, py, 1, t * (30 - 60 * hash(seed + i * 9)) + i * 50, () => { flat(g, [[-r, r * 0.4], [r * 0.2, -r], [r * 0.8, r * 0.6]], rgba("#dff6ff", 0.72)); brush(g, [[-r, r * 0.4], [r * 0.2, -r], [r * 0.8, r * 0.6]], 3.5, { closed: true, round: 0, seed: i }); }); }
}
void D; void INK; void scratch; void trace; void mix;
