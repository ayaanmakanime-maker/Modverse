/** Flash-cut places: Bhau's daughter's wedding, and Sulu Press on a stormy night. */
import { type G, type P, D, INK, PAL, at, brush, circ, clipTo, curve, dab, dots, ellipse, flat, hash, lettering, linear, mix, paint, pool, rgba, texture, tube } from "../core/paint";
import { garland, marigold } from "../props/flowers";
import { plate } from "../core/stage";
export function weddingPlate(g: G) {
  plate(g, "wedding", -160, -140, 1400, 2200, (q) => {
    q.fillStyle = linear(q, 0, -100, 0, 2000, [[0, "#7a123f"], [0.5, "#d3286e"], [1, "#6d1140"]]); q.fillRect(-300, -200, 1700, 2400);
    for (let i = 0; i < 9; i++) { const x = -200 + i * 170; paint(q, [[x, -180], [x + 190, -180], [x + 170, 500], [x + 196, 1180], [x + 6, 1180], [x + 24, 480]], i % 2 ? "#ff8a2a" : "#f52879", { ink: 7, seed: 140 + i, sz: 150, round: 0.5, ang: 88 }); }
    for (let i = 0; i < 4; i++) paint(q, [[-160 + i * 380, -180], [240 + i * 380, -180], [200 + i * 380, 40], [40 + i * 380, 160], [-120 + i * 380, 40]], "#ffc23a", { ink: 8, seed: 150 + i, sz: 190, round: 0.8 });
    for (let i = 0; i < 4; i++) garland(q, [[-60 + i * 330, -40], [100 + i * 330, 230], [270 + i * 330, -40]], 22, i * 4 + 3, { leaf: true });
    q.fillStyle = "#8f1f3a"; q.fillRect(-300, 1180, 1700, 1000); for (let i = 0; i < 40; i++) dab(q, -200 + 1500 * hash(i), 1210 + 760 * hash(i + 40), 240, 40, 0, i % 2 ? "#b32d4c" : "#6d1230", 0.6, i, 5); brush(q, [[-300, 1180], [1400, 1180]], 26, { col: "#ffc23a", seed: 160, taper: [0, 0], boil: 0 });
    pool(q, 540, 520, 620, 620, "#ffd36b", 0.5);
  });
}
/** The iron box behind the groom. */
export function ironBox(g: G, ink = 7) {
  paint(g, [[-150, -86], [150, -86], [158, 92], [-158, 92]], "#5c6b8c", { ink, seed: 165, round: 0.03, hc: "#a9bbe0" }); paint(g, [[-160, -112], [160, -112], [152, -78], [-152, -78]], "#7486ad", { ink, seed: 166, round: 0.03 });
  for (const x of [-120, 0, 120]) { brush(g, [[x, -108], [x, 90]], 12, { seed: 167 + x, col: "#3b4666", taper: [0, 0] }); for (const y of [-60, 60]) flat(g, circ(x, y, 6), "#d5e0f7", 1); } paint(g, [[-26, -40], [26, -40], [24, 22], [-24, 22]], "#ffc23a", { ink: ink * 0.8, seed: 170, round: 0.2 }); flat(g, circ(0, -16, 7), INK, 1); flat(g, [[-3, -14], [3, -14], [5, 8], [-5, 8]], INK, 0); brush(g, tube([[-20, -42], [-16, -76], [16, -76], [20, -42]], [8, 8], 1).slice(0, 14), 7, { seed: 171 });
}
export function pressPlate(g: G) {
  plate(g, "press", -160, -140, 1400, 2200, (q) => {
    q.fillStyle = linear(q, 0, -100, 0, 2000, [[0, "#0c2a45"], [0.55, "#0f4f5c"], [1, "#0b1f38"]]); q.fillRect(-300, -200, 1700, 2400);
    for (let i = 0; i < 50; i++) dab(q, -200 + 1500 * hash(i), -100 + 1900 * hash(i + 50), 200, 46, -14 + 30 * hash(i + 3), ["#14606a", "#0a3550", "#1b7a78"][i % 3], 0.35, i, 8);
    // window onto the storm
    q.fillStyle = "#16294f"; q.fillRect(640, 130, 380, 420); pool(q, 830, 340, 260, 240, "#7fb0ff", 0.5); for (let i = 0; i < 6; i++) brush(q, [[640 + i * 76, 130], [640 + i * 76, 550]], 11, { seed: 180 + i, taper: [0, 0] }); for (let i = 0; i < 4; i++) brush(q, [[640, 130 + i * 140], [1020, 130 + i * 140]], 13, { seed: 190 + i, taper: [0, 0] });
    // wet sheets drying on wires
    for (const y of [70, 300]) { brush(q, [[-200, y - 20], [240, y + 14], [620, y - 6]], 6, { seed: 195, taper: [0, 0], col: "#d9cfee" }); for (let i = 0; i < 4; i++) { const x = -120 + i * 180, r = (hash(i + y) - 0.5) * 6; at(q, x, y + 10, 1, r, () => { paint(q, [[-62, 0], [62, 0], [64, 176], [-60, 180]], "#fff0d2", { ink: 6, seed: 196 + i, round: 0.03, sc: "#b99cc0" }); flat(q, circ(0, 78, 40), i % 2 ? "#F52879" : "#FF9D16", 1); flat(q, [[-44, 136], [44, 134], [44, 150], [-44, 152]], INK); paint(q, [[-8, -14], [8, -14], [8, 16], [-8, 16]], "#b5531f", { ink: 4, seed: 199 }); }); } }
  });
}
/** The press itself: ink drum, impression bed, a fresh sheet with Raghu's face. sheet() paints the print; roll turns the drum. */
export function pressMachine(g: G, roll: number, sheet: (g: G) => void, ink = 8) {
  paint(g, [[-520, 260], [520, 260], [560, 760], [-560, 760]], "#273a5c", { ink, seed: 210, round: 0.02, hc: "#4a68a0" }); for (let i = 0; i < 7; i++) flat(g, circ(-450 + i * 150, 330, 13), "#8fa6d6", 1);
  paint(g, [[-430, -40], [430, -40], [520, 268], [-520, 268]], "#fff0d2", { ink, seed: 211, round: 0, sc: "#c5a9c9", sz: 200 });
  g.save(); g.transform(1, 0, 0, 0.72, 0, 110); sheet(g); g.restore();
  // drum
  paint(g, tube([[-500, -120], [500, -120]], [170, 170], 0, 2), "#c21f3a", { ink: ink * 1.1, seed: 212, sz: 170, hc: "#ff6a5a", in: (g) => { for (let i = 0; i < 7; i++) { const y = -205 + ((i * 29 + roll * 40) % 200); brush(g, [[-520, y], [520, y]], 4, { col: "#7d0f24", seed: 213 + i, taper: [0, 0] }); } dab(g, -60, -176, 760, 22, 0, "#ffb3a0", 0.7, 214); } });
  for (const s of [-1, 1]) { paint(g, circ(s * 540, -120, 112), "#3b5488", { ink, seed: 220 + s, hc: "#7d9ad6" }); for (let i = 0; i < 6; i++) { const a = roll + i * 1.047; paint(g, tube([[s * 540, -120], [s * 540 + Math.cos(a) * 100, -120 + Math.sin(a) * 100]], [22, 16], 0), "#22355c", { ink: ink * 0.7, seed: 222 + i }); } flat(g, circ(s * 540, -120, 22), "#ffc23a", 1); }
}
/** Rain: slanted streaks; ph in frames. */
export function rain(g: G, ph: number, n = 70, col = "#a9d6ff", a = 0.5) { g.strokeStyle = rgba(col, a); g.lineWidth = 3.4; g.lineCap = "round"; g.beginPath(); for (let i = 0; i < n; i++) { const x = -80 + 1300 * hash(i), y = ((hash(i + 90) * 2200 + ph * (70 + 30 * hash(i + 7))) % 2200) - 140, l = 60 + 60 * hash(i + 3); g.moveTo(x, y); g.lineTo(x - l * 0.22, y + l); } g.stroke(); }
export function bolt(g: G, x: number, y: number, len: number, seed: number, w = 16) { const p: P[] = [[x, y]]; let cx = x; for (let i = 1; i <= 7; i++) { cx += (hash(seed + i) - 0.5) * len * 0.34; p.push([cx, y + (len * i) / 7]); } flat(g, tube(p, [w * 1.8, w * 1.4, 4], 0), INK, 0); flat(g, tube(p, [w, w * 0.8, 1], 0), "#fffbe6", 0); }
void D; void PAL; void clipTo; void curve; void dots; void ellipse; void lettering; void mix; void marigold; void texture;
