/** Act 1: the arrest, the gossip, the verses (S01-S10). */
import type { Draw } from "./base";
import { light, plate } from "./base";
import { type G, type P, W, H, D, INK, at, brush, form, flat, trace, dots, tone, hatch, burst, rect, ellipse, linear, radial, fillAll, lettering, mix, rgba, clipTo, krackle, star, splat, wash, curve } from "../draw/ink";
import { bust, head, mouth, withLight, L, type Look, type Face } from "../draw/people";
import { figure, hand, walk, kid, baby, union, reach, tube } from "../draw/figure";
import { ADAM, GIRL, BROS, JURY, JUDGE, CROWD, COP } from "../draw/cast";
import { C, blink, panel, slam, city, beam, police, rain, bricks, impact, tower, NIGHT } from "./sets";
import { clamp, ease, hash, lerp, noise1, tw, inv } from "../utilities/math";

/** Handcuff bracelet around a wrist; open = 1 wide, 0 shut. */
export function cuff(g: G, x: number, y: number, s: number, rot: number, open: number) {
  at(g, x, y, s, rot, () => {
    const arc = (a0: number, a1: number): P[] => Array.from({ length: 12 }, (_, i) => { const a = a0 + ((a1 - a0) * i) / 11; return [Math.cos(a) * 74, Math.sin(a) * 27] as P; });
    const steel = (p: P[], sd: number) => { brush(g, p, 34, { seed: sd, taper: [0, 0], wob: 0, boil: 0.3 }); brush(g, p, 21, { col: "#b8c4e0", seed: sd, taper: [0, 0], wob: 0, boil: 0.3 }); brush(g, p.map(([a, b]) => [a, b - 5 / 1] as P), 6, { col: "#ffffff", seed: sd, taper: [0.2, 0.2], wob: 0, boil: 0.3 }); };
    g.save(); g.translate(-open * 50, 0); g.rotate(-open * 0.7); steel(arc(Math.PI * 0.5, Math.PI * 1.02), 420); g.restore();
    g.save(); g.translate(open * 50, 0); g.rotate(open * 0.7); steel(arc(Math.PI * 0.5, -0.02), 421); g.restore();
    form(g, rect(-17, 8, 34, 40), "#8f9cc0", { ink: 6, round: 0.2, seed: 422 }); flat(g, ellipse(0, 26, 5, 7), INK, 1);
  });
}
export function duffel(g: G, x: number, y: number, s: number, rot: number) {
  at(g, x, y, s, rot, () => {
    brush(g, [[-70, -50], [-30, -130], [30, -130], [70, -50]], 11, { seed: 430, taper: [0, 0] });
    form(g, [[-150, -50], [150, -50], [172, 0], [150, 62], [-150, 62], [-172, 0]], "#e8305e", { ink: 7, round: 0.7, seed: 431, in: (q) => { dots(q, [-180, -60, 180, 70], [0, 60], [0, -40], 0.8, 0, "#6a0f48", 12); flat(q, rect(-92, -60, 22, 140), "#ffffff"); flat(q, rect(70, -60, 22, 140), "#ffffff"); } });
  });
}

/* S01  The worst crime in all of mankind. */
export const S01: Draw = (c) => {
  const { g, rt } = c, u = tw(rt, 0.15, 2.75, ease.inOut);
  c.cam.y = lerp(-2350, 0, u); c.cam.z = lerp(1.0, 1.1, tw(rt, 2.0, 2.92)); c.cam.r = lerp(-5, 0, u);
  const v = Math.sin(Math.PI * u);
  c.post.slip = 26 * Math.pow(clamp(1 - rt / 0.55), 2) + v * 2; c.post.ca = 3 + v * 8;
  city(c, { top: -2400, key: "tall" });
  c.layer(0.65, () => { beam(g, 300, 1700, -112 + Math.sin(c.rt * 1.3) * 16, 2600, 24, 330, "#fff0b0", 0.5); beam(g, 820, 1800, -74 + Math.sin(c.rt * 1.1 + 2) * 14, 2600, 24, 300, C.cyan, 0.4); });
  c.layer(1, () => {
    // the hoarding that carries the title, bolted to the left tower and lit from below
    const on = c.lt < c.cue("crime") ? (Math.floor(c.lt * 12) % 3 ? 0.55 : 0.9) : 1;
    at(g, 540, -940, 0.93, -3, () => {
      for (const x of [-330, 330]) brush(g, [[x, 250], [x * 0.9, 620]], 16, { seed: 440, taper: [0, 0], boil: 0 });
      form(g, rect(-470, -300, 940, 560), mix("#3a0a2a", "#ffcf2a", on), { ink: 12, round: 0, seed: 441, boil: 0, in: (q) => { dots(q, [-470, -300, 470, 260], [-300, 260], [300, -300], 0.75 * on, 0, "#ff5a1c", 20); } });
      lettering(g, "THE WORST CRIME", 0, -96, 178, { col: on > 0.7 ? "#fff8e8" : "#c9a8a8", rot: 0, sx: 0.86, edgeW: 22, drop: [10, 14] });
      lettering(g, "IN ALL OF MANKIND", 0, 112, 134, { col: on > 0.7 ? "#ff2f7e" : "#8a2a5a", sx: 0.92, edge: "#fff8e8", edgeW: 12, drop: [8, 10], plate: null });
      for (let i = -3; i <= 3; i++) { brush(g, [[i * 140, 262], [i * 140, 300]], 8, { seed: 442, taper: [0, 0] }); flat(g, [[i * 140 - 24, 300], [i * 140 + 24, 300], [i * 140 + 14, 276], [i * 140 - 14, 276]], INK); }
    });
  });
  // street far below, coming up
  c.layer(1.25, () => {
    const y = 1560;
    flat(g, [[430, y], [650, y], [1500, 2500], [-420, 2500]], "#1c0c48"); 
    for (let i = 0; i < 9; i++) { const k = ((i / 9 + rt * 0.5) % 1), q = k * k, X = lerp(540, 540, q); flat(g, [[X - 4 - 16 * q, y + 900 * q], [X + 4 + 16 * q, y + 900 * q], [X + 6 + 20 * q, y + 900 * q + 14 + 70 * q], [X - 6 - 20 * q, y + 900 * q + 14 + 70 * q]], "#ffd45a"); }
    for (let i = 0; i < 12; i++) { const k = ((i / 12 + rt * (i & 1 ? 0.35 : -0.35) + 9) % 1), q = k * k, s = i & 1 ? 1 : -1; const X = 540 + s * (60 + 520 * q), Y = y + 20 + 860 * q; for (const d of [-1, 1]) flat(g, ellipse(X + d * (6 + 40 * q), Y, 5 + 16 * q, 4 + 12 * q), i & 1 ? "#fff0b0" : "#ff2440", 1); }
  });
  if (v > 0.25) burst(g, 540, 900, 900, 2000, 46, rgba("#120c1f", 0.75 * v), Math.floor(rt * 24), 0.25, 0.3);
  rain(c, 70);
};

