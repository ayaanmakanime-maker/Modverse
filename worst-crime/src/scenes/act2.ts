/** Act 2: the verse, the court, the verdict, the law (S10-S19). */
import type { Draw } from "./base";
import { light, plate } from "./base";
import { type G, type P, W, H, D, INK, at, brush, form, flat, trace, dots, tone, hatch, burst, rect, ellipse, linear, radial, fillAll, lettering, mix, rgba, clipTo, krackle, star, curve } from "../draw/ink";
import { bust, head, eye, mouth, withLight, L, type Look, type Face } from "../draw/people";
import { figure, hand, walk, baby, reach, union } from "../draw/figure";
import { ADAM, BROS, JURY, JUDGE, LAW } from "../draw/cast";
import { C, blink, panel, slam, city, beam, courtWall, garland, chandelier, gavel, impact, NIGHT } from "./sets";
import { clamp, ease, hash, lerp, noise1, tw } from "../utilities/math";
import { loud } from "../config";

/* S10  A man must provide, that's 5:8-10.  (engraving; only his hoodie keeps its colour) */
export const S10: Draw = (c) => {
  const { g, lt } = c, sep = "#efe0bd", ik = "#2c1a14"; D.ink = ik; c.post.ca = 0.6; c.post.vig = 0.2; c.post.paper = 1.3;
  const st = lt * 1.02, step = Math.floor(st), f = st - step, climb = step + tw(f, 0.35, 0.95, ease.inOut);
  c.cam.x = lerp(-250, 320, c.ru); c.cam.y = lerp(20, -330, c.ru); c.cam.z = lerp(1.1, 1.0, c.ru);
  c.layer(0, () => fillAll(g, sep));
  c.layer(0.15, () => plate(c, "sky10", -300, -500, W + 800, H + 900, (q) => { for (let i = 0; i < 6; i++) { const X = -140 + i * 270, Y = 40 + (i % 2) * 230 + hash(i * 3) * 90, k = 0.8 + 0.5 * hash(i * 5); union(q, [ellipse(X, Y, 76 * k, 62 * k), ellipse(X - 86 * k, Y + 30 * k, 60 * k, 46 * k), ellipse(X + 88 * k, Y + 26 * k, 66 * k, 50 * k), ellipse(X + 30 * k, Y + 36 * k, 90 * k, 46 * k)], "#f7ebcd", 5, (z) => { for (let h = 0; h < 7; h++) brush(z, [[X - 150 * k + h * 26 * k, Y + (74 - h * 11) * k], [X + 170 * k, Y + (72 - h * 11) * k]], 4 - h * 0.4, { col: ik, seed: i * 9 + h, boil: 0, taper: [0.7, 0] }); }); } for (let i = 0; i < 40; i++) { const a = -2.9 + i * 0.07; brush(q, [[1000 + Math.cos(a) * 200, 60 - Math.sin(a) * -200], [1000 + Math.cos(a) * 1500, 60 - Math.sin(a) * -1500]], 3.4, { col: rgba(ik, 0.35), seed: i, boil: 0 }); } }));
  // stone tablets as stairs; each one is a verse
  c.layer(1, () => {
    for (let i = -2; i < 9; i++) {
      const X = -40 + i * 250, Y = 1470 - i * 160;
      form(g, [[X, Y], [X + 262, Y - 6], [X + 262, Y + 1500], [X, Y + 1500]], "#e2cfa4", { ink: 8, round: 0, seed: 800 + i, in: (q) => { q.fillStyle = linear(q, X, 0, X + 260, 0, [[0, rgba(ik, 0)], [1, rgba(ik, 0.35)]]); q.fillRect(X, Y, 270, 1500); for (let k = 0; k < 24; k++) brush(q, [[X + 150 + hash(k + i) * 40, Y + 20 + k * 30], [X + 270, Y + 4 + k * 30]], 4, { col: ik, seed: 810 + k, taper: [0.6, 0] }); } });
      form(g, [[X - 14, Y - 26], [X + 272, Y - 32], [X + 272, Y + 14], [X - 14, Y + 18]], "#f6ead0", { ink: 7, round: 0, seed: 830 + i });
    }
  });
  const hi = c.since("five", 0.25, ease.back);
  c.layer(1, () => at(g, 1096, 506, 1, 0, () => { // the great tablet
    form(g, [[-210, 330], [-210, -140], [-160, -240], [0, -290], [160, -240], [210, -140], [210, 330]], "#f0dfb6", { ink: 10, round: 0.25, seed: 840, in: (q) => { for (let k = 0; k < 30; k++) brush(q, [[60 + hash(k) * 60, -260 + k * 20], [230, -276 + k * 20]], 4.5, { col: ik, seed: 841 + k, taper: [0.7, 0] }); for (let k = 0; k < 8; k++) brush(q, [[-160, 70 + k * 30], [100 + 40 * hash(k), 70 + k * 30]], 5, { col: rgba(ik, 0.7), seed: 860 + k, taper: [0.02, 0.05] }); } });
    lettering(g, "5:8", 24, -80, 210, { font: "Anton", col: hi > 0 ? C.red : ik, edgeW: 0, drop: [0, 0], plate: hi > 0 ? [5, -4] : null, sx: 0.9 });
  }));
  // Adam under everything a man must provide
  const X = 170 + climb * 250 - 60, Y = 1470 - climb * 160 - 26, up = Math.sin(Math.PI * tw(f, 0.35, 0.95)), sway = Math.sin(lt * 4.2) * 4;
  light({ key: "#f4e6c6", shade: "#7a5a3a", rimA: null, rimB: null, dot: 0, deep: 0.45 });
  const pal = (s: string) => mix(s, sep, 0.35);
  c.layer(1, () => at(g, X, Y - 420 - up * 24, 0.76, 0, () => figure(g, { ...ADAM, top: "#ffc23c", pants: "#8a7a66", hair: ik, hairHi: "#8a7a66" }, {
    face: { turn: 0.85, brow: [0.9, -0.2], mouth: 0.25, teeth: true, curve: -0.5, squint: 0.4, sweat: 1 }, dir: 1, width: 0.72, lean: 26, legL: [lerp(-8, 58, up), lerp(-20, 4, up)], legR: [lerp(20, -16, up), lerp(-4, -30, up)], armL: [-20, -150], armR: [36, 150], hL: "fist", hR: "fist", headX: 24, headY: 26, frontArm: "L",
    back: (q) => at(q, -30, -470, 1, 16 + sway, () => { // the load
      brush(q, [[-150, 250], [150, 250]], 14, { seed: 870, taper: [0, 0] });
      form(q, rect(-210, 40, 420, 210), pal("#c8a070"), { ink: 8, round: 0.05, seed: 871, in: (z) => { hatch(z, 120, 150, 240, 68, 12, 16, 4, ik, 3); } }); lettering(q, "RENT", -60, 146, 92, { font: "Anton", col: ik, edgeW: 0, drop: [0, 0], plate: null });
      at(q, -60, 40, 1, -sway * 0.6, () => { form(q, rect(-130, -210, 250, 210), "#f6ead0", { ink: 8, round: 0, seed: 872, in: (z) => { hatch(z, 80, -100, 220, 80, 8, 15, 4, ik, 4); flat(z, rect(-90, -120, 60, 60), ik); flat(z, rect(20, -100, 60, 100), ik); } }); form(q, [[-164, -204], [0, -330], [156, -204]], pal("#a86a4a"), { ink: 8, round: 0, seed: 873, in: (z) => hatch(z, 60, -250, 160, 60, 9, 15, 4, ik, 5) }); form(q, rect(60, -330, 34, 80), "#d8c49a", { ink: 7, round: 0, seed: 874 }); });
      at(q, 140, 40, 1, sway, () => { form(q, [[-70, -90], [74, -90], [60, -20], [30, 0], [-40, 0], [-64, -30]], "#e8d6ae", { ink: 7, round: 0.6, seed: 875 }); form(q, [[-70, -90], [-60, -150], [0, -168], [0, -90]], pal("#b8886a"), { ink: 7, round: 0.8, seed: 876 }); for (const e of [-44, 40]) brush(q, ellipse(e, 18, 26, 26, 12), 7, { closed: true, seed: 877 }); });
      at(q, -40, -290, 1, sway * 1.6, () => { form(q, [[-64, 0], [-74, -150], [70, -150], [60, 0]], "#d8b888", { ink: 7, round: 0.1, seed: 878 }); brush(q, [[-40, -150], [-54, -230]], 20, { col: "#c89a5a", seed: 879, taper: [0, 0] }); form(q, ellipse(10, -176, 32, 34), pal("#c8703a"), { ink: 6, seed: 880 }); form(q, rect(34, -230, 26, 90), "#f6ead0", { ink: 6, round: 0.1, seed: 881 }); });
    }),
  })));
  D.ink = INK;
};

