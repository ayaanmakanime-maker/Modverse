/** Act 3: what the law asks of him (S20-S29). */
import type { Draw } from "./base";
import { light, plate } from "./base";
import { type G, type P, W, H, D, INK, at, brush, form, flat, trace, dots, tone, hatch, burst, rect, ellipse, linear, radial, fillAll, lettering, mix, rgba, clipTo, krackle, star, curve, splat } from "../draw/ink";
import { bust, head, eye, mouth, withLight, sh, type Look } from "../draw/people";
import { figure, hand, walk, baby, reach, union, tube } from "../draw/figure";
import { ADAM, BROS, JURY, JUDGE, WIFE } from "../draw/cast";
import { C, blink, panel, slam, courtWall, impact, bricks } from "./sets";
import { juryBox } from "./act2";
import { clamp, ease, hash, lerp, noise1, tw } from "../utilities/math";

/* S20  in blood, sweat, and tears, and physical pain, */
export const S20: Draw = (c) => {
  const { g, lt } = c; fillAll(g, C.paper); let sl = 0;
  const P: [string, P[], string, () => void][] = [
    ["blood", [[34, 34], [1046, 34], [1046, 440], [34, 520]], "#3a0a24", () => {
      burst(g, 560, 270, 190, 1300, 30, "#d8102e", 3 + Math.floor(lt * 8), 0.7);
      const cl = c.since("blood", 0.2); at(g, 540, 560 - cl * 60, 2.9, -12, () => { hand(g, ADAM.skin, "fist", { sleeve: ADAM.top, ink: 9, back: true }); for (let i = 0; i < 3; i++) form(g, [[-44, -62 + i * 21], [46, -70 + i * 21], [47, -52 + i * 21], [-44, -44 + i * 21]], "#fffaf0", { ink: 5, round: 0.2, seed: 1100 + i, in: (q) => { const d = clamp((lt - c.cue("blood") - 0.05 - i * 0.12) / 0.7); if (d > 0) flat(q, ellipse(4 + i * 5, -58 + i * 19, 30 * Math.sqrt(d), 15 * Math.sqrt(d), 11), "#e0102e", 1); } }); const d2 = clamp((lt - c.cue("blood") - 0.3) / 0.5); if (d2 > 0) brush(g, [[14, -40], [16, -20], [13, -36 + 62 * d2]], 9, { col: "#e0102e", seed: 1106, taper: [0, 0.1] }); });
      
    }],
    ["sweat", [[34, 552], [1046, 472], [1046, 880], [34, 944]], "#ffb81c", () => {
      at(g, 540, 930, 3.4, 3, () => head(g, ADAM, { turn: 0.25, open: 0.75, brow: [-0.9, 0.2], look: [0.1, -0.6], squint: 0.4 }, 9));
      for (let i = 0; i < 9; i++) { const u = (lt * (0.5 + 0.4 * hash(i)) + hash(i * 3)) % 1, x = 300 + i * 62, y = 560 + 60 * hash(i * 7) + u * 220; form(g, [[x, y - 26], [x + 13, y + 2], [x, y + 16], [x - 13, y + 2]], "#c9f6ff", { ink: 5, seed: 1110 + i, round: 0.9 }); }
    }],
    ["tears", [[34, 978], [1046, 914], [1046, 1322], [34, 1390]], "#1f5ad8", () => {
      fillAll(g, sh(ADAM.skin, 0.5)); dots(g, [0, 900, W, 1420], [0, 1400], [W, 950], 0.9, 0, sh(ADAM.skin, 1.2), 18);
      const t = clamp((lt - c.cue("tears")) / 0.8); eye(g, 560, 1130, 190, 1, { open: 0.95, look: [-0.1, 0.1], wet: true }, ADAM, 15);
      flat(g, [[330, 960], [560, 905], [900, 960], [910, 1000], [560, 950], [340, 1000]], INK, 0.8);
      if (t > 0) { const y = 1236 + t * t * 130; brush(g, [[526, 1206], [516, y]], 26, { col: "#c9f6ff", seed: 1120, taper: [0, 0] }); form(g, [[516, y - 44], [542, y + 4], [516, y + 28], [490, y + 4]], "#c9f6ff", { ink: 7, seed: 1121, round: 0.9 }); }
    }],
    ["pain", [[34, 1424], [1046, 1356], [1046, 1886], [34, 1886]], "#120c1f", () => {
      const k = Math.floor(lt * 12), j = (hash(k) - 0.5) * 12; for (let i = 0; i < 9; i++) { const y0 = 1380 + i * 60, p: P[] = Array.from({ length: 9 }, (_, q) => [q * 135 + (hash(q + i * 7 + k) - 0.5) * 60, y0 + (hash(q * 3 + i + k) - 0.5) * 90] as P); brush(g, p, 9, { col: i % 2 ? "#ff2f7e" : "#5b2bd0", seed: i, round: 0, taper: [0.1, 0.1] }); }
      at(g, 540 + j, 1390, 3.7, j * 0.2, () => head(g, ADAM, { turn: 0, open: 0.08, brow: [-1.3, 0.4], mouth: 0.42 + 0.04 * Math.sin(lt * 40), clench: true, mw: 1.75, curve: -0.6 }, 10));
      for (const s of [-1, 1]) for (let i = 0; i < 3; i++) brush(g, [[540 + s * (130 + i * 26) + j, 1640 + i * 30], [540 + s * (180 + i * 26) + j, 1690 + i * 36]], 11, { seed: 1130 + i });
    }]];
  P.forEach(([n, poly, bg, paint], i) => {
    const t0 = c.cue(n) - 0.08; if (lt < t0 - 1e-6) { panel(g, poly, () => { fillAll(g, "#241433"); dots(g, [0, 0, W, H], [0, H], [0, 0], 0.6, 0.1, "#4a2a7a", 20); }); return; }
    const s = slam((lt - t0) / 0.22); sl = Math.max(sl, c.hit(t0 + 0.06, 0.2));
    g.save(); g.translate((i % 2 ? 1 : -1) * 900 * s, 0); panel(g, poly, () => { fillAll(g, bg); dots(g, [0, poly[0][1] - 90, W, poly[2][1] + 100], [0, poly[2][1]], [0, poly[0][1]], 0.8, 0, mix(bg, INK, 0.5), 18); paint(); }, { gut: 20, ink: 8 }); g.restore();
  });
  c.post.slip = 15 * sl; c.cam.z = 1;
};

