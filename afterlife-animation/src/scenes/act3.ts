/** Act 3 (S18-S25): the trees, blue, wealth, the sunset, the people who loved you, objects and anger, heart and soul, "then tell me who". */
import type { Scene, Ctx } from "./base";
import { cached } from "./base";
import { kn, kp, kf, ease as E } from "../animation/tracks";
import { walk, run } from "../animation/poses";
import { actor, shot, soft, light, probe } from "./kit";
import { ARI, ARI_SHIRT, ARI_CHILD, ARI_TEEN, SAM, SAM_CHILD, MUM, MAYA, NOOR, OMA, SELA, extra } from "../characters/cast";
import { hall, bust, coldAt, WARM, COLD, mixG, sc, BACK_SOFT, pouf } from "./act1";
import { park, bigTree, rooftop, stage, sofa, phoneProp, sky, room, mullions } from "../sets/places";
import { painted, poly, grad, glow, shaft, texturize, filt, leaf, drift, radial, PI, LEAF } from "../draw/paint";
import { W, H, rgba, stroke, mixCol, shadeCol, type Pt } from "../draw/brush";
import { clamp, lerp, hash, tw } from "../utilities/math";
import type { Spec } from "../characters/char2d";

const PARK = () => cached("park", W, H, 1.0, (g) => park(g, 1));
/** Dappled light through leaves, drifting (screen-blended spots). */
function dapple(c: Ctx, region: [number, number, number, number], n: number, a: number, seed = 1) {
  const g = c.g;
  const [x0, y0, w, h] = region;
  g.save();
  g.globalCompositeOperation = "screen";
  for (let i = 0; i < n; i++) {
    const x = x0 + ((hash(seed + i) * w + Math.sin(c.t * 0.7 + i) * 26) % w);
    const y = y0 + hash(seed + i * 3.7) * h + Math.cos(c.t * 0.5 + i * 2) * 14;
    const r = 18 + 30 * hash(seed + i * 5.3);
    const gr = g.createRadialGradient(x, y, 0, x, y, r);
    gr.addColorStop(0, rgba("#FFF2C8", a)); gr.addColorStop(1, rgba("#FFF2C8", 0));
    g.fillStyle = gr; g.beginPath(); g.ellipse(x, y, r, r * 0.7, 0, 0, 2 * PI); g.fill();
  }
  g.restore();
}

// ---------------------------------------------------------------- S18: "what about the trees? the trees we painted just for you"
const s18 = sc("S18", (c) => {
  const g = c.g;
  light(-0.6, -0.75);
  const lv = c.cue("love_trees");
  const sh = shot(c.lt, [lv - 0.55]);
  if (sh.i === 0) {
    c.cam = { x: 0, y: kn([[0, 60], [sh.t1, 30]], c.lt), z: kn([[0, 1.08], [sh.t1, 1.16]], c.lt), r: 0 };
    c.layer(0.6, () => g.drawImage(PARK(), 0, 0, W, H));
    c.layer(0.8, () => {
      bigTree(g, 540, 1300, 450, c.t, 0, { breeze: 1 });
      shaft(g, [[380, 500], [520, 480], [760, 1500], [420, 1520]], "#FFF2C8", 0.22, 24);
    });
    // the two children run under the tree, Sam chasing
    const run_ = (sp: Spec, x0: number, lag: number, seed: number) => {
      const u = clamp((c.lt - lag) / 2.6);
      const x = lerp(x0, x0 + 820, u);
      actor(c, sp, { x, y: 1500, k: 2.6 }, kp([[0, [run(c.lta * 1.9 + seed), { view: 1 }]]], c.lta), ["laugh", { eyeL: 0.6, eyeR: 0.6 }]);
    };
    c.layer(0.9, () => { run_(ARI_CHILD, -120, 0, 0); run_(SAM_CHILD, -320, 0.25, 0.4); });
    c.layer(0.9, () => dapple(c, [200, 1300, 700, 260], 14, 0.25, 4));
    // adult Ari in the foreground watching his own childhood
    c.layer(1.2, () => soft(g, 2, () => actor(c, ARI, { x: 860, y: 2160, k: 4.2 }, kp([[0, ["hunch", { view: 1.55, pitch: -0.2, turn: 0.2 }]], [1.6, ["hunch", { view: 1.5, pitch: -0.35, turn: 0.35 }]]], c.lta), "curiosity", { rim: "#FFE9B0", dim: 0.15 })));
    // the leaves are painted in, a dab at a time
    const painted_ = c.cue("painted");
    c.layer(0.8, () => {
      for (let i = 0; i < 18; i++) {
        const tt = c.lt - painted_ - i * 0.05;
        if (tt < 0 || tt > 1.2) continue;
        const a = clamp(1 - tt / 1.2) * clamp(tt / 0.1);
        const x = 540 + (hash(i * 4.1) - 0.5) * 820, y = 600 + hash(i * 2.3) * 420;
        stroke(g, [[x - 20, y + 6], [x, y - 6], [x + 24, y + 2]], { w: 22, col: rgba("#8DBA5E", 0.7 * a), seed: 500 + i, taper: [0.3, 0.6] });
      }
    });
    c.grade = { sat: 1.05, tint: [1.04, 1.0, 0.94], vignette: 0.28, fade: kn([[0, 0.5], [0.4, 0]], c.lt), fadeCol: [255, 245, 225] };
    return;
  }
  // close on adult Ari looking up into the tree, leaf-light sliding over his face
  c.layer(0.5, () => soft(g, 8, () => { g.drawImage(PARK(), -540, -900, W * 2, H * 2); bigTree(g, 540, 1900, 1400, c.t, 0); }));
  c.layer(1, () => bust(c, ARI, [520, 980], 20, 0, kp([[lv - 0.55, { view: 0.3, pitch: -0.45 }], [c.dur, { view: 0.25, pitch: -0.55, head: -3 }]], c.lta), kf([[lv - 0.55, "curiosity"], [lv + 0.2, ["vulnerability", { lookY: 0.6, smile: 0.1 }]]], c.lta), { rim: "#FFE9B0" }));
  c.layer(1, () => dapple(c, [250, 600, 600, 900], 10, 0.3, 9));
  c.grade = { sat: 1.05, tint: [1.04, 1.0, 0.94], vignette: 0.3 };
}, { dissolveIn: 0.6 });

