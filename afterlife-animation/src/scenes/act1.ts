/** Act 1 (S01-S08): the awakening, the welcome, "wasn't that special?", the shock, the confession. */
import type { Scene, Ctx, G } from "./base";
import { cached } from "./base";
import { SCN } from "../config";
import { kn, kp, kf, k2, resolveFace, ease as E } from "../animation/tracks";
import { actor, shot, povLids, eyeECU, hallReflection, soft, light, probe, type Place } from "./kit";
import { drawChar, type Spec, type Pose2 } from "../characters/char2d";
import { ARI, NOOR, OMA, SELA } from "../characters/cast";
import { hallBack, banner, bunting, lantern, partyTable, daybed, motes, HALL } from "../sets/hall";
import { leaf, drift, glow, grad, poly, painted, texturize, filt, radial, PI } from "../draw/paint";
import { W, H, rgba, stroke, type Pt } from "../draw/brush";
import { clamp, lerp, hash, noise1, tw } from "../utilities/math";
import { createCanvas } from "@napi-rs/canvas";

export const sc = (id: string, draw: (c: Ctx) => void, o: Partial<Scene> = {}): Scene => ({ id, start: SCN[id].start, end: SCN[id].end, draw, ...o });
export const WARM = { sat: 1.04, tint: [1.03, 1.0, 0.95] as [number, number, number], vignette: 0.26 };
export const COLD = { sat: 0.5, tint: [0.92, 0.98, 1.08] as [number, number, number], lift: 6, vignette: 0.34 };
export const mixG = (a: typeof WARM & { lift?: number }, b: typeof COLD, k: number) => ({
  sat: lerp(a.sat, b.sat, k), tint: [0, 1, 2].map((i) => lerp(a.tint[i], b.tint[i], k)) as [number, number, number],
  lift: lerp(a.lift ?? 0, b.lift ?? 0, k), vignette: lerp(a.vignette, b.vignette, k),
});
/** The hall's coldness (0 warm .. 1 pale/cold) over the whole film's first half. */
export const coldAt = (t: number) => tw(t, 15.6, 16.6) * (1 - tw(t, 46.0, 49.0));