/* the jury box, used in S11 and S27 */
export function juryBox(g: G, y: number, on = true) {
  form(g, [[-60, y], [W + 60, y], [W + 60, y + 44], [-60, y + 44]], C.gold, { ink: 8, round: 0, seed: 900, in: (q) => { if (on) dots(q, [-60, y, W + 60, y + 50], [0, y + 50], [0, y], 0.8, 0, "#8a4a10", 11); } });
  form(g, rect(-60, y + 44, W + 120, 500), on ? "#7a1030" : "#9a3a4a", { ink: 8, round: 0, seed: 901, in: (q) => { for (let i = 0; i < 6; i++) { form(q, rect(-20 + i * 190, y + 86, 156, 260), on ? "#96163c" : "#b04a58", { ink: 6, round: 0.04, seed: 902 + i, boil: 0 }); flat(q, ellipse(58 + i * 190, y + 210, 34, 46), C.gold, 1); } if (on) dots(q, [-60, y + 44, W + 60, y + 544], [0, y + 420], [0, y + 60], 0.95, 0, "#2a0620", 20); } });
}
/* S11  It was the prettiest court, an all-female jury, */
export const S11: Draw = (c) => {
  const { g, lt } = c, tn = c.since(c.cue("jury") - 0.12, 0.3), t = tw(c.rt, 0, 1.7, ease.inOut);
  c.cam.y = lerp(-900, 120, t); c.cam.z = lerp(1.0, 1.1, c.ru); c.post.slip = 9 * c.hit("jury", 0.25);
  c.layer(0.45, () => plate(c, "court11", -200, -900, W + 400, H + 1200, (q) => courtWall(q, -200, -900, W + 400, H + 1300)));
  c.layer(0.6, () => { for (const x of [-60, 1140]) beam(g, x, -900, x < 0 ? 66 : 114, 2600, 40, 420, "#ffe0a0", 0.4); });
  c.layer(0.75, () => chandelier(g, 540, -260, 1.5, lt));
  light({ rimA: "#ffcf6a", rimB: "#ff5f9e", shade: "#5a1060" });
  const rows = [[4, 640, 0.86, 0.9], [4, 960, 0.98, 1], [4, 1310, 1.1, 1.1]];
  rows.forEach(([n, y, s, p], r) => c.layer(p, () => {
    for (let i = 0; i < n; i++) { const k = r * 4 + i, d = JURY[k], x = 540 + (i - 1.5) * 272 + (r === 1 ? 24 : -8), a = clamp(tn * 1.5 - i * 0.12), from = i % 2 ? -0.95 : 0.95; at(g, x, y - 6 * Math.sin(lt * 2 + k), s, 0, () => bust(g, d, { face: { turn: lerp(from, 0.02 * (i - 1.5), a), open: blink(lt, k + 20), look: [lerp(from * 0.6, 0, a), 0], brow: [lerp(0.2, -0.7, a), 0.4 * a], curve: lerp(0.8, -0.1, a), mouth: a > 0.5 ? 0 : Math.max(0, 0.45 * noise1(lt * 8 + k * 5, k)), squint: 0.35 * a }, ink: 6, breath: Math.sin(lt * 2.2 + k) * 3 })); }
    if (r < 2) { form(g, rect(-80, y + 250, W + 160, 34), C.gold, { ink: 7, round: 0, seed: 910 + r }); form(g, rect(-80, y + 284, W + 160, 300), "#7a1030", { ink: 7, round: 0, seed: 912 + r }); }
  }));
  c.layer(1.2, () => { juryBox(g, 1640); garland(g, -80, 1664, 420, 70, 4); garland(g, 330, 1664, 420, 70, 14); garland(g, 740, 1664, 420, 70, 24); });
  // falling petals
  for (let i = 0; i < 22; i++) { const s = 0.6 + hash(i * 3.3), y = ((hash(i * 7.1) * 2200 + lt * 330 * s) % 2200) - 150, x = hash(i * 5.3) * W + Math.sin(lt * 2.2 * s + i) * 50; at(g, x, y, 1, lt * 90 * s + i * 40, () => { form(g, [[-14, 0], [-4, -12], [14, -4], [6, 12]], ["#ff9ac0", "#fff2d8", "#ff2f7e"][i % 3], { ink: 3, seed: i }); }); }
};

