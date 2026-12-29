/** 34–45 s: the polite killer. A selfie that is only glass, a booklet that is really printed, and a knife. */
import { type Shot } from "../../core/stage";
import { type G, type P, INK, PAL, at, brush, circ, clamp, curve, dab, dots, ease, ellipse, flat, hash, lerp, lettering, paint, pool, rgba, actor, tube, clipTo } from "../../core/paint";
import { VIS } from "../../cast/face";
import * as H from "../../cast/heads";
import { person, raghuC, pintyaC, barefoot, BANDH } from "../../cast/body";
import { hand, bandaged, HP } from "../../cast/hands";
import { marigold } from "../../props/flowers";
import * as T from "../../props/things";
import * as HL from "../../sets/hall";
import { extra } from "../../cast/extras";
import * as FX from "../../fx/portal";
import { blink, rag, headR, impact, thwack, warmWall, speedLines, type Ctx } from "./kit";
import { softHall, RUST, RANI } from "./part2";

const shoe = (g: G, d: number) => { paint(g, [[-92 * d, 40], [-96 * d, -50], [-40 * d, -78], [10 * d, -62], [66 * d, -22], [120 * d, -10], [134 * d, 40]], "#2b2140", { ink: 7, seed: 500, sz: 90, hc: "#8c86c8" }); flat(g, ellipse(-34 * d, -66, 48, 14), "#120a1d", 1); paint(g, [[-100 * d, 34], [138 * d, 34], [134 * d, 54], [-96 * d, 54]], INK, { ink: 5, seed: 501, round: 0.1 }); for (let i = 0; i < 3; i++) brush(g, [[(6 + i * 20) * d, -56 + i * 12], [(24 + i * 20) * d, -30 + i * 10]], 5, { col: "#d9cfee", seed: 502 + i }); };
/* 20 — shoes off first; then the knife */
const manners: Shot["draw"] = (c) => {
  const UP = 21, f = c.f;
  if (f < UP) { // on the floor: a bare foot steps out, a big hand squares the pair
    const out = c.k(0, 7), tap = Math.max(c.hit(11, 4), c.hit(16, 4)), al = c.k(8, 12); c.cam.z = 1.03 + 0.05 * c.k1(0, UP);
    c.layer(0.5, (g) => { warmWall(g, "#4a2570", "#8d4488", 3); g.save(); g.translate(0, -500); HL.floor(g, 1330); g.restore(); g.fillStyle = "#9a86c0"; g.fillRect(-300, 1500, 1700, 700); });
    c.layer(1, (g) => {
      for (const [x, k] of [[lerp(560, 640, out), out], [860, 1]] as [number, number][]) { void k; paint(g, tube([[x + 20, -200], [x, 500], [x - 10, 1010]], [300, 270, 210], 0.5), "#3a2f63", { ink: 9, seed: 505 + x % 7, sz: 220, hc: "#7d6fb0" }); at(g, x - 10, 1050 - 60 * Math.sin(out * 3.14) * (x < 800 ? 1 : 0), 3.1, 0, () => barefoot(g, 1, H.PINTYA.skin, 3)); }
      flat(g, ellipse(330, 1385, 330, 40), rgba(INK, 0.28), 1);
      actor(g, (g) => { at(g, lerp(250, 292, al) - tap * 8, 1330, 1.5, lerp(-13, 0, al), () => shoe(g, 1)); at(g, lerp(330, 318, al), 1408, 1.5, lerp(9, 0, al), () => shoe(g, 1)); }, { drop: [14, 10] });
      const hy = lerp(700, 1090, c.k(5, 10)) - tap * 26; actor(g, (g) => { paint(g, tube([[-60, hy - 760], [30, hy - 420], [120, hy - 90]], [330, 300, 210], 0.7), H.PINTYA.skin, { ink: 9, seed: 508, sz: 200 }); at(g, 128, hy - 70, 2.6, 154, () => hand(g, H.PINTYA.skin, HP.pinch, { ink: 4 })); }, { drop: [16, 12] });
    });
    return;
  }
  const t = f - UP, dr = c.k(UP + 4, UP + 12, ease.back), gl = c.hit(UP + 13, 8), sway = Math.sin(c.d * 0.3) * 2; c.cam.z = 1.02 + 0.08 * c.k1(UP, c.n, ease.sine); c.cam.y = lerp(420, 0, c.k1(UP, UP + 6, ease.out));
  softHall(c, -40, RUST); c.layer(0.7, (g) => { for (const [x, s] of [[90, 9], [980, 17]] as number[][]) at(g, x, 1330, 0.86, 0, () => extra(g, s, { t: x < 500 ? 0.2 : -0.2, p: 0.3, ll: 0.5, lr: 0.5 }, { long: true })); g.fillStyle = rgba("#7a2f1c", 0.4); g.fillRect(-300, -600, 1700, 2900); });
  c.layer(1, (g) => actor(g, (g) => at(g, 630, 1800, 1.66, sway * 0.5, () => person(g, pintyaC, { hL: [lerp(-120, -248, dr), lerp(-60, -330, dr)], bL: dr > 0.5 ? -1 : 1, handL: HP.grip, flipL: true, rL: -34 * dr, inL: (g) => at(g, 4, -46, 1.05, 0, () => T.knife(g, 5.5)), hR: [140, -90], bR: -1, handR: HP.relax, head: { r: 7 * c.k(UP + 6, UP + 14) + sway, x: 6 }, face: { t: 0, p: 0.12, m: { ...VIS.X, s: 0.95, w: 1.05 }, cheek: 0.5, bl: [0.8, -0.25], br: [0.8, -0.25], ll: 0.98 * blink(c, UP + 9), lr: 0.98 * blink(c, UP + 9), ix: 0, iy: 0.1 }, after: (g, J) => { if (gl > 0.02) { const s = 60 * Math.sin(Math.min(1, (f - UP - 13) / 6) * 3.14), q = ((J.aL - 34 * dr) * Math.PI) / 180; for (const a of [0, 90]) at(g, J.wL[0] + Math.sin(q) * 270, J.wL[1] - Math.cos(q) * 270, 1, a + 12, () => flat(g, [[-s, 0], [0, -7], [s, 0], [0, 7]], "#ffffff")); } } })), { drop: [22, 14] }));
  void t;
};
/** Raghu's selfie as it sits on a phone: flat light, pout, victory eyebrows. Backlit pixels, no ink on paper. */
export const selfie = (g: G, w: number, h: number) => { flat(g, [[-w / 2, -h / 2], [w / 2, -h / 2], [w / 2, h / 2], [-w / 2, h / 2]], "#ff9fc4"); for (let i = 0; i < 12; i++) flat(g, circ(-w / 2 + w * hash(i), -h / 2 + h * hash(i + 20), w * (0.03 + 0.05 * hash(i + 4))), rgba("#fff3b0", 0.8), 1); at(g, w * 0.02, h * 0.08, w / 330, -7, () => { paint(g, [[-50, 120], [-170, 190], [-220, 460], [220, 460], [170, 190], [50, 120]], BANDH, { ink: 5, seed: 512, hc: "#d667c9" }); headR(g, { t: -0.15, burnt: "R", m: { ...VIS.U, o: 0.12 }, ll: 1, lr: 0.05, bl: [0.9, 0], br: [0, 0.2], cheek: 0.4 }, 5); }); flat(g, [[-w / 2, h * 0.37], [w / 2, h * 0.37], [w / 2, h / 2], [-w / 2, h / 2]], rgba("#21132E", 0.55)); flat(g, circ(0, h * 0.435, h * 0.034), "#fff4dd", 1); };
/* 21 — he spots his own selfie and dives */
const dive: Shot["draw"] = (c) => {
  const f = c.f, see = c.k(3, 6), cr = c.k(7, 11), go = c.k1(13, c.n, ease.in), PX = 800, PY = 880; c.cam.z = 1.02 + 0.32 * go; c.cam.x = 150 * go; c.cam.y = -60 * go; if (f >= 13) c.post.slip = 5 * go;
  c.layer(0.55, (g) => HL.hallPlate(g)); c.layer(0.7, (g) => HL.hallTop(g, c.F / 24));
  c.layer(0.8, (g) => { const st = f * 9; at(g, -20 + st * 0.5, 1500 + Math.abs(Math.sin(f * 0.8)) * -14, 0.92, 3, () => person(g, pintyaC, { hL: [-190, -360], bL: -1, handL: HP.grip, flipL: true, inL: (g) => at(g, 4, -46, 1, 0, () => T.knife(g, 5.5)), hR: [150, -70], fL: [-70 + 60 * Math.sin(f * 0.8), 440], fR: [70 - 60 * Math.sin(f * 0.8), 440], bare: true, face: { t: 0.4, m: { ...VIS.X, s: 0.9 }, bl: [0.8, -0.2], br: [0.8, -0.2], ix: 0.6 } })); });
  // somebody's arm holding up somebody's phone with his picture on it
  c.layer(1, (g) => { const jig = Math.sin(c.d * 0.7) * 3; paint(g, tube([[1130, 1900], [1010, 1500], [860, 1250]], [250, 200, 130], 0.7), "#fff0cf", { ink: 9, seed: 515, sz: 180, sc: "#a99ccf" }); actor(g, (g) => at(g, PX, PY + jig, 1, 6, () => { T.phone(g, 430, 700, 9, (q) => selfie(q, 400, 650)); }), { drop: [20, 14] }); at(g, 836, 1290 + jig, 2.2, -8, () => hand(g, "#a3623a", { f: [[-32, 0.75], [-14, 0.8], [6, 0.82], [24, 0.86]], th: [-48, 0.1], back: false }, { ink: 4.4 }));
    const s = 1 - go * 0.36, x = lerp(330 - 40 * cr, 640, go), y = lerp(1330 + 90 * cr, 930, go);
    if (go <= 0) actor(g, (g) => at(g, x, y, 1.12, -10 * cr, () => person(g, raghuC, { neck: [lerp(0, -40, cr), -286 + 40 * cr], hL: [lerp(-170, -270, cr), lerp(0, -90, cr)], hR: [lerp(180, -30, cr), lerp(-160, 10, cr)], bR: -1, handR: see > 0.5 ? HP.open : HP.relax, fL: [-130, 440 - 88 * cr], fR: [100, 440 - 88 * cr], face: rag(c, { t: lerp(-0.7, 0.7, see), m: see > 0.4 ? { ...VIS.E, s: 0.9, o: 0.5 } : { ...VIS.AA, o: 0.6 }, ix: lerp(-0.9, 0.9, see), bl: [1, -0.3], br: [1, -0.3], ll: 1.32, lr: 1.32, ir: lerp(0.6, 1.1, see) }), drag: cr })), { drop: [20, 14] });
    else actor(g, (g) => at(g, x, y, 1.18 * s, 62, () => person(g, raghuC, { neck: [0, -300], hL: [-40, -640], hR: [70, -650], bL: 1, bR: -1, handR: HP.claw, fL: [-120, 430], fR: [60, 470], kL: -1, kR: 1, drag: -1, face: rag(c, { t: 0.55, p: -0.5, m: { ...VIS.AA, s: 0.6 }, bl: [1, -0.2], br: [1, -0.2], ll: 1.3, lr: 1.3, hair: -40 }) })), { drop: [20, 14] });
    if (go > 0) for (let i = 0; i < 5; i++) marigold(g, x - 120 - i * 60 * go, y + 120 + i * 40, 30, i, 5, f * 0.3);
  });
  if (go > 0.05) speedLines(c.g, PX, PY, 26, rgba("#fff6e2", 0.5), 6, 560);
};
/* 22 — thunk, from inside the phone */
const thunk: Shot["draw"] = (c) => {
  const f = c.f, hit = Math.exp(-f * 0.3), sl = c.k(9, c.n, ease.in), sq = Math.exp(-f * 0.34) * Math.cos(f * 1.1); c.shake(0, 12, 40); c.cam.z = 1.02 + 0.1 * hit;
  c.layer(0.4, (g) => { warmWall(g, "#5a2f7c", "#a34a80", 2); pool(g, 540, 700, 700, 700, "#ffd36b", 0.4); });
  c.layer(1, (g) => {
    const y = 880 + sl * 330; if (f < 2) impact(g, 540, 900, "#FFECC6", "#F52879", 4 + f);
    g.save(); g.translate(540, y); g.scale(1 + 0.1 * sq, 1 - 0.1 * sq); at(g, 0, 0, 2.9, -7 + 3 * sl, () => {
      paint(g, [[-50, 120], [-190, 200], [-260, 460], [260, 460], [190, 200], [50, 120]], BANDH, { ink: 5, seed: 520, hc: "#d667c9" });
      headR(g, { t: 0.05, p: -0.1, burnt: "L", blood: 0.7, mash: 1, bend: 0.8 * clamp(f / 3), m: { ...VIS.S, o: 0.32, w: 1.25, s: -0.7 }, cheek: 1, ll: f < 5 ? 0.05 : 1.2, lr: f < 5 ? 0.05 : 0.7, bl: [1, -0.8], br: [0.4, -0.9], ix: f > 8 ? -0.5 : 0, iy: 0.3, hair: 10 * sq }, 5);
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
/* 23 — "It has to be PRINT!" */
const needPrint: Shot["draw"] = (c) => {
  const L = c.loud("raghu"), n = c.n, sn = c.k(n - 13, n - 9), rage = c.k(0, 3) * (1 - c.k(n - 15, n - 11)), st = c.f * 1.0; c.cam.z = 1.03 + 0.05 * c.k1(0, n, ease.sine) + 0.05 * L; if (L > 0.5) { c.cam.x += Math.sin(c.f * 2.9) * 7 * L; c.cam.y += Math.cos(c.f * 3.3) * 6 * L; }
  softHall(c, -30, RANI);
  c.layer(0.7, (g) => { at(g, lerp(70, 190, c.k1(0, n, ease.lin)), 1400 - Math.abs(Math.sin(st * 0.45)) * 16, 0.98, 3 * Math.sin(st * 0.45), () => person(g, pintyaC, { hL: [-190, -372], bL: -1, handL: HP.grip, flipL: true, inL: (g) => at(g, 4, -46, 1, 0, () => T.knife(g, 5.5)), hR: [150, -60], face: { t: 0.35, m: { ...VIS.X, s: 0.9 }, bl: [0.8, -0.2], br: [0.8, -0.2], ix: 0.5, cheek: 0.4 } })); });
  c.layer(1, (g) => actor(g, (g) => at(g, 600, 1850, 2.2, -3 + Math.sin(c.d * 0.9) * 2 * rage, () => person(g, raghuC, { neck: [8, -286], sh: [18 * rage, 18 * rage], hL: [-170, 40], bL: 1, hR: [lerp(200, 158, rage), lerp(-60, -352, rage)], bR: rage > 0.4 ? 1 : -1, handR: rage > 0.4 ? HP.claw : HP.point, rR: rage > 0.4 ? 16 : 30, head: { r: -4 + 6 * L * rage + 7 * sn, y: -8 * L },
    face: rag(c, { t: lerp(0.05, 0.62, sn), p: -0.12 * L, bend: 1, m: { ...VIS.S, s: -0.6 }, ll: (0.8 + 0.5 * L + 0.4 * sn) * blink(c, 2), lr: (0.5 + 0.7 * L + 0.7 * sn) * blink(c, 2), bl: [lerp(0.1, 1, sn), lerp(0.95, -0.1, sn)], br: [lerp(-0.1, 1, sn), lerp(1, -0.1, sn)], cheek: 0.5 * rage, ix: 0.95 * sn, iy: 0.55 * sn, tear: 0.35 * rage, red: 0.6 * rage, hair: L * 14 }) })), { drop: [26, 14] }));
  if (L > 0.55) speedLines(c.g, 430, 860, 20, rgba("#ffecc6", 0.35), 3 + (c.f >> 1), 620);
};
/* 24 — the booklet is ink on paper: he goes through his own face */
const book = (g: G, k: number, ang: number, rev: boolean, hole = 0) => T.booklet(g, 4.6, (q) => { const one = (z: G) => headR(z, HL.PRINT, 6); if (k > 0.01 || rev) FX.separated(q, one, k, ang, rev); else one(q); if (hole > 0.02) { flat(q, FX.holePath(0, 20, 120 * hole, 3), "#1a0c26", 0.2); } });
const enter: Shot["draw"] = (c) => {
  const f = c.f, TOUCH = 9, REV = 16, SUCK = 17, OUT = 40, k = c.k(TOUCH, REV, ease.in), su = c.k1(SUCK, OUT, ease.in), shut = c.hit(OUT + 1, 10), S = 3.05, bx = 570, by = 1000; c.shake(TOUCH, 6, 10); c.shake(OUT + 1, 9, 20); c.cam.z = 1.03 + 0.1 * c.k1(TOUCH, OUT, ease.sine);
  c.layer(0.4, (g) => { warmWall(g, "#5a2f7c", "#a34a80", 6); }); c.layer(0.7, (g) => { g.save(); g.translate(0, 330); at(g, 620, 1130, 1.3, 0, () => HL.altar(g)); g.restore(); });
  c.layer(1, (g) => {
    const hole = f >= SUCK ? Math.min(1, (f - SUCK) / 4) * (1 - c.k1(OUT, OUT + 2)) : 0;
    actor(g, (g) => at(g, bx, by - shut * 16, S, 5 + shut * 5 * Math.sin(f), () => { g.save(); g.scale(1 + 0.05 * shut, 1 - 0.07 * shut); book(g, f < SUCK ? k * 1.1 : hole * 0.9, f * 0.4, f === REV, hole); g.restore(); }), { drop: [22, 16] });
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
/* 25 — the knife arrives a moment late */
const stab: Shot["draw"] = (c) => {
  const f = c.f, HIT = 5, thr = c.k1(HIT - 3, HIT, ease.in), quiv = Math.exp(-Math.max(0, f - HIT) * 0.2) * Math.sin(f * 2.6) * (f >= HIT ? 1 : 0), lift = c.k(22, 32), peek = c.k(33, 38); c.shake(HIT, 10, 34); c.cam.z = 1.03 + 0.06 * c.k1(0, c.n, ease.sine);
  softHall(c, 30, RUST); if (f >= HIT && f < HIT + 3) c.layer(0.4, (g) => impact(g, 540, 900, "#FFECC6", "#007D78", 6 + f));
  c.layer(1, (g) => {
    // Pintya behind the page
    actor(g, (g) => at(g, 560, 1700, 2.1, 0, () => person(g, pintyaC, { hL: [-96, -40], bL: 1, handL: "none", hR: [330, -96], bR: -1, handR: "none", head: { r: -9 * peek, y: 6 * lift }, face: { t: 0, m: f < 22 ? { ...VIS.X, s: 0.8 } : { ...VIS.U, o: 0.18, s: -0.1 }, bl: [0.8 + 0.4 * peek, -0.1], br: [0.8 + 0.4 * peek, -0.1], ll: 1.1 * blink(c, 26, 46), lr: 1.1 * blink(c, 26, 46), ix: -0.1, iy: 0.9, cheek: 0.2 } })), { drop: [22, 14] });
    const y = lerp(1510, 1430, lift) + quiv * 5, bl = thr * 1.0, x = lerp(470, 510, lift);
    paint(g, tube([[1150, 1150], [1060, 1500], [x + 230, y + 300]], [300, 280, 210], 0.7), H.PINTYA.skin, { ink: 9, seed: 550, sz: 200 });
    if (thr > 0) at(g, x + 230, y + 300, 2.3, -96, () => hand(g, H.PINTYA.skin, HP.fist, { ink: 4.6, wrap: true, flip: true }));
    actor(g, (g) => at(g, x, y, 2.35, -6 + quiv * 3 + 4 * lift, () => T.booklet(g, 4.6, (q) => headR(q, { ...HL.PRINT, ix: 0, iy: f >= HIT ? -0.2 : 0 }, 6))), { drop: [24, 16] });
    // blade straight through, towards us
    if (f >= HIT) { const cx = x + 8, cy = y - 46; FX.flaps(g, cx, cy, 34, 1.4, 9, { sx: 1.7, sy: 0.7, ink: 6 }); if (peek > 0.5 && f > 36) { /* slit widened: an eye looks through */ } at(g, cx, cy, 1, quiv * 4, () => { paint(g, [[-26, 0], [28, 0], [46 * bl, 170 * bl], [22, 330 * bl], [-10, 392 * bl], [-34 * bl, 200 * bl]], "#dfe6f7", { ink: 9, seed: 551, round: 0.3, sc: "#8b86b8", hc: "#ffffff", sz: 90 }); brush(g, [[-6, 20], [2, 330]], 6, { col: "#ffffff", seed: 552 }); }); FX.scraps(g, cx, cy, f - HIT, 9, 26, 6); thwack(g, cx, cy, 240, (f - HIT) / 6, PAL.gold, 6); }
  });
};
export const PART4: Shot[] = [
  { id: "E01_20", from: 816, to: 862, action: "पिंट्या जूते उतारकर सीधे रखे, फिर चाकू निकाले", draw: manners },
  { id: "E01_21", from: 862, to: 890, action: "रघु मोबाइल पर अपनी सेल्फ़ी देखे और छलाँग लगाए", draw: dive },
  { id: "E01_22", from: 890, to: 914, action: "फ़ोन के अंदर से: ठक, नाक टेढ़ी", draw: thunk },
  { id: "E01_23", from: 914, to: 972, action: "मादरचोद! प्रिंट चाहिए! फिर पुस्तिका दिखे", draw: needPrint },
  { id: "E01_24", from: 972, to: 1030, action: "पुस्तिका की फ़ोटो छुए; प्लेटें अलग; अंदर खिंचे, पैर आख़िर में", draw: enter },
  { id: "E01_25", from: 1030, to: 1080, action: "चाकू पुस्तिका के आर-पार", draw: stab },
];
void curve; void dab; void dots; void clipTo; type _C = Ctx; void (0 as unknown as _C);
