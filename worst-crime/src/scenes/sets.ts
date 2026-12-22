/** Locations and comic-page devices shared between shots. */
import { type G, type P, W, H, D, INK, at, brush, form, flat, curve, trace, dots, tone, hatch, burst, rect, ellipse, linear, radial, fillAll, lettering, mix, rgba, clipTo, star } from "../draw/ink";
import { hash, noise1, clamp } from "../utilities/math";
import type { Ctx } from "./base";
import { plate } from "./base";

export const C = { night: "#180b3a", indigo: "#2b1470", violet: "#5b2bd0", magenta: "#ff2f7e", pink: "#ff7fb0", cyan: "#22e6ff", teal: "#0fb5c9", saffron: "#ffb81c", red: "#d8102e", wine: "#6d0f28", cream: "#fff2d8", gold: "#e8a92c", paper: "#f3ead6" };

/** Natural blinking: 1 = open. */
export const blink = (t: number, seed = 1) => {
  const p = 2.3 + hash(seed) * 1.6, u = ((t + hash(seed * 3) * p) % p);
  return u < 0.09 ? 0.1 : u < 0.17 ? 0.55 : 1;
};
/** Comic panel: a clipped window onto a picture with a paper gutter and an ink frame. */
export function panel(g: G, poly: P[], paint: () => void, o: { gut?: number; ink?: number; col?: string } = {}) {
  const gut = o.gut ?? 16;
  g.save(); trace(g, poly); g.clip(); paint(); g.restore();
  g.save(); g.lineJoin = "miter"; trace(g, poly); g.strokeStyle = o.col ?? C.paper; g.lineWidth = gut / D.k; g.stroke(); g.restore();
  brush(g, poly, o.ink ?? 6, { closed: true, round: 0, seed: 301, wob: 0.15, heavy: 0.3 });
}
/** Slam: offset that decays to 0 with a small overshoot. */
export const slam = (u: number) => (u >= 1 ? 0 : Math.pow(1 - u, 3) - 0.09 * Math.sin(Math.PI * clamp((u - 0.45) / 0.55)));