/* S12  and a lot of us said, that's a stitch-up, surely, */
export const S12: Draw = (c) => {
  const { g, lt } = c, st = c.cue("stitch"), pull = c.since(c.cue("surely") - 0.03, 0.22), n = clamp((lt - (st - 0.55)) / 0.95);
  const gap = lerp(74, 8, pull); c.cam.z = 1 + 0.04 * c.ru; c.post.slip = 12 * c.hit("surely", 0.25);
  fillAll(g, C.paper); dots(g, [0, 0, W, H], [0, H], [0, 0], 0.3, 0, "#d8b890", 16);
  const jag = (y: number, o: number): P[] => Array.from({ length: 15 }, (_, i) => [-60 + i * 86, y + o + (hash(i * 3.7) - 0.5) * 54 + (i - 7) * -8] as P);
  c.layer(1, () => {
    const top = jag(850, -gap), bot = jag(850, gap);
    g.save(); g.translate(0, 0);
    const P1: P[] = [[-60, -60], [W + 60, -60], ...top.slice().reverse()], P2: P[] = [...bot, [W + 60, H + 60], [-60, H + 60]];
    clipTo(g, P1, 0, () => { // the bench, very pleased with itself
      plate(c, "court12", -60, -60, W + 120, 1100, (q) => courtWall(q, -60, -60, W + 120, 1200)); light({ rimA: "#ffcf6a", rimB: "#ff5f9e", shade: "#5a1060" });
      [[JURY[2], 160, 0.9], [JUDGE, 540, 1.12], [LAW[1], 920, 0.9]].forEach(([d, x, s], i) => at(g, x as number, 440 + (i === 1 ? -20 : 40), s as number, i === 0 ? 6 : i === 2 ? -6 : 0, () => bust(g, d as Look, { face: { turn: [0.9, 0.1, -0.9][i], open: 0.62, look: [[0.8, 0, -0.8][i], 0.5], curve: 1, brow: [-0.5, 0.6], squint: 0.4 }, ink: 6 })));
    });
    clipTo(g, P2, 0, () => {
      fillAll(g, "#1c2a7a"); dots(g, [0, 850, W, H], [0, H], [0, 850], 0.8, 0, "#0f1440", 20);
      light({ rimA: "#22e6ff", rimB: "#ff2f92" });
      const mm = (i: number) => Math.max(0, (i === 1 ? 0.75 : 0.45) * noise1(lt * 8 + i * 11, i) + 0.1);
      [[BROS[2], 170, 1240, 1.4, 0.95, 5], [BROS[0], 910, 1240, 1.4, -0.95, -5], [BROS[1], 540, 1370, 1.62, 0.5, 2]].forEach(([d, x, y, s, t, r], i) => at(g, x as number, (y as number) + Math.sin(lt * 5 + i * 2) * 5, s as number, r as number, () => bust(g, d as Look, { face: { turn: i === 2 ? lerp(0.7, -0.7, tw(lt, 0.5, 0.9)) : (t as number), look: [i === 2 ? 0 : (t as number) * 0.5, -0.8 * pull], brow: [-0.8, 0.3], open: 0.85 * blink(lt, i + 40), mouth: mm(i), curve: -0.4 } })));
    });
    g.restore();
    brush(g, top, 9, { seed: 920, round: 0, taper: [0, 0] }); brush(g, bot, 9, { seed: 921, round: 0, taper: [0, 0] });
    // the thread
    const N = 9, k = n * N;
    for (let i = 0; i < N; i++) { const u = clamp(k - i); if (u <= 0) break; const x = 60 + i * 120, y = 850 + (x - 540) * -0.093, a: P = [x, y + gap + 46], b: P = [x + 86, y - gap - 46], e: P = [x + 86, y + gap + 46], f: P = [x, y - gap - 46]; const seg = (p: P, q: P, v: number) => { const m: P = [lerp(p[0], q[0], v), lerp(p[1], q[1], v)]; brush(g, [p, m], 20, { seed: 922 + i, taper: [0, 0] }); brush(g, [p, m], 11, { col: C.red, seed: 922 + i, taper: [0, 0] }); }; seg(a, b, clamp(u * 2)); if (u > 0.5) seg(e, f, clamp(u * 2 - 1)); for (const q of [a, b, ...(u > 0.5 ? [e] : [])]) flat(g, ellipse(q[0], q[1], 9, 9), INK, 1); }
    if (n < 1) { const i = Math.min(N - 1, Math.floor(k)), u = k - i, x = 60 + i * 120, y = 850 + (x - 540) * -0.093, s = u < 0.5; const q: P = s ? [lerp(x, x + 86, u * 2), lerp(y + gap + 46, y - gap - 46, u * 2)] : [lerp(x + 86, x, u * 2 - 1), lerp(y + gap + 46, y - gap - 46, u * 2 - 1)]; at(g, q[0], q[1], 1, s ? 30 : -30, () => { form(g, [[-11, 40], [-13, -190], [0, -270], [13, -190], [11, 40]], "#e8f0ff", { ink: 8, round: 0.3, seed: 930 }); brush(g, [[0, 26], [0, -14]], 8, { seed: 931 }); }); }
  });
};

/* S13  but the female judge */
export const judgeRig = (g: G, lt: number, f: Face, armUp: number, ink = 8) => bust(g, JUDGE, { face: f, ink, breath: Math.sin(lt * 2) * 3, arms: (q) => { reach(q, JUDGE, [186, 250], [lerp(330, 350, armUp), lerp(470, 330, armUp)], [lerp(240, 330, armUp), lerp(560, 60, armUp)], "fist", { back: true, nails: "#c4122f", flip: true, ink, w: 86 }); } });
export const S13: Draw = (c) => {
  const { g, lt, rt } = c, up = tw(lt + 0.08, 0, 0.42, ease.out), j = c.cue("judge");
  c.cam.z = lerp(1.0, 1.1, c.ru); c.post.slip = 13 * c.hit("judge", 0.3);
  c.layer(0.3, () => { fillAll(g, linear(g, 0, 0, 0, H, [[0, "#3a0630"], [1, "#d8102e"]])); dots(g, [0, 0, W, H], [0, 0], [0, H], 0.9, 0.1, "#1a0420", 24); burst(g, 540, 780, 330, 2200, 30, rgba("#ffb81c", 0.85), 5, 0.75, 0.2); });
  c.layer(0.6, () => { for (const s of [-1, 1]) at(g, 540 + s * 460, 0, 1, s * -7, () => { form(g, rect(-90, -100, 180, 2300), mix(C.gold, "#fff2c0", 0.4), { ink: 9, round: 0, seed: 940, in: (q) => { for (let f = -2; f <= 2; f++) brush(q, [[f * 32, -100], [f * 32, 2200]], 7, { col: "#a86a18", taper: [0, 0], seed: 941 }); dots(q, [-90, -100, 90, 2200], [s * 90, 0], [-s * 60, 0], 0.9, 0, "#7a2a10", 15); } }); }); });
  light({ rimA: "#ffcf6a", rimB: "#ff2f92", shade: "#4a0a4a" });
  const look = rt < j ? -0.2 : 0.75, g1 = tw(lt, 0.25, 0.6, ease.back);
  c.layer(1, () => at(g, 418, lerp(2100, 860, up), 2.0, -2, () => { bust(g, JUDGE, { face: { turn: 0.12, nod: 0.6, open: 0.72 * blink(lt, 3), look: [0, look], brow: [-0.8, 0.8], curve: c.since("judge", 0.3) * 0.7, squint: 0.3 }, ink: 9, breath: Math.sin(lt * 2) * 3, arms: (q) => { at(q, 172, lerp(250, 40, g1), 0.62, 14, () => gavel(q, 0, -330, 1, 0)); reach(q, JUDGE, [190, 260], [330, 420], [212, lerp(330, 110, g1)], "fist", { back: true, flip: true, ink: 9, w: 84, nails: "#c4122f" }); } }); }));
  c.layer(1.3, () => { form(g, [[-200, 1640], [W + 200, 1600], [W + 200, 2300], [-200, 2300]], "#7a1030", { ink: 10, round: 0, seed: 945, in: (q) => dots(q, [-200, 1600, W + 200, 2300], [0, 2000], [0, 1620], 0.9, 0, "#2a0620", 22) }); form(g, [[-200, 1600], [W + 200, 1560], [W + 200, 1650], [-200, 1690]], C.gold, { ink: 9, round: 0, seed: 946 }); });
};

