/** Shared face kit: views, eyes, brows, noses, painted mouths and lip shapes. Head units: about 250 wide, 320 tall, origin between the eyes. */
import { type G, type P, D, INK, at, brush, clamp, curve, dab, ellipse, flat, hash, hotOf, lerp, mix, paint, rgba, shadeOf, trace, tube } from "../core/paint";

/** o: open, w: width, r: round, s: smile(+) or grimace(-), tt/tb: teeth, tg: tongue, x: pulled sideways. */
export type Mouth = { o: number; w: number; r: number; s: number; tt: number; tb: number; tg: number; x: number };
const M = (o: number, w: number, r = 0, tt = 0.6, tb = 0, tg = 0, s = 0): Mouth => ({ o, w, r, s, tt, tb, tg, x: 0 });
/** Lip shapes by sound: X rest, M m/b/p, F v/f, E e/i, A a, AA open, O o, U u/w, L l/n/t/d, S s/sh/ch, K k/g/h, R r. */
export const VIS: Record<string, Mouth> = {
  X: M(0, 0.95), M: M(0, 0.82, 0.1), F: M(0.14, 0.86, 0, 1), E: M(0.34, 1.2, 0, 1, 0.3, 0.2, 0.25), A: M(0.55, 1.0, 0.1, 0.8, 0, 0.4), AA: M(1.0, 1.0, 0.15, 0.8, 0.25, 0.7),
  O: M(0.72, 0.68, 0.8, 0.3, 0, 0.3), U: M(0.36, 0.46, 1, 0, 0, 0), L: M(0.4, 0.98, 0, 0.8, 0, 1), S: M(0.24, 1.06, 0, 1, 0.9, 0, 0.1), K: M(0.42, 1.0, 0.05, 0.6, 0, 0.3), R: M(0.38, 0.82, 0.3, 0.6, 0, 0.6),
};
export const mixM = (a: Mouth, b: Mouth, t: number): Mouth => Object.fromEntries(Object.keys(a).map((k) => [k, lerp(a[k as keyof Mouth], b[k as keyof Mouth], t)])) as Mouth;

export type Face = {
  t?: number; p?: number; // view: yaw and pitch, -1..1 (yaw + looks to screen right)
  bl?: [number, number]; br?: [number, number]; // screen-left and screen-right brow: raise, tilt (+ angry)
  ll?: number; lr?: number; // lids open 0..1.35, screen-left and screen-right
  ix?: number; iy?: number; ir?: number; // iris direction -1..1, size
  m?: Mouth; cheek?: number; // cheek squash
  blood?: number; bend?: number; mash?: number; // nose blood 0..1, crooked nose, flattened nose
  sweat?: number; tear?: number; paan?: number; // paan: which cheek bulges, -1..1
  burnt?: "L" | "R"; smoke?: number; hair?: number; // burnt moustache half (screen side), hair lag in px
  red?: number; // flush
  glasses?: number;
};
export type View = { a: number; b: number; c: number; s: number; t: number; f: boolean; q: (x: number, y: number, z?: number) => P };
/** Heads are drawn facing screen right; a left-facing view is the same drawing mirrored (f), so side-specific details swap back. */
export function view(e: Face): View {
  const t = clamp(e.t ?? 0, -1, 1), a = (Math.abs(t) * 50 * Math.PI) / 180, b = (clamp(e.p ?? 0, -1, 1) * 26 * Math.PI) / 180, c = Math.cos(a), s = Math.sin(a), cb = Math.cos(b), sb = Math.sin(b);
  return { a, b, c, s, t: Math.abs(t), f: t < 0, q: (x, y, z = 0) => [x * c + z * s, y * cb + z * sb] };
}
/** The face as seen in the drawing's own (possibly mirrored) sides: n = near side (drawing left), r = far side (drawing right). */
export function sides(e: Face, f: boolean) {
  const L = { b: e.bl ?? [0, 0], l: e.ll ?? 1 }, R = { b: e.br ?? [0, 0], l: e.lr ?? 1 };
  return { n: f ? R : L, r: f ? L : R, ix: (e.ix ?? 0) * (f ? -1 : 1), bend: (e.bend ?? 0) * (f ? -1 : 1), burntNear: e.burnt ? (e.burnt === "L") !== f : null, paan: (e.paan ?? 0) * (f ? -1 : 1), mx: (e.m?.x ?? 0) * (f ? -1 : 1) };
}
export const mirror = (g: G, f: boolean, fn: () => void) => { g.save(); if (f) g.scale(-1, 1); fn(); g.restore(); };