// ---------------------------------------------------------------- S19: "should we have made them blue?"
const s19 = sc("S19", (c) => {
  const g = c.g;
  light(-0.6, -0.75);
  const blue = tw(c.lt, c.cue("blue1") - 0.35, c.cue("blue1") + 0.6);
  c.cam = { x: 0, y: kn([[0, -80], [c.dur, -160]], c.lt), z: kn([[0, 1.05], [c.dur, 1.15]], c.lt), r: 0 };
  c.layer(0.5, () => {
    grad(g, 0, 0, 0, H, [[0, mixCol("#9FC3E0", "#7FA6D8", blue)], [1, "#F6E7C4"]], [0, 0, W, H]);
    painted(g, [[-60, 1560], [1140, 1520], [1140, 1990], [-60, 1990]], "#7FA35E", { line: null, seed: 3, mottle: 0.8 });
  });
  c.layer(0.85, () => {
    bigTree(g, 540, 1660, 600, c.t, blue, { breeze: 1.2 });
    if (blue > 0) glow(g, 540, 700, 700, "#7FA8F0", 0.25 * blue);
  });
  // adult Ari small at the foot of the tree, looking up
  c.layer(0.9, () => actor(c, ARI, { x: 700, y: 1700, k: 1.7 }, kp([[0, ["hunch", "lookUp", { view: 0.7 }]]], c.lta), "curiosity", { dir: -1 }));
  // the leaf breaks free and comes towards us
  const lt0 = 1.35;
  if (c.lt > lt0) {
    const u = clamp((c.lt - lt0) / (c.dur - lt0 + 0.3));
    const x = lerp(600, 420, u) + Math.sin(u * 7) * 60, y = lerp(700, 1150, E.inOut(u));
    c.layer(1, () => leaf(g, x, y, lerp(26, 120, u * u), Math.sin(u * 5) * 0.9, Math.cos(u * 6), { seed: 7, glow: 0.4 }));
  }
  c.grade = { sat: 1.05, tint: [1.0, 1.0, 1.02], vignette: 0.26 };
});

