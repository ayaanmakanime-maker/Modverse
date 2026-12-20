/** Act 5 (S32-S35): the second awakening, coming to, the choice, the morning. */
import type { Scene, Ctx } from "./base";
import { cached } from "./base";
import { kn, kp, kf, k2, ease as E } from "../animation/tracks";
import { actor, shot, soft, light, eyeECU, probe } from "./kit";
import { ARI_BED } from "../characters/cast";
import { bust, WARM, sc } from "./act1";
import { room, sky, mullions, bigTree, bed, phoneProp } from "../sets/places";
import { painted, poly, grad, glow, shaft, texturize, leaf, drift, PI } from "../draw/paint";
import { W, H, rgba, stroke, mixCol, shadeCol, type G, type Pt } from "../draw/brush";
import { clamp, lerp, hash, tw } from "../utilities/math";
import type { Pose2 } from "../characters/char2d";

type Rect = [number, number, number, number];
const MORNING = 0.27;
/** What is outside his window: a soft morning, the street's tree, in the breeze. */
function outside(c: Ctx, r: Rect, treeX: number, treeY: number, treeS: number, breeze = 1) {
  const g = c.g;
  g.save();
  const R: Rect = [r[0] - 400, r[1] - 400, r[2] + 400, r[3] + 400];
  g.beginPath(); g.rect(R[0], R[1], R[2] - R[0], R[3] - R[1]); g.clip();
  sky(g, R, MORNING, false);
  glow(g, r[0] + (r[2] - r[0]) * 0.25, r[1] + (r[3] - r[1]) * 0.35, 380, "#FFF0C8", 0.7);
  // the houses across the road, softened by the morning haze
  for (let i = 0; i < 7; i++) {
    const x0 = R[0] + i * 230 + 40 * hash(i), w = 170 + 50 * hash(i * 3), h = 150 + 90 * hash(i * 5), base = treeY - 60;
    const col = mixCol(["#C9A88A", "#B8A08C", "#A8B0B8", "#C8B49A"][i % 4], "#DCE4EC", 0.45);
    painted(g, [[x0, base], [x0, base - h], [x0 + w / 2, base - h - 60], [x0 + w, base - h], [x0 + w, base]], col, { line: rgba("#6E6458", 0.5), lw: 2, seed: 952 + i, grad: 0.3 });
    for (let j = 0; j < 2; j++) poly(g, [[x0 + 30 + j * (w - 90), base - h + 40], [x0 + 60 + j * (w - 90), base - h + 40], [x0 + 60 + j * (w - 90), base - h + 80], [x0 + 30 + j * (w - 90), base - h + 80]], rgba("#FFF6E0", 0.7));
  }
  painted(g, [[R[0], treeY - 60], [R[2], treeY - 70], [R[2], R[3]], [R[0], R[3]]], "#9CB58A", { line: null, seed: 951, mottle: 0.6 });
  bigTree(g, treeX, treeY, treeS, c.t, 0, { breeze });
  g.restore();
}
/** A curtain panel gathered towards one side; open 0 (drawn) .. 1 (pulled back). */
function curtain(g: G, x0: number, x1: number, y0: number, y1: number, open: number, side: number, t: number, seed: number) {
  const w = (x1 - x0) * lerp(1, 0.28, open);
  const a = side < 0 ? x0 : x1 - w, b = a + w;
  const col = "#D8B88A";
  const sway = Math.sin(t * 1.3 + seed) * 6;
  const pts: Pt[] = [[a, y0], [b, y0], [b + sway, y1], [a + sway * 0.5, y1]];
  painted(g, pts, col, { line: "#5A4430", lw: 3, seed, grad: 0.45, mottle: 0.3 });
  const folds = 6;
  for (let i = 1; i < folds; i++) {
    const x = a + (w * i) / folds;
    stroke(g, [[x, y0 + 10], [x + sway * (i / folds), y1 - 6]], { w: 3, col: rgba("#8A6A48", 0.55), seed: seed + i, boil: 0.2 });
  }
  poly(g, [[x0 - 30, y0 - 20], [x1 + 30, y0 - 20], [x1 + 30, y0 - 4], [x0 - 30, y0 - 4]], "#5A4430");
}

