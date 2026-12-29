/** Hands with five separately posed fingers, and Raghu's bandaged right hand. Wrist at the origin, fingers towards -y, thumb on drawing left. */
import { type G, type P, D, INK, brush, circ, curve, ellipse, flat, hash, mix, paint, rgba, shadeOf, trace, tube } from "../core/paint";
export type Fg = [number, number, number?]; // angle (deg, 0 = straight up), curl 0..1, length factor
export type HandSpec = { f: [Fg, Fg, Fg, Fg]; th: Fg; back?: boolean; w?: number };
const S = (a: Fg, b: Fg, c: Fg, d: Fg, th: Fg, back = false): HandSpec => ({ f: [a, b, c, d], th, back });
export const HP: Record<string, HandSpec> = {
  open: S([-14, 0], [-4, 0], [7, 0], [20, 0.05], [-52, 0]), relax: S([-6, 0.35], [-1, 0.42], [5, 0.48], [12, 0.5], [-26, 0.2], true), back: S([-12, 0], [-3, 0], [7, 0], [18, 0], [-46, 0.05], true),
  point: S([-3, 0], [2, 0.95], [6, 1], [10, 1], [-10, 0.7], true), fist: S([-4, 1], [1, 1], [6, 1], [11, 1], [14, 0.8], true), grip: S([-3, 0.85], [2, 0.88], [7, 0.9], [12, 0.92], [20, 0.55], false),
  pinch: S([-10, 0.62], [8, 0.3], [18, 0.22], [30, 0.12], [-16, 0.45]), claw: S([-22, 0.45], [-7, 0.42], [10, 0.45], [28, 0.5], [-60, 0.35]), flat: S([-3, 0], [0, 0], [3, 0], [7, 0], [-20, 0.1]),
  beckon: S([-8, 0.75], [0, 0.55], [8, 0.45], [18, 0.4], [-44, 0.1]), tap: S([-5, 0.12], [3, 0.6], [8, 0.7], [14, 0.75], [-30, 0.4], true),
};
export const mixH = (a: HandSpec, b: HandSpec, t: number): HandSpec => { const m = (p: Fg, q: Fg): Fg => [p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, (p[2] ?? 1) + ((q[2] ?? 1) - (p[2] ?? 1)) * t]; return { f: a.f.map((x, i) => m(x, b.f[i])) as HandSpec["f"], th: m(a.th, b.th), back: t < 0.5 ? a.back : b.back }; };
const R = Math.PI / 180;
/** A finger as three bones. Curling folds the outer bones back over the inner one, which is how it reads from the front. */
function finger(x: number, y: number, [a, c, l = 1]: Fg, len: number, w: number): { p: P[]; tip: P; ta: number; mid: P } {
  const L = len * l, d = (q: P, an: number, r: number): P => [q[0] + Math.sin(an * R) * r, q[1] - Math.cos(an * R) * r];
  const k = Math.cos(Math.min(1, c) * 1.35), p1 = d([x, y], a, L * 0.45 * (1 - 0.35 * c)), p2 = d(p1, a, L * 0.32 * k - L * 0.05 * c), p3 = d(p2, a, L * 0.23 * k - L * 0.12 * c);
  return { p: tube([[x, y], p1, p2, p3], [w * 1.08, w * (1 + 0.12 * c), w * (0.96 + 0.1 * c), w * (0.74 + 0.22 * c)], 0.8), tip: p3, ta: a, mid: p1 };
}
export type HandOpt = { ink?: number; flip?: boolean; nails?: string; stain?: string; s?: number; ring?: boolean; wrap?: boolean };
export function hand(g: G, skin: string, h: HandSpec, o: HandOpt = {}) {
  const ink = o.ink ?? 6;
  g.save(); if (o.flip) g.scale(-1, 1); if (o.s) { g.scale(o.s, o.s); }
  const base: [number, number, number, number][] = [[-27, -70, 74, 21], [-8, -78, 84, 22], [13, -76, 78, 21], [31, -64, 60, 18]];
  const fs = h.f.map((f, i) => finger(base[i][0], base[i][1], f, base[i][2], base[i][3])), th = finger(-29, -24, h.th, 76, 25);
  const palm: P[] = [[-20, 8], [-34, -20], [-41, -50], [-37, -76], [-10, -87], [18, -85], [39, -72], [41, -44], [33, -12], [20, 8]], pc = curve(palm, true, 1);
  const parts = [...fs.map((f) => f.p), th.p, pc];
  g.save(); g.lineJoin = "round"; g.strokeStyle = g.fillStyle = INK; g.lineWidth = (ink * 2 * D.pen) / D.k; for (const p of parts) { trace(g, p); g.stroke(); } g.restore();
  const P0 = { ink: 0, boil: 0, round: 0, tex: 0.7 };
  if (h.back) paint(g, th.p, skin, { ...P0, sz: 26, seed: 300 });
  const folded = h.f.map((f) => f[1] > 0.6);
  fs.forEach((f, i) => { if (!folded[i] || h.back) paint(g, f.p, skin, { ...P0, sz: 24, seed: 301 + i }); });
  paint(g, pc, skin, { ...P0, sz: 76, seed: 306, ang: 80, in: (g) => { if (!h.back) { flat(g, ellipse(-22, -34, 17, 27, 12, 0.3), rgba("#ffd9a0", 0.35), 1); flat(g, ellipse(26, -36, 12, 26, 12, -0.1), rgba("#ffd9a0", 0.25), 1); } } });
  fs.forEach((f, i) => { if (folded[i] && !h.back) paint(g, f.p, skin, { ...P0, sz: 24, seed: 301 + i }); });
  if (!h.back) paint(g, th.p, skin, { ...P0, sz: 26, seed: 300 });
  // drawing between and on the fingers
  for (let i = 0; i < 3; i++) { const a = base[i], b = base[i + 1], x = (a[0] + b[0]) / 2 + 1, y = Math.min(a[1], b[1]) + 2, an = (h.f[i][0] + h.f[i + 1][0]) / 2; brush(g, [[x, y + 6], [x + Math.sin(an * R) * 14, y - Math.cos(an * R) * 14]], ink * 0.62, { seed: 310 + i, taper: [0.5, 0] }); }
  fs.forEach((f, i) => { if (folded[i]) brush(g, f.p.filter((_, j) => j % 3 === 0), ink * 0.6, { closed: true, seed: 314 + i }); else if (h.back) { const q = f.mid; brush(g, [[q[0] - 6, q[1] + 2], [q[0], q[1] - 2], [q[0] + 6, q[1] + 2]], ink * 0.42, { seed: 318 + i }); } });
  if (!h.back || h.th[1] > 0.5) brush(g, th.p.filter((_, j) => j % 3 === 0).slice(0, 9), ink * 0.6, { seed: 322, taper: [0.3, 0.3] });
  if (!h.back && !folded[1]) { brush(g, [[-33, -48], [-8, -44], [4, -20], [2, 0]], ink * 0.5, { seed: 323 }); brush(g, [[-32, -56], [0, -56], [26, -46]], ink * 0.42, { seed: 324 }); }
  if (h.back || o.nails) [...fs, th].forEach((f, i) => { const c = i < 4 ? h.f[i][1] : h.th[1]; if (c > 0.7 || (!h.back && !o.nails)) return; const x = f.tip[0] + Math.sin(f.ta * R) * 2, y = f.tip[1] + 2; g.save(); g.translate(x, y); g.rotate(f.ta * R); flat(g, ellipse(0, 0, i === 3 ? 5 : 6.4, i === 3 ? 7 : 9), o.nails ?? mix(skin, "#ffe6cf", 0.55), 1); if (o.nails) flat(g, ellipse(-2, -3, 1.6, 2.6), "#ffd0e4", 1); g.restore(); });
  if (o.stain) for (let i = 0; i < 5; i++) flat(g, ellipse(-26 + hash(i) * 52, -20 - hash(i + 9) * 90, 4 + 6 * hash(i + 4), 3 + 5 * hash(i + 2)), rgba(o.stain, 0.75), 1);
  // Bhau's gold bulldozer, on the little finger
  if (o.ring) { const f = fs[3], q = folded[3] ? [base[3][0] + 6, base[3][1] - 8] : f.mid; g.save(); g.translate(q[0], q[1]); g.rotate(f.ta * R); if (o.flip) g.scale(-1, 1); bulldozer(g, ink); g.restore(); }
  // Pintya's bandaged left palm
  if (o.wrap) { paint(g, [[-43, -70], [-10, -78], [42, -66], [43, -30], [34, -8], [-24, -6], [-41, -34]], "#f6ead4", { ink: ink * 0.8, seed: 344, sz: 60, sc: "#b99cc0", hc: "#fffaf0", in: (g) => { for (let i = 0; i < 4; i++) brush(g, [[-50, -58 + i * 16], [0, -48 + i * 15], [50, -56 + i * 16]], ink * 0.4, { seed: 345 + i, col: "#8d7598", taper: [0, 0] }); } }); }
  g.restore();
}
/** Bhau's ring: a small gold bulldozer. */
export function bulldozer(g: G, ink: number) { brush(g, [[-12, 4], [0, 8], [12, 4]], 8, { col: "#ffc23a", seed: 326, taper: [0, 0] }); paint(g, [[-17, -10], [-6, -10], [-4, -24], [12, -24], [14, -10], [18, -8], [18, 2], [-17, 2]], "#ffc23a", { ink: ink * 0.6, seed: 327, round: 0.1, hc: "#fff3b0" }); paint(g, [[-19, 2], [19, 2], [15, 11], [-15, 11]], "#7a4a12", { ink: ink * 0.5, seed: 328, round: 0.4 }); paint(g, [[-24, -16], [-31, -4], [-29, 11], [-21, 11], [-18, -2]], "#ffe08a", { ink: ink * 0.55, seed: 329, round: 0.2 }); }
/** Raghu's right hand: gauze round the whole hand, a vermilion bloom, a loose tail. Never shows whether the thumb is there. */
export function bandaged(g: G, o: { ink?: number; flip?: boolean; s?: number; tail?: number; blood?: number } = {}) {
  const ink = o.ink ?? 6; g.save(); if (o.flip) g.scale(-1, 1); if (o.s) g.scale(o.s, o.s);
  const sw = (o.tail ?? 0) * 14;
  paint(g, tube([[22, 0], [44 + sw * 0.4, 22], [40 + sw, 50], [58 + sw * 1.6, 78]], [15, 17, 16, 12], 1), "#f3e6cf", { ink: ink * 0.8, seed: 330 });
  paint(g, [[-24, 14], [-38, -16], [-44, -54], [-40, -92], [-20, -118], [8, -124], [34, -112], [46, -78], [44, -40], [34, -8], [24, 14]], "#f6ead4", { ink, seed: 331, sz: 90, sc: "#b99cc0", hc: "#fffaf0", in: (g) => {
    for (let i = 0; i < 6; i++) brush(g, [[-60, 4 - i * 24], [-6, -8 - i * 24 + (i % 2) * 5], [60, -26 - i * 21]], ink * 0.5, { seed: 332 + i, col: "#8d7598", taper: [0.05, 0.05] });
    for (let i = 0; i < 3; i++) brush(g, [[-50, -78 + i * 26], [0, -66 + i * 22], [52, -36 + i * 18]], ink * 0.4, { seed: 340 + i, col: "#a78fae" });
    const b = o.blood ?? 1; flat(g, [[-30, -38], [-24, -62], [-6, -68], [6, -52], [2, -32], [-14, -22]].map(([x, y]) => [-12 + (x + 12) * b, -44 + (y + 44) * b] as P), "#E3261B", 1); flat(g, ellipse(-14, -46, 9 * b, 11 * b), "#a81420", 1); flat(g, circ(14, -40, 3.4 * b), "#E3261B", 1); flat(g, circ(-28, -14, 2.6 * b), "#E3261B", 1);
  } });
  g.restore();
}
export { shadeOf };
