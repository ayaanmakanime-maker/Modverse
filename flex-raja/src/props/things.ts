/** Hand props. Drawn in hand axes: held at the origin, business end towards -y. */
import { type G, type P, D, INK, PAL, at, brush, circ, curve, dab, ellipse, flat, hash, lettering, mix, paint, rgba, tube, dots, clipTo } from "../core/paint";
/** A portrait printed small: the pen gets finer with the print, as a photographed negative would. */
export function small(g: G, x: number, y: number, s: number, fn: () => void, rot = 0) { const o = D.pen; D.pen = Math.min(1, Math.max(0.2, s * D.k * 1.5)); at(g, x, y, s, rot, fn); D.pen = o; }
export function flashCamera(g: G, ink = 6, flash = 0) {
  paint(g, [[-74, -36], [74, -36], [80, 44], [-80, 44]], "#3a2a55", { ink, seed: 800, round: 0.15, hc: "#8a78b8" }); flat(g, [[-78, 2], [78, 2], [79, 32], [-79, 32]], "#8c2f3f", 0); brush(g, [[-76, -2], [76, -2]], ink * 0.6, { col: "#e8dcc0", seed: 801, taper: [0, 0] });
  paint(g, [[-30, -58], [30, -58], [36, -34], [-36, -34]], "#c9bfe0", { ink, seed: 802, round: 0.1 }); paint(g, circ(4, 6, 37), "#d9cfee", { ink, seed: 803 }); paint(g, circ(4, 6, 27), "#2a1d45", { ink: ink * 0.8, seed: 804 }); flat(g, ellipse(-5, -4, 9, 7), "#a9c8ff", 1); flat(g, circ(12, 16, 4), "#f52879", 1);
  paint(g, [[-70, -44], [-56, -44], [-58, -88], [-68, -88]], "#c9bfe0", { ink, seed: 805, round: 0 }); paint(g, ellipse(-62, -112, 42, 38, 16), "#e9e2f7", { ink, seed: 806 }); flat(g, ellipse(-62, -112, 30, 27), flash > 0 ? "#ffffff" : "#b9aee0", 1); flat(g, circ(-62, -112, 9), flash > 0 ? "#fff7c8" : "#fffbe6", 1);
  if (!flash) for (let i = 0; i < 6; i++) { const a = i * 1.05; brush(g, [[-62 + Math.cos(a) * 12, -112 + Math.sin(a) * 11], [-62 + Math.cos(a) * 28, -112 + Math.sin(a) * 25]], ink * 0.35, { col: "#6f5fa0", seed: 807 + i }); }
}
export function chappal(g: G, ink = 6) {
  const s: P[] = [[-30, 26], [-36, -40], [-30, -120], [-4, -152], [28, -144], [40, -104], [32, -36], [30, 26], [0, 40]];
  paint(g, s.map(([x, y]) => [x + 9, y + 7] as P), "#1f5fae", { ink, seed: 820 }); paint(g, s, "#f7f0dd", { ink, seed: 821, sz: 50 }); for (let i = 0; i < 5; i++) for (let j = -1; j <= 1; j++) flat(g, circ(3 + j * 15, -10 - i * 26, 3), "#c7b9a8", 1);
  paint(g, tube([[-32, -30], [-16, -84], [4, -112]], [15, 17, 12], 1), "#1f7fd0", { ink: ink * 0.85, seed: 822 }); paint(g, tube([[36, -30], [24, -80], [4, -112]], [15, 17, 12], 1), "#1f7fd0", { ink: ink * 0.85, seed: 823 });
}
export function knife(g: G, ink = 6) {
  paint(g, [[-15, 34], [15, 34], [13, -34], [-13, -34]], "#7a3a1c", { ink, seed: 830, round: 0.2 }); for (const y of [-14, 14]) flat(g, circ(0, y, 4), "#ffc23a", 1); paint(g, [[-21, -34], [21, -34], [21, -46], [-21, -46]], "#ffc23a", { ink, seed: 831, round: 0 });
  paint(g, [[-15, -46], [17, -46], [22, -150], [12, -212], [-6, -240], [-15, -150]], "#dfe6f7", { ink, seed: 832, round: 0.3, sc: "#8b86b8", hc: "#ffffff" }); brush(g, [[-7, -56], [-5, -210]], ink * 0.5, { col: "#ffffff", seed: 833 });
}
export function samosa(g: G, ink = 6, bite = 0) {
  paint(g, [[0, -58], [54, 30], [30, 44], [-36, 44], [-56, 28]], "#e59a3a", { ink, seed: 840, round: 0.3, sc: "#9a4a1c", hc: "#ffd98a", in: (g) => { for (let i = 0; i < 9; i++) flat(g, circ(-36 + 74 * hash(i), -20 + 56 * hash(i + 9), 2.6), "#a35a1e", 1); } }); brush(g, [[0, -52], [-8, 0], [-34, 40]], ink * 0.6, { seed: 841 });
  if (bite) { flat(g, circ(40, 14, 22), "#f0c060", 1); for (let i = 0; i < 4; i++) flat(g, circ(32 + i * 5, 8 + (i % 2) * 11, 5), i % 2 ? "#5d9b3a" : "#f7e08a", 1); }
}
export function phone(g: G, w: number, h: number, ink: number, screen: (g: G) => void, body = "#2b2140") {
  paint(g, [[-w / 2, -h / 2], [w / 2, -h / 2], [w / 2, h / 2], [-w / 2, h / 2]], body, { ink, seed: 850, round: 0.1, sz: w * 0.3 });
  const m = Math.min(w, h) * 0.07; clipTo(g, [[-w / 2 + m, -h / 2 + m * 1.6], [w / 2 - m, -h / 2 + m * 1.6], [w / 2 - m, h / 2 - m * 1.6], [-w / 2 + m, h / 2 - m * 1.6]], 0, () => screen(g));
}
export function mic(g: G, ink = 6) {
  paint(g, [[-13, 60], [13, 60], [17, -40], [-17, -40]], "#3a2a55", { ink, seed: 860, round: 0.1 }); paint(g, ellipse(0, -66, 32, 36), "#c9bfe0", { ink, seed: 861, in: (g) => { for (let i = -3; i <= 3; i++) { brush(g, [[-40, -66 + i * 11], [40, -66 + i * 11]], ink * 0.35, { seed: i + 9, taper: [0, 0] }); brush(g, [[i * 11, -104], [i * 11, -28]], ink * 0.35, { seed: i + 19, taper: [0, 0] }); } } }); paint(g, [[-34, -42], [34, -42], [28, -30], [-28, -30]], "#ffc23a", { ink: ink * 0.8, seed: 862, round: 0.2 });
}
/** Glycerine bottle; its label is a clue. */
export function glycerine(g: G, ink = 6, squeeze = 0) {
  const w = 62 - squeeze * 9; paint(g, [[-w, -96], [w, -96], [w + 8, -60], [w + 8, 118], [w, 132], [-w, 132], [-w - 8, 118], [-w - 8, -60]], "#bfe6ee", { ink, seed: 870, round: 0.25, sc: "#6d8fc0", hc: "#ffffff" });
  flat(g, [[-w - 2, 6], [w + 2, 0], [w + 2, 124], [-w - 2, 124]], rgba("#8fcfe0", 0.7), 0.1);
  paint(g, [[-30, -96], [30, -96], [22, -124], [-22, -124]], "#f52879", { ink, seed: 871, round: 0.1 }); paint(g, [[-14, -124], [14, -124], [5, -166], [-5, -166]], "#ff8ab4", { ink, seed: 872, round: 0.1 });
  paint(g, [[-w - 5, -46], [w + 5, -46], [w + 5, 88], [-w - 5, 88]], PAL.paper, { ink: ink * 0.7, seed: 873, round: 0, tex: 0.6, shade: 0.4, hot: 0.3 });
  const T = (s: string, y: number, z: number, c: string, f = "Baloo") => lettering(g, s, 0, y, z, { col: c, edgeW: 0, drop: [0, 0], plate: null, font: f });
  T("असली", -18, 42, "#c21f3a"); T("आँसू", 26, 42, "#c21f3a"); flat(g, [[-w - 4, 52], [w + 4, 52], [w + 4, 84], [-w - 4, 84]], "#007D78", 0); T("• रीफ़िल", 69, 27, "#fff4dd");
}
export function hankie(g: G, ink = 6, sag = 0, wet = 0) {
  paint(g, [[-90, -40], [-30, -56], [30, -50], [92, -38], [74, 30 + sag * 10], [40, 84 + sag * 22], [4, 62 + sag * 12], [-34, 92 + sag * 24], [-70, 34 + sag * 8]], "#fffaf0", { ink, seed: 880, round: 0.45, sc: "#a99ccf", sz: 90, in: (g) => { for (let i = 0; i < 4; i++) brush(g, [[-50 + i * 34, -50], [-46 + i * 30, 10], [-56 + i * 38, 84]], ink * 0.5, { seed: 881 + i, col: "#8d80bd" }); if (wet) flat(g, ellipse(0, 0, 44 * wet, 34 * wet, 12), rgba("#8fcfe0", 0.75), 1); } });
}
/** Prayer booklet with Raghu's oval portrait printed on the cover; face() paints the portrait. */
export function booklet(g: G, ink: number, face: ((g: G) => void) | null, o: { open?: number; hole?: boolean } = {}) {
  paint(g, [[-112, -150], [112, -150], [112, 150], [-112, 150]].map(([x, y]) => [x + 9, y + 9] as P), "#fff4dd", { ink, seed: 890, round: 0.03 }); paint(g, [[-112, -150], [112, -150], [112, 150], [-112, 150]], "#ff8a2a", { ink, seed: 891, round: 0.03, sz: 160, hc: "#ffc23a" });
  brush(g, [[-96, -134], [96, -134], [96, 134], [-96, 134]], ink * 0.7, { closed: true, col: "#c21f3a", seed: 892, round: 0 });
  lettering(g, "प्रार्थना", 0, -106, 46, { col: "#fff4dd", edge: "#8f1424", edgeW: 8, drop: [3, 3], dropCol: "#8f1424", plate: null, font: "Yatra" });
  const E = ellipse(0, 8, 74, 88, 20); flat(g, E, "#9fd8c8", 1); clipTo(g, E, 1, () => { if (face) small(g, 0, 26, 0.44, () => face(g)); }); brush(g, E, ink, { closed: true, seed: 893, col: "#c21f3a" });
  lettering(g, "रघु कांबले", 0, 120, 30, { col: "#8f1424", edgeW: 0, drop: [0, 0], plate: null, font: "Baloo" });
}
export function badge(g: G, r: number, ink: number, face: ((g: G) => void) | null, back = "#7fd6c8") {
  for (const s of [-1, 1]) paint(g, [[s * r * 0.1, r * 0.7], [s * r * 0.62, r * 0.6], [s * r * 0.8, r * 1.9], [s * r * 0.42, r * 1.66], [s * r * 0.12, r * 1.95]], s < 0 ? "#21132E" : "#4A2468", { ink: ink * 0.8, seed: 900 + s, round: 0 });
  const n = 18, z: P[] = Array.from({ length: n * 2 }, (_, i) => { const a = (i / (n * 2)) * 6.283, k = r * (i & 1 ? 1.02 : 1.2); return [Math.cos(a) * k, Math.sin(a) * k]; }); paint(g, z, "#21132E", { ink, seed: 903, round: 0.2 });
  paint(g, circ(0, 0, r * 0.94, 20), back, { ink: ink * 0.7, seed: 904 }); clipTo(g, circ(0, 0, r * 0.9, 20), 1, () => { if (face) small(g, 0, r * 0.14, r / 190, () => face(g)); }); brush(g, circ(0, 0, r * 0.92, 20), ink * 0.8, { closed: true, seed: 905 });
}
export function diya(g: G, ph: number, ink = 5) {
  paint(g, [[-34, -4], [34, -4], [46, -12], [30, 22], [0, 28], [-30, 22]], "#b5531f", { ink, seed: 910, round: 0.8 }); const f = Math.sin(ph * 9) * 4; paint(g, [[30, -14], [44 + f, -40], [38 + f, -66], [50 + f * 0.6, -44], [54, -18], [42, -8]], "#ffb21c", { ink: ink * 0.6, seed: 911, sc: "#f4661b", hc: "#fff3b0" });
}
export function agarbatti(g: G, ph: number, n = 3, ink = 5) { paint(g, [[-26, 0], [26, 0], [18, 22], [-18, 22]], "#ffc23a", { ink, seed: 920 }); for (let i = 0; i < n; i++) { const x = (i - (n - 1) / 2) * 16; brush(g, [[x * 0.4, 2], [x * 1.4, -130]], ink * 1.1, { col: "#6b2f17", seed: 921 + i, taper: [0, 0] }); flat(g, circ(x * 1.4, -132, 6), INK, 1); flat(g, circ(x * 1.4, -132, 4.4 + Math.sin(ph * 5 + i)), "#ff5a1f", 1); } }
void D; void curve; void dab; void mix;