// ---------------------------------------------------------------- S20: "rich and worshipped? then what would you do?"
const ARI_RICH: Spec = { ...ARI, id: "ari_rich", outfit: "suit", top: "#1E1E26", inner: "#E5E2DA", bottom: "#1E1E26", tie: "#B08A2E", shoes: "#141414" };
const STAGE = () => cached("stage", W, H, 1.0, (g) => stage(g));
function crowd(c: Ctx, n: number, y0: number, clap: number, seed: number, scale = 1) {
  const g = c.g;
  for (let i = 0; i < n; i++) {
    const x = (i + 0.5) * (W / n) + (hash(seed + i) - 0.5) * 50;
    const y = y0 + (hash(seed + i * 3) - 0.5) * 40;
    const s = (70 + 20 * hash(seed + i * 7)) * scale;
    const col = "#120C0A";
    painted(g, [[x - s * 1.1, y + s * 3], [x - s * 1.0, y + s * 1.2], [x - s * 0.5, y + s * 0.9], [x + s * 0.5, y + s * 0.9], [x + s * 1.0, y + s * 1.2], [x + s * 1.1, y + s * 3]], col, { line: null, seed: seed + i, round: 0.6 });
    g.fillStyle = col; g.beginPath(); g.ellipse(x, y + s * 0.35, s * 0.5, s * 0.6, 0, 0, 2 * PI); g.fill();
    // clapping hands raised, on twos
    const ph = Math.floor((c.t + hash(seed + i * 11)) * 6) % 2;
    const gap = clap * (ph ? s * 0.18 : s * 0.02);
    for (const sx of [-1, 1]) {
      const hx = x + (hash(i) - 0.5) * s * 0.6 + sx * gap, hy = y - s * 0.4 * clap + s * 0.4;
      stroke(g, [[x + sx * s * 0.6, y + s * 1.2], [hx + sx * s * 0.1, hy + s * 0.4], [hx, hy]], { w: s * 0.22, col, seed: seed + i * 2 + sx, boil: 0.3 });
    }
  }
}
const s20 = sc("S20", (c) => {
  const g = c.g;
  light(0, -1);
  const rich = c.cue("rich"), wor = c.cue("worshipped");
  const sh = shot(c.lt, [2.75]);
  if (sh.i === 0) {
    c.cam = { x: 0, y: 260, z: kn([[0, 1.45], [2.75, 1.62]], c.lt), r: 0 };
    c.layer(0.7, () => {
      g.drawImage(STAGE(), 0, 0, W, H);
      shaft(g, [[480, -40], [600, -40], [820, 1520], [260, 1520]], "#FFF0C8", 0.35, 30);
      glow(g, 540, 1480, 380, "#FFE2A0", 0.4);
    });
    // a red carpet up to him, a chandelier blazing above
    c.layer(0.85, () => {
      painted(g, [[470, 1480], [610, 1480], [760, 1990], [320, 1990]], "#8A1E22", { line: "#2A0A0A", lw: 3, seed: 210, grad: 0.3, mottle: 0.3 });
      glow(g, 540, 140, 260, "#FFE9B0", 0.7);
      for (let i = 0; i < 9; i++) { const a = (i / 9) * PI; stroke(g, [[540, 60], [540 + Math.cos(a) * 160, 160 + Math.sin(a) * 40]], { w: 3, col: "#C9A45C", seed: 220 + i, boil: 0 }); glow(g, 540 + Math.cos(a) * 160, 170 + Math.sin(a) * 40, 30, "#FFF0C8", 0.9); }
    });
    c.layer(1, () => actor(c, ARI_RICH, { x: 540, y: 1500, k: 3.3 }, kp([[0, ["upright", { view: 0.05 }]], [wor + 0.1, ["upright", { view: 0.05, armL: [10, 40, 0], abL: 25, armR: [10, 40, 0], abR: 25, twL: -40, twR: -40 }]]], c.lta),
      kf([[0, "forcedSmile"], [wor + 0.4, ["exhaustion", { smile: 0.1 }]]], c.lta), { rim: "#FFE2A0" }));
    // money rains on "rich"
    if (c.lt > rich - 0.1) c.layer(1.1, () => {
      for (let i = 0; i < 26; i++) {
        const tt = c.lt - rich + 0.1 - hash(i) * 0.6;
        if (tt < 0) continue;
        const x = hash(i * 3.1) * W + Math.sin(tt * 3 + i) * 40, y = -80 + tt * (500 + 300 * hash(i * 5));
        g.save(); g.translate(x, y); g.rotate(tt * (1 + hash(i)) * 2); g.scale(1, Math.cos(tt * 4 + i));
        painted(g, [[-34, -16], [34, -16], [34, 16], [-34, 16]], i % 3 ? "#9DB58A" : "#C9A45C", { line: "#2A3A20", lw: 2, seed: 230 + i });
        g.restore();
      }
    });
    // the crowd, worshipping
    const clap = tw(c.lt, wor - 0.2, wor + 0.2);
    if (clap > 0) c.layer(1.3, () => crowd(c, 7, 1660 + 120 * (1 - clap), clap, 41));
    c.grade = { sat: 1.0, tint: [1.06, 1.0, 0.9], vignette: 0.5 };
    return;
  }
  // "then what would you do?" - the noise stops; one coin, held up; it becomes the sun
  const u = sh.t;
  // the camera lands the coin exactly where the next shot's sun sits (a match dissolve)
  const zk = E.inOut(clamp(u / (c.dur - 2.75)));
  c.cam = { x: 12.5 * zk, y: 92.5 * zk, z: lerp(1, 2.8, zk), r: 0 };
  c.layer(0.6, () => { g.drawImage(STAGE(), 0, 0, W, H); poly(g, [[0, 0], [W, 0], [W, H], [0, H]], rgba("#000000", 0.45)); });
  c.layer(1, () => {
    const out = bust(c, ARI_RICH, [540, 1230], 9, 0, kp([[0, { view: 0.05, pitch: 0.1, armR: [26, 128, 0], abR: 12, twR: 55, frontR: 1, handR: "hold" }]], c.lta), ["exhaustion", { lookY: 0.4, lookX: 0.1 }], { rim: "#FFE2A0" });
    void out;
    g.save(); g.translate(560, 1060); g.scale(Math.abs(Math.cos(u * 2)) * 0.3 + 0.7, 1);
    glow(g, 0, 0, 140, "#FFE2A0", 0.5 + 0.4 * zk);
    painted(g, Array.from({ length: 18 }, (_, i) => [Math.cos((i / 18) * 2 * PI) * 46, Math.sin((i / 18) * 2 * PI) * 46] as Pt), mixCol("#E0B860", "#FFF0C8", zk * zk), { line: zk > 0.85 ? null : "#5B4020", lw: 3, seed: 25, round: 1, grad: 0.4 * (1 - zk) });
    g.restore();
  });
  c.grade = { sat: 0.9, tint: [1.06, 1.0, 0.9], vignette: 0.55 };
});