/* S21  to raise a child in God's good name,  (gold leaf) */
export const S21: Draw = (c) => {
  const { g, lt, rt } = c, up = c.since(c.cue("child") - 0.32, 0.5, ease.back), nm = c.since("name", 0.4);
  c.post.ca = 1.4; c.cam.y = lerp(70, -30, c.ru); c.cam.z = lerp(1.05, 1.0, c.ru);
  c.layer(0.2, () => {
    fillAll(g, linear(g, 0, 0, 0, H, [[0, "#fff0b0"], [0.45, "#f0b030"], [1, "#a84a1a"]])); const cx = 540, cy = 430;
    for (let i = 0; i < 24; i++) { const a = (i / 24) * 6.283 + rt * 0.12, w = 0.062; flat(g, [[cx, cy], [cx + Math.cos(a - w) * 2200, cy + Math.sin(a - w) * 2200], [cx + Math.cos(a + w) * 2200, cy + Math.sin(a + w) * 2200]], rgba(i % 2 ? "#fff8d8" : "#ffcf4a", 0.75)); }
    dots(g, [0, 0, W, H], [540, 700], [540, H], 0, 0.85, "#8a2a1a", 20);
    for (const [r, w, col] of [[330, 20, "#fff8d8"], [290, 8, "#c8501a"], [370, 6, "#c8501a"]] as [number, number, string][]) brush(g, ellipse(cx, cy, r + nm * 14, r + nm * 14, 30), w, { closed: true, col, seed: 1140, wob: 0.05 });
    for (let i = 0; i < 30; i++) { const a = (i / 30) * 6.283 - rt * 0.2; flat(g, ellipse(cx + Math.cos(a) * 410, cy + Math.sin(a) * 410, 11, 11), "#fff8d8", 1); }
  });
  light({ side: 1, key: "#fff2d0", shade: "#8a2a3a", rimA: "#fff8c0", rimB: "#fff0a0", dot: 13 });
  const by = lerp(700, 446, up), rk = Math.sin(lt * 3) * 3;
  c.layer(1, () => {
    const pr = (s: number) => { const S: P = [540 + s * 250, 1540], E: P = [540 + s * lerp(440, 376, up), lerp(1210, 1050, up)], Wr: P = [540 + s * 104, by + 150]; at(g, 0, 0, 1, 0, () => reach(g, ADAM, S, E, Wr, "cup", { w: 138, hs: 1.5, ink: 9, flip: s > 0, rot: s * -14 })); };
    pr(-1); pr(1);
    at(g, 540, 1180, 1.72, 0, () => bust(g, ADAM, { face: { turn: 0.02, nod: -1.6, open: 0.95, look: [0, -0.9], brow: [0.7, 0, 0.6], curve: 0.65, mouth: 0.12 }, hy: -12, ink: 9 }));
    at(g, 540, by, 1.65, rk, () => baby(g, "#e0a07a", "#fffaf0", false, 8));
  });
  for (let i = 0; i < 26; i++) { const u = (lt * (0.25 + 0.2 * hash(i)) + hash(i * 3)) % 1, x = hash(i * 7) * W, y = u * H, f = Math.abs(Math.sin(lt * 5 + i * 2)); flat(g, [[x, y - 13], [x + 9 * f, y], [x, y + 13], [x - 9 * f, y]], "#fffbe0"); }
};

/* S22  must live out their lives in permanent shame, */
export const S22: Draw = (c) => {
  const { g, lt } = c, pm = c.cue("permanent"); fillAll(g, "#d8d2c8"); c.post.sat = lerp(1, 0.3, c.ru); c.post.ca = 1.2;
  const ages: [Look, string, number, number][] = [[ADAM, "#c8bfd0", 0, 0], [{ ...ADAM, hair: "#5a5262", hairHi: "#a8a0b0", top: "#d8a85a", age: 1, beard: "#5a5262" }, "#a8a0b4", 9, c.cue("lives") - 0.42], [{ ...ADAM, hair: "#d8d4dc", hairHi: "#ffffff", top: "#a89a88", age: 1, beard: "#e8e4ea", skin: "#c08a68" }, "#7a748c", 24, pm - 0.25]];
  let sl = 0;
  ages.forEach(([d, bg, stoop, t0], i) => {
    const y0 = 34 + i * 624, y1 = y0 + 598, tl = (i % 2 ? 1 : -1) * 18, poly: P[] = [[34, y0 + tl], [1046, y0 - tl], [1046, y1 + (i < 2 ? tl : 0)], [34, y1 - (i < 2 ? tl : 0)]];
    const s = 0; if (i) sl = Math.max(sl, c.hit(t0 + 0.02, 0.2));
    g.save(); g.translate(1000 * s, 0);
    panel(g, poly, () => {
      fillAll(g, bg); bricks(g, -40 - ((c.rt * 60) % 128), y0 - 20, W + 300, 470, mix(bg, "#ffffff", 0.1), mix(bg, "#241433", 0.12), mix(bg, "#241433", 0.35), 128, 58); flat(g, rect(-10, y0 + 450, W + 20, 200), mix(bg, "#241433", 0.45)); brush(g, [[-10, y0 + 450], [W + 10, y0 + 450]], 7, { seed: 1150, taper: [0, 0] });
      dots(g, [0, y0 - 20, W, y1 + 20], [W, y0], [200, y1], 0.75, 0, mix(bg, "#241433", 0.55), 15);
      if (lt < t0) return;
      const x = lerp([90, 60, 250][i], 720, clamp((lt - t0) / (2.75 - t0 + 0.4))), rate = [12, 8, 6][i], sp = [1.25, 0.9, 0.55][i], w = walk(c.on(rate) * sp + i * 0.3, 1, [0.9, 0.7, 0.42][i]);
      // shadows of pointing hands lean after him
      for (let k = 0; k < 2 + i * 2; k++) { const hx = x - 330 - k * 120 + 40 * Math.sin(lt * 3 + k), hy = y0 + 120 + (k % 3) * 120; at(g, hx, hy, 1.05 + i * 0.28, 84 + k * 5, () => { const sc = mix(mix(bg, "#241433", 0.12), "#1a1028", 0.55 + 0.12 * i), i0 = D.ink; D.ink = sc; withLight({ key: "#ffffff", shade: sc, rimA: null, rimB: null, dot: 0, deep: 1 }, () => hand(g, sc, "point", { sil: true, sleeve: sc, ink: 1, sl: 900, flip: k % 2 === 1 })); D.ink = i0; }); }
      light({ side: -1, rimA: null, rimB: null, shade: "#3a3050", dot: 10 });
      at(g, x, y0 + 306 - w.bob * 0.5, 0.465, 0, () => figure(g, d, { face: { turn: 0.85, nod: 1.2, open: 0.55 * blink(lt, i + 80), look: [0.2, 0.9], brow: [0.8, -0.3], curve: -0.8 }, width: 0.7, dir: 1, lean: 6 + stoop, ...w, headY: stoop * 1.2, headX: stoop * 1.1, frontArm: "L", ink: 4.5, hR: "fist", hL: "relax", back: i === 2 ? (q, J) => { brush(q, [[J.hR[0] + 6, J.hR[1] + 30], [J.hR[0] + 50, 560]], 15, { seed: 1160, taper: [0, 0], col: "#4a3a3a" }); } : undefined }));
    }, { gut: 20, ink: 8 });
    g.restore();
  });
  c.post.slip = 12 * sl;
};

