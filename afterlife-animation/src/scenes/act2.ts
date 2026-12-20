/** Act 2 (S09-S17): a life passing, work, money, the dim apartment, the people who hurt, small wounds, "I didn't", silence, Noor. */
import type { Scene, Ctx } from "./base";
import { cached } from "./base";
import { SCN } from "../config";
import { kn, kp, kf, k2, ease as E } from "../animation/tracks";
import { walk } from "../animation/poses";
import { actor, shot, soft, light, eyeECU, probe } from "./kit";
import { ARI, ARI_BABY, ARI_CHILD, ARI_TEEN, ARI_OLD, ARI_SHIRT, MAYA, KELL, DAD, NOOR, OMA, SELA, extra } from "../characters/cast";
import { hall, bust, coldAt, WARM, COLD, mixG, sc, BACK_SOFT } from "./act1";
import { room, sky, mullions, desk, wallClock, sofa, street, paperField, phoneProp } from "../sets/places";
import { painted, poly, grad, glow, shaft, texturize, filt, leaf, drift, radial, PI } from "../draw/paint";
import { W, H, rgba, stroke, shape, mixCol, shadeCol, type Pt } from "../draw/brush";
import { clamp, lerp, hash, tw, steps } from "../utilities/math";
import type { Spec } from "../characters/char2d";

const SKIN = ARI.skin;
/** Hand seen from above: palm, four fingers, thumb (top-down inserts). */
export function handTop(c: Ctx, x: number, y: number, s: number, rot: number, side = 1, curl = 0, sleeve = "#C9CDD0") {
  const g = c.g;
  g.save(); g.translate(x, y); g.rotate(rot); g.scale(side, 1);
  painted(g, [[-0.55 * s, 0.9 * s], [0.55 * s, 0.9 * s], [0.6 * s, 2.4 * s], [-0.6 * s, 2.4 * s]], sleeve, { line: "#2B2F38", lw: 2.6, seed: 5, grad: 0.3 });
  painted(g, [[-0.45 * s, 0], [0.45 * s, 0], [0.5 * s, 0.95 * s], [-0.42 * s, 0.95 * s]], SKIN, { line: "#1B120F", lw: 2.6, seed: 6, round: 0.6, grad: 0.3, mottle: 0.2 });
  for (let i = 0; i < 4; i++) {
    const fx = -0.36 * s + i * 0.24 * s, L = (0.75 + 0.12 * Math.sin(i * 1.3 + 0.6)) * s * (1 - 0.5 * curl);
    stroke(g, [[fx, 0.05 * s], [fx - 0.03 * s, -L * 0.55], [fx - 0.02 * s, -L]], { w: 0.2 * s + 5, col: "#1B120F", seed: 10 + i, taper: [0, 0.2] });
    stroke(g, [[fx, 0.05 * s], [fx - 0.03 * s, -L * 0.55], [fx - 0.02 * s, -L]], { w: 0.2 * s, col: SKIN, seed: 10 + i, taper: [0, 0.2] });
  }
  stroke(g, [[0.42 * s, 0.6 * s], [0.75 * s, 0.25 * s], [0.85 * s, -0.15 * s]], { w: 0.24 * s + 5, col: "#1B120F", seed: 20, taper: [0, 0.2] });
  stroke(g, [[0.42 * s, 0.6 * s], [0.75 * s, 0.25 * s], [0.85 * s, -0.15 * s]], { w: 0.24 * s, col: SKIN, seed: 20, taper: [0, 0.2] });
  g.restore();
}
export function banknote(c: Ctx, x: number, y: number, s: number, rot: number, seed: number, a = 1) {
  const g = c.g;
  g.save(); g.globalAlpha = a; g.translate(x, y); g.rotate(rot);
  painted(g, [[-1.1 * s, -0.5 * s], [1.1 * s, -0.5 * s], [1.1 * s, 0.5 * s], [-1.1 * s, 0.5 * s]], "#9DB58A", { line: "#3A4A30", lw: 2.4, seed, grad: 0.25, mottle: 0.4, round: 0.1 });
  g.strokeStyle = rgba("#3A4A30", 0.6); g.lineWidth = 2;
  g.beginPath(); g.ellipse(0, 0, 0.3 * s, 0.36 * s, 0, 0, 2 * PI); g.stroke();
  g.strokeRect(-0.95 * s, -0.38 * s, 1.9 * s, 0.76 * s);
  g.restore();
}
function bill(c: Ctx, x: number, y: number, s: number, rot: number, seed: number) {
  const g = c.g;
  g.save(); g.translate(x, y); g.rotate(rot);
  painted(g, [[-0.8 * s, -1.05 * s], [0.8 * s, -1.05 * s], [0.8 * s, 1.05 * s], [-0.8 * s, 1.05 * s]], "#EDE8DC", { line: "#4A4036", lw: 2.4, seed, grad: 0.2, round: 0.05 });
  for (let i = 0; i < 7; i++) stroke(g, [[-0.6 * s, -0.6 * s + i * 0.18 * s], [(-0.6 + 0.9 + 0.3 * hash(seed + i)) * s, -0.6 * s + i * 0.18 * s]], { w: 3, col: rgba("#6B6458", 0.6), seed: seed + i, boil: 0.2 });
  g.save(); g.rotate(-0.25); g.strokeStyle = "#B0262B"; g.lineWidth = 6; g.strokeRect(-0.55 * s, 0.25 * s, 1.1 * s, 0.4 * s);
  g.fillStyle = "#B0262B"; g.font = `${Math.round(0.3 * s)}px "Lora"`; g.textAlign = "center"; g.fillText("DUE", 0, 0.56 * s); g.restore();
  g.restore();
}