/* S14  and all the law girlies,  (torn paper on photocopies) */
export const S14: Draw = (c) => {
  const { g } = c, t8 = c.on(8), t6 = c.on(6), f6 = Math.floor(t6 * 6);
  c.post.ca = 1; c.post.vig = 0; c.post.paper = 1.5; c.cam.z = lerp(1.0, 1.08, c.ru); D.boil = 2.2;
  const bg = ["#ffe600", "#ff2f7e", "#f4f0e6", "#22e0c8"][Math.floor(f6 / 3) % 4 === 3 ? 2 : Math.floor(f6 / 3) % 4];
  c.layer(0.4, () => {
    fillAll(g, bg);
    g.save(); g.translate(540, 960); g.rotate(-0.35 + (f6 % 2) * 0.02); for (let i = -14; i < 14; i++) if (i % 2) { g.fillStyle = INK; g.fillRect(-1500, i * 86, 3000, 46); } g.restore();
    tone(g, (q) => { q.fillStyle = radial(q, 540, 900, 100, 900, [[0, "rgba(0,0,0,0)"], [1, "rgba(0,0,0,0.9)"]]); q.fillRect(-100, -100, W + 200, H + 200); }, { col: INK, cell: 20 });
    for (const [x, y, w, h, r, col] of [[90, 260, 420, 210, -9, "#fff"], [990, 420, 460, 160, 7, "#ff2f7e"], [60, 1500, 380, 260, 6, "#22e0c8"], [1010, 1620, 420, 260, -8, "#ffe600"]] as [number, number, number, number, number, string][]) at(g, x, y, 1, r + (f6 % 2), () => { flat(g, Array.from({ length: 24 }, (_, i) => { const u = (i / 24) * 4, e = Math.floor(u), v = u - e, p: P = e === 0 ? [v, 0] : e === 1 ? [1, v] : e === 2 ? [1 - v, 1] : [0, 1 - v]; return [(p[0] - 0.5) * w + (hash(i + x) - 0.5) * 24, (p[1] - 0.5) * h + (hash(i * 2 + y) - 0.5) * 24] as P; }), col); for (let i = 0; i < 6; i++) brush(g, [[-w * 0.4, -h * 0.34 + i * h * 0.13], [w * (0.1 + 0.3 * hash(i + x)), -h * 0.34 + i * h * 0.13]], 9, { seed: i, taper: [0, 0] }); });
  });
  const S: [Look, number, number, number, number][] = [[LAW[1], 230, 0, 1.24, 0.1], [LAW[2], 850, 0.12, 1.24, 0.45], [LAW[0], 540, 0.24, 1.45, 0.75]];
  S.forEach(([d, x, t0, s, ph], i) => {
    const a = slam((c.lt - t0) / 0.28); if (c.lt < t0) return;
    const rate = [8, 6, 12][i], tt = c.on(rate), w = walk(tt * 1.35 + ph, 1, 0.55), grow = 1 + 0.12 * c.ru;
    c.layer(1, () => at(g, x + (i === 0 ? -900 : i === 1 ? 900 : 0) * a, 1120 + (i === 2 ? 1000 * a + 130 : 0) - w.bob, s * grow, [-4, 4, 0][i] + Math.sin(tt * 8) * 1.5, () => {
      // torn white edge, then the cut-out
      const T: P[] = []; for (let k = 0; k < 40; k++) { const a1 = (k / 40) * 6.283, top = Math.sin(a1) < 0; const rx = (top ? 190 : 216) * (1 + 0.1 * hash(k + i * 9 + Math.floor(t8 * 8) * 0.0)), ry = top ? 520 : 690; T.push([Math.cos(a1) * rx * (Math.abs(Math.sin(a1)) > 0.75 && top ? 0.8 : 1.12) + (hash(k * 3 + i) - 0.5) * 34, -30 + Math.sin(a1) * ry + (hash(k * 5 + i) - 0.5) * 34]); }
      flat(g, T.map(([p, q]) => [p + 16, q + 20] as P), rgba(INK, 0.65)); flat(g, T, "#fbf7ee"); clipTo(g, T.map(([p, q]) => [p * 0.95, -30 + (q + 30) * 0.97] as P), 0, () => { fillAll(g, ["#ff2f7e", "#ffe600", "#22e0c8"][i], 2000); dots(g, [-300, -600, 300, 700], [0, 600], [0, -500], 0.7, 0, INK, 18); });
      light({ rimA: null, rimB: null, shade: "#1a1a1a", dot: 15, deep: 0.75 });
      figure(g, d, { face: { turn: [0.5, -0.5, 0][i], curve: 0.7, open: blink(tt, i + 60), brow: [-0.5, 0.5], look: [0, 0] }, legL: [w.legL[0] * 0.5, w.legL[1] * 0.5], legR: [w.legR[0] * 0.5, w.legR[1] * 0.5], armL: i === 1 ? [-34, 42] : [w.armL[0], w.armL[1] * 0.6], armR: i === 0 ? [34, -42] : i === 2 ? [36, -44] : [w.armR[0], w.armR[1] * 0.6], hL: i === 1 ? "fist" : "relax", hR: i === 1 ? "relax" : "fist", ink: 7,
        after: (q, J) => { if (i === 2) return; const p = i === 0 ? J.hL : J.hR; at(q, p[0], p[1] + 96, 1, 0, () => { brush(q, [[-26, -40], [-20, -72], [20, -72], [26, -40]], 9, { seed: 950, taper: [0, 0] }); form(q, rect(-84, -40, 168, 118), "#5a2a1a", { ink: 7, round: 0.08, seed: 951 }); flat(q, rect(-12, -8, 24, 22), "#ffcf2a"); }); } });
      at(g, [-150, 150, 160][i], [-440, -430, 560][i], 1, [-38, 34, -22][i], () => { flat(g, rect(-70, -22, 140, 44), rgba("#ffe9a0", 0.8)); });
    }));
  });
  c.post.slip = 8 * c.hit(0.24, 0.2);
};