// ---------------------------------------------------------------- the bedroom
const BED_WIN: Rect = [610, 430, 960, 1010];
const BEDROOM = () => cached("bedroom", W, H, 1.0, (g) => room(g, { wall: "#C9B8A0", floor: "#8A6E54", ceil: "#D8CAB4", vp: [500, 900], back: [90, 300, 1000, 1270], windows: [BED_WIN], seed: 171, floorLines: "boards", skirting: "#8A7458" }));
function bedroomBack(c: Ctx, curtainOpen = 0.35) {
  const g = c.g;
  outside(c, BED_WIN, 860, 1000, 210, 0.8);
  g.drawImage(BEDROOM(), 0, 0, W, H);
  poly(g, [[-600, H - 2], [W + 600, H - 2], [W + 600, H + 900], [-600, H + 900]], "#7E644C");
  mullions(g, BED_WIN, "#E8DCC8", 2, 2);
  curtain(g, BED_WIN[0] - 40, (BED_WIN[0] + BED_WIN[2]) / 2, BED_WIN[1] - 30, BED_WIN[3] + 60, curtainOpen, -1, c.t, 961);
  curtain(g, (BED_WIN[0] + BED_WIN[2]) / 2, BED_WIN[2] + 40, BED_WIN[1] - 30, BED_WIN[3] + 60, curtainOpen, 1, c.t, 971);
  // a framed photo (him and his friends, the tree behind), a shelf
  painted(g, [[230, 560], [380, 560], [380, 700], [230, 700]], "#3A2A20", { line: "#140E0A", lw: 3, seed: 981, grad: 0.3 });
  poly(g, [[242, 572], [368, 572], [368, 688], [242, 688]], "#9CB58A");
  shaft(g, [[BED_WIN[0], BED_WIN[3]], [BED_WIN[2], BED_WIN[3]], [760, 1990], [120, 1990]], "#FFF2C8", 0.22, 26);
}
/** Ari in bed. lie 1 = lying back (head to the left), 0 = sitting up. Clipped by the mattress top. */
function inBed(c: Ctx, hip: Pt, k: number, lie: number, pose: Pose2, face: Parameters<typeof actor>[4], mattress: number) {
  const g = c.g;
  g.save();
  g.beginPath(); g.rect(-2000, -2000, 6000, mattress + 2000 + 6 * k);
  // while lying back, his legs are under the blanket: cut them away so no foot pokes through
  if (lie > 0.3) g.rect(hip[0] + 10 * k, hip[1] - 16 * k, 3000, 3000);
  g.clip("evenodd");
  g.translate(hip[0], hip[1]); g.rotate(-lie * PI / 2); g.translate(-hip[0], -hip[1]);
  const pv = probe(c, ARI_BED, { x: 0, y: 0, k }, pose);
  actor(c, ARI_BED, { x: hip[0] - pv.pelvis[0], y: hip[1] - pv.pelvis[1], k }, pose, face, { rim: "#FFE9C0" });
  g.restore();
}
function blanket(g: G, x0: number, x1: number, top: number, lump: number, seed: number) {
  const pts: Pt[] = [[x0, top + 20], [x0 + (x1 - x0) * 0.2, top - lump * 0.6], [x0 + (x1 - x0) * 0.5, top - lump * 0.9], [x0 + (x1 - x0) * 0.78, top - lump * 1.25], [x0 + (x1 - x0) * 0.9, top - lump * 1.2], [x1, top - lump * 0.3], [x1 + 10, top + 140], [x0 - 10, top + 140]];
  painted(g, pts, "#8FA6C0", { line: "#2E3A4A", lw: 3, seed, grad: 0.45, mottle: 0.3, round: 0.7 });
  for (let i = 0; i < 4; i++) stroke(g, [[x0 + 60 + i * 150, top - lump * 0.4], [x0 + 110 + i * 150, top + 90]], { w: 2.4, col: rgba("#2E3A4A", 0.4), seed: seed + i, boil: 0.2 });
}