// ---------------------------------------------------------------- the hall, layered
export type HallOpt = { arm?: number; spin?: number; swing?: number; lit?: number; bed?: boolean; table?: boolean; blurBack?: number };
const BACK = () => cached("hallBack", W, H, 1.6, (g) => hallBack(g));
export const BACK_SOFT = () => cached("hallBackSoft", W, H, 0.8, (g) => { filt(g, "blur(5px)"); g.drawImage(BACK(), 0, 0, W, H); filt(g, "none"); });
export function hall(c: Ctx, o: HallOpt = {}) {
  const g = c.g;
  c.layer(0.86, () => {
    // the coffered ceiling carries on above the painting, for shots that look up
    grad(g, 0, -900, 0, 4, [[0, "#3E3026"], [1, "#5A4636"]], [-900, -900, W + 1800, 905]);
    g.drawImage((o.blurBack ?? 0) > 0 ? BACK_SOFT() : BACK(), 0, 0, W, H);
  });
  const lit = o.lit ?? 1;
  c.layer(0.9, () => {
    lantern(g, 210, 560, 30, c.t, 1, lit);
    lantern(g, 870, 520, 28, c.t, 2, lit);
    lantern(g, 545, 300, 22, c.t, 3, lit);
    banner(g, c.t, { swing: o.swing ?? 1 });
  });
  c.layer(0.95, () => {
    bunting(g, [-40, 150], [1120, 175], 120, c.t * (o.swing ?? 1), 11, 16, 42);
    motes(g, c.t, [380, 500, 340, 900], 26, 5);
  });
  if (o.table !== false) c.layer(1.0, () => partyTable(g, 175, 1335, 125, o.arm ?? 0, o.spin ?? c.t * 3.5));
  if (o.bed !== false) c.layer(1.08, () => daybed(g, 800, 1700, 215));
}
/** A low upholstered pouf under a seated actor (drawn before the actor). */
export function pouf(c: Ctx, sp: Spec, place: Place, pose: Pose2, col = "#B0744A", o: { dir?: number } = {}) {
  const pv = probe(c, sp, place, pose, { dir: o.dir ?? 1 });
  const K = place.k, [px, py] = pv.pelvis, top = py + 9 * K, bot = place.y - 1 * K;
  const g = c.g;
  painted(g, [[px - 24 * K, top + 3 * K], [px - 20 * K, top - 2 * K], [px + 20 * K, top - 2 * K], [px + 24 * K, top + 3 * K], [px + 23 * K, bot], [px - 23 * K, bot]], col, { line: "#2F1E14", lw: 3, seed: 731, grad: 0.4, mottle: 0.3, round: 0.5 });
  stroke(g, [[px - 23 * K, top + 4 * K], [px, top + 7 * K], [px + 23 * K, top + 4 * K]], { w: 2.2, col: rgba("#2F1E14", 0.6), seed: 732 });
  for (let i = -2; i <= 2; i++) stroke(g, [[px + i * 9 * K, top + 8 * K], [px + i * 9.5 * K, bot - 2 * K]], { w: 1.6, col: rgba("#2F1E14", 0.35), seed: 733 + i, boil: 0 });
}
/** Character bust placed so that its head lands at `at`, rotated by rot (deg). */
export function bust(c: Ctx, sp: Spec, at: Pt, k: number, rot: number, pose: Pose2, face: Parameters<typeof actor>[4], o: Parameters<typeof actor>[5] = {}) {
  const probe = createCanvas(2, 2).getContext("2d");
  const out = drawChar(probe, sp, pose, resolveFace(face), { x: 0, y: 0, k }, { t: c.t, dir: o.dir ?? 1, flat: "#000", blink: false });
  const g = c.g;
  g.save();
  g.translate(at[0], at[1]);
  g.rotate((rot * PI) / 180);
  g.translate(-out.head[0], -out.head[1]);
  const r = actor(c, sp, { x: 0, y: 0, k }, pose, face, o);
  g.restore();
  // report the joints in the caller's coordinates (the bust's own frame is translated and rotated)
  const ca = Math.cos((rot * PI) / 180), sa = Math.sin((rot * PI) / 180);
  const T = (p: Pt): Pt => { const x = p[0] - out.head[0], y = p[1] - out.head[1]; return [at[0] + x * ca - y * sa, at[1] + x * sa + y * ca]; };
  return { ...r, head: T(r.head), chest: T(r.chest), heart: T(r.heart), pelvis: T(r.pelvis), eyes: T(r.eyes), hand: { ...r.hand, L: T(r.hand.L), R: T(r.hand.R) }, foot: { L: T(r.foot.L), R: T(r.foot.R) } };
}

// ---------------------------------------------------------------- S01: ECU, the eye opens
const s01 = sc("S01", (c) => {
  const g = c.g, t = c.lt;
  light(-0.5, -0.85);
  // eye opening: two failed tries, then open at "afterlife"
  const open = kn([[0, 0], [0.32, 0], [0.44, 0.22, E.out], [0.56, 0.05], [0.7, 0.05], [0.96, 0.75, E.out], [1.1, 0.95, E.back], [1.42, 0.92]], c.lta);
  const pupil = kn([[0, 0.62], [0.95, 0.62], [1.25, 0.4, E.out]], c.lta);
  const look = k2([[0, [0, 0]], [1.0, [0.0, 0.1]], [1.2, [-0.35, 0.25], E.out], [1.42, [-0.3, 0.2]]], c.lta);
  c.cam = { x: 0, y: 0, z: kn([[0, 1.12], [1.42, 1.0, E.out]], c.t), r: kn([[0, -6], [1.42, -2]], c.t) };
  c.layer(1, () => {
    eyeECU(g, W / 2, H / 2 + 40, 175, {
      open, lookX: look[0], lookY: look[1], pupil, brow: 0.1 + 0.25 * open, t: c.t, lidTremor: open < 0.1 ? 1 : 0, seed: 17,
      reflect: (gg, x, y, r) => hallReflection(gg, x, y, r, clamp(open)),
    });
  });
  // the window light grows as the eye lets it in
  c.layer(1, () => glow(g, W * 0.3, H * 0.25, 900, "#FFF2D6", 0.25 * clamp(open)));
  // a blue leaf drifts across, close to the lens (out of focus)
  const lt = c.t - 0.45;
  if (lt > 0) {
    const d = drift(lt, -120, 260, { fall: 160, sway: 60, freq: 0.4, seed: 2 });
    c.layer(1.4, () => soft(g, 6, () => leaf(g, d.x + lt * 640, d.y, 210, d.rot + 1.2, d.turn, { seed: 4 })));
  }
  c.grade = { ...WARM, fade: kn([[0, 1], [0.3, 0.55], [0.96, 0.1], [1.4, 0]], c.t), fadeCol: [10, 8, 6], blur: kn([[0, 3], [1.1, 0]], c.t) };
});