/* S15  the verdict arrived in just one minute thirty. */
export const S15: Draw = (c) => {
  const { g, lt } = c, th = c.cue("thirty"), cut = th + 0.48;
  if (lt < cut) {
    const u = tw(lt, 0.0, th + 0.1, (x) => 0.35 * x + 0.65 * x * x * (3 - 2 * x)), sec = Math.min(90, u * 90), stop = c.hit(th + 0.1, 0.35);
    c.cam.z = lerp(1.0, 1.12, c.rt / cut) + 0.05 * stop; c.cam.r = lerp(-6, 3, c.rt / cut); c.post.slip = 10 * stop;
    c.layer(0.3, () => { fillAll(g, "#ffcf2a"); burst(g, 540, 960, 200, 2200, 26, "#ff5a1c", 3 + Math.floor(sec / 6), 0.95, 0.05); dots(g, [0, 0, W, H], [540, 960], [W, H], 0, 0.5, "#c81e2e", 22); });
    c.layer(1, () => at(g, 540, 990, 1 + 0.03 * Math.sin(lt * 25) * (sec < 90 ? 1 : 0), 0, () => {
      form(g, rect(-50, -590, 100, 130), "#b8c4e0", { ink: 9, round: 0.1, seed: 960 }); form(g, rect(-84, -660, 168, 84), "#8f9cc0", { ink: 9, round: 0.2, seed: 961, in: (q) => { for (let i = -3; i <= 3; i++) brush(q, [[i * 24, -660], [i * 24, -576]], 5, { taper: [0, 0], seed: i }); } });
      form(g, ellipse(0, 0, 470, 470, 30), "#d8102e", { ink: 12, seed: 962, in: (q) => { dots(q, [-480, -480, 480, 480], [300, 420], [-200, -300], 0.9, 0, "#4a0628", 18); brush(q, ellipse(-10, -12, 440, 440, 26).slice(14, 23), 18, { col: "#ff8a9a", seed: 963 }); } });
      form(g, ellipse(0, 0, 386, 386, 30), "#fffaf0", { ink: 9, seed: 964, in: (q) => { flat(q, [[0, 0], ...Array.from({ length: 30 }, (_, i) => { const a = -Math.PI / 2 + ((sec % 60) / 60) * 6.283 * (i / 29); return [Math.cos(a) * 400, Math.sin(a) * 400] as P; })], sec >= 60 ? "#ff8a9a" : "#ffe08a"); dots(q, [-390, -390, 390, 390], [-300, -300], [200, 200], 0.35, 0, "#ff5a1c", 14); } });
      for (let i = 0; i < 60; i++) { const a = (i / 60) * 6.283, l = i % 5 ? 22 : 48; brush(g, [[Math.cos(a) * 366, Math.sin(a) * 366], [Math.cos(a) * (366 - l), Math.sin(a) * (366 - l)]], i % 5 ? 5 : 11, { seed: 965, taper: [0, 0], boil: 0.2 }); }
      form(g, rect(-168, -236, 336, 126), "#241433", { ink: 8, round: 0.05, seed: 966 }); lettering(g, `${Math.floor(sec / 60)}:${String(Math.floor(sec % 60)).padStart(2, "0")}`, 0, -170, 118, { font: "Anton", col: sec >= 90 ? "#ff4a5a" : "#7affd8", edgeW: 0, drop: [0, 0], plate: null });
      at(g, 0, 0, 1, ((sec % 60) / 60) * 360, () => { if (sec < 90) flat(g, [[-10, 0], [-150, -300], [-60, -340], [10, -330]], rgba("#d8102e", 0.25)); form(g, [[-13, 80], [-7, -330], [7, -330], [13, 80]], INK, { ink: 3, round: 0, seed: 967 }); }); form(g, ellipse(0, 0, 34, 34), "#d8102e", { ink: 8, seed: 968 });
    }));
    return;
  }
  // the gavel
  const l = lt - cut, hit = 0.1, a = l - hit, dn = tw(l, 0, hit, ease.in);
  c.cam.z = 1 + 0.16 * c.hit(cut + hit, 0.4); c.post.slip = 26 * c.hit(cut + hit, 0.3); c.post.glitch = 0.4 * c.hit(cut + hit, 0.15);
  if (a >= -1e-6 && a < 0.1) impact(g, 540, 1180, INK, "#fffaf0", 9); else { fillAll(g, "#d8102e"); dots(g, [0, 0, W, H], [0, 0], [540, 1200], 1, 0.1, "#3a0620", 24); if (a > 0) { burst(g, 540, 1180, 380, 2300, 38, "#ffcf2a", 11 + Math.floor(lt * 8), 0.6, 0.6); form(g, star(540, 1180, 330, 560, 15, 4 + Math.floor(lt * 8), 1.0), "#fff8e8", { ink: 12, round: 0, seed: 970 }); } }
  form(g, ellipse(540, 1330, 330, 92, 24), "#7a3a1c", { ink: 11, seed: 971, in: (q) => dots(q, [200, 1230, 880, 1430], [540, 1430], [540, 1250], 0.9, 0, "#2a0a18", 14) }); form(g, ellipse(540, 1290, 290, 74, 24), "#a85a28", { ink: 9, seed: 972 });
  const th2 = lerp(-30, -91, dn) + (a > 0 ? 7 * Math.sin(Math.PI * clamp(a / 0.22)) : 0), tr = (th2 * Math.PI) / 180, k = 1.7; // it swings from the wrist, off to the right
  at(g, 1150 + 646 * Math.sin(tr), 1022 - 646 * Math.cos(tr), k, th2, () => gavel(g, 0, 0, 1, 0));
};