/* S02  They caught this man, we all know who he is. */
const adamCaught = (c: Parameters<Draw>[0], f: Face, up: number) => (g: G) => {
  const sh = Math.sin(c.lt * 31) * 1.5;
  for (const s of [-1, 1]) reach(g, ADAM, [s * 186, 262], [s * 286, 420], [s * 232 + sh, 66 - up * 24], "open", { join: [0, 270], flip: s > 0, spread: 0.9, rot: s * 12 });
  void f;
};
export const S02: Draw = (c) => {
  const { g, lt } = c, k = c.cue("know") - 0.12;
  const wall = () => plate(c, "wall02", -150, -150, W + 300, H + 300, (q) => { bricks(q, -150, -150, W + 300, H + 300, "#4a1f8a", "#5f2aa8", "#1f0d4a"); dots(q, [-150, -150, W + 150, H + 150], [0, H], [0, 300], 0.9, 0, "#1a0a3a", 20); });
  if (lt < k) {
    c.cam.z = lerp(1.0, 1.07, c.rt / k); c.post.slip = 10 * c.hit(0, 0.25);
    c.layer(0.6, wall);
    const a = tw(lt, 0, c.cue("man") - 0.02, ease.out), lx = lerp(-300, 540, a), ly = lerp(300, 820, a);
    c.layer(0.6, () => { g.save(); g.globalCompositeOperation = "screen"; flat(g, ellipse(lx, ly, 560, 640, 40), "#ffe9a0", 1); g.restore(); clipTo(g, ellipse(lx, ly, 560, 640, 40), 1, () => { withLight({ key: "#000000", shade: "#000000", rimA: null, rimB: null, dot: 0, deep: 1 }, () => { const i = D.ink; D.ink = "#000000"; at(g, 640, 880, 1.62, 0, () => bust(g, ADAM, { face: { turn: 0.2, open: 0 }, arms: adamCaught(c, {}, 1) })); D.ink = i; }); g.save(); g.globalCompositeOperation = "lighten"; g.fillStyle = "#4a2470"; g.fillRect(-200, -400, W + 400, H + 800); g.restore(); }); });
    const lit = clamp((a - 0.6) / 0.3);
    light(lit > 0.5 ? { key: "#ffffff" } : { key: "#6a4a9a" });
    c.layer(1, () => at(g, 540, 800, 1.62, 0, () => bust(g, ADAM, { face: { turn: lerp(-0.8, 0.12, a), open: 1.25, look: [lerp(-0.6, 0, a), 0], brow: [0.8, -0.2, 1.2], mouth: 0.28, curve: -0.4, sweat: 1 }, breath: Math.sin(lt * 9) * 5, arms: adamCaught(c, {}, 1) })));
    police(c, 0.45);
    return;
  }
  fillAll(g, C.paper);
  const items: [number, P[], string, () => void][] = [
    [k, [[36, 40], [1044, 40], [1044, 560], [36, 640]], "#ffcf2a", () => at(g, 530, 330, 3.5, 0, () => head(g, ADAM, { turn: 0, open: 1.15, brow: [0.5, 0, 0.5], look: [0, 0] }, 9))],
    [c.cue("who") - 0.06, [[36, 684], [610, 636], [540, 1880], [36, 1880]], "#0fb5c9", () => at(g, 300, 1170, 1.75, 0, () => bust(g, ADAM, { face: { turn: -1, open: blink(lt, 2), look: [-0.4, 0] } }))],
    [c.cue("is") - 0.3, [[656, 632], [1044, 602], [1044, 1880], [586, 1880]], "#ff2f7e", () => { for (let i = 0; i < 9; i++) { brush(g, [[560, 760 + i * 110], [1080, 760 + i * 110]], i % 2 ? 4 : 8, { seed: 450 + i, taper: [0, 0] }); } at(g, 838, 1130, 1.18, 0, () => bust(g, ADAM, { face: { turn: 0, open: 0.8, brow: [0.3, -0.2] } })); form(g, [[640, 1560], [1030, 1540], [1036, 1700], [646, 1720]], "#241433", { ink: 8, round: 0, seed: 460 }); lettering(g, "NO. 0001", 838, 1632, 86, { font: "Anton", col: C.cream, edgeW: 0, drop: [0, 0], rot: -3, plate: null }); }],
  ];
  let sl = 0;
  items.forEach(([t0, poly, bg, paint], i) => {
    if (lt < t0 - 1e-6) { panel(g, poly, () => { fillAll(g, "#241433"); dots(g, [0, 0, W, H], poly[2], poly[0], 0.8, 0, "#5b2bd0", 20); }); return; }
    const s = slam((lt - t0) / 0.25), dx = i === 0 ? 0 : i === 1 ? -700 * s : 700 * s, dy = i === 0 ? -700 * s : 0;
    sl = Math.max(sl, c.hit(t0, 0.22));
    g.save(); g.translate(dx, dy);
    panel(g, poly, () => { fillAll(g, bg); dots(g, [0, 0, W, H], poly[2], poly[0], 0.75, 0.05, mix(bg, INK, 0.35), 20); paint(); });
    g.restore();
  });
  c.post.slip = 14 * sl; c.post.ca = 2;
};