// ---------------------------------------------------------------- S02: POV, they lean in
const CEIL = () => cached("ceilingPOV", W, H, 1.0, (g) => {
  // looking straight up: coffered ceiling converging on a bright oculus
  g.fillStyle = "#6E5644"; g.fillRect(0, 0, W, H);
  const cx = W / 2, cy = H * 0.36;
  for (let i = 0; i < 12; i++) {
    const a = (i / 12) * 2 * PI;
    stroke(g, [[cx + Math.cos(a) * 180, cy + Math.sin(a) * 180], [cx + Math.cos(a) * 2400, cy + Math.sin(a) * 2400]], { w: 26, col: "#4E3B2E", seed: 300 + i, boil: 0 });
  }
  for (const r of [300, 520, 860, 1400]) { g.strokeStyle = "#4E3B2E"; g.lineWidth = 18; g.beginPath(); g.arc(cx, cy, r, 0, 2 * PI); g.stroke(); }
  g.fillStyle = radial(g, cx, cy, 700, [[0, "rgba(255,246,224,0.9)"], [0.25, "rgba(240,222,190,0.5)"], [1, "rgba(110,86,68,0)"]]);
  g.fillRect(0, 0, W, H);
  painted(g, Array.from({ length: 24 }, (_, i) => [cx + Math.cos((i / 24) * 2 * PI) * 170, cy + Math.sin((i / 24) * 2 * PI) * 170] as Pt), "#E9F1F6", { line: "#5B4636", lw: 8, seed: 31, round: 1, grad: 0.2 });
  texturize(g, 0, 0, W, H, 0.5);
});
const s02 = sc("S02", (c) => {
  const g = c.g, t = c.lt;
  light(0.0, -1);
  c.cam = { x: 0, y: 0, z: kn([[0, 1.06], [2.3, 1.0, E.out]], c.t), r: 0 };
  c.layer(0.6, () => g.drawImage(CEIL(), 0, 0, W, H));
  c.layer(0.75, () => {
    lantern(g, 170, 520, 46, c.t, 4);
    lantern(g, 930, 600, 40, c.t, 5);
    bunting(g, [-60, 820], [1140, 760], 150, c.t, 21, 12, 60);
  });
  const hey = c.cue("hey");
  const lean = kn([[0, 0], [0.9, 1, E.out]], c.lta);
  // three faces over the lens, looking down at him
  c.layer(1, () => {
    const k = 15.5;
    bust(c, OMA, [250 + 60 * (1 - lean), 800 + 200 * (1 - lean)], k * 0.95, -28, kp([[0, { view: -0.35, pitch: -0.4 }], [hey - 0.3, { view: -0.35, pitch: -0.4 }], [hey, { view: -0.3, pitch: -0.45, armR: [8, 80, 0], abR: 110, twR: -90, handR: "wave" }, E.back], [hey + 0.6, { view: -0.3, pitch: -0.45, armR: [8, 60, 0], abR: 128, twR: -90, handR: "wave" }], [hey + 1.2, { view: -0.32, pitch: -0.42, armR: [8, 80, 0], abR: 112, twR: -90, handR: "wave" }]], c.lta),
      kf([[0, "warm"], [hey - 0.1, "beam"]], c.lta), { dir: 1, rim: "#FFE9C0" });
    bust(c, SELA, [850 - 60 * (1 - lean), 860 + 200 * (1 - lean)], k * 0.92, 26, kp([[0, { view: 0.35, pitch: -0.35 }], [2.0, { view: 0.3, pitch: -0.45, head: -6 }]], c.lta),
      kf([[0, "curiosity"], [1.2, "closedSmile"]], c.lta), { dir: -1, rim: "#FFE9C0" });
    bust(c, NOOR, [540, 1240 + 260 * (1 - lean)], k * 1.05, 0, kp([[0, { view: 0.08, pitch: -0.5 }], [1.6, { view: 0.05, pitch: -0.55, head: 4 }]], c.lta),
      kf([[0, "warm"], [1.0, ["warm", { browL: 0.3, browR: 0.3 }]]], c.lta), { rim: "#FFE9C0" });
  });
  c.grade = { ...WARM, blur: kn([[0, 16], [0.5, 10], [0.9, 12], [1.6, 2, E.out], [2.1, 0]], c.lta), fade: kn([[0, 0.25], [0.8, 0]], c.lta), fadeCol: [255, 246, 224] };
});