// ---------------------------------------------------------------- S21: "would it have made the sun set softer? would you be soothed?"
const ROOF = () => cached("rooftop", W, H, 1.0, (g) => rooftop(g));
const s21 = sc("S21", (c) => {
  const g = c.g;
  light(0.1, -0.6);
  const soft_ = tw(c.t, 60.5, 61.6);
  const sh = shot(c.lt, [1.75]);
  const breeze = Math.sin(c.t * 1.7) * 4 + 3;
  if (sh.i === 0) {
    c.cam = { x: 0, y: 160, z: kn([[0, 1.15], [1.75, 1.22]], c.lt), r: 0 };
    c.layer(0.5, () => { g.drawImage(ROOF(), 0, 0, W, H); glow(g, 560, 1060, 300 + 300 * soft_, "#FFD9A0", 0.35 + 0.35 * soft_); });
    // past Ari at the ledge, head down in the phone, back to the sunset
    c.layer(0.9, () => {
      actor(c, ARI_SHIRT, { x: 340, y: 1560, k: 2.6 }, kp([[0, ["phone", { view: 0.25 }]]], c.lta), ["exhaustion", { lookY: -0.7 }], { rim: "#FFC890", sway: breeze * 0.5 });
      // the phone's cold light on his face
      glow(g, 370, 1155, 70, "#BFD8EC", 0.45);
    });
    // present Ari, nearer, turning from the sun to him
    c.layer(1.05, () => actor(c, ARI, { x: 780, y: 1760, k: 3.2 }, kp([[0, ["hunch", { view: 1.3, turn: 0.4 }]], [0.9, ["hunch", { view: 0.6, turn: -0.3 }], E.inOut]], c.lta), kf([[0, "curiosity"], [1.0, ["concern", { lookX: -0.7 }]]], c.lta), { dir: -1, rim: "#FFC890", sway: breeze }));
    c.grade = { sat: 1.05 + 0.1 * soft_, tint: [1.06, 1.0, 0.92], vignette: 0.32 };
    return;
  }
  c.layer(0.5, () => soft(g, 6, () => g.drawImage(ROOF(), -400, -700, W * 1.8, H * 1.8)));
  c.layer(0.5, () => glow(g, 300, 900, 600, "#FFD9A0", 0.3 + 0.3 * soft_));
  c.layer(1, () => bust(c, ARI, [580, 900], 19, 0, kp([[1.75, { view: -0.35, pitch: 0.1 }], [2.4, { view: -0.25, pitch: 0.0 }]], c.lta), kf([[1.75, ["concern", { lookX: -0.6, lookY: -0.3 }]], [2.3, ["regret", { lookX: -0.3, tears: 0.15 }]]], c.lta), { dir: -1, rim: "#FFC890", sway: breeze }));
  c.grade = { sat: 1.1, tint: [1.08, 1.0, 0.9], vignette: 0.3 };
}, { dissolveIn: 0.35 });