/* S03  It was the strangest thing we'd all seen in years. */
export const S03: Draw = (c) => {
  const { g, lt } = c;
  c.cam.z = lerp(1.0, 1.08, c.ru); c.cam.y = lerp(30, -30, c.ru);
  c.layer(0.9, () => plate(c, "facade", -120, -160, W + 240, H + 320, (q) => { bricks(q, -120, -160, W + 240, H + 320, "#c2325a", "#a8244e", "#5a0f38"); dots(q, [-120, -160, W + 120, H + 160], [0, H], [0, 0], 0.7, 0, "#3a0a34", 20); for (let i = 0; i < 4; i++) { const y = 20 + i * 640; brush(q, [[-120, y], [W + 120, y]], 26, { col: "#ff9a5a", taper: [0, 0], seed: 470, boil: 0 }); brush(q, [[-120, y + 14], [W + 120, y + 14]], 8, { taper: [0, 0], seed: 471, boil: 0 }); } }));
  const who: [Look, number][] = [[GIRL, 0.5], [BROS[2], -0.4], [JURY[3], 0.6], [CROWD[4], -0.6], [JURY[1], 0.3], [BROS[1], -0.5]];
  const bgs = ["#ffcf2a", "#22c8e0", "#8a4af0", "#ff8a3a", "#2ad0a0", "#ffd45a"];
  const st = c.cue("strangest"), sn = c.cue("seen"), order = [0, 3, 1, 4, 2, 5];
  c.layer(1, () => who.forEach(([d, tr], i) => {
    const col = i % 2, row = Math.floor(i / 2), x = 290 + col * 500, y = 330 + row * 640, t0 = order[i] * 0.075, on = lt >= t0, up = slam((lt - t0) / 0.35);
    const poly: P[] = [[x - 200, y - 250], [x + 200, y - 250], [x + 200, y + 240], [x - 200, y + 240]];
    panel(g, poly, () => {
      fillAll(g, on ? bgs[i] : "#2a0c3a");
      if (!on) return;
      dots(g, [x - 210, y - 260, x + 210, y + 250], [x, y + 250], [x, y - 260], 0.7, 0, mix(bgs[i], "#7a1a4a", 0.5), 16);
      const gasp = c.since(st + i * 0.04, 0.2), ph = c.since(sn + i * 0.05, 0.22);
      at(g, x, y + 10 + up * 420 - gasp * 10, 0.98, Math.sin(lt * 3 + i) * 2, () => bust(g, d, { face: { turn: tr, open: (1 + 0.35 * gasp) * blink(lt, i + 3), look: [tr > 0 ? 0.4 : -0.4, 0.5], brow: [0.2, 0, gasp * 1.6], mouth: 0.15 + gasp * (0.65 + 0.25 * noise1(lt * 6, i)), mw: 0.9, curve: 0 }, ink: 6 }));
      if (i % 2 === 0 || i === 5) { // phones go up
        const s = i === 5 ? 1 : i % 4 ? 1 : -1;
        at(g, x + s * 118, y + 420 - ph * 280, 0.72, s * 6, () => { hand(g, d.skin, "fist", { sleeve: d.top, flip: s > 0, ink: 6 }); form(g, [[-34, -190], [42, -190], [42, -44], [-34, -44]], "#241433", { ink: 6, round: 0.15, seed: 480 }); flat(g, ellipse(24, -170, 8, 8), "#8af0ff", 1); });
      }
    }, { col: "#fff2d8", gut: 26, ink: 9 });
    form(g, rect(x - 236, y + 236, 472, 34), "#fff2d8", { ink: 7, round: 0, seed: 490 + i });
    if (i === 2) { form(g, rect(x + 40, y + 170, 90, 70), "#e8703a", { ink: 6, round: 0.1, seed: 500 }); for (let q = -2; q <= 2; q++) brush(g, [[x + 85, y + 172], [x + 85 + q * 18, y + 120], [x + 85 + q * 32, y + 84 + Math.abs(q) * 12]], 11, { col: "#2fa060", seed: 501 + q }); }
  }));
  c.post.slip = 8 * c.hit("strangest", 0.25);
};