/* ------------------------------------------------ city ------------------------------------------------ */
export type CityPal = { sky: [string, string, string]; body: string[]; win: string[]; glow: string; ink?: string };
export const NIGHT: CityPal = { sky: ["#140736", "#4a1a9a", "#ff3f86"], body: ["#2a1168", "#3a1a86", "#231058", "#471f96"], win: ["#ffd45a", "#22e6ff", "#ff5f9e", "#ffb81c"], glow: "#ff2f7e" };
export function tower(g: G, x: number, y: number, w: number, h: number, pal: CityPal, seed: number, side = 0, det = 1) {
  const r = (n: number) => hash(seed * 13.7 + n * 3.1), body = pal.body[Math.floor(r(1) * pal.body.length)];
  if (side) form(g, [[side > 0 ? x + w : x, y], [side > 0 ? x + w + side : x + side, y + Math.abs(side) * 0.55], [side > 0 ? x + w + side : x + side, y + h], [side > 0 ? x + w : x, y + h]], mix(body, INK, 0.55), { ink: 5 * det, round: 0, seed, boil: 0 });
  form(g, rect(x, y, w, h), body, { ink: 6 * det, round: 0, seed: seed + 1, boil: 0, in: (q) => {
    q.fillStyle = linear(q, 0, y, 0, y + h, [[0, rgba(INK, 0.35)], [0.35, rgba(INK, 0)], [1, rgba(pal.glow, 0.45)]]); q.fillRect(x, y, w, h);
    const cw = 26 + r(2) * 22, ch = 34 + r(3) * 26, n = Math.floor(w / cw), m = Math.floor(h / ch), kind = Math.floor(r(4) * 3), wc = pal.win[Math.floor(r(5) * pal.win.length)];
    for (let i = 0; i < n; i++) for (let j = 1; j < m; j++) {
      const on = hash(seed + i * 7.7 + j * 13.3) > 0.52, wx = x + (i + 0.5) * (w / n), wy = y + (j + 0.3) * ch;
      q.fillStyle = on ? (hash(seed + i * 3 + j) > 0.75 ? pal.win[Math.floor(hash(i + j * 5 + seed) * pal.win.length)] : wc) : mix(body, INK, 0.45);
      if (kind === 0) q.fillRect(wx - cw * 0.28, wy - ch * 0.3, cw * 0.56, ch * 0.6);
      else if (kind === 1) q.fillRect(wx - cw * 0.4, wy - ch * 0.12, cw * 0.8, ch * 0.24);
      else { q.fillRect(wx - cw * 0.16, wy - ch * 0.38, cw * 0.32, ch * 0.76); }
    }
    dots(q, [x, y, x + w, y + h], [x + w, 0], [x + w * 0.2, 0], 0.75, 0, rgba(INK, 0.6), 12);
  } });
  if (r(6) > 0.45) { const a = x + w * (0.3 + 0.4 * r(7)); brush(g, [[a, y], [a, y - 60 - 90 * r(8)]], 6 * det, { seed, taper: [0, 0.5], boil: 0 }); flat(g, ellipse(a, y - 64 - 90 * r(8), 6, 6), C.red, 1); }
  if (r(9) > 0.6) form(g, rect(x + w * 0.15, y - 34, w * 0.34, 34), mix(body, INK, 0.3), { ink: 4 * det, round: 0, seed: seed + 5, boil: 0 });
}
/** Three depths of night city, painted once, sliding at their own speeds. bottom = street level y at rest. */
export function city(c: Ctx, o: { top?: number; pal?: CityPal; key?: string; near?: boolean } = {}) {
  const top = o.top ?? -200, pal = o.pal ?? NIGHT, k = o.key ?? "n", h = H + 200 - top;
  c.layer(0.12, () => plate(c, `sky${k}${top}`, -200, -260, W + 400, H + 520, (g) => {
    g.fillStyle = linear(g, 0, -260, 0, H + 260, [[0, pal.sky[0]], [0.55, pal.sky[1]], [1, pal.sky[2]]]); g.fillRect(-200, -260, W + 400, H + 520);
    flat(g, ellipse(760, 430, 210, 210, 28), mix(pal.sky[2], "#ffffff", 0.35), 1); dots(g, [540, 200, 980, 660], [700, 260], [860, 640], 0, 0.8, pal.sky[1], 18);
    dots(g, [-200, -260, W + 200, H + 260], [0, H * 0.35], [0, H + 200], 0, 0.6, rgba("#ffb81c", 0.5), 20, 12);
  }));
  c.layer(0.35, () => plate(c, `far${k}${top}`, -300, top * 0.35 - 100, W + 600, H + 400 - top * 0.35, (g) => { for (let i = 0; i < 15; i++) { const w = 90 + hash(i * 3.3) * 80, y = 500 + hash(i * 5.7) * 700 + top * 0.3 * hash(i * 9); tower(g, -300 + i * 115, y, w, H + 400 - y, { ...pal, body: pal.body.map((b) => mix(b, pal.sky[1], 0.6)), win: pal.win.map((b) => mix(b, pal.sky[1], 0.35)) }, 50 + i, 0, 0.6); } }, { ghost: 5 }));
  c.layer(0.65, () => plate(c, `mid${k}${top}`, -300, top * 0.65 - 100, W + 600, H + 400 - top * 0.65, (g) => { for (let i = 0; i < 8; i++) { if (i === 3 || i === 4) continue; const w = 170 + hash(i * 4.1) * 80, y = top * 0.62 + hash(i * 2.9) * 700; tower(g, -260 + i * 200, y, w, H + 400 - y, pal, 80 + i, i < 4 ? 44 : -44, 0.9); } }));
  if (o.near !== false) c.layer(1, () => plate(c, `near${k}${top}`, -300, top - 100, W + 600, h + 200, (g) => {
    tower(g, -290, top - 60, 430, h + 200, { ...pal, body: ["#1d0c4c"] }, 121, 74, 1.3); tower(g, 960, top + 260, 420, h + 200, { ...pal, body: ["#240f5c"] }, 127, -74, 1.3);
  }));
}
/** Searchlight beam: a hard-edged wedge of light printed in dots. */
export function beam(g: G, x: number, y: number, ang: number, len: number, w0: number, w1: number, col: string, a = 0.5) {
  const r = (ang * Math.PI) / 180, dx = Math.cos(r), dy = Math.sin(r), nx = -dy, ny = dx;
  g.save(); g.globalCompositeOperation = "screen";
  g.fillStyle = linear(g, x, y, x + dx * len, y + dy * len, [[0, rgba(col, a)], [1, rgba(col, 0)]]);
  trace(g, [[x + nx * w0, y + ny * w0], [x + dx * len + nx * w1, y + dy * len + ny * w1], [x + dx * len - nx * w1, y + dy * len - ny * w1], [x - nx * w0, y - ny * w0]]); g.fill();
  g.restore();
}
/** Police lights: slow alternating washes (about 1.5 changes a second, soft edges). */
export function police(c: Ctx, k = 0.5) {
  const g = c.g, s = 0.5 + 0.5 * Math.sin(c.rt * 4.7);
  for (const [x, col, a] of [[-100, "#ff1840", s], [W + 100, "#1f6bff", 1 - s]] as [number, string, number][])
    tone(g, (q) => { q.fillStyle = radial(q, x, H * 0.62, 60, 900, [[0, rgba(col, 0.95 * a * k)], [1, rgba(col, 0)]]); q.fillRect(-50, 0, W + 100, H); }, { col, op: "screen", cell: 16, ang: x < 0 ? 18 : -18 });
}
export function rain(c: Ctx, n = 60, col = "#9fdcff") {
  const g = c.g, f = Math.floor(c.T * 24);
  g.save(); g.strokeStyle = rgba(col, 0.45); g.lineWidth = 3; g.beginPath();
  for (let i = 0; i < n; i++) { const s = 1 + hash(i * 2.2), x = hash(i * 3.1) * (W + 300) - 100, y = ((hash(i * 5.3) * 2300 + f * 95 * s) % 2300) - 200; g.moveTo(x, y); g.lineTo(x - 10 * s, y + 62 * s); }
  g.stroke(); g.restore();
}
/** Brick wall plate. */
export function bricks(g: G, x: number, y: number, w: number, h: number, a: string, b: string, line: string, bw = 128, bh = 52) {
  g.fillStyle = line; g.fillRect(x, y, w, h);
  for (let j = 0; j * bh < h; j++) for (let i = -1; i * bw < w; i++) {
    const X = x + i * bw + (j & 1 ? bw / 2 : 0), Y = y + j * bh, s = hash(i * 3.7 + j * 9.1);
    flat(g, [[X + 4 + s * 3, Y + 4], [X + bw - 4, Y + 4 + s * 3], [X + bw - 5 - s * 2, Y + bh - 4], [X + 4, Y + bh - 5]], mix(a, b, s));
    if (s > 0.72) hatch(g, X + bw * 0.6, Y + bh * 0.5, 40, -30, 3, 9, 2.5, line, i + j * 7);
  }
}
/* ------------------------------------------------ court ------------------------------------------------ */
/** The prettiest court: gilt arches, swags of flowers, a painted ceiling. Printed on flats, as we find out later. */
export function courtWall(g: G, x: number, y: number, w: number, h: number, o: { dotsOn?: boolean; wall?: string } = {}) {
  const wall = o.wall ?? "#b3123a", on = o.dotsOn ?? true, gold = C.gold;
  g.fillStyle = wall; g.fillRect(x, y, w, h);
  if (on) { g.fillStyle = linear(g, 0, y, 0, y + h, [[0, rgba("#3a0630", 0.85)], [0.5, rgba("#6d0f28", 0.1)], [1, rgba("#3a0630", 0.7)]]); g.fillRect(x, y, w, h); }
  for (let i = 0; i < w / 70; i++) for (let j = 0; j < h / 96; j++) { const X = x + 35 + i * 70, Y = y + 48 + j * 96 + (i & 1 ? 48 : 0); flat(g, [[X, Y - 22], [X + 12, Y], [X, Y + 22], [X - 12, Y]], rgba(gold, 0.28), 0.4); }
  const n = Math.max(2, Math.round(w / 420)), aw = w / n;
  for (let i = 0; i < n; i++) {
    const cx = x + (i + 0.5) * aw, r = aw * 0.36, ay = y + h * 0.3;
    const arch = (k: number): P[] => { const p: P[] = [[cx - r * k, y + h * 0.86]]; for (let a = 0; a <= 12; a++) p.push([cx - Math.cos((a / 12) * Math.PI) * r * k, ay - Math.sin((a / 12) * Math.PI) * r * k]); p.push([cx + r * k, y + h * 0.86]); return p; };
    form(g, arch(1.16), gold, { ink: 7, round: 0, seed: 310 + i, boil: 0, in: (q) => { if (on) dots(q, [x, y, x + w, y + h], [cx + r, 0], [cx - r, 0], 0.7, 0, "#8a4a10", 12); } });
    form(g, arch(0.98), on ? "#2a0a4a" : "#8fb6d8", { ink: 6, round: 0, seed: 320 + i, boil: 0, in: (q) => { q.fillStyle = linear(q, 0, y, 0, y + h, on ? [[0, "#1a0636"], [1, "#ff3f7e"]] : [[0, "#a8cfe8"], [1, "#e8f0e8"]]); q.fillRect(x, y, w, h); if (on) dots(q, [x, y, x + w, y + h], [0, y + h * 0.3], [0, y + h * 0.86], 0, 0.7, rgba("#ffb81c", 0.7), 18); for (const m of [-0.33, 0.33]) brush(q, [[cx + m * r * 2, y], [cx + m * r * 2, y + h]], 9, { boil: 0, seed: 330, taper: [0, 0], col: gold }); for (let b = 1; b < 7; b++) brush(q, [[cx - r, ay + b * h * 0.09], [cx + r, ay + b * h * 0.09]], 6, { boil: 0, seed: 331, taper: [0, 0], col: gold }); } });
    // pilaster between arches
    const px = x + i * aw;
    for (const X of i ? [px] : [px + 8]) { form(g, rect(X - 34, y + h * 0.1, 68, h * 0.8), mix(gold, "#fff2c0", 0.4), { ink: 6, round: 0, seed: 340 + i, boil: 0, in: (q) => { for (let f = -1; f <= 1; f++) brush(q, [[X + f * 18, y + h * 0.14], [X + f * 18, y + h * 0.88]], 5, { boil: 0, seed: 341, col: "#a86a18", taper: [0.05, 0.05] }); if (on) dots(q, [X - 40, y, X + 40, y + h], [X + 34, 0], [X - 20, 0], 0.7, 0, "#8a4a10", 11); } }); form(g, [[X - 60, y + h * 0.06], [X + 60, y + h * 0.06], [X + 40, y + h * 0.115], [X - 40, y + h * 0.115]], gold, { ink: 6, round: 0.2, seed: 342, boil: 0 }); }
    garland(g, cx - aw * 0.5, y + h * 0.085, aw, 90, 60 + i, on);
  }
  form(g, rect(x, y + h * 0.86, w, h * 0.05), gold, { ink: 6, round: 0, seed: 350, boil: 0 });
  form(g, rect(x, y + h * 0.91, w, h * 0.1), on ? "#5a0c28" : "#7a4a2a", { ink: 6, round: 0, seed: 351, boil: 0 });
}
export function garland(g: G, x: number, y: number, w: number, sag: number, seed: number, on = true) {
  brush(g, [[x, y], [x + w * 0.5, y + sag], [x + w, y]], 16, { col: "#1f7a4a", seed, boil: 0, taper: [0, 0] });
  for (let i = 0; i <= 16; i++) {
    const u = i / 16, X = x + w * u, Y = y + sag * 4 * u * (1 - u) + (hash(seed + i) - 0.5) * 18, r = 15 + 15 * hash(seed + i * 3), col = ["#ff7fb0", "#fff2d8", "#ffb81c", "#ff2f7e", "#ffffff"][Math.floor(hash(seed + i * 7) * 5)];
    if (i % 2) flat(g, [[X - 22, Y + 14], [X, Y - 6], [X + 24, Y + 16], [X, Y + 26]], "#2fa060", 0.6);
    form(g, star(X, Y, r * 0.72, r * 1.05, 6, seed + i), col, { ink: 4, round: 1, seed: seed + i, boil: 0 });
    flat(g, ellipse(X, Y, r * 0.28, r * 0.28), on ? "#8a1040" : "#c08020", 1);
  }
}
export function chandelier(g: G, x: number, y: number, s: number, t: number) {
  at(g, x, y, s, Math.sin(t * 1.1) * 1.6, () => {
    brush(g, [[0, -900], [0, -120]], 7, { col: "#a86a18", taper: [0, 0], seed: 360 });
    for (const r of [1, 0.6]) { const Y = r === 1 ? 0 : -80; brush(g, [[-210 * r, Y - 20], [-120 * r, Y + 44], [0, Y + 60], [120 * r, Y + 44], [210 * r, Y - 20]], 16, { col: C.gold, seed: 361, taper: [0, 0] }); for (let i = -3; i <= 3; i++) { const X = i * 68 * r, yy = Y + 52 - Math.abs(i) * 24; form(g, rect(X - 8, yy - 56, 16, 48), "#fff8e0", { ink: 4, round: 0, seed: 362 + i }); const f = 1 + 0.2 * noise1(t * 9 + i * 7, 3); flat(g, [[X - 11, yy - 62], [X, yy - 62 - 42 * f], [X + 11, yy - 62], [X, yy - 54]], "#ffd45a", 1); for (let d = 1; d < 4; d++) flat(g, [[X, yy + d * 26 - 16], [X + 7, yy + d * 26], [X, yy + d * 26 + 12], [X - 7, yy + d * 26]], "#dff8ff"); } }
  });
}
export function gavel(g: G, x: number, y: number, s: number, rot: number) {
  at(g, x, y, s, rot, () => {
    form(g, [[-14, -10], [14, -10], [20, 330], [28, 380], [-28, 380], [-20, 330]], "#8a4a22", { ink: 7, round: 0.3, seed: 370, in: (q) => dots(q, [-40, -10, 40, 390], [20, 0], [-14, 0], 0.8, 0, "#3a1428", 11) });
    form(g, [[-150, -76], [150, -76], [160, -60], [160, 40], [150, 56], [-150, 56], [-160, 40], [-160, -60]], "#a85a28", { ink: 9, round: 0.35, seed: 371, in: (q) => { dots(q, [-170, -90, 170, 70], [0, 60], [0, -50], 0.95, 0, "#3a1428", 13); brush(q, [[-140, -56], [0, -62], [140, -56]], 9, { col: "#ffc070", seed: 372 }); for (const X of [-112, 112]) { flat(q, rect(X - 16, -90, 32, 170), C.gold); } } });
  });
}
/** Whole-frame impact drawing: two flat colours, jagged rays. */
export function impact(g: G, x: number, y: number, bg: string, ray: string, seed = 1, n = 34) { fillAll(g, bg); burst(g, x, y, 260, 2400, n, ray, seed, 0.9, 0.7); }
/* ------------------------------------------------ theatre ------------------------------------------------ */
export function stageBack(g: G, y0: number, y1: number) {
  bricks(g, -200, y0, W + 400, y1 - y0, "#8d7468", "#a48a7a", "#6e5a52", 108, 46);
  for (let i = 0; i < 9; i++) { const x = 30 + i * 128; brush(g, [[x, y0], [x + 6, (y0 + y1) / 2], [x, y1 - 160 - 60 * hash(i)]], 6, { col: "#c9b48c", seed: 380 + i, taper: [0, 0], boil: 0 }); if (i % 3 === 1) form(g, [[x - 26, y1 - 330], [x + 30, y1 - 330], [x + 40, y1 - 230], [x, y1 - 206], [x - 38, y1 - 232]], "#b59a68", { ink: 5, seed: 390 + i, boil: 0 }); }
  form(g, rect(820, y1 - 470, 190, 470), "#5f7a6c", { ink: 6, round: 0, seed: 400, boil: 0, in: (q) => { flat(q, rect(840, y1 - 260, 150, 14), "#c8ccc4"); } });
  form(g, rect(846, y1 - 540, 140, 50), "#2f8a4c", { ink: 5, round: 0, seed: 401, boil: 0 });
  lettering(g, "EXIT", 916, y1 - 513, 40, { font: "Anton", edgeW: 0, drop: [0, 0], plate: null });
}
/** Stage lantern hanging from a bar; on = 0..1. */
export function lantern(g: G, x: number, y: number, s: number, on: number) {
  at(g, x, y, s, 0, () => {
    brush(g, [[0, -120], [0, -60]], 8, { taper: [0, 0], seed: 410 });
    form(g, [[-62, -60], [62, -60], [84, 60], [-84, 60]], "#3a3a44", { ink: 7, round: 0.2, seed: 411 });
    form(g, ellipse(0, 62, 86, 30), on > 0 ? mix("#8a8478", "#fffbe8", on) : "#55525c", { ink: 7, seed: 412 });
    if (on > 0) { g.save(); g.globalCompositeOperation = "screen"; g.fillStyle = radial(g, 0, 70, 10, 330, [[0, rgba("#fff6d8", 0.9 * on)], [1, rgba("#fff6d8", 0)]]); g.fillRect(-340, -270, 680, 680); g.restore(); }
  });
}
void noise1; void curve; void clipTo;