// ---------------------------------------------------------------- S09: born, lived, got old (match cuts)
const AGES: [number, Spec, number, string][] = [[0, ARI_BABY, 23.6, "nursery"], [0.44, ARI_CHILD, 18.7, "street"], [0.86, ARI_TEEN, 18, "bus"], [1.1, ARI_SHIRT, 17.5, "office"], [1.34, ARI_OLD, 18, "window"]];
const s09 = sc("S09", (c) => {
  const g = c.g;
  light(-0.55, -0.8);
  const sh = shot(c.lt, AGES.slice(1).map((a) => a[0]));
  const [, sp, k, bg] = AGES[sh.i];
  const u = sh.t;
  // backdrops, soft
  c.layer(0.5, () => soft(g, 5, () => {
    if (bg === "nursery") {
      grad(g, 0, 0, 0, H, [[0, "#F2D9A0"], [1, "#D9B27A"]], [0, 0, W, H]);
      for (let i = 0; i < 9; i++) for (let j = 0; j < 14; j++) { g.fillStyle = rgba("#FFF6E0", 0.35); g.beginPath(); g.arc(60 + i * 130 + (j % 2) * 65, 60 + j * 140, 10, 0, 2 * PI); g.fill(); }
      glow(g, 300, 400, 700, "#FFF4D6", 0.7);
    }
    else if (bg === "street") g.drawImage(cached("street_morning", W, H, 0.5, (gg) => street(gg, 0.3)), 0, 0, W, H);
    else if (bg === "bus") g.drawImage(cached("street_dusk", W, H, 0.5, (gg) => street(gg, 0.8)), 0, 0, W, H);
    else if (bg === "office") soft(g, 6, () => { sky(g, OFFICE_WIN, 0.3, true); g.drawImage(OFFICE(), 0, 0, W, H); mullions(g, OFFICE_WIN, "#3A4440", 2, 2); });
    else { grad(g, 0, 0, 0, H, [[0, "#8C9098"], [1, "#5A5E66"]], [0, 0, W, H]); poly(g, [[600, 200], [1000, 200], [1000, 900], [600, 900]], "#C9D2DA"); }
  }));
  if (bg === "nursery") c.layer(0.7, () => {
    // a mobile turning above the crib
    const a = c.t * 0.6;
    stroke(g, [[540, -20], [540, 300]], { w: 3, col: "#6B5A44", seed: 3, boil: 0 });
    stroke(g, [[540 - 300 * Math.cos(a), 300 + 20 * Math.sin(a)], [540 + 300 * Math.cos(a), 300 - 20 * Math.sin(a)]], { w: 6, col: "#8C6E4A", seed: 4 });
    for (let i = 0; i < 4; i++) {
      const x = 540 + Math.cos(a + i * PI / 2) * 280, d = Math.sin(a + i * PI / 2);
      const y = 400 + i * 22;
      stroke(g, [[x, 300], [x, y - 50]], { w: 2, col: "#6B5A44", seed: 5 + i, boil: 0 });
      painted(g, Array.from({ length: 5 }, (_, j) => [x + Math.cos(j * 1.2566 - PI / 2) * 56 * (0.45 + 0.55 * Math.abs(d)), y + Math.sin(j * 1.2566 - PI / 2) * 56] as Pt), ["#3E7BD6", "#E0B33C", "#C8553D", "#7FA88A"][i], { line: "#2B231C", lw: 3, seed: 7 + i, round: 0.6, grad: 0.3 });
    }
  });
  const babyPose = bg === "nursery";
  const bob = bg === "street" ? Math.abs(Math.sin(c.t * 9)) * 14 : bg === "bus" ? Math.sin(c.t * 6) * 4 : 0;
  const pose = babyPose
    ? kp([[0, ["stand", { view: 0.12, pitch: -0.4, head: -8, armL: [34, 40, 0], armR: [34, 40, 0], twL: 30, twR: 30, handL: "fist", handR: "fist", frontL: 1, frontR: 1 }]], [0.3, ["stand", { view: 0.15, pitch: -0.5, head: -10, lean: -2, armL: [34, 40, 0], armR: [38, 36, 0], twL: 30, twR: 30, handL: "fist", handR: "fist", frontL: 1, frontR: 1 }]]], c.lta)
    : kp([[0, { view: bg === "street" ? 0.35 : 0.15, pitch: 0 }], [0.4, { view: bg === "street" ? 0.4 : 0.2, pitch: bg === "window" ? 0.2 : 0 }]], u);
  const face = bg === "nursery" ? ["curiosity", { eyeL: 1.1, eyeR: 1.1, smile: 0.2 }] : bg === "street" ? ["curiosity", { smile: 0.25 }] : bg === "bus" ? ["exhaustion", { lookX: 0.4 }] : bg === "office" ? "exhaustion" : ["regret", { lookY: -0.2 }];
  c.layer(1, () => {
    bust(c, sp, [540, 820 + bob], k, 0, pose, face as never, { dir: -1 });
  });
  if (bg === "nursery") c.layer(1.15, () => {
    // crib bars and rail in front of him
    for (let i = 0; i < 8; i++) painted(g, [[30 + i * 150, 1420], [58 + i * 150, 1420], [58 + i * 150, 2000], [30 + i * 150, 2000]], "#F6EEDC", { line: "#8C7A5E", lw: 3, seed: 400 + i, grad: 0.3 });
    painted(g, [[-20, 1380], [1100, 1380], [1100, 1436], [-20, 1436]], "#F2E6CC", { line: "#8C7A5E", lw: 3.4, seed: 420, grad: 0.4, round: 0.4 });
  });
  c.grade = { sat: 0.9, tint: [1.02, 1.0, 0.97], vignette: 0.3, fade: kn([[0, 0.85], [0.12, 0]], c.lt), fadeCol: [6, 5, 4] };
});