/* S23  must risk their health and be labelled insane,  (X-ray, then the file) */
export const S23: Draw = (c) => {
  const { g, lt } = c, cut = c.cue("insane") - 0.36, st = c.cue("insane") + 0.02;
  if (lt < cut) {
    const he = c.cue("health"), bt = (lt * 1.7) % 1, beat = lt > he + 0.1 ? 0.25 * hash(Math.floor(lt * 12)) : Math.exp(-bt * 6) + 0.6 * Math.exp(-Math.abs(bt - 0.24) * 18);
    fillAll(g, "#050a1c"); c.post.ca = 9; c.post.slip = 7 + 9 * c.hit("health", 0.4); c.cam.z = lerp(1, 1.1, lt / cut);
    c.layer(1, () => {
      tone(g, (q) => { q.fillStyle = "rgba(60,150,255,0.5)"; q.fill(); trace(q, curve([[420, -300], [660, -300], [690, 420], [1010, 560], [1080, 1960], [0, 1960], [70, 560], [390, 420]], true, 0.6)); q.fill(); }, { col: "#1a5ac8", cell: 15 });
      const b = (p: P[], w: number, s = 1) => { brush(g, p, w, { col: "#dff6ff", seed: s, wob: 0.15, boil: 0.5 }); };
      for (let i = 0; i < 13; i++) { const y = 420 + i * 92; form(g, [[498, y], [582, y], [600, y + 30], [578, y + 66], [502, y + 66], [480, y + 30]], "#dff6ff", { ink: 5, col: "#0a2a6a", seed: 1170 + i, round: 0.6 }); }
      for (const s of [-1, 1]) { b([[540 + s * 40, 500], [540 + s * 220, 470], [540 + s * 420, 540]], 34, 2); for (let i = 0; i < 8; i++) { const y = 580 + i * 92, w = 300 + Math.sin((i / 7) * 3) * 90; b([[540 + s * 46, y], [540 + s * w * 0.72, y - 44], [540 + s * w, y + 60], [540 + s * w * 0.8, y + 170], [540 + s * (i < 6 ? 110 : 230), y + 186]], 26, i + 3); } }
      at(g, 470, 900, 1.35 + 0.22 * beat, 8, () => { union(g, [tube([[-30, -60], [-44, -130], [-20, -190]], [48, 44, 40])], "#ff5a7e", 8); union(g, [tube([[30, -60], [70, -120], [130, -130]], [44, 40, 36])], "#3a8aff", 8); form(g, [[0, 150], [-120, 20], [-118, -70], [-50, -108], [0, -64], [52, -108], [122, -66], [118, 26]], "#ff2f5e", { ink: 9, seed: 1190, in: (q) => dots(q, [-130, -120, 130, 160], [90, 120], [-60, -70], 0.9, 0, "#5a0628", 14) });  if (lt > he) brush(g, [[-20, -60], [16, -16], [-18, 26], [14, 80]], 10, { seed: 1193, round: 0 }); });
      const pts: P[] = []; for (let x = -20; x <= W + 20; x += 18) { const u = ((x / 270 - lt * 1.7) % 1 + 1) % 1, k = lt > he ? 0.4 + 1.4 * hash(Math.floor(x / 270 - lt * 1.7)) : 1; pts.push([x, 1690 - (u > 0.4 && u < 0.46 ? 60 : u >= 0.46 && u < 0.52 ? -190 : u >= 0.52 && u < 0.58 ? 90 : 0) * -k]); } flat(g, rect(-50, 1500, W + 100, 380), rgba("#050a1c", 0.75)); brush(g, pts, 13, { col: "#7affc8", round: 0, seed: 1194, taper: [0, 0], wob: 0, boil: 0 });
    });
    return;
  }
  const a = slam((lt - cut) / 0.22), hit = lt >= st, sc = hit ? 1 : lerp(3, 1, tw(lt, st - 0.17, st, ease.in));
  fillAll(g, "#3a5a4a"); dots(g, [0, 0, W, H], [0, H], [W, 0], 0.8, 0.1, "#1a2a2a", 22); c.post.slip = 20 * c.hit(st, 0.3); c.cam.z = 1 + 0.08 * c.hit(st, 0.3) + 0.03 * c.ru; c.post.glitch = 0.3 * c.hit(st, 0.15);
  c.layer(1, () => at(g, 540, 960 + 1500 * a, 1, -4, () => {
    form(g, rect(-430, -760, 860, 1480), "#e0b878", { ink: 10, round: 0.02, seed: 1200, in: (q) => dots(q, [-440, -770, 440, 730], [440, 730], [-200, -400], 0.5, 0, "#a86a3a", 16) }); form(g, [[-430, -760], [-400, -850], [-110, -850], [-80, -760]], "#e0b878", { ink: 9, round: 0.1, seed: 1201 });
    form(g, rect(-370, -690, 740, 1340), "#fffaf0", { ink: 7, round: 0, seed: 1202 });
    panel(g, rect(-310, -620, 620, 700), () => { flat(g, rect(-330, -640, 700, 760), "#8ac8d8"); dots(g, [-320, -630, 320, 90], [0, 90], [0, -630], 0.7, 0, "#2a5a8a", 15); light({ rimA: null, rimB: null, shade: "#2a2a4a" }); at(g, 0, -300, 1.45, 0, () => bust(g, { ...ADAM, outfit: "tee", top: "#e8e2ee" }, { face: { turn: 0, open: 1.15, look: [Math.sin(lt * 9) * 0.5, 0], brow: [1, -0.2, 0.6], curve: -0.3 }, ink: 8 })); }, { gut: 12, ink: 7, col: "#ffffff" });
    for (let i = 0; i < 6; i++) brush(g, [[-310, 170 + i * 72], [310 - 160 * hash(i), 170 + i * 72]], 13, { seed: 1210 + i, taper: [0, 0], col: "#5a5262" });
    brush(g, [[230, -770], [230, -600], [270, -600], [270, -740], [250, -740], [250, -640]], 9, { col: "#8f9cc0", seed: 1220, taper: [0, 0], round: 0.6 });
    if (lt > st - 0.17) at(g, 20, 130, sc, -13, () => { g.save(); g.globalAlpha = hit ? 1 : 0.7; brush(g, rect(-370, -130, 740, 260), 26, { closed: true, round: 0, col: C.red, seed: 1221, wob: 0.35 }); lettering(g, "INSANE", 0, 10, 236, { font: "Anton", col: C.red, edgeW: 0, drop: [0, 0], plate: null, sx: 1.02 }); g.restore(); if (hit) for (let i = 0; i < 40; i++) flat(g, ellipse((hash(i * 3) - 0.5) * 700, (hash(i * 7) - 0.5) * 220, 3 + 6 * hash(i), 3 + 4 * hash(i * 2)), "#fffaf0", 1); });
  }));
};