// ---------------------------------------------------------------- S32: you wake up in your bed (the match cut)
function windowReflect(g: G, x: number, y: number, r: number, a: number) {
  g.save(); g.globalAlpha = 0.45 * a;
  g.fillStyle = "#FFF6E0";
  g.fillRect(x - r * 0.42, y - r * 0.5, r * 0.3, r * 0.36);
  g.fillRect(x - r * 0.08, y - r * 0.5, r * 0.3, r * 0.36);
  g.restore();
}
const s32 = sc("S32", (c) => {
  const g = c.g;
  light(-0.5, -0.85);
  const wake = c.cue("wake2");
  const sh = shot(c.lt, [1.45]);
  if (sh.i === 0) {
    // the same framing as the very first shot: this time the eye snaps open
    const open = kn([[0, 0], [wake - 0.08, 0], [wake + 0.06, 1.12, E.out], [wake + 0.2, 0.98], [1.45, 1.0]], c.lta);
    const pupil = kn([[0, 0.62], [wake, 0.62], [wake + 0.3, 0.38, E.out]], c.lta);
    const look = k2([[0, [0, 0]], [wake + 0.15, [0, 0]], [wake + 0.3, [0.35, 0.2], E.out], [1.45, [0.3, 0.15]]], c.lta);
    c.cam = { x: 0, y: 0, z: kn([[0, 1.12], [1.45, 1.0, E.out]], c.lt), r: kn([[0, -6], [1.45, -2]], c.lt) };
    c.layer(1, () => eyeECU(g, W / 2, H / 2 + 40, 175, {
      open, lookX: look[0], lookY: look[1], pupil, brow: 0.1 + 0.35 * clamp(open), t: c.t, lidTremor: 0, seed: 17,
      reflect: (gg, x, y, r) => windowReflect(gg, x, y, r, clamp(open)),
    }));
    c.layer(1, () => glow(g, W * 0.7, H * 0.25, 900, "#FFF2D6", 0.3 * clamp(open)));
    c.grade = { ...WARM, fade: kn([[0, 0.85], [0.5, 0.6], [wake, 0.35], [wake + 0.15, 0]], c.lt), fadeCol: [10, 8, 6] };
    return;
  }
  // from above: lying in his own bed, morning light across the sheets; one deep breath
  const u = sh.t;
  c.cam = { x: 0, y: 0, z: kn([[0, 1.0], [0.6, 1.04]], u), r: 0 };
  c.layer(0.8, () => {
    grad(g, 0, 0, 0, H, [[0, "#C9B8A0"], [1, "#A8967E"]], [0, 0, W, H]);
    painted(g, [[60, 640], [1020, 640], [1020, 1980], [60, 1980]], "#EAE3D4", { line: "#6B5A44", lw: 3, seed: 991, grad: 0.3 });
    painted(g, [[270, 560], [810, 560], [830, 900], [250, 900]], "#F6F0E4", { line: "#8A7A60", lw: 3, seed: 992, round: 0.8, grad: 0.4 });
  });
  const breath = Math.sin(clamp(u / 0.5) * PI);
  c.layer(1, () => {
    bust(c, ARI_BED, [540, 740], 8.5, -4, kp([[0, { view: 0.02, pitch: -0.25, armL: [8, 20, 0], armR: [8, 20, 0], shL: 0.6 * breath, shR: 0.6 * breath }]], u), ["confusion", { lookY: 0.35, lookX: 0.15, mOpen: 0.12 + 0.15 * breath }], { rim: "#FFE9C0", blink: false });
    painted(g, [[40, 1330 - 10 * breath], [1040, 1300 - 10 * breath], [1040, 1990], [40, 1990]], "#8FA6C0", { line: "#2E3A4A", lw: 3, seed: 993, grad: 0.45, mottle: 0.3, round: 0.3 });
    for (let i = 0; i < 4; i++) stroke(g, [[120 + i * 230, 1300], [180 + i * 220, 1900]], { w: 2.4, col: rgba("#2E3A4A", 0.4), seed: 994 + i, boil: 0.2 });
    shaft(g, [[700, 0], [1080, 0], [1080, 1990], [300, 1990]], "#FFF2C8", 0.25, 30);
  });
  c.grade = { sat: 1.02, tint: [1.05, 1.0, 0.94], vignette: 0.3 };
});