// ---------------------------------------------------------------- S10: working every day (time-lapse)
export const OFFICE_WIN: [number, number, number, number] = [180, 420, 560, 900];
export const OFFICE = () => cached("office", W, H, 1.0, (g) => room(g, { wall: "#6E7E78", floor: "#4A4E50", ceil: "#8A948E", vp: [560, 900], back: [120, 280, 1000, 1180], windows: [OFFICE_WIN], seed: 61, floorLines: "tiles", skirting: "#3A4040" }));
const s10 = sc("S10", (c) => {
  const g = c.g;
  light(0.6, -0.7);
  const u = c.u;
  const hours = lerp(9, 23.5, E.inOut(u));
  const h = clamp((hours - 6) / 18);
  const st = c.rate(8);
  c.cam = { x: 40, y: 220, z: 1.25, r: 0 };
  c.layer(0.8, () => {
    sky(g, OFFICE_WIN, steps(h, 8), true);
    g.drawImage(OFFICE(), 0, 0, W, H);
    mullions(g, OFFICE_WIN, "#3A4440", 2, 2);
    // fluorescent strips
    for (let i = 0; i < 3; i++) poly(g, [[260 + i * 220, 300], [400 + i * 220, 300], [400 + i * 220, 315], [260 + i * 220, 315]], hours > 21 && i !== 2 ? "#3A4040" : "#F4FAF8");
    wallClock(g, 800, 470, 62, hours);
  });
  // coworkers at the back desks: present by day, gone by night (time-lapse flicker)
  c.layer(0.9, () => {
    for (let i = 0; i < 3; i++) {
      const x = 330 + i * 250;
      const leave = 0.35 + i * 0.15;
      const here = st / c.dur < leave + 0.05 * Math.sin(i + Math.floor(st * 8));
      if (here) actor(c, extra(10 + i, { outfit: "shirt", top: ["#8FA3B0", "#B0A08A", "#7A8C7A"][i] }), { x: x + 20, y: 1150, k: 1.45 }, kp([[0, ["type", { view: 0.02, pitch: 0.15 }]]], st), "neutral", { dim: 0.3 });
      desk(g, x, 1165, 95, 70 + i, h < 0.9 && here ? 0.6 : 0.15);
    }
  });
  // Ari at his desk, in profile, sinking as the hours go
  const slump = E.inOut(clamp(st / c.dur));
  c.layer(1.05, () => {
    const place = { x: 790, y: 1850, k: 4.0 };
    const pose = kp([[0, ["type", { view: 1, bow: 0.18 }]], [c.dur, ["type", { view: 1, bow: 0.5, neck: 14, pitch: 0.3, shL: -1.5, shR: -1.5 }]]], st);
    // desk, keyboard, a side-on monitor; the chair under him
    painted(g, [[150, 1520], [720, 1520], [720, 1545], [150, 1545]], "#7A6C5C", { line: "#2B231C", lw: 3, seed: 90 });
    painted(g, [[170, 1545], [195, 1545], [195, 1840], [170, 1840]], "#3A322C", { line: "#1B1510", lw: 2, seed: 91 });
    painted(g, [[520, 1250], [552, 1244], [552, 1436], [520, 1430]], "#1E2228", { line: "#0B0C0E", lw: 2.6, seed: 92, round: 0.2 });
    stroke(g, [[552, 1250], [552, 1430]], { w: 3, col: rgba("#CFE6F6", 0.85), seed: 93, boil: 0 });
    poly(g, [[530, 1432], [540, 1432], [542, 1514], [528, 1514]], "#1A1C20");
    painted(g, [[490, 1512], [580, 1512], [584, 1521], [486, 1521]], "#24272C", { line: "#0B0C0E", lw: 2, seed: 94 });
    painted(g, [[575, 1508], [690, 1505], [694, 1520], [572, 1520]], "#2E3238", { line: "#0B0C0E", lw: 2, seed: 95 });
    const pv = probe(c, ARI_SHIRT, place, pose, { dir: -1 });
    const [px, py] = pv.pelvis, K = place.k;
    painted(g, [[px - 26 * K, py + 6 * K], [px + 20 * K, py + 6 * K], [px + 22 * K, py + 13 * K], [px - 26 * K, py + 13 * K]], "#2A2E36", { line: "#0B0C0E", lw: 3, seed: 96, round: 0.5, grad: 0.3 });
    painted(g, [[px + 14 * K, py + 6 * K], [px + 20 * K, py + 6 * K], [px + 30 * K, py - 44 * K], [px + 22 * K, py - 46 * K]], "#2A2E36", { line: "#0B0C0E", lw: 3, seed: 97, round: 0.5, grad: 0.3 });
    poly(g, [[px - 3 * K, py + 13 * K], [px + 3 * K, py + 13 * K], [px + 3 * K, place.y - 6 * K], [px - 3 * K, place.y - 6 * K]], "#1A1C20");
    stroke(g, [[px - 26 * K, place.y - 2 * K], [px, place.y - 7 * K], [px + 26 * K, place.y - 2 * K]], { w: 2.4 * K, col: "#1A1C20", seed: 98, boil: 0 });
    glow(g, 600, 1340, 260, "#A9D0EC", 0.35 + 0.25 * (1 - Math.sin(h * PI)));
    actor(c, ARI_SHIRT, place, pose, kf([[0, "exhaustion"], [c.dur, ["exhaustion", { eyeL: 0.4, eyeR: 0.4 }]]], st), { dir: -1, rim: "#BFE0F4" });
    void slump;
  });
  c.grade = { sat: lerp(0.8, 0.6, u), tint: [0.92, 0.98, 1.04], vignette: 0.34 };
});