/* S24  for feeling the burden of an unwanted life is a dangerous promise to make. */
export const S24: Draw = (c) => {
  const { g, lt, rt } = c, dg = c.cue("dangerous"), snap = c.cue("make"), fr = clamp((lt - dg) / (snap - dg)), sag = lt > snap - 0.02 ? Math.min(1, (lt - snap + 0.04) / 0.4) : 0;
  c.cam.z = lerp(1.22, 1.0, tw(rt, 0, 2.2, ease.out)); c.cam.x = lerp(-70, 60, c.ru); c.post.slip = 12 * c.hit("dangerous", 0.25) + 12 * c.hit("make", 0.3); c.post.ca = 3;
  c.layer(0.15, () => { plate(c, "space24", -200, -200, W + 400, H + 400, (q) => { q.fillStyle = linear(q, 0, 0, W, H, [[0, "#0a0628"], [0.5, "#2a0a5a"], [1, "#0a0628"]]); q.fillRect(-200, -200, W + 400, H + 400); q.fillStyle = "#ffffff"; for (let i = 0; i < 260; i++) { const r = 1 + 4 * Math.pow(hash(i * 9), 5); flat(q, ellipse(hash(i * 3) * (W + 400) - 200, hash(i * 5) * (H + 400) - 200, r, r, 8), "#fff8e8", 1); } dots(q, [-200, -200, W + 200, H + 200], [W, 0], [200, H], 0.65, 0, "#ff2f7e", 22); }); });
  c.layer(0.35, () => { for (let i = 0; i < 3; i++) krackle(g, [[-100, 500 + i * 500], [300, 300 + i * 560], [760, 560 + i * 420], [1200, 240 + i * 560]], 240, 150, 46, i === 1 ? "#ff5a1c" : "#0a0318", 7 + i * 31 + Math.floor(lt * 4)); });
  const slope = (x: number) => 1390 + (x - 540) * -0.05 + 60 * Math.sin(((x + 100) / 1280) * Math.PI) * (1 + sag * 2.4) + Math.sin(lt * 9 + x * 0.01) * 4;
  const X = lerp(330, 640, tw(rt, 0, 2.6, (t) => t)), tip = Math.sin(lt * 2.6) * 4 + (lt > dg ? Math.sin(lt * 15) * 3 : 0) + sag * 9, Y = slope(X);
  c.layer(1, () => {
    // the rope, fraying behind him
    const rp: P[] = Array.from({ length: 15 }, (_, i) => { const x = -100 + i * 92; return [x, slope(x)] as P; }); brush(g, rp, 19, { seed: 1230, taper: [0, 0] }); brush(g, rp, 10, { seed: 1230, taper: [0, 0], col: "#ffcf6a" });
    if (fr > 0) for (let i = 0; i < 9; i++) { if (hash(i * 3) > fr * 1.3) continue; const x = 830 + (hash(i * 5) - 0.5) * 110, y = slope(x), l = 60 + 60 * hash(i), s = i % 2 ? 1 : -1; brush(g, [[x, y], [x + 16 * s, y - l * 0.6], [x + 50 * s + Math.sin(lt * 14 + i) * 9, y - l * 0.5 + 20]], 7, { col: "#ffcf6a", seed: 1240 + i }); }
    if (sag > 0) flat(g, star(830, slope(830), 40, 120, 9, Math.floor(lt * 12)), rgba("#fffbe0", 0.9));
    at(g, X, Y, 1, tip, () => {
      // a dark planet with a sleeping child in its stars
      at(g, 6, -980, 1, tip * 0.6, () => {
        const R = 400; g.save(); g.globalCompositeOperation = "screen"; g.fillStyle = radial(g, 0, 0, R * 0.9, R * 1.5, [[0, rgba("#ff2f7e", 0.7)], [1, rgba("#ff2f7e", 0)]]); g.fillRect(-700, -700, 1400, 1400); g.restore();
        form(g, ellipse(0, 0, R, R, 34), "#1c0f4a", { ink: 13, seed: 1250, in: (q) => { dots(q, [-R, -R, R, R], [-260, 260], [220, -260], 1, 0, "#05031a", 24); for (let i = 0; i < 12; i++) { const a = hash(i * 3) * 6.28, d = 100 + 260 * hash(i * 7), r = 16 + 44 * hash(i * 9); brush(q, ellipse(Math.cos(a) * d, Math.sin(a) * d, r, r * 0.8, 12), 6, { closed: true, col: "#3a2a8a", seed: i }); } } });
        const k = c.since(c.cue("life") - 0.5, 0.6), lit2 = rgba("#ffe9b0", 0.35 + 0.65 * k);
        const hd = ellipse(-50, -120, 128, 122, 9, 0.2), bk: P[] = [[60, -60], [150, 10], [186, 110], [150, 210], [50, 256], [-60, 240]], leg: P[] = [[-60, 240], [-150, 196], [-170, 120], [-100, 88], [-30, 130], [10, 190]], ar: P[] = [[40, 20], [-30, 70], [-110, 56], [-128, 6]], B: P[] = [...hd, ...bk, ...leg.slice(1, 5), ...ar.slice(0, 3)];
        const ln = (p: P[], w = 8, cl = false) => brush(g, p, w, { closed: cl, col: lit2, seed: 1260, round: 1, taper: cl ? undefined : [0.05, 0.05] }); ln(hd, 8, true); ln(bk); ln(leg); ln(ar); ln([[-118, -118], [-98, -104], [-76, -114]], 8); ln([[-34, -112], [-14, -100], [6, -110]], 8); ln([[-80, -62], [-62, -54], [-44, -62]], 7); ln([[76, -130], [92, -112], [80, -92]], 7); B.forEach(([a, b], i) => { const r = (9 + 9 * hash(i)) * (0.75 + 0.35 * Math.sin(lt * 5 + i * 2)); flat(g, [[a, b - r * 2], [a + r * 0.4, b - r * 0.4], [a + r * 2, b], [a + r * 0.4, b + r * 0.4], [a, b + r * 2], [a - r * 0.4, b + r * 0.4], [a - r * 2, b], [a - r * 0.4, b - r * 0.4]], rgba("#fffbe8", 0.5 + 0.5 * k)); });
        brush(g, ellipse(0, 0, R - 16, R - 16, 30).slice(20, 29), 16, { col: "#ff7fb0", seed: 1252 });
      });
      const w = walk(c.on(8) * 0.8, 1, 0.42);
      at(g, 0, -278 - w.bob, 0.52, 0, () => figure(g, ADAM, { face: { turn: 0.6, nod: 1.2, open: 0.9, look: [0.2, 0.9], brow: [1.1, -0.3], mouth: 0.3, teeth: true, curve: -0.6, sweat: 1 }, dir: 1, width: 0.85, lean: 9, legL: w.legL, legR: w.legR, armL: [-120, -172], armR: [120, 172], hL: "cup", hR: "cup", frontArm: "both", headY: 40, headX: 16, ink: 5 }));
    });
  });
};

