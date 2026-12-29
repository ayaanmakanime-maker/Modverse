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
  const c = curve(pts, false, 1, 16), n = c.length;
  for (const [k, al, ww, off] of [[0, a * 0.42, 1, 0.5], [1, a * 0.75, 0.46, 0.9], [2, a, 0.2, 1.25]] as number[][]) {
    const L: P[] = [], R: P[] = [];
    for (let i = 0; i < n; i++) {
      const u = i / (n - 1), p = c[Math.max(0, i - 1)], q = c[Math.min(n - 1, i + 1)], dx = q[0] - p[0], dy = q[1] - p[1], l = Math.hypot(dx, dy) || 1, nx = -dy / l, ny = dx / l, e = Math.pow(Math.sin(Math.PI * Math.min(1, u * 0.94 + 0.04)), 0.7);
      const o = w * off * 0.5 * e * Math.sin(u * 6.5 - ph * 2 + k * 1.9 + seed), h = w * ww * 0.5 * e * (0.72 + 0.28 * Math.sin(u * 10 - ph * 2.6 + k * 2.2)) + 1.2, x = c[i][0] + nx * o, y = c[i][1] + ny * o; L.push([x + nx * h, y + ny * h]); R.push([x - nx * h, y - ny * h]);
    }
    flat(g, [...L, ...R.reverse()], rgba(mix(col, "#ffffff", k * 0.3), al), 0);
  }
}
void INK;
