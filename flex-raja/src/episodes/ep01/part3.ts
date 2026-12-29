/** Act three: Bhau weeps for the crowd. A credit-card man, glycerine, a pocketed samosa, and a paid-for call recording. */
import { type Shot } from "../../core/stage";
import { type G, type P, INK, PAL, at, brush, circ, clamp, ease, ellipse, flat, lerp, lettering, paint, rgba, actor, tube } from "../../core/paint";
import { VIS } from "../../cast/face";
import * as H from "../../cast/heads";
import { person, raghuC, aaiC, bhauC, pintyaC, tie, badgeAt, type Joints } from "../../cast/body";
import { bulldozer, hand, HP, type HandSpec } from "../../cast/hands";
import { act, stand, floorFor, type Pose } from "../../cast/act";
import * as T from "../../props/things";
import * as HL from "../../sets/hall";
import { backView, extra } from "../../cast/extras";
import { headR, thwack, room, halo, tag, type Ctx } from "./kit";
import { RF } from "./part1";
import { FOLD, backHair } from "./part2";

/** Bhau's own mourning badge: Raghu's face, printed small. */
export const bhauBadge = (g: G, J: Joints, ink = 6) => { const b = badgeAt(J); at(g, b[0], b[1] - 22, 1, 0, () => T.badge(g, 46, ink, (q) => headR(q, HL.PRINT, 6))); };
export const micStand = (g: G, x: number, y: number, s: number, foot: number) => { brush(g, [[x, y + 40 * s], [x, foot]], 17 * s, { seed: 402, taper: [0, 0] }); brush(g, [[x - 3 * s, y + 40 * s], [x - 3 * s, foot]], 6 * s, { col: "#b9aee0", seed: 403, taper: [0, 0], boil: 0 }); at(g, x, y, s, 0, () => T.mic(g, 6)); };

