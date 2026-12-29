/** 23–34 s: Bhau weeps for the crowd. Glycerine, a pocketed samosa, a credit card man, and a paid-for call recording. */
import { type Shot } from "../../core/stage";
import { type G, type P, INK, PAL, at, brush, circ, clamp, dab, dots, ease, ellipse, flat, hash, lerp, lettering, paint, pool, rgba, actor, tube } from "../../core/paint";
import { VIS } from "../../cast/face";
import * as H from "../../cast/heads";
import { person, raghuC, aaiC, bhauC, pintyaC, SAFARI, tie, badgeAt, type Joints } from "../../cast/body";
import { hand, HP } from "../../cast/hands";
import * as T from "../../props/things";
import * as HL from "../../sets/hall";
import { backView, extra } from "../../cast/extras";
import { blink, rag, headR, iris, warmWall, thwack, fore } from "./kit";
import { softHall, RUST } from "./part2";

/** Bhau's own mourning badge: Raghu's face, printed small. */
export const bhauBadge = (g: G, J: Joints, ink = 6) => { const b = badgeAt(J); at(g, b[0], b[1] - 22, 1, 0, () => T.badge(g, 46, ink, (q) => headR(q, HL.PRINT, 6))); };
export const micStand = (g: G, x: number, y: number, s: number, foot: number) => { brush(g, [[x, y + 40 * s], [x, foot]], 17 * s, { seed: 402, taper: [0, 0] }); brush(g, [[x - 3 * s, y + 40 * s], [x - 3 * s, foot]], 6 * s, { col: "#b9aee0", seed: 403, taper: [0, 0], boil: 0 }); at(g, x, y, s, 0, () => T.mic(g, 6)); };
/* 15 — the performance */
const weep: Shot["draw"] = (c) => {
  const L = c.loud("bhau"), sob = Math.sin(c.f * 0.9) * (0.4 + 0.6 * L), five = c.k(26, 32, ease.back) * (1 - c.k(58, 66)), dabb = c.k(58, 68), x = lerp(-140, 1230, c.k1(8, c.n + 10, ease.lin)), hop = Math.abs(Math.sin(c.d * 0.42)) * 22;
  c.cam.z = 1.02 + 0.05 * c.k1(0, c.n, ease.sine);
  c.layer(0.5, (g) => HL.stagePlate(g)); c.layer(0.6, (g) => at(g, 470, 560, 0.86, -0.6, () => HL.flexBanner(g, clamp((x - 520) / 480, -1, 1), 0.75)));
  c.layer(1, (g) => {
    actor(g, (g) => at(g, 600, 1540 + sob * 3, 1.36, 0, () => person(g, bhauC, {
      neck: [sob * 5, -300 + Math.abs(sob) * 7], sh: [10 + sob * 12, 10 - sob * 8], hL: [lerp(-96, -236, five), lerp(-120, -372, five)], bL: five > 0.4 ? -1 : 1, handL: five > 0.4 ? HP.open : HP.relax, rL: five * 8, flipL: true, hR: [lerp(86, 92, dabb), lerp(-120, -392, dabb)], bR: dabb > 0.4 ? 1 : -1, handR: HP.grip, inR: (g) => at(g, 0, -40, 0.95, 180, () => T.hankie(g, 6, sob)),
      head: { r: sob * 2.6 - 3, y: Math.abs(sob) * 5 }, face: { t: -0.12, p: -0.12 - 0.2 * L, m: c.say("bhau", { ...VIS.S, s: -0.9 }), bl: [0.7 + 0.3 * L, -0.95], br: [0.7 + 0.3 * L, -0.95], ll: 0.32 + 0.3 * five, lr: 0.32 + 0.3 * five, cheek: 0.4 + 0.3 * L, tear: 0.1, iy: -0.4 },
      mid: (g, J) => { tie(g, J, 6, undefined, sob * 0.4); bhauBadge(g, J); },
    })), { drop: [18, 12] }); micStand(g, 470, 1270, 1.05, 1920);
  });
  // two uninvited guests cross in front; the printed eyes go with them
  c.layer(1.12, (g) => { for (let i = 0; i < 4; i++) at(g, 40 + i * 330, 1650 + (i % 2) * 40 + Math.sin(c.d * 0.2 + i) * 3, 0.94, 0, () => backView(g, i * 3 + 2, 0)); actor(g, (g) => { at(g, x - 190, 1620 + hop * 0.6, 0.98, 6, () => { H.aaiBack(g, {}, 6); H.aai(g, { t: 0.82, ll: 0.6, lr: 0.6, paan: 0.9, m: { ...VIS.X, s: -0.4 } }, { ink: 6 }); paint(g, [[-60, 120], [-170, 190], [-200, 400], [200, 400], [170, 190], [60, 120]], "#30409f", { ink: 6, seed: 410, hc: "#7f8fe8" }); }); at(g, x, 1600 - hop, 1.02, 9, () => { paint(g, [[-50, 120], [-170, 190], [-200, 400], [200, 400], [170, 190], [50, 120]], "#7a2f9e", { ink: 6, seed: 411, hc: "#d667c9" }); headR(g, { t: 0.86, p: -0.1, burnt: "L", blood: 1, ix: 0.2, iy: -0.7, m: { ...VIS.X, s: 0.5 }, bl: [0.8, 0], br: [0.8, 0], ll: 1.15, lr: 1.15, hair: hop * 0.5 }, 6); }); }, { drop: [14, 10] }); for (let i = 0; i < 4; i++) at(g, 190 + i * 330, 1800 + (i % 2) * 30, 1.02, 0, () => backView(g, i * 5 + 1, 0)); });
  if (c.f < 13) iris(c, 560, 1010, 60 + 1500 * c.k1(0, 13, ease.in), c.f * 0.05);
};
/* 16 — what is in the hankie */
const drops: Shot["draw"] = (c) => {
  const sq = Math.max(c.hit(8, 8), c.hit(20, 8), c.hit(32, 9)), wet = clamp(0.2 + 0.28 * c.k(10, 14) + 0.3 * c.k(22, 26) + 0.4 * c.k(34, 38)), sob = Math.sin(c.f * 0.9); c.cam.z = 1.02 + 0.05 * c.k1(0, c.n, ease.sine);
  c.layer(0.4, (g) => { warmWall(g, "#ffb03a", "#e8543a", 9); for (let i = 0; i < 12; i++) { const a = i * 0.5236; flat(g, [[540, 300], [540 + Math.cos(a) * 1800, 300 + Math.sin(a) * 1800], [540 + Math.cos(a + 0.16) * 1800, 300 + Math.sin(a + 0.16) * 1800]], rgba("#fff0a0", 0.4)); } });
  c.layer(0.8, (g) => actor(g, (g) => at(g, 590, 1530 + sob * 3, 2.35, 0, () => person(g, bhauC, { hL: [-236, 30], bL: 1, handL: "none", hR: [238, 56], bR: -1, handR: "none", head: { r: 4 + sob, x: 6 }, face: { t: 0.1, p: 0.5, m: c.say("bhau", { ...VIS.S, s: 0.5 }), ix: -0.3, iy: 0.95, ll: 0.62 * blink(c, 27), lr: 0.62 * blink(c, 27), bl: [0.3, 0.4], br: [0.9, 0], cheek: 0.4, tear: 0.3 }, mid: (g, J) => { tie(g, J, 5.6); bhauBadge(g, J, 5.6); }, ink: 5.6 })), { drop: [22, 14] }));
  c.layer(1, (g) => {
    // the hankie waits, held in a fat fist
    actor(g, (g) => { at(g, 806, 1500, 1, 0, () => { paint(g, tube([[330, 520], [230, 300], [70, 110]], [330, 290, 210], 0.7), H.BHAU.skin, { ink: 9, seed: 420, sz: 220 }); at(g, 40, 96, 2.5, -48, () => hand(g, H.BHAU.skin, HP.pinch, { ink: 4.2, flip: true })); at(g, -90, -40 + sob * 4, 2.7, 6, () => T.hankie(g, 4, sob * 0.4, wet)); }); }, { drop: [20, 14] });
    // bottle
    actor(g, (g) => at(g, 286, 1190 + sq * 10, 1, 15 + sq * 5, () => { at(g, 40, 330, 3.1, -6, () => hand(g, H.BHAU.skin, { f: [[-24, 0.1], [-10, 0.05], [6, 0.08], [22, 0.15]], th: [-58, 0.1], back: false }, { ink: 3.8 })); at(g, 0, 0, 2.6, 0, () => T.glycerine(g, 4, sq)); for (let i = 0; i < 3; i++) paint(g, tube([[-250 - i * 4, 256 - i * 92], [-196, 240 - i * 92], [-156 + sq * 10, 248 - i * 92]], [74, 72, 60], 0.8), H.BHAU.skin, { ink: 8.5, seed: 424 + i, sz: 60 }); }), { drop: [20, 14] });
    for (const a of [9, 21, 33]) { const t = (c.f - a) / 9; if (t < 0 || t > 1) continue; const x = lerp(412, 722, t), y = 772 + 190 * t + 460 * t * t; paint(g, [[x - 14, y - 22], [x + 13, y - 10], [x + 17, y + 15], [x - 7, y + 14]], "#dff6ff", { ink: 6, seed: a, sc: "#6d8fc0" }); }
  });
};
/* 17 — Pintya: samosa away, eyes on Raghu */
const samosa: Shot["draw"] = (c) => {
  const see = c.k(5, 8), lower = c.k(9, 16), tuck = c.k1(16, 21, ease.inOut), pat = c.d > 20 ? Math.sin(c.f * 2) * 5 : 0, ch = c.d < 6 ? Math.abs(Math.sin(c.d * 1.4)) : 0; c.cam.z = 1.02 + 0.06 * c.k1(0, c.n, ease.sine);
  softHall(c, 0, RUST); c.layer(0.6, (g) => { at(g, 200, 1300, 0.8, 0, () => extra(g, 12, { t: 0.4, ll: 0.7, lr: 0.7 }, { kind: 3, long: true })); g.fillStyle = rgba("#7a2f1c", 0.4); g.fillRect(-300, -300, 1700, 2600); });
  c.layer(1, (g) => actor(g, (g) => at(g, 540, 1800, 2.1, 0, () => person(g, pintyaC, { hR: [lerp(92, 80, lower) + 16 * tuck, lerp(-292, -374, lower) + 104 * tuck], bR: -1, absR: lerp(-64, -180, lower), handR: HP.grip, hL: [-190, 40], bL: 1, handL: HP.fist, inR: (g) => { if (tuck < 0.55) at(g, 0, -112, 1.06, 8, () => T.samosa(g, 5.5, 1)); },
    mid: (g, J) => { void J; paint(g, [[40, -196], [146, -196], [140, -70], [94, -50], [48, -70]], "#0a7a74", { ink: 6, seed: 430, hc: "#6fd6b4", round: 0.15 }); }, after: (g, J) => { if (lower > 0.3) { at(g, J.wR[0], J.wR[1], pintyaC.hs, lerp(-64, -180, lower), () => { if (tuck < 0.55) at(g, 0, -112, 1.06, 8, () => T.samosa(g, 5.5, 1)); hand(g, H.PINTYA.skin, HP.grip, { ink: 5.8, flip: true, wrap: true }); }); } if (lower > 0.7) { flat(g, [[40, -190 + pat], [146, -190 + pat], [140, -64], [94, -44], [48, -64]], "#0a7a74", 0.15); paint(g, [[36, -196 + pat], [150, -196 + pat], [144, -66 + pat], [94, -40 + pat], [44, -66 + pat]], "#0c8f86", { ink: 6, seed: 431, hc: "#6fd6b4", round: 0.15 }); if (tuck > 0.8) flat(g, ellipse(94, -112, 30, 22), rgba("#c98a2a", 0.55), 1); } },
    head: { r: -2 }, face: { t: lerp(0.15, -0.35, see), m: ch ? { ...VIS.O, o: ch * 0.4 } : { ...VIS.X, s: 0.25 }, cheek: ch * 0.8, bl: [0.2 + 0.9 * see, 0], br: [0.2 + 0.9 * see, 0], ll: 0.9 + 0.4 * see, lr: 0.9 + 0.4 * see, ir: 1 - 0.35 * see, ix: -0.8 * see } })), { drop: [22, 14] }));
};
/* 18 — "did it come?" "only the credit-card man came." */
const cardman: Shot["draw"] = (c) => {
  const LA = c.loud("aai"), LR = c.loud("raghu"), ask = c.k(0, 4) * (1 - c.k(18, 24)), fall = c.k(56, 64), ch = Math.sin(c.d * 0.42), look = c.k(16, 20); c.cam.z = 1.02 + 0.06 * c.k1(0, c.n, ease.sine); c.cam.x = 26 * c.k1(12, 30);
  softHall(c, 40); c.layer(0.6, (g) => { at(g, 80, 1220, 0.78, 0, () => extra(g, 5, { t: 0.2, m: VIS.X }, { kind: 1, long: true })); at(g, 960, 1210, 0.8, 0, () => extra(g, 21, { t: -0.3 }, { kind: 0, long: true })); g.fillStyle = rgba("#4a2570", 0.38); g.fillRect(-300, -300, 1700, 2600); });
  c.layer(1, (g) => {
    actor(g, (g) => at(g, 760, 1650, 1.86, 0, () => person(g, aaiC, { hL: [-34, -76], hR: [62, -64], bL: 1, bR: -1, handL: HP.relax, handR: HP.relax, head: { r: -3 + 3 * LA + 4 * look, x: -10 * LA, y: Math.abs(ch) * 4 }, face: { t: lerp(-0.05, -0.32, look), p: 0.05, m: c.say("aai", { ...VIS.X, s: -0.5, o: 0.05 * Math.abs(ch) }), paan: 1.1 + 0.1 * ch, ll: 0.6 * blink(c, 10, 52), lr: 0.6 * blink(c, 10, 52), ix: lerp(0.1, -0.7, look) * (1 - fall), bl: [0.1 + 0.4 * LA, 0.1], br: [0.4 + 0.5 * LA, 0] } })), { drop: [20, 14] });
    actor(g, (g) => at(g, 272, 1670, 1.88, 0, () => person(g, raghuC, { neck: [10 + 14 * ask, -286 + 10 * fall], sh: [16 * ask - 8 * fall, 16 * ask - 8 * fall], hL: [-160, -10], bL: 1, hR: [lerp(150, 180, ask), lerp(-20, -150, ask)], bR: -1, handR: ask > 0.4 ? HP.beckon : HP.relax, rR: -20 * ask, head: { r: 6 * ask - 5 * fall, x: 12 * ask, y: 8 * fall }, face: rag(c, { t: lerp(0.5, 0.2, fall), p: 0.25 * fall, m: { ...VIS.X, s: lerp(0.55, -0.9, fall) }, ix: lerp(0.75, 0, fall), iy: 0.5 * fall, bl: [lerp(0.9, 0.2, fall), lerp(-0.1, -0.8, fall)], br: [lerp(1.1, 0.2, fall), lerp(-0.1, -0.8, fall)], ll: lerp(1.15, 0.68, fall) * blink(c, 34, 62), lr: lerp(1.15, 0.68, fall) * blink(c, 34, 62), cheek: 0.2 + 0.2 * LR }) })), { drop: [20, 14] });
  });
  fore(c, [60, 420, 800, 1090], 1800);
};
/* 19 — the signal, and what is on the phone */
export const paidScreen = (g: G, w: number, h: number, t: number) => {
  flat(g, [[-w / 2, -h / 2], [w / 2, -h / 2], [w / 2, h / 2], [-w / 2, h / 2]], "#fff4dd"); flat(g, [[-w / 2, -h / 2], [w / 2, -h / 2], [w / 2, -h / 2 + h * 0.15], [-w / 2, -h / 2 + h * 0.15]], "#007D78");
  const L = (s: string, x: number, y: number, z: number, c: string, f = "Baloo") => lettering(g, s, x, y, z, { col: c, edgeW: 0, drop: [0, 0], plate: null, font: f }); L("कॉल रिकॉर्डर", 0, -h * 0.42, h * 0.062, "#fff4dd");
  const row = (y: number, on: number) => paint(g, [[-w * 0.45, y - h * 0.105], [w * 0.45, y - h * 0.105], [w * 0.45, y + h * 0.105], [-w * 0.45, y + h * 0.105]], on ? "#FF9D16" : "#eadcc8", { ink: 5, seed: 440 + on, round: 0.06, tex: 0.3 });
  row(-h * 0.17, 0); L("पैसे मिल गए", 0, -h * 0.17, h * 0.1, "#007D78"); row(h * 0.08, 1); L("सबूत वाला कॉल", 0, h * 0.08, h * 0.08, "#21132E");
  flat(g, circ(0, h * 0.33, h * 0.085), "#E3261B", 1); flat(g, [[-h * 0.026, h * 0.33 - h * 0.042], [h * 0.05, h * 0.33], [-h * 0.026, h * 0.33 + h * 0.042]], "#fff4dd"); for (let i = 0; i < 17; i++) { if (Math.abs(i - 8) < 3) continue; const x = -w * 0.42 + (i / 16) * w * 0.84, a = h * 0.016 + h * 0.035 * Math.abs(Math.sin(i * 1.7 + t * 0.9)); flat(g, [[x - 5, h * 0.33 - a], [x + 5, h * 0.33 - a], [x + 5, h * 0.33 + a], [x - 5, h * 0.33 + a]], i * 2 < t ? "#F52879" : "#9d8bb5"); }
};
const signal: Shot["draw"] = (c) => {
  const CUT = 10;
  if (c.f < CUT) {
    const up = c.k(1, 5, ease.back), fl = c.d > 5 ? Math.sin(c.f * 2.2) : 0; c.cam.z = 1.04 + 0.05 * c.k1(0, CUT);
    c.layer(0.4, (g) => { warmWall(g, "#ffb03a", "#e8543a", 9); at(g, 300, 520, 1.5, -2, () => HL.flexBanner(g, 1, 0.4)); g.fillStyle = rgba("#7a1238", 0.42); g.fillRect(-300, -300, 1700, 2600); });
    c.layer(1, (g) => actor(g, (g) => at(g, 640, 1760, 2.05, 0, () => person(g, bhauC, { hL: [lerp(-190, -238, up), lerp(-80, -352, up)], bL: up > 0.4 ? -1 : 1, rL: 14 + fl * 12, flipL: true, handL: { f: [[-3, 1], [2, 1], [7, 1], [22, 0, 1.05]], th: [14, 0.8], back: true }, hR: [110, -40], bR: -1, head: { r: -4 }, face: { t: 0.32, m: { ...VIS.S, w: 1.15, s: 0.2 }, ix: 1, ll: 0.62, lr: 0.62, bl: [0, 0.95], br: [0.1, 0.8], cheek: 0.6, tear: 0.4 }, mid: (g, J) => { tie(g, J, 6); bhauBadge(g, J); }, ink: 6 })), { drop: [24, 14] }));
    return;
  }
  const t = c.f - CUT, tap = c.hit(CUT + 5, 5), inn = c.k1(CUT, CUT + 4, ease.out); c.cam.z = 1.02 + 0.05 * c.k1(CUT, c.n);
  c.layer(0.4, (g) => { warmWall(g, "#0a5f63", "#0c8f86", 5); for (let i = 0; i < 8; i++) brush(g, [[-200, 200 + i * 240], [540, 270 + i * 240], [1300, 200 + i * 240]], 40, { col: i % 2 ? "#ffc23a" : "#0a4f55", seed: 446 + i, taper: [0, 0], boil: 0 }); });
  c.layer(1, (g) => { const y = lerp(1100, 860, inn); at(g, 760, y + 700, 4.3, -20, () => hand(g, H.PINTYA.skin, { f: [[-30, 0.1], [-16, 0.05], [-4, 0.05], [10, 0.1]], th: [-54, 0.05] }, { ink: 3.2, wrap: true })); actor(g, (g) => at(g, 500, y, 1, -4 - tap * 1.2, () => T.phone(g, 700, 1160, 10, (q) => paidScreen(q, 640, 1060, t + 4))), { drop: [26, 18] }); at(g, 812 - tap * 12, y + 880 + 120 * (1 - c.k(CUT, CUT + 5)), 3.5, -30, () => hand(g, H.PINTYA.skin, HP.point, { ink: 3.4 })); thwack(g, 500, y + 352, 90, tap > 0 ? 1 - tap : -1, "#F52879", 4); });
};
export const PART3: Shot[] = [
  { id: "E01_15", from: 552, to: 632, action: "भाऊ मंच पर रोए; बैनर की आँखें रघु-आई का पीछा करें", draw: weep },
  { id: "E01_16", from: 632, to: 680, action: "रूमाल में ग्लिसरीन; शीशी का लेबल पढ़ा जाए", draw: drops },
  { id: "E01_17", from: 680, to: 706, action: "पिंट्या रघु को देखे, समोसा जेब में", draw: samosa },
  { id: "E01_18", from: 706, to: 790, action: "रघु: आए? आई: क्रेडिट कार्ड वाला आया", draw: cardman },
  { id: "E01_19", from: 790, to: 816, action: "भाऊ का इशारा; पिंट्या का फ़ोन", draw: signal },
];
void INK; void PAL; void SAFARI; void dab; void dots; void hash; void pool;
type _P = P; void (0 as unknown as _P);