/* S04  They arrested him on his way to the gym, */
export const S04: Draw = (c) => {
  const { g, lt, rt } = c;
  const x = rt * 330; c.cam.x = x; c.cam.z = 1.04;
  c.layer(0.12, () => plate(c, "sky04", -100, -100, W + 400, H + 200, (q) => { q.fillStyle = linear(q, 0, 0, 0, H, [[0, "#1a0840"], [0.6, "#7a1f9a"], [1, "#ff5a7e"]]); q.fillRect(-100, -100, W + 400, H + 200); dots(q, [-100, -100, W + 300, H + 100], [0, 300], [0, 1500], 0, 0.7, rgba("#ffb81c", 0.6), 20); }));
  c.layer(0.4, () => plate(c, "far04", -100, 100, W + 700, 1500, (q) => { for (let i = 0; i < 12; i++) tower(q, -100 + i * 140, 300 + hash(i * 2.7) * 420, 130, 1300, { ...NIGHT, body: ["#4a1a8a", "#5a249a"] }, 200 + i, 0, 0.7); }, { ghost: 4 }));
  c.layer(1, () => plate(c, "shops04", -200, 200, W + 1100, H, (q) => {
    bricks(q, -200, 200, W + 1100, 1190, "#3a1a7a", "#4a2290", "#1a0a40", 120, 50);
    for (let i = 0; i < 4; i++) { const X = -120 + i * 500; form(q, rect(X, 760, 360, 560), "#1f0d4a", { ink: 9, round: 0, seed: 510 + i, boil: 0, in: (z) => { z.fillStyle = linear(z, 0, 760, 0, 1320, [[0, i === 2 ? "#ffb81c" : "#22c8e0"], [1, i === 2 ? "#ff2f7e" : "#5b2bd0"]]); z.fillRect(X, 760, 360, 560); dots(z, [X, 760, X + 360, 1320], [X, 1320], [X, 800], 0.8, 0, "#1f0d4a", 16); for (let b = 1; b < 3; b++) brush(z, [[X + b * 120, 760], [X + b * 120, 1320]], 8, { taper: [0, 0], boil: 0 }); if (i === 2) for (let b = 0; b < 3; b++) { brush(z, [[X + 40 + b * 110, 1130], [X + 110 + b * 110, 1130]], 12, { taper: [0, 0], boil: 0 }); for (const e of [40, 110]) flat(z, rect(X + e + b * 110 - 10, 1090, 20, 80), INK); } } }); form(q, [[X - 24, 700], [X + 384, 700], [X + 410, 800], [X - 50, 800]], i === 2 ? C.red : "#0fb5c9", { ink: 8, round: 0, seed: 520 + i, boil: 0, in: (z) => { for (let b = 0; b < 6; b += 2) flat(z, rect(X - 40 + b * 78, 690, 78, 130), "#fff2d8"); } }); }
    q.fillStyle = "#2a1468"; q.fillRect(-200, 1380, W + 1100, 1000); dots(q, [-200, 1380, W + 900, 2200], [0, 1400], [0, 2100], 0, 0.8, "#0f0730", 22); brush(q, [[-200, 1384], [W + 900, 1384]], 12, { taper: [0, 0], boil: 0 }); for (let i = 0; i < 9; i++) brush(q, [[-200 + i * 260, 1384], [-330 + i * 300, 2100]], 5, { boil: 0, taper: [0, 0.3], col: "#160a40" });
  }));
  c.layer(1, () => { // neon sign
    const f = Math.floor(rt * 12) % 7 === 3 ? 0.6 : 1;
    form(g, rect(840, 380, 440, 250), "#1a0838", { ink: 10, round: 0.1, seed: 530 });
    g.save(); g.globalCompositeOperation = "screen"; g.fillStyle = radial(g, 1060, 505, 30, 480, [[0, rgba("#22e6ff", 0.55 * f)], [1, rgba("#22e6ff", 0)]]); g.fillRect(560, 20, 1000, 960); g.restore();
    lettering(g, "GYM", 1060, 512, 240, { font: "Bangers", col: mix("#1a7a8a", "#e8ffff", f), edge: "#22e6ff", edgeW: 14, drop: [0, 0], plate: [6, -4] });
  });
  // shadow thrown forward by the lights behind him
  const w = walk(lt * 1.55 + 0.1, 1, 1.05), stop = c.since(0.72, 0.22);
  c.layer(1, () => { flat(g, [[x + 420, 1700], [x + 560, 1690], [x + 1300, 1560], [x + 1350, 1640]], rgba("#0f0730", 0.75), 0.4); });
  light({ side: 1, rimA: "#ff3050", rimB: "#4a8aff" });
  c.layer(1, () => at(g, x + 480, 1075 - w.bob, 1.12, 0, () => figure(g, ADAM, { face: { turn: lerp(0.85, -0.7, stop), open: 1 + 0.3 * stop, look: [lerp(0.2, -0.9, stop), 0], brow: [0.1, 0, stop], curve: lerp(0.5, -0.3, stop), mouth: 0.2 * stop }, width: 0.66, dir: 1, lean: lerp(5, -3, stop), ...w, frontArm: "L", armR: [16, 26], hR: "fist", hL: "relax", back: (q, j) => duffel(q, j.hR[0] + 8, j.hR[1] + 150, 0.95, Math.sin(lt * 9) * 4) })));
  // patrol car noses in
  const cx = lerp(-1000, -330, tw(rt, 0.55, 1.2, ease.out));
  c.layer(1.15, () => { g.save(); g.translate(x * 1.15, 0); beam(g, cx + 560, 1640, -6, 1500, 26, 260, "#fff4c0", 0.75); at(g, cx + 180, 1660, 1.15, -2, () => { form(g, [[-420, -40], [-300, -60], [-220, -200], [60, -210], [150, -70], [330, -40], [360, 30], [350, 90], [-430, 90]], "#eef2ff", { ink: 10, round: 0.35, seed: 540, in: (q) => { flat(q, rect(-440, -20, 820, 44), "#1f3aa8"); dots(q, [-440, -210, 380, 100], [0, 90], [0, -80], 0.8, 0, "#5a4a9a", 14); } }); form(g, [[-200, -180], [40, -190], [110, -76], [-250, -70]], "#2a1a5a", { ink: 7, round: 0.2, seed: 541 }); form(g, rect(-120, -248, 150, 40), Math.sin(rt * 4.7) > 0 ? "#ff2040" : "#2a6aff", { ink: 7, round: 0.4, seed: 542 }); flat(g, ellipse(340, 10, 26, 20), "#fffbe0", 1); for (const X of [-260, 230]) { form(g, ellipse(X, 92, 74, 74), "#1a1030", { ink: 8, seed: 543 }); form(g, ellipse(X, 92, 34, 34), "#b8c4e0", { ink: 6, seed: 544 }); } }); g.restore(); });
  police(c, 0.6);
};

/* S05  ...the cuffs. */
export const S05: Draw = (c) => {
  const { g, lt } = c, k = c.cue("gym"), after = lt - k;
  if (after >= -1e-6 && after < 0.12) { // two drawings of pure graphic
    impact(g, 540, 900, "#fff8e8", INK, 3); L.cur = { ...L.cur, key: "#ff2f7e", shade: "#ff2f7e", rimA: null, rimB: null, dot: 0 };
  } else {
    fillAll(g, linear(g, 0, 0, 0, H, [[0, "#2a0c6a"], [1, "#ff2f7e"]]));
    dots(g, [0, 0, W, H], [0, 0], [0, H], 0.8, 0.05, "#1a0840", 24);
    burst(g, 540, 860, 430, 1900, 40, rgba("#ffcf2a", after > 0 ? 0.95 : 0.35), 7 + Math.floor(lt * 8), 0.5);
  }
  c.cam.z = 1 + 0.12 * c.hit("gym", 0.4) + 0.05 * c.ru; c.post.slip = 22 * c.hit("gym", 0.3); c.post.glitch = 0.5 * c.hit("gym", 0.16);
  const pull = after > 0 ? Math.sin(after * 26) * 10 * Math.exp(-after * 5) : 0, shut = 1 - tw(lt, k - 0.17, k, ease.in);
  c.layer(1, () => {
    for (const s of [-1, 1]) at(g, 540 + s * (210 + pull), 960, 2.3, s * -(6 + (after > 0 ? 3 : 0)), () => hand(g, ADAM.skin, after < 0 ? "relax" : "fist", { sleeve: ADAM.top, flip: s > 0, ink: 9, sl: 700 }));
    const y = 1010;
    for (let i = 0; i < 5; i++) { const X = lerp(428, 652, i / 4) , Y = y + 34 + Math.sin((i / 4) * Math.PI) * (after > 0 ? 6 : 46); at(g, X, Y, 1, i % 2 ? 14 : -10, () => { brush(g, ellipse(0, 0, 32, i % 2 ? 9 : 20, 12), 17, { closed: true, seed: 550 + i }); brush(g, ellipse(0, 0, 32, i % 2 ? 9 : 20, 12), 8, { closed: true, col: "#c8d4f0", seed: 550 + i }); }); }
    for (const s of [-1, 1]) cuff(g, 540 + s * (212 + pull), y, 1.5, s * 4, shut);
  });
};