/** The two of them seen from behind, in the crowd. */
export function pairBehind(g: G, c: Ctx, x: number, y: number, s: number, turn = 0) {
  const b = Math.sin(c.f * 0.09) * 3;
  at(g, x + 262, y + 74 + b, s * 0.94, 2, () => { H.aaiBack(g, {}, 6); flat(g, ellipse(0, -10, 96, 104), "#3a2648", 1); paint(g, [...ellipse(0, -14, 104, 110, 18)], H.AAI.hair, { ink: 6, seed: 470, sz: 100, hc: H.AAI.grey }); paint(g, circ(14, -6, 56, 14), H.AAI.hair, { ink: 6, seed: 471, sz: 60, hc: H.AAI.grey }); for (let i = 0; i < 5; i++) flat(g, circ(14 + 58 * Math.cos(i * 0.7 + 0.2), -4 + 58 * Math.sin(i * 0.7 + 0.2), 11), "#fff4dd", 1); paint(g, [[-52, 92], [-170, 170], [-206, 420], [206, 420], [170, 170], [52, 92]], "#30409f", { ink: 6, seed: 472, hc: "#7f8fe8", sz: 180 }); });
  at(g, x, y - b, s, -2 + turn, () => { paint(g, [[-50, 90], [-180, 170], [-214, 440], [214, 440], [180, 170], [50, 90]], "#7a2f9e", { ink: 6, seed: 473, hc: "#d667c9", sz: 180 }); brush(g, [[-58, 118], [0, 132], [58, 118]], 12, { col: PAL.gold, seed: 474, taper: [0, 0] }); backHair(g); });
}
/* 14 — the performance */
const weep: Shot["draw"] = (c) => {
  const f = c.f, see = c.k(58, 66), sob = Math.sin(f * 0.55) * (0.5 + 0.5 * c.loudAt("bhau", c.F)); c.cam.z = 1.02 + 0.05 * c.k1(0, c.n, ease.sine);
  c.layer(0.5, (g) => HL.stagePlate(g)); c.layer(0.6, (g) => at(g, 528, 500, 0.87, -0.6, () => HL.flexBanner(g, lerp(0.35, -0.45, see), lerp(-0.1, 1, see))));
  c.layer(1, (g) => {
    flat(g, ellipse(760, 1550, 215, 24), rgba(INK, 0.3), 1);
    const p = act(c, [
      [0, { x: 760, y: 1545, s: 0.98, hL: [-140, 50], hR: [84, -392], handR: HP.grip, eR: [0.9, 1], lean: [6, 10], bend: 8, dir: -0.2, head: { r: 6, y: 6 }, face: { t: 0, p: 0.1, m: { ...VIS.S, s: -0.9 }, bl: [0.7, -0.95], br: [0.7, -0.95], ll: 0.3, lr: 0.3, cheek: 0.4, tear: 0.2 } }],
      [13, { lean: [-4, -4], bend: -6, head: { r: -3, y: 0 }, hR: [130, -240], hL: [-150, -190], handL: HP.open, face: { p: -0.15, ll: 0.6, lr: 0.6, iy: -0.3 } }, 10],
      [30, { hL: [-206, -400], hR: [120, -200], handL: HP.open, lean: [-14, 0], head: { r: -6 }, face: { bl: [1, -0.8], br: [1, -0.8], ll: 0.8, lr: 0.8 } }, 9, 0.1],
      [66, { hL: [-120, -60], handL: HP.relax, hR: [70, -390], lean: [10, 14], bend: 10, head: { r: 8, y: 10 }, face: { p: 0.15, ll: 0.2, lr: 0.2, bl: [0.6, -1], br: [0.6, -1] } }, 13]], { who: "bhau", seed: 5 });
    p.lean = [p.lean![0], p.lean![1] + sob * 7]; p.sh = [p.sh![0] + sob * 9, p.sh![1] + sob * 9]; p.flipL = true;
    p.inR = (q) => at(q, 0, -36, 0.95, 180, () => T.hankie(q, 6, sob)); p.mid = (q, J) => { tie(q, J, 6, undefined, sob * 0.3); bhauBadge(q, J); };
    actor(g, (q) => stand(q, bhauC, p), { drop: [18, 12] }); micStand(g, 606, 950, 0.86, 1555);
  });
  c.layer(1.12, (g) => { // the crowd, and the two guests of honour among them
    for (const [x, s] of [[640, 3], [900, 7], [1120, 11]] as number[][]) at(g, x, 1620 + Math.sin(c.d * 0.1 + s) * 3, 0.9, 0, () => backView(g, s, 0));
    const inn = c.k1(20, 46, ease.out); actor(g, (q) => pairBehind(q, c, lerp(-420, 180, inn), 1330 - Math.abs(Math.sin(inn * 9)) * 16, 1.12, 0), { drop: [14, 10] });
    for (const [x, s] of [[20, 5], [330, 9], [660, 13], [980, 2]] as number[][]) at(g, x, 1850 + Math.sin(c.d * 0.1 + s) * 3, 1.02, 0, () => backView(g, s, 0));
  });
  tag(c, "भाऊ बटर", "नेता", 760, 1330, 3, 52);
};
/* 15 — "Did it come?" "Only your credit-card man came." */
const cardman: Shot["draw"] = (c) => {
  const f = c.f, chew = Math.sin(f * 0.34); c.cam.z = 1.02 + 0.06 * c.k1(20, c.n, ease.sine); c.cam.x = 0;
  room(c, { z: 1.4, x: 30, blur: 9, dim: 0.28 }); halo(c, 560, 760, 700, "#ffb45a", 0.32);
  const SR = 1.5, SA = 1.44;
  c.layer(1, (g) => {
    actor(g, (q) => stand(q, aaiC, act(c, [
      [0, { x: 790, y: floorFor(aaiC, 780, SA), s: SA, ...FOLD, lean: [0, 0], tilt: -4, dir: -0.2, head: { r: 0, y: 0 }, face: { t: 0.1, p: 0.04, m: { ...VIS.X, s: -0.5, o: 0.04 * Math.abs(chew) }, paan: 1.05, ll: 0.6, lr: 0.6, ix: 0.2, bl: [0, 0.15], br: [0.3, 0.05] } }],
      [20, { head: { r: -4 }, face: { t: -0.3, ix: -0.7, br: [0.8, 0] } }, 11],
      [62, { lean: [-10, 6], head: { r: -6, y: 4 }, face: { p: 0.1, bl: [0.3, 0.1], br: [0.6, 0] } }, 11],
      [114, { lean: [2, 0], head: { r: 1, y: 0 }, face: { t: 0.12, ix: 0.3, br: [0.3, 0.05] } }, 12]], { who: "aai", seed: 2 })), { drop: [20, 14] });
    actor(g, (q) => stand(q, raghuC, act(c, [
      [0, { x: 286, y: floorFor(raghuC, 640, SR), s: SR, hL: [-130, 40], hR: [96, -130], handR: HP.beckon, rR: -10, lean: [26, 16], bend: 14, dir: 0.4, head: { r: 6, x: 6 }, face: { ...RF, t: 0.5, m: { ...VIS.X, s: 0.55 }, ix: 0.8, iy: 0.2, bl: [0.9, -0.1], br: [1.1, -0.1], ll: 1.12, lr: 1.12 } }],
      [22, { lean: [16, 10], hR: [120, -60], handR: HP.relax, rR: 0, face: { bl: [0.7, -0.1], br: [0.9, 0] } }, 12],
      [84, { lean: [-4, 26], bend: 14, sh: [-10, -10], head: { r: -5, y: 12 }, hR: [128, 48], face: { t: 0.12, p: 0.3, ix: 0, iy: 0.5, m: { ...VIS.X, s: -0.9 }, bl: [0.2, -0.8], br: [0.2, -0.8], ll: 0.72, lr: 0.72 } }, 16]], { who: "raghu", seed: 1 })), { drop: [20, 14] });
  });
};
/* 16 — what is in the hankie */
const drops: Shot["draw"] = (c) => {
  const f = c.f, SQ = [8, 19, 30], sq = Math.max(...SQ.map((a) => c.hit(a, 8))), wet = clamp(0.1 + SQ.reduce((a, b) => a + 0.3 * c.k(b + 6, b + 10), 0)), S = 1.86, FL = floorFor(bhauC, 700, S), gush = c.k(50, 56); c.cam.z = 1.02 + 0.05 * c.k1(0, c.n, ease.sine);
  c.layer(0.5, (g) => { HL.stagePlate(g); g.fillStyle = rgba("#4a1038", 0.5); g.fillRect(-300, -300, 1700, 2600); }); halo(c, 540, 820, 720, "#ffb03a", 0.5);
  const p: Pose = act(c, [
    [0, { x: 560, y: FL, s: S, hL: [-196, -96], hR: [44, -120], handL: "none", handR: HP.grip, eL: [1, 0.6], eR: [0.8, 1], absL: 6, lean: [0, 14], bend: 6, dir: 0, head: { r: 4, y: 8 }, face: { t: -0.05, p: 0.42, m: { ...VIS.S, s: 0.6 }, ix: -0.1, iy: 0.9, ll: 0.7, lr: 0.7, bl: [0.2, 0.4], br: [0.9, 0], cheek: 0.4 } }],
    [36, { hL: [-158, 40], absL: -12, hR: [34, -372], handR: HP.grip, head: { r: -3, y: 12 }, face: { p: 0.2, ll: 0.04, lr: 0.04, m: { ...VIS.X, s: -0.3 } } }, 10],
    [49, { hR: [150, -210], hL: [-164, 24], absL: -14, lean: [0, -6], bend: -4, head: { r: -4, y: 0 }, face: { p: -0.2, m: { ...VIS.AA, o: 0.8, s: -0.8 }, ll: 0.4, lr: 0.4, bl: [0.9, -1], br: [0.9, -1], iy: -0.4 } }, 9]], { seed: 5, blink: f < 30 });
  p.hL = [p.hL![0], p.hL![1] + sq * 8]; p.face = { ...p.face, tear: 0.1 + 0.9 * gush };
  p.mid = (q, J) => { tie(q, J, 5.6); bhauBadge(q, J, 5.6); };
  p.inR = (q) => at(q, 0, -20, 1.5, 180 - 0, () => T.hankie(q, 4.6, 0, wet)); p.after = (q, J) => at(q, J.wL[0], J.wL[1], bhauC.hs, p.absL ?? 0, () => { 
    // palm behind the bottle, thumb round one side, four fingertips round the other: the whole label stays readable
    const skin = H.BHAU.skin, pin = sq * 11; paint(q, tube([[0, 26], [4, -40], [8, -150]], [46, 74, 84], 0.9), skin, { ink: 5.4, seed: 590, sz: 70 });
    at(q, 4, -186, 1.42, 0, () => T.glycerine(q, 4.6, sq)); paint(q, tube([[-128, -22], [-112 + pin, -60], [-88 + pin, -100]], [30, 27, 21], 0.95), skin, { ink: 5.2, seed: 591, sz: 26 });
    for (let i = 0; i < 4; i++) { const y = -176 + i * 41, l = [84, 82, 92, 96][i] - pin; paint(q, tube([[130 - pin * 0.5, y - 9], [108 - pin, y - 2], [l, y + 3]], [22, 23, 17], 0.95), skin, { ink: 5.2, seed: 592 + i, sz: 24 }); flat(q, ellipse(l + 4, y + 2, 8, 6.5), "#e8b48a", 1); if (i === 3) at(q, 112 - pin, y - 2, 1, 84, () => bulldozer(q, 5)); }
  });
  c.layer(1, (g) => {
    let J!: Joints; actor(g, (q) => { J = stand(q, bhauC, p); }, { drop: [22, 14] });
    for (const a of SQ) { const t = (f - a - 1) / 8; if (t < 0 || t > 1) continue; const x = lerp(236, 600, t), y = 640 - 380 * t + 760 * t * t; paint(g, [[x - 11, y - 24], [x + 11, y - 12], [x + 13, y + 14], [x - 9, y + 14]], "#dff6ff", { ink: 6, seed: a, sc: "#6d8fc0" }); }
    if (gush > 0) for (let i = 0; i < 10; i++) { const u = ((f * 0.075 + i / 10) % 1), sd = i % 2 ? 1 : -1, x = 560 + sd * (70 + 210 * u), y = 690 - 130 * Math.sin(u * 2.4) + 420 * u * u; paint(g, [[x - 10, y - 18], [x + 10, y - 8], [x + 11, y + 12], [x - 9, y + 12]], "#dff6ff", { ink: 5, seed: i, sc: "#6d8fc0" }); } void J;
  });
};
/* 17 — Pintya: samosa away, eyes on Raghu */
const samosa: Shot["draw"] = (c) => {
  const f = c.f, SEE = 18, S = 1.62, FL = floorFor(pintyaC, 700, S), ch = f < SEE ? Math.abs(Math.sin(f * 0.42)) : 0, inp = f >= SEE + 21; c.cam.z = 1.02 + 0.06 * c.k1(0, c.n, ease.sine);
  room(c, { z: 1.5, x: -40, blur: 10, dim: 0.32, col: "#5a2410" }); halo(c, 540, 760, 640, "#ff9f5a", 0.36);
  const p = act(c, [
    [0, { x: 560, y: FL, s: S, hL: [-196, 60], hR: [140, -170], handL: HP.relax, handR: HP.grip, eR: [0.8, 1], absR: -10, lean: [0, 6], dir: 0, head: { r: 4, y: 4 }, face: { t: 0.2, p: 0.1, m: { ...VIS.X, s: 0.35 }, ix: 0.1, bl: [0.2, 0], br: [0.2, 0], ll: 0.8, lr: 0.8, cheek: 0.3 } }],
    [3, { hR: [92, -236], absR: -34, head: { r: 6, y: 6 } }, 8],
    [SEE, { head: { r: -3, y: -6 }, lean: [0, -8], face: { t: -0.42, p: 0, ix: -0.9, ll: 1.35, lr: 1.35, ir: 0.65, bl: [1.1, 0], br: [1.1, 0], cheek: 0 } }, 5],
    [SEE + 10, { hR: [176, -190], absR: -130, eR: [1, 0.4] }, 9],
    [SEE + 18, { hR: [150, -150], absR: -172 }, 6],
    [SEE + 25, { hR: [190, 20], absR: 178, eR: [0.34, 1], handR: HP.relax, lean: [0, 0], head: { r: -5, y: 0 }, face: { ll: 0.9, lr: 0.9, ir: 1, m: { ...VIS.X, s: 0.95, w: 1.05 }, bl: [0.7, -0.2], br: [0.7, -0.2], cheek: 0.5 } }, 11]], { seed: 6, blink: false });
  p.face = { ...p.face, m: ch > 0.02 ? { ...VIS.O, o: ch * 0.3, s: 0.2 } : p.face!.m, cheek: (p.face!.cheek ?? 0) + ch * 0.6 }; p.samosa = inp; p.inR = (q) => { if (!inp) at(q, 0, -104, 1.06, 8, () => T.samosa(q, 5.5, 1)); };
  c.layer(1, (g) => { let J!: Joints; actor(g, (q) => { J = stand(q, pintyaC, p); if (f > SEE + 14 && f < SEE + 26) { /* the hand goes down behind the pocket's edge */ } }, { drop: [22, 14] }); void J; });
  tag(c, "पिंट्या", "भाऊ का आदमी", 250, 1220, 4, 50);
};
/* 18 — the signal */
const signal: Shot["draw"] = (c) => {
  const f = c.f, S = 1.66, FL = floorFor(bhauC, 720, S), rub = f < 15 ? Math.sin(f * 1.1) : 0; c.cam.z = 1.03 + 0.05 * c.k1(0, c.n, ease.sine);
  c.layer(0.5, (g) => { HL.stagePlate(g); g.fillStyle = rgba("#4a1038", 0.5); g.fillRect(-300, -300, 1700, 2600); }); halo(c, 540, 760, 680, "#ffb03a", 0.45);
  const money = { f: [[-6, 0.62], [4, 0.62], [14, 0.9], [26, 1]] as HandSpec["f"], th: [-16, 0.35] as [number, number] }, cut = { f: [[-8, 1], [0, 1], [8, 1], [16, 1]] as HandSpec["f"], th: [-74, 0] as [number, number] };
  const p = act(c, [
    [0, { x: 540, y: FL, s: S, hL: [-214, -350], handL: money, eL: [0.5, 1], absL: 4, hR: [150, 10], handR: HP.grip, eR: [0.5, 1], lean: [10, 6], bend: 6, dir: 0.4, head: { r: 5 }, face: { t: 0.42, p: 0.05, m: { ...VIS.S, w: 1.1, s: 0.4 }, ix: 1, ll: 0.62, lr: 0.62, bl: [0.2, 0.8], br: [0.9, 0.3], cheek: 0.5, tear: 0.5 } }],
    [15, { hL: [-190, -296], handL: cut, absL: 84, eL: [1, 0.2] }, 6],
    [21, { hL: [30, -290], absL: 92, lean: [0, 8], head: { r: -4 }, face: { m: { ...VIS.S, w: 1.2, s: 0.8 }, br: [1.1, 0.2] } }, 8]], { seed: 5, blink: false });
  p.hL = [p.hL![0] + rub * 5, p.hL![1] + rub * 3]; p.flipL = f < 15; p.inR = (q) => at(q, 0, -36, 1.05, 180, () => T.hankie(q, 5.4, 0, 1)); p.mid = (q, J) => { tie(q, J, 6); bhauBadge(q, J); };
  c.layer(1, (g) => actor(g, (q) => stand(q, bhauC, p), { drop: [24, 14] }));
};
/* 19 — and what it is about */
export const paidScreen = (g: G, w: number, h: number, t: number) => {
  flat(g, [[-w / 2, -h / 2], [w / 2, -h / 2], [w / 2, h / 2], [-w / 2, h / 2]], "#fff4dd"); flat(g, [[-w / 2, -h / 2], [w / 2, -h / 2], [w / 2, -h / 2 + h * 0.15], [-w / 2, -h / 2 + h * 0.15]], "#007D78");
  const L = (s: string, x: number, y: number, z: number, c: string, f = "Baloo") => lettering(g, s, x, y, z, { col: c, edgeW: 0, drop: [0, 0], plate: null, font: f }); L("कॉल रिकॉर्डर", 0, -h * 0.42, h * 0.062, "#fff4dd");
  const row = (y: number, on: number) => paint(g, [[-w * 0.45, y - h * 0.105], [w * 0.45, y - h * 0.105], [w * 0.45, y + h * 0.105], [-w * 0.45, y + h * 0.105]], on ? "#FF9D16" : "#eadcc8", { ink: 5, seed: 440 + on, round: 0.06, tex: 0.3 });
  row(-h * 0.17, 0); L("पैसे मिल गए", 0, -h * 0.17, h * 0.1, "#007D78"); row(h * 0.08, 1); L("सबूत वाला कॉल", 0, h * 0.08, h * 0.08, "#21132E");
  flat(g, circ(0, h * 0.33, h * 0.085), "#E3261B", 1); flat(g, [[-h * 0.026, h * 0.33 - h * 0.042], [h * 0.05, h * 0.33], [-h * 0.026, h * 0.33 + h * 0.042]], "#fff4dd"); for (let i = 0; i < 17; i++) { if (Math.abs(i - 8) < 3) continue; const x = -w * 0.42 + (i / 16) * w * 0.84, a = h * 0.016 + h * 0.035 * Math.abs(Math.sin(i * 1.7 + t * 0.9)); flat(g, [[x - 5, h * 0.33 - a], [x + 5, h * 0.33 - a], [x + 5, h * 0.33 + a], [x - 5, h * 0.33 + a]], i * 2 < t ? "#F52879" : "#9d8bb5"); }
};
const phoneInsert: Shot["draw"] = (c) => {
  const f = c.f, TAP = 24, tap = c.hit(TAP, 7), inn = c.k1(0, 8, ease.out), y = lerp(1150, 850, inn); c.cam.z = 1.02 + 0.05 * c.k1(0, c.n, ease.sine);
  room(c, { z: 1.8, blur: 13, dim: 0.4, col: "#5a2410" });
  c.layer(0.85, (g) => { stand(g, pintyaC, { x: 540, y: 2620, s: 2.1, noL: true, noR: true, samosa: true, face: { t: 0, p: 0.7 } }); g.fillStyle = rgba("#3a1a30", 0.3); g.fillRect(-300, -300, 1700, 2600); });
  c.layer(1, (g) => {
    paint(g, tube([[1240, 1980], [1080, 1760], [810, y + 760]], [330, 300, 220], 0.7), H.PINTYA.skin, { ink: 9, seed: 455, sz: 200 }); at(g, 790, y + 720, 4.1, -18, () => hand(g, H.PINTYA.skin, { f: [[-30, 0.1], [-16, 0.05], [-4, 0.05], [10, 0.1]], th: [-54, 0.05] }, { ink: 3.2, wrap: true }));
    actor(g, (q) => at(q, 520, y, 1, -3 - tap * 1.2, () => T.phone(q, 720, 1160, 10, (z) => paidScreen(z, 660, 1060, f * 0.5))), { drop: [26, 18] });
    for (let i = 0; i < 4; i++) paint(g, tube([[126 - i * 3, y + 150 + i * 112], [190 - i * 3, y + 134 + i * 112], [250 - i * 3, y + 144 + i * 112]], [94, 92, 72], 0.8), H.PINTYA.skin, { ink: 8.5, seed: 456 + i, sz: 70 });
    thwack(g, 520, y + 350, 90, tap > 0 ? 1 - tap : -1, "#F52879", 4);
  });
};
export const DRAW3 = { E01_14: weep, E01_15: cardman, E01_16: drops, E01_17: samosa, E01_18: signal, E01_19: phoneInsert };
void person; void extra; type _P = P; void (0 as unknown as _P);
