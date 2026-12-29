/**
 * Acting, pose to pose. A character holds a clear pose, then moves to the next one like something with weight: hips first, chest,
 * head, hands last, each settling with a small overshoot. Numbers in a pose are blended; everything else switches half way.
 * Positions are given where the figure meets the floor, so feet stay planted while the body shifts over them.
 */
import { type G, type P, at, clamp, hash } from "../core/paint";
import { type Ctx } from "../core/stage";
import { type Face, VIS } from "./face";
import { type Body, type Costume, type Joints, person, standing } from "./body";
import { type HandSpec, HP, mixH } from "./hands";
export type Pose = Body & { x?: number; y?: number; s?: number; r?: number; lean?: P }; // lean: how far the neck is from straight above the hips
/** [frame the move starts, what changes, frames it takes, wind-up 0..0.3] */
export type Key = [number, Pose, number?, number?];
/** Step response of a damped spring: starts gently, arrives at d, overshoots a little, settles. */
export function spring(t: number, d: number, z: number) { if (t <= 0) return 0; const q = Math.sqrt(1 - z * z), wd = (Math.PI - Math.acos(z)) / d, w = wd / q; return 1 - Math.exp(-z * w * t) * (Math.cos(wd * t) + (z / q) * Math.sin(wd * t)); }
const LAG: Record<string, [number, number]> = { x: [0, 0.9], y: [0, 0.9], hip: [0, 0.86], tilt: [0, 0.86], fL: [0, 0.95], fR: [0, 0.95], neck: [1, 0.8], lean: [1, 0.8], bend: [1, 0.76], sh: [1, 0.76], w: [1, 0.9], r: [0, 0.8], head: [1.6, 0.72], hL: [1.2, 0.74], hR: [1.2, 0.74], absL: [2.4, 0.66], absR: [2.4, 0.66], rL: [2.4, 0.66], rR: [2.4, 0.66], face: [0, 0.9], drag: [2, 0.4] };
const isN = (v: unknown): v is number => typeof v === "number";
/** One channel: values set at several keys, added together as springs so moves can overlap without a jerk. */
function track(v: [number, unknown, number, number][], f: number, lag: number, z: number, rest?: unknown): unknown {
  const last = v[v.length - 1][1], first = v[0][1];
  if (isN(first) && isN(last)) { let y = first, prev = first; for (let i = 1; i < v.length; i++) { const [a, q, d, an] = v[i], n = isN(q) ? q : prev, wu = an ? d * 0.45 : 0, t = f - a - lag; let k = spring(t - wu, d, z); if (an && t > 0 && t < wu + d * 0.4) k -= an * Math.sin(Math.PI * clamp(t / (wu + d * 0.4))); y += (n - prev) * k; prev = n; } return y; }
  if (Array.isArray(first)) return first.map((_, i) => track(v.map(([a, q, d, an]) => [a, (q as unknown[])[i], d, an]), f, lag, z));
  if (first && typeof first === "object") { const keys = new Set(v.flatMap((q) => Object.keys((q[1] as object) ?? {}))), o: Record<string, unknown> = {}; for (const k of keys) { const w: [number, unknown, number, number][] = []; for (const [a, q, d, an] of v) { const u = (q as Record<string, unknown>)?.[k]; if (u !== undefined) w.push([a, u, d, an]); } const base = NEUTRAL[k]; if (w[0][0] > v[0][0] && base !== undefined) w.unshift([v[0][0], base, 1, 0]); o[k] = track(w, f, k === "ix" || k === "iy" ? lag - 2 : lag, z); } return o; }
  void rest; let cur = first; for (const [a, q, d] of v) if (f >= a + d / 2 || a <= 0) cur = q; return cur;
}
const NEUTRAL: Record<string, unknown> = { t: 0, p: 0, ll: 1, lr: 1, bl: [0, 0], br: [0, 0], ix: 0, iy: 0, ir: 1, cheek: 0, hair: 0, r: 0, x: 0, y: 0, s: 1, sweat: 0, tear: 0, red: 0, bend: 0, m: VIS.X };
const REST: Record<string, unknown> = { x: 540, y: 1700, s: 1, r: 0, hip: [0, 0], lean: [0, 0], tilt: 0, bend: 0, sh: [0, 0], w: 1, dir: 0, side: 0, drag: 0, head: { x: 0, y: 0, r: 0 } };
/** The pose at frame f. Later keys only need to name what changes. */
export function pose(keys: Key[], f: number): Pose {
  const names = new Set(keys.flatMap((k) => Object.keys(k[1]))), o: Record<string, unknown> = {};
  for (const n of names) {
    const v: [number, unknown, number, number][] = []; for (const [a, q, d = 10, an = 0] of keys) { const u = (q as Record<string, unknown>)[n]; if (u !== undefined) v.push([a, u, d, an]); }
    if (v[0][0] > keys[0][0] && REST[n] !== undefined) v.unshift([keys[0][0], REST[n], 1, 0]); else if (v[0][0] > keys[0][0] && (n === "hL" || n === "hR" || n === "neck")) throw new Error(`pose: ${n} needs a value in the first key`);
    const [lag, z] = LAG[n] ?? [0, 0.9];
    if (n === "handL" || n === "handR") { let h = v[0][1] as HandSpec | "none"; for (let i = 1; i < v.length; i++) { const k = clamp(spring(f - v[i][0] - 2, v[i][2] * 0.8, 0.95)), q = v[i][1] as HandSpec | "none"; if (h === "none" || q === "none") h = k > 0.5 ? q : h; else if (k > 0) h = mixH(h, q, k); } o[n] = h; continue; }
    o[n] = track(v, f, lag, z);
  }
  return o as Pose;
}
export type ActOpt = { who?: string; seed?: number; calm?: number; rest?: Partial<Record<string, number>>; blink?: boolean; f?: number };
/** Pose plus life: breathing, a slow shift of weight, blinks, and a head that moves with the words. */
export function act(c: Ctx, keys: Key[], o: ActOpt = {}): Pose {
  const f = o.f ?? c.f, F = c.F, p = pose(keys, f), sd = o.seed ?? 1, k = o.calm ?? 1; let L = 0; if (o.who) for (let i = -3; i <= 3; i++) L += c.loudAt(o.who, F + i) / 7;
  const br = Math.sin(F * 0.16 + sd * 2), sw = Math.sin(F * 0.071 + sd * 5), hip = (p.hip ?? [0, 0]) as P, ln = (p.lean ?? [0, 0]) as P;
  p.hip = [hip[0] + sw * 3 * k, hip[1] + Math.abs(sw) * 1.5 * k]; p.lean = [ln[0] - sw * 1.6 * k, ln[1] - br * 1.6 * k]; const sh = p.sh ?? [0, 0]; p.sh = [sh[0] + br * 2.4 * k + L * 7, sh[1] + br * 2.4 * k + L * 7];
  for (const n of ["hL", "hR"] as const) { const h = p[n]; if (h) p[n] = [h[0] + Math.sin(F * 0.11 + sd + (n === "hL" ? 0 : 2)) * 2.4 * k, h[1] - br * 2 * k - L * 6]; }
  const hd = p.head ?? {}; p.head = { ...hd, r: (hd.r ?? 0) + Math.sin(F * 0.31 + sd) * 3.2 * L + sw * 0.6 * k, y: (hd.y ?? 0) - L * 5 };
  const e: Face = { ...(p.face ?? {}) }; if (o.blink !== false) { const P0 = 58 + 26 * hash(sd), u = (F + 97 * hash(sd + 3)) % P0, b = u < 5 ? [0.45, 0.04, 0.04, 0.4, 0.8][Math.floor(u)] : 1; e.ll = (e.ll ?? 1) * b; e.lr = (e.lr ?? 1) * b; }
  if (L > 0) { e.bl = [(e.bl?.[0] ?? 0) + 0.35 * L, e.bl?.[1] ?? 0]; e.br = [(e.br?.[0] ?? 0) + 0.45 * L, e.br?.[1] ?? 0]; }
  if (o.who) e.m = c.say(o.who, e.m ?? VIS.X); p.face = e; if (p.dir === undefined) p.dir = clamp((e.t ?? 0) * 1.2, -1, 1); return p;
}
/** Hips above the floor point (x, y); feet are given from the floor: y 0 = on it, negative = lifted. */
export function grounded(C: Costume, p: Pose): Body { const H = standing(C) - 34, hip = p.hip ?? [0, 0], l = p.lean ?? [0, 0], N = p.neck ?? ([hip[0] + l[0], hip[1] + C.neckY + l[1]] as P), w = C.hipW * 0.46; const F = (q: P | undefined, o: number): P => (q ? [q[0], q[1] + H] : [o * (w + 16), H]); return { ...p, hip, neck: N, fL: F(p.fL, -1), fR: F(p.fR, 1) }; }
export function stand(g: G, C: Costume, p: Pose): Joints { const H = standing(C); let J!: Joints; at(g, p.x ?? 540, p.y ?? 1700, p.s ?? 1, p.r ?? 0, () => { g.save(); g.translate(0, -H); J = person(g, C, grounded(C, p)); g.restore(); }); return J; }
/** Walking on the spot of a cycle: ph in steps. Merge into a pose. */
export function walk(ph: number, st: number, dir: number): Pose { const a = ph * Math.PI, s = Math.sin(a), k = Math.cos(a), up = (v: number) => -Math.max(0, v) * st * 0.45; return { side: 0.8, dir, fL: [-20 + s * st, up(k)], fR: [20 - s * st, up(-k)], hip: [0, 10 + Math.abs(s) * 10], bend: -dir * 6 }; }
/** Draw in head space: hats, blood on a lens, a phone at the ear. */
export const onHead = (g: G, C: Costume, J: Joints, p: Body, fn: () => void) => at(g, J.neck[0] + (p.head?.x ?? 0), J.neck[1] + C.headY + (p.head?.y ?? 0), C.headS * (p.head?.s ?? 1), p.head?.r ?? 0, fn);
/** Floor height that puts the middle of the head at y for a figure drawn at scale s. */
export const floorFor = (C: Costume, y: number, s: number) => y + s * (standing(C) - C.neckY - C.headY);
export { HP };