// ---------------------------------------------------------------- S03: blink, then the banner and the hall
const s03 = sc("S03", (c) => {
  const g = c.g;
  const sh = shot(c.lt, [0.45]);
  if (sh.i === 0) {
    // POV continues; a blink washes the haze away
    light(0.0, -1);
    c.cam = { x: 0, y: 0, z: 1.0, r: 0 };
    c.layer(0.6, () => g.drawImage(CEIL(), 0, 0, W, H));
    c.layer(0.75, () => { lantern(g, 170, 520, 46, c.t, 4); lantern(g, 930, 600, 40, c.t, 5); bunting(g, [-60, 820], [1140, 760], 150, c.t, 21, 12, 60); });
    c.layer(1, () => {
      bust(c, OMA, [250, 800], 14.7, -28, kp([[0, { view: -0.3, pitch: -0.45, armR: [8, 80, 0], abR: 112, twR: -90, handR: "wave" }], [0.4, { view: -0.3, pitch: -0.45, armR: [10, 40, 0], abR: 30, twR: -40 }]], c.lta), "beam", { rim: "#FFE9C0" });
      bust(c, SELA, [850, 860], 14.3, 26, kp([[0, { view: 0.3, pitch: -0.45, head: -6 }]], c.lta), "closedSmile", { dir: -1, rim: "#FFE9C0" });
      bust(c, NOOR, [540, 1240], 16.3, 0, kp([[0, { view: 0.05, pitch: -0.55, head: 4 }]], c.lta), "warm", { rim: "#FFE9C0" });
    });
    const b = c.cue("blink");
    c.layer(1, () => povLids(g, kn([[b - 0.06, 0], [b + 0.04, 1, E.in], [b + 0.12, 1], [b + 0.24, 0, E.out]], c.lt)));
    c.grade = { ...WARM, blur: kn([[0, 1.5], [0.24, 1.5], [0.4, 0]], c.lt) };
    return;
  }
  // the banner close, pulling back and down to the wide hall
  light(-0.55, -0.8);
  const u = sh.t;
  const z = kn([[0, 2.35], [0.6, 2.2], [2.0, 1.0, E.inOut]], u);
  const cy = kn([[0, -640], [0.6, -610], [2.0, 0, E.inOut]], u);
  c.cam = { x: kn([[0, 0], [2.0, 0]], u), y: cy, z, r: 0 };
  hall(c);
  // the cast in the wide: three beings turned towards him; Ari sitting up on the daybed
  c.layer(1.0, () => {
    actor(c, OMA, { x: 300, y: 1560, k: 2.05 }, kp([[0, ["stand", { view: 0.45 }]], [1.6, ["clasp", { view: 0.45 }]]], c.lta), "beam");
    actor(c, SELA, { x: 640, y: 1530, k: 1.95 }, kp([[0, ["stand", { view: 0.6, bow: 0.1 }]]], c.lta), "closedSmile");
    actor(c, NOOR, { x: 470, y: 1600, k: 2.2 }, kp([[0, ["stand", { view: 0.5 }]], [1.8, ["welcome", { view: 0.45 }]]], c.lta), "warm");
  });
  c.layer(1.08, () => actor(c, ARI, { x: 815, y: 1772, k: 2.3 }, kp([[0, ["sitSide", "hunch", { view: 0.75, pitch: -0.2 }]], [1.2, ["sitSide", "hunch", { view: 0.7, pitch: 0.05, turn: -0.1 }]]], c.lta), "confusion", { dir: -1 }));
  c.grade = { ...WARM };
});