/* S16  And all my brothers, we cried at the sentence. */
export const S16: Draw = (c) => {
  const { g, lt } = c, cr = c.since(c.cue("cried") - 0.1, 0.3), sn = c.since("sentence", 0.3);
  c.cam.z = lerp(1.12, 1.0, tw(c.rt, 0, 1.4, ease.out)); c.cam.y = lerp(60, 0, c.ru);
  c.layer(0.6, () => plate(c, "lockers", -150, -150, W + 300, H + 300, (q) => { q.fillStyle = "#123a7a"; q.fillRect(-150, -150, W + 300, H + 300); for (let i = 0; i < 8; i++) { const X = -120 + i * 168; form(q, rect(X, 60, 156, 1100), i % 3 === 1 ? "#1a6ab0" : "#1f7ac8", { ink: 8, round: 0, seed: 980 + i, boil: 0, in: (z) => { for (let k = 0; k < 5; k++) brush(z, [[X + 40, 130 + k * 24], [X + 116, 130 + k * 24]], 8, { taper: [0, 0], boil: 0 }); flat(z, rect(X + 124, 560, 14, 60), "#ffcf2a"); dots(z, [X, 60, X + 156, 1160], [X + 156, 0], [X + 20, 0], 0.8, 0, "#0f1f5a", 13); } }); } form(q, rect(-150, 1160, W + 300, 60), "#ff5a7e", { ink: 8, round: 0, seed: 990, boil: 0 }); q.fillStyle = "#0f2a6a"; q.fillRect(-150, 1220, W + 300, 800); dots(q, [-150, 1220, W + 150, 2000], [0, 1240], [0, 2000], 0.1, 0.9, "#0a1440", 20); }));
  c.layer(0.6, () => { g.save(); g.globalCompositeOperation = "screen"; g.fillStyle = radial(g, 540, 60, 20, 900, [[0, rgba("#7af0ff", 0.55)], [1, rgba("#7af0ff", 0)]]); g.fillRect(-100, -200, W + 200, 1300); g.restore(); });
  light({ rimA: "#7af0ff", rimB: "#ff5f9e" });
  const F = (i: number, t: number): Face => ({ turn: t, open: lerp(0.8, i % 2 ? 0 : 0.35, cr), brow: [1.3 * cr + 0.2, -0.7 * cr], mouth: cr * (0.65 + 0.3 * Math.sin(lt * 17 + i * 2)), teeth: i % 2 === 0, curve: -0.9 * cr, wet: true, tears: cr, mw: 1.15 });
  const heave = (i: number) => Math.sin(lt * 15 + i * 1.7) * 7 * cr;
  c.layer(0.9, () => { at(g, 250, 640 + heave(0), 1.22, 7, () => bust(g, BROS[3], { face: F(1, 0.6) })); at(g, 850, 620 + heave(1), 1.22, -7, () => bust(g, BROS[2], { face: F(2, -0.6) })); });
  c.layer(1, () => {
    at(g, 340, 1080 + heave(2), 1.42, 9, () => bust(g, BROS[0], { face: F(0, 0.85), tilt: 8 }));
    at(g, 760, 1100 + heave(3), 1.42, -9, () => bust(g, BROS[1], { face: F(3, -0.85), tilt: -8 }));
    // hugging arms
    at(g, 340, 1080 + heave(2), 1.42, 9, () => reach(g, BROS[0], [150, 290], [330, 452], [470, 330], "relax", { back: true, rot: 18, w: 100, flip: true }));
    at(g, 760, 1100 + heave(3), 1.42, -9, () => reach(g, BROS[1], [-160, 300], [-330, 440], [-420, 270], "relax", { back: true, rot: -14, w: 100 }));
  });
  // tears fly off in arcs
  if (cr > 0.3) for (let i = 0; i < 26; i++) { const p = (lt * 1.5 + hash(i * 3.1)) % 1, s = i % 2 ? 1 : -1, o = [[250, 640], [850, 620], [340, 1080], [760, 1100]][i % 4], X = o[0] + s * (90 + p * (190 + 160 * hash(i * 7))), Y = o[1] - 20 - Math.sin(p * Math.PI) * 150 * hash(i * 5) + p * p * 330; at(g, X, Y, 1, s * (60 - p * 60), () => form(g, [[0, -26], [12, 2], [0, 16], [-12, 2]], "#bff3ff", { ink: 4, seed: i, round: 0.9 })); }
  void sn;
};

