/** Act four: the polite killer. A selfie that is only glass, a booklet that is really printed, and a knife. */
import { type Shot } from "../../core/stage";
import { type G, type P, INK, PAL, at, brush, circ, clamp, ease, ellipse, flat, hash, lerp, lettering, paint, pool, rgba, actor, tube } from "../../core/paint";
import { VIS } from "../../cast/face";
import * as H from "../../cast/heads";
import { person, raghuC, pintyaC, BANDH } from "../../cast/body";
import { hand, bandaged, HP } from "../../cast/hands";
import { act, stand, floorFor, type Pose } from "../../cast/act";
import { marigold } from "../../props/flowers";
import * as T from "../../props/things";
import * as HL from "../../sets/hall";
import { extra } from "../../cast/extras";
import * as FX from "../../fx/portal";
import { headR, impact, thwack, warmWall, speedLines, room, halo, sign } from "./kit";
import { RF } from "./part1";

const shoe = (g: G, d: number) => { paint(g, [[-92 * d, 40], [-96 * d, -50], [-40 * d, -78], [10 * d, -62], [66 * d, -22], [120 * d, -10], [134 * d, 40]], "#2b2140", { ink: 7, seed: 500, sz: 90, hc: "#8c86c8" }); flat(g, ellipse(-34 * d, -66, 48, 14), "#120a1d", 1); paint(g, [[-100 * d, 34], [138 * d, 34], [134 * d, 54], [-96 * d, 54]], INK, { ink: 5, seed: 501, round: 0.1 }); for (let i = 0; i < 3; i++) brush(g, [[(6 + i * 20) * d, -56 + i * 12], [(24 + i * 20) * d, -30 + i * 10]], 5, { col: "#d9cfee", seed: 502 + i }); };
const knifeIn = (g: G) => at(g, 4, -46, 1.05, 0, () => T.knife(g, 5.5));
/** The mourner's hold on the booklet: palms behind the cover, thumbs on it. Booklet units. */
const HOLD = "#8f5230"; const grip = (g: G, front: boolean) => { for (const s of [-1, 1]) if (front) { paint(g, tube([[s * 158, 172], [s * 126, 132], [s * 88, 104]], [44, 36, 28], 0.95), HOLD, { ink: 5, seed: 570 + s, sz: 30 }); flat(g, ellipse(s * 92, 107, 9, 7), "#e8b48a", 1); } else paint(g, tube([[s * 190, 250], [s * 168, 180], [s * 126, 112]], [96, 104, 84], 0.9), HOLD, { ink: 5.5, seed: 574 + s, sz: 60 }); };
const SWEET = { m: { ...VIS.X, s: 0.95, w: 1.05 }, bl: [0.8, -0.25] as [number, number], br: [0.8, -0.25] as [number, number], cheek: 0.5 };
/* 20 — manners first: shoes off, and straight */
const shoes: Shot["draw"] = (c) => {
  const f = c.f, T1 = 11, T2 = 19, tap = Math.max(c.hit(T1, 5), c.hit(T2, 5)), al = c.k(T1 - 1, T1 + 3) * 0.6 + c.k(T2 - 1, T2 + 3) * 0.4; c.cam.z = 1.03 + 0.05 * c.k1(0, c.n, ease.sine);
  room(c, { z: 1.15, x: -30, blur: 6, dim: 0.22, p: 0.6 }); halo(c, 560, 980, 700, "#ffb45a", 0.36);
  c.layer(1, (g) => {
    flat(g, ellipse(660, 1664, 330, 32), rgba(INK, 0.3), 1); flat(g, ellipse(300, 1668, 190, 20), rgba(INK, 0.28), 1);
    actor(g, (q) => { at(q, lerp(232, 270, al), 1614, 1.16, lerp(-16, 0, al), () => shoe(q, 1)); at(q, lerp(330, 300, al), 1652, 1.16, lerp(12, 0, al), () => shoe(q, 1)); }, { drop: [12, 8] });
    actor(g, (q) => stand(q, pintyaC, { ...act(c, [
      [0, { x: 680, y: 1660, s: 1.16, bare: true, samosa: true, hip: [10, 240], lean: [-76, 78], bend: -26, dir: -0.5, hL: [-300, 392], hR: [110, 230], handL: HP.pinch, handR: HP.relax, fL: [-120, 0], fR: [130, 0], head: { r: -10, y: 12 }, face: { t: -0.4, p: 0.55, ...SWEET, m: { ...VIS.X, s: 0.4 }, ix: -0.6, iy: 0.7 } }],
      [T1 - 4, { hL: [-316, 352] }, 5], [T1, { hL: [-290, 398] }, 3], [T2 - 4, { hL: [-306, 356] }, 5], [T2, { hL: [-284, 402], face: { m: { ...VIS.X, s: 0.9 } } }, 3],
      [T2 + 9, { hip: [0, 90], lean: [-14, 14], bend: -6, hL: [-220, 120], handL: HP.relax, hR: [200, 90], head: { r: 0, y: 0 }, face: { t: -0.1, p: 0, ix: 0, iy: 0, ...SWEET } }, 13]], { seed: 6 }) }), { drop: [18, 12] });
    if (tap > 0.3) for (let i = 0; i < 3; i++) brush(g, [[150 - i * 26, 1560 + i * 40], [96 - i * 30, 1548 + i * 44]], 13, { col: PAL.gold, seed: i });
  });
  sign(c, "जूते बाहर उतारें", "", 2, 44);
};
/* 21 — then the knife */
const knife: Shot["draw"] = (c) => {
  const f = c.f, G1 = 20, S = 1.56, gl = f >= G1 && f < G1 + 12 ? Math.sin(((f - G1) / 12) * Math.PI) : 0; c.cam.z = 1.02 + 0.07 * c.k1(0, c.n, ease.sine);
  room(c, { z: 1.6, x: 40, blur: 11, dim: 0.42, col: "#4a1420" }); halo(c, 560, 780, 640, "#ff8a5a", 0.36);
  const p: Pose = act(c, [
    [0, { x: 610, y: floorFor(pintyaC, 760, S), s: S, bare: true, samosa: true, hL: [-60, 0], handL: HP.grip, eL: [1, 0.6], absL: -60, hR: [206, 60], lean: [0, 0], head: { r: 0 }, face: { t: 0, p: 0.04, ...SWEET, ll: 0.95, lr: 0.95 } }],
    [7, { hL: [-196, -286], lean: [-6, -4], tilt: -4, absL: -8, eL: [1, 1] }, 9, 0.1],
    [22, { head: { r: 9, x: 6 }, lean: [6, 2], face: { cheek: 0.7, m: { ...VIS.X, s: 1.1, w: 1.1 }, bl: [1, -0.3], br: [1, -0.3] } }, 11]], { seed: 6, blink: false });
  if (f >= 30 && f < 35) p.face = { ...p.face, ll: 0.05, lr: 0.05 };
  p.flipL = true; p.behind = f < 8 ? "L" : ""; p.inL = knifeIn;
  p.after = (g, J) => { if (gl > 0.02) { const q = ((p.absL ?? 0) * Math.PI) / 180; for (const a of [0, 90]) at(g, J.wL[0] + Math.sin(q) * 250, J.wL[1] - Math.cos(q) * 250, 1, a + 12, () => flat(g, [[-66 * gl, 0], [0, -8], [66 * gl, 0], [0, 8]], "#ffffff")); } };
  c.layer(1, (g) => actor(g, (q) => stand(q, pintyaC, p), { drop: [22, 14] }));
};
/** Raghu's selfie as it sits on a phone: flat light, pout, victory eyebrows. Backlit pixels, no ink on paper. */
export const selfie = (g: G, w: number, h: number) => { flat(g, [[-w / 2, -h / 2], [w / 2, -h / 2], [w / 2, h / 2], [-w / 2, h / 2]], "#ff9fc4"); for (let i = 0; i < 12; i++) flat(g, circ(-w / 2 + w * hash(i), -h / 2 + h * hash(i + 20), w * (0.03 + 0.05 * hash(i + 4))), rgba("#fff3b0", 0.8), 1); at(g, w * 0.02, h * 0.08, w / 330, -7, () => { paint(g, [[-50, 120], [-170, 190], [-220, 460], [220, 460], [170, 190], [50, 120]], BANDH, { ink: 5, seed: 512, hc: "#d667c9" }); headR(g, { t: -0.15, burnt: "R", m: { ...VIS.U, o: 0.12 }, ll: 1, lr: 0.05, bl: [0.9, 0], br: [0, 0.2], cheek: 0.4 }, 5); }); flat(g, [[-w / 2, h * 0.37], [w / 2, h * 0.37], [w / 2, h / 2], [-w / 2, h / 2]], rgba("#21132E", 0.55)); flat(g, circ(0, h * 0.435, h * 0.034), "#fff4dd", 1); };
/* 22 — backing away from the knife he finds his own selfie, and dives */
const dive: Shot["draw"] = (c) => {
  const f = c.f, SEE = 17, CR = 28, GO = 36, go = c.k1(GO, c.n - 1, ease.in), PX = 826, PY = 830; c.cam.z = 1.02 + 0.3 * go; c.cam.x = 150 * go; c.cam.y = -60 * go; if (go > 0) c.post.slip = 5 * go;
  room(c, { z: 1.05, blur: 5, dim: 0.18, p: 0.6 }); halo(c, 640, 900, 760, "#ffc56a", 0.3);
  c.layer(0.85, (g) => { const st = f / 15, k = Math.sin(st * Math.PI); const p = act(c, [[0, { x: -10, y: 1600, s: 0.98, bare: true, samosa: true, hL: [-110, -400], handL: HP.grip, absL: 6, eL: [1, 0.7], hR: [196, 60], lean: [10, 0], dir: 0.6, fL: [-70, 0], fR: [70, 0], face: { t: 0.4, ...SWEET, ix: 0.6 } }], [6, { x: 150 }, 48]], { seed: 6 }); p.fL = [-60 + 34 * k, -Math.max(0, Math.cos(st * Math.PI)) * 34]; p.fR = [70 + 34 * k, -Math.max(0, -Math.cos(st * Math.PI)) * 34]; p.hip = [0, 6 + 8 * Math.abs(k)]; p.flipL = true; p.inL = knifeIn; actor(g, (q) => stand(q, pintyaC, p), { drop: [14, 10] }); });
  c.layer(1, (g) => { // somebody's arm holding up somebody's phone with his picture on it
    const jig = Math.sin(c.d * 0.3) * 3; paint(g, tube([[1170, 1900], [1010, 1540], [872, 1290]], [250, 210, 138], 0.7), "#fff0cf", { ink: 9, seed: 515, sz: 180, sc: "#a99ccf" }); const SK = "#a3623a"; actor(g, (q) => at(q, PX, PY + jig, 1, 6, () => {
      paint(q, tube([[96, 500], [70, 400], [30, 200]], [96, 118, 130], 0.9), SK, { ink: 8, seed: 516, sz: 100 }); T.phone(q, 420, 690, 9, (z) => selfie(z, 390, 640));
      for (let i = 0; i < 4; i++) { const y = 92 + i * 60, l = [-160, -152, -156, -172][i]; paint(q, tube([[-250, y - 16], [-216, y - 5], [l, y + 4]], [32, 34, 25], 0.95), SK, { ink: 7.5, seed: 517 + i, sz: 34 }); flat(q, ellipse(l - 6, y + 3, 12, 9), "#dca077", 1); }
      paint(q, tube([[214, 372], [222, 282], [158, 214]], [54, 46, 33], 0.95), SK, { ink: 7.5, seed: 522, sz: 40 }); flat(q, ellipse(164, 220, 13, 14), "#dca077", 1);
    }), { drop: [20, 14] });
    if (f < GO) {
      flat(g, ellipse(430, 1690, 210, 24), rgba(INK, 0.3), 1);
      actor(g, (q) => stand(q, raghuC, act(c, [
        [0, { x: 380, y: 1686, s: 1.2, hL: [-210, -260], hR: [214, -230], handR: HP.open, lean: [30, 0], bend: 14, dir: -0.4, fL: [-90, 0], fR: [96, 0], head: { r: -5 }, face: { ...RF, t: -0.6, m: { ...VIS.S, s: -0.8 }, ix: -0.9, ll: 1.3, lr: 1.3, ir: 0.7, bl: [1, -0.6], br: [1, -0.6] } }],
        [3, { x: 440, lean: [36, 4] }, 16],
        [SEE, { hL: [-150, 10], hR: [210, -170], lean: [6, 0], bend: 0, dir: 0.5, head: { r: 4 }, face: { t: 0.65, ix: 0.95, ir: 1.05, m: { ...VIS.E, o: 0.45, s: 0.9 }, bl: [1, 0], br: [1, 0] } }, 7],
        [CR, { hip: [-30, 150], lean: [-40, 60], bend: -20, hL: [-250, -40], hR: [90, 60], handR: HP.fist, fL: [-130, 0], fR: [90, 0], face: { m: { ...VIS.E, s: 0.4 }, bl: [0.2, 0.8], br: [0.2, 0.8] } }, 8]], { seed: 1, blink: false })), { drop: [20, 14] });
    } else { const s = 1.2 * (1 - go * 0.36), x = lerp(450, 690, go), y = lerp(1290, 930, go) - 150 * Math.sin(go * Math.PI);
      actor(g, (q) => at(q, x, y, s, lerp(38, 64, go), () => person(q, raghuC, { neck: [0, -300], hL: [-46, -610], hR: [76, -620], handR: HP.open, fL: [-110, 430], fR: [90, 480], air: true, drag: -1, face: { ...RF, t: 0.5, p: -0.4, m: { ...VIS.AA, s: 0.6 }, bl: [1, -0.2], br: [1, -0.2], ll: 1.3, lr: 1.3, hair: -36 } })), { drop: [20, 14] });
      for (let i = 0; i < 5; i++) marigold(g, x - 120 - i * 60 * go, y + 120 + i * 40, 30, i, 5, f * 0.2);
      c.screen((q) => speedLines(q, 540, 900, 22, rgba("#fff6e2", 0.4 * go), 6, 620)); }
  });
};
/* 23 — thunk, from inside the phone */
const thunk: Shot["draw"] = (c) => {
  const f = c.f, hit = Math.exp(-f * 0.3), sl = c.k(16, c.n, ease.in), sq = Math.exp(-f * 0.34) * Math.cos(f * 1.1); c.shake(0, 12, 40); c.cam.z = 1.02 + 0.1 * hit;
  c.layer(0.4, (g) => { warmWall(g, "#4a2a6c", "#8d4480", 2); pool(g, 540, 700, 700, 700, "#ffd36b", 0.4); });
  c.layer(1, (g) => {
    const y = 880 + sl * 330; if (f < 2) impact(g, 540, 900, "#FFECC6", "#F52879", 4 + f);
    g.save(); g.translate(540, y); g.scale(1 + 0.1 * sq, 1 - 0.1 * sq); at(g, 0, 0, 2.9, -7 + 3 * sl, () => {
      paint(g, [[-50, 120], [-190, 200], [-260, 460], [260, 460], [190, 200], [50, 120]], BANDH, { ink: 5, seed: 520, hc: "#d667c9" });
      headR(g, { t: 0.05, p: -0.1, burnt: "L", blood: 0.7, mash: 1, bend: 0.8 * clamp(f / 3), m: { ...VIS.S, o: 0.32, w: 1.25, s: -0.7 }, cheek: 1, ll: f < 8 ? 0.05 : 1.2, lr: f < 8 ? 0.05 : 0.7, bl: [1, -0.8], br: [0.4, -0.9], ix: f > 12 ? -0.5 : 0, iy: 0.3, hair: 10 * sq }, 5);
      // cheek and nose pressed to flat pale discs against the glass
      for (const [px, py, rx, ry] of [[2, 40, 46, 36], [-70, 50, 30, 38], [74, 48, 28, 36]]) { flat(g, ellipse(px, py, rx, ry, 18), rgba("#ffd9b0", 0.42), 1); brush(g, ellipse(px, py, rx, ry, 18), 2.6, { closed: true, seed: px + 90, col: "#8f4a2a" }); }
    }); g.restore();
    for (const s of [-1, 1]) at(g, 540 + s * 385, 900 + sl * 250, 2.5, s * -14, () => { if (s < 0) bandaged(g, { ink: 4.4 }); else hand(g, "#e0a56c", HP.open, { ink: 4.4, flip: true }); });
    if (sl > 0) flat(g, [[498, 920], [560, 920], [574, 960 + 330 * sl], [540, 990 + 340 * sl], [506, 950 + 320 * sl]], rgba("#E3261B", 0.75), 0.6);
  });
  c.screen((g) => { // the glass itself: cracks, breath, and the phone's own buttons seen backwards
    const B = 46; g.fillStyle = "#120a1d"; g.beginPath(); g.rect(0, 0, 1080, 1920); g.rect(1080 - B, 96, -(1080 - 2 * B), 1728); g.fill("evenodd");
    for (let i = 0; i < 9; i++) { const a = i * 0.7 + 0.3, L = (260 + 420 * hash(i)) * clamp(f / 3 + 0.3); const p: P[] = [[540, 980]]; for (let q = 1; q <= 5; q++) p.push([540 + Math.cos(a + (hash(i * 7 + q) - 0.5) * 0.5) * L * (q / 5), 980 + Math.sin(a + (hash(i * 9 + q) - 0.5) * 0.5) * L * (q / 5)]); brush(g, p, 6, { col: "#f4fbff", seed: i, taper: [0, 0.8], round: 0 }); if (i % 2) brush(g, p.map(([x, y]) => [x + 5, y + 4] as P), 3, { col: INK, seed: i + 20, taper: [0, 0.8], round: 0 }); }
    pool(g, 520, 1180 + 200 * sl, 300, 150, "#ffffff", 0.45 * clamp((f - 5) / 6)); g.save(); g.translate(1080, 0); g.scale(-1, 1); lettering(g, "सेल्फ़ी", 240, 190, 62, { col: "#ffffff", edgeW: 0, drop: [0, 0], plate: null, font: "Baloo" }); lettering(g, "२:०५", 850, 190, 56, { col: "#ffffff", edgeW: 0, drop: [0, 0], plate: null, font: "Baloo" }); g.restore(); flat(g, circ(540, 1712, 70), "#ffffff", 1); flat(g, circ(540, 1712, 56), "#F52879", 1); flat(g, [[90, 140], [250, 120], [90, 700]], rgba("#ffffff", 0.18));
  });
  thwack(c.g, 540, 960, 420, f / 5, "#ffffff", 3);
};
/* 24 — "It has to be PRINT!" — and there, in a mourner's hands, it is */
const needPrint: Shot["draw"] = (c) => {
  const f = c.f, L = c.loudAt("raghu", c.F), n = c.n, SN = n - 18, S = 1.56, FL = floorFor(raghuC, 760, S), sn = c.k(SN, SN + 5); c.cam.z = 1.03 + 0.04 * c.k1(0, n, ease.sine) + 0.04 * L * (1 - sn); c.cam.x = 60 * sn; if (L > 0.55) { c.cam.x += Math.sin(f * 1.7) * 6 * L; c.cam.y += Math.cos(f * 1.9) * 5 * L; }
  room(c, { z: 1.4, x: 0, blur: 9, dim: 0.3, col: "#5a1030" }); halo(c, 430, 800, 640, "#ff7a6a", 0.36);
  c.layer(0.8, (g) => { const st = f / 15, p = act(c, [[0, { x: 60, y: 1620, s: 0.92, bare: true, samosa: true, hL: [-120, -400], handL: HP.grip, absL: 4, eL: [1, 0.7], hR: [190, 60], dir: 0.5, face: { t: 0.35, ...SWEET, ix: 0.5 } }], [1, { x: 170 }, 60]], { seed: 6 }); p.hip = [0, 6 + 8 * Math.abs(Math.sin(st * Math.PI))]; p.flipL = true; p.inL = knifeIn; stand(g, pintyaC, p); g.fillStyle = rgba("#3a1238", 0.28); g.fillRect(-300, -300, 1700, 2600); });
  c.layer(1, (g) => { // an old lady with the prayer booklet
    actor(g, (q) => at(q, 926, 1210, 1.12, 0, () => extra(q, 21, { t: -0.5, p: 0.1, m: { ...VIS.O, o: 0.35 }, ll: 1.2, lr: 1.2, bl: [1, -0.4], br: [1, -0.4] }, { kind: 0, long: true })), { drop: [18, 12] });
    actor(g, (q) => at(q, 900, 1540, 1.08, -5, () => { grip(q, false); T.booklet(q, 5.5, (z) => headR(z, HL.PRINT, 6)); grip(q, true); }), { drop: [14, 10] }); });
  c.layer(1.04, (g) => actor(g, (q) => stand(q, raghuC, act(c, [
    [0, { x: 400, y: FL, s: S, hL: [-40, -340], eL: [1, 0.6], hR: [140, -120], handR: HP.claw, lean: [-6, 20], bend: -6, dir: 0, head: { r: -7, y: 8 }, face: { ...RF, t: 0, p: 0.15, bend: 1, m: { ...VIS.S, s: -0.8 }, ll: 0.4, lr: 0.3, bl: [0.2, 0.9], br: [0, 1], cheek: 0.6, tear: 0.4, red: 0.4 } }],
    [6, { hL: [-190, -250], hR: [204, -330], handR: HP.claw, lean: [4, -8], bend: 6, head: { r: 4, y: -4 }, face: { p: -0.1, ll: 1.15, lr: 1, red: 0.6 } }, 8, 0.12],
    [30, { hL: [-200, -200], hR: [170, -380], handR: HP.point, lean: [12, 6], bend: 10, head: { r: -3, y: 4 }, face: { p: 0.05, ll: 1.2, lr: 0.9 } }, 8, 0.12],
    [SN, { hL: [-150, 20], hR: [190, -120], handR: HP.open, lean: [16, 4], dir: 0.4, head: { r: 6, y: 0 }, face: { t: 0.62, p: 0.2, ix: 0.95, iy: 0.7, ll: 1.3, lr: 1.3, m: { ...VIS.O, o: 0.3, s: 0.4 }, bl: [1, -0.1], br: [1, -0.1], red: 0.2, tear: 0 } }, 7]], { who: "raghu", seed: 1 })), { drop: [26, 14] }));
};
/* 25 — the booklet is ink on paper: he goes through his own face */
const book = (g: G, k: number, ang: number, rev: boolean, hole = 0) => T.booklet(g, 4.6, (q) => { const one = (z: G) => headR(z, HL.PRINT, 6); if (k > 0.01 || rev) FX.separated(q, one, k, ang, rev); else one(q); if (hole > 0.02) { flat(q, FX.holePath(0, 20, 120 * hole, 3), "#1a0c26", 0.2); } });
const enter: Shot["draw"] = (c) => {
  const f = c.f, TOUCH = 13, REV = 24, SUCK = 25, OUT = 54, k = c.k(TOUCH, REV, ease.in), su = c.k1(SUCK, OUT, ease.in), shut = c.hit(OUT + 1, 10), S = 3.05, bx = 570, by = 1000; c.shake(TOUCH, 6, 10); c.shake(OUT + 1, 9, 20); c.cam.z = 1.03 + 0.1 * c.k1(TOUCH, OUT, ease.sine);
  room(c, { z: 1.9, blur: 13, dim: 0.34 }); halo(c, 570, 960, 720, "#ffb45a", 0.4);
  c.layer(0.92, (g) => { for (const s of [-1, 1]) paint(g, tube([[bx + s * 640, 1990], [bx + s * 560, 1840], [bx + s * 520, 1690]], [260, 220, 150], 0.7), "#fff0cf", { ink: 9, seed: 560 + s, sz: 180, sc: "#a99ccf" }); });
  c.layer(1, (g) => {
    const hole = f >= SUCK ? Math.min(1, (f - SUCK) / 4) * (1 - c.k1(OUT, OUT + 2)) : 0;
    actor(g, (g) => at(g, bx, by - shut * 16, S, 5 + shut * 5 * Math.sin(f), () => { g.save(); g.scale(1 + 0.05 * shut, 1 - 0.07 * shut); grip(g, false); book(g, f < SUCK ? k * 1.1 : hole * 0.9, f * 0.4, f === REV, hole); grip(g, true); g.restore(); }), { drop: [22, 16] });
    const X = bx - 6, Y = by + 30; if (hole > 0.02) FX.flaps(g, X, Y, 150 * hole, 0.8 * hole, 5, { sy: 1.18, part: "back", ink: 7 });
    if (f < SUCK) { const r = c.k(0, TOUCH, ease.out); const hx = lerp(-60, X - 40, r), hy = lerp(1500, Y + 250, r); actor(g, (g) => { paint(g, tube([[hx - 640, hy + 760], [hx - 300, hy + 380], [hx - 20, hy + 30]], [330, 290, 190], 0.7), BANDH, { ink: 9, seed: 530, hc: "#d667c9", sz: 240 }); paint(g, [[hx - 130, hy + 70], [hx + 40, hy - 50], [hx + 86, hy + 6], [hx - 84, hy + 128]], PAL.gold, { ink: 8, seed: 531, round: 0.1 }); at(g, hx, hy, 2.5, 26, () => hand(g, H.RAGHU.skin, HP.back, { ink: 4.6, flip: true })); }, { drop: [16, 12] }); if (f >= TOUCH) for (let i = 1; i < 4; i++) brush(g, ellipse(X, Y, 150 + i * 46 * k + i * 12, 170 + i * 50 * k + i * 12, 24), 8 - i, { closed: true, seed: 532 + i + (f >> 1), col: FX.CMYK[i - 1] }); }
    else if (f < OUT + 1) { // body drawn thin and long, arm first, feet last, all of it going into a face the size of a palm
      const n = 26, L = 1350, B: P[] = [], w: number[] = []; for (let i = 0; i <= n; i++) { const u = i / n, q = Math.max(0, u - su * 1.12), d = q * L, sw = Math.sin(q * 7 - f * 0.55) * 90 * q; B.push([X - d * 0.62 + sw * 0.6, Y + d * 0.74 + sw]); }
      const wid = (u: number) => { const q = Math.max(0, u - su * 1.12); return q <= 0 ? 6 : (26 + 330 * Math.min(1, q * 1.3)) * (u < 0.12 ? 0.45 : u > 0.74 ? 0.42 : 1); }; for (let i = 0; i <= n; i++) w.push(wid(i / n));
      const part = (a: number, b: number, col: string, seed: number, hc?: string) => { const i0 = Math.floor(a * n), i1 = Math.ceil(b * n), p = B.slice(i0, i1 + 1), z = w.slice(i0, i1 + 1); if (Math.hypot(p[p.length - 1][0] - X, p[p.length - 1][1] - Y) < 14) return; paint(g, tube(p, z, 0.7, 3), col, { ink: 8, seed, hc, sz: 160, boil: 0.5 }); };
      actor(g, (g) => { part(0.72, 0.96, "#efe0c4", 540); part(0.26, 0.76, BANDH, 541, "#d667c9"); part(0, 0.12, BANDH, 542, "#d667c9"); const hd = B[Math.round(0.2 * n)], hq = 0.2 - su * 1.12; if (hq > -0.06) { const s = clamp(0.35 + hq * 7, 0.2, 1.7); at(g, hd[0], hd[1], s, 40 - 10 * Math.sin(f), () => { g.save(); g.scale(0.8, 1.25); headR(g, { t: 0.3, p: -0.3, burnt: "L", bend: 1, blood: 1, m: { ...VIS.O, o: 1.1 }, ll: 1.35, lr: 1.35, ir: 0.6, bl: [1, -0.6], br: [1, -0.6], hair: -30 }, 6); g.restore(); }); }
        const ft = B[n], fq = 1 - su * 1.12; if (fq > 0.02) for (const s of [-1, 1]) at(g, ft[0] + s * 60 * fq, ft[1] + s * 30 * fq, clamp(0.3 + fq * 1.6, 0.3, 1.9), 60 + s * 18 + Math.sin(f * 1.6 + s) * 26, () => paint(g, [[-26, -20], [20, -20], [40, 2], [78, 12], [96, -6], [92, 22], [60, 32], [-28, 32]], "#b5531f", { ink: 6, seed: 545 + s })); }, { drop: [16, 12] });
      for (let i = 0; i < 9; i++) { const u = (f - SUCK + i * 3) % 23 / 23, a = i * 1.9 + 2; marigold(g, X + Math.cos(a) * 620 * (1 - u) * (1 - u), Y + Math.sin(a + u * 2) * 620 * (1 - u), 10 + 34 * (1 - u), i, 5, f * 0.4); }
    }
    if (hole > 0.02) FX.flaps(g, X, Y, 150 * hole, 0.8 * hole, 5, { sy: 1.18, part: "front", ink: 7 }); FX.splash(g, X, Y, 560, (f - SUCK + 1) / 14, 8); FX.splash(g, X, Y, 330, (f - OUT) / 11, 3); if (f > OUT) { FX.scraps(g, X, Y, f - OUT, 7, 18, 4); }
  });
  if (f === REV) { c.post.mono = 1; c.post.slip = 20; }
};
/* 26 — the knife arrives a moment late */
const stab: Shot["draw"] = (c) => {
  const f = c.f, HIT = 9, thr = c.k1(HIT - 3, HIT, ease.in), quiv = f >= HIT ? Math.exp(-(f - HIT) * 0.16) * Math.sin(f * 1.7) : 0, PEEK = 32, S = 1.7; c.shake(HIT, 10, 30); c.cam.z = 1.03 + 0.05 * c.k1(0, c.n, ease.sine);
  if (f >= HIT && f < HIT + 3) c.layer(0.4, (g) => impact(g, 540, 1100, "#FFECC6", "#007D78", 6 + f)); else { room(c, { z: 1.7, x: 20, blur: 11, dim: 0.36, col: "#4a1420" }); halo(c, 540, 700, 640, "#ff8a5a", 0.34); }
  c.layer(1, (g) => {
    actor(g, (q) => stand(q, pintyaC, act(c, [
      [0, { x: 560, y: floorFor(pintyaC, 560, S), s: S, bare: true, samosa: true, noL: true, noR: true, lean: [0, -6], head: { r: 0, y: 0 }, face: { t: 0, p: 0.3, ...SWEET, iy: 0.7 } }],
      [HIT, { lean: [0, 26], head: { r: 0, y: 8 }, face: { p: 0.45 } }, 4],
      [HIT + 12, { lean: [0, 6], face: { p: 0.2, m: { ...VIS.U, o: 0.12 }, bl: [1, 0.1], br: [0.4, 0.3] } }, 10],
      [PEEK, { lean: [-112, 30], bend: -26, head: { r: -15, x: -26, y: 14 }, face: { t: 0.2, p: 0.55, ix: 0.5, iy: 0.9, ll: 1.25, lr: 1.25, m: { ...VIS.O, o: 0.25 }, bl: [1.1, -0.1], br: [1.1, -0.1] } }, 11]], { seed: 6 })), { drop: [22, 14] });
    const x = 590 + quiv * 4, y = 1230 - 10 * thr + quiv * 5;
    // his fist comes round the back of the page; the mourner's thumbs are still on it
    paint(g, tube([[1230, 1010], [1110, 1290], [x + 180, y + 40]], [300, 280, 210], 0.7), H.PINTYA.skin, { ink: 9, seed: 550, sz: 200 });
    actor(g, (q) => at(q, x, y, 2.35, -4 + quiv * 2.4, () => { grip(q, false); T.booklet(q, 4.6, (z) => headR(z, { ...HL.PRINT, iy: f >= HIT ? -0.3 : 0 }, 6)); grip(q, true); }), { drop: [24, 16] });
    if (f >= HIT) { const cx = x + 4, cy = y + 4; FX.flaps(g, cx, cy, 34, 1.4, 9, { sx: 1.7, sy: 0.7, ink: 6 }); at(g, cx, cy, 1, quiv * 4, () => { paint(g, [[-26, 0], [28, 0], [46, 170], [22, 330], [-10, 392], [-34, 200]], "#dfe6f7", { ink: 9, seed: 551, round: 0.3, sc: "#8b86b8", hc: "#ffffff", sz: 90 }); brush(g, [[-6, 20], [2, 330]], 6, { col: "#ffffff", seed: 552 }); }); FX.scraps(g, cx, cy, f - HIT, 9, 26, 6); thwack(g, cx, cy, 240, (f - HIT) / 6, PAL.gold, 6); }
  });
};
export const DRAW4 = { E01_20: shoes, E01_21: knife, E01_22: dive, E01_23: thunk, E01_24: needPrint, E01_25: enter, E01_26: stab };