// ---------------------------------------------------------------- S04: "come on child, tell us"
const s04 = sc("S04", (c) => {
  const g = c.g;
  const sh = shot(c.lt, [2.3]);
  light(-0.55, -0.8);
  if (sh.i === 0) {
    // over Ari's shoulder: the three gather in front of him
    c.cam = { x: kn([[0, -70], [2.3, -50]], c.lt), y: kn([[0, 300], [2.3, 290]], c.lt), z: kn([[0, 1.75], [2.3, 1.85]], c.lt), r: 0 };
    hall(c, { bed: false, blurBack: 1 });
    const ch = c.cue("child1");
    c.layer(1.0, () => {
      actor(c, OMA, { x: 330, y: 1585, k: 2.25 }, kp([[0, ["stand", { view: 0.3 }]], [ch - 0.25, ["stand", { view: 0.3, shL: -0.6, shR: -0.6 }]], [ch + 0.1, ["clasp", { view: 0.3, bow: 0.1 }], E.back]], c.lta), kf([[0, "warm"], [ch, "beam"]], c.lta));
      actor(c, SELA, { x: 700, y: 1575, k: 2.2 }, kp([[0, ["stand", { view: 0.4 }]], [0.7, ["stand", { view: 0.45, bow: 0.25, lean: -4, neck: 6 }], E.out]], c.lta), kf([[0, "closedSmile"], [0.8, "curiosity"]], c.lta), { dir: -1 });
      // Noor pulls a stool and sits forward, elbows on knees
      pouf(c, NOOR, { x: 520, y: 1640, k: 2.4 }, kp([[0, ["sitFront", { view: 0.05 }]]], 0));
      actor(c, NOOR, { x: 520, y: 1640, k: 2.4 }, kp([[0, ["stand", { view: 0.1 }]], [0.5, ["stand", { view: 0.1, bow: 0.1 }]], [1.1, ["sitFront", { view: 0.05, bow: 0.1 }], E.inOut], [1.8, ["sitFront", { view: 0.05, bow: 0.15, armL: [30, 95, 0], armR: [30, 95, 0], twL: 62, twR: 62, handL: "open", handR: "open", frontL: 1, frontR: 1 }]]], c.lta), kf([[0, "warm"], [1.2, ["warm", { browL: 0.3, browR: 0.25 }]]], c.lta));
    });
    // Ari's shoulder and the back of his head, large in the foreground
    c.layer(1.25, () => soft(g, 3, () => actor(c, ARI, { x: 640, y: 2010, k: 3.6 }, kp([[0, ["sitSide", "hunch", { view: 1.55, turn: 0.05 }]]], c.lta), "neutral", { dir: -1, dim: 0.25 })));
    c.grade = { ...WARM };
    return;
  }
  // close on Ari: his eyes dart between them
  c.cam = { x: 0, y: 0, z: 1, r: 0 };
  c.layer(0.5, () => g.drawImage(BACK_SOFT(), -560, -540, W * 2.1, H * 2.1));
  const lt = c.lt;
  const dart = k2([[2.3, [0.0, 0.05]], [2.5, [-0.7, 0.05], E.out], [2.75, [-0.7, 0.05]], [2.85, [0.75, 0.05], E.out], [3.05, [0.75, 0.05]], [3.12, [0.0, 0.0], E.out]], lt);
  c.layer(1, () => bust(c, ARI, [540, 840], 24, 0, kp([[2.3, ["hunch", { view: 0.22, pitch: 0.1 }]], [3.16, ["hunch", { view: 0.18, pitch: 0.15, head: 3 }]]], lt),
    ["confusion", { lookX: dart[0], lookY: dart[1], eyeL: 1.05, eyeR: 1.0 }], { dir: -1 }));
  c.grade = { ...WARM };
});

