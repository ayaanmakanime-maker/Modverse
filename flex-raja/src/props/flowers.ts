/** Marigolds, garlands and incense smoke. */
import { type G, type P, D, INK, brush, circ, curve, flat, hash, paint, rgba, tube, mix, noise1 } from "../core/paint";
export function marigold(g: G, x: number, y: number, r: number, seed = 1, ink = 4.5, rot = 0) {
  const c = hash(seed * 1.3) < 0.5 ? "#FF9D16" : hash(seed * 1.3) < 0.8 ? "#ffb92e" : "#f47a12", n = 11, a0 = rot + hash(seed) * 6;
  const pts: P[] = Array.from({ length: n * 2 }, (_, i) => { const a = a0 + (i / (n * 2)) * Math.PI * 2, k = (i & 1 ? 0.84 : 1.05) * (0.94 + 0.12 * hash(seed + i)); return [x + Math.cos(a) * r * k, y + Math.sin(a) * r * k]; });
  paint(g, pts, c, { ink, seed: 400 + seed, sz: r * 1.5, sc: "#c2410f", hc: "#ffe066", tex: 0.5, boil: 0.35 });
  if (r * D.k > 9) { for (let k = 0; k < 2; k++) { const q = r * (0.68 - k * 0.3), m = 7 - k * 2; for (let i = 0; i < m; i++) { const a = a0 + k + (i / m) * 6.283; brush(g, [[x + Math.cos(a - 0.35) * q * 0.8, y + Math.sin(a - 0.35) * q * 0.8], [x + Math.cos(a) * q * 1.12, y + Math.sin(a) * q * 1.12], [x + Math.cos(a + 0.35) * q * 0.8, y + Math.sin(a + 0.35) * q * 0.8]], ink * 0.42, { seed: seed + i, col: "#a8330e", boil: 0.3 }); } } flat(g, circ(x - r * 0.05, y, r * 0.2), "#d4570f", 1); }
}
/** Flowers strung along a curve. leaves: green between flowers. */
export function garland(g: G, pts: P[], r: number, seed = 1, o: { ink?: number; leaf?: boolean; sag?: number } = {}) {
  const c = curve(pts, false, 1, 16), step = r * 1.42; let acc = 0, i = 0; const at: { p: P; a: number }[] = [{ p: c[0], a: 0 }];
  for (let j = 1; j < c.length; j++) { let d = Math.hypot(c[j][0] - c[j - 1][0], c[j][1] - c[j - 1][1]); const l = d; while (acc + d >= step) { const u = 1 - (d - (step - acc)) / l; const p: P = [c[j - 1][0] + (c[j][0] - c[j - 1][0]) * u, c[j - 1][1] + (c[j][1] - c[j - 1][1]) * u]; at.push({ p, a: Math.atan2(c[j][1] - c[j - 1][1], c[j][0] - c[j - 1][0]) }); d -= step - acc; acc = 0; if (++i > 400) return; } acc += d; }
  brush(g, c.filter((_, j) => j % 6 === 0), 5, { seed, col: "#5f3a12", taper: [0, 0] });
  if (o.leaf) at.forEach(({ p, a }, k) => { if (k % 3) return; for (const s of [-1, 1]) { const n = a + s * 1.4; paint(g, [[p[0], p[1]], [p[0] + Math.cos(n - 0.4) * r, p[1] + Math.sin(n - 0.4) * r], [p[0] + Math.cos(n) * r * 1.9, p[1] + Math.sin(n) * r * 1.9], [p[0] + Math.cos(n + 0.4) * r, p[1] + Math.sin(n + 0.4) * r]], "#2f8f4f", { ink: (o.ink ?? 4.5) * 0.8, seed: k + 3 }); } });
  at.forEach(({ p }, k) => marigold(g, p[0], p[1], r * (0.92 + 0.16 * hash(seed + k)), seed + k, o.ink));
}
/** Curling incense smoke along a path: a pale ribbon that folds over itself. ph moves the curl. */
export function smoke(g: G, pts: P[], w: number, ph: number, col = "#cdbce0", a = 0.8, seed = 1) {
  const c = curve(pts, false, 1, 10), n = c.length; for (const [k, al, ww] of [[0, a * 0.5, 1.6], [1, a, 0.8], [2, a * 0.9, 0.35]] as number[][]) {
    const q = c.map(([x, y], i) => { const u = i / (n - 1), b = w * 1.5 * u * Math.sin(u * 9 - ph * 2.2 + k * 0.9 + seed); return [x + b, y + b * 0.35 + noise1(u * 6 + ph, seed + k) * w * 0.4] as P; });
    flat(g, tube(q.filter((_, i) => i % 2 === 0), Array.from({ length: 9 }, (_, i) => w * ww * (0.25 + 0.9 * Math.abs(Math.sin(i * 0.9 - ph * 1.6 + k))) * (1 - (i / 9) * 0.3) + 1), 1, 3), rgba(mix(col, "#ffffff", k * 0.25), al), 0);
  }
}
void INK;