// ---------------------------------------------------------------- S22: friends to love, and love to lie with you
const KITCHEN = () => cached("kitchen", W, H, 0.8, (g) => room(g, { wall: "#D8C49A", floor: "#8A6E50", ceil: "#E6D6B2", vp: [540, 900], back: [100, 300, 980, 1250], windows: [[640, 460, 900, 860]], seed: 121, floorLines: "boards" }));
const LIVING = () => cached("living", W, H, 0.8, (g) => room(g, { wall: "#C9A88A", floor: "#6E5440", ceil: "#D8BC9C", vp: [540, 900], back: [100, 300, 980, 1250], seed: 131, floorLines: "boards", skirting: "#8A6A50" }));
const s22 = sc("S22", (c) => {
  const g = c.g;
  light(-0.5, -0.8);
  const sh = shot(c.lt, [0.9, 1.55, 2.2]);
  const lt = c.lta;
  if (sh.i === 0) {
    // friends laughing round a café table
    c.cam = { x: 0, y: 420, z: kn([[0, 1.55], [0.9, 1.62]], c.lt), r: 0 };
    c.layer(0.6, () => { grad(g, 0, 0, 0, H, [[0, "#E8C48A"], [1, "#B0804E"]], [0, 0, W, H]); glow(g, 540, 600, 600, "#FFE9B0", 0.5); for (let i = 0; i < 5; i++) glow(g, 120 + i * 210, 300, 40, "#FFE2A0", 0.8); texturize(g, 0, 0, W, H, 0.5); });
    c.layer(1, () => {
      actor(c, SAM, { x: 260, y: 1800, k: 4.1 }, kp([[0, ["sitSide", { view: 0.5, bow: 0.05 }]], [0.3, ["sitSide", { view: 0.5, bow: 0.25, lean: 6 }]]], lt), "laugh");
      actor(c, extra(7, { outfit: "jumper", top: "#7A8C5A" }), { x: 820, y: 1800, k: 4.1 }, kp([[0, ["sitSide", { view: 0.5, lean: -6 }]], [0.4, ["sitSide", { view: 0.5, lean: -10, pitch: -0.3 }]]], lt), "laugh", { dir: -1 });
      actor(c, ARI, { x: 540, y: 1900, k: 4.6 }, kp([[0, ["sitFront", { view: 0.05 }]], [0.35, ["sitFront", { view: 0.08, bow: 0.2, pitch: 0.2 }]]], lt), kf([[0, "warm"], [0.3, "laugh"]], lt));
      painted(g, [[40, 1560], [1040, 1560], [1060, 1600], [20, 1600]], "#7A4E30", { line: "#2A1A10", lw: 3, seed: 141, grad: 0.3 });
      painted(g, [[60, 1600], [1020, 1600], [1020, 1760], [60, 1760]], "#5E3A22", { line: "#2A1A10", lw: 3, seed: 142, grad: 0.4, mottle: 0.3 });
      for (const [cx, col] of [[300, "#E8E2D6"], [560, "#D8C49A"], [800, "#E8E2D6"]] as [number, string][]) { painted(g, [[cx - 40, 1500], [cx + 40, 1500], [cx + 34, 1560], [cx - 34, 1560]], col, { line: "#4A4036", lw: 2.4, seed: cx, grad: 0.3 }); stroke(g, [[cx + 40, 1515], [cx + 58, 1530], [cx + 38, 1545]], { w: 5, col: col, seed: cx + 1, boil: 0 }); }
    });
    c.grade = { sat: 1.05, tint: [1.06, 1.0, 0.92], vignette: 0.3 };
    return;
  }
  if (sh.i === 1) {
    // a seat saved: Sam pats the bench beside him as Ari arrives
    c.cam = { x: -40, y: 380, z: 1.6, r: 0 };
    c.layer(0.6, () => { grad(g, 0, 0, 0, H, [[0, "#9FC3E0"], [1, "#F6E7C4"]], [0, 0, W, H]); painted(g, [[-40, 1300], [1120, 1300], [1120, 1990], [-40, 1990]], "#B8A888", { line: null, seed: 150, mottle: 0.6 }); texturize(g, 0, 0, W, H, 0.4); });
    c.layer(1, () => {
      painted(g, [[120, 1540], [960, 1540], [960, 1580], [120, 1580]], "#8A6A44", { line: "#2A1A10", lw: 3, seed: 151, grad: 0.3 });
      for (const lx of [160, 900]) painted(g, [[lx, 1580], [lx + 26, 1580], [lx + 26, 1700], [lx, 1700]], "#5A4028", { line: "#2A1A10", lw: 2.4, seed: 152 + lx, grad: 0.3 });
      actor(c, SAM, { x: 330, y: 1760, k: 3.4 }, kp([[0, ["sitFront", { view: 0.2, armL: [40, 30, 0], abL: 40, handL: "flat" }]], [0.25, ["sitFront", { view: 0.25, armL: [30, 40, 0], abL: 46, handL: "flat" }]]], lt), ["warm", { lookX: 0.8 }]);
      actor(c, ARI, { x: lerp(980, 700, E.out(clamp(sh.t / 0.6))), y: 1700, k: 3.4 }, kp([[0, [walk(sh.t * 1.4, 0.6), { view: 0.8 }]]], lt), ["closedSmile", { lookX: -0.6 }], { dir: -1 });
    });
    c.grade = { sat: 1.0, tint: [1.03, 1.0, 0.96], vignette: 0.3 };
    return;
  }
  if (sh.i === 2) {
    // Mum puts a plate in front of him
    c.cam = { x: 40, y: 360, z: 1.5, r: 0 };
    c.layer(0.6, () => { sky(g, [640, 460, 900, 860], 0.75, false); g.drawImage(KITCHEN(), 0, 0, W, H); mullions(g, [640, 460, 900, 860], "#8A6E50"); });
    c.layer(1, () => {
      const put = E.out(clamp(sh.t / 0.45));
      actor(c, ARI_TEEN, { x: 380, y: 1760, k: 4.4 }, kp([[0, ["sitFront", { view: 0.3, bow: 0.1, pitch: 0.3 }]]], lt), ["vulnerability", { lookY: -0.4, lookX: 0.3, smile: 0.2 }]);
      actor(c, MUM, { x: 720, y: 1800, k: 3.9 }, kp([[0, ["stand", { view: 0.5, bow: 0.3, armL: [lerp(62, 40, put), 22, -10], armR: [lerp(58, 36, put), 26, -10], frontL: 1, frontR: 1, handL: "palm", handR: "palm" }]]], lt), ["warm", { lookX: -0.4, lookY: -0.3 }], { dir: -1 });
      painted(g, [[0, 1600], [1080, 1600], [1080, 1670], [0, 1670]], "#B08A5C", { line: "#3A2A18", lw: 3, seed: 161, grad: 0.3 });
      painted(g, [[0, 1670], [1080, 1670], [1080, 1900], [0, 1900]], "#8A6844", { line: "#3A2A18", lw: 3, seed: 165, grad: 0.4, mottle: 0.3 });
      const px = lerp(500, 470, put), py = 1590; // just set down as the shot opens; her hands withdraw
      painted(g, [[px - 120, py], [px + 120, py], [px + 100, py + 26], [px - 100, py + 26]], "#F2EDE2", { line: "#4A4036", lw: 2.6, seed: 162, round: 0.6, grad: 0.3 });
      painted(g, [[px - 70, py + 2], [px + 70, py + 2], [px + 40, py - 34], [px - 40, py - 34]], "#C8803D", { line: "#5A3418", lw: 2.4, seed: 163, round: 0.9, grad: 0.4 });
      for (let i = 0; i < 3; i++) stroke(g, [[px - 30 + i * 30, py - 50], [px - 40 + i * 30 + Math.sin(c.t * 3 + i) * 8, py - 110], [px - 30 + i * 30, py - 170]], { w: 4, col: rgba("#FFFFFF", 0.35), seed: 164 + i, boil: 0.6 });
    });
    c.grade = { sat: 1.05, tint: [1.06, 1.0, 0.92], vignette: 0.32 };
    return;
  }
  // Maya rests her head on his shoulder
  c.cam = { x: 0, y: 330, z: kn([[2.2, 1.75], [c.dur, 1.95]], c.lt), r: 0 };
  c.layer(0.6, () => { g.drawImage(LIVING(), 0, 0, W, H); glow(g, 860, 700, 420, "#FFD9A0", 0.5); sofa(g, 540, 1560, 260, "#7A6A88", 171); });
  const lean = E.inOut(clamp((sh.t - 0.15) / 0.6));
  c.layer(1, () => {
    actor(c, MAYA, { x: 500, y: 1720, k: 3.0 }, kp([[0, ["sitFront", { view: 0.3, head: -6 }]], [0.8, ["sitFront", { view: 0.3, head: -22 * lean - 6, neck: -10 * lean, lean: 6 * lean }]]], sh.t), kf([[0, "warm"], [0.6, "asleep"]], sh.t));
    actor(c, ARI, { x: 660, y: 1720, k: 3.0 }, kp([[0, ["sitFront", { view: -0.2 }]], [0.9, ["sitFront", { view: -0.25, head: 8 * lean, pitch: 0.2 }]]], sh.t), kf([[0, "neutral"], [0.7, ["closedSmile", { lookX: -0.6, lookY: -0.3 }]]], sh.t));
  });
  c.grade = { sat: 1.05, tint: [1.08, 1.0, 0.9], vignette: 0.32 };
});