// ---------------------------------------------------------------- S11: the dream they sold, never a penny spare, barely a home
function payEnvelope(c: Ctx, x: number, y: number, s: number, open: number) {
  const g = c.g;
  painted(g, [[x - 1.6 * s, y - s], [x + 1.6 * s, y - s], [x + 1.6 * s, y + s], [x - 1.6 * s, y + s]], "#C9B48E", { line: "#4A3C30", lw: 3, seed: 21, grad: 0.3, mottle: 0.3, round: 0.06 });
  stroke(g, [[x - 1.6 * s, y + s], [x, y + 0.1 * s], [x + 1.6 * s, y + s]], { w: 2.4, col: rgba("#4A3C30", 0.6), seed: 22 });
  // the flap, folded up as it opens
  const fy = y - s - 1.1 * s * open + (1 - open) * 0.9 * s;
  painted(g, [[x - 1.6 * s, y - s], [x + 1.6 * s, y - s], [x, fy + 0.5 * s * (1 - open)]], "#BCA47C", { line: "#4A3C30", lw: 3, seed: 23, grad: 0.4, round: 0.05 });
  g.save(); g.translate(x - 0.9 * s, y + 0.35 * s); g.rotate(-0.08);
  g.strokeStyle = rgba("#7A2A22", 0.75); g.lineWidth = 4; g.strokeRect(-0.42 * s, -0.22 * s, 0.84 * s, 0.44 * s);
  g.fillStyle = rgba("#7A2A22", 0.75); g.font = `${Math.round(0.28 * s)}px "Lora"`; g.textAlign = "center"; g.fillText("PAY", 0, 0.1 * s); g.restore();
}
function wallet(c: Ctx, x: number, y: number, s: number) {
  const g = c.g;
  for (const sx of [-1, 1]) {
    const x0 = x + (sx < 0 ? -2.05 : 0.05) * s;
    painted(g, [[x0, y - 1.3 * s], [x0 + 2 * s, y - 1.3 * s], [x0 + 2 * s, y + 1.3 * s], [x0, y + 1.3 * s]], sx < 0 ? "#5A3A24" : "#63412A", { line: "#1B120C", lw: 4, seed: 23 + sx, grad: 0.35, mottle: 0.5, round: 0.12 });
    g.save(); g.setLineDash([10, 8]); g.strokeStyle = rgba("#C9A46C", 0.6); g.lineWidth = 2.4;
    g.strokeRect(x0 + 0.12 * s, y - 1.18 * s, 1.76 * s, 2.36 * s); g.restore();
  }
  // card slots on the left, empty; a clear window on the right, empty
  for (let i = 0; i < 3; i++) painted(g, [[x - 1.9 * s, y - 0.9 * s + i * 0.55 * s], [x - 0.2 * s, y - 0.9 * s + i * 0.55 * s], [x - 0.2 * s, y - 0.62 * s + i * 0.55 * s], [x - 1.9 * s, y - 0.62 * s + i * 0.55 * s]], "#4A2E1C", { line: "#1B120C", lw: 2.4, seed: 30 + i, grad: 0.3 });
  stroke(g, [[x + 0.3 * s, y - 0.2 * s], [x + 1.75 * s, y - 0.2 * s]], { w: 3, col: "#1B120C", seed: 40 });
  stroke(g, [[x, y - 1.3 * s], [x, y + 1.3 * s]], { w: 5, col: "#2A1A10", seed: 41, boil: 0 });
}
const s11 = sc("S11", (c) => {
  const g = c.g;
  light(-0.4, -0.9);
  const sh = shot(c.lt, [1.35, 3.1]);
  if (sh.i === 0) {
    // top-down: the pay envelope opens, a few notes slide out, and the bills slide over them
    const u = sh.t;
    grad(g, 0, 0, 0, H, [[0, "#6E5A48"], [1, "#4A3C30"]], [0, 0, W, H]);
    texturize(g, 0, 0, W, H, 0.6);
    for (let i = 0; i < 9; i++) stroke(g, [[-20, 260 + i * 190], [1100, 250 + i * 190]], { w: 2, col: rgba("#3A2C20", 0.35), seed: 60 + i, boil: 0 });
    payEnvelope(c, 540, 720, 170, E.out(clamp(u / 0.35)));
    const sold = c.cue("sold");
    for (let i = 0; i < 4; i++) {
      const out = E.out(clamp((u - 0.25 - i * 0.07) / 0.35));
      const eaten = clamp((c.lt - sold - 0.1 - i * 0.1) / 0.15);
      banknote(c, 540 + (i - 1.5) * 110 * out, 760 + 330 * out + i * 12, 150, (i - 1.5) * 0.14 * out, 30 + i, 1 - eaten);
    }
    for (let i = 0; i < 5; i++) {
      const tIn = sold - 0.1 + i * 0.1;
      const k = E.out(clamp((c.lt - tIn) / 0.22));
      if (k > 0) bill(c, lerp(i % 2 ? 1300 : -250, 340 + i * 100, k), lerp(1500 + (i % 3) * 200, 1050 + (i % 2) * 70, k), 170, -0.3 + i * 0.16, 50 + i);
    }
    handTop(c, 380 - 40 * E.out(clamp(u / 0.3)), 1560, 120, 0.25, 1, 0.15);
    c.grade = { sat: 0.85, vignette: 0.4 };
    return;
  }
  if (sh.i === 1) {
    // the wallet, open in his hands: empty, and one coin
    const u = sh.t;
    grad(g, 0, 0, 0, H, [[0, "#3A3028"], [1, "#2A221C"]], [0, 0, W, H]);
    texturize(g, 0, 0, W, H, 0.6);
    c.cam = { x: 0, y: 0, z: kn([[0, 1], [1.75, 1.12]], u), r: 0 };
    c.layer(1, () => {
      wallet(c, 540, 960, 200);
      const pc = c.cue("penny") - 1.35;
      const drop = clamp((u - pc + 0.28) / 0.28);
      const settle = clamp((u - pc) / 0.6);
      const spin = Math.cos((u - pc) * 22) * (1 - settle) + settle;
      g.save(); g.translate(lerp(600, 760, drop), lerp(500, 1080, E.in(drop)));
      g.rotate(0.3); g.scale(Math.max(0.12, Math.abs(spin)), 1);
      painted(g, Array.from({ length: 16 }, (_, i) => [Math.cos((i / 16) * 2 * PI) * 58, Math.sin((i / 16) * 2 * PI) * 58] as Pt), "#C9A45C", { line: "#5B4020", lw: 4, seed: 25, round: 1, grad: 0.4 });
      g.strokeStyle = rgba("#5B4020", 0.6); g.lineWidth = 3; g.beginPath(); g.arc(0, 0, 40, 0, 2 * PI); g.stroke();
      g.restore();
      handTop(c, 250, 1300, 130, 0.5, 1, 0.5);
      handTop(c, 830, 1300, 130, -0.5, -1, 0.5);
    });
    c.grade = { sat: 0.8, vignette: 0.45 };
    return;
  }
  // the night bus home: his profile against the window, lights sliding past
  const u = sh.t;
  grad(g, 0, 0, 0, H, [[0, "#0E141E"], [1, "#1A2230"]], [0, 0, W, H]);
  c.layer(0.3, () => {
    for (let i = 0; i < 18; i++) {
      const x = ((hash(i) * 1700 - u * (700 + 600 * hash(i * 3))) % 1700 + 1700) % 1700 - 300;
      glow(g, x, 380 + hash(i * 7) * 1000, 60 + 70 * hash(i * 2), i % 3 ? "#FFD58A" : "#E87A5A", 0.55);
    }
  });
  c.layer(0.7, () => {
    // window frame: a post, the rubber seal, the lower body of the bus
    painted(g, [[-20, 1460], [1100, 1460], [1100, 1990], [-20, 1990]], "#232A36", { line: "#0B0E14", lw: 4, seed: 26, grad: 0.3 });
    painted(g, [[-20, 210], [1100, 210], [1100, 290], [-20, 290]], "#2B3240", { line: "#0B0E14", lw: 4, seed: 27, grad: 0.3 });
    painted(g, [[150, 280], [205, 280], [205, 1470], [150, 1470]], "#2B3240", { line: "#0B0E14", lw: 4, seed: 28, grad: 0.3 });
    stroke(g, [[-20, 1450], [1100, 1450]], { w: 10, col: "#0E1218", seed: 29, boil: 0 });
  });
  c.layer(1, () => {
    painted(g, [[700, 700], [1100, 660], [1100, 1990], [760, 1990]], "#2A3446", { line: "#0B0E14", lw: 4, seed: 30, grad: 0.4, round: 0.3 });
    bust(c, ARI_SHIRT, [540, 860], 18, -4, kp([[0, { view: 0.72, pitch: 0.12, head: -4, armL: [30, 60, 0], armR: [30, 60, 0] }]], c.rate(8)), ["exhaustion", { eyeL: 0.45, eyeR: 0.45, lookX: -0.6 }], { dir: -1, rim: "#FFD58A" });
  });
  // passing light sweeps across his face
  const sw = ((u * 1.4) % 1);
  glow(g, lerp(1200, -200, sw), 860, 260, "#FFD58A", 0.22);
  c.grade = { sat: 0.75, tint: [0.92, 0.96, 1.06], vignette: 0.42 };
});