/* S06  and there's a lot of confusion about what he did. */
export const S06: Draw = (c) => {
  const { g } = c, t8 = c.on(8), cf = c.since("confusion", 0.4), n = 6, f = Math.floor(t8 * 8);
  const V: { bg: string; ink: string; l: Partial<typeof L.cur>; hatch?: boolean }[] = [
    { bg: "#5b2bd0", ink: INK, l: {} },
    { bg: "#f3ead6", ink: "#1a1a1a", l: { key: "#ffffff", shade: "#1a1a1a", rimA: null, rimB: null, deep: 0.8, dot: 14 }, hatch: true },
    { bg: "#1450c8", ink: "#e8f4ff", l: { key: "#2a6ae8", shade: "#0a2a88", rimA: null, rimB: null, dot: 9 } },
    { bg: "#ff2f7e", ink: "#4a0030", l: { key: "#ffe03a", shade: "#ff5a1c", rimA: null, rimB: null, deep: 1, dot: 18 } },
    { bg: "#0f0a24", ink: "#22e6ff", l: { key: "#20104a", shade: "#0a0620", rimA: "#ff2f92", rimB: "#ff2f92", dot: 0 } },
    { bg: "#ffcf2a", ink: "#c81e2e", l: { key: "#ffffff", shade: "#ff7a3a", rimA: null, rimB: null, dot: 12 } },
  ];
  c.cam.z = 1.02 + 0.05 * c.ru; c.post.ca = 3 + 5 * cf; c.post.glitch = 0.35 * c.hit("confusion", 0.3) + 0.25 * c.hit("did", 0.2);
  const cuts = [0, ...Array.from({ length: n - 1 }, (_, i) => ((i + 1) / n) * H + (hash(i * 3 + f * 1.7) - 0.5) * 150 * cf), H];
  c.layer(1, () => { for (let i = 0; i < n; i++) {
    const v = V[(i * 2 + Math.floor(f / 2) * (cf > 0.5 ? 1 : 0)) % V.length], y0 = cuts[i], y1 = cuts[i + 1], tilt = (hash(i + f) - 0.5) * 60 * cf;
    const poly: P[] = [[-60, y0 - tilt], [W + 60, y0 + tilt], [W + 60, y1 + (i < n - 1 ? (hash(i + 1 + f) - 0.5) * 60 * cf : 60)], [-60, y1 - (i < n - 1 ? (hash(i + 1 + f) - 0.5) * 60 * cf : -60)]];
    g.save(); trace(g, poly); g.clip(); fillAll(g, v.bg); dots(g, [0, y0 - 80, W, y1 + 80], [0, 0], [W, 0], 0.5, 0, mix(v.bg, v.ink, 0.35), 18, 10 + i * 12);
    const ink = D.ink; D.ink = v.ink;
    withLight(v.l, () => at(g, 540 + (hash(i * 5 + f * 3) - 0.5) * 210 * cf, 860, 2.35, (hash(i * 9 + f) - 0.5) * 8 * cf, () => bust(g, ADAM, { face: { turn: Math.sin(c.lt * 2.4 + i * 0.7) * 0.8 * cf, open: 1.1, look: [Math.sin(c.lt * 5 + i), 0.1], brow: [0.9, -0.5, 0.8], mouth: 0.12, curve: -0.5 }, tilt: Math.sin(c.lt * 2.4) * 4 })));
    if (v.hatch) hatch(g, 760, (y0 + y1) / 2, 420, -52, 14, 26, 4, v.ink, i);
    D.ink = ink; g.restore();
    brush(g, [poly[0], poly[1]], 9, { seed: 560 + i, taper: [0, 0] });
  } });
  // whispering mouths
  const M: [number, number, number, Look][] = [[170, 260, -8, JURY[0]], [900, 420, 9, BROS[1]], [150, 1160, 7, JURY[1]], [930, 1300, -6, JURY[5]], [260, 1690, -5, BROS[0]], [820, 1740, 8, JURY[7]]];
  M.forEach(([x, y, r, d], i) => { const a = c.since(0.25 + i * 0.13, 0.22, ease.back); if (a <= 0.02) return; at(g, x, y, 1.1 * a, r, () => { panel(g, [[-150, -84], [150, -92], [146, 88], [-154, 80]], () => { g.fillStyle = d.skin; g.fillRect(-200, -200, 400, 400); dots(g, [-160, -100, 160, 100], [120, 90], [-120, -90], 0.8, 0, mix(d.skin, "#5a1a6a", 0.6), 13); mouth(g, 0, -12, 74, { mouth: Math.max(0, 0.15 + 0.6 * noise1(c.lt * 7 + i * 9, i)), curve: 0.25 }, d, 8); }, { gut: 14, ink: 7 }); }); });
};