// ---------------------------------------------------------------- S23: objects and anger, things that can't belong to you
function objectAt(c: Ctx, kind: number, x: number, y: number, s: number, rot: number, a: number) {
  const g = c.g;
  g.save(); g.globalAlpha = a; g.translate(x, y); g.rotate(rot);
  const ink = "#1B120F";
  if (kind === 0) { painted(g, [[-1.1 * s, -0.5 * s], [1.1 * s, -0.5 * s], [1.1 * s, 0.5 * s], [-1.1 * s, 0.5 * s]], "#9DB58A", { line: "#3A4A30", lw: 2.4, seed: 301, grad: 0.3 }); g.strokeStyle = rgba("#3A4A30", 0.6); g.lineWidth = 2; g.beginPath(); g.ellipse(0, 0, 0.3 * s, 0.36 * s, 0, 0, 2 * PI); g.stroke(); }
  else if (kind === 1) phoneProp(g, 0, 0, s * 0.8, 0, 0.8, "");
  else if (kind === 2) { painted(g, [[-0.8 * s, -1 * s], [0.8 * s, -1 * s], [0.8 * s, 1 * s], [-0.8 * s, 1 * s]], "#EDE8DC", { line: "#4A4036", lw: 2.4, seed: 303, grad: 0.2 }); for (let i = 0; i < 6; i++) stroke(g, [[-0.6 * s, -0.7 * s + i * 0.25 * s], [0.5 * s, -0.7 * s + i * 0.25 * s]], { w: 2.5, col: rgba("#6B6458", 0.6), seed: 304 + i, boil: 0 }); }
  else if (kind === 3) { painted(g, Array.from({ length: 14 }, (_, i) => [Math.cos((i / 14) * 2 * PI) * 0.6 * s, Math.sin((i / 14) * 2 * PI) * 0.6 * s] as Pt), "#D8D2C4", { line: ink, lw: 3, seed: 305, round: 1, grad: 0.3 }); stroke(g, [[0, 0], [0, -0.4 * s]], { w: 3, col: ink, seed: 306, boil: 0 }); stroke(g, [[0, 0], [0.3 * s, 0.1 * s]], { w: 3, col: ink, seed: 307, boil: 0 }); painted(g, [[-0.25 * s, 0.55 * s], [0.25 * s, 0.55 * s], [0.2 * s, 1.3 * s], [-0.2 * s, 1.3 * s]], "#5A3A24", { line: ink, lw: 2, seed: 308 }); }
  else if (kind === 4) { painted(g, [[-1.3 * s, 0.1 * s], [-1.0 * s, -0.4 * s], [0.6 * s, -0.45 * s], [1.3 * s, 0], [1.3 * s, 0.4 * s], [-1.3 * s, 0.4 * s]], "#B0262B", { line: ink, lw: 3, seed: 309, round: 0.5, grad: 0.4 }); for (const wx of [-0.8, 0.8]) { g.fillStyle = "#1A1A1A"; g.beginPath(); g.arc(wx * s, 0.45 * s, 0.25 * s, 0, 2 * PI); g.fill(); } }
  else { painted(g, [[-0.5 * s, -0.8 * s], [0.5 * s, -0.8 * s], [0.3 * s, 0.1 * s], [-0.3 * s, 0.1 * s]], "#E0B860", { line: "#5B4020", lw: 3, seed: 310, grad: 0.4 }); painted(g, [[-0.15 * s, 0.1 * s], [0.15 * s, 0.1 * s], [0.15 * s, 0.6 * s], [-0.15 * s, 0.6 * s]], "#C9A04A", { line: "#5B4020", lw: 2, seed: 311 }); painted(g, [[-0.45 * s, 0.6 * s], [0.45 * s, 0.6 * s], [0.45 * s, 0.8 * s], [-0.45 * s, 0.8 * s]], "#5A3A24", { line: ink, lw: 2, seed: 312 }); }
  g.restore();
}
const s23 = sc("S23", (c) => {
  const g = c.g;
  light(-0.4, -0.8);
  const ob = c.cue("objects"), an = c.cue("anger"), be = c.cue("belong");
  c.cam = { x: 0, y: 140, z: kn([[0, 1.1], [c.dur, 1.3]], c.lt), r: 0 };
  c.layer(0.5, () => { grad(g, 0, 0, 0, H, [[0, "#2A2A34"], [1, "#16161C"]], [0, 0, W, H]); texturize(g, 0, 0, W, H, 0.7); glow(g, 540, 1000, 700, "#5A5A70", 0.4); });
  const anger = tw(c.lt, an - 0.1, an + 0.2) * (1 - tw(c.lt, be - 0.4, be + 0.2));
  if (anger > 0) c.layer(0.5, () => glow(g, 540, 1100, 800, "#B0262B", 0.35 * anger));
  // objects orbit him; he reaches; they lose their colour and crumble to nothing
  const N = 7;
  c.layer(0.95, () => {
    for (let i = 0; i < N; i++) {
      const appear = E.back(clamp((c.lt - ob + 0.6 - i * 0.08) / 0.35));
      if (appear <= 0) continue;
      const gone = clamp((c.lt - be + 0.1 - i * 0.07) / 0.5);
      const a = (i / N) * 2 * PI + c.t * 0.25;
      const shake = anger * Math.sin(c.t * 40 + i) * 6;
      const x = 540 + Math.cos(a) * 400 + shake, y = 1020 + Math.sin(a) * 360 - gone * 160;
      objectAt(c, i % 6, x, y, 90 * appear, Math.sin(c.t + i) * 0.3, 1 - gone);
      if (gone > 0 && gone < 1) for (let k = 0; k < 8; k++) { g.fillStyle = rgba("#D8D2C4", 0.7 * (1 - gone)); g.fillRect(x + (hash(i * 9 + k) - 0.5) * 140 * gone, y - 120 * gone * hash(k * 3 + i), 6, 6); }
    }
  });
  c.layer(1, () => actor(c, ARI, { x: 540, y: 1840, k: 4.3 }, kp([
    [0, ["hunch", { view: 0.15, pitch: -0.1 }]],
    [ob + 0.3, ["hunch", { view: 0.25, armR: [70, 20, 0], abR: 30, handR: "open", frontR: 1 }], E.out],
    [an + 0.15, ["hunch", { view: 0.2, armR: [80, 10, 0], abR: 20, handR: "fist", frontR: 1, armL: [10, 30, 0], handL: "fist", shL: 0.8, shR: 0.8 }], E.back],
    [be + 0.3, ["hunch", { view: 0.2, armR: [60, 30, 0], abR: 20, handR: "open", frontR: 1 }]],
    [c.dur, ["hunch", { view: 0.2, armR: [30, 40, 0], abR: 14, handR: "relax", frontR: 1, pitch: 0.2 }]],
  ], c.lta), kf([[0, "confusion"], [ob + 0.3, ["curiosity", { lookX: 0.6, lookY: -0.3 }]], [an, "frustration"], [be + 0.2, ["disbelief", { lookY: 0.3 }]], [c.dur, ["regret", { lookY: -0.5 }]]], c.lta), { rim: "#8A8AB0" }));
  c.grade = { sat: 0.85, vignette: 0.45 };
});

