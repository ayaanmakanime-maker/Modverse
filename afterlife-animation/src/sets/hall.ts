/** The afterlife hall: a warm ivory welcome-home party room, painted in one-point perspective (wide = design frame). */
import { stroke, shape, shadeCol, mixCol, rgba, pathOf, smooth, type G, type Pt } from "../draw/brush";
import { painted, poly, grad, hatch, shaft, glow, sag, texturize, letters, mottle, radial, filt, PI } from "../draw/paint";
import { hash, lerp, clamp } from "../utilities/math";
import { HAND } from "../render/fonts";

export const HALL = {
  vp: [540, 1020] as Pt,
  wallTop: 230, floorY: 1240, wallL: 90, wallR: 990,
  ivory: "#E9DFC8", ivoryD: "#CDBE9F", gold: "#C9A45C", umber: "#5B4636", stone: "#CDBB98", stoneD: "#A38B68",
  sky: "#DCEAF3", skyD: "#A9C6DE", red: "#B0262B",
};
const H_ = HALL;

/** Back wall, ceiling, side walls, windows, columns, doorway and floor. Static painting. */
export function hallBack(g: G) {
  const { wallTop: T, floorY: F, wallL: L, wallR: R } = H_;
  // ceiling: warm dark coffers
  grad(g, 0, 0, 0, T, [[0, "#5A4636"], [1, "#7A6250"]], [0, 0, 1080, T + 2]);
  for (let i = 0; i < 7; i++) {
    const x = lerp(L, R, i / 6);
    stroke(g, [[x, T], [lerp(-300, 1380, i / 6), -40]], { w: 10, col: "#4A392C", seed: 900 + i, boil: 0 });
  }
  stroke(g, [[0, T - 70], [1080, T - 70]], { w: 6, col: "#4A392C", seed: 910, boil: 0 });
  // back wall
  painted(g, [[L, T], [R, T], [R, F], [L, F]], H_.ivory, { line: null, seed: 1, mottle: 0.7, grad: 0.18 });
  // dado rail and skirting
  poly(g, [[L, F - 90], [R, F - 90], [R, F], [L, F]], "#D8C9A9");
  stroke(g, [[L, F - 92], [R, F - 92]], { w: 4, col: H_.gold, seed: 2, boil: 0 });
  stroke(g, [[L, T + 6], [R, T + 6]], { w: 7, col: H_.gold, seed: 3, boil: 0 });
  // side walls (left darker: it faces away from the key light... it is the light side's own wall)
  painted(g, [[0, -40], [L, T], [L, F], [0, F + 200]], "#D9CAAA", { line: null, seed: 4, mottle: 0.6, grad: 0.3 });
  painted(g, [[1080, -40], [R, T], [R, F], [1080, F + 200]], "#C4B191", { line: null, seed: 5, mottle: 0.6, grad: 0.3 });
  // doorway on the left wall (the way back): dark arch with a faint cool glow
  const door: Pt[] = [[22, F + 150], [22, 760], [40, 640], [70, 610], [70, F + 6]];
  poly(g, door, "#15161C");
  g.save(); pathOf(g, door); g.clip();
  g.fillStyle = radial(g, 46, 900, 260, [[0, "rgba(90,110,140,0.35)"], [1, "rgba(0,0,0,0)"]]);
  g.fillRect(0, 600, 100, 800);
  g.restore();
  stroke(g, door, { w: 3, col: "#3A2E25", closed: false, seed: 6, boil: 0 });
  // windows: three arches of pale, cool afterlife light
  const arch = (x0: number, x1: number, y0: number, y1: number, seed: number) => {
    const cx = (x0 + x1) / 2, rx = (x1 - x0) / 2;
    const pts: Pt[] = [[x0, y1], [x0, y0 + rx]];
    for (let i = 0; i <= 16; i++) { const a = PI + (i / 16) * PI; pts.push([cx + Math.cos(a) * rx, y0 + rx + Math.sin(a) * rx]); }
    pts.push([x1, y1]);
    // deep reveal (wall thickness) then the glass
    poly(g, pts.map(([x, y]) => [x + (x - cx) * 0.08, y - 8] as Pt), "#BFAE8D");
    const gr = g.createLinearGradient(0, y0, 0, y1);
    gr.addColorStop(0, "#F4F8FA"); gr.addColorStop(0.55, H_.sky); gr.addColorStop(1, "#C9DCEA");
    poly(g, pts, gr as unknown as string);
    g.save(); pathOf(g, pts); g.clip();
    // soft clouds of light beyond the glass
    filt(g, "blur(16px)");
    for (let i = 0; i < 6; i++) {
      g.fillStyle = rgba("#FFFFFF", 0.55);
      g.beginPath(); g.ellipse(x0 + hash(seed + i) * (x1 - x0), y0 + (0.3 + 0.6 * hash(seed * 3 + i)) * (y1 - y0), 40 + 50 * hash(i + seed), 18, 0, 0, 2 * PI); g.fill();
    }
    filt(g, "none");
    // a far blue tree glimpsed through the centre window
    if (seed === 30) {
      // a far tree in the light beyond: trunk and a loose crown of blue-grey dabs
      filt(g, "blur(2px)");
      g.fillStyle = rgba("#8C9AA8", 0.5);
      g.fillRect(cx + 38, y1 - 120, 9, 120);
      for (let i = 0; i < 38; i++) {
        const a = hash(i * 3.1) * 2 * PI, r = 95 * Math.sqrt(hash(i * 7.3));
        g.fillStyle = rgba(i % 3 ? "#9DB6D6" : "#B9CBE2", 0.55);
        g.beginPath(); g.ellipse(cx + 42 + Math.cos(a) * r * 1.2, y1 - 190 + Math.sin(a) * r * 0.75, 16, 11, a, 0, 2 * PI); g.fill();
      }
      filt(g, "none");
    }
    // mullions and transom
    const mc = "#8C7A5E";
    stroke(g, [[cx, y0 + 4], [cx, y1]], { w: 6, col: mc, seed: seed + 1, boil: 0 });
    for (const f of [0.42, 0.72]) stroke(g, [[x0, lerp(y0 + rx, y1, f)], [x1, lerp(y0 + rx, y1, f)]], { w: 5, col: mc, seed: seed + 2, boil: 0 });
    g.restore();
    stroke(g, pts, { w: 5, col: "#7A6650", closed: false, seed: seed + 3, boil: 0 });
    // sill
    poly(g, [[x0 - 16, y1], [x1 + 16, y1], [x1 + 24, y1 + 16], [x0 - 24, y1 + 16]], "#D2C3A4");
    stroke(g, [[x0 - 24, y1 + 16], [x1 + 24, y1 + 16]], { w: 3, col: "#8C7A5E", seed: seed + 4, boil: 0 });
  };
  arch(392, 688, 360, 1110, 30);
  arch(168, 322, 470, 1110, 40);
  arch(758, 912, 470, 1110, 50);
  // columns
  for (const cx of [358, 723]) column(g, cx, T + 8, F, 34);
  column(g, L + 6, T + 8, F, 26);
  column(g, R - 6, T + 8, F, 26);
  // floor: warm stone flags in perspective
  const fl: Pt[] = [[-200, F], [1280, F], [1280, 2000], [-200, 2000]];
  painted(g, fl, H_.stone, { line: null, seed: 8, mottle: 0.8, grad: 0 });
  grad(g, 0, F, 0, 1920, [[0, rgba("#7E6A50", 0.25)], [0.5, rgba("#7E6A50", 0)], [1, rgba("#4A3A2A", 0.35)]], [0, F, 1080, 1920 - F]);
  const [vx, vy] = H_.vp;
  g.save();
  pathOf(g, fl); g.clip();
  for (let i = -9; i <= 9; i++) {
    const xb = 540 + i * 170;
    const xt = vx + (xb - vx) * ((F - vy) / (1920 - vy));
    stroke(g, [[xt, F], [xb, 1920]], { w: 2, col: rgba(H_.stoneD, 0.7), seed: 100 + i, boil: 0, wobble: 0.3 });
  }
  let y = F + 14, d = 18;
  for (let j = 0; j < 12 && y < 1920; j++) {
    stroke(g, [[0, y], [1080, y]], { w: 2, col: rgba(H_.stoneD, 0.6), seed: 130 + j, boil: 0, wobble: 0.3 });
    d *= 1.38; y += d;
  }
  g.restore();
  // reflected window light pooled on the floor
  for (const [x0, x1] of [[392, 688], [168, 322], [758, 912]] as [number, number][]) {
    shaft(g, [[x0, F + 2], [x1, F + 2], [x1 + (x1 - vx) * 0.9, 1920], [x0 + (x0 - vx) * 0.9, 1920]], "#E8F0F4", 0.32, 30);
  }
  texturize(g, 0, 0, 1080, 1920, 0.5);
}
function column(g: G, cx: number, y0: number, y1: number, r: number) {
  const pts: Pt[] = [[cx - r, y0 + 40], [cx + r, y0 + 40], [cx + r, y1 - 40], [cx - r, y1 - 40]];
  painted(g, pts, "#E3D6BA", { line: "#9C8766", lw: 2.5, seed: cx, mottle: 0.4, grad: 0.5, light: [-1, 0] });
  // fluting
  for (let i = -2; i <= 2; i++) stroke(g, [[cx + i * r * 0.36, y0 + 48], [cx + i * r * 0.36, y1 - 48]], { w: 1.4, col: rgba("#9C8766", 0.5), seed: cx + i, boil: 0 });
  // capital and base
  for (const [yy, hh] of [[y0, 40], [y1 - 40, 40]] as [number, number][])
    painted(g, [[cx - r * 1.45, yy], [cx + r * 1.45, yy], [cx + r * 1.3, yy + hh], [cx - r * 1.3, yy + hh]], "#D9C9A6", { line: "#8C7A5E", lw: 2.5, seed: cx + yy, mottle: 0.3, grad: 0.4 });
}