/* S17  They rushed through the bill with such evil intention, */
export const S17: Draw = (c) => {
  const { g, lt, rt } = c, ev = c.since(c.cue("evil") - 0.1, 0.35), cx = 540, cy = 760;
  c.cam.z = lerp(1.0, 1.14, c.ru); c.cam.r = Math.sin(rt * 2) * 2; c.post.ca = 5; c.post.slip = 7 * Math.max(c.hit("bill", 0.2), c.hit("evil", 0.2));
  c.layer(0.3, () => { fillAll(g, "#1a0630"); for (let i = 0; i < 7; i++) { const k = ((i / 7 + rt * 1.5) % 1), r = 60 + k * k * 1500; g.save(); g.globalAlpha = 0.9; brush(g, [[cx - r, cy - r * 1.3], [cx + r, cy - r * 1.3], [cx + r, cy + r * 1.3], [cx - r, cy + r * 1.3]], 6 + 34 * k, { closed: true, round: 0, col: i % 2 ? "#ff2f7e" : "#8a1ad0", seed: 1000 + i, wob: 0 }); g.restore(); } burst(g, cx, cy, 250, 2200, 60, rgba("#0a0318", 0.9), Math.floor(lt * 12), 0.55, 0.6); });
  // her smile in the dark
  c.layer(0.5, () => withLight({ key: "#7a1a4a", shade: "#1a0418", rimA: "#ff2f92", rimB: null, deep: 0.95, dot: 12 }, () => { clipTo(g, ellipse(cx, cy, 330, 420, 24), 1, () => { fillAll(g, "#0a0318"); at(g, cx, cy - 20, lerp(1.6, 2.15, ev), 0, () => head(g, JUDGE, { turn: 0, open: 0.62, brow: [-1.4 * ev, 0.9], look: [0, 0.2], curve: ev * 1.4, mouth: 0.25 * ev, teeth: true, mw: 1.35, squint: 0.4 }, 9)); }); brush(g, ellipse(cx, cy, 330, 420, 24), 16, { closed: true, seed: 1010, col: "#ff2f7e" }); }));
  // stamping hands from every side
  light({ rimA: "#ff2f92", rimB: "#22e6ff" });
  const beat = (i: number) => { const p = (lt * 2.6 + i * 0.37) % 1; return p < 0.22 ? Math.sin((p / 0.22) * Math.PI) : 0; };
  const Hs: [number, number, number, number][] = [[-40, 380, 74, 0], [1120, 520, -78, 1], [-30, 1180, 100, 2], [1110, 1330, -104, 3], [250, 1960, 12, 4], [860, 1970, -14, 5]];
  c.layer(1.1, () => Hs.forEach(([x, y, r, i]) => { const b = beat(i), dx = Math.sin((r * Math.PI) / 180), dy = -Math.cos((r * Math.PI) / 180), k = 60 + b * 190; at(g, x + dx * k, y + dy * k, 1.45, r, () => { const pen = i % 3 === 1; if (pen) { form(g, [[-6, -40], [6, -40], [8, -230], [0, -270], [-8, -230]], "#ffcf2a", { ink: 7, round: 0, seed: 1020 }); } else { form(g, rect(-26, -170, 52, 90), "#8a4a22", { ink: 7, round: 0.2, seed: 1021 }); form(g, rect(-74, -214, 148, 50), "#a85a28", { ink: 7, round: 0.1, seed: 1022 }); flat(g, rect(-70, -224, 140, 14), C.red); } hand(g, [LAW[0], LAW[1], LAW[2]][i % 3].skin, "fist", { sleeve: [LAW[0], LAW[1], LAW[2]][i % 3].top, flip: i % 2 === 1, back: true, sl: 700 }); }); }));
  // the bill itself
  const u = (rt * 0.55) % 1.3, q = Math.min(1, u); void q;
  const fly = tw(rt, 0, 2.17, ease.in), s = lerp(0.42, 1.75, fly);
  c.layer(1.2, () => at(g, 540 + Math.sin(lt * 7) * 34, lerp(1180, 1330, fly), s, Math.sin(lt * 9) * 11, () => {
    const fl = Math.sin(lt * 14) * 22; form(g, [[-190, -250], [0, -250 + fl], [190, -250], [200, 0], [190, 250], [0, 250 + fl], [-190, 250], [-200, 0]], "#fffaf0", { ink: 9, round: 0.25, seed: 1030, in: (z) => dots(z, [-200, -260, 200, 270], [200, 260], [-60, -60], 0.6, 0, "#ff9ac0", 13) });
    lettering(g, "THE BILL", 0, -180 + fl * 0.7, 84, { font: "Anton", col: INK, edgeW: 0, drop: [0, 0], plate: null }); for (let i = 0; i < 7; i++) brush(g, [[-150, -100 + i * 38], [150 - 60 * hash(i), -100 + i * 38]], 8, { seed: 1031 + i, taper: [0, 0.05] });
    const n = Math.floor(lt * 5.2); for (let i = 0; i < Math.min(n, 9); i++) at(g, (hash(i * 3.7) - 0.5) * 290, (hash(i * 5.3) - 0.35) * 380, 1, (hash(i * 9) - 0.5) * 60, () => { brush(g, ellipse(0, 0, 52, 52, 16), 10, { closed: true, col: C.red, seed: 1040 + i }); brush(g, [[-26, 2], [-6, 22], [28, -22]], 12, { col: C.red, seed: 1041 + i, taper: [0.1, 0.1], round: 0 }); });
  }));
};

/* S18  said, from this day forth, all men who are dads */
export const S18: Draw = (c) => {
  const { g, lt, T } = c, on = tw(lt, 0, 0.3), men = c.since("men", 0.3), fl = Math.floor(T * 12) % 9 === 4 ? 0.8 : 1;
  c.cam.y = lerp(-120, 80, tw(c.rt, 0, 2.2, ease.inOut)); c.cam.z = lerp(1.06, 1.0, c.ru); c.post.glitch = 0.3 * c.hit(0, 0.3) + 0.12 * c.hit("dads", 0.2);
  city(c, { key: "holo", near: false, pal: { ...NIGHT, sky: ["#05122e", "#0a3a5a", "#12808a"], body: ["#0c2448", "#0f2e58", "#0a1c3c"], win: ["#22e6ff", "#7affd8", "#ffd45a", "#22e6ff"], glow: "#22e6ff" } });
  c.layer(0.5, () => { // hologram
    g.save(); g.globalAlpha = 0.88 * on * fl; const i0 = D.ink; D.ink = "#04304a";
    beam(g, 540, 1500, -90, 1500, 60, 560, "#22e6ff", 0.5);
    withLight({ key: "#4af0ff", shade: "#0a5a9a", rimA: "#eaffff", rimB: "#ff4fa8", dot: 12, deep: 0.85 }, () => at(g, 540, 640, 1.95, 0, () => bust(g, { ...JUDGE, top: "#1a8ab0", topIn: "#ff4fa8", hair: "#d8ffff" }, { face: { turn: 0, nod: 0.8, open: 0.8, look: [0, 0.8], brow: [-0.9, 0.5], mouth: c.talk() * 0.9, curve: -0.1 }, ink: 8, arms: (q) => reach(q, { ...JUDGE, top: "#1a8ab0" }, [-170, 260], [-236, 430], [-196, 150], "point", { back: true, ink: 8, w: 84, rot: 8 }) })));
    D.ink = i0; g.restore();
    g.save(); g.globalCompositeOperation = "multiply"; g.fillStyle = rgba("#063a5a", 0.5); for (let y = -200; y < 1700; y += 17) g.fillRect(-100, y + ((lt * 60) % 17), W + 200, 6); g.restore();
  });
  c.layer(0.8, () => { tone(g, (q) => { q.fillStyle = linear(q, 0, 1050, 0, 1600, [[0, "rgba(4,16,40,0)"], [1, "rgba(4,16,40,1)"]]); q.fillRect(-200, 1050, W + 400, 1200); }, { col: "#04102a", cell: 18 }); });
  // the fathers of the city
  light({ key: "#a8c8f0", shade: "#1a2468", rimA: "#22e6ff", rimB: "#ff4fa8", deep: 0.72 });
  const D2: Look[] = [BROS[1], BROS[0], { ...BROS[3], outfit: "tee" }, BROS[2], { ...BROS[1], outfit: "tee", top: "#2aa08a", style: "crop", hair: "#4a2a1a", skin: "#a8704a" }, { ...BROS[0], style: "afro", outfit: "tee", top: "#c84a6a" }];
  [[0, 1450, 0.72, 5, 0.9], [1, 1690, 1.0, 3, 1.15]].forEach(([r, y, s, n, p]) => c.layer(p, () => { for (let i = 0; i < n; i++) { const k = i + r * 3, x = 540 + (i - (n - 1) / 2) * (r ? 400 : 260), d = D2[(k + r) % 6]; at(g, x, y + Math.sin(lt * 2 + k) * 4, s, (i - (n - 1) / 2) * -2, () => { bust(g, r && i === 1 ? ADAM : d, { face: { turn: [0.3, -0.3, 0.2][k % 3], nod: -1.4 * men, open: 1.1, look: [0, -0.9 * men], brow: [0.8 * men, 0, 0.5], curve: -0.4 }, ink: 7, arms: (q) => { reach(q, r && i === 1 ? ADAM : d, [170, 280], [236, 480], [70, 500], "relax", { back: true, flip: true }); at(q, -20, 400, 1.0, -34 + Math.sin(lt * 2.4 + k) * 4, () => baby(q, "#e0a07a", ["#fff6e0", "#9adcff", "#ffd45a"][k % 3], true)); reach(q, r && i === 1 ? ADAM : d, [-170, 280], [-240, 480], [-70, 470], "relax", { back: true }); } }); }); } }));
};