/* S25  And his wife shall not be responsible or held in contempt. */
export const S25: Draw = (c) => {
  const { g, lt } = c, t6 = c.on(8), rs = c.cue("responsible"), cn = c.cue("contempt"), land = 0.55; c.post.ca = 1.2; c.post.vig = 0; D.boil = 0.7;
  c.cam.z = lerp(1.0, 1.1, tw(c.rt, 0, 2.6)); c.cam.y = lerp(0, -30, c.ru);
  c.layer(0.4, () => { fillAll(g, "#4fe0d8"); dots(g, [0, 0, W, H], [0, H], [0, 0], 0.7, 0, "#19b0c8", 24); const f = Math.floor(t6 * 5); for (let i = 0; i < 26; i++) { const x = hash(i * 3) * (W + 200) - 100, y = hash(i * 5) * H, r = 60 + 70 * hash(i * 7); const p = Array.from({ length: 7 }, (_, k) => [x + Math.cos(k * 0.9) * r * (0.8 + 0.4 * hash(k + i + f)), y + Math.sin(k * 0.9) * r * 0.5 * (0.8 + 0.4 * hash(k * 3 + i + f))] as P); brush(g, p, 10, { closed: true, col: "#d8fffa", seed: i, wob: 0.6 }); } });
  const dr = Math.sin(lt * 1.3) * 14, rt = Math.sin(lt * 1.1) * 3;
  light({ rimA: "#fff8c0", rimB: "#ff9ac0", shade: "#4a2a8a", dot: 11, deep: 0.45 });
  const sip = tw(lt, 1.7, 2.05), flick = tw(lt, rs - 0.05, rs + 0.12, ease.out) * (1 - tw(lt, rs + 0.3, rs + 0.6));
  const W2: Look = { ...WIFE, glasses: undefined };
  c.layer(1, () => at(g, 540 + dr, 1010, 1, rt, () => {
    flat(g, ellipse(24, 130, 520, 330, 28), rgba("#0a6a8a", 0.45), 1);
    const ring = (front: boolean) => { const o = ellipse(0, 70, 500, 300, 40), i = ellipse(0, 20, 290, 130, 40); g.save(); g.beginPath(); if (front) g.rect(-700, 40, 1400, 600); else g.rect(-700, -500, 1400, 540); g.clip(); const pth = () => { g.beginPath(); o.forEach((p, k) => (k ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]))); g.closePath(); i.forEach((p, k) => (k ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]))); g.closePath(); }; pth(); g.fillStyle = "#ff5f9e"; g.fill("evenodd"); g.save(); pth(); g.clip("evenodd"); for (let k = 0; k < 10; k += 2) { const a = (k / 10) * 6.283 + 0.2, b = a + 0.5; flat(g, [[0, 40], [Math.cos(a) * 900, 40 + Math.sin(a) * 600], [Math.cos(b) * 900, 40 + Math.sin(b) * 600]], "#fffaf0"); } dots(g, [-520, -240, 520, 380], [300, 380], [-100, -200], 0.75, 0, "#c81e6a", 15); brush(g, o.map(([a, b]) => [a * 0.88, b * 0.86] as P).slice(22, 32), 24, { col: "#ffffff", seed: 1270 }); g.restore(); brush(g, o, 11, { closed: true, seed: 1271 }); brush(g, i, 9, { closed: true, seed: 1272 }); g.restore(); };
    ring(false);
    clipTo(g, [[-900, -1500], [900, -1500], [900, 40], [286, 40], [250, 100], [0, 146], [-250, 100], [-286, 40], [-900, 40]], 0, () => at(g, 0, -330, 1.36, -5, () => bust(g, W2, { face: { turn: -0.25, nod: -0.5, open: 0, curve: 0.7 + 0.3 * flick, mouth: 0 }, tilt: -5 + Math.sin(lt * 1.9) * 2, ink: 7 })));
    // big sunglasses
    at(g, -8, -330, 1.36, -10 + Math.sin(lt * 1.9) * 2, () => { const gl = lerp(0, 1, tw(lt, 0.9, 1.5)); for (const s of [-1, 1]) { const x = -4 + s * 41; form(g, [[x - 37, -30], [x + 37, -30], [x + 34, 14], [x, 27], [x - 34, 14]], "#2a1040", { ink: 7, round: 0.7, seed: 1280, in: (q) => { q.fillStyle = linear(q, 0, -30, 0, 27, [[0, "#5b2bd0"], [1, "#ff5f9e"]]); q.fillRect(-120, -40, 240, 80); flat(q, [[x - 40 + gl * 50, 30], [x - 20 + gl * 50, -34], [x - 6 + gl * 50, -34], [x - 26 + gl * 50, 30]], rgba("#ffffff", 0.75)); } }); } brush(g, [[-12, -18], [4, -18]], 9, { seed: 1281, taper: [0, 0] }); });
    ring(true);
    // feet up on the ring
    for (const s of [0, 1]) at(g, 150 + s * 104, 262 + Math.sin(lt * 5 + s * 2) * 6, 1, 14 + s * 9, () => { union(g, [tube([[-60, -260], [-10, -60]], [104, 74]), curve([[-40, -80], [36, -80], [54, 10], [40, 74], [-4, 84], [-40, 60], [-46, 0]], true, 1), ...[0, 1, 2, 3, 4].map((k) => ellipse(-34 + k * 19, 76 - k * 5 - (k ? 0 : -6), k ? 11 : 16, k ? 15 : 20, 10))], WIFE.skin, 8, (q) => dots(q, [-120, -260, 80, 110], [60, 60], [-40, -60], 0.7, 0, "#4a1a4a", 12)); for (let k = 0; k < 5; k++) flat(g, ellipse(-34 + k * 19, 84 - k * 5 + (k ? 0 : 6), k ? 6 : 10, k ? 7 : 9), "#ff2f6a", 1); });
    // her other arm rests on the ring; one flick is all the law gets
    reach(g, { ...WIFE, outfit: "tank" }, [-196, -30], [-330, 90], [lerp(-250, -330, flick), lerp(196, 230, flick)], "relax", { back: true, w: 88, nails: "#ff2f6a", hs: 1.15, rot: lerp(-20, 62, flick) });
    // the drink
    reach(g, { ...WIFE, outfit: "tank" }, [220, 20], [400, 60], [lerp(366, 318, sip), lerp(-120, -170, sip)], "fist", { back: true, flip: true, w: 88, nails: "#ff2f6a", hs: 1.2 });
    at(g, lerp(380, 306, sip), lerp(-240, -270, sip), 1.15, lerp(4, -12, sip), () => { form(g, [[-70, -120], [70, -120], [40, 40], [-40, 40]], "#ffcf2a", { ink: 8, round: 0.05, seed: 1290, in: (q) => { q.fillStyle = linear(q, 0, -120, 0, 40, [[0, "#ffe07a"], [1, "#ff5a5a"]]); q.fillRect(-90, -90, 180, 140); flat(q, rect(-90, -130, 180, 34), "#ffffff"); } }); brush(g, [[10, -40], [34, -210], [70, -220]], 12, { col: "#ff2f7e", seed: 1291, taper: [0, 0], round: 0.2 }); form(g, ellipse(-66, -124, 34, 34), "#ff8a1c", { ink: 6, seed: 1292 }); brush(g, [[-58, -150], [-58, -250]], 7, { seed: 1293, taper: [0, 0] }); form(g, [[-140, -230], [-58, -290], [24, -230]], "#22c8e0", { ink: 7, round: 0.3, seed: 1294 }); });
  }));
  // the summons
  const fall = tw(lt, 0.18, land, ease.in), gone = tw(lt, rs + 0.05, rs + 0.75, ease.out);
  if (lt > 0.18) c.layer(1, () => { const x = lerp(150, 210, fall) - gone * 700, y = lerp(-300, 1300, fall) + gone * 240, r = lerp(-60, 9, fall) - gone * 260; if (lt >= land) for (let i = 0; i < 2; i++) { const q = clamp((lt - land) / 0.9 - i * 0.2); if (q > 0 && q < 1) brush(g, ellipse(210, 1310, 120 + 190 * q, 50 + 80 * q, 20), 9 * (1 - q), { closed: true, col: "#ffffff", seed: 1300 }); } at(g, x, y + Math.sin(lt * 3) * 5, 1, r, () => { form(g, rect(-120, -150, 240, 300), "#fffaf0", { ink: 8, round: 0.02, seed: 1301 }); lettering(g, "COURT", 0, -96, 62, { font: "Anton", col: C.red, edgeW: 0, drop: [0, 0], plate: null }); for (let i = 0; i < 5; i++) brush(g, [[-88, -34 + i * 32], [88 - 60 * hash(i), -34 + i * 32]], 7, { seed: 1302 + i, taper: [0, 0] }); }); });
};

