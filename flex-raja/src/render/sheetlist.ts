import { at, lettering, INK, PAL, type G } from "../core/paint";
import { board } from "./board";
import * as H from "../cast/heads";
import { VIS, type Face } from "../cast/face";
const label = (g: G, s: string, x: number, y: number, z = 34) => lettering(g, s, x, y, z, { col: INK, edgeW: 0, drop: [0, 0], plate: null, font: "Mukta" });
const HEADS: Record<string, { d: (g: G, e: Face) => void; b?: (g: G, e: Face) => void; x: Face[] }> = {
  raghu: { d: H.raghu, b: H.raghuBack, x: [
    { t: 0.55, burnt: "L", blood: 1, m: VIS.X }, { t: 0, burnt: "R", blood: 1, m: { ...VIS.X, s: 0.5 }, br: [0.6, 0] }, { t: -0.7, burnt: "L", blood: 1, m: VIS.AA, bl: [0.9, -0.2], br: [0.5, -0.3], ll: 1.3, lr: 1.3, ir: 0.8 },
    { t: 0.3, p: 0.1, burnt: "L", blood: 1, m: { ...VIS.S, s: 0.6 }, bl: [0.9, 0], br: [-0.4, 0.6], ll: 0.75, lr: 0.6, cheek: 0.6 }, { t: 0.2, burnt: "L", blood: 1, bend: 1, m: { ...VIS.E, s: -0.7 }, bl: [0.4, -0.9], br: [0.5, -0.9], ll: 0.1, lr: 1.2, cheek: 0.5 }, { t: 0, p: -0.4, burnt: "L", blood: 1, m: VIS.O, bl: [1, 0], br: [1, 0], ll: 1.3, lr: 1.3, ix: -0.6 }] },
  aai: { d: H.aai, b: H.aaiBack, x: [
    { t: 0.55, m: VIS.X, ll: 0.7, lr: 0.7, paan: 1 }, { t: 0, m: { ...VIS.X, s: -0.4 }, ll: 0.62, lr: 0.62, bl: [-0.2, 0.2], br: [0.5, 0.1], paan: -0.9 }, { t: -0.6, m: VIS.A, ll: 0.8, lr: 0.8, bl: [0.2, 0.5], br: [0.2, 0.5], paan: 0.7 },
    { t: 0.35, m: VIS.AA, ll: 1.2, lr: 1.2, bl: [0.3, 0.9], br: [0.3, 0.9] }, { t: -0.3, m: VIS.X, ll: 1.3, lr: 1.3, ir: 0.7, bl: [0.9, -0.2], br: [0.9, -0.2] }, { t: 0.4, m: { ...VIS.X, s: 0.7 }, ll: 0.5, lr: 0.5, cheek: 0.6, paan: 1 }] },
  bhau: { d: H.bhau, x: [
    { t: 0.5, m: VIS.X }, { t: 0, m: { ...VIS.O, s: -0.6 }, tear: 1, bl: [0.7, -1], br: [0.7, -1], ll: 0.7, lr: 0.7 }, { t: -0.6, m: { ...VIS.S, tb: 1 }, bl: [-0.4, 1], br: [-0.4, 1], ll: 0.7, lr: 0.7 },
    { t: 0.3, m: VIS.AA, bl: [1, -0.4], br: [1, -0.4], ll: 1.3, lr: 1.3, ir: 0.65, sweat: 1 }, { t: -0.2, m: { ...VIS.X, s: 0.9 }, cheek: 0.8, ll: 0.6, lr: 0.6 }, { t: 0.8, m: VIS.E }] },
  pintya: { d: H.pintya, x: [
    { t: 0.5, m: VIS.X }, { t: 0, m: { ...VIS.X, s: 0.6 }, bl: [0.4, -0.4], br: [0.4, -0.4], ll: 1.1, lr: 1.1 }, { t: -0.6, m: VIS.U, bl: [0.6, -0.3], br: [0.6, -0.3] },
    { t: 0.3, m: { ...VIS.S, s: -0.5 }, bl: [-0.4, 1], br: [-0.4, 1], ll: 0.8, lr: 0.8 }, { t: -0.2, m: VIS.O, ll: 1.3, lr: 1.3, ir: 0.7, bl: [1, 0], br: [1, 0], sweat: 1 }, { t: 0.7, m: VIS.E }] },
  pandit: { d: H.pandit, x: [
    { t: 0.4, m: VIS.X, glasses: 1 }, { t: -0.5, m: VIS.O, glasses: 1, ll: 1.3, lr: 1.3, bl: [1, 0], br: [1, 0] }, { t: 0.2, p: 0.5, m: VIS.U, ll: 0.6, lr: 0.6 }] },
};
export const SHEETS: Record<string, (s: number) => void> = {};
for (const [k, h] of Object.entries(HEADS)) SHEETS[k] = (s) => board(1230, h.x.length > 3 ? 860 : 440, s, `renders/sheet_${k}.png`, (g) => h.x.forEach((e, i) => at(g, 210 + (i % 3) * 405, 225 + Math.floor(i / 3) * 420, 1, 0, () => { h.b?.(g, e); h.d(g, e); })));
void label; void PAL;
import * as B from "../cast/body";
import { hand, bandaged, HP } from "../cast/hands";
import * as T from "../props/things";
import { garland, marigold, smoke } from "../props/flowers";
import { circ } from "../core/paint";
const RF: Face = { t: 0.5, burnt: "L", blood: 1, m: { ...VIS.S, s: 0.5 }, bl: [0.2, 0.2], br: [0.8, 0] };
SHEETS.raghu_body = (s) => board(2300, 1250, s, "renders/sheet_raghu_body.png", (g) => {
  at(g, 300, 640, 1, 0, () => B.person(g, B.raghuC, { hL: [-190, 40], hR: [150, -90], handL: HP.grip, face: RF, behind: "", dL: -1, dR: 1, inR: (q) => at(q, 0, -50, 0.8, 0, () => T.flashCamera(q)), handR: HP.grip }));
  at(g, 860, 640, 1, 0, () => B.person(g, B.raghuC, { w: 0.75, neck: [40, -280], fL: [-150, 470], fR: [130, 480], kL: -1, kR: -1, dL: 1, dR: 1, hL: [120, -250], hR: [230, -380], bL: -1, bR: 1, handR: HP.point, face: { ...RF, t: 0.8, m: VIS.AA }, drag: 1, head: { r: 6 } }));
  at(g, 1420, 640, 1, 0, () => B.person(g, B.raghuC, { w: 0.9, neck: [-30, -260], hip: [0, 60], fL: [-160, 480], fR: [150, 480], kL: 1, kR: -1, hL: [-240, -420], hR: [230, -420], bL: -1, bR: 1, handR: HP.open, face: { t: -0.3, burnt: "L", blood: 1, m: VIS.AA, ll: 1.3, lr: 1.3, bl: [1, 0], br: [1, 0] } }));
  at(g, 1980, 640, 1, 0, () => B.person(g, B.raghuC, { w: 0.72, hL: [-60, 10], hR: [170, -120], bL: 1, bR: -1, face: { ...RF, t: 0.95 }, dL: 1, dR: 1, handR: HP.relax }));
});
SHEETS.cast = (s) => board(2700, 1300, s, "renders/sheet_cast.png", (g) => {
  at(g, 300, 700, 1, 0, () => B.person(g, B.aaiC, { hL: [-150, -20], hR: [160, -330], bR: 1, handR: HP.grip, inR: (q) => at(q, 0, -40, 1, 0, () => T.chappal(q)), handL: HP.relax, face: { t: 0.3, m: { ...VIS.X, s: -0.3 }, ll: 0.6, lr: 0.6, paan: 0.8 } }));
  at(g, 950, 700, 1, 0, () => B.person(g, B.bhauC, { hL: [-230, -150], hR: [230, -180], bL: 1, handR: HP.open, handL: HP.fist, face: { t: 0.3, m: { ...VIS.O, s: -0.6 }, tear: 1, bl: [0.7, -1], br: [0.7, -1], ll: 0.7, lr: 0.7 }, mid: (q, J) => { B.tie(q, J, 6); const p = B.badgeAt(J); at(q, p[0], p[1], 1, 0, () => T.badge(q, 56, 5, (z) => { B; H.raghuBack(z, {}); H.raghu(z, { burnt: "R", m: { ...VIS.X, s: 0.5 } }); })); } }));
  at(g, 1720, 700, 1, 0, () => B.person(g, B.pintyaC, { hL: [-330, 40], hR: [320, -60], handL: HP.fist, handR: HP.grip, inR: (q) => T.knife(q), face: { t: -0.2, m: { ...VIS.X, s: 0.4 } } }));
  at(g, 2350, 720, 1, 0, () => B.person(g, B.panditC, { hL: [-60, -190], hR: [70, -190], handL: HP.pinch, handR: HP.pinch, face: { t: -0.3, glasses: 1, m: VIS.O } }));
});
SHEETS.hands = (s) => board(2000, 1000, s, "renders/sheet_hands.png", (g) => {
  Object.values(HP).forEach((h, i) => at(g, 130 + (i % 7) * 230, 260 + Math.floor(i / 7) * 280, 1.1, 0, () => hand(g, i % 2 ? H.AAI.skin : H.RAGHU.skin, h, { nails: i % 2 ? "#e0189a" : undefined })));
  at(g, 1760, 300, 1.2, 0, () => bandaged(g)); at(g, 1760, 620, 1.2, 0, () => bandaged(g, { flip: true, tail: 1 }));
  const L: ((q: G) => void)[] = [(q) => T.flashCamera(q), (q) => T.chappal(q), (q) => T.knife(q), (q) => T.samosa(q, 6, 1), (q) => T.mic(q), (q) => T.glycerine(q), (q) => T.hankie(q, 6, 0, 1), (q) => T.booklet(q, 6, (z) => { H.raghuBack(z, {}); H.raghu(z, { burnt: "R", m: { ...VIS.X, s: 0.5 } }); }), (q) => B.cooker(q, 6, 1), (q) => { T.diya(q, 1); at(q, 0, 120, 1, 0, () => T.agarbatti(q, 1)); }];
  L.forEach((f, i) => at(g, 110 + i * 196, 830, 0.8, 0, () => f(g)));
  garland(g, [[1300, 60], [1500, 160], [1700, 80]], 26, 3, { leaf: true }); marigold(g, 1880, 100, 60, 5); smoke(g, [[1500, 640], [1540, 520], [1460, 420], [1520, 300]], 40, 1); void circ;
});
import * as HL from "../sets/hall";
import * as PL from "../sets/places";
import { extra, backView } from "../cast/extras";
import * as FX from "../fx/portal";
SHEETS.sets = (s) => board(4400, 1920, s, "renders/sheet_sets.png", (g) => {
  const cell = (i: number, fn: () => void) => { g.save(); g.translate(i * 1100, 0); g.beginPath(); g.rect(0, 0, 1080, 1920); g.clip(); fn(); g.restore(); };
  cell(0, () => { HL.hallPlate(g); at(g, 540, 800, 1, 0, () => { HL.photo(g, "live"); HL.frameBox(g); HL.nameplate(g, 306); HL.frameGarland(g); }); at(g, 540, 1130, 1, 0, () => { HL.altar(g); HL.offerings(g, 1); }); HL.hallTop(g, 0); });
  cell(1, () => { HL.hallPlate(g); at(g, 540, 800, 1, 0, () => { HL.photo(g, "empty"); HL.frameBox(g); HL.frameGarland(g, 0, 1); }); at(g, 540, 1130, 1, 0, () => HL.altar(g)); at(g, 200, 1500, 0.8, 0, () => extra(g, 3, { t: 0.4 })); at(g, 800, 1560, 0.8, 0, () => extra(g, 11, { t: -0.4, m: VIS.O })); at(g, 520, 1640, 0.9, 0, () => extra(g, 6, { t: 0 })); });
  cell(2, () => { HL.stagePlate(g); at(g, 540, 560, 0.86, 0, () => HL.flexBanner(g, 0.5)); for (let i = 0; i < 5; i++) at(g, 90 + i * 230, 1560 + (i % 2) * 90, 0.9, 0, () => backView(g, i + 2, i % 2)); });
  cell(3, () => { PL.pressPlate(g); PL.bolt(g, 850, 140, 400, 4); at(g, 540, 1100, 1, 0, () => PL.pressMachine(g, 1, (q) => { at(q, 0, 120, 0.9, 0, () => { H.raghuBack(q, {}); H.raghu(q, HL.PRINT); }); })); PL.rain(g, 3); FX.flaps(g, 300, 1650, 120, 1); FX.splash(g, 800, 1650, 260, 0.5); });
});
SHEETS.wed = (s) => board(1080, 1920, s, "renders/sheet_wed.png", (g) => { PL.weddingPlate(g); at(g, 300, 1000, 1, 0, () => PL.ironBox(g)); at(g, 800, 700, 1, 0, () => FX.separated(g, (q) => { H.raghuBack(q, {}); H.raghu(q, HL.PRINT); }, 0.8)); at(g, 300, 600, 0.8, 0, () => extra(g, 4, { t: 0.3 }, { shades: true, kind: 4, cloth: "#c21f3a" })); });