export type EyeOpt = { w?: number; h?: number; iris?: string; lid: string; ink?: number; bag?: number; lash?: number; heavy?: number; wet?: number; cheek?: number; white?: string };
/** Painted eye at (x, y); o = side of the outer corner. */
export function eye(g: G, x: number, y: number, o: 1 | -1, open: number, ix: number, iy: number, ir: number, k: EyeOpt) {
  const w = k.w ?? 27, h = k.h ?? 19, ink = k.ink ?? 6, ch = k.cheek ?? 0, sl = k.heavy ?? 0;
  g.save(); g.translate(x, y);
  const up = -h * open, lo = h * 0.62 * (1 - ch * 0.75) * Math.min(1, 0.4 + open);
  const A: P = [-o * w, 4], B: P = [o * w, -3 + ch * 2];
  if (open < 0.12) {
    brush(g, [A, [-o * w * 0.3, 6 - ch * 9], [o * w * 0.4, 5 - ch * 9], B], ink * 1.25, { seed: 11, taper: [0.2, 0.25] });
    for (let i = 0; i < 2; i++) brush(g, [[o * (w + 2), -2 + i * 7], [o * (w + 13), -7 + i * 10]], ink * 0.6, { seed: 12 + i });
    g.restore(); return;
  }
  const top: P[] = [A, [-o * w * 0.62, up * 0.72 + sl * 3], [-o * w * 0.05, up], [o * w * 0.6, up * 0.78 + sl * h * 0.35], B], bot: P[] = [B, [o * w * 0.45, lo * 0.9], [-o * w * 0.2, lo], [-o * w * 0.7, lo * 0.6], A];
  // lid skin above the lash line
  flat(g, [A, [-o * w * 0.75, -h * 1.12], [0, -h * 1.42], [o * w * 0.85, -h * 1.05], B, ...top.slice(1, 4).reverse()], shadeOf(k.lid, 0.55), 0.8);
  const shape = [...curve(top, false, 1), ...curve(bot, false, 1)];
  g.save(); trace(g, shape); g.fillStyle = k.white ?? "#fff4dd"; g.fill(); g.clip();
  const r = h * 0.86 * ir, px = ix * (w - r * 0.72), py = iy * h * 0.42 - h * 0.12 + (1 - Math.min(1, open)) * 2;
  flat(g, ellipse(px, py, r * 1.02, r * 1.06, 18), INK, 1);
  flat(g, ellipse(px, py, r * 0.86, r * 0.9, 16), k.iris ?? "#6b2f17", 1);
  flat(g, ellipse(px + 1, py + r * 0.42, r * 0.6, r * 0.36, 12), hotOf(k.iris ?? "#6b2f17", 1), 1);
  flat(g, ellipse(px, py, r * 0.46, r * 0.5, 14), "#130a1d", 1);
  flat(g, [[-w - 4, -h * 2], [w + 4, -h * 2], [w + 4, up * 0.6], [0, up * 0.52], [-w - 4, up * 0.6]], rgba("#7a3f8f", 0.45), 0.6); // lid shadow on the ball
  flat(g, ellipse(px - r * 0.34, py - r * 0.36, r * 0.26, r * 0.22, 10), "#ffffff", 1);
  if (k.wet) { flat(g, ellipse(px + r * 0.3, py + r * 0.34, r * 0.18, r * 0.14, 9), "#ffffff", 1); flat(g, [[-w, lo], [w, lo], [w, lo - 5 * k.wet], [0, lo - 8 * k.wet], [-w, lo - 5 * k.wet]], rgba("#bfeaff", 0.9), 0.8); }
  g.restore();
  brush(g, top, ink * (1.45 + 0.25 * (k.lash ?? 0)), { seed: 13, taper: [0.25, 0.08], heavy: 0 });
  if (k.lash) for (const j of [0, 1]) brush(g, [[o * w * (0.72 + j * 0.24), up * 0.55 + j * 6], [o * (w + 9 + j * 5), up * 0.72 + j * 7 - 6]], ink * 0.75, { seed: 14 + j, taper: [0, 0.7] });
  brush(g, bot.slice(0, 4), ink * 0.55, { seed: 16, taper: [0.3, 0.6] });
  brush(g, [[-o * w * 0.8, up * 0.9 - 7], [0, up - 9 - h * 0.12], [o * w * 0.95, up * 0.7 - 6]], ink * 0.5, { seed: 17, taper: [0.4, 0.4], col: mix(INK, k.lid, 0.25) });
  if (k.bag) for (let i = 0; i < k.bag; i++) brush(g, [[-o * w * 0.75, lo + 7 + i * 8], [0, lo + 12 + i * 9], [o * w * 0.8, lo + 4 + i * 8]], ink * 0.45, { seed: 18 + i, col: mix(INK, k.lid, 0.35), taper: [0.4, 0.5] });
  g.restore();
}
/** Brow: a hairy painted wedge. o = outer side; raise and tilt -1..1. */
export function brow(g: G, x: number, y: number, o: 1 | -1, raise: number, tilt: number, w: number, th: number, col: string, seed = 21) {
  const dy = -raise * 17, a: P = [x - o * w * 0.95, y + dy + tilt * 14 + 2], b: P = [x - o * w * 0.1, y + dy - 7 - raise * 4 + tilt * 2], c: P = [x + o * w * 1.05, y + dy - tilt * 9 + 6 + raise * 3];
  flat(g, tube([a, b, c], [th * 0.95, th * 1.15, th * 0.25], 1), col, 0);
  for (let i = 0; i < 7; i++) { const u = i / 6, px = lerp(a[0], c[0], u), py = lerp(lerp(a[1], b[1], Math.min(1, u * 2)), c[1], Math.max(0, u * 2 - 1)); brush(g, [[px - o * 5, py + th * 0.42], [px + o * (6 + 5 * hash(seed + i)), py - th * (0.62 + 0.4 * hash(seed + i * 3))]], 4.2, { col, seed: seed + i, taper: [0.1, 0.8] }); }
}
/** Mouth cavity, teeth, tongue and lips at (x, y); sx squeezes it for a turned head. Returns how far the jaw dropped. */
export function mouth(g: G, x: number, y: number, m: Mouth, o: { sx?: number; lip: string; skin: string; ink?: number; size?: number; upper?: boolean; stain?: string; gold?: boolean; x?: number }): number {
  const ink = o.ink ?? 6, z = o.size ?? 1, W = 45 * m.w * z * (1 - m.r * 0.18), H = 50 * m.o * z, sm = m.s * 13 * z;
  g.save(); g.translate(x + (o.x ?? 0) * 20, y); g.scale(o.sx ?? 1, 1); g.transform(1, 0, (o.x ?? 0) * -0.25, 1, 0, 0);
  if (m.o < 0.07) {
    const L: P[] = [[-W, -sm], [-W * 0.5, sm * 0.35 + 1], [0, sm * 0.5 - 2], [W * 0.5, sm * 0.35 + 1], [W, -sm]];
    flat(g, [[-W * 0.62, 4], [0, sm * 0.5 + 1], [W * 0.62, 4], [W * 0.38, 13 * z + sm * 0.4], [0, 16 * z + sm * 0.5], [-W * 0.38, 13 * z + sm * 0.4]], o.lip, 0.9);
    if (o.upper) flat(g, [[-W * 0.8, -sm * 0.6], [-W * 0.25, -9 * z], [0, -5 * z], [W * 0.25, -9 * z], [W * 0.8, -sm * 0.6], [0, sm * 0.5]], shadeOf(o.lip, 0.5), 0.8);
    brush(g, L, ink * 1.1, { seed: 31, taper: [0.2, 0.2], heavy: 0 });
    for (const s of [-1, 1]) brush(g, [[s * W, -sm - 5], [s * (W + 7), -sm + 1], [s * (W + 4), -sm + 9]], ink * 0.6, { seed: 32 + s });
    g.restore(); return 0;
  }
  const q = m.r, top: P[] = [[-W, -sm + H * 0.12 * q], [-W * lerp(0.62, 0.72, q), -H * 0.2 - 4 + sm * 0.1], [0, -H * 0.24 - 3 + sm * 0.25], [W * lerp(0.62, 0.72, q), -H * 0.2 - 4 + sm * 0.1], [W, -sm + H * 0.12 * q]];
  const bot: P[] = [[W * lerp(0.86, 0.94, q), H * 0.42], [W * 0.5, H * 0.86], [0, H], [-W * 0.5, H * 0.86], [-W * lerp(0.86, 0.94, q), H * 0.42]], inner = [...top, ...bot];
  flat(g, inner.map(([a, b]) => [a * 1.13, b * 1.02 + (b > 0 ? 11 * z : -7 * z)] as P), o.lip, 1);
  flat(g, ellipse(-W * 0.12, H + 6 * z, W * 0.24, 2.6 * z), hotOf(o.lip, 0.8), 1);
  const c = curve(inner, true, 1);
  g.save(); trace(g, c); g.fillStyle = "#4b0f2b"; g.fill(); g.clip();
  flat(g, ellipse(0, H * 0.2, W * 0.7, H * 0.32), "#24071c", 1);
  if (m.tg > 0) { flat(g, ellipse(0, H * (1.02 - 0.34 * m.tg), W * 0.62, H * 0.42, 14), "#d2475c", 1); brush(g, [[0, H * (0.72 - 0.3 * m.tg)], [2, H * 0.95]], ink * 0.5, { col: "#8f1f41", seed: 33 }); }
  const tc = o.stain ?? "#fff3d6";
  if (m.tt > 0) { const d = Math.min(H * 0.42, 17 * z) * m.tt; flat(g, [[-W * 1.1, -H], [W * 1.1, -H], [W * 0.9, -H * 0.16 + d * 0.62], [0, -H * 0.24 + d], [-W * 0.9, -H * 0.16 + d * 0.62]], tc, 0.5); for (let i = -2; i <= 2; i++) brush(g, [[i * W * 0.3, -H * 0.4], [i * W * 0.29, -H * 0.24 + d * 0.86]], ink * 0.35, { col: mix(tc, INK, 0.45), seed: 34 + i, taper: [0, 0.4] }); if (o.gold) flat(g, [[W * 0.3, -H], [W * 0.62, -H], [W * 0.58, -H * 0.2 + d * 0.74], [W * 0.32, -H * 0.22 + d * 0.9]], "#ffb21c", 0.2); }
  if (m.tb > 0) { const d = Math.min(H * 0.34, 13 * z) * m.tb; flat(g, [[-W, H * 1.2], [W, H * 1.2], [W * 0.6, H * 0.9 - d * 0.7], [0, H - d], [-W * 0.6, H * 0.9 - d * 0.7]], mix(tc, "#d9a77a", 0.25), 0.6); }
  g.restore();
  brush(g, c.filter((_, i) => i % 3 === 0), ink * 0.95, { closed: true, seed: 36, heavy: 0.3 });
  for (const s of [-1, 1]) brush(g, [[s * (W + 3), -sm - 6], [s * (W + 9), -sm + 4], [s * (W + 6), H * 0.25 + 8]], ink * 0.6, { seed: 37 + s });
  g.restore();
  return H;
}
/** Vermilion ink running from a nostril. */
export function nosebleed(g: G, x: number, y: number, k: number, len = 46) {
  if (k <= 0) return;
  const l = len * k; flat(g, tube([[x, y - 5], [x - 1.5, y + l * 0.5], [x + 1, y + l]], [6, 7.5, 9], 1), "#E3261B", 0); flat(g, ellipse(x + 1, y + l, 5.6, 7), "#E3261B", 1); flat(g, ellipse(x - 1, y + l - 2, 1.6, 2.4), "#ffb0a0", 1);
  brush(g, [[x + 4, y], [x + 4, y + l * 0.6]], 2.4, { col: "#8d0f1d", seed: 41 });
}
export function sweat(g: G, x: number, y: number, r = 9) { paint(g, [[x, y - r * 1.7], [x + r * 0.8, y + r * 0.1], [x, y + r], [x - r * 0.8, y + r * 0.1]], "#a9e6ff", { ink: 4, seed: 43, tex: 0 }); }
/** Overlapping curls as one mass: outlined together, then modelled one by one. */
export function curls(g: G, cs: [number, number, number][], col: string, ink: number, seed: number, lag = 0, spin = 1) {
  const k = D.k, C = cs.map(([x, y, r], i) => { const h = Math.max(0, -y - 20) / 160; return [x + lag * h + noiseJ(seed + i), y + noiseJ(seed + i + 50), r] as [number, number, number]; });
  const blob = (x: number, y: number, r: number, i: number) => curve(ellipse(x, y, r, r * 0.94, 9, hash(seed + i) * 3).map(([a, b], j) => [a + (hash(seed + i * 7 + j) - 0.5) * r * 0.22, b + (hash(seed + i * 5 + j) - 0.5) * r * 0.22] as P), true, 1);
  const B = C.map(([x, y, r], i) => blob(x, y, r, i));
  g.save(); g.lineJoin = "round"; g.strokeStyle = INK; g.lineWidth = (ink * 2 * D.pen) / k; g.fillStyle = INK; for (const b of B) { trace(g, b); g.stroke(); } g.restore();
  C.forEach(([x, y, r], i) => {
    paint(g, B[i].filter((_, j) => j % 3 === 0), col, { ink: 0, seed: seed + i, sz: r * 1.7, tex: 0.7, boil: 0, sc: mix(col, INK, 0.65), hc: mix(col, "#b84a6e", 0.55), hot: 0.7, ang: 20 + i * 40 });
    const s = hash(seed + i * 2.7) > 0.5 ? spin : -spin, w: P[] = Array.from({ length: 6 }, (_, j) => { const a = s * (j * 0.95 + hash(seed + i) * 6), q = r * (0.86 - j * 0.13); return [x + Math.cos(a) * q, y + Math.sin(a) * q]; });
    brush(g, w, ink * 0.62, { seed: seed + i, taper: [0.15, 0.5], heavy: 0 });
  });
}
const noiseJ = (s: number) => (hash(s + D.d * 0.71) - 0.5) * 1.6;
export { at, lerp };