/* S07  See, he slept with that girl, and she had his kid,  (watercolour) */
const WC = { key: "#ffffff", shade: "#7a5ab8", deep: 0.35, rimA: null, rimB: null, dot: 0 } as const;
export const S07: Draw = (c) => {
  const { g, lt } = c, ink0 = D.ink; D.ink = "#3a2a6a"; D.reg = [5, -4]; c.post.ca = 1; c.post.vig = 0.05; c.post.paper = 1.4; light(WC);
  c.cam.z = lerp(1.0, 1.06, c.ru);
  const base = (q: G) => { q.fillStyle = "#f7eee2"; q.fillRect(-100, -100, W + 200, H + 200); };
  c.layer(0.5, () => plate(c, "wc1", -100, -100, W + 200, H + 200, (q) => { base(q); wash(q, [[-60, -40], [900, -80], [1160, 700], [700, 1300], [-80, 1000]], "#3a4ac8", 3, 26, 0.3, 0.05); wash(q, [[100, 700], [1100, 500], [1160, 1700], [300, 1960], [-60, 1500]], "#e8407e", 5, 26, 0.3, 0.05); wash(q, ellipse(760, 380, 190, 190, 10), "#ffd45a", 7, 18, 0.18, 0.08); for (let i = 0; i < 9; i++) wash(q, rect(60 + i * 118, 900 - hash(i * 3) * 340, 92, 700), "#4a2a9a", 20 + i, 12, 0.1, 0.05); }));
  const lean = Math.sin(lt * 1.6) * 1.2, near = tw(lt, 0.05, 1.05, ease.inOut);
  c.layer(1, () => {
    at(g, lerp(250, 356, near), 1010, 1.55, lerp(1, 11, near) + lean, () => bust(g, ADAM, { face: { turn: 0.95, open: 0.9 * (1 - near), look: [0.5, 0.2], curve: 0.5 }, ink: 4.5, breath: Math.sin(lt * 3) * 4 }));
    at(g, lerp(840, 700, near), 1056, 1.46, lerp(-1, -13, near) - lean, () => bust(g, GIRL, { face: { turn: -0.95, open: 0.8 * (1 - near), look: [-0.5, -0.1], curve: 0.6, blush: true }, ink: 4.5, breath: Math.sin(lt * 3 + 1) * 4 }));
    plate(c, "wc1b", -100, 1300, W + 200, 720, (q) => { wash(q, [[-90, 1480], [400, 1400], [1160, 1460], [1160, 2010], [-90, 2010]], "#5a2ab0", 11, 34, 0.25, 0.06); });
  });
  // the wash runs down the page and the second picture is underneath
  const r = tw(lt, c.cue("had") - 0.32, c.cue("kid") + 0.02, ease.inOut);
  if (r > 0) {
    const edge = (o: number): P[] => { const p: P[] = [[-80, -80], [W + 80, -80]]; for (let i = 0; i <= 26; i++) { const x = W + 80 - i * ((W + 160) / 26); p.push([x, -160 + r * (H + 760) + o - 520 * (1 - r) * hash(i * 3.3) - 190 * hash(i * 7.7 + 2)]); } return p; };
    for (let i = 0; i < 4; i++) flat(g, edge(70 - i * 22), rgba(["#e8407e", "#5a2ab0", "#ffb81c", "#e8407e"][i], 0.4), 1);
    clipTo(g, edge(0), 1, () => {
      plate(c, "wc2", -100, -100, W + 200, H + 200, (q) => { base(q); wash(q, [[-60, 200], [500, -60], [1160, 240], [1100, 1500], [540, 1980], [-60, 1500]], "#ff9a5a", 13, 30, 0.35, 0.05); wash(q, ellipse(540, 760, 480, 520, 12), "#ffd45a", 17, 24, 0.25, 0.05); wash(q, [[-60, 1500], [1140, 1400], [1140, 2000], [-60, 2000]], "#e8407e", 19, 24, 0.3, 0.05); });
      const rock = Math.sin(lt * 2.4) * 2.5;
      at(g, 540, 700, 1.72, rock * 0.5, () => bust(g, GIRL, { face: { turn: 0.55, nod: 1, open: 0.42, look: [0.1, 1], curve: 0.7, blush: true }, tilt: 9, ink: 4.5, arms: (q) => { reach(q, GIRL, [150, 250], [250, 470], [86, 470], "cup", { join: [0, 270], back: true, ink: 4.5, rot: 14, flip: true }); at(q, 20, 372, 1.12, -58 + rock, () => baby(q, "#e0a07a", "#fff6e0", true, 4.5)); reach(q, GIRL, [-150, 250], [-212, 500], [-36, 452], "relax", { join: [0, 270], back: true, ink: 4.5, rot: 6 }); } }));
    });
  }
  D.ink = ink0;
};