// ---------------------------------------------------------------- S05: "ah, I'm not the one to ask"
const s05 = sc("S05", (c) => {
  const g = c.g;
  light(-0.55, -0.8);
  const ah = c.cue("ah"), sp = c.cue("special");
  c.cam = { x: 250, y: 560, z: kn([[0, 2.55], [3.68, 2.75]], c.lt), r: 0 };
  hall(c, { blurBack: 1 });
  const pose = kp([
    [0, ["sitSide", "hunch", { view: 0.55, pitch: -0.1 }]],
    [ah - 0.15, ["sitSide", "hunch", { view: 0.55, pitch: -0.05, shL: 0.6, shR: 0.6 }]],
    [ah + 0.2, ["sitSide", "hunch", { view: 0.5, head: -6, shL: 1.6, shR: 1.6, armR: [30, 70, 0], handR: "open" }], E.back],
    [ah + 0.9, ["sitSide", "hunch", { view: 0.5, head: -4, armR: [25, 60, 0], handR: "open" }]],
    [ah + 1.4, ["sitSide", "slump", { view: 0.45, pitch: 0.55 }]],
    [sp - 0.25, ["sitSide", "slump", { view: 0.45, pitch: 0.5, armR: [25, 95, 0], handR: "open" }]], // anticipation
    [sp + 0.08, ["sitSide", "slump", { view: 0.45, pitch: 0.35, armR: [62, 10, 0], handR: "open", head: -5 }], E.out], // flick
    [sp + 0.45, ["sitSide", "slump", { view: 0.45, pitch: 0.5, armR: [40, 30, 0], handR: "relax" }], E.back],
    [sp + 0.9, ["sitSlump", { view: 0.45, pitch: 0.65 }]],
  ], c.lta);
  const face = kf([
    [0, "confusion"], [ah - 0.1, ["vulnerability", { tears: 0 }]], [ah + 0.15, "forcedSmile"], [ah + 1.2, ["forcedSmile", { smile: 0.2, lookY: -0.6 }]],
    [ah + 1.5, ["disappointment"]], [sp, ["forcedSmile", { smile: 0.3, lookY: -0.3 }]], [sp + 0.6, "disappointment"],
  ], c.lta);
  c.layer(1.08, () => actor(c, ARI, { x: 815, y: 1772, k: 2.3 }, pose, face, { dir: -1 }));
  // the leaf: falls past him and settles by his feet
  const lt = c.t - (sp - 0.4 + SCN.S05.start);
  if (lt > 0) {
    const d = drift(Math.min(lt, 1.6), 0, 0, { fall: 150, sway: 30, freq: 0.5, seed: 7 });
    const land = clamp((lt - 1.5) / 0.4);
    c.layer(1.08, () => leaf(g, 700 + d.x, lerp(1470 + d.y, 1785, land), 26, lerp(d.rot, 1.45, land), lerp(d.turn, 0.35, land), { seed: 9 }));
  }
  c.grade = { ...WARM };
});