/** The banner (WELCOME HOME) on cream cloth, swaying; settle 0..1 calms it. Drawn per frame. */
export function banner(g: G, t: number, o: { x0?: number; x1?: number; y?: number; sagD?: number; swing?: number; text?: string } = {}) {
  const x0 = o.x0 ?? 150, x1 = o.x1 ?? 930, y = o.y ?? 300, sd = o.sagD ?? 70;
  const sw = (o.swing ?? 1) * Math.sin(t * 1.6) * 6;
  const top = sag([x0, y], [x1, y], sd + sw, 20);
  const bot = sag([x0 + 8, y + 112], [x1 - 8, y + 112], sd + sw * 1.3, 20).map(([x, yy], i) => [x, yy + Math.sin(i * 1.9 + t * 2.1) * 3] as Pt);
  const cloth: Pt[] = [...top, ...bot.reverse()];
  shape(g, cloth, {
    fill: "#EFE4CC", line: "#5B4636", lw: 3, seed: 501, round: 0.5, boil: 0.4,
    shade: { col: "#CDBB98", off: [6, 9] },
    extra: (gg) => {
      // folds
      for (let i = 1; i < 6; i++) {
        const xx = lerp(x0, x1, i / 6) + Math.sin(t * 1.3 + i) * 3;
        stroke(gg, [[xx, y - 10], [xx + 6, y + 160]], { w: 2.2, col: rgba("#B9A47F", 0.55), seed: 510 + i, taper: [0.4, 0.4] });
      }
      const mid = sag([x0, y + 58], [x1, y + 58], sd + sw * 1.15, 24);
      letters(gg, o.text ?? "WELCOME HOME", mid, { font: HAND, size: 92, col: HALL.red, seed: 7, wobble: 0.09, spacing: 1.02 });
    },
  });
  // cords
  for (const [ax, ay] of [[x0, y], [x1, y]] as Pt[]) stroke(g, [[ax, ay], [ax + (ax < 540 ? -40 : 40), ay - 120]], { w: 3, col: "#4A392C", seed: ax, boil: 0.2 });
}
/** Bunting string with triangular flags. */
export function bunting(g: G, a: Pt, b: Pt, depth: number, t: number, seed: number, n = 14, size = 46) {
  const cols = ["#B0262B", "#C9A45C", "#3E7BD6", "#EFE4CC", "#6E8B5A"];
  const line = sag(a, b, depth + Math.sin(t * 1.4 + seed) * 4, n * 2);
  stroke(g, line, { w: 2.4, col: "#4A392C", seed, boil: 0.2 });
  for (let i = 1; i < n; i++) {
    const p = line[i * 2], q = line[i * 2 + 1] ?? p;
    const sw = Math.sin(t * 2.2 + i * 1.3 + seed) * 0.12;
    const ang = Math.atan2(q[1] - p[1], q[0] - p[0]);
    const tip: Pt = [p[0] + Math.cos(ang + PI / 2 + sw) * size * 1.25 + size * 0.45 * Math.cos(ang), p[1] + Math.sin(ang + PI / 2 + sw) * size * 1.25];
    const p2: Pt = [p[0] + Math.cos(ang) * size, p[1] + Math.sin(ang) * size];
    const c = cols[Math.floor(hash(seed * 13 + i) * cols.length)];
    shape(g, [p, p2, tip], { fill: c, line: "#3A2C22", lw: 2, seed: seed * 50 + i, round: 0.2, boil: 0.4, shade: { col: shadeCol(c, 0.75), off: [4, 4] } });
  }
}
/** A paper lantern hanging on a cord; glows warm. */
export function lantern(g: G, x: number, y: number, r: number, t: number, seed: number, lit = 1) {
  const sw = Math.sin(t * 1.1 + seed) * r * 0.08;
  stroke(g, [[x, y - 900], [x + sw, y - r * 1.1]], { w: 2, col: "#3A2C22", seed, boil: 0 });
  glow(g, x + sw, y, r * 4.5, "#FFC873", 0.35 * lit);
  const pts: Pt[] = [];
  for (let i = 0; i < 18; i++) { const a = (i / 18) * 2 * PI; pts.push([x + sw + Math.cos(a) * r, y + Math.sin(a) * r * 1.15]); }
  shape(g, pts, {
    fill: mixCol("#F2C46B", "#FFF1CF", 0.4 * lit), line: "#5B3A22", lw: 2.4, seed: seed + 3, round: 1, boil: 0.4,
    shade: { col: "#D39A45", off: [r * 0.25, r * 0.1] },
    extra: (gg) => {
      for (let i = -2; i <= 2; i++) stroke(gg, [[x + sw + i * r * 0.38, y - r * 1.1], [x + sw + i * r * 0.5, y], [x + sw + i * r * 0.38, y + r * 1.1]], { w: 1.4, col: rgba("#8C5A2A", 0.6), seed: seed + 10 + i, boil: 0 });
    },
  });
  poly(g, [[x + sw - r * 0.35, y - r * 1.2], [x + sw + r * 0.35, y - r * 1.2], [x + sw + r * 0.3, y - r * 1.05], [x + sw - r * 0.3, y - r * 1.05]], "#3A2C22");
  poly(g, [[x + sw - r * 0.3, y + r * 1.08], [x + sw + r * 0.3, y + r * 1.08], [x + sw + r * 0.35, y + r * 1.22], [x + sw - r * 0.35, y + r * 1.22]], "#3A2C22");
}
/** Party table with a cloth, cake and a record player. Arm 0 = playing, 1 = lifted. spin = record angle. */
export function partyTable(g: G, x: number, y: number, s: number, arm: number, spin: number, o: { cake?: boolean } = {}) {
  const P = (u: number, v: number): Pt => [x + u * s, y + v * s];
  // cloth
  painted(g, [P(-1.1, 0), P(1.1, 0), P(1.18, 0.95), P(0.6, 1.02), P(0, 0.98), P(-0.6, 1.02), P(-1.18, 0.95)], "#EFE6D2", { line: "#6B5640", lw: 2.6, seed: 601, round: 0.4, grad: 0.35, mottle: 0.3 });
  for (let i = -3; i <= 3; i++) stroke(g, [P(i * 0.3, 0.1), P(i * 0.33, 0.95)], { w: 1.6, col: rgba("#B9A47F", 0.6), seed: 610 + i, boil: 0 });
  poly(g, [P(-1.1, 0), P(1.1, 0), P(1.0, -0.12), P(-1.0, -0.12)], "#F5EEDD");
  stroke(g, [P(-1.1, 0), P(-1.0, -0.12), P(1.0, -0.12), P(1.1, 0)], { w: 2.4, col: "#6B5640", seed: 620, boil: 0 });
  // record player: a wooden box, the platter, a record, the tone arm
  painted(g, [P(-0.95, -0.1), P(-0.05, -0.1), P(-0.02, -0.34), P(-0.9, -0.34)], "#7A4E30", { line: "#2F1E14", lw: 2.6, seed: 630, grad: 0.4, mottle: 0.3 });
  const rc = P(-0.5, -0.33);
  g.save();
  g.translate(rc[0], rc[1]);
  g.scale(1, 0.28);
  g.fillStyle = "#1A1614"; g.beginPath(); g.arc(0, 0, s * 0.36, 0, 2 * PI); g.fill();
  g.strokeStyle = "rgba(120,110,100,0.5)"; g.lineWidth = 2;
  for (let i = 1; i < 5; i++) { g.beginPath(); g.arc(0, 0, s * (0.12 + i * 0.05), spin + i, spin + i + 2.2); g.stroke(); }
  g.fillStyle = HALL.red; g.beginPath(); g.arc(0, 0, s * 0.1, 0, 2 * PI); g.fill();
  g.fillStyle = "#EFE4CC"; g.beginPath(); g.arc(Math.cos(spin) * s * 0.05, Math.sin(spin) * s * 0.05, s * 0.018, 0, 2 * PI); g.fill();
  g.restore();
  // tone arm: pivot at the back right; lifts and swings out
  const piv = P(-0.12, -0.42);
  const ang = lerp(-2.45, -2.05, arm);
  const lift = arm * s * 0.12;
  const tip: Pt = [piv[0] + Math.cos(ang) * s * 0.42, piv[1] - Math.sin(ang) * s * 0.06 - lift];
  stroke(g, [piv, [lerp(piv[0], tip[0], 0.6), lerp(piv[1], tip[1], 0.6) - s * 0.03 - lift * 0.5], tip], { w: s * 0.018, col: "#C9C2B4", seed: 640, boil: 0.2 });
  g.fillStyle = "#2F2A26"; g.beginPath(); g.arc(piv[0], piv[1], s * 0.03, 0, 2 * PI); g.fill();
  poly(g, [[tip[0] - s * 0.02, tip[1] - s * 0.01], [tip[0] + s * 0.03, tip[1] - s * 0.01], [tip[0] + s * 0.03, tip[1] + s * 0.03], [tip[0] - s * 0.02, tip[1] + s * 0.03]], "#2F2A26");
  // the cake: two tiers, cream icing, red berries and one blue leaf
  if (o.cake !== false) {
    painted(g, [P(0.2, -0.1), P(0.85, -0.1), P(0.85, -0.38), P(0.2, -0.38)], "#F2E8D2", { line: "#6B5640", lw: 2.4, seed: 650, grad: 0.35, mottle: 0.2, round: 0.3 });
    painted(g, [P(0.32, -0.38), P(0.73, -0.38), P(0.73, -0.6), P(0.32, -0.6)], "#F6EEDC", { line: "#6B5640", lw: 2.4, seed: 651, grad: 0.35, mottle: 0.2, round: 0.3 });
    for (let i = 0; i < 6; i++) {
      const b = P(0.25 + i * 0.11, -0.39 + (i % 2) * 0.02);
      g.fillStyle = HALL.red; g.beginPath(); g.arc(b[0], b[1], s * 0.025, 0, 2 * PI); g.fill();
    }
    stroke(g, [P(0.2, -0.24), P(0.4, -0.2), P(0.6, -0.25), P(0.85, -0.21)], { w: s * 0.02, col: "#FFFFFF", seed: 652, boil: 0.2 });
  }
}
/** The daybed Ari wakes on: carved wooden frame, cushions, a folded blanket. */
export function daybed(g: G, x: number, y: number, s: number, o: { blanket?: boolean } = {}) {
  const P = (u: number, v: number): Pt => [x + u * s, y + v * s];
  // frame back and scrolled arm
  painted(g, [P(-1.25, -0.62), P(1.1, -0.66), P(1.18, -0.5), P(1.18, 0.08), P(-1.25, 0.08)], "#8B5E3C", { line: "#2F1E14", lw: 3, seed: 701, grad: 0.4, mottle: 0.4, round: 0.3 });
  painted(g, [P(0.98, -0.92), P(1.26, -0.98), P(1.36, -0.8), P(1.26, 0.1), P(0.98, 0.1)], "#7A5030", { line: "#2F1E14", lw: 3, seed: 702, grad: 0.4, round: 0.6 });
  // mattress
  painted(g, [P(-1.2, -0.3), P(1.02, -0.3), P(1.04, 0.05), P(-1.22, 0.05)], "#E8DCC4", { line: "#5B4636", lw: 2.6, seed: 703, grad: 0.35, mottle: 0.3, round: 0.5 });
  // cushions
  painted(g, [P(0.55, -0.62), P(0.98, -0.66), P(1.0, -0.3), P(0.52, -0.28)], "#B0262B", { line: "#3A1414", lw: 2.6, seed: 704, grad: 0.45, round: 0.9 });
  painted(g, [P(0.18, -0.55), P(0.58, -0.58), P(0.6, -0.28), P(0.14, -0.27)], "#C9A45C", { line: "#4A3418", lw: 2.6, seed: 705, grad: 0.45, round: 0.9 });
  if (o.blanket !== false) painted(g, [P(-1.18, -0.36), P(-0.45, -0.38), P(-0.4, 0.06), P(-1.2, 0.06)], "#5C6E7E", { line: "#1F2830", lw: 2.6, seed: 706, grad: 0.4, round: 0.4 });
  // legs
  for (const u of [-1.15, 1.05]) painted(g, [P(u - 0.05, 0.08), P(u + 0.07, 0.08), P(u + 0.05, 0.3), P(u - 0.03, 0.3)], "#6B4428", { line: "#2F1E14", lw: 2.4, seed: 707 + u });
  // its shadow on the floor
  g.save();
  filt(g, "blur(14px)");
  g.fillStyle = "rgba(40,28,18,0.35)";
  g.beginPath(); g.ellipse(x - 0.05 * s, y + 0.32 * s, 1.35 * s, 0.09 * s, 0, 0, 2 * PI); g.fill();
  filt(g, "none");
  g.restore();
}
/** Dust motes drifting in the window light (per frame). */
export function motes(g: G, t: number, region: [number, number, number, number], n: number, seed: number, col = "#FFF6E0", a = 0.6) {
  const [x, y, w, h] = region;
  for (let i = 0; i < n; i++) {
    const px = x + ((hash(seed + i) * w + t * (6 + 10 * hash(i * 7.1)) + Math.sin(t * 0.7 + i) * 12) % w);
    const py = y + ((hash(seed * 3 + i) * h - t * (4 + 6 * hash(i * 3.3)) + h * 10) % h);
    const r = 1.2 + 2.2 * hash(i * 1.7);
    g.fillStyle = rgba(col, a * (0.4 + 0.6 * hash(i * 9.1)) * (0.6 + 0.4 * Math.sin(t * 2 + i)));
    g.beginPath(); g.arc(px, py, r, 0, 2 * PI); g.fill();
  }
}
export { mottle, hatch, smooth, clamp };