/* S08  and the kid didn't know who his father is, */
export function crayon(g: G, pts: P[], w: number, col: string, seed = 1, closed = false) {
  for (let i = 0; i < 3; i++) { g.save(); g.globalAlpha *= 0.62; brush(g, pts.map(([a, b], j) => [a + (hash(seed + j * 3 + i * 7) - 0.5) * w * 0.7, b + (hash(seed + j * 5 + i * 9) - 0.5) * w * 0.7] as P), w * 0.62, { col, seed: seed + i, taper: [0.03, 0.06], wob: 0.9, closed, boil: 0.5 }); g.restore(); }
}
const scrib = (g: G, x: number, y: number, w: number, h: number, col: string, seed: number, n = 9, lw = 9) => { const p: P[] = []; for (let i = 0; i <= n; i++) p.push([x + (i % 2 ? w : 0), y + (h * i) / n]); crayon(g, p, lw, col, seed); };
export const S08: Draw = (c) => {
  const { g, lt } = c, kn = c.since("know", 0.3), fa = c.cue("father"), t8 = c.on(8);
  D.ink = "#4a2a20"; light({ key: "#fff6e8", shade: "#a86a6a", rimA: null, rimB: "#ffd45a", dot: 12, deep: 0.45 }); c.post.ca = 1.2; c.post.vig = 0.08;
  c.cam.z = lerp(1, 1.16, tw(c.rt, 0.7, 1.9)); c.cam.y = lerp(0, 90, tw(c.rt, 0.7, 1.9));
  c.layer(0.4, () => plate(c, "room08", -100, -100, W + 200, H + 200, (q) => { q.fillStyle = "#ffd98a"; q.fillRect(-100, -100, W + 200, H + 200); for (let i = 0; i < 16; i++) flat(q, rect(-100 + i * 84, -100, 42, H + 200), "#ffcb6a"); dots(q, [-100, -100, W + 100, H + 100], [0, H], [0, 200], 0.7, 0, "#ff8a5a", 20); wash(q, ellipse(900, 260, 240, 200, 10), "#ffffff", 23, 14, 0.2, 0.08); crayon(q, [[90, 170], [170, 90], [250, 170], [90, 170], [90, 280], [250, 280], [250, 170]], 10, "#e8407e", 3); scrib(q, 330, 120, 100, 70, "#2a8ad0", 5); }));
  const sh = kn * Math.sin(Math.PI * clamp((lt - c.cue("know")) / 0.7)) * 26;
  c.layer(0.9, () => at(g, 540, 560 - sh * 0.4, 2.15, lerp(0, 9, kn) + Math.sin(lt * 2) * 1.5, () => kid(g, "#d8946a", "#4a2438", "#19a8c8", { turn: lerp(-0.2, 0.35, kn), open: blink(lt, 7), look: [lerp(0, 0.2, kn), lt > fa ? 0.9 : -0.1], brow: [0.9 * kn, 0, 0.6], curve: lerp(0, -0.55, kn), mouth: 0 }, 7)));
  c.layer(1, () => at(g, 540, 1370 - sh, 1, -2 + Math.sin(t8 * 1.3) * 1.2, () => {
    form(g, [[-440, -390], [430, -400], [446, 420], [-430, 430]], "#fffdf4", { ink: 6, round: 0.04, seed: 570, in: (q) => { dots(q, [-450, -410, 450, 440], [450, 440], [100, 0], 0.35, 0, "#e8c8a8", 14); } });
    const fig = (x: number, h: number, col: string, skin: string, hair: string | null, s: number) => { crayon(g, [[x, 60 - h], [x - 70 * s, 260], [x + 70 * s, 260], [x, 60 - h]], 14, col, x); scrib(g, x - 38 * s, 110 - h * 0.6, 76 * s, 120 + h * 0.5, col, x + 2, 9, 12); crayon(g, [[x - 26 * s, 262], [x - 28 * s, 340]], 12, "#4a2a5a", x + 3); crayon(g, [[x + 26 * s, 262], [x + 28 * s, 340]], 12, "#4a2a5a", x + 4); crayon(g, [[x - 20 * s, 110 - h * 0.7], [x - 110 * s, 190 - h * 0.7]], 11, skin, x + 5); crayon(g, [[x + 20 * s, 110 - h * 0.7], [x + 110 * s, 190 - h * 0.7]], 11, skin, x + 6); crayon(g, ellipse(x, 10 - h, 62 * s, 62 * s, 14), 11, skin, x + 7, true); if (hair) { scrib(g, x - 60 * s, -62 * s - h, 120 * s, 40 * s, hair, x + 8, 7, 11); for (const e of [-1, 1]) crayon(g, [[x + e * 20 * s, 0 - h], [x + e * 20 * s, 8 - h]], 11, "#241433", x + 9); crayon(g, [[x - 24 * s, 28 - h], [x, 42 - h], [x + 24 * s, 28 - h]], 8, "#d8203c", x + 10); } };
    crayon(g, [[-410, 344], [-100, 352], [200, 340], [410, 350]], 18, "#3aa84a", 31); scrib(g, -400, 356, 800, 40, "#3aa84a", 33, 6, 12);
    crayon(g, ellipse(-350, -310, 46, 46, 12), 14, "#ffb81c", 35, true); for (let i = 0; i < 8; i++) { const a = i * 0.785; crayon(g, [[-350 + Math.cos(a) * 64, -310 + Math.sin(a) * 64], [-350 + Math.cos(a) * 96, -310 + Math.sin(a) * 96]], 9, "#ffb81c", 36 + i); }
    fig(-236, 90, "#ff7fa8", "#c98056", "#3b1a4a", 1); fig(-20, 0, "#19a8c8", "#d8946a", "#4a2438", 0.74); fig(226, 150, "#9a94a8", "#9a94a8", null, 1.08);
    // the question mark gets scribbled into the empty face
    const q = clamp((lt - fa + 0.02) / 0.42), Q: P[] = [[196, -168], [204, -190], [228, -198], [250, -184], [250, -162], [230, -146], [226, -128], [226, -114]];
    if (q > 0) { crayon(g, Q.slice(0, Math.max(2, Math.ceil(q * Q.length))), 15, C.red, 41); if (q >= 1) crayon(g, [[224, -94], [229, -90]], 17, C.red, 42); }
    for (const s of [-1, 1]) union(g, [0, 1, 2, 3].map((k) => tube([[s * 462, 60 + k * 27], [s * 424, 56 + k * 27], [s * (386 + Math.abs(k - 1.5) * 9), 58 + k * 27]], [27, 27, 22])), "#d8946a", 6, (q) => dots(q, [-480, 40, 480, 170], [0, 170], [0, 50], 0.6, 0, "#8a4a4a", 9));
  }));
};