// ---------------------------------------------------------------- S12: the dim apartment; something stolen
export const FLAT_WIN: [number, number, number, number] = [200, 560, 430, 980];
export const FLAT = () => cached("flat", W, H, 1.0, (g) => room(g, { wall: "#3E4450", floor: "#2E2A28", ceil: "#2A2C34", vp: [520, 960], back: [110, 330, 930, 1260], door: [700, 640, 890, 1260], doorLight: "#1A1C22", windows: [FLAT_WIN], seed: 81, floorLines: "boards", skirting: "#22242A" }));
const s12 = sc("S12", (c) => {
  const g = c.g;
  light(0.8, -0.5);
  const open = E.out(clamp((c.lt + 0.25) / 0.7));
  const stolen = c.cue("stolen");
  c.cam = { x: 0, y: 120, z: kn([[0, 1.15], [c.dur, 1.25]], c.lt), r: 0 };
  c.layer(0.85, () => {
    sky(g, FLAT_WIN, 0.02, true);
    g.drawImage(FLAT(), 0, 0, W, H);
    mullions(g, FLAT_WIN, "#22242A", 2, 3);
    // a framed photo of the two of them, and a lamp, off
    painted(g, [[520, 640], [640, 640], [640, 780], [520, 780]], "#2A2420", { line: "#120E0C", lw: 3, seed: 86, grad: 0.3 });
    poly(g, [[532, 652], [628, 652], [628, 768], [532, 768]], "#6E6458");
    stroke(g, [[150, 1250], [150, 900]], { w: 6, col: "#1A1A1E", seed: 87, boil: 0 });
    painted(g, [[100, 820], [200, 820], [220, 910], [80, 910]], "#5A5248", { line: "#1A1612", lw: 2.6, seed: 88, grad: 0.3 });
    // the door swings open: a wedge of corridor light on the floor
    poly(g, [[700, 640], [700 + 190 * (1 - open), 640 - 20 * open], [700 + 190 * (1 - open), 1260 + 30 * open], [700, 1260]], "#4A3A2E");
    shaft(g, [[720, 1260], [890, 1260], [1100, 1990], [480, 1990]], "#F4D9A0", 0.45 * open, 20);
    poly(g, [[720, 660], [890, 660], [890, 1260], [720, 1260]], rgba("#F4D9A0", 0.5 * open));
    // a lamp, off; the window is a dark blue
    sofa(g, 360, 1420, 210, "#5A5068", 85);
    // she waited up: a plate under a cloth, a candle burnt down
    painted(g, [[300, 1560], [620, 1560], [640, 1600], [280, 1600]], "#4A3A2C", { line: "#1A120C", lw: 3, seed: 89, grad: 0.3 });
    for (const lx of [300, 610]) poly(g, [[lx, 1600], [lx + 14, 1600], [lx + 14, 1700], [lx, 1700]], "#2A2018");
    painted(g, [[360, 1545], [480, 1545], [470, 1562], [370, 1562]], "#D8D2C4", { line: "#4A4036", lw: 2.2, seed: 90, round: 0.6 });
    painted(g, [[372, 1548], [468, 1548], [452, 1510], [388, 1508]], "#B8AE9C", { line: "#4A4036", lw: 2.2, seed: 91, round: 0.8, grad: 0.3 });
    painted(g, [[545, 1528], [565, 1528], [565, 1560], [545, 1560]], "#E8DCC4", { line: "#4A4036", lw: 2, seed: 92 });
    stroke(g, [[555, 1528], [555, 1518]], { w: 2, col: "#1A1A1A", seed: 93, boil: 0 });
  });
  // Maya asleep on the sofa, head on the arm
  c.layer(0.9, () => actor(c, MAYA, { x: 330, y: 1550, k: 2.6 }, kp([[0, ["sitFront", { view: 0.3, head: 26, neck: 10, lean: -14, pitch: 0.3 }]]], c.rate(8)), "asleep", { dim: 0.45 }));
  // Ari in the doorway, a long shadow thrown across the floor towards us
  c.layer(0.95, () => {
    // his shadow, thrown by the corridor light down the floor towards us
    g.save(); g.globalAlpha = 0.55 * open;
    g.translate(795, 1262); g.transform(1, 0, 0.12, -1.35, 0, 0); g.translate(-795, -1262);
    actor(c, ARI_SHIRT, { x: 795, y: 1262, k: 2.4 }, kp([[0, ["hunch", { view: 0.15 }]], [1.2, ["slump", { view: 0.25, turn: -0.3 }]]], c.lta), "neutral", { flat: "#0E0C10" });
    g.restore();
    const glowA = kn([[0, 0.9], [stolen - 0.3, 0.8], [stolen + 0.4, 0, E.in]], c.lt);
    actor(c, ARI_SHIRT, { x: 795, y: 1262, k: 2.4 }, kp([[0, ["hunch", { view: 0.15 }]], [1.2, ["slump", { view: 0.25, turn: -0.3 }]], [stolen, ["slump", { view: 0.15, handL: "relax" }]]], c.lta), kf([[0, "exhaustion"], [stolen, ["regret", { lookX: -0.6 }]]], c.lta), { rim: "#F4D9A0", dim: 0.35, glow: glowA });
  });
  c.grade = { sat: 0.7, tint: [0.95, 0.96, 1.05], vignette: 0.5, fade: kn([[0, 0.5], [0.4, 0]], c.lt), fadeCol: [4, 4, 6] };
});