/* S19  who do not give up all that they have, */
function item(g: G, i: number) {
  if (i === 0) { brush(g, [[0, -120], [0, 120]], 34, { col: "#5a2a1a", taper: [0, 0], seed: 1050 }); form(g, ellipse(0, 0, 52, 52), "#ffcf2a", { ink: 7, seed: 1051 }); form(g, ellipse(0, 0, 36, 36), "#fffaf0", { ink: 5, seed: 1052 }); brush(g, [[0, 0], [0, -24]], 6, { seed: 1 }); brush(g, [[0, 0], [18, 8]], 6, { seed: 2 }); }
  else if (i === 1) { brush(g, ellipse(0, -30, 34, 34, 12), 10, { closed: true, col: "#8f9cc0", seed: 1053 }); for (const a of [-24, 10]) at(g, 0, 0, 1, a, () => { form(g, [[-14, 0], [14, 0], [12, 90], [24, 96], [12, 108], [22, 120], [8, 132], [-10, 124]], "#ffcf2a", { ink: 6, round: 0, seed: 1054 }); }); }
  else if (i === 2) { form(g, rect(-80, -56, 160, 112), "#7a3a1c", { ink: 7, round: 0.1, seed: 1055 }); for (let k = 0; k < 3; k++) flat(g, rect(-60 + k * 10, -78 + k * 6, 116, 34), ["#7ad08a", "#5ab06a", "#8ae09a"][k]); form(g, rect(-80, -40, 160, 96), "#96481f", { ink: 7, round: 0.1, seed: 1056 }); }
  else if (i === 3) { form(g, rect(-50, -96, 100, 192), "#241433", { ink: 8, round: 0.1, seed: 1057 }); flat(g, rect(-40, -80, 80, 150), "#22e6ff"); }
  else if (i === 4) { form(g, rect(-90, -70, 180, 140), "#fff2d8", { ink: 7, round: 0, seed: 1058 }); form(g, [[-114, -64], [0, -150], [114, -64]], "#d8402e", { ink: 7, round: 0, seed: 1059 }); flat(g, rect(-22, -10, 44, 80), "#5a2a1a"); }
  else { form(g, [[-120, -50], [-40, -80], [40, -80], [120, -50], [150, 50], [100, 64], [94, 150], [-94, 150], [-100, 64], [-150, 50]], "#ffb81c", { ink: 8, round: 0.2, seed: 1060, in: (q) => dots(q, [-150, -80, 150, 150], [100, 150], [-60, -60], 0.7, 0, "#8a4a10", 12) }); }
}
export const S19: Draw = (c) => {
  const { g, lt } = c, all = c.since("all", 0.35), have = c.since("have", 0.35), dr = tw(c.rt, c.cue("give"), c.cue("have") + 0.1);
  c.post.sat = lerp(1, 0.12, dr); c.cam.z = lerp(1.0, 1.12, c.ru); c.post.slip = 5 * Math.max(c.hit("give", 0.2), c.hit("all", 0.2));
  c.layer(0.4, () => { fillAll(g, mix("#0fb5c9", "#b8b4b0", dr)); dots(g, [0, 0, W, H], [0, H], [0, 0], 0.85, 0.05, mix("#5b2bd0", "#6a6670", dr), 24); tone(g, (q) => { q.fillStyle = radial(q, 540, 800, 60, 620, [[0, "rgba(255,255,255,0.95)"], [1, "rgba(255,255,255,0)"]]); q.fillRect(0, 0, W, H); }, { col: mix("#ffe9a0", "#e8e4de", dr), cell: 18, ang: -12 }); });
  const shiver = have * Math.sin(lt * 34) * 2.5;
  c.layer(1, () => at(g, 540 + shiver, 800 + have * 26, 1.7, Math.sin(lt * 9) * 2 * (1 - have), () => bust(g, all > 0.55 ? { ...ADAM, outfit: "tank", top: "#e8e2ee" } : ADAM, { face: { turn: Math.sin(lt * 5.5) * 0.7 * (1 - have), open: 1.15, look: [Math.sin(lt * 5.5 + 0.8) * 0.8 * (1 - have), have * 0.7], brow: [1.1, -0.3, 0.8], mouth: 0.35 * (1 - have), curve: -0.5 - 0.4 * have }, hy: have * 14, arms: all > 0.55 ? (q) => { reach(q, { ...ADAM, outfit: "tank" }, [176, 270], [200, 480], [-60, 430], "fist", { join: [0, 270], back: true, flip: true }); reach(q, { ...ADAM, outfit: "tank" }, [-176, 270], [-206, 490], [60, 480], "fist", { join: [0, 270], back: true }); } : undefined })));
  const B: [number, number, number, number, number][] = [[-60, 1330, 80, 0, 0.05], [1190, 1090, -80, 1, 0.26], [120, 2000, 18, 2, 0.4], [980, 1990, -20, 3, 0.62], [560, -80, 184, 4, 0.9], [-60, 1240, 100, 5, c.cue("all") - 0.12], [1140, 1290, -98, 5, c.cue("all") - 0.06]];
  const who = [LAW[0], JURY[4], LAW[2], JURY[1], LAW[1], JURY[5], JURY[8]];
  c.layer(1.15, () => B.forEach(([x, y, r, it, t0], i) => { const p = lt - t0; if (p < 0) return; const inn = tw(p, 0, 0.2, ease.out), out = tw(p, 0.3, 0.62, ease.in), k = inn - out * 1.6, a = (r * Math.PI) / 180, L0 = i > 4 ? 420 : i === 4 ? 360 : i > 1 ? 560 : 390; const X = x + Math.sin(a) * L0 * k, Y = y - Math.cos(a) * L0 * k; at(g, X, Y, 1.35, r, () => { if (p > 0.26 && !(i === 6)) at(g, 0, -120, i === 5 ? 1.3 : 0.9, -r + Math.sin(lt * 20) * 5, () => item(g, it)); hand(g, who[i].skin, p > 0.24 ? "fist" : "open", { sleeve: who[i].top, back: true, flip: i % 2 === 1, sl: 900, nails: undefined }); }); }));
};
void eye; void mouth; void L; void krackle; void curve; void trace; void loud; void head;