/* S09  and the good book states that's a hell of a sin.  (stained glass) */
export const S09: Draw = (c) => {
  const { g, lt } = c, hl = c.cue("hell"), fire = c.since(hl - 0.05, 0.45), t8 = c.on(8), pt = c.since(c.cue("hell") - 0.4, 0.3, ease.back);
  D.ink = "#0a0610"; D.boil = 0.3; c.post.ca = 2 + 3 * fire; c.post.vig = 0.35;
  c.cam.z = lerp(1.12, 1.0, tw(c.rt, 0, 1.1)); c.cam.y = lerp(260, 0, tw(c.rt, 0, 1.0));
  fillAll(g, "#0a0610");
  const cx = 540, cy = 640;
  const pane = (p: P[], col: string, s: number, lw = 10) => { form(g, p, col, { ink: lw, round: 0, seed: s, reg: 0, heavy: 0.2, in: (q) => { const b = p.reduce((m, [a, y]) => [Math.min(m[0], a), Math.min(m[1], y), Math.max(m[2], a), Math.max(m[3], y)], [1e9, 1e9, -1e9, -1e9]) as [number, number, number, number]; dots(q, b, [b[2], b[3]], [b[0], b[1]], 0.6, 0, mix(col, "#0a0610", 0.5), 14, s * 7); } }); };
  c.layer(1, () => {
    const arch: P[] = [[70, 1400]]; for (let i = 0; i <= 14; i++) { const a = Math.PI - (i / 14) * Math.PI; arch.push([540 + Math.cos(a) * 470, 560 - Math.sin(a) * 500]); } arch.push([1010, 1400]);
    clipTo(g, arch, 0, () => {
      const pal = ["#1a3ac8", "#2a6ae8", "#5b2bd0", "#0fb5c9", "#3a1a9a", "#8a3ae0"], hot = ["#ff5a1c", "#ffb81c", "#ff2f2f", "#ff8a1c"];
      for (let r = 0; r < 6; r++) for (let s = 0; s < 18; s++) { const a0 = ((s + (r % 2) * 0.5) / 18) * 6.283, a1 = a0 + 6.283 / 18, r0 = 200 + r * 165, r1 = r0 + 165; const mid = cy + Math.sin((a0 + a1) / 2) * (r0 + r1) / 2; const h = clamp((mid - 1060) / 300) * fire; const n = hash(r * 7 + s * 3 + Math.floor(lt * 8 + s) * 0.13 * (h > 0 ? 1 : 0)); const gl = 0.18 + 0.2 * Math.sin(lt * 2.2 + a0 * 2 + r); pane([[cx + Math.cos(a0) * r0, cy + Math.sin(a0) * r0], [cx + Math.cos(a1) * r0, cy + Math.sin(a1) * r0], [cx + Math.cos(a1) * r1, cy + Math.sin(a1) * r1], [cx + Math.cos(a0) * r1, cy + Math.sin(a0) * r1]], mix(mix(pal[Math.floor(hash(r * 5 + s) * 6)], hot[Math.floor(n * 4)], h), "#ffffff", Math.max(0, gl - 0.15)), 600 + r * 20 + s); }
      const open = 0.75 + 0.25 * pt;
      for (const s of [-1, 1]) for (let i = 0; i < 7; i++) { const a = (-150 + i * 27) * (Math.PI / 180) * open, L0 = 420 - i * 32; const X = cx + s * 90, Y = 700; const d = (q: number, l: number): P => [X + s * -Math.cos(a + q) * l * -1, Y + Math.sin(a + q) * l]; pane([[X, Y], d(-0.1, L0 * 0.7), d(0, L0), d(0.12, L0 * 0.72)], ["#fff2d8", "#ffcf6a", "#ff9ac0"][i % 3], 720 + i + (s > 0 ? 10 : 0), 9); }
      pane([[430, 740], [650, 740], [760, 1420], [320, 1420]], "#d8203c", 740); pane([[510, 740], [570, 740], [600, 1420], [480, 1420]], "#ffcf2a", 741); pane([[430, 740], [520, 740], [480, 1010], [390, 1000]], "#ff5a6a", 742);
      pane(ellipse(cx, 560, 176, 176, 16), "#ffcf2a", 745, 12); for (let i = 0; i < 16; i++) { const a = (i / 16) * 6.283; brush(g, [[cx + Math.cos(a) * 128, 560 + Math.sin(a) * 128], [cx + Math.cos(a) * 172, 560 + Math.sin(a) * 172]], 7, { seed: 746, taper: [0, 0] }); }
      light({ key: "#fff0d8", shade: "#8a3a6a", rimA: null, rimB: null, dot: 12 });
      at(g, cx, 575, 1.08, 0, () => head(g, { ...JUDGE, style: "waves", hair: "#e8902c", hairHi: "#ffd45a", ear: undefined, age: 0, lip: "#c4122f" }, { turn: 0, nod: 0.6 * pt, open: 0.7 + 0.5 * pt, look: [0, 0.8 * pt], brow: [-1 * pt, 0.4], mouth: 0, curve: -0.4 }, 9));
      reach(g, { ...JUDGE, outfit: "dress", top: "#ff5a6a" }, [660, 800], [lerp(850, 880, pt), lerp(790, 880, pt)], [lerp(900, 740, pt), lerp(600, 940, pt)], "point", { ink: 9, w: 92, hs: 1.35, rot: lerp(0, -30, pt), flip: true });
      if (fire > 0) for (let i = 0; i < 11; i++) { const X = 60 + i * 96, hh = (220 + 200 * hash(i * 3 + Math.floor(t8 * 8) * 1.7)) * fire; for (const [k, col] of [[1, "#ff2f2f"], [0.66, "#ff8a1c"], [0.34, "#ffe03a"]] as [number, string][]) form(g, [[X - 64 * k, 1420], [X - 46 * k, 1420 - hh * 0.45 * k], [X + (hash(i + Math.floor(t8 * 8)) - 0.5) * 50, 1420 - hh * k], [X + 44 * k, 1420 - hh * 0.42 * k], [X + 64 * k, 1420]], col, { ink: 8, round: 0.7, seed: 760 + i, reg: 0 }); }
    });
    brush(g, arch, 34, { seed: 770, round: 0, taper: [0, 0] }); brush(g, arch.map(([a, b]) => [540 + (a - 540) * 1.05, 700 + (b - 700) * 1.045] as P), 10, { seed: 771, round: 0, taper: [0, 0], col: "#7a6a9a" });
  });
  // coloured light falls on the open book
  c.layer(1.2, () => {
    beam(g, 540, 900, 90, 1000, 160, 620, fire > 0.3 ? "#ff5a1c" : "#5a7aff", 0.55);
    const fl = clamp((lt - 0.05) / 0.5);
    at(g, 540, 1720, 1.1, 0, () => {
      form(g, [[-470, -60], [-230, -110], [0, -50], [230, -110], [470, -60], [490, 150], [-490, 150]], "#3a1420", { ink: 10, round: 0.3, seed: 780 });
      for (const s of [-1, 1]) form(g, [[0, -40], [s * 220, -120], [s * 440, -74], [s * 452, 110], [s * 220, 76], [0, 140]], "#fff2d8", { ink: 7, round: 0.4, seed: 781 + s, in: (q) => { dots(q, [-470, -130, 470, 150], [0, 0], [s * 200, 0], 0.7, 0, "#c89a6a", 11); for (let i = 0; i < 6; i++) brush(q, [[s * 50, -20 + i * 24], [s * 220, -86 + i * 25], [s * 400, -52 + i * 25]], 4, { seed: 790 + i, col: i === 2 && s > 0 ? C.red : "#5a3a4a", taper: [0.02, 0.1] }); } });
      if (fl > 0 && fl < 1) { const a = Math.cos(fl * Math.PI); form(g, [[0, -40], [a * 230, -130 - 170 * Math.sin(fl * Math.PI)], [a * 430, -80 - 210 * Math.sin(fl * Math.PI)], [a * 440, 100 - 150 * Math.sin(fl * Math.PI)], [a * 220, 70 - 90 * Math.sin(fl * Math.PI)], [0, 136]], "#ffffff", { ink: 6, round: 0.4, seed: 799 }); }
    });
  });
};
void tone; void krackle; void star; void splat; void curve; void inv; void COP; void union; void city;