// ---------------------------------------------------------------- S33: finally coming to
const MATTRESS = 1500;
const HIP: Pt = [430, 1440];
const s33 = sc("S33", (c) => {
  const g = c.g;
  light(0.7, -0.6);
  const sh = shot(c.lt, [1.3]);
  if (sh.i === 0) {
    // side on: he sits up, slowly, an arm pushing him up
    c.cam = { x: -40, y: 300, z: kn([[0, 1.3], [1.3, 1.38]], c.lt), r: 0 };
    c.layer(0.8, () => bedroomBack(c, 0.3));
    const lie = 1 - E.inOut(clamp((c.lta - 0.12) / 0.95));
    const pose = kp([[0, ["stand", { view: 0.95, armL: [6, 10, 0], armR: [10, 20, 0] }]], [0.4, ["stand", { view: 0.95, armL: [-30, 20, 0], handL: "flat", bow: 0.1 }]], [1.1, ["stand", { view: 0.85, bow: 0.12, armL: [30, 30, 0], armR: [30, 40, 0], pitch: 0.1 }]]], c.lta);
    c.layer(1, () => {
      // headboard, pillow, bedside table with the phone
      painted(g, [[90, 1120], [130, 1120], [130, 1720], [90, 1720]], "#6B4A32", { line: "#2B1D12", lw: 3, seed: 1001, grad: 0.3 });
      painted(g, [[-60, 1360], [80, 1360], [80, 1720], [-60, 1720]], "#7A5A3E", { line: "#2B1D12", lw: 3, seed: 1002, grad: 0.3 });
      phoneProp(g, 10, 1345, 26, 1.5, 0.2);
      painted(g, [[120, 1500], [1040, 1500], [1040, 1640], [120, 1640]], "#EAE3D4", { line: "#6B5A44", lw: 3, seed: 1003, grad: 0.3, round: 0.3 });
      painted(g, [[140, 1420], [330, 1420], [340, 1505], [130, 1505]], "#F6F0E4", { line: "#8A7A60", lw: 3, seed: 1004, round: 0.8, grad: 0.4 });
      inBed(c, HIP, 3.2, lie, pose, kf([[0, ["confusion", { eyeL: 0.8, eyeR: 0.8 }]], [0.9, ["confusion", { lookX: 0.4 }]]], c.lta), MATTRESS);
      blanket(g, HIP[0] - 20 - 140 * lie, 1040, MATTRESS - 10, 70, 1005);
      painted(g, [[120, 1640], [1040, 1640], [1040, 1700], [120, 1700]], "#6B4A32", { line: "#2B1D12", lw: 3, seed: 1006, grad: 0.3 });
    });
    c.grade = { sat: 1.02, tint: [1.05, 1.0, 0.94], vignette: 0.3 };
    return;
  }
  // close: is this real? the room, the window, the phone - eyes moving between them
  const u = sh.t;
  c.layer(0.5, () => soft(g, 7, () => { g.save(); g.translate(-300, -420); g.scale(1.6, 1.6); bedroomBack(c, 0.3); g.restore(); }));
  c.layer(1, () => bust(c, ARI_BED, [540, 900], 19, 0, kp([[0, { view: 0.3, pitch: 0.05 }], [0.45, { view: 0.15, turn: -0.25, pitch: 0.1 }], [0.85, { view: 0.4, turn: 0.2, pitch: -0.05 }]], c.lta - sh.t0),
    kf([[0, ["confusion", { lookX: 0.3 }]], [0.4, ["confusion", { lookX: -0.7, lookY: -0.3 }]], [0.8, ["disbelief", { lookX: 0.8, lookY: 0.2 }]]], c.lta - sh.t0), { rim: "#FFE9C0" }));
  c.layer(1, () => glow(g, 900, 600, 600, "#FFF2C8", 0.25));
  c.grade = { sat: 1.02, tint: [1.05, 1.0, 0.94], vignette: 0.3 };
  void u;
});