/* S26  And at this part, a chill to my spine was sent */
export const S26: Draw = (c) => {
  const { g, lt, rt } = c, ch = 0.3, en = c.cue("sent") + 0.05, k = clamp((lt - ch) / (en - ch)), shv = (lt > ch ? 1 : 0) * Math.sin(lt * 44) * (3 + 5 * k);
  c.post.ca = 4 + 8 * k; c.post.slip = 4 * k + 14 * c.hit("sent", 0.3); c.cam.y = lerp(260, -230, tw(rt, 0.2, 2.3)); c.cam.z = lerp(1.12, 1.0, c.ru);
  c.layer(0.3, () => { fillAll(g, mix("#3a1a6a", "#04163a", k)); dots(g, [0, 0, W, H], [0, H], [0, 0], 0.85, 0.05, mix("#1a0a3a", "#0a4a8a", k), 24); });
  c.layer(1, () => { g.save(); g.translate(shv, 0);
    const skin = mix("#8a4a6a", "#2a5a9a", k), B: P[] = [[430, 420], [640, 420], [660, 560], [900, 640], [1010, 800], [1040, 1200], [930, 1500], [900, 2300], [180, 2300], [150, 1500], [40, 1200], [70, 800], [180, 640], [420, 560]];
    form(g, B, skin, { ink: 12, round: 0.6, seed: 1310, in: (q) => { dots(q, [0, 400, W, 2300], [0, 0], [560, 0], 0.95, 0, "#0a0a2a", 20); for (const s of [-1, 1]) { brush(q, [[540 + s * 130, 1130], [540 + s * 230, 1140], [540 + s * 330, 1010], [540 + s * 350, 860]], 15, { seed: 1311, taper: [0.4, 0.5] }); brush(q, [[540 + s * 120, 760], [540 + s * 150, 900], [540 + s * 130, 1040]], 9, { seed: 1309, taper: [0.5, 0.5] }); hatch(q, 540 + s * 270, 1090, 90, 60, 6, 18, 5, INK, 3); brush(q, (s < 0 ? [[430, 420], [420, 560], [180, 640], [70, 800], [40, 1200]] : [[640, 420], [660, 560], [900, 640], [1010, 800], [1040, 1200]]) as P[], 26, { col: s < 0 ? "#22e6ff" : "#ff2f92", seed: 1312 }); } } });
    form(g, ellipse(540, 210, 200, 236, 20), skin, { ink: 11, seed: 1313 }); for (const s of [-1, 1]) form(g, ellipse(540 + s * 206, 240, 30, 52), skin, { ink: 9, seed: 1314 }); // the back of his head
    form(g, [[352, 200], [322, 60], [346, -90], [470, -190], [680, -190], [772, -80], [762, 70], [728, 200], [690, 290], [640, 350], [600, 330], [540, 366], [480, 330], [440, 350], [392, 290]], ADAM.hair, { ink: 11, round: 0.8, seed: 1315, in: (q) => { dots(q, [320, -180, 770, 400], [700, -160], [420, 200], 0.65, 0, ADAM.hairHi, 14); for (let i = 0; i < 5; i++) brush(q, [[400 + i * 70, 330], [410 + i * 66, 100], [470 + i * 40, -110]], 9, { col: ADAM.hairHi, seed: 1316 + i }); } });
    for (let i = 0; i < 15; i++) { const y = 1720 - i * 88, on = clamp(k * 17 - i), s = 1 - i * 0.022; if (on <= 0) { brush(g, [[540 - 26, y], [540 + 26, y]], 7, { seed: 1330 + i, col: rgba("#0a0a2a", 0.8) }); continue; }
      g.save(); g.globalCompositeOperation = "screen"; g.fillStyle = radial(g, 540, y, 10, 230, [[0, rgba("#7af0ff", 0.55 * on)], [1, rgba("#7af0ff", 0)]]); g.fillRect(300, y - 240, 480, 480); g.restore();
      at(g, 540, y, s * (0.7 + 0.3 * on) * (1 + 0.35 * Math.max(0, 1 - Math.abs(k * 17 - i - 1))), 0, () => { form(g, [[-30, -34], [30, -34], [44, -8], [104, -26], [110, 2], [44, 18], [26, 38], [-26, 38], [-44, 18], [-110, 2], [-104, -26], [-44, -8]], "#e8fbff", { ink: 8, seed: 1350 + i, round: 0.5, in: (q) => dots(q, [-110, -40, 110, 44], [60, 40], [-30, -30], 0.7, 0, "#2a8ad8", 11) }); });
      for (const d of [-1, 1]) brush(g, [[540 + d * 120, y], [540 + d * (120 + 70 * on), y - 20 - 20 * hash(i)], [540 + d * (120 + 150 * on * (0.5 + hash(i * 3))), y - 70 * hash(i * 7)]], 9, { col: "#aef6ff", seed: 1370 + i, round: 0, taper: [0, 0.7] });
    }
    if (k > 0.05) krackle(g, [[540, 1760], [540, 1760 - k * 1330]], 250, Math.floor(90 * k), 24, "#d8fbff", 3 + Math.floor(lt * 8));
    g.restore(); });
};

/* S27  when they chose castration as punishment. */
export const S27: Draw = (c) => {
  const { g, lt } = c, ch = c.cue("chose"), ca = c.cue("castration"), cut1 = ca - 0.12, snip = ca + 0.5, pu = c.cue("punishment");
  if (lt < cut1) {
    c.cam.z = lerp(1, 1.08, lt / cut1); c.post.slip = 8 * c.hit("chose", 0.2);
    c.layer(0.4, () => { fillAll(g, linear(g, 0, 0, 0, H, [[0, "#3a0630"], [1, "#d8102e"]])); dots(g, [0, 0, W, H], [0, 0], [0, H], 0.9, 0.1, "#1a0420", 22); });
    light({ rimA: "#ffcf6a", rimB: "#ff5f9e", shade: "#5a1060" });
    c.layer(1, () => { for (let r = 0; r < 3; r++) for (let i = 0; i < 4; i++) { const k = r * 4 + i, d = JURY[k], a = c.since(0.05 + hash(k) * 0.36, 0.2, ease.back), x = 160 + i * 260 + (r % 2 ? -60 : 20), y = 560 + r * 400; const s = 1.5 + r * 0.14; at(g, x, y + 900 * (1 - a), s, (hash(k * 3) - 0.5) * 16, () => hand(g, d.skin, r === 1 && i === 2 ? "point" : "open", { sleeve: d.top, nails: undefined, back: false, flip: k % 2 === 0, sl: 1200, ink: 8, spread: 0.8 })); } });
    c.layer(1.15, () => juryBox(g, 1700));
    return;
  }
  const cl = tw(lt, snip - 0.13, snip, ease.in), af = lt - snip, op = lerp(23, 1.5, cl) + (af > 0 ? 9 * Math.sin(Math.PI * clamp((af - 0.35) / 0.8)) : 0);
  c.cam.z = 1 + 0.14 * c.hit(snip, 0.35) + 0.04 * c.ru; c.post.slip = 24 * c.hit(snip, 0.3); c.post.glitch = 0.4 * c.hit(snip, 0.14); c.cam.y = lerp(0, 90, tw(lt, snip + 0.1, pu + 0.3));
  const imp = af >= -1e-6 && af < 0.12;
  if (imp) impact(g, 540, 760, "#fffaf0", C.red, 21); else c.layer(0.3, () => { fillAll(g, "#0fb5c9"); dots(g, [0, 0, W, H], [0, H], [0, 0], 0.9, 0, "#1a3a9a", 24); burst(g, 540, 760, 420, 2200, 32, rgba("#fff2d8", af > 0 ? 0.9 : 0.5), 5 + Math.floor(lt * 6), 0.5, 0.4); });
  c.layer(1, () => {
    // twig and stem
    brush(g, [[-60, 300], [260, 360], [560, 330]], 34, { seed: 1380, taper: [0, 0.2] }); brush(g, [[-60, 300], [260, 360], [560, 330]], 20, { seed: 1380, taper: [0, 0.2], col: "#7a4a2a" }); form(g, [[430, 350], [560, 220], [700, 200], [640, 310], [540, 372]], "#2fa060", { ink: 8, seed: 1381, in: (q) => { dots(q, [420, 190, 710, 380], [660, 360], [500, 240], 0.8, 0, "#0f4a3a", 13); brush(q, [[430, 352], [690, 206]], 7, { seed: 1382 }); } });
    const stem = (a: P[]) => { brush(g, a, 20, { seed: 1383, taper: [0, 0] }); brush(g, a, 10, { seed: 1383, taper: [0, 0], col: "#5ac06a" }); }; stem([[520, 350], [548, 540], [540, 740 - (af > 0 ? 14 : 0)]]);
    const f = Math.max(0, af), g0 = 2500, floor = 0.0; void floor; const fallY = f > 0 ? 0.5 * g0 * f * f : 0; const land = 1560 - 1080, y = Math.min(fallY, land), bn = fallY > land ? Math.abs(Math.sin((f - Math.sqrt((2 * land) / g0)) * 9)) * 120 * Math.exp(-(f - 0.62) * 4) : 0;
    at(g, 540, 760 + y - bn, 1, (f > 0 ? Math.sin(f * 7) * 9 : Math.sin(lt * 5) * 3), () => { const sp = f > 0 ? 1 + 0.12 * clamp(f * 3) : 1; stem([[0, -20], [-60 * sp, 120], [-112 * sp, 236]]); stem([[0, -20], [70 * sp, 130], [118 * sp, 250]]); for (const [X, Y, s] of [[-116 * sp, 330, 1], [122 * sp, 346, 2]] as [number, number, number][]) form(g, [[X, Y - 96], [X + 56, Y - 116], [X + 116, Y - 40], [X + 86, Y + 74], [X, Y + 104], [X - 86, Y + 74], [X - 116, Y - 40], [X - 56, Y - 116]], C.red, { ink: 11, seed: 1390 + s, in: (q) => { dots(q, [X - 120, Y - 120, X + 120, Y + 110], [X + 70, Y + 100], [X - 40, Y - 60], 0.95, 0, "#5a0628", 14); flat(q, ellipse(X - 48, Y - 40, 18, 32), "#ffd0d8", 1); } });
      if (!f) { const w = Math.sin(lt * 34) * 5; for (const d of [-1, 1]) brush(g, [[d * 270 + w, 260], [d * 290 + w, 330], [d * 270 + w, 400]], 9, { seed: 1394 }); } });
    // the shears of the law
    at(g, lerp(1180, 548, tw(lt, cut1, snip - 0.1, ease.out)), 752, 1, 0, () => { for (const s of [-1, 1]) at(g, 210, 0, 1, s * op, () => {
      form(g, [[60, s * 22], [-20, s * 34], [-330, s * 20], [-400, s * 2], [-330, s * -8], [60, s * -18]], "#dfe8ff", { ink: 11, round: 0.2, seed: 1400 + s, in: (q) => { dots(q, [-410, -40, 70, 40], [0, s * 34], [0, s * -10], 0.8, 0, "#5a6aa8", 12); brush(q, [[-360, s * 0], [40, s * -4]], 7, { col: "#ffffff", seed: 1402 }); } });
      brush(g, [[40, 0], [240, s * -70], [420, s * -150]], 62, { seed: 1403, taper: [0, 0] }); brush(g, [[40, 0], [240, s * -70], [420, s * -150]], 44, { seed: 1403, taper: [0, 0], col: C.gold }); brush(g, ellipse(560, s * -210, 160, 104, 18), 56, { closed: true, seed: 1404 }); brush(g, ellipse(560, s * -210, 160, 104, 18), 38, { closed: true, seed: 1404, col: C.gold });
    }); form(g, ellipse(210, 0, 32, 32), "#8f9cc0", { ink: 9, seed: 1405 }); });
    form(g, [[-200, 1980], [W + 200, 1950], [W + 200, 2500], [-200, 2500]], "#241433", { ink: 9, round: 0, seed: 1406 });
    if (af > 0.02 && af < 0.55) lettering(g, "SNIP!", 300, 1000 - af * 60, 300, { rot: -9, col: "#ffe03a", edgeW: 34, drop: [16, 20] });
  });
};