// ---------------------------------------------------------------- S06: the gasp, the music stops, the colour drains
const s06 = sc("S06", (c) => {
  const g = c.g;
  light(-0.55, -0.8);
  const gasp = c.cue("gasp"), ms = c.cue("music_stops"), pale = c.cue("pale");
  const sh = shot(c.lt, [1.25, 2.15]);
  const cold = coldAt(c.t);
  const arm = kn([[ms - 0.12, 0], [ms + 0.25, 1, E.back]], c.lt);
  const spin = 3.5 * (SCN.S06.start + Math.min(c.lt, ms)) + Math.max(0, Math.min(c.lt - ms, 1.2)) * 1.2;
  if (sh.i === 0) {
    c.cam = { x: -60, y: 260, z: 1.9, r: 0 };
    hall(c, { bed: false, blurBack: 1, spin });
    c.layer(1.0, () => {
      actor(c, OMA, { x: 330, y: 1585, k: 2.25 }, kp([[0, ["clasp", { view: 0.3 }]], [gasp - 0.12, ["clasp", { view: 0.3, lean: 3 }]], [gasp + 0.06, ["stand", { view: 0.3, lean: -4, armR: [30, 85, 0], abR: 62, twR: -70, handR: "open", armL: [20, 40, 0], shL: 1.4, shR: 1.4 }], E.out]], c.lta), kf([[0, "beam"], [gasp, "shock"]], c.lta));
      actor(c, SELA, { x: 700, y: 1575, k: 2.2 }, kp([[0, ["stand", { view: 0.45, bow: 0.2 }]], [gasp - 0.12, ["stand", { view: 0.45, bow: 0.25 }]], [gasp + 0.08, ["handMouth", { view: 0.35, bow: 0, lean: -5, shL: 1.2, shR: 1.2 }], E.out]], c.lta), kf([[0, "curiosity"], [gasp, "shock"]], c.lta), { dir: -1 });
      pouf(c, NOOR, { x: 520, y: 1640, k: 2.4 }, kp([[0, ["sitFront", { view: 0.05 }]]], 0));
      actor(c, NOOR, { x: 520, y: 1640, k: 2.4 }, kp([[0, ["sitFront", { view: 0.05, bow: 0.15 }]], [gasp + 0.06, ["sitFront", "handHeart", { view: 0.05, bow: -0.05, lean: -3 }], E.out]], c.lta), kf([[0, "warm"], [gasp, ["shock", { mOpen: 0.4 }]]], c.lta));
    });
    c.grade = { ...WARM };
    return;
  }
  if (sh.i === 1) {
    // insert: the record player; the arm lifts and the record slows
    c.cam = { x: -365, y: 330, z: 5.2, r: 0 };
    hall(c, { bed: false, arm, spin });
    c.grade = { ...WARM };
    return;
  }
  // wide: the colour drains out of the room, the banner stops moving
  c.cam = { x: 0, y: kn([[2.15, 120], [3.1, 90]], c.lt), z: kn([[2.15, 1.28], [3.1, 1.22]], c.lt), r: 0 };
  hall(c, { arm: 1, spin, swing: 1 - cold, lit: 1 - 0.7 * cold });
  c.layer(1.0, () => {
    actor(c, OMA, { x: 300, y: 1560, k: 2.05 }, kp([[0, ["stand", { view: 0.45, lean: -4, armR: [30, 85, 0], abR: 62, twR: -70, handR: "open", armL: [20, 40, 0], shL: 1.4, shR: 1.4 }]]], c.lta), "shock");
    actor(c, SELA, { x: 640, y: 1530, k: 1.95 }, kp([[0, ["handMouth", { view: 0.5, lean: -5 }]]], c.lta), "shock", { dir: -1 });
    actor(c, NOOR, { x: 470, y: 1600, k: 2.2 }, kp([[0, ["stand", "handHeart", { view: 0.45 }]]], c.lta), ["shock", { mOpen: 0.3 }]);
  });
  c.layer(1.08, () => actor(c, ARI, { x: 815, y: 1772, k: 2.3 }, kp([[0, ["sitSlump", { view: 0.5, pitch: 0.6 }]]], c.lta), "disappointment", { dir: -1 }));
  c.grade = mixG(WARM, COLD, cold);
}, { dissolveIn: 0 });