// ---------------------------------------------------------------- S34: maybe you forget; but I guess that's up to you
const s34 = sc("S34", (c) => {
  const g = c.g;
  light(0.7, -0.6);
  const fo = c.cue("forget"), up = c.cue("up_to_you");
  const sh = shot(c.lt, [1.65, 3.0]);
  if (sh.i === 0) {
    // the phone lights up on the bedside table; his hand goes to it, and stops
    c.layer(0.6, () => soft(g, 6, () => { g.save(); g.translate(-200, -300); g.scale(1.5, 1.5); bedroomBack(c, 0.3); g.restore(); }));
    c.layer(1, () => {
      painted(g, [[-40, 1300], [560, 1300], [560, 1990], [-40, 1990]], "#7A5A3E", { line: "#2B1D12", lw: 4, seed: 1011, grad: 0.35, mottle: 0.3 });
      painted(g, [[-40, 1260], [600, 1260], [600, 1310], [-40, 1310]], "#8A6A4A", { line: "#2B1D12", lw: 4, seed: 1012, grad: 0.3 });
      const buzz = c.lt < fo + 0.3 && Math.floor(c.t * 12) % 4 < 2 ? 3 : 0;
      g.save(); g.translate(280 + buzz, 1236); g.scale(1, 0.4); phoneProp(g, 0, 0, 110, 1.57, 1, ""); g.restore();
      glow(g, 280, 1230, 220, "#BFD8EC", 0.5);
      bust(c, ARI_BED, [820, 760], 13, 0, kp([[0, { view: 0.55, pitch: 0.4, armR: [20, 40, 0] }], [0.7, { view: 0.6, pitch: 0.5, bow: 0.1, armR: [58, 18, 0], frontR: 1, handR: "open" }, E.out], [fo, { view: 0.6, pitch: 0.5, bow: 0.12, armR: [64, 14, 0], frontR: 1, handR: "open" }], [fo + 0.25, { view: 0.6, pitch: 0.4, bow: 0.1, armR: [60, 24, 0], frontR: 1, handR: "relax" }, E.out]], c.lta),
        kf([[0, ["neutral", { lookX: -0.6, lookY: -0.6 }]], [fo, ["confusion", { lookX: -0.6, lookY: -0.6 }]], [fo + 0.3, ["curiosity", { lookX: 0.2, lookY: -0.2 }]]], c.lta), { dir: -1, rim: "#FFE9C0" });
    });
    c.grade = { sat: 1.02, tint: [1.05, 1.0, 0.94], vignette: 0.32 };
    return;
  }
  if (sh.i === 1) {
    // the window: morning light, the tree, and one blue leaf crossing the sun
    const u = sh.t;
    c.cam = { x: 0, y: 0, z: kn([[0, 1.0], [1.35, 1.06]], u), r: 0 };
    const win: Rect = [150, 260, 930, 1560];
    c.layer(0.6, () => outside(c, win, 760, 1500, 420, 1.0));
    c.layer(0.9, () => {
      poly(g, [[0, 0], [W, 0], [W, win[1]], [0, win[1]]], "#C9B8A0");
      poly(g, [[0, win[3]], [W, win[3]], [W, H], [0, H]], "#B8A68E");
      poly(g, [[0, 0], [win[0], 0], [win[0], H], [0, H]], "#C2B098");
      poly(g, [[win[2], 0], [W, 0], [W, H], [win[2], H]], "#BCA992");
      mullions(g, win, "#E8DCC8", 2, 2);
      curtain(g, win[0] - 60, (win[0] + win[2]) / 2, win[1] - 40, win[3] + 120, 0.45, -1, c.t, 961);
      curtain(g, (win[0] + win[2]) / 2, win[2] + 60, win[1] - 40, win[3] + 120, 0.45, 1, c.t, 971);
      shaft(g, [[300, 300], [620, 300], [700, 1560], [380, 1560]], "#FFF2C8", 0.3, 20);
      texturize(g, 0, 0, W, H, 0.35);
    });
    const d = drift(u, 860, 520, { fall: 260, sway: 90, freq: 0.5, seed: 33 });
    c.layer(1, () => leaf(g, d.x - u * 380, d.y, 78, d.rot, d.turn, { seed: 34, glow: 0.6 }));
    c.grade = { sat: 1.05, tint: [1.05, 1.0, 0.94], vignette: 0.25 };
    return;
  }
  // close on him, in the sunlight: he knows that leaf. And a small, real smile.
  const ua = c.lta - sh.t0, ul = up - sh.t0;
  c.layer(0.5, () => soft(g, 7, () => { g.save(); g.translate(-300, -420); g.scale(1.6, 1.6); bedroomBack(c, 0.4); g.restore(); }));
  c.layer(1, () => {
    bust(c, ARI_BED, [520, 900], 20, 0, kp([[0, { view: -0.3, pitch: -0.05 }], [ul, { view: -0.25, pitch: -0.08, head: 3 }], [ul + 0.4, { view: -0.25, pitch: -0.05, head: 4 }]], ua),
      kf([[0, ["curiosity", { lookX: 0.6, lookY: 0.1 }]], [0.45, ["realisation", { lookX: 0.6, lookY: 0.1 }]], [ul - 0.15, ["vulnerability", { lookX: 0.5 }]], [ul + 0.2, ["gratitude", { smile: 0.55, lookX: 0.4 }], E.out]], ua), { dir: -1, rim: "#FFF0C8" });
    glow(g, 1000, 700, 700, "#FFF2C8", 0.35);
    shaft(g, [[1080, 300], [1080, 900], [300, 1300], [400, 900]], "#FFF2C8", 0.18, 30);
  });
  c.grade = { sat: 1.05, tint: [1.06, 1.0, 0.93], vignette: 0.28 };
});

