/** Raghu's own memorial: a chawl courtyard hall at night, blue tarpaulin, garlands, the framed photo, and Bhau's stage. */
import { type G, type P, D, INK, PAL, at, brush, circ, clipTo, curve, dab, dots, ellipse, flat, hash, lettering, linear, mix, paint, pool, rgba, texture, tube, layerOf, tint, stamp, noise1 } from "../core/paint";
import { garland, marigold } from "../props/flowers";
import { diya, agarbatti } from "../props/things";
import { person, raghuC, cooker } from "../cast/body";
import { bhau, raghu, raghuBack } from "../cast/heads";
import { VIS, type Face } from "../cast/face";
import { plate } from "../core/stage";

const quad = (g: G, a: P, b: P, c: P, d: P, col: string) => flat(g, [a, b, c, d], col);
/** Light through a local-train grille, thrown across a wall. */
export function grille(g: G, x: number, y: number, w: number, h: number, skew: number, col: string, a: number, n = 7) {
  g.save(); g.globalCompositeOperation = "screen"; g.globalAlpha = a; g.transform(1, skew, skew * 0.6, 1, x, y);
  for (let i = 0; i < n; i++) for (let j = 0; j < 3; j++) { const u = (i / n) * w, v = (j / 3) * h; flat(g, [[u + 6, v + 8], [u + w / n - 10, v + 10], [u + w / n - 12, v + h / 3 - 9], [u + 8, v + h / 3 - 8]], col, 0.15); }
  g.restore();
}
export function tarp(g: G, y: number, col = "#1f62c4") {
  const top = -140; paint(g, [[-200, top], [1300, top], [1290, y - 60], [1130, y - 6], [940, y - 70], [720, y + 16], [520, y - 40], [330, y + 34], [130, y - 46], [-60, y + 10], [-200, y - 50]], col, { ink: 8, seed: 20, sz: 260, round: 0.75, hc: "#5fb0f0", ang: 12, in: (g) => { for (let i = 0; i < 8; i++) { const x = -120 + i * 190; brush(g, [[x, top], [x + 40, y - 190], [x + 60 + 40 * hash(i), y - 40]], 7, { seed: 21 + i, col: i % 2 ? "#0f3a86" : "#8fd0ff", taper: [0.1, 0.6] }); } } });
  for (let i = 0; i < 5; i++) { const x = 60 + i * 240; flat(g, circ(x, y - 40 + (i % 2) * 40, 9), INK, 1); flat(g, circ(x, y - 40 + (i % 2) * 40, 5), "#d9cfee", 1); }
}
export function bulbs(g: G, pts: P[], ph: number, n = 12) {
  const c = curve(pts, false, 1, 12); brush(g, c.filter((_, i) => i % 6 === 0), 4, { seed: 31, taper: [0, 0], boil: 0 });
  for (let i = 0; i < n; i++) { const [x, y] = c[Math.floor(((i + 0.5) / n) * (c.length - 1))], on = hash(Math.floor(ph * 3) + i * 7) > 0.12, col = ["#ffd36b", "#ff7fae", "#7fe0d0"][i % 3]; if (on) pool(g, x, y + 16, 60, 60, col, 0.5); paint(g, ellipse(x, y + 15, 10, 14, 10), on ? mix(col, "#ffffff", 0.45) : col, { ink: 4, seed: 32 + i, tex: 0, boil: 0 }); }
}
/** Back wall with painted dado, damp patches, a sign-writer's notice and the grille window. */
export function wall(g: G, o: { window?: boolean; sign?: boolean } = {}) {
  g.fillStyle = linear(g, 0, -200, 0, 1100, [[0, "#3a2160"], [0.6, "#6a3a80"], [1, "#8b4a86"]]); g.fillRect(-300, -200, 1700, 1500);
  for (let i = 0; i < 70; i++) dab(g, -250 + 1600 * hash(i), -100 + 1050 * hash(i + 70), 160 + 200 * hash(i + 3), 40 + 40 * hash(i + 5), -20 + 50 * hash(i + 8), ["#7d4796", "#54307a", "#9a5590", "#432767"][i % 4], 0.35, i, 12);
  pool(g, 760, 300, 760, 640, "#ff9d5a", 0.4); pool(g, 300, 760, 500, 420, "#f52879", 0.14);
  g.fillStyle = "#0e6e6c"; g.fillRect(-300, 930, 1700, 420); for (let i = 0; i < 40; i++) dab(g, -250 + 1600 * hash(i + 200), 960 + 340 * hash(i + 170), 200, 44, 4 * hash(i), ["#0a5a5e", "#148a80", "#0c7f78"][i % 3], 0.5, i + 200, 6);
  brush(g, [[-300, 930], [500, 926], [1400, 932]], 26, { col: "#ffecc6", seed: 40, taper: [0, 0], boil: 0 }); brush(g, [[-300, 950], [500, 946], [1400, 952]], 8, { col: "#f52879", seed: 41, taper: [0, 0], boil: 0 });
  for (const [x, y, r] of [[210, 520, 90], [980, 690, 70], [930, 160, 60]]) { const p: P[] = Array.from({ length: 11 }, (_, i) => { const a = (i / 11) * 6.28, k = r * (0.6 + 0.6 * hash(i + x)); return [x + Math.cos(a) * k * 1.2, y + Math.sin(a) * k]; }); flat(g, p, "#c79a86", 0.5); brush(g, p, 4, { closed: true, seed: x, round: 0.4, boil: 0 }); for (let j = 0; j < 3; j++) brush(g, [[x - r * 0.6, y - r * 0.3 + j * r * 0.35], [x + r * 0.6, y - r * 0.25 + j * r * 0.35]], 3, { col: "#8d5a5a", seed: j, boil: 0 }); }
  if (o.window) { const X = -40, Y = 330, w0 = 270, h0 = 420; paint(g, [[X - 26, Y - 26], [X + w0 + 26, Y - 26], [X + w0 + 26, Y + h0 + 26], [X - 26, Y + h0 + 26]], "#b5531f", { ink: 8, seed: 42, round: 0, sz: 80 }); g.fillStyle = "#16294f"; g.fillRect(X, Y, w0, h0); g.save(); g.beginPath(); g.rect(X, Y, w0, h0); g.clip(); pool(g, X + 190, Y + 320, 200, 160, "#e3261b", 0.5); pool(g, X + 60, Y + 60, 160, 140, "#7fe0d0", 0.3); flat(g, [[X, Y + 300], [X + 90, Y + 250], [X + 170, Y + 270], [X + 270, Y + 220], [X + 270, Y + 420], [X, Y + 420]], "#0d1836"); for (let i = 0; i < 12; i++) flat(g, [[X + 14 + (i % 5) * 52, Y + 320 + Math.floor(i / 5) * 34], [X + 34 + (i % 5) * 52, Y + 318 + Math.floor(i / 5) * 34], [X + 34 + (i % 5) * 52, Y + 338 + Math.floor(i / 5) * 34], [X + 14 + (i % 5) * 52, Y + 340 + Math.floor(i / 5) * 34]], i % 3 ? "#ffd36b" : "#ff7fae"); g.restore(); for (let i = 1; i < 6; i++) brush(g, [[X + (i * w0) / 6, Y], [X + (i * w0) / 6, Y + h0]], 9, { seed: 43 + i, taper: [0, 0], boil: 0 }); for (let i = 1; i < 4; i++) brush(g, [[X, Y + (i * h0) / 4], [X + w0, Y + (i * h0) / 4]], 12, { seed: 50 + i, taper: [0, 0], boil: 0 }); }
  if (o.sign) { paint(g, [[800, 470], [1130, 462], [1134, 660], [806, 668]], "#1f3f4a", { ink: 8, seed: 55, round: 0, sz: 140, hc: "#3a6a78" }); lettering(g, "शोकसभा", 966, 530, 74, { col: "#fff4dd", edgeW: 0, drop: [0, 0], plate: null, font: "Kalam", rot: -1 }); lettering(g, "रात ८ बजे", 966, 612, 48, { col: "#ffc23a", edgeW: 0, drop: [0, 0], plate: null, font: "Kalam", rot: -1 }); }
}
/** The same boards from a low angle: starts at y0 and runs right off the bottom of the frame. */
export function lowFloor(g: G, y0: number) { g.save(); g.translate(0, y0); g.scale(1, 1.75); g.translate(0, -1330); floor(g, 1330); g.restore(); }
export function floor(g: G, y0 = 1330) {
  g.fillStyle = linear(g, 0, y0, 0, 2050, [[0, "#b9a7d6"], [0.35, "#e6d9ea"], [1, "#8f7bb8"]]); g.fillRect(-300, y0, 1700, 2100 - y0);
  for (let i = 0; i < 26; i++) { const u = hash(i + 30); dab(g, -200 + 1500 * hash(i), y0 + 30 + 620 * u, 300 + 200 * u, 30 + 40 * u, (hash(i + 4) - 0.5) * 8, i % 2 ? "#fff6ea" : "#a48fc9", 0.42, i + 300, 6); }
  for (let i = -5; i <= 5; i++) brush(g, [[540 + i * 120, y0], [540 + i * 210, y0 + 260], [540 + i * 420, 2100]], 5, { seed: 60 + i, col: "#6f5a9c", taper: [0.2, 0.1], boil: 0 });
  brush(g, [[-300, y0], [540, y0 + 4], [1400, y0]], 9, { seed: 72, taper: [0, 0], boil: 0 });
}
/* ---------- the photograph ---------- */
export const FR = { w: 400, h: 500 };
/** The picture as printed: burnt half of the moustache is on the picture's own right as we look at it (screen right). */
export const PRINT: Face = { t: 0, burnt: "R", m: { ...VIS.X, s: 0.45 }, bl: [0.35, 0], br: [0.6, 0.05], ll: 1, lr: 1 };
export function printedRaghu(g: G, e: Face, dy = 0) { person(g, raghuC, { noLegs: true, print: true, hL: [-150, 420 + dy], hR: [150, 420 + dy], hip: [0, 360 + dy], face: { ...PRINT, ...e, burnt: "R" }, ink: 6 }); }
function backdrop(g: G) {
  g.fillStyle = "#19a08f"; g.fillRect(-FR.w / 2, -FR.h / 2, FR.w, FR.h); for (let i = 0; i < 14; i++) { const a = (i / 14) * 6.283, b = a + 0.22; flat(g, [[0, -40], [Math.cos(a) * 520, -40 + Math.sin(a) * 520], [Math.cos(b) * 520, -40 + Math.sin(b) * 520]], "#5fd0b8"); }
  texture(g, { x0: -FR.w / 2, y0: -FR.h / 2, w: FR.w, h: FR.h }, 40, 0.5, 3); pool(g, 0, -40, 260, 260, "#fff0b0", 0.55);
}
const SIL = (g: G) => { at(g, 0, 40, 0.92, 0, () => printedRaghu(g, {})); };
/** The photo itself, inside its frame. mode "live": printed face (posed by e). "empty": his silhouette is missing and the press mark shows through, reversed. */
export function photo(g: G, mode: "live" | "empty", e: Face = {}, o: { clue?: number } = {}) {
  clipTo(g, [[-FR.w / 2, -FR.h / 2], [FR.w / 2, -FR.h / 2], [FR.w / 2, FR.h / 2], [-FR.w / 2, FR.h / 2]], 0, () => {
    backdrop(g);
    if (mode === "live") { at(g, 0, 40, 0.92, 0, () => printedRaghu(g, e)); dots(g, [-FR.w / 2, -FR.h / 2, FR.w / 2, FR.h / 2], [0, FR.h / 2], [0, -FR.h / 2], 0.16, 0.02, INK, 9, 24); }
    else {
      const sil = tint(layerOf(g, SIL), "#fff4dc"); stamp(g, sil, 5, 6, 0.6, "multiply"); stamp(g, sil);
      for (let i = 0; i < 26; i++) { const a = -2.7 + i * 0.09; void a; }
      if (o.clue !== 0) { g.save(); g.scale(-1, 1); const T = (s: string, y: number, z: number) => lettering(g, s, 0, y, z, { col: "#c21f3a", edgeW: 0, drop: [0, 0], plate: null, font: "Baloo" }); T("सुलू प्रेस", 40, 74); T("• लॉट ४७", 118, 62); brush(g, [[-110, -2], [0, -6], [110, -2]], 5, { col: "#c21f3a", seed: 77, taper: [0.1, 0.1], boil: 0 }); brush(g, [[-110, 162], [0, 158], [110, 162]], 5, { col: "#c21f3a", seed: 78, taper: [0.1, 0.1], boil: 0 }); g.restore(); }
    }
    g.save(); g.globalCompositeOperation = "screen"; flat(g, [[-260, 40], [-60, -280], [10, -280], [-210, 60]], "rgba(255,255,255,0.2)"); flat(g, [[-150, 130], [80, -280], [104, -280], [-126, 140]], "rgba(255,255,255,0.14)"); g.restore();
  });
}
export function frameBox(g: G, ink = 7) {
  const w = FR.w / 2, h = FR.h / 2, k = 38, O: P[] = [[-w - k, -h - k], [w + k, -h - k], [w + k, h + k], [-w - k, h + k]], I: P[] = [[-w, -h], [w, -h], [w, h], [-w, h]];
  g.save(); g.beginPath(); for (const [i, p] of O.entries()) i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]); g.closePath(); for (const [i, p] of [...I].reverse().entries()) i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]); g.closePath(); g.fillStyle = "#e08a1c"; g.fill(); g.clip("evenodd");
  quad(g, [-w - k, -h - k], [w + k, -h - k], [w, -h], [-w, -h], "#ffc23a"); quad(g, [-w - k, -h - k], [-w, -h], [-w, h], [-w - k, h + k], "#ffb02a"); quad(g, [w + k, -h - k], [w + k, h + k], [w, h], [w, -h], "#a8501a"); quad(g, [-w - k, h + k], [w + k, h + k], [w, h], [-w, h], "#8d3c16"); texture(g, { x0: -w - k, y0: -h - k, w: 2 * w + 2 * k, h: 2 * h + 2 * k }, 5, 0.5, 6);
  for (let i = 0; i < 26; i++) { const t = i / 26, L = 2 * (2 * w + 2 * h) * t; const per = (q: number): P => { const a = 2 * w + k, b = 2 * h + k; q %= 2 * (a + b); if (q < a) return [-w - k / 2 + q, -h - k / 2]; q -= a; if (q < b) return [w + k / 2, -h - k / 2 + q]; q -= b; if (q < a) return [w + k / 2 - q, h + k / 2]; return [-w - k / 2, h + k / 2 - (q - a)]; }; const p = per(L); flat(g, circ(p[0], p[1], 9), "#8d3c16", 1); flat(g, circ(p[0] - 2, p[1] - 2, 6), "#ffe08a", 1); }
  g.restore(); brush(g, O, ink, { closed: true, seed: 80, round: 0, boil: 0.3 }); brush(g, I, ink * 0.8, { closed: true, seed: 81, round: 0, boil: 0.3 });
  for (const sx of [-1, 1]) for (const sy of [-1, 1]) marigold(g, sx * (w + k * 0.5), sy * (h + k * 0.5), 25, 5 + sx + sy * 3, ink * 0.7);
}
/** Name plate under the photo. */
export function nameplate(g: G, y: number, ink = 6) { paint(g, [[-150, y - 34], [150, y - 34], [158, y + 34], [-158, y + 34]], "#21132E", { ink, seed: 84, round: 0, hc: "#4A2468" }); lettering(g, "स्व. रघु कांबले", 0, y + 3, 46, { col: "#ffc23a", edgeW: 0, drop: [0, 0], plate: null, font: "Yatra" }); }
/** The garland hung on the frame; swing in degrees. */
export function frameGarland(g: G, swing = 0, broken = 0) {
  const w = FR.w / 2 + 34, h = FR.h / 2 + 34, s = swing * 5; if (broken) { garland(g, [[-w, -h + 10], [-w - 10 - s, -20], [-w + 30 - s, h + 20]], 24, 3); garland(g, [[w, -h + 10], [w + 14 - s, 40], [w - 20 - s, h + 60]], 24, 9); return; }
  garland(g, [[-w, -h + 6], [-w + 6 + s * 0.4, 60], [-70 + s, h - 60], [0 + s, h - 10], [70 + s, h - 60], [w - 6 + s * 0.4, 60], [w, -h + 6]], 25, 3);
}
export function altar(g: G) {
  paint(g, [[-430, 0], [430, 0], [470, 60], [-470, 60]], "#fff4e6", { ink: 7, seed: 86, round: 0, sc: "#a99ccf", sz: 80 });
  paint(g, [[-470, 60], [470, 60], [478, 330], [380, 316], [280, 336], [170, 318], [60, 338], [-60, 318], [-170, 338], [-290, 318], [-390, 336], [-478, 326]], "#fff4e6", { ink: 7, seed: 87, round: 0.2, sc: "#a99ccf", sz: 220, in: (g) => { for (let i = -4; i <= 4; i++) brush(g, [[i * 104, 62], [i * 108 + 6, 200], [i * 112, 336]], 6, { seed: 88 + i, col: "#8d80bd", taper: [0.1, 0.4] }); } });
  brush(g, [[-470, 84], [0, 88], [470, 84]], 22, { col: PAL.rani, seed: 97, taper: [0, 0], boil: 0 }); for (let i = 0; i < 24; i++) flat(g, circ(-450 + i * 39, 86, 6), "#ffc23a", 1);
}
export function offerings(g: G, ph: number) {
  at(g, -330, 26, 1.25, 0, () => diya(g, ph)); at(g, 340, 26, 1.25, 0, () => diya(g, ph + 1.7)); at(g, 210, 6, 1.05, 0, () => agarbatti(g, ph));
  for (const [x, c] of [[-230, "#ffd23a"], [-196, "#ffd23a"], [-214, "#ffd23a"]] as [number, string][]) paint(g, tube([[x - 20, 8], [x, 34], [x + 40, 36]], [10, 22, 8], 1), c, { ink: 5, seed: x + 400 }); paint(g, circ(-130, 24, 26), "#e3261b", { ink: 5, seed: 98, hc: "#ff8a5a" }); paint(g, ellipse(-92, 30, 24, 20), "#ff8a2a", { ink: 5, seed: 99 });
}
/** Whole back view of the hall, cached. */
export function hallPlate(g: G) { plate(g, "hall", -160, -140, 1400, 2200, (q) => { wall(q, { window: true, sign: true }); grille(q, 330, 380, 420, 470, -0.12, "#ffcf8a", 0.16); floor(q); }); }
export function hallTop(g: G, ph: number) {
  plate(g, "tarp", -200, -150, 1500, 620, (q) => { tarp(q, 230); for (let i = 0; i < 6; i++) { const x = 60 + i * 192; garland(q, [[x, 190], [x + 4, 280 + (i % 2) * 60], [x, 360 + (i % 2) * 90]], 19, i * 5 + 2, { leaf: true, ink: 4 }); } });
  bulbs(g, [[-60, 250], [240, 330], [540, 270], [840, 340], [1140, 250]], ph);
}
/* ---------- Bhau's stage ---------- */
/** Flex banner. look -1..1: the printed eyes follow whoever moves. */
export function flexBanner(g: G, look: number, lookY = 0) {
  const W2 = 640, H2 = 330, E: P[] = [[-W2, -H2 + 8], [-200, -H2 - 10], [200, -H2 + 4], [W2, -H2 - 8], [W2 + 8, 40], [W2 - 14, H2 - 60], [W2 - 60, H2 - 8], [W2 - 110, H2 - 30], [200, H2 + 6], [-260, H2 - 6], [-W2 + 20, H2 + 10], [-W2 - 8, 60]];
  paint(g, E, "#ffd23a", { ink: 9, seed: 120, round: 0.12, sz: 420, shade: 0.3, hc: "#fff0a0", hot: 0.6, in: (g) => {
    for (let i = 0; i < 18; i++) { const a = (i / 18) * 6.283, b = a + 0.17; flat(g, [[-390, 20], [-390 + Math.cos(a) * 1400, 20 + Math.sin(a) * 1400], [-390 + Math.cos(b) * 1400, 20 + Math.sin(b) * 1400]], rgba("#ff7a1a", 0.8)); }
    flat(g, [[-W2 - 20, H2 - 96], [W2 + 20, H2 - 112], [W2 + 20, H2 + 30], [-W2 - 20, H2 + 30]], "#c21f3a");
  } });
  clipTo(g, E, 0.12, () => at(g, -390, 36, 1.22, 0, () => { paint(g, [[-60, 120], [-230, 180], [-260, 420], [260, 420], [230, 180], [60, 120]], "#f3efe4", { ink: 7, seed: 122, sc: "#a99ccf" }); bhau(g, { t: 0.12, m: { ...VIS.X, s: 0.9 }, cheek: 0.5, bl: [0.5, -0.1], br: [0.5, -0.1], ix: look, iy: lookY }, { ink: 6 }); }));
  dots(g, [-W2, -H2, -140, H2], [-600, 300], [-300, -200], 0.16, 0, INK, 11, 20);
  const T = (s: string, x: number, y: number, z: number, c: string, e: string, font = "Baloo") => lettering(g, s, x, y, z, { col: c, edge: e, edgeW: z * 0.16, drop: [z * 0.05, z * 0.06], dropCol: e, plate: null, font });
  T("सतरंगी पुल हादसा", 210, -190, 104, "#fff8e6", "#8f1424"); T("• ४७ मृतक •", 210, -56, 124, "#e3201f", "#fff8e6"); T("जनसेवक भाऊ बटर", 230, 92, 74, "#21132E", "#fff8e6", "Yatra"); at(g, 560, 214, 0.92, 0, () => cooker(g, 6, 1)); T("आपके दुख में, आपके साथ", 60, 270, 58, "#fff8e6", "#6d0c22");
  for (const x of [-W2 + 26, W2 - 30]) { flat(g, circ(x, -H2 + 26, 10), INK, 1); brush(g, [[x, -H2 + 24], [x * 1.12, -H2 - 130]], 8, { seed: 125, col: "#e8dcc0", taper: [0, 0], boil: 0 }); }
}
export function stagePlate(g: G) { plate(g, "stage", -160, -140, 1400, 2200, (q) => { wall(q, {}); q.fillStyle = "#5a1f3d"; q.fillRect(-300, 1130, 1700, 1000); for (let i = 0; i < 40; i++) dab(q, -200 + 1500 * hash(i), 1160 + 800 * hash(i + 40), 260, 40, 0, i % 2 ? "#7a2a4d" : "#471630", 0.6, i, 5); for (let i = 0; i < 9; i++) { const x = -160 + i * 180; paint(q, [[x, 1130], [x + 180, 1130], [x + 176, 1300], [x + 90, 1346], [x + 4, 1300]], i % 2 ? "#fff4e6" : PAL.gold, { ink: 7, seed: 130 + i, round: 0.35, sc: "#a99ccf" }); } brush(q, [[-300, 1130], [540, 1126], [1400, 1130]], 30, { col: "#ffecc6", seed: 140, taper: [0, 0], boil: 0 }); brush(q, [[-300, 1112], [540, 1108], [1400, 1112]], 7, { seed: 141, taper: [0, 0], boil: 0 }); }); }
void D; void noise1; void raghu; void raghuBack; void PAL;
