/** Act two: he draws us close and tells it. The wedding, the rod, the press. */
import { type Shot } from "../../core/stage";
import { type G, type P, INK, PAL, at, brush, circ, clamp, dab, dots, ease, ellipse, flat, hash, lerp, paint, rgba, actor, tube, layerOf, tint, stamp } from "../../core/paint";
import { VIS, curls } from "../../cast/face";
import * as H from "../../cast/heads";
import { person, raghuC, aaiC, pintyaC, BANDH, type Body } from "../../cast/body";
import { hand, HP } from "../../cast/hands";
import { act, stand, floorFor } from "../../cast/act";
import { marigold, garland } from "../../props/flowers";
import * as T from "../../props/things";
import * as HL from "../../sets/hall";
import * as PL from "../../sets/places";
import { extra } from "../../cast/extras";
import * as FX from "../../fx/portal";
import { headR, impact, thwack, ticket, room, halo, sign, type Ctx } from "./kit";
import { RF } from "./part1";

/* 8 — come here, listen */
const lean: Shot["draw"] = (c) => {
  const S = 1.72, FL = floorFor(raghuC, 720, S); c.cam.z = 1 + 0.07 * c.k1(18, 34) + 0.02 * c.k1(34, c.n, ease.sine);
  room(c, { z: 1.6, x: 60, blur: 11, dim: 0.34 }); halo(c, 500, 760, 640, "#ffb45a", 0.4);
  const nud = (a: number) => Math.exp(-Math.pow((c.f - a) / 2.2, 2)), n = nud(6) + nud(13);
  const p = act(c, [
    [0, { x: 520, y: FL, s: S, hL: [-128, 40], hR: [132, -24], handR: HP.fist, eR: [1, -0.1], lean: [-10, 0], bend: -6, tilt: 5, dir: 0.1, head: { r: -4 }, face: { ...RF, t: -0.35, m: { ...VIS.X, s: 0.6 }, ix: -0.8, bl: [0.8, 0], br: [0.3, 0.2] } }],
    [4, { face: { t: 0.1, ix: 0, bl: [0.9, 0], br: [0.4, 0.2] } }, 7],
    [19, { x: 500, s: S * 1.07, y: floorFor(raghuC, 748, S * 1.07), lean: [18, 12], bend: 12, hR: [186, -300], handR: HP.flat, eR: [0.9, 1], rR: 8, head: { r: 6, x: 6 }, face: { t: 0.02, m: { ...VIS.X, s: 0.3 }, bl: [0.6, 0.1], br: [0.5, 0.1] } }, 12],
    [44, { lean: [6, 16], head: { r: 2 }, face: { bl: [0.2, 0.4], br: [0.7, 0], ix: 0.15 } }, 10]], { who: "raghu", seed: 1 });
  p.lean = [p.lean![0] + 20 * n, p.lean![1] + 3 * n]; p.hR = [p.hR![0] + 16 * n, p.hR![1] - 14 * n]; p.sh = [p.sh![0], p.sh![1] + 16 * n]; p.face!.bl = [p.face!.bl![0] + 0.3 * n, p.face!.bl![1]];
  c.layer(1, (g) => actor(g, (q) => stand(q, raghuC, p), { drop: [26, 14] }));
};
/** Raghu's head from behind. */
export const backHair = (g: G) => { paint(g, [[-96, -40], [-80, 56], [80, 56], [96, -40], [60, -120], [-60, -120]], "#3a1a45", { ink: 0, seed: 335 }); curls(g, [[-84, 34, 36], [-28, 56, 40], [34, 56, 40], [86, 34, 36], [-100, -24, 40], [-44, 6, 46], [16, 10, 48], [74, 0, 44], [104, -34, 38], [-84, -84, 42], [-26, -58, 50], [36, -56, 50], [86, -92, 42], [-44, -124, 44], [8, -128, 48], [54, -130, 42]], "#45203f", 6, 336); };
/* ---------- the wedding ---------- */
const safa = (g: G) => { paint(g, [[-110, -56], [-118, -120], [-60, -186], [30, -200], [104, -160], [118, -100], [108, -58], [0, -86]], "#F52879", { ink: 6, seed: 310, hc: "#ff9fc4", round: 0.8, in: (g) => { for (let i = 0; i < 4; i++) brush(g, [[-130, -80 - i * 24], [0, -110 - i * 30], [130, -70 - i * 28]], 5, { seed: 311 + i }); } }); paint(g, [[10, -196], [34, -262], [58, -196]], PAL.gold, { ink: 5, seed: 316, round: 0.4 }); flat(g, circ(34, -186, 12), "#c21f3a", 1); for (const s of [-1, 1]) for (let i = 0; i < 5; i++) marigold(g, s * (98 - i * 3), -40 + i * 34, 15, i + 3, 3); };
function couple(g: G, c: Ctx, snap: boolean) {
  const bob = Math.sin(c.f * 0.13) * 4, lift = snap ? 1 : Math.abs(Math.sin(c.f * 0.1));
  // two men and the iron box, half behind the groom
  at(g, 716, 640 - lift * 10, 0.74, -3, () => extra(g, 23, { t: 0.3, p: 0.1, ix: snap ? -0.9 : 0.6, m: VIS.X, bl: [0, 0.7], br: [0, 0.7], ll: snap ? 1.3 : 0.9, lr: snap ? 1.3 : 0.9 }, { kind: 0, cloth: "#3d3a63" })); at(g, 1000, 650 - lift * 16, 0.76, 3, () => extra(g, 31, { t: -0.45, m: snap ? VIS.O : VIS.S, bl: [0.2, 0.6], br: [0.2, 0.6], ix: -0.4 }, { kind: 2, cloth: "#29405a" }));
  at(g, 868, 880 - lift * 14, 1.02, -2 + Math.sin(c.f * 0.1) * 2, () => PL.ironBox(g)); for (const [x, s] of [[716, 1], [1016, -1]] as [number, number][]) at(g, x, 902 - lift * 14, 0.72, s * 30, () => hand(g, "#a3623a", HP.grip, { ink: 6, flip: s < 0 }));
  // throne
  paint(g, [[40, 1240], [30, 720], [90, 640], [230, 620], [330, 560], [430, 620], [580, 640], [640, 720], [630, 1240]], "#c21f3a", { ink: 8, seed: 318, sz: 260, hc: "#ff6a5a" }); brush(g, [[36, 1230], [30, 720], [90, 640], [230, 620], [330, 560], [430, 620], [580, 640], [640, 720], [632, 1230]], 24, { col: "#ffc23a", seed: 319, taper: [0, 0] });
  at(g, 208, 880 + bob, 0.96, -2, () => { extra(g, 14, { t: 0.16, m: { ...VIS.X, s: -0.2 }, bl: [0.2, 0.1], br: [0.2, 0.1] }, { kind: 4, cloth: "#c21f3a", shades: true }); garland(g, [[-96, 170], [-60, 330], [0, 400], [60, 330], [96, 170]], 20, 4, { ink: 4 }); flat(g, circ(-22, 52, 9), PAL.gold, 1); });
  at(g, 470, 868 - bob, 0.98, 2, () => { extra(g, 8, { t: -0.1, m: { ...VIS.E, s: 1 }, cheek: 0.6, bl: [0.8, -0.2], br: [0.8, -0.2] }, { kind: 0, cloth: "#fff0c8" }); safa(g); garland(g, [[-96, 170], [-60, 330], [0, 400], [60, 330], [96, 170]], 20, 9, { ink: 4 }); });
  paint(g, [[-120, 1200], [700, 1200], [720, 1500], [-140, 1500]], "#ffc23a", { ink: 8, seed: 321, round: 0.03, sz: 200, in: (g) => { for (let i = 0; i < 7; i++) brush(g, [[-60 + i * 116, 1210], [-66 + i * 118, 1500]], 6, { seed: 322 + i, taper: [0.1, 0.3] }); } }); garland(g, [[-130, 1206], [70, 1290], [280, 1206], [490, 1290], [706, 1206]], 24, 6, { ink: 5 });
}
function shooter(g: G, c: Ctx, flash: number) {
  const s = Math.sin(c.f * 0.12) * 4; actor(g, (g) => at(g, 560, 1760 + s, 1.7, 2, () => {
    at(g, -30, -500, 1.15, 0, () => T.flashCamera(g, 5, flash));
    paint(g, tube([[-110, -210], [-206, -300], [-118, -430]], [92, 78, 60], 0.7), BANDH, { ink: 6, seed: 330, hc: "#d667c9" }); at(g, -112, -440, 0.86, 18, () => hand(g, H.RAGHU.skin, HP.tap, { ink: 5.6 }));
    paint(g, tube([[120, -210], [226, -290], [120, -416]], [92, 78, 60], 0.7), BANDH, { ink: 6, seed: 331, hc: "#d667c9" }); for (let i = 0; i < 7; i++) marigold(g, 92 + 26 * Math.cos(i * 0.9), -440 + 34 * Math.sin(i * 0.9), 27, i, 4);
    paint(g, [[-40, -300], [-126, -262], [-160, -160], [-150, 200], [150, 200], [166, -160], [130, -262], [40, -300]], BANDH, { ink: 7, seed: 332, sz: 240, hc: "#d667c9", ang: 84, in: (g) => { brush(g, [[0, -290], [4, 0], [0, 200]], 5, { seed: 333 }); } }); garland(g, [[-124, -262], [-40, -140], [60, 0], [140, 90]], 28, 5, { ink: 4.5 });
    paint(g, tube([[0, -286], [0, -340]], [76, 74], 0), H.RAGHU.skin, { ink: 6, seed: 334, shade: 1.6 }); paint(g, [[-52, -300], [52, -300], [60, -262], [-60, -262]], BANDH, { ink: 5, seed: 337, round: 0.4 }); at(g, 0, -424, 0.86, 0, () => backHair(g));
  }), { drop: [20, 12] });
}
/* 9 — last night, through his camera */
const wedding: Shot["draw"] = (c) => {
  const FL = 34, f = c.f, snap = f >= FL; c.cam.r = -1.2;
  if (!snap) { c.cam.z = 1.02 + 0.05 * c.k1(0, FL, ease.sine); c.layer(0.6, (g) => PL.weddingPlate(g)); c.layer(0.8, (g) => couple(g, c, false)); c.layer(1.05, (g) => shooter(g, c, f >= FL - 1 ? 1 : 0)); }
  else { // the picture he took: a print with a white border. Somebody has been carrying something behind the groom.
    const mv = c.k1(FL + 10, FL + 26), ring = c.k1(FL + 24, FL + 36, ease.lin); c.cam.z = lerp(0.92, 1.42, mv); c.cam.x = lerp(0, 270, mv); c.cam.y = lerp(-60, -150, mv); c.cam.r = lerp(-3, -1, mv);
    c.screen((g) => { g.fillStyle = "#2a1040"; g.fillRect(0, 0, 1080, 1920); });
    c.layer(1, (g) => { paint(g, [[-46, 120], [1126, 120], [1126, 1700], [-46, 1700]], "#fff6e6", { ink: 9, seed: 40, round: 0, sz: 300, boil: 0 }); g.save(); g.beginPath(); g.rect(0, 170, 1080, 1360); g.clip(); PL.weddingPlate(g); couple(g, c, true); dots(g, [0, 170, 1080, 1530], [540, 200], [540, 1500], 0.02, 0.26, INK, 17, 24); g.restore(); });
    if (ring > 0) c.layer(1, (g) => { const n = Math.max(2, Math.round(40 * ring)), a: P[] = Array.from({ length: n }, (_, i) => { const q = -2.2 + (i / 39) * 6.7; return [866 + Math.cos(q) * (246 + i * 0.5), 776 + Math.sin(q) * (268 + i * 0.4)]; }); brush(g, a, 24, { col: "#E3261B", seed: 41, taper: [0.02, 0.05], boil: 0 }); });
    c.post.mono = 0.62 * c.k(FL, FL + 6); c.post.gain = 1.04 + 1.3 * c.hit(FL, 8);
  }
  ticket(c, -1.2); sign(c, "कल रात", "भाऊ की बेटी की शादी", 3, 40);
};
/* 10 — the rod */
const rod: Shot["draw"] = (c) => {
  const HIT = 54, f = c.f, rec = f - HIT, S = 1.42, FL = floorFor(raghuC, 800, S); c.cam.r = 1.2; c.shake(HIT, 12, 34); c.cam.z = 1.02 + 0.08 * c.k1(0, HIT, ease.sine);
  if (rec >= 0 && rec < 4) c.layer(0.5, (g) => impact(g, 560, 720, rec < 2 ? "#FFECC6" : "#E3261B", rec < 2 ? "#E3261B" : "#21132E", 3 + rec)); else room(c, { set: "wedding", z: 1.15, blur: 8, dim: 0.2 + 0.3 * c.k(8, 40), col: "#2a1040" });
  // somebody large, back-lit, takes his time
  const big = act(c, [
    [0, { x: 760, y: 2150, s: 1.36, hR: [150, 60], hL: [-150, 60], handL: HP.fist, handR: HP.grip, face: { t: -0.3 }, lean: [0, 0] }],
    [6, { x: 716, y: 2070 }, 20],
    [22, { hR: [170, -520], hL: [60, -500], handL: HP.grip, lean: [26, -8], bend: 14, head: { r: 5 }, rR: 26 }, 17],
    [HIT - 4, { hR: [-150, -330], hL: [-200, -290], lean: [-60, 26], bend: -20, head: { r: -8 }, rR: -60 }, 5]], { seed: 7, blink: false });
  big.inR = (g) => paint(g, tube([[0, 60], [0, -40], [0, -430]], [30, 30, 30], 0), "#8fa0c8", { ink: 6, seed: 340 });
  c.layer(0.85, (g) => { const L = layerOf(g, (q) => stand(q, pintyaC, big)); stamp(g, tint(L, "#ff9a3a"), -7, -6, 0.85); stamp(g, tint(L, "#1b0f2a")); });
  const cam = (g: G) => { at(g, 0, -424, 0.86, 0, () => T.flashCamera(g, 5, 0)); };
  c.layer(1, (g) => actor(g, (q) => stand(q, raghuC, act(c, [
    [0, { x: 470, y: FL, s: S, hL: [-84, -400], hR: [86, -404], handL: "none", handR: HP.grip, eL: [0.7, 1], eR: [0.7, 1], lean: [0, 0], dir: 0, face: { t: 0.05, burnt: "R", m: { ...VIS.X, s: 0.9 }, ll: 0.95, lr: 0.95, bl: [0.4, 0], br: [0.7, 0], cheek: 0.5 }, after: (z) => { if (rec < 0) { cam(z); at(z, 88, -404, raghuC.hs, -14, () => hand(z, H.RAGHU.skin, HP.grip, { ink: 5.8, flip: true })); at(z, -88, -400, 1, 0, () => { for (let i = 0; i < 7; i++) marigold(z, 26 * Math.cos(i * 0.9), 26 * Math.sin(i * 0.9), 25, i, 4); }); } else at(z, 0, 0, 1, 0, () => 0); } }],
    [18, { lean: [8, 4], bend: 5, head: { r: 4 } }, 14],
    [36, { lean: [-6, 0], bend: -4, head: { r: -3 } }, 14],
    [HIT, { x: 420, lean: [-60, 60], bend: -26, hip: [-14, 40], head: { r: -20, x: -20, y: 20 }, hL: [-230, -210], hR: [220, -250], handR: HP.claw, face: { t: -0.2, p: 0.4, m: { ...VIS.AA, o: 0.9 }, ll: 1.35, lr: 1.35, ir: 0.45, bl: [1.1, -0.9], br: [1.1, -0.9], cheek: 1, hair: -50, blood: 1 } }, 4],
    [HIT + 9, { x: 400, y: FL + 760, hip: [-30, 90], lean: [-90, 90], head: { r: -34, x: -30, y: 30 }, face: { ll: 0.1, lr: 0.1, m: { ...VIS.O, o: 0.3 } } }, 20]], { seed: 1, blink: rec < 0 })), { drop: [20, 12] }));
  if (rec >= 0) c.layer(1.1, (g) => { at(g, lerp(470, 200, clamp(rec / 14)), 820 + rec * 14 + rec * rec * 1.5, 1.4, -rec * 14, () => T.flashCamera(g, 5, rec < 2 ? 1 : 0)); thwack(g, 520, 610, 300, rec / 9, PAL.gold, 7); for (let i = 0; i < 7; i++) marigold(g, 420 + (hash(i) - 0.5) * 60 * rec, 800 - 28 * rec + (2 + hash(i + 4) * 3) * rec * rec * 0.8, 34, i, 5, rec * 0.3); });
  c.post.slip = 10 * c.hit(HIT, 7); c.post.fade = c.k1(HIT + 13, c.n - 1, ease.in); ticket(c, 1.2);
};
/* 11 — "With a rod." */
const deadpan: Shot["draw"] = (c) => {
  const S = 1.9, FL = floorFor(raghuC, 760, S); room(c, { z: 1.7, x: -60, blur: 12, dim: 0.42, col: "#4a1238" }); halo(c, 520, 760, 620, "#ff9f6a", 0.34); c.cam.z = 1 + 0.03 * c.k1(0, c.n, ease.sine);
  const rub = Math.sin(c.f * 0.5) * (c.f < 30 ? 1 : 0); const p = act(c, [
    [0, { x: 540, y: FL, s: S, hL: [-130, -440], eL: [1, 0.5], hR: [134, 40], lean: [0, 6], dir: 0, head: { r: 7 }, face: { ...RF, t: 0.05, p: 0.12, m: { ...VIS.X, s: -0.35 }, ll: 0.74, lr: 0.74, bl: [0, 0.05], br: [0.4, 0] } }],
    [8, { head: { r: 3, y: 5 }, face: { p: 0.22, br: [0.7, -0.05] } }, 8],
    [27, { head: { r: 5, y: 0 }, face: { p: 0.08, m: { ...VIS.X, s: -0.6 } } }, 10]], { who: "raghu", seed: 1, calm: 0.6 }); p.hL = [p.hL![0] + rub * 7, p.hL![1] + Math.abs(rub) * 5]; p.behind = "L";
  c.layer(1, (g) => actor(g, (q) => stand(q, raghuC, p), { drop: [26, 14] }));
};
/* 12 — the press: blood, lightning, and his hands going into his own printed face */
const press: Shot["draw"] = (c) => {
  const CUT = 40, f = c.f, B1 = 14, B2 = 66, fl = Math.max(c.hit(B1, 7), c.hit(B2, 9)); c.cam.r = -1.1; c.post.gain = 1 + 0.5 * fl;
  if (f < CUT) {
    const drop = c.k1(20, 30, ease.in); c.cam.z = 1.03 + 0.08 * c.k1(0, CUT, ease.sine);
    c.layer(0.5, (g) => { PL.pressPlate(g); if (c.hit(B1, 6) > 0.15) PL.bolt(g, 850, 120, 430, 4, 20); PL.rain(g, c.f, 26, "#a9d6ff", 0.45); });
    const b = act(c, [[0, { hL: [-206, -10], hR: [206, -10], handR: HP.flat, handL: "none", eL: [1, 0.1], eR: [1, 0.1], lean: [-26, 34], bend: -8, head: { r: -8, y: 26, x: -10 }, face: { t: -0.2, p: 0.6, burnt: "R", blood: 1, m: { ...VIS.E, o: 0.3, s: -0.8 }, ll: 0.5, lr: 0.36, bl: [0.3, -0.8], br: [0.2, -0.8] } }], [16, { lean: [14, 44], bend: 8, head: { r: 7, y: 34 }, face: { t: 0.05, p: 0.8, ll: 0.3, lr: 0.3 } }, 18]], { seed: 1, blink: false });
    const body = (g: G, armsOnly = false) => at(g, 540, 1300, 1.42, 0, () => person(g, raghuC, { ...b, neck: [b.lean![0], -292 + b.lean![1]], armsOnly, rR: 30, after: (q, J) => { for (let i = 0; i < 7; i++) marigold(q, J.wL[0] + 28 * Math.cos(i * 0.9), J.wL[1] + 6 + 24 * Math.sin(i * 0.9), 25, i, 4); } }));
    c.layer(1, (g) => actor(g, (q) => body(q), { drop: [16, 12] }));
    c.layer(1, (g) => at(g, 540, 1270, 1, 0, () => PL.pressMachine(g, c.f * 0.12, (q) => at(q, 0, 62, 0.8, 0, () => { headR(q, { ...HL.PRINT, ll: 1.05, lr: 1.05 }, 6); }))));
    c.layer(1, (g) => { actor(g, (q) => body(q, true), { drop: [12, 10] }); if (drop < 1 && f >= 20) { const y = lerp(880, 1400, drop); paint(g, [[540, y - 44], [558, y - 4], [540, y + 16], [522, y - 4]], PAL.blood, { ink: 5, seed: 5, tex: 0 }); } });
  } else {
    const sink = c.k1(CUT + 28, CUT + 52, ease.in), touch = c.k1(CUT + 5, CUT + 14, ease.out), bloom = c.k1(CUT, CUT + 12, ease.out); c.cam.z = 1.02 + 0.13 * c.k1(CUT, c.n, ease.sine); c.shake(B2, 14, 14);
    c.layer(0.8, (g) => { g.fillStyle = "#12304f"; g.fillRect(-300, -300, 1700, 2600); for (let i = 0; i < 24; i++) dab(g, -200 + 1500 * hash(i), 2000 * hash(i + 9), 300, 60, -10, i % 2 ? "#1d4a70" : "#0b2038", 0.5, i, 12); });
    c.layer(1, (g) => {
      paint(g, [[70, 300], [1010, 300], [1080, 1790], [0, 1790]], "#fff0d2", { ink: 9, seed: 353, round: 0.01, sc: "#c5a9c9", sz: 400 }); for (let i = 0; i < 3; i++) flat(g, circ(150 + i * 60, 1690, 24), ["#00a9d6", "#F52879", "#ffc20e"][i], 1);
      const face = (q: G) => at(q, 540, 940, 2.55, 0, () => headR(q, { ...HL.PRINT, ll: 1.1, lr: 1.1, iy: 0.4, m: { ...VIS.X, s: 0.3, o: sink * 0.4 }, blood: 0 }, 5.4)); if (sink > 0.02) FX.separated(g, face, sink * 0.8, (f - CUT) * 0.2, f === B2 + 2); else face(g);
      dots(g, [0, 330, 1080, 1790], [540, 1700], [540, 300], 0.16, 0.02, INK, 17, 24);
      const R = 40 + 62 * bloom; flat(g, Array.from({ length: 20 }, (_, i) => { const a = (i / 20) * 6.283, r = R * (0.7 + 0.5 * hash(i + 3)); return [548 + Math.cos(a) * r, 1056 + Math.sin(a) * r * 0.8 + (hash(i + 3) > 0.75 && Math.sin(a) > 0 ? 70 * bloom : 0)] as P; }), rgba("#E3261B", 0.92), 1); flat(g, ellipse(530, 1040, R * 0.24, R * 0.16), "#ff8a6a", 1); for (let i = 0; i < 7; i++) flat(g, circ(548 + (hash(i) - 0.5) * 520 * bloom, 1050 + (hash(i + 8) - 0.5) * 420 * bloom, 8 + 12 * hash(i + 2)), "#E3261B", 1);
      const mk = (x: number, y: number) => { if (sink <= 0.02) return; for (let r = 3; r > 0; r--) brush(g, ellipse(x, y, (84 + r * 42) * (0.6 + sink * 0.6), (40 + r * 22) * (0.6 + sink * 0.6), 20), 9 - r * 1.6, { closed: true, seed: 360 + r, col: ["#21132E", "#F52879", "#00a9d6"][r - 1] }); flat(g, ellipse(x, y, 96 * (0.5 + sink * 0.6), 44 * (0.5 + sink * 0.6)), "#1a0c26", 1); };
      const HX = [330, 760], HY = [860, 850];
      for (const i of [0, 1]) { const y = lerp(1900, HY[i] + 120, touch), wx = HX[i] + (i ? 60 : -60) * (1 - touch) + Math.sin(f * 0.9 + i) * 3 * touch, dive = sink * 330; mk(wx, HY[i] + 60);
        g.save(); if (sink > 0.02) { const cy = HY[i] + 62; g.beginPath(); g.rect(-400, cy, 1900, 2000); g.clip(); }
        const wy = y - dive + 90; paint(g, tube([[wx + (i ? 150 : -150), wy + 1000], [wx + (i ? 60 : -60), wy + 420], [wx, wy + 40]], [260, 220, 160], 0.7), BANDH, { ink: 9, seed: 364 + i, hc: "#d667c9", sz: 220 }); paint(g, [[wx - 92, wy + 34], [wx + 92, wy + 34], [wx + 98, wy + 84], [wx - 98, wy + 84]], PAL.gold, { ink: 8, seed: 366, round: 0.1 });
        if (i === 0) for (let q = 0; q < 12; q++) marigold(g, wx + 78 * Math.cos(q * 1.1) * (0.4 + 0.6 * hash(q)), wy - 60 + 96 * Math.sin(q * 1.1), 58, q, 6); else at(g, wx, wy + 40, 2.2, -4, () => hand(g, H.RAGHU.skin, HP.open, { ink: 4.6, flip: true })); g.restore(); }
      if (f >= B2) FX.splash(g, 540, 960, 700, (f - B2) / 26, 5);
    });
    if (c.hit(B2, 4) > 0.3) c.post.mono = 1; c.post.slip = 8 * c.hit(B2, 8);
  }
  ticket(c, -1.1, "#d9f0ff"); sign(c, "सुलू प्रेस", "उसी रात", 3, 38);
};
/** Aai standing behind with folded arms, chewing. */
export const FOLD: Body = { hL: [58, -96], hR: [-58, -84], handL: HP.fist, handR: HP.fist, eL: [0.8, 1], eR: [0.8, 1] };
/* 13 — "Mother's watching, too." */
const mother: Shot["draw"] = (c) => {
  const S = 1.66, SA = 1.3; room(c, { z: 1.6, x: 40, blur: 11, dim: 0.34 }); halo(c, 760, 700, 520, "#ff9fc4", 0.3); c.cam.z = 1.02 + 0.05 * c.k1(0, c.n, ease.sine);
  c.layer(0.85, (g) => actor(g, (q) => stand(q, aaiC, act(c, [[0, { x: 800, y: floorFor(aaiC, 720, SA), s: SA, ...FOLD, lean: [0, 0], tilt: -4, dir: -0.3, face: { t: -0.3, m: { ...VIS.X, s: -0.5 }, paan: 1, ll: 0.6, lr: 0.6, ix: -0.45, bl: [0, 0.2], br: [0.3, 0.1] } }], [27, { head: { r: -5 }, face: { br: [0.9, 0] } }, 8]], { seed: 2 })), { drop: [20, 12] }));
  c.layer(1.05, (g) => actor(g, (q) => stand(q, raghuC, act(c, [
    [0, { x: 250, y: floorFor(raghuC, 800, S), s: S, hL: [-120, 40], hR: [150, -380], handR: HP.flat, eR: [0.7, 1], rR: -8, lean: [10, 10], bend: 8, dir: 0.2, head: { r: 4 }, face: { ...RF, t: 0.1, m: { ...VIS.X, s: 0 }, ix: 0, bl: [0.6, -0.4], br: [0.7, -0.3] } }],
    [6, { lean: [-6, 14], head: { r: -5 }, face: { t: -0.05 } }, 9],
    [30, { face: { t: 0.5, ix: 0.95, m: { ...VIS.S, s: -0.5, o: 0.1 }, bl: [0.9, -0.5], br: [0.9, -0.5], ll: 1.2, lr: 1.2 }, head: { r: 3 }, lean: [-16, 12] }, 7]], { who: "raghu", seed: 1 })), { drop: [26, 14] }));
};
export const DRAW2 = { E01_08: lean, E01_09: wedding, E01_10: rod, E01_11: deadpan, E01_12: press, E01_13: mother };
type _C = Ctx; void (0 as unknown as _C);