// ---------------------------------------------------------------- S35: he opens the curtains; the morning; the leaf goes
const s35 = sc("S35", (c) => {
  const g = c.g;
  light(0, -0.4);
  const u = c.lt;
  const open = E.inOut(clamp((u - 0.25) / 1.3));
  const win: Rect = [170, 300, 910, 1440];
  c.cam = { x: 0, y: kn([[0, 260], [c.dur, 40]], u), z: kn([[0, 1.55], [1.6, 1.4], [c.dur, 1.0, E.inOut]], u), r: 0 };
  c.layer(0.55, () => outside(c, win, 700, 1400, 460, 1.1));
  c.layer(0.8, () => {
    poly(g, [[-400, -400], [W + 400, -400], [W + 400, win[1]], [-400, win[1]]], "#C9B8A0");
    poly(g, [[-400, win[3]], [W + 400, win[3]], [W + 400, H + 600], [-400, H + 600]], "#B8A68E");
    poly(g, [[-400, -400], [win[0], -400], [win[0], H + 600], [-400, H + 600]], "#C2B098");
    poly(g, [[win[2], -400], [W + 400, -400], [W + 400, H + 600], [win[2], H + 600]], "#BCA992");
    mullions(g, win, "#E8DCC8", 2, 2);
    painted(g, [[win[0] - 40, win[3]], [win[2] + 40, win[3]], [win[2] + 50, win[3] + 40], [win[0] - 50, win[3] + 40]], "#E8DCC8", { line: "#8A7A60", lw: 3, seed: 1021, grad: 0.3 });
    // a plant on the sill, the phone beside it
    painted(g, [[760, win[3] - 70], [830, win[3] - 70], [820, win[3]], [770, win[3]]], "#B0623E", { line: "#4A2414", lw: 2.4, seed: 1022, grad: 0.3 });
    for (let i = 0; i < 5; i++) leaf(g, 795 + (i - 2) * 16, win[3] - 100 - 10 * Math.abs(i - 2), 40, -PI / 2 + (i - 2) * 0.4 + Math.sin(c.t + i) * 0.05, 1, { col: "#5E8C4A", vein: "#A4C27E", seed: 1023 + i });
    texturize(g, -400, -400, W + 800, H + 1000, 0.3);
  });
  // him, from behind, at the window: his fists hold the curtains' edges and carry them apart
  const call = tw(u, 3.0, 3.6);
  const place = { x: 540, y: 2160, k: 4.2 };
  const poseAt = (tt: number) => kp([
    [0, ["stand", { view: 2.0, armL: [36, 46, 0], armR: [36, 46, 0], abL: 6, abR: 6, handL: "fist", handR: "fist" }]],
    [0.3, ["stand", { view: 2.0, armL: [40, 30, 0], armR: [40, 30, 0], abL: 18, abR: 18, handL: "fist", handR: "fist" }]],
    [1.5, ["stand", { view: 2.0, armL: [30, 10, 0], armR: [30, 10, 0], abL: 70, abR: 70, handL: "fist", handR: "fist" }], E.inOut],
    [2.2, ["stand", { view: 2.0, pitch: -0.15, armL: [4, 10, 0], armR: [4, 10, 0], abL: 6, abR: 6 }], E.inOut],
    [3.0, ["stand", { view: 1.95, pitch: -0.2, head: -4 }]],
    [3.6, ["stand", { view: 1.9, pitch: -0.15, head: -6, armR: [24, 150, 0], abR: 22, twR: 40, handR: "hold" }], E.inOut],
    [c.dur, ["stand", { view: 1.88, pitch: -0.12, head: -7, armR: [24, 150, 0], abR: 22, twR: 40, handR: "hold" }]],
  ], tt);
  const xc = (win[0] + win[2]) / 2, x0 = win[0] - 90, x1 = win[2] + 90;
  const z1 = c.cam.z, z85 = 1 + (c.cam.z - 1) * 0.85;
  const toCurtain = (x: number) => W / 2 + ((x - W / 2) * z1) / z85; // his layer -> the curtains' layer
  const gripOpen = (tt: number): [number, number] => {
    const h = probe(c, ARI_BED, place, poseAt(tt)).hand;
    const l = toCurtain(Math.min(h.L[0], h.R[0])), r = toCurtain(Math.max(h.L[0], h.R[0]));
    return [clamp((1 - (l - x0) / (xc - x0)) / 0.72), clamp((1 - (x1 - r) / (x1 - xc)) / 0.72)];
  };
  const REL = 1.5; // he lets go here; the curtains run on to fully open
  const [hl, hr] = gripOpen(Math.min(c.lta, REL));
  const run = E.inOut(clamp((u - REL) / 0.45));
  const openL = lerp(hl, 1, run), openR = lerp(hr, 1, run);
  // the light pours in as the curtains part
  c.layer(0.85, () => {
    shaft(g, [[win[0] + 100, win[1]], [win[2] - 60, win[1]], [W + 200, H + 500], [-200, H + 500]], "#FFF2C8", 0.12 + 0.25 * open, 30);
    curtain(g, x0, xc, win[1] - 50, win[3] + 260, openL, -1, c.t, 961);
    curtain(g, xc, x1, win[1] - 50, win[3] + 260, openR, 1, c.t, 971);
  });
  c.layer(1, () => actor(c, ARI_BED, place, poseAt(c.lta), "relief", { rim: "#FFF2C8", dim: 0.18 * (1 - open) }));
  void call;
  // the leaf drifts out, up into the morning
  const lu = clamp((u - 1.4) / 3.6);
  if (lu > 0) c.layer(0.9, () => leaf(g, lerp(560, 860, lu) + Math.sin(lu * 9) * 40, lerp(1050, 520, E.out(lu)), lerp(46, 22, lu), Math.sin(lu * 6) * 0.8, Math.cos(lu * 7), { seed: 41, glow: 0.4, alpha: 1 - clamp((lu - 0.85) / 0.15) }));
  c.grade = { sat: 1.05, tint: [1.05, 1.0, 0.94], vignette: 0.24, lift: 4 * open };
});

export const ACT5: Scene[] = [s32, s33, s34, s35];
void [mixCol, shadeCol, bed, MORNING];