// ---------------------------------------------------------------- S24: heart and soul, the only things that do
const s24 = sc("S24", (c) => {
  const g = c.g;
  light(-0.55, -0.8);
  const hh = c.cue("heart2"), so = c.cue("soul"), dd = c.cue("do");
  c.layer(0.5, () => g.drawImage(BACK_SOFT(), -400, -300, W * 1.9, H * 1.9));
  const gl = kn([[0, 0.15], [hh - 0.2, 0.35], [hh + 0.3, 1.0], [c.dur, 0.85]], c.lt);
  c.layer(1, () => {
    const out = bust(c, ARI, [540, 700], 17, 0, kp([
      [0, ["sitFront", { view: 0.15, pitch: 0.6, neck: 8 }]],
      [hh - 0.3, ["sitFront", "handHeart", { view: 0.15, pitch: 0.55 }], E.inOut],
      [dd - 0.2, ["sitFront", "handHeart", { view: 0.15, pitch: 0.3 }]],
      [dd + 0.3, ["sitFront", "handHeart", { view: 0.05, pitch: -0.15, head: -4 }], E.out],
    ], c.lta), kf([[0, ["regret", { lookY: -0.8 }]], [hh, ["vulnerability", { lookY: -0.8, tears: 0.2 }]], [dd, ["realisation", { lookY: 0.2, lookX: -0.4, tears: 0.3 }]]], c.lta), { glow: gl, rim: "#FFE2A8" });
    // inside the light: small warm memories of the people he helped, rising
    const hx = out.heart[0], hy = out.heart[1];
    glow(g, hx, hy, 260 * gl, "#FFD9A0", 0.5 * gl);
    for (let i = 0; i < 5; i++) {
      const tt = c.lt - so + 0.2 - i * 0.22;
      if (tt < 0) continue;
      const k = clamp(tt / 1.6);
      const mx = hx + (i - 2) * 120 + Math.sin(tt * 2 + i) * 20, my = hy - 80 - k * 520;
      const a = clamp(tt / 0.3) * (1 - k);
      g.save(); g.globalAlpha = a;
      g.fillStyle = radial(g, mx, my, 95, [[0, rgba("#FFF2D0", 0.95)], [0.7, rgba("#FFD9A0", 0.75)], [1, rgba("#FFD9A0", 0)]]) as never;
      g.beginPath(); g.arc(mx, my, 95, 0, 2 * PI); g.fill();
      // two tiny figures inside each light: one leaning to the other (a hand on a shoulder)
      g.fillStyle = "#7A4A2E";
      for (const sx of [-1, 1]) { const lean = sx > 0 ? -0.18 : 0; g.save(); g.translate(mx + sx * 22, my + 30); g.rotate(lean); g.beginPath(); g.arc(0, -52 + (sx > 0 && i % 2 ? 8 : 0), 11, 0, 2 * PI); g.fill(); g.beginPath(); g.ellipse(0, -16, 11, 26, 0, 0, 2 * PI); g.fill(); g.restore(); }
      stroke(g, [[mx + 14, my - 10], [mx - 2, my - 22], [mx - 16, my - 18]], { w: 5, col: "#7A4A2E", seed: 400 + i, boil: 0 });
      g.restore();
    }
  });
  c.grade = mixG(WARM, COLD, 0);
}, { dissolveIn: 0.3 });