// ---------------------------------------------------------------- S13: that prick from work, school, ex, dad
function blinds(c: Ctx, col: string, lightCol: string) {
  const g = c.g;
  grad(g, 0, 0, 0, H, [[0, shadeCol(col, 1.1)], [1, shadeCol(col, 0.7)]], [0, 0, W, H]);
  for (let i = 0; i < 26; i++) {
    const y = 80 + i * 46;
    poly(g, [[120, y], [960, y], [960, y + 30], [120, y + 30]], rgba(lightCol, 0.18 + 0.05 * Math.sin(i)));
  }
  stroke(g, [[120, 60], [120, 1300]], { w: 8, col: shadeCol(col, 0.5), seed: 70, boil: 0 });
  stroke(g, [[960, 60], [960, 1300]], { w: 8, col: shadeCol(col, 0.5), seed: 71, boil: 0 });
  texturize(g, 0, 0, W, H, 0.5);
}
const s13 = sc("S13", (c) => {
  const g = c.g;
  light(0.5, -0.8);
  const work = c.cue("work"), school = c.cue("school"), ex = c.cue("ex"), dad = c.cue("dad");
  const sh = shot(c.lt, [school - 0.02, ex - 0.02, dad - 0.02]);
  const u = sh.t;
  const ariAt: Pt = [300, 1120];
  if (sh.i === 0) {
    c.layer(0.6, () => blinds(c, "#3A4A4E", "#DDEFF2"));
    c.layer(1, () => actor(c, KELL, { x: 720, y: 2060, k: 7.0 }, kp([[0, ["stand", { view: 0.3, pitch: 0.3 }]], [work - 0.3, ["stand", { view: 0.3, pitch: 0.35, armR: [60, 30, 0], abR: 20, handR: "point" }]], [work + 0.05, ["stand", { view: 0.35, pitch: 0.4, lean: -4, armR: [84, 6, 0], abR: 10, handR: "point", frontR: 1 }], E.back]], c.lta), kf([[0, "sneer"], [work, ["sneer", { mOpen: 0.4 }]]], c.lta), { dir: -1 }));
    c.layer(1.15, () => bust(c, ARI_SHIRT, ariAt, 15, 0, kp([[0, { view: 0.3, pitch: -0.2 }], [work, { view: 0.3, pitch: -0.1, shL: 1.5, shR: 1.5 }]], c.lta), kf([[0, "exhaustion"], [work, ["frustration", { lookX: 0.6, lookY: 0.3 }]]], c.lta)));
    c.grade = { sat: 0.65, tint: [0.92, 0.98, 1.04], vignette: 0.45 };
    return;
  }
  if (sh.i === 1) {
    // school: lockers, a lunch bench, the backs of the other kids
    c.layer(0.6, () => {
      grad(g, 0, 0, 0, H, [[0, "#C9B98A"], [1, "#8C7A5A"]], [0, 0, W, H]);
      for (let i = 0; i < 7; i++) painted(g, [[i * 160 - 20, 200], [i * 160 + 130, 200], [i * 160 + 130, 1250], [i * 160 - 20, 1250]], ["#5A7A8C", "#6A8A9A"][i % 2], { line: "#2A3A44", lw: 3, seed: 300 + i, grad: 0.3, mottle: 0.3 });
      for (let i = 0; i < 7; i++) for (let j = 0; j < 3; j++) stroke(g, [[i * 160 + 20, 260 + j * 22], [i * 160 + 90, 260 + j * 22]], { w: 4, col: "#2A3A44", seed: 320 + i * 3 + j, boil: 0 });
      poly(g, [[0, 1250], [W, 1250], [W, H], [0, H]], "#A89470");
      texturize(g, 0, 0, W, H, 0.5);
    });
    c.layer(0.9, () => {
      const tops = ["#3E6B9A", "#9A4E6B", "#6B8A3E"];
      for (let i = 0; i < 3; i++) actor(c, extra(30 + i, { age: 9, height: 128, headScale: 1.4, outfit: "tee", top: tops[i], female: i === 1, hairStyle: i === 1 ? "long" : "short" }), { x: 560 + i * 170, y: 1560, k: 4.4 }, kp([[0, ["sitSide", { view: 1.85, head: (i - 1) * 6 }]]], 0), "neutral", { dim: 0.15 });
      painted(g, [[440, 1420], [1100, 1420], [1100, 1460], [440, 1460]], "#8C6A44", { line: "#3A2A18", lw: 3, seed: 340, grad: 0.3 });
    });
    c.layer(1.15, () => bust(c, ARI_CHILD, ariAt, 15, 0, kp([[0, { view: 0.35, pitch: 0.2 }]], u), ["vulnerability", { tears: 0.3, lookX: 0.6 }]));
    c.grade = { sat: 0.7, vignette: 0.45 };
    return;
  }
  if (sh.i === 2) {
    // the ex: a back walking out of the door, a suitcase rolling behind
    c.layer(0.6, () => {
      grad(g, 0, 0, 0, H, [[0, "#4A4250"], [1, "#2A2430"]], [0, 0, W, H]);
      poly(g, [[600, 380], [900, 380], [900, 1320], [600, 1320]], "#F2D9A8");
      glow(g, 750, 900, 500, "#F4D9A0", 0.35);
      stroke(g, [[590, 1320], [590, 370], [910, 370], [910, 1320]], { w: 14, col: "#1E1A22", seed: 360, boil: 0 });
      poly(g, [[0, 1320], [W, 1320], [W, H], [0, H]], "#2E2830");
      texturize(g, 0, 0, W, H, 0.5);
    });
    const wx = 760 + u * 50;
    c.layer(0.9, () => {
      actor(c, extra(41, { female: true, hairStyle: "long", outfit: "coat", top: "#6B5A4A", height: 166 }), { x: wx, y: 1500, k: 3.6 }, kp([[0, [walk(u * 1.6, 0.6), { view: 1.85, armR: [-12, 10, 0] }]]], u), "neutral", { dim: 0.35 });
      painted(g, [[wx + 70, 1380], [wx + 140, 1380], [wx + 140, 1500], [wx + 70, 1500]], "#5A2E2A", { line: "#1A0E0C", lw: 3, seed: 361, grad: 0.3, round: 0.3 });
      stroke(g, [[wx + 105, 1380], [wx + 60, 1250]], { w: 5, col: "#1A1A1A", seed: 362, boil: 0 });
    });
    c.layer(1.15, () => bust(c, ARI, ariAt, 15, 0, kp([[0, { view: 0.35, pitch: 0.1 }]], u), ["grief", { tears: 0.4, lookX: 0.7 }]));
    c.grade = { sat: 0.6, vignette: 0.45 };
    return;
  }
  // dad: stern, arms folded, over a lowered teenage head
  c.layer(0.6, () => {
    grad(g, 0, 0, 0, H, [[0, "#5A4A3E"], [1, "#2E2620"]], [0, 0, W, H]);
    painted(g, [[640, 300], [900, 300], [900, 640], [640, 640]], "#3A2E24", { line: "#120E0A", lw: 4, seed: 380, grad: 0.3 });
    poly(g, [[662, 322], [878, 322], [878, 618], [662, 618]], "#7A8A7A");
    poly(g, [[0, 1350], [W, 1350], [W, H], [0, H]], "#2A221C");
    texturize(g, 0, 0, W, H, 0.5);
  });
  c.layer(1, () => actor(c, DAD, { x: 720, y: 2040, k: 7.0 }, kp([[0, ["clasp", { view: 0.25, pitch: 0.4, armL: [22, 118, 0], armR: [22, 118, 0], twL: 85, twR: 85 }]]], u), "sternDad", { dir: -1 }));
  c.layer(1.15, () => bust(c, ARI_TEEN, ariAt, 15, 0, kp([[0, { view: 0.3, pitch: 0.6 }]], u), ["regret", { lookY: -0.7 }]));
  c.grade = { sat: 0.65, vignette: 0.45 };
});

