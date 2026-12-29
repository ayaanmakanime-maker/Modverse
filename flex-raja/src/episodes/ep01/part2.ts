/** 12–23 s: he leans in and tells it. Three flash cuts on torn tickets: the wedding, the rod, the press. */
import { type Shot } from "../../core/stage";
import { type G, type P, INK, PAL, LT, at, brush, circ, clamp, curve, dab, dots, ease, ellipse, flat, hash, lerp, mix, paint, pool, rgba, actor, tube, layerOf, tint, stamp, withLight, clipTo } from "../../core/paint";
import { VIS, curls } from "../../cast/face";
import * as H from "../../cast/heads";
import { person, raghuC, aaiC, pintyaC, BANDH, type Body } from "../../cast/body";
import { hand, bandaged, HP } from "../../cast/hands";
import { marigold, garland } from "../../props/flowers";
import * as T from "../../props/things";
import * as HL from "../../sets/hall";
import * as PL from "../../sets/places";
import { extra } from "../../cast/extras";
import * as FX from "../../fx/portal";
import { blink, rag, headR, impact, thwack, warmWall, speedLines, ticket, type Ctx } from "./kit";

/** The hall behind a close-up: the same wall, lights thrown out of focus into flat paint blobs. */
export const NIGHT = ["#4a2570", "#a34a80"], RUST = ["#6d2418", "#d9702c"], RANI = ["#6d1240", "#d8406e"];
export function softHall(c: Ctx, dx = 0, col = NIGHT) {
  c.layer(0.35, (g) => {
    warmWall(g, col[0], col[1], 4); HL.grille(g, 90 + dx, 140, 760, 900, -0.12, "#ffcf8a", 0.18, 7); g.fillStyle = rgba("#1f6fd0", 0.75); flat(g, [[-200, -200], [1300, -200], [1300, 96], [1090, 150], [840, 92], [560, 158], [300, 96], [60, 150], [-200, 90]], mix("#2f7fd6", col[0], 0.35), 0.5);
    // somewhere to stand: skirting board and a floor running away to the wall
    const Y = 1530, fl = mix("#b9a7d6", col[0], 0.42); g.fillStyle = fl; g.fillRect(-300, Y, 1700, 700); flat(g, [[-300, Y + 210], [1400, Y + 150], [1400, 2300], [-300, 2300]], mix("#8f7bb8", col[0], 0.5), 0.3);
    for (let i = -6; i <= 6; i++) brush(g, [[540 + dx * 0.5 + i * 118, Y], [540 + dx * 0.5 + i * 330, 2260]], 4.5, { seed: 60 + i, col: mix("#4a3578", col[0], 0.4), taper: [0.1, 0.1], boil: 0 });
    flat(g, [[-300, Y - 54], [1400, Y - 54], [1400, Y], [-300, Y]], mix("#007D78", col[0], 0.35)); brush(g, [[-300, Y - 54], [1400, Y - 54]], 7, { seed: 58, col: mix("#ffecc6", col[0], 0.3), taper: [0, 0], boil: 0 }); brush(g, [[-300, Y], [1400, Y]], 8, { seed: 59, taper: [0, 0], boil: 0 });
    for (let k = 0; k < 6; k++) for (let i = 0; i < 6 + (k % 2) * 2; i++) { const x = 20 + k * 208 + dx + Math.sin(c.d * 0.06 + k) * (2 + i), y = 118 + i * 46, r = 29 - i; flat(g, circ(x, y, r), mix("#ff9d16", col[0], 0.3), 1); flat(g, circ(x - 7, y - 8, r * 0.55), mix("#ffd36b", col[0], 0.18), 1); }
    for (let i = 0; i < 9; i++) { const x = 40 + i * 130 + dx, y = 238 + 46 * Math.sin(i * 1.1), on = (i + (c.F >> 3)) % 3; pool(g, x, y, 80, 80, ["#ffd36b", "#ff9fc4", "#8fd8ff"][i % 3], on ? 0.7 : 0.3); flat(g, circ(x, y, 24), ["#ffd36b", "#ff9fc4", "#8fd8ff"][i % 3], 1); }
  });
}
/** Aai standing behind, chewing. s: scale. */
export function aaiBehind(c: Ctx, g: G, x: number, y: number, s: number, e: Record<string, unknown> = {}, b: Partial<Body> = {}) {
  const ch = Math.sin(c.d * 0.42); person; at(g, x, y, s, 0, () => person(g, aaiC, { hL: [-60, -70], hR: [70, -60], bL: 1, bR: -1, handL: HP.fist, handR: HP.fist, head: { y: Math.abs(ch) * 3 }, ...b, face: { t: -0.1, m: c.say("aai", { ...VIS.X, s: -0.5, o: 0.05 + 0.05 * Math.abs(ch) }), paan: 0.9 + 0.15 * ch, ll: 0.6, lr: 0.6, bl: [0, 0.2], br: [0.3, 0.1], ...e } }));
}
/** Raghu's elbow pushed at the lens: n 0..1. Body units, called from after(). */
function elbow(g: G, sR: P, n: number) {
  const E: P = [lerp(214, 196, n), lerp(-60, 4, n)], W = lerp(120, 236, n);
  paint(g, tube([[70, -96], [140, -72], [E[0] - 10, E[1] - 20]], [66, 84, W * 0.7], 1), BANDH, { ink: 6, seed: 301, hc: "#d667c9", sz: 100 }); at(g, 62, -100, 0.86, -74, () => hand(g, H.RAGHU.skin, HP.fist, { ink: 5.6, flip: true }));
  paint(g, tube([[sR[0] - 6, sR[1] - 6], [lerp(sR[0], E[0], 0.5) + 10, lerp(sR[1], E[1], 0.5) - 10], E], [84, lerp(96, 130, n), W], 1), BANDH, { ink: 7, seed: 302, hc: "#d667c9", sz: 170 });
  for (let i = 0; i < 4; i++) { const a = 0.6 + i * 0.75; brush(g, [[E[0] + Math.cos(a) * W * 0.13, E[1] + Math.sin(a) * W * 0.13], [E[0] + Math.cos(a) * W * 0.36, E[1] + Math.sin(a) * W * 0.36]], 5.4, { seed: 303 + i, taper: [0.1, 0.8] }); }
}
/* 9 — come here, listen */
const lean: Shot["draw"] = (c) => {
  const n1 = c.hit(8, 7), n2 = c.hit(16, 9), n = Math.max(n1, n2 * 0.92), inn = c.k(18, 30), L = c.loud("raghu"); c.shake(8, 5, 10); c.shake(16, 6, 12); c.cam.z = 1 + 0.07 * c.k1(16, c.n, ease.sine);
  softHall(c); c.layer(0.6, (g) => { aaiBehind(c, g, 860, 1330, 1.12, { t: 0.5, ix: -0.4, ll: 0.55, lr: 0.55 }); g.fillStyle = rgba("#4a2570", 0.3); g.fillRect(-300, -300, 1700, 2600); });
  c.layer(1, (g) => actor(g, (g) => at(g, lerp(430, 468, inn), lerp(1770, 1800, inn), lerp(1.96, 2.12, inn), -5 * n, () => person(g, raghuC, {
    noR: true, neck: [lerp(-16, 14, inn) - n * 14, -286], sh: [6, 16], hL: [-190, 120], bL: 1, head: { r: lerp(-8, 9, inn) + 3 * L, x: 10 * inn, y: 10 * inn },
    face: rag(c, { t: lerp(-0.35, 0.05, inn), p: 0.1 * inn, m: { ...VIS.E, o: 0.12, s: 0.7 }, ix: c.d < 6 ? -0.8 : 0, bl: [0.75 + 0.3 * n, -0.1], br: [0.1, 0.35], ll: 1.02 * blink(c, 5, 27), lr: 0.78 * blink(c, 5, 27), cheek: 0.35, hair: n * 24 }),
    after: (g, J) => elbow(g, J.sR, clamp(n + 0.15)),
  })), { drop: [26, 14] }));
};
/* ---------- the wedding ---------- */
const safa = (g: G) => { paint(g, [[-110, -56], [-118, -120], [-60, -186], [30, -200], [104, -160], [118, -100], [108, -58], [0, -86]], "#F52879", { ink: 6, seed: 310, hc: "#ff9fc4", round: 0.8, in: (g) => { for (let i = 0; i < 4; i++) brush(g, [[-130, -80 - i * 24], [0, -110 - i * 30], [130, -70 - i * 28]], 5, { seed: 311 + i }); } }); paint(g, [[10, -196], [34, -262], [58, -196]], PAL.gold, { ink: 5, seed: 316, round: 0.4 }); flat(g, circ(34, -186, 12), "#c21f3a", 1); for (const s of [-1, 1]) for (let i = 0; i < 5; i++) marigold(g, s * (98 - i * 3), -40 + i * 34, 15, i + 3, 3); };
function couple(g: G, c: Ctx, snap: boolean) {
  const d = c.d, bob = Math.sin(d * 0.3) * 4, lift = snap ? 1 : Math.abs(Math.sin(d * 0.24));
  // two men and the iron box, half behind the groom
  at(g, 716, 640 - lift * 10, 0.74, -3, () => extra(g, 23, { t: 0.3, p: 0.1, ix: snap ? -0.9 : 0.6, m: VIS.X, bl: [0, 0.7], br: [0, 0.7], ll: snap ? 1.3 : 0.9, lr: snap ? 1.3 : 0.9 }, { kind: 0, cloth: "#3d3a63" })); at(g, 1000, 650 - lift * 16, 0.76, 3, () => extra(g, 31, { t: -0.45, m: snap ? VIS.O : VIS.S, bl: [0.2, 0.6], br: [0.2, 0.6], ix: -0.4 }, { kind: 2, cloth: "#29405a" }));
  at(g, 868, 880 - lift * 14, 1.02, -2 + Math.sin(d * 0.24) * 2, () => PL.ironBox(g)); for (const [x, s] of [[716, 1], [1016, -1]] as [number, number][]) at(g, x, 902 - lift * 14, 0.72, s * 30, () => hand(g, "#a3623a", HP.grip, { ink: 6, flip: s < 0 }));
  // throne
  paint(g, [[40, 1240], [30, 720], [90, 640], [230, 620], [330, 560], [430, 620], [580, 640], [640, 720], [630, 1240]], "#c21f3a", { ink: 8, seed: 318, sz: 260, hc: "#ff6a5a" }); brush(g, [[36, 1230], [30, 720], [90, 640], [230, 620], [330, 560], [430, 620], [580, 640], [640, 720], [632, 1230]], 24, { col: "#ffc23a", seed: 319, taper: [0, 0] });
  at(g, 208, 880 + bob, 0.96, -2, () => { extra(g, 14, { t: 0.16, m: { ...VIS.X, s: -0.2 }, bl: [0.2, 0.1], br: [0.2, 0.1] }, { kind: 4, cloth: "#c21f3a", shades: true }); garland(g, [[-96, 170], [-60, 330], [0, 400], [60, 330], [96, 170]], 20, 4, { ink: 4 }); flat(g, circ(-22, 52, 9), PAL.gold, 1); });
  at(g, 470, 868 - bob, 0.98, 2, () => { extra(g, 8, { t: -0.1, m: { ...VIS.E, s: 1 }, cheek: 0.6, bl: [0.8, -0.2], br: [0.8, -0.2] }, { kind: 0, cloth: "#fff0c8" }); safa(g); garland(g, [[-96, 170], [-60, 330], [0, 400], [60, 330], [96, 170]], 20, 9, { ink: 4 }); });
  paint(g, [[-120, 1200], [700, 1200], [720, 1500], [-140, 1500]], "#ffc23a", { ink: 8, seed: 321, round: 0.03, sz: 200, in: (g) => { for (let i = 0; i < 7; i++) brush(g, [[-60 + i * 116, 1210], [-66 + i * 118, 1500]], 6, { seed: 322 + i, taper: [0.1, 0.3] }); } }); garland(g, [[-130, 1206], [70, 1290], [280, 1206], [490, 1290], [706, 1206]], 24, 6, { ink: 5 });
}
/** Raghu from behind, camera at his eye. His own right hand is lost in the garland wound round it. */
function shooter(g: G, c: Ctx, flash: number) {
  const s = Math.sin(c.d * 0.3) * 5; actor(g, (g) => at(g, 560, 1760 + s, 1.7, 2, () => {
    at(g, -30, -500, 1.15, 0, () => T.flashCamera(g, 5, flash));
    paint(g, tube([[-110, -210], [-206, -300], [-118, -430]], [92, 78, 60], 0.7), BANDH, { ink: 6, seed: 330, hc: "#d667c9" }); at(g, -112, -440, 0.86, 18, () => hand(g, H.RAGHU.skin, HP.tap, { ink: 5.6 }));
    paint(g, tube([[120, -210], [226, -290], [120, -416]], [92, 78, 60], 0.7), BANDH, { ink: 6, seed: 331, hc: "#d667c9" }); for (let i = 0; i < 7; i++) marigold(g, 92 + 26 * Math.cos(i * 0.9), -440 + 34 * Math.sin(i * 0.9), 27, i, 4);
    paint(g, [[-40, -300], [-126, -262], [-160, -160], [-150, 200], [150, 200], [166, -160], [130, -262], [40, -300]], BANDH, { ink: 7, seed: 332, sz: 240, hc: "#d667c9", ang: 84, in: (g) => { brush(g, [[0, -290], [4, 0], [0, 200]], 5, { seed: 333 }); } }); garland(g, [[124, -262], [40, -140], [-60, 0], [-140, 90]], 28, 5, { ink: 4.5 });
    paint(g, tube([[0, -286], [0, -340]], [76, 74], 0), H.RAGHU.skin, { ink: 6, seed: 334, shade: 1.6 }); paint(g, [[-52, -300], [52, -300], [60, -262], [-60, -262]], BANDH, { ink: 5, seed: 337, round: 0.4 }); at(g, 0, -420, 0.98, 0, () => { paint(g, [[-96, -40], [-80, 56], [80, 56], [96, -40], [60, -120], [-60, -120]], "#3a1a45", { ink: 0, seed: 335 }); curls(g, [[-84, 34, 36], [-28, 56, 40], [34, 56, 40], [86, 34, 36], [-100, -24, 40], [-44, 6, 46], [16, 10, 48], [74, 0, 44], [104, -34, 38], [-84, -84, 42], [-26, -58, 50], [36, -56, 50], [86, -92, 42], [-44, -124, 44], [8, -128, 48], [54, -130, 42]], "#45203f", 6, 336); });
  }), { drop: [20, 12] });
}
/* 10 — flash cut: the wedding */
const wedding: Shot["draw"] = (c) => {
  const FL = 24, f = c.f, snap = f >= FL; c.cam.r = -1.6;
  if (!snap) { c.cam.z = 1.02 + 0.05 * c.k1(0, FL, ease.sine); c.layer(0.6, (g) => PL.weddingPlate(g)); c.layer(0.8, (g) => couple(g, c, false)); c.layer(1.05, (g) => shooter(g, c, f >= FL - 1 ? 1 : 0)); }
  else { // what the plate kept: the two men, the box, the bride looking straight at us
    const p = c.k1(FL, c.n, ease.sine), z = lerp(1.18, 1.5, c.k1(FL + 4, FL + 16)); c.cam.z = z + p * 0.05; c.cam.x = lerp(0, 226, c.k1(FL + 4, FL + 16)); c.cam.y = lerp(-140, -190, c.k1(FL + 4, FL + 16));
    c.layer(0.9, (g) => PL.weddingPlate(g)); c.layer(1, (g) => couple(g, c, true)); c.post.mono = 0.78; c.post.gain = 1.05 + 1.5 * c.hit(FL, 7); c.post.slip = 10 * c.hit(FL, 6);
    c.layer(1, (g) => dots(g, [-200, -100, 1300, 1500], [540, 200], [540, 1500], 0.02, 0.3, INK, 17, 24));
  }
  ticket(c, -1.6);
};
/* 11 — the rod */
const rod: Shot["draw"] = (c) => {
  const HIT = 46, f = c.f, up = c.k(10, 32), sw = c.k1(HIT - 3, HIT, ease.in), rec = f - HIT, k = rec < 0 ? 0 : Math.exp(-rec * 0.12); c.cam.r = 1.8; c.shake(HIT, 12, 40); c.cam.z = 1.02 + 0.1 * c.k1(0, HIT, ease.sine);
  const two = rec >= 0 && rec < 4;
  if (two) c.layer(0.5, (g) => impact(g, 560, 720, rec < 2 ? "#FFECC6" : "#E3261B", rec < 2 ? "#E3261B" : "#21132E", 3 + rec)); else c.layer(0.5, (g) => { PL.weddingPlate(g); g.fillStyle = rgba("#2a1040", 0.36 + 0.2 * up); g.fillRect(-300, -300, 1700, 2600); });
  // somebody large, back-lit
  c.layer(0.85, (g) => { const S = (q: G) => at(q, 660, 1330, 1.34, 6 - 10 * sw, () => { const hx = lerp(lerp(150, 240, up), -170, sw), hy = lerp(lerp(-120, -560, up), -450, sw); person(q, pintyaC, { neck: [-30 * sw, -320], hR: [hx, hy], bR: 1, hL: [hx - 70, hy + 50], bL: -1, handL: HP.grip, handR: HP.grip, face: { t: -0.3 }, inR: (g) => paint(g, tube([[0, 70], [0, -40], [0, -420]], [30, 30, 30], 0), "#8fa0c8", { ink: 6, seed: 340 }) }); }); const L = layerOf(g, S); stamp(g, tint(L, "#ff9a3a"), -7, -6, 0.9); stamp(g, tint(L, "#1b0f2a")); });
  c.layer(1, (g) => actor(g, (g) => at(g, 470 - k * 60, 1690 + k * 50, 1.66, -k * 16, () => person(g, raghuC, {
    neck: [-k * 60, -286 + k * 30], hL: rec < 0 ? [-92, -370] : [-230, -300], bL: rec < 0 ? -1 : 1, handL: "none", hR: rec < 0 ? [104, -376] : [240, -330], bR: rec < 0 ? 1 : -1, rR: rec < 0 ? 44 : 0, handR: rec < 0 ? HP.tap : HP.claw, drag: -k,
    face: rec < 0 ? { t: 0.1, burnt: "R", m: { ...VIS.X, s: 0.8 }, ll: 0.05, lr: 0.9, bl: [-0.4, 0.4], br: [0.7, 0], cheek: 0.5 } : { t: -0.2, p: 0.6 * k, burnt: "R", m: { ...VIS.AA, o: 0.7 + 0.5 * k, tb: 1 }, ll: 1.35, lr: 1.35, ir: 0.45, bl: [1.1, -0.9], br: [1.1, -0.9], cheek: k, hair: -60 * k, blood: clamp(rec / 6) }, head: { r: -k * 18, x: -k * 40, y: k * 34, s: 1 - 0.05 * k },
    after: (g) => { if (rec < 0) { at(g, -4, -420, 0.96, 0, () => T.flashCamera(g, 5, 0)); for (let i = 0; i < 6; i++) marigold(g, -70 + 26 * Math.cos(i), -392 + 30 * Math.sin(i), 25, i, 4); } else for (let i = 0; i < 6; i++) marigold(g, -230 + 26 * Math.cos(i), -300 + 30 * Math.sin(i), 25, i, 4); },
  })), { drop: [20, 12] }));
  if (rec >= 0) c.layer(1.1, (g) => { at(g, lerp(470, 190, clamp(rec / 14)), 940 + rec * 14 + rec * rec * 1.6, 1.5, -rec * 17, () => T.flashCamera(g, 5, rec < 2 ? 1 : 0)); thwack(g, 560, 700, 330, rec / 9, PAL.gold, 7); for (let i = 0; i < 9; i++) marigold(g, 540 + (hash(i) - 0.5) * 80 * rec, 900 - 34 * rec + (2 + hash(i + 4) * 3) * rec * rec * 0.8, 34, i, 5, rec * 0.4); });
  c.post.slip = 12 * c.hit(HIT, 7); ticket(c, 1.8);
};
/* 12 — "with a rod." */
const deadpan: Shot["draw"] = (c) => {
  const L = c.loud("raghu"), z = c.k(0, 5, ease.back); softHall(c, -60, RANI); c.cam.z = 1 + 0.03 * c.k1(0, c.n, ease.sine);
  c.layer(1, (g) => actor(g, (g) => at(g, 470, lerp(2120, 2030, z), lerp(2.15, 2.5, z), -5, () => person(g, raghuC, { hL: [-170, 60], bL: 1, hR: [170, 60], bR: -1, sh: [10, 10], head: { r: 1 + 2 * L, s: 1.04 }, face: rag(c, { t: 0, p: 0.12, m: { ...VIS.X, s: -0.3 }, ll: 0.74 * blink(c, 20), lr: 0.74 * blink(c, 20), bl: [0, 0.05], br: [0.55 + L * 0.3, -0.05], ix: 0, iy: 0 }), ink: 5.6 })), { drop: [26, 14] }));
};
/* 13 — the press: blood, lightning, and his hands going into his own printed face */
const press: Shot["draw"] = (c) => {
  const CUT = 20, f = c.f, B1 = 8, B2 = 38, fl = Math.max(c.hit(B1, 6), c.hit(B2, 8)); c.cam.r = -1.4; c.post.gain = 1 + 0.55 * fl;
  if (f < CUT) {
    const drop = c.k1(5, 13, ease.in), sway = Math.sin(c.d * 0.35) * 5; c.cam.z = 1.03 + 0.08 * c.k1(0, CUT, ease.sine);
    c.layer(0.5, (g) => { PL.pressPlate(g); if (c.hit(B1, 5) > 0.15) PL.bolt(g, 850, 120, 430, 4, 20); PL.rain(g, c.f, 26, "#a9d6ff", 0.5); });
    const body = (g: G, armsOnly = false) => at(g, 540, 1290, 1.42, -8 + sway * 0.4, () => person(g, raghuC, { armsOnly, neck: [-20 + sway, -250], hL: [-210, -46], bL: 1, handL: "none", hR: [214, -40], bR: -1, handR: HP.flat, rR: 40, drag: 0.4, head: { r: -9 + sway, y: 40, x: -14 }, face: { t: -0.15, p: 0.75, burnt: "R", blood: 1, m: { ...VIS.E, o: 0.3, s: -0.8 }, ll: 0.42, lr: 0.3, bl: [0.3, -0.8], br: [0.2, -0.8], ir: 0.8, hair: 12 }, after: (g) => { for (let i = 0; i < 7; i++) marigold(g, -214 + 30 * Math.cos(i * 0.9), -56 + 26 * Math.sin(i * 0.9), 25, i, 4); } }));
    c.layer(1, (g) => actor(g, (q) => body(q), { drop: [16, 12] }));
    c.layer(1, (g) => at(g, 540, 1270, 1, 0, () => PL.pressMachine(g, c.f * 0.16, (q) => at(q, 0, 120, 0.94, 0, () => { headR(q, { ...HL.PRINT, ll: 1.05, lr: 1.05 }, 6); }))));
    c.layer(1, (g) => { actor(g, (q) => body(q, true), { drop: [12, 10] }); if (drop < 1 && f >= 5) { const y = lerp(860, 1400, drop); paint(g, [[500, y - 40], [516, y - 4], [500, y + 14], [484, y - 4]], PAL.blood, { ink: 5, seed: 5, tex: 0 }); } });
  } else {
    const t = f - CUT, sink = c.k(CUT + 14, CUT + 34, ease.in), touch = c.k(CUT + 2, CUT + 9), bloom = c.k(CUT, CUT + 8, ease.out), z = c.k1(CUT, c.n, ease.sine); c.cam.z = 1.02 + 0.16 * z; c.shake(B2, 14, 16);
    c.layer(0.8, (g) => { g.fillStyle = "#12304f"; g.fillRect(-300, -300, 1700, 2600); for (let i = 0; i < 24; i++) dab(g, -200 + 1500 * hash(i), 2000 * hash(i + 9), 300, 60, -10, i % 2 ? "#1d4a70" : "#0b2038", 0.5, i, 12); at(g, 540, 250, 1.35, 0, () => { paint(g, tube([[-600, -120], [600, -120]], [240, 240], 0, 2), "#c21f3a", { ink: 9, seed: 212, sz: 220, hc: "#ff6a5a" }); dab(g, -40, -190, 900, 26, 0, "#ffb3a0", 0.7, 214); }); });
    c.layer(1, (g) => {
      paint(g, [[70, 330], [1010, 330], [1080, 1790], [0, 1790]], "#fff0d2", { ink: 9, seed: 353, round: 0.01, sc: "#c5a9c9", sz: 400 }); for (let i = 0; i < 3; i++) flat(g, circ(150 + i * 60, 1690, 24), ["#00a9d6", "#F52879", "#ffc20e"][i], 1);
      const face = (q: G) => at(q, 540, 940, 2.55, 0, () => headR(q, { ...HL.PRINT, ll: 1.1, lr: 1.1, iy: 0.4, m: { ...VIS.X, s: 0.3, o: sink * 0.4 }, blood: 0 }, 5.4)); if (sink > 0.02) FX.separated(g, face, sink * 0.9, t * 0.3, f === B2 + 2); else face(g);
      dots(g, [0, 330, 1080, 1790], [540, 1700], [540, 300], 0.16, 0.02, INK, 17, 24);
      // blood, blooming into the wet ink
      const R = 40 + 62 * bloom; flat(g, Array.from({ length: 20 }, (_, i) => { const a = (i / 20) * 6.283, r = R * (0.7 + 0.5 * hash(i + 3)); return [548 + Math.cos(a) * r, 1056 + Math.sin(a) * r * 0.8 + (hash(i + 3) > 0.75 && Math.sin(a) > 0 ? 70 * bloom : 0)] as P; }), rgba("#E3261B", 0.92), 1); flat(g, ellipse(530, 1040, R * 0.24, R * 0.16), "#ff8a6a", 1); for (let i = 0; i < 7; i++) flat(g, circ(548 + (hash(i) - 0.5) * 520 * bloom, 1050 + (hash(i + 8) - 0.5) * 420 * bloom, 8 + 12 * hash(i + 2)), "#E3261B", 1);
      const mk = (x: number, y: number, s: number) => { if (sink <= 0.02) return; for (let r = 3; r > 0; r--) brush(g, ellipse(x, y, (84 + r * 42) * (0.6 + sink * 0.6), (40 + r * 22) * (0.6 + sink * 0.6), 20), 9 - r * 1.6, { closed: true, seed: 360 + r + (t >> 1), col: ["#21132E", "#F52879", "#00a9d6"][r - 1] }); flat(g, ellipse(x, y, 96 * (0.5 + sink * 0.6), 44 * (0.5 + sink * 0.6)), "#1a0c26", 1); void s; };
      const HX = [330, 760], HY = [860, 850], from = [1900, 1900];
      for (const i of [0, 1]) { const y = lerp(from[i], HY[i] + 120, touch), wx = HX[i] + (i ? 60 : -60) * (1 - touch) + Math.sin(f * 2.1 + i) * 5 * touch, dive = sink * 330; mk(wx, HY[i] + 60, sink);
        g.save(); if (sink > 0.02) { const cy = HY[i] + 62; g.beginPath(); g.rect(-400, cy, 1900, 2000); g.clip(); }
        const wy = y - dive + 90; paint(g, tube([[wx + (i ? 150 : -150), wy + 1000], [wx + (i ? 60 : -60), wy + 420], [wx, wy + 40]], [300, 250, 176], 0.7), BANDH, { ink: 9, seed: 364 + i, hc: "#d667c9", sz: 220 }); paint(g, [[wx - 100, wy + 34], [wx + 100, wy + 34], [wx + 106, wy + 84], [wx - 106, wy + 84]], PAL.gold, { ink: 8, seed: 366, round: 0.1 });
        if (i === 0) at(g, wx, wy + 40, 2.3, 6, () => hand(g, H.RAGHU.skin, HP.claw, { ink: 4.6, flip: true })); else for (let q = 0; q < 12; q++) marigold(g, wx + 78 * Math.cos(q * 1.1) * (0.4 + 0.6 * hash(q)), wy - 60 + 96 * Math.sin(q * 1.1), 58, q, 6); g.restore(); }
      if (f >= B2) { FX.splash(g, 540, 960, 760, (f - B2) / 22, 5); }
    });
    if (c.hit(B2, 4) > 0.3) c.post.mono = 1;
    c.post.slip = 10 * c.hit(B2, 8);
  }
  ticket(c, -1.4, "#d9f0ff");
};
/* 14 — "Mother's watching, too." */
const mother: Shot["draw"] = (c) => {
  const L = c.loud("raghu"), sl = c.k(0, 5, ease.back), look = c.k(16, 20); softHall(c); c.cam.z = 1.02 + 0.05 * c.k1(0, c.n, ease.sine);
  c.layer(0.8, (g) => actor(g, (g) => aaiBehind(c, g, 838, 1440, 1.5, { t: -0.12, ix: -0.05, ll: 0.62 * blink(c, 10), lr: 0.62 * blink(c, 10) }), { drop: [20, 12] }));
  c.layer(1.05, (g) => actor(g, (g) => at(g, lerp(60, 200, sl), 1880, 2.1, 4, () => person(g, raghuC, { neck: [30, -286], w: 0.9, hL: [-170, 60], bL: 1, hR: [196, -300 - L * 8], bR: 1, handR: HP.flat, rR: -6, head: { r: 6, x: 0 }, face: rag(c, { t: 0.34 - look * 0.1, m: { ...VIS.E, o: 0.1 }, ix: lerp(-0.2, 0.95, look), iy: -0.1 * look, bl: [0.5, -0.4], br: [0.7, -0.3], ll: 1.05, lr: 1.05, cheek: 0.2 }) })), { drop: [26, 14] }));
};
export const PART2: Shot[] = [
  { id: "E01_09", from: 288, to: 332, action: "रघु कोहनी मारकर दर्शक को पास बुलाए", draw: lean },
  { id: "E01_10", from: 332, to: 382, action: "फ़्लैश कट १: शादी; दूल्हे के पीछे दो आदमी और लोहे का बक्सा; काला चश्मा पहनी दुल्हन", draw: wedding },
  { id: "E01_11", from: 382, to: 434, action: "फ़्लैश कट २: पीछे से रॉड", draw: rod },
  { id: "E01_12", from: 434, to: 462, action: "लेंस में सपाट चेहरा: रॉड से", draw: deadpan },
  { id: "E01_13", from: 462, to: 520, action: "फ़्लैश कट ३: प्रेस पर ख़ून, बिजली, हाथ अपने छपे चेहरे में धँसे", draw: press },
  { id: "E01_14", from: 520, to: 552, action: "माँ पीछे पान चबाती देख रही है", draw: mother },
];
void curve; void ease; void LT; void withLight; void clipTo; void bandaged; void speedLines;