// ---------------------------------------------------------------- S25: "you say you didn't live... no, no, no. then tell me who"
const s25 = sc("S25", (c) => {
  const g = c.g;
  light(-0.55, -0.8);
  const no = c.cue("no"), who = c.cue("who1");
  const sh = shot(c.lt, [no + 0.55]);
  if (sh.i === 0) {
    c.cam = { x: 180, y: 480, z: 2.2, r: 0 };
    hall(c, { blurBack: 1, arm: 1, spin: 0, swing: 0 });
    const shake = c.lta > no - 0.1 && c.lta < no + 0.65 ? Math.sin((c.lta - no + 0.1) * 2 * PI * 2.2) * 0.2 : 0;
    c.layer(1.06, () => actor(c, NOOR, { x: 640, y: 1772, k: 2.3 }, kp([[0, ["sitSide", { view: 0.7, pitch: 0.05 }]], [no - 0.4, ["sitSide", { view: 0.7, pitch: 0.1, turn: shake }]]], c.lt), kf([[0, "warm"], [no - 0.3, ["concern", { smile: 0.15, eyeL: 0.8, eyeR: 0.8 }]]], c.lta)));
    c.layer(1.08, () => actor(c, ARI, { x: 815, y: 1772, k: 2.3 }, kp([[0, ["sitSide", "handHeart", { view: 0.95, pitch: 0.2 }]], [1.0, ["sitSide", { view: 0.9, pitch: 0.1 }]]], c.lta), kf([[0, ["realisation", { lookX: -0.5 }]], [no, ["vulnerability", { lookX: -0.6 }]]], c.lta), { dir: -1 }));
    c.grade = mixG(WARM, COLD, 0);
    return;
  }
  // behind him: Noor turns towards a dark doorway; in it, far off, silhouettes
  const u = sh.t;
  c.cam = { x: 0, y: 0, z: kn([[0, 1.0], [c.dur - sh.t0, 1.12]], u), r: 0 };
  c.layer(0.5, () => g.drawImage(BACK_SOFT(), -200, -100, W * 1.4, H * 1.4));
  c.layer(0.7, () => {
    // the opening: a tall dark arch with a cold depth
    const pts: Pt[] = [[300, 1500], [300, 760]];
    for (let i = 0; i <= 12; i++) pts.push([540 + Math.cos(PI + (i / 12) * PI) * 240, 760 + Math.sin(PI + (i / 12) * PI) * 240]);
    pts.push([780, 1500]);
    painted(g, pts, "#0E1016", { line: "#2A2418", lw: 6, seed: 501, grad: 0.2 });
    grad(g, 0, 700, 0, 1500, [[0, rgba("#2A3040", 0)], [1, rgba("#3A4458", 0.6)]], [300, 520, 480, 980]);
    // silhouettes, far off, faintly lit from above: people in black, gathered
    const fade = clamp((u - 0.15) / 0.8);
    if (fade > 0) {
      g.save(); g.globalAlpha = fade;
      const xs = [360, 420, 470, 530, 585, 640, 700, 735];
      xs.forEach((x, i) => actor(c, extra(80 + i, { outfit: i % 3 ? "suit" : "coat", female: i % 2 === 1, hairStyle: i % 2 ? "long" : "short" }), { x, y: 1440 + (i % 2) * 14, k: 0.85 + 0.08 * hash(i) }, kp([[0, ["stand", { view: 1.8 + (hash(i * 3) - 0.5) * 0.6, bow: 0.1, pitch: 0.4 }]]], 0), "neutral", { flat: "#06070B", rim: null }));
      g.restore();
      glow(g, 540, 820, 260, "#8A9AB8", 0.12 * fade);
    }
  });
  c.layer(0.9, () => actor(c, NOOR, { x: 860, y: 1700, k: 2.6 }, kp([[0, ["stand", { view: 1.2 }]], [0.5, ["stand", { view: 1.55, armR: [60, 10, 0], abR: 10, handR: "open", frontR: 1 }], E.inOut]], u), "concern", { dir: -1 }));
  c.layer(1.2, () => soft(g, 2, () => bust(c, ARI, [250, 1430], 17, 0, kp([[0, ["sitSide", { view: 1.6, pitch: 0.1 }]], [0.6, ["sitSide", { view: 1.72, pitch: -0.05 }]]], u), "curiosity", { dim: 0.35, rim: "#F4D9A0" })));
  c.grade = { ...mixG(WARM, COLD, 0.4), fade: kn([[c.dur - sh.t0 - 0.3, 0], [c.dur - sh.t0, 0.5]], u), fadeCol: [0, 0, 0] };
  void who;
});

export const ACT3: Scene[] = [s18, s19, s20, s21, s22, s23, s24, s25];
void [walk, OMA, SELA, pouf, probe, coldAt, COLD, filt, drift, LEAF, shadeCol, ARI_SHIRT];