// ---------------------------------------------------------------- S14: twisting knives, little cuts, adding salt (paper)
const PAPER = () => cached("paperField", W, H, 1.0, (g) => paperField(g));
const s14 = sc("S14", (c) => {
  const g = c.g;
  light(-0.5, -0.8);
  const kn_ = c.cue("knives"), cu = c.cue("cuts"), sa = c.cue("salt");
  g.drawImage(PAPER(), 0, 0, W, H);
  const pose = kp([[0, ["hunch", { view: 0.2 }]], [kn_, ["hunch", { view: 0.2, bow: 0.18, shL: 1, shR: 1 }]], [cu + 0.1, ["slump", { view: 0.2, armL: [10, 60, 0], twL: 60 }]], [sa + 0.2, ["slump", { view: 0.2, bow: 0.4, armL: [14, 100, 0], twL: 70, frontL: 1 }]]], c.lta);
  // the cut-paper figure: a drop shadow, then cream paper
  c.layer(1, () => {
    g.save(); g.translate(18, 16); actor(c, ARI, { x: 540, y: 1840, k: 7.6 }, pose, "neutral", { flat: "rgba(0,0,0,0.55)" }); g.restore();
    actor(c, ARI, { x: 540, y: 1840, k: 7.6 }, pose, "neutral", { flat: "#E9DFC8" });
    // the cuts: thin dark slits with a lifted paper edge, appearing one by one (twisting)
    const cuts: [number, number, number, number, number][] = [[kn_, 500, 760, 0.7, 170], [kn_ + 0.25, 600, 1000, -0.5, 140], [cu, 530, 1180, 0.3, 120], [cu + 0.15, 620, 680, 1.1, 100], [cu + 0.3, 470, 940, -0.9, 110]];
    for (const [t0, x, y, a, L] of cuts) {
      const k = E.out(clamp((c.lt - t0) / 0.18));
      if (k <= 0) continue;
      const tw_ = Math.sin(clamp((c.lt - t0) / 0.5) * PI) * 0.25;
      const d: Pt = [Math.cos(a + tw_) * L * k / 2, Math.sin(a + tw_) * L * k / 2];
      stroke(g, [[x - d[0], y - d[1]], [x, y + 4], [x + d[0], y + d[1]]], { w: 15, col: "#5A1416", seed: Math.round(x), taper: [0.9, 0.9] });
      stroke(g, [[x - d[0], y - d[1]], [x, y + 2], [x + d[0], y + d[1]]], { w: 6, col: "#1A0608", seed: Math.round(x) + 1, taper: [0.9, 0.9] });
      stroke(g, [[x - d[0], y - d[1] - 8], [x + d[0], y + d[1] - 8]], { w: 4, col: "#FFF8EA", seed: Math.round(y), taper: [0.9, 0.9] });
    }
    // salt
    if (c.lt > sa - 0.1) for (let i = 0; i < 70; i++) {
      const tt = c.lt - sa + 0.1 - hash(i) * 0.4;
      if (tt < 0) continue;
      const x = 440 + hash(i * 3.3) * 240, y = 420 + tt * (900 + 500 * hash(i * 7.1));
      if (y > 1300) continue;
      g.fillStyle = rgba("#FFFFFF", 0.9); g.fillRect(x, y, 5, 5);
    }
  });
  c.grade = { sat: 0.85, vignette: 0.5, fade: kn([[0, 0.7], [0.25, 0]], c.lt), fadeCol: [10, 8, 8] };
}, { dissolveIn: 0.25 });

// ---------------------------------------------------------------- S15: "how I lived? I didn't. There you fucking go"
const s15 = sc("S15", (c) => {
  const g = c.g;
  light(-0.55, -0.8);
  const di = c.cue("didnt"), go = c.cue("go");
  c.cam = { x: 250, y: 540, z: kn([[0, 2.45], [c.dur, 2.6]], c.lt), r: 0 };
  hall(c, { blurBack: 1, arm: 1, spin: 0, swing: 0, lit: 0.3 });
  const pose = kp([
    [0, ["sitSide", "slump", { view: 0.35, pitch: 0.5 }]],
    [0.6, ["sitSide", "hunch", { view: 0.3, pitch: -0.05, turn: -0.15 }]],
    [di - 0.2, ["sitSide", { view: 0.3, armL: [20, 70, 0], armR: [20, 70, 0], abL: 12, abR: 12, twL: -30, twR: -30, shL: 0.5, shR: 0.5 }]],
    [di + 0.1, ["sitSide", "shrug", { view: 0.25, head: -5 }], E.back],
    [go - 0.25, ["sitSide", "shrug", { view: 0.25, head: -3, shL: 2.6, shR: 2.6 }]],
    [go + 0.12, ["sitSide", "handsFall", { view: 0.3, bow: 0.2, pitch: 0.4 }], E.in],
  ], c.lta);
  const face = kf([[0, "disappointment"], [0.6, ["frustration", { browAng: 0.4 }]], [di, ["disbelief", { smile: -0.3, browL: 0.4, browR: 0.4 }]], [go - 0.3, ["frustration", { mOpen: 0.15 }]], [go + 0.2, ["exhaustion", { lookY: -0.5 }]]], c.lta);
  c.layer(1.08, () => actor(c, ARI, { x: 815, y: 1772, k: 2.3 }, pose, face, { dir: -1 }));
  c.grade = mixG(WARM, COLD, 1);
});