// ---------------------------------------------------------------- S07: "you're just overwhelmed"
const s07 = sc("S07", (c) => {
  const g = c.g;
  light(-0.55, -0.8);
  const sh = shot(c.lt, [2.1]);
  const ov = c.cue("overwhelmed"), mo = c.cue("moment");
  if (sh.i === 0) {
    // two-shot: Noor and Oma exchange a look, then back to him
    c.cam = { x: -95, y: 230, z: 2.2, r: 0 };
    hall(c, { bed: false, blurBack: 1, arm: 1, spin: 0, swing: 0, lit: 0.3 });
    c.layer(1.0, () => {
      actor(c, OMA, { x: 345, y: 1560, k: 2.3 }, kp([[0, ["stand", { view: 0.35, armR: [40, 70, 0] }]], [0.3, ["stand", { view: 0.45, turn: 0.45, armR: [20, 50, 0] }], E.inOut], [1.3, ["stand", { view: 0.45, turn: 0.45 }]], [1.7, ["clasp", { view: 0.35, turn: 0 }]]], c.lta), kf([[0, "shock"], [0.4, "concern"], [1.5, ["concern", { lookX: 0.4 }]]], c.lta));
      pouf(c, NOOR, { x: 545, y: 1600, k: 2.45 }, kp([[0, ["sitFront", { view: 0.05 }]]], 0));
      actor(c, NOOR, { x: 545, y: 1600, k: 2.45 }, kp([[0, ["sitFront", "handHeart", { view: 0.05 }]], [0.35, ["sitFront", { view: -0.3, turn: -0.35 }], E.inOut], [1.3, ["sitFront", { view: -0.3, turn: -0.35 }]], [1.8, ["sitFront", { view: 0.1, turn: 0, bow: 0.1 }]]], c.lta), kf([[0, "shock"], [0.4, ["concern", { lookX: -0.5 }]], [1.6, "concern"]], c.lta));
    });
    c.grade = mixG(WARM, COLD, coldAt(c.t));
    return;
  }
  // Sela leans in from the left, soft in the foreground; slow push on Ari
  const u = sh.t;
  c.cam = { x: 230, y: 520, z: kn([[0, 2.2], [2.2, 2.75, E.inOut]], u), r: 0 };
  hall(c, { blurBack: 1, arm: 1, spin: 0, swing: 0, lit: 0.3, table: false });
  c.layer(1.08, () => actor(c, ARI, { x: 815, y: 1772, k: 2.3 }, kp([[0, ["sitSlump", { view: 0.5, pitch: 0.6 }]], [mo - 2.1 + 0.2, ["sitSlump", { view: 0.45, pitch: 0.45, turn: -0.1 }]]], c.lta), kf([[0, "disappointment"], [mo - 2.1, ["regret", { lookX: -0.3 }]]], c.lta), { dir: -1 }));
  c.layer(1.3, () => soft(g, 4, () => actor(c, SELA, { x: lerp(540, 600, E.out(clamp(u / 0.8))), y: 2040, k: 3.4 }, kp([[0, ["stand", { view: 0.8, bow: 0.2 }]], [0.8, ["stand", { view: 0.85, bow: 0.42, neck: 10, lean: 6, armR: [60, 40, 0], handR: "open", frontR: 1 }], E.out]], u), kf([[0, "concern"], [1, ["concern", { browIn: 0.7 }]]], u), { dim: 0.15 })));
  c.grade = mixG(WARM, COLD, coldAt(c.t));
  void ov;
});

// ---------------------------------------------------------------- S08: "nah, I mean it was kind of shit" -> into the pupil
const s08 = sc("S08", (c) => {
  const g = c.g;
  light(-0.55, -0.8);
  const nah = c.cue("nah"), sh_ = c.cue("shit");
  const head: Pt = [540, 900];
  const z = kn([[0, 1], [sh_ - 0.05, 1.08], [c.dur, 7.5, E.in]], c.lt);
  // zoom towards his (screen-left) eye
  const eye: Pt = [470, 880];
  c.cam = { x: (eye[0] - W / 2) * (1 - 1 / z) * 1.0, y: (eye[1] - H / 2) * (1 - 1 / z), z, r: 0 };
  c.layer(0.4, () => g.drawImage(BACK_SOFT(), -700, -300, W * 2.3, H * 2.3));
  c.layer(1, () => bust(c, ARI, head, 14, 0, kp([[0, ["slump", { view: 0.06, pitch: 0.55 }]], [nah - 0.1, ["slump", { view: 0.04, pitch: 0.5 }]], [nah + 0.25, ["hunch", { view: 0.0, pitch: 0.0, head: 2 }], E.out], [sh_ - 0.2, ["hunch", { view: 0.0, pitch: 0.0, head: -2 }]], [sh_, ["hunch", { view: 0.02, pitch: 0.05, head: 1 }]]], c.lta),
    kf([[0, ["regret", { lookY: -0.6 }]], [nah + 0.1, ["exhaustion", { lookY: 0, eyeL: 0.62, eyeR: 0.62 }]], [sh_ - 0.3, ["frustration", { browAng: 0.2, smile: -0.2, lookY: 0 }]], [sh_ + 0.1, ["exhaustion", { lookY: 0, eyeL: 0.55, eyeR: 0.55, mOpen: 0.05 }]]], c.lta), { dir: -1 }));
  c.grade = { ...mixG(WARM, COLD, coldAt(c.t)), fade: kn([[c.dur - 0.12, 0], [c.dur, 1, E.in]], c.lt), fadeCol: [6, 5, 4] };
});

export const ACT1: Scene[] = [s01, s02, s03, s04, s05, s06, s07, s08];
export { grad, poly, rgba, hash, noise1, radial };