/* S28  If he can't raise a child or can't close his legs, */
export const S28: Draw = (c) => {
  const { g, lt } = c, or = c.cue("or") - 0.05, sh1 = c.cue("legs") + 0.02, shut = tw(lt, sh1 - 0.12, sh1, ease.in), rk = Math.sin(lt * 9) * 7; fillAll(g, C.paper);
  const A: P[] = [[34, 34], [1046, 34], [1046, 760], [34, 1030]], B: P[] = [[34, 1068], [1046, 798], [1046, 1886], [34, 1886]];
  const full = lt < or; panel(g, full ? [[34, 34], [1046, 34], [1046, 1886], [34, 1886]] : A, () => {
    fillAll(g, "#ff8a3a"); if (full) { g.translate(-190, 330); g.scale(1.36, 1.36); } dots(g, [-200, -300, W + 300, 1300], [0, 1000], [W, 0], 0.8, 0, "#c81e6a", 20); burst(g, 640, 520, 260, 1500, 26, "#ffcf2a", 3 + Math.floor(lt * 8), 0.6);
    light({ rimA: "#fff2a0", rimB: "#22e6ff" });
    at(g, 360, 420, 1.55, -5 + rk * 0.3, () => bust(g, { ...ADAM, style: "quiff" }, { face: { turn: 0.7, open: 1.2, look: [0.5, 0.6], brow: [1.3, -0.4, 1], mouth: 0.4 + 0.2 * Math.sin(lt * 12), teeth: true, curve: -0.5, sweat: 1 }, ink: 8 }));
    at(g, 730, 520, 2.0, rk, () => baby(g, "#e8a884", "#9adcff", false, 8, 1 + 0.35 * Math.sin(lt * 20)));
    at(g, 0, 0, 1, 0, () => { reach(g, ADAM, [626, 866], [800, 1030], [900, 760], "relax", { join: [420, 1010], w: 136, hs: 1.55, ink: 8, rot: -78, flip: true, back: true }); });
    for (let i = 0; i < 12; i++) { const u = (lt * 1.7 + hash(i * 3)) % 1, s = i % 2 ? 1 : -1, x = 730 + s * (110 + u * 210), y = 420 - Math.sin(u * 3.1) * 110 + u * 90; form(g, [[x, y - 20], [x + 10, y + 2], [x, y + 13], [x - 10, y + 2]], "#c9f6ff", { ink: 4, seed: i, round: 0.9 }); }
    [-128, -96, -64].forEach((a, i) => { const q = (a * Math.PI) / 180, r0 = 262, r1 = 350 + 26 * Math.sin(lt * 20 + i), v = (r: number, d: number): P => [736 + Math.cos(q + d) * r, 428 + Math.sin(q + d) * r]; form(g, [v(r0, -0.045), v(r1, -0.09), v(r1, 0.09), v(r0, 0.045)], C.paper, { ink: 6, round: 0.1, seed: 1410 + i }); }); // the wail
  }, { gut: 22, ink: 9 });
  const b = slam((lt - or) / 0.24);
  if (lt >= or) { c.post.slip = 12 * c.hit(or + 0.08, 0.2) + 20 * c.hit(sh1, 0.3); g.save(); g.translate(1100 * b, 0); panel(g, B, () => {
    fillAll(g, "#5b2bd0"); dots(g, [0, 780, W, H], [0, H], [W, 800], 0.85, 0, "#1a0a4a", 22); if (lt > sh1) burst(g, 540, 1420, 150, 1500, 30, "#ffe03a", 9, 0.7);
    const op = lerp(1, 0.06, shut), kx = 90 + 300 * op, y0 = 1230; form(g, rect(120, 1130, 840, 90), "#8a4a22", { ink: 9, round: 0.05, seed: 1420 }); // bench
    light({ rimA: "#22e6ff", rimB: "#ff2f92" });
    for (const s of [-1, 1]) { const K: P = [540 + s * kx, 1470 - 40 * op], F: P = [540 + s * (80 + 250 * op), 1810], T = tube([[540 + s * 66, y0], K, F], [170, 156, 120, 116, 84], 0.25); union(g, [T], sh("#3a4a9a"), 11, (q) => { trace(q, T.map(([p, v]) => [p + 34, v - 10] as P)); q.fillStyle = "#4a5cb8"; q.fill(); dots(q, [100, 1200, 980, 1860], [K[0] - 40, 0], [K[0] + 50, 0], 0.7, 0, sh("#3a4a9a"), 15); }); brush(g, [[K[0] - 44, K[1] - 20], [K[0], K[1] + 8], [K[0] + 40, K[1] - 26]], 8, { seed: 1422 }); form(g, [[F[0] - 50, F[1] - 6], [F[0] + 50, F[1] - 6], [F[0] + s * 30 + 62, F[1] + 60], [F[0] + s * 30 - 62, F[1] + 60]], "#f4f1ff", { ink: 9, round: 0.5, seed: 1424 }); }
    form(g, [[388, 700], [692, 700], [704, 1100], [700, 1250], [380, 1250], [376, 1100]], ADAM.top, { ink: 10, round: 0.2, seed: 1425, in: (q) => dots(q, [370, 690, 710, 1260], [400, 0], [620, 0], 0.8, 0, "#8a4a10", 13) });
    const j = lt < sh1 ? Math.sin(lt * 11) * 14 : 0; at(g, 940 + j, 1010, 1.75, lerp(-150, -140, shut), () => hand(g, JUDGE.skin, "point", { sleeve: "#1d1428", back: true, nails: "#c4122f", sl: 900, ink: 9 }));
  }, { gut: 22, ink: 9 }); g.restore(); }
};