// ---------------------------------------------------------------- S16: the silence (held, on threes)
const s16 = sc("S16", (c) => {
  const g = c.g;
  light(-0.55, -0.8);
  const t8 = c.rate(8);
  c.cam = { x: 0, y: 110, z: 1.22, r: 0 };
  hall(c, { arm: 1, spin: 0, swing: 0, lit: 0.3 });
  c.layer(1.0, () => {
    actor(c, OMA, { x: 300, y: 1560, k: 2.05 }, kp([[0, ["clasp", { view: 0.45 }]]], t8), ["concern", { eyeL: t8 > 1.9 && t8 < 2.0 ? 0.05 : 1, eyeR: t8 > 1.9 && t8 < 2.0 ? 0.05 : 1 }], { blink: false });
    actor(c, SELA, { x: 640, y: 1530, k: 1.95 }, kp([[0, ["stand", { view: 0.55, armL: [16, 100, 0], twL: 70, frontL: 1 }]]], t8), "concern", { dir: -1 });
    actor(c, NOOR, { x: 470, y: 1600, k: 2.2 }, kp([[0, ["stand", { view: 0.45 }]], [2.4, ["stand", { view: 0.5, bow: 0.06 }]]], t8), "concern");
  });
  c.layer(1.08, () => actor(c, ARI, { x: 815, y: 1772, k: 2.3 }, kp([[0, ["sitSide", "handsFall", { view: 0.3, bow: 0.22, pitch: 0.45 }]]], t8), ["exhaustion", { lookY: -0.6 }], { dir: -1 }));
  // one leaf, falling very slowly through the stillness
  const d = drift(c.lt, 430, 380, { fall: 300, sway: 70, freq: 0.22, seed: 12 });
  c.layer(1.0, () => leaf(g, d.x, d.y, 28, d.rot, d.turn, { seed: 13 }));
  c.grade = mixG(WARM, COLD, 1);
}, { rate: 8 });

// ---------------------------------------------------------------- S17: "oh my child, oh my heart, did you not see your power?"
const s17 = sc("S17", (c) => {
  const g = c.g;
  light(-0.55, -0.8);
  const heart = c.cue("heart1"), pw = c.cue("power");
  const sh = shot(c.lt, [2.55]);
  const warmth = 1 - coldAt(c.t);
  if (sh.i === 0) {
    // Noor crosses to him and kneels; she takes his hand
    c.cam = { x: 120, y: 470, z: 2.15, r: 0 };
    hall(c, { blurBack: 1, arm: 1, spin: 0, swing: 0, lit: 0.3 + 0.7 * warmth });
    const wk = clamp(c.lt / 1.3);
    const np = kp([[0, [walk(c.lt * 1.1, 0.7), { view: 0.95, pitch: 0.1 }]], [1.25, ["stand", { view: 0.8, bow: 0.1, pitch: 0.2 }]], [1.8, ["sitSide", { view: 0.7, pitch: 0.1, bow: 0.08 }], E.inOut], [heart - 0.15, ["sitSide", { view: 0.7, pitch: 0.05, armR: [62, 28, 0], abR: 8, handR: "palm", frontR: 1 }]], [2.55, ["sitSide", { view: 0.7, pitch: 0, lean: 4, armR: [70, 20, 0], abR: 8, handR: "palm", frontR: 1 }]]], c.lta);
    c.layer(1.06, () => actor(c, NOOR, { x: lerp(380, 640, E.out(wk)), y: 1745 + 27 * tw(c.lt, 1.25, 1.8), k: 2.3 }, np, kf([[0, "concern"], [1.6, "warm"]], c.lta)));
    c.layer(1.08, () => actor(c, ARI, { x: 815, y: 1772, k: 2.3 }, kp([[0, ["sitSide", "handsFall", { view: 0.9, bow: 0.22, pitch: 0.45 }]], [1.5, ["sitSide", { view: 0.95, bow: 0.15, pitch: 0.3 }]], [heart + 0.1, ["sitSide", { view: 0.95, bow: 0.12, pitch: 0.25, armL: [55, 25, 0], handL: "relax" }]]], c.lta), kf([[0, ["exhaustion", { lookY: -0.6 }]], [1.4, ["vulnerability", { lookY: -0.3 }]]], c.lta), { dir: -1 }));
    c.grade = mixG(WARM, COLD, 1 - warmth);
    return;
  }
  // close on him: uncertain; warm light comes back onto his face
  c.layer(0.5, () => g.drawImage(BACK_SOFT(), -620, -380, W * 2.2, H * 2.2));
  c.layer(1, () => {
    bust(c, ARI, [540, 880], 20, 0, kp([[2.55, { view: -0.25, pitch: 0.35 }], [pw - 0.1, { view: -0.3, pitch: 0.1, head: -3 }], [pw + 0.6, { view: -0.32, pitch: -0.05, head: -4 }]], c.lta),
      kf([[2.55, ["vulnerability", { lookX: -0.3, lookY: -0.4, tears: 0.2 }]], [pw, ["realisation", { lookX: -0.5, eyeL: 1.05, eyeR: 1.05, tears: 0.35 }]], [pw + 0.8, ["vulnerability", { lookX: -0.5, tears: 0.45, browIn: 0.6 }]]], c.lta), { dir: -1, rim: "#FFE0A8" });
    glow(g, 260, 700, 700, "#FFD9A0", 0.3 * warmth);
  });
  c.grade = mixG(WARM, COLD, 1 - warmth);
});

export const ACT2: Scene[] = [s09, s10, s11, s12, s13, s14, s15, s16, s17];
void [eyeECU, k2, shape, mixCol, shadeCol, radial, phoneProp];