/* S29  then his right to create is forfeit, she said. */
export const S29: Draw = (c) => {
  const { g, lt } = c, t1 = c.cue("create") - 0.28, st = c.cue("forfeit") + 0.05, t2 = c.cue("she") - 0.1;
  if (lt < t1 || lt >= t2) {
    const end = lt >= t2; c.cam.z = end ? lerp(1.28, 1.42, (lt - t2) / (c.dur - t2)) : lerp(1.0, 1.06, lt / t1); c.cam.y = end ? -120 : 0;
    c.layer(0.5, () => { plate(c, "court29", -200, -200, W + 400, H + 400, (q) => courtWall(q, -200, -200, W + 400, H + 400)); });
    light({ rimA: "#ffcf6a", rimB: "#ff2f92", shade: "#4a0a4a" });
    c.layer(1, () => at(g, 540, 760, 1.72, 0, () => bust(g, JUDGE, { face: { turn: end ? 0.05 : 0.25, nod: end ? 0.2 : 0.9, open: (end ? 0.7 : 0.8) * blink(lt, 5), look: [0, end ? 0 : 0.8 * (1 - c.since("right", 0.2))], brow: [-0.7, 0.6], mouth: end ? 0 : c.talk() * 0.8, curve: end ? 0.5 : -0.1, squint: 0.3 }, ink: 8, arms: (q) => { if (end) return; form(q, [[-150, 356], [150, 356], [156, 760], [-156, 760]], "#fff2d8", { ink: 7, round: 0.02, seed: 1430, in: (z) => { dots(z, [-160, 340, 160, 760], [-160, 760], [120, 420], 0.8, 0, "#d8b080", 12); lettering(z, "VERDICT", 0, 478, 76, { font: "Anton", col: INK, edgeW: 0, drop: [0, 0], plate: null }); for (let k = 0; k < 6; k++) brush(z, [[-112, 548 + k * 34], [112 - 70 * hash(k * 3), 520 + k * 34]], 8, { seed: 1433 + k, taper: [0, 0], col: "#5a4a52" }); } });
      form(q, [[-172, 326], [172, 326], [172, 372], [-172, 372]], "#e8d0a0", { ink: 7, round: 0.25, seed: 1431, in: (z) => dots(z, [-180, 320, 180, 376], [0, 372], [0, 336], 0.7, 0, "#9a6a3a", 9) }); for (const e of [-1, 1]) form(q, ellipse(e * 178, 349, 13, 25), "#c89a5a", { ink: 6, seed: 1432 });
      for (const s of [-1, 1]) reach(q, JUDGE, [s * 190, 260], [s * 300, 520], [s * 206, 420], "fist", { flip: s > 0, back: true, w: 84, nails: "#c4122f", rot: s * -30 }); } })));
    return;
  }
  const dead = lt >= st, fade = clamp((lt - st) / 0.5), sc = dead ? 1 : lerp(3.2, 1, tw(lt, st - 0.17, st, ease.in)); c.post.slip = 24 * c.hit(st, 0.3); c.cam.z = lerp(1, 1.06, (lt - t1) / 1.4) + 0.1 * c.hit(st, 0.3); c.post.sat = 1 - 0.0 * fade;
  c.layer(0.4, () => { fillAll(g, mix("#1f5a4a", "#2a2432", fade)); dots(g, [0, 0, W, H], [540, 700], [540, H + 300], 0, 1, mix("#0a2a2a", "#120c1f", fade), 24); g.save(); g.globalCompositeOperation = "screen"; g.fillStyle = radial(g, 540, 760, 60, 900, [[0, rgba("#ffcf4a", 0.8 * (1 - fade))], [1, rgba("#ffcf4a", 0)]]); g.fillRect(-300, -300, W + 600, H + 600); g.restore(); });
  c.layer(1, () => {
    const gold = mix("#ffcf2a", "#5a5262", fade), br = (p: P[], w: number, s: number, k: number) => brush(g, p, k ? w : w + 15, { seed: s, taper: [0, 0.5], col: k ? gold : INK }); const T: P[][] = []; for (let i = 0; i < 12; i++) { const s = i % 2 ? 1 : -1, y = 1300 - i * 62, l = 420 - i * 22; T.push([[536, y], [540 + s * l * 0.5, y - 130], [540 + s * l, y - 190 - 40 * hash(i)]]); } for (const k of [0, 1]) { br([[540, 1980], [516, 1500], [552, 1100], [530, 700]], 92, 1440, k); T.forEach((b, i) => br(b, 40 - i * 1.6, 1441 + i, k)); }
    const grow = tw(lt, t1, st - 0.1, ease.out); T.forEach((b, i) => { for (let k = 0; k < 7; k++) { const u = 0.35 + k * 0.1, p = curve(b, false, 1, 10), q = p[Math.min(p.length - 1, Math.floor(u * p.length))], h = hash(i * 7 + k), dl = dead ? clamp((lt - st) * 2.4 - h * 0.5) : 0, x = q[0] + (h - 0.5) * 90 + dl * 90 * (hash(k + i) - 0.5), y = q[1] - 40 + (hash(i + k * 3) - 0.5) * 80 + dl * dl * 1300, r = (24 + 16 * h) * clamp(grow * 2 - h); if (r < 2) continue; at(g, x, y, 1, h * 360 + dl * 400 + Math.sin(lt * 3 + k) * 6, () => form(g, [[0, -r * 1.5], [r * 0.8, -r * 0.2], [0, r], [-r * 0.8, -r * 0.2]], mix(["#ffcf2a", "#fff2a0", "#ff9a3a", "#8ae07a"][(i + k) % 4], "#6a6474", clamp(fade * 1.6)), { ink: 5, seed: 1460 + k, round: 0.9 })); } });
    if (lt > st - 0.17) at(g, 540, 900, sc, -11, () => { g.save(); g.globalAlpha = dead ? 1 : 0.7; flat(g, rect(-470, -165, 940, 330), rgba("#fff2d8", dead ? 0.95 : 0)); brush(g, rect(-470, -165, 940, 330), 30, { closed: true, round: 0, col: C.red, seed: 1470, wob: 0.35 }); lettering(g, "FORFEIT", 0, 12, 290, { font: "Anton", col: C.red, edgeW: 0, drop: [0, 0], plate: null, sx: 0.98 }); g.restore(); });
  });
};
void mouth; void splat; void noise1; void BROS; void bust; void withLight;
