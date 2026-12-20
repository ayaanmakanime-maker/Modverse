/** Act 4 (S26-S31): the funeral, the people left behind, the ancient blue, the clues, the treasure, what you gave. */
import type { Scene, Ctx } from "./base";
import { cached } from "./base";
import { kn, kp, kf, ease as E } from "../animation/tracks";
import { walk } from "../animation/poses";
import { actor, shot, soft, light, eyeECU } from "./kit";
import { ARI, ARI_CHILD, ARI_TEEN, ARI_SHIRT, SAM, MUM, DAD, MAYA, NOOR, extra } from "../characters/cast";
import { hall, bust, WARM, COLD, mixG, sc, BACK_SOFT } from "./act1";
import { FLAT, FLAT_WIN, OFFICE, OFFICE_WIN, handTop } from "./act2";
import { chapel, pew, photoEasel, skyOcean, sky, mullions, sofa, desk, wallClock, street, phoneProp, park } from "../sets/places";
import { painted, poly, grad, glow, shaft, texturize, leaf, drift, radial, PI, LEAF } from "../draw/paint";
import { W, H, rgba, stroke, mixCol, type Pt } from "../draw/brush";
import { clamp, lerp, hash, tw } from "../utilities/math";
import type { Spec } from "../characters/char2d";

const BLACK = "#1A1A20";
const SAM_B: Spec = { ...SAM, id: "sam_black", outfit: "suit", top: BLACK, bottom: BLACK, inner: "#E5E2DA", tie: "#0E0E12" };
const MUM_B: Spec = { ...MUM, id: "mum_black", outfit: "coat", top: "#1C1C24", bottom: "#1C1C24", scarf: undefined };
const MAYA_B: Spec = { ...MAYA, id: "maya_black", outfit: "jumper", top: "#1E1E26", bottom: "#1E1E26" };
const DAD_B: Spec = { ...DAD, id: "dad_black", outfit: "suit", top: BLACK, bottom: BLACK, inner: "#E5E2DA", tie: "#0E0E12" };
const MOURNERS: Spec[] = Array.from({ length: 10 }, (_, i) => extra(90 + i, { outfit: i % 3 === 1 ? "coat" : "suit", top: i % 2 ? "#1E1E26" : "#18181E", bottom: "#18181E", inner: "#D8D4CC", female: i % 2 === 1, hairStyle: i % 2 ? (i % 4 === 1 ? "bun" : "long") : "short" }));

const CHAPEL = () => cached("chapel", W, H, 1.0, (g) => chapel(g));
/** His photograph on the easel: smiling, warm, the way nobody saw him in this film until now. */
function portrait(c: Ctx) {
  return (g: typeof c.g, x: number, y: number, w: number, h: number) => {
    grad(g, x, y, x, y + h, [[0, "#E8C890"], [1, "#B08050"]], [x, y, w, h]);
    glow(g, x + w * 0.3, y + h * 0.2, w, "#FFF0C8", 0.5);
    bust(c, ARI, [x + w / 2, y + h * 0.42], w / 30, 0, kp([[0, { view: 0.12, pitch: 0.05, head: -4 }]], 0), ["beam", { eyeL: 0.75, eyeR: 0.75 }], { rim: "#FFE9B0", blink: false });
  };
}
function easelAt(c: Ctx, x: number, y: number, s: number) {
  photoEasel(c.g, x, y, s, portrait(c));
}

// ---------------------------------------------------------------- S26: "is everyone they're mourning for dressed in black for who?"
const s26 = sc("S26", (c) => {
  const g = c.g;
  light(0.4, -0.85);
  const who = c.cue("who2");
  const sh = shot(c.lt, [1.55, 2.6]);
  if (sh.i === 0) {
    // from the back of the chapel: rows of black backs; he stands in the aisle, unseen
    c.cam = { x: 0, y: kn([[0, 50], [1.55, 30]], c.lt), z: kn([[0, 1.04], [1.55, 1.12]], c.lt), r: 0 };
    c.layer(0.8, () => { g.drawImage(CHAPEL(), 0, 0, W, H); easelAt(c, 540, 980, 130); });
    const rows: [number, number][] = [[1270, 1.15], [1390, 1.4], [1540, 1.75], [1720, 2.2]];
    rows.forEach(([y, k], r) => c.layer(0.85 + r * 0.06, () => {
      for (let i = 0; i < 4; i++) {
        const side = i < 2 ? -1 : 1, j = i % 2;
        const x = 540 + side * (150 + j * 170) * k / 1.2;
        const sp = MOURNERS[(r * 4 + i) % MOURNERS.length];
        actor(c, sp, { x, y: y + 4, k }, kp([[0, ["stand", { view: 2 + (hash(r * 7 + i) - 0.5) * 0.3, bow: 0.12, pitch: 0.45, armL: [16, 60, 0], armR: [16, 60, 0], twL: 60, twR: 60, frontL: 1, frontR: 1 }]]], c.rate(8)), "grief", { dim: 0.25, rim: null });
      }
      pew(g, 540 - 520 * k / 1.2, 540 - 70 * k / 1.2, y + 4, 60 * k, 700 + r);
      pew(g, 540 + 70 * k / 1.2, 540 + 520 * k / 1.2, y + 4, 60 * k, 710 + r);
    }));
    c.layer(1.06, () => actor(c, ARI, { x: 560, y: 1860, k: 2.9 }, kp([[0, ["hunch", { view: 1.9 }]], [1.0, ["hunch", { view: 1.85, turn: 0.15 }]]], c.lta), "neutral", { alpha: 0.92, rim: "#DCE8F0" }));
    c.grade = { sat: 0.7, tint: [0.95, 0.98, 1.04], vignette: 0.4, fade: kn([[0, 0.6], [0.5, 0]], c.lt), fadeCol: [0, 0, 0] };
    return;
  }
  if (sh.i === 1) {
    // the photograph: push in on it
    const u = sh.t;
    c.cam = { x: 0, y: -30, z: kn([[0, 2.4], [1.05, 2.75]], u), r: 0 };
    c.layer(0.8, () => { g.drawImage(CHAPEL(), 0, 0, W, H); });
    c.layer(1, () => easelAt(c, 540, 980, 130));
    c.grade = { sat: 0.8, tint: [0.98, 0.98, 1.02], vignette: 0.42 };
    return;
  }
  // his face: he recognises it
  const u = sh.t;
  c.layer(0.5, () => soft(g, 8, () => g.drawImage(CHAPEL(), -300, -500, W * 1.6, H * 1.6)));
  const ua = c.lta - sh.t0, wl = who - sh.t0;
  c.layer(1, () => bust(c, ARI, [540, 900], 20, 0, kp([[0, { view: -0.15, pitch: 0.05 }], [wl + 0.1, { view: -0.1, pitch: -0.02, head: 2 }, E.out]], ua),
    kf([[0, ["confusion", { lookY: -0.1 }]], [wl - 0.1, ["confusion", { lookY: -0.1 }]], [wl + 0.12, ["shock", { eyeL: 1.25, eyeR: 1.25 }], E.out]], ua), { rim: "#DCE8F0" }));
  void u;
  c.grade = { sat: 0.72, tint: [0.95, 0.98, 1.04], vignette: 0.45 };
});

// ---------------------------------------------------------------- S27: in tears and strength of beauty
const s27 = sc("S27", (c) => {
  const g = c.g;
  light(0.5, -0.8);
  const sh = shot(c.lt, [0.45, 0.9, 1.35]);
  const back = () => c.layer(0.5, () => soft(g, 10, () => g.drawImage(CHAPEL(), -400 - sh.i * 120, -600, W * 1.8, H * 1.8)));
  const u = sh.t;
  if (sh.i === 0) {
    // Sam, holding himself together: jaw set, a swallow, eyes up to stop the tears
    back();
    c.layer(1, () => bust(c, SAM_B, [560, 880], 17, 0, kp([[0, { view: 0.3, pitch: 0.1 }], [0.25, { view: 0.3, pitch: -0.1, head: -2 }]], u), kf([[0, ["grief", { tears: 0.4, smile: -0.1 }]], [0.25, ["composed", { tears: 0.5, lookY: 0.5 }]]], u), { rim: "#DCE8F0" }));
    c.grade = { sat: 0.72, vignette: 0.45 };
    return;
  }
  if (sh.i === 1) {
    // Mum, an old photo of him as a boy in her hands; her fingers tremble
    back();
    c.layer(1, () => {
      const out = bust(c, MUM_B, [520, 700], 13, 0, kp([[0, { view: 0.2, pitch: 0.55, armL: [42, 80, 0], armR: [42, 80, 0], abL: 8, abR: 8, twL: 28, twR: 28, frontL: 1, frontR: 1, handL: "hold", handR: "hold" }]], u), ["grief", { tears: 0.6, lookY: -0.8 }], { rim: "#DCE8F0" });
      const mx = (out.hand.L[0] + out.hand.R[0]) / 2 + Math.sin(c.t * 37) * 1.5, my = (out.hand.L[1] + out.hand.R[1]) / 2 - 40;
      g.save(); g.translate(mx, my); g.rotate(-0.08);
      painted(g, [[-110, -80], [110, -80], [110, 80], [-110, 80]], "#F2EDE2", { line: "#4A4036", lw: 2.4, seed: 811, grad: 0.2 });
      grad(g, -96, -66, -96, 66, [[0, "#C9B48E"], [1, "#9C8460"]], [-96, -66, 192, 132]);
      g.beginPath(); g.rect(-96, -66, 192, 132); g.clip();
      g.rotate(0.08);
      bust(c, ARI_CHILD, [0, -18], 4.2, -5, kp([[0, { view: 0.1 }]], 0), "beam", { rim: null, blink: false });
      g.restore();
    });
    c.grade = { sat: 0.72, vignette: 0.45 };
    return;
  }
  if (sh.i === 2) {
    // Maya wipes her eyes with the heel of her hand
    back();
    c.layer(1, () => bust(c, MAYA_B, [540, 880], 17, 0, kp([[0, ["handMouth", { view: -0.2, pitch: 0.2 }]], [0.3, ["handMouth", { view: -0.2, pitch: 0.3, head: 5, armR: [38, 152, 0], abR: 26, twR: 58 }]]], u), ["grief", { tears: 0.8, eyeL: 0.5, eyeR: 0.5 }], { rim: "#DCE8F0" }));
    c.grade = { sat: 0.72, vignette: 0.45 };
    return;
  }
  // a hand lays a blue flower beside the frame
  c.layer(0.6, () => { grad(g, 0, 0, 0, H, [[0, "#5A5850"], [1, "#2E2C28"]], [0, 0, W, H]); texturize(g, 0, 0, W, H, 0.5); });
  c.layer(0.9, () => {
    painted(g, [[180, 300], [760, 300], [760, 1100], [180, 1100]], "#2B241E", { line: "#0F0C0A", lw: 4, seed: 821, grad: 0.2 });
    g.save(); g.beginPath(); g.rect(220, 340, 500, 720); g.clip(); portrait(c)(g, 220, 340, 500, 720); g.restore();
    painted(g, [[-20, 1100], [1100, 1100], [1100, 1990], [-20, 1990]], "#6E6458", { line: null, seed: 822, mottle: 0.6 });
  });
  const k = E.out(clamp(u / 0.3));
  c.layer(1, () => {
    const fx = lerp(1000, 840, k), fy = lerp(1450, 1180, k);
    stroke(g, [[fx, fy], [fx - 90, fy + 200], [fx - 150, fy + 330]], { w: 10, col: "#4E6B4A", seed: 823, boil: 0 });
    for (let p = 0; p < 6; p++) { const a = (p / 6) * 2 * PI + 0.3; g.fillStyle = p % 2 ? LEAF.col : "#5B8FE0"; g.beginPath(); g.ellipse(fx + Math.cos(a) * 48, fy + Math.sin(a) * 48, 48, 26, a, 0, 2 * PI); g.fill(); g.strokeStyle = rgba(LEAF.dark, 0.7); g.lineWidth = 2.4; g.stroke(); }
    g.fillStyle = "#F2D78A"; g.beginPath(); g.arc(fx, fy, 18, 0, 2 * PI); g.fill();
    handTop(c, fx - 175, fy + 440, 150, -0.5, -1, 0.65, "#1E1E26");
  });
  c.grade = { sat: 0.8, vignette: 0.42 };
});

// ---------------------------------------------------------------- S28: that ancient shade of blue
const s28 = sc("S28", (c) => {
  const g = c.g;
  light(0.4, -0.85);
  const blue = tw(c.lt, c.cue("blue2") - 0.2, c.cue("blue2") + 0.5);
  const sky_ = c.cue("sky"), ocean = c.cue("ocean");
  const sh = shot(c.lt, [2.3, 4.25]);
  if (sh.i === 0) {
    // ECU: a tear forms on her lower lid, turns blue, and we fall into it
    const u = sh.t;
    const tearK = clamp((u - 0.2) / 1.0);
    const dx = 540 - 30, dy = 960 + 40 + 230 + 120 * E.inOut(clamp((u - 0.95) / 0.5));
    const ck = E.inOut(clamp((u - 1.2) / 0.5)), zk = E.in(clamp((u - 1.45) / 0.85));
    c.cam = { x: (dx - 540) * ck, y: (dy - 960) * ck, z: lerp(1.0 + 0.6 * ck, 11, zk), r: 0 };
    c.layer(1, () => {
      eyeECU(g, W / 2, H / 2 + 40, 165, { open: 0.72, lookX: 0.1, lookY: -0.15, pupil: 0.5, iris: "#6B4A32", skin: MAYA.skin, brow: 0.35, browIn: 0.6, tears: 0.3 + 0.7 * tearK, tearBlue: blue, t: c.t, seed: 31 });
      const r = 30 + 26 * tearK;
      const col = mixCol("#CFE2F2", LEAF.col, blue);
      g.save(); g.translate(dx, dy);
      g.fillStyle = rgba(col, 0.6 + 0.35 * blue);
      g.beginPath(); g.moveTo(0, -r * 1.6); g.bezierCurveTo(r * 0.9, -r * 0.4, r, r * 0.6, 0, r); g.bezierCurveTo(-r, r * 0.6, -r * 0.9, -r * 0.4, 0, -r * 1.6); g.fill();
      if (blue > 0) { g.fillStyle = radial(g, -r * 0.2, r * 0.1, r, [[0, rgba("#A9C8F2", 0.75 * blue)], [1, rgba("#1F3E7A", 0)]]) as never; g.beginPath(); g.arc(0, 0, r * 0.95, 0, 2 * PI); g.fill(); }
      g.fillStyle = rgba("#FFFFFF", 0.85); g.beginPath(); g.ellipse(-r * 0.35, -r * 0.3, r * 0.18, r * 0.3, -0.4, 0, 2 * PI); g.fill();
      g.restore();
    });
    c.grade = { sat: 0.85 + 0.2 * blue, vignette: 0.4, fade: kn([[2.0, 0], [2.3, 0.6]], u), fadeCol: [62, 123, 214] };
    return;
  }
  if (sh.i === 1) {
    // inside the blue: sky, then the ocean rising; the leaf drifts through
    const u = sh.t;
    const k = tw(c.lt, ocean - 0.3, ocean + 0.9);
    c.cam = { x: 0, y: 0, z: kn([[0, 1.15], [1.95, 1.0]], u), r: 0 };
    c.layer(0.5, () => skyOcean(g, c.t, k));
    const d = drift(u, 1100, 300, { fall: 180, sway: 80, freq: 0.35, seed: 5 });
    c.layer(1, () => leaf(g, d.x - u * 520, d.y, 70, d.rot, d.turn, { seed: 8, glow: 0.5 }));
    c.grade = { sat: 1.05, vignette: 0.25, fade: kn([[0, 0.6], [0.3, 0]], u), fadeCol: [62, 123, 214] };
    void sky_;
    return;
  }
  // back to him among the mourners: he understands how much he was loved
  const u = sh.t;
  c.layer(0.5, () => soft(g, 6, () => { g.drawImage(CHAPEL(), -300, -500, W * 1.6, H * 1.6); }));
  c.layer(0.75, () => soft(g, 4, () => { for (let i = 0; i < 3; i++) actor(c, MOURNERS[i + 2], { x: 120 + i * 420, y: 2250, k: 4.5 }, kp([[0, ["stand", { view: 1.9, bow: 0.12, pitch: 0.4 }]]], 0), "grief", { dim: 0.5, rim: null }); }));
  c.layer(1, () => bust(c, ARI, [540, 860], 19, 0, kp([[0, { view: 0.2, pitch: 0.15 }], [0.8, { view: 0.25, pitch: 0.25, head: 3 }]], u), kf([[0, ["realisation", { tears: 0.4 }]], [0.6, ["grief", { tears: 0.8, browIn: 0.7 }]]], u), { rim: "#A9C8F2" }));
  c.grade = { sat: 0.8, tint: [0.96, 0.98, 1.05], vignette: 0.42 };
});

// ---------------------------------------------------------------- S29: you were distracted and missed all of the clues
const s29 = sc("S29", (c) => {
  const g = c.g;
  light(0.6, -0.7);
  const sh = shot(c.lt, [0.95, 1.85, 2.75]);
  const u = sh.t;
  if (sh.i === 0) {
    // the same flat, earlier that night: she is awake, the candle lit, the plate kept warm, eyes on the door
    c.cam = { x: 0, y: 120, z: 1.2, r: 0 };
    c.layer(0.85, () => {
      sky(g, FLAT_WIN, 0.05, true);
      g.drawImage(FLAT(), 0, 0, W, H);
      mullions(g, FLAT_WIN, "#22242A", 2, 3);
      sofa(g, 360, 1420, 210, "#5A5068", 85);
      painted(g, [[300, 1560], [620, 1560], [640, 1600], [280, 1600]], "#4A3A2C", { line: "#1A120C", lw: 3, seed: 89, grad: 0.3 });
      for (const lx of [300, 610]) poly(g, [[lx, 1600], [lx + 14, 1600], [lx + 14, 1700], [lx, 1700]], "#2A2018");
      painted(g, [[360, 1545], [480, 1545], [470, 1562], [370, 1562]], "#D8D2C4", { line: "#4A4036", lw: 2.2, seed: 90, round: 0.6 });
      painted(g, [[372, 1548], [468, 1548], [452, 1510], [388, 1508]], "#B8AE9C", { line: "#4A4036", lw: 2.2, seed: 91, round: 0.8, grad: 0.3 });
      for (let i = 0; i < 2; i++) stroke(g, [[400 + i * 40, 1500], [395 + i * 40 + Math.sin(c.t * 3 + i) * 6, 1450], [405 + i * 40, 1400]], { w: 3, col: rgba("#FFFFFF", 0.3), seed: 95 + i, boil: 0.6 });
      painted(g, [[545, 1500], [565, 1500], [565, 1560], [545, 1560]], "#E8DCC4", { line: "#4A4036", lw: 2, seed: 92 });
      glow(g, 555, 1488, 120, "#FFC870", 0.7);
      g.fillStyle = "#FFE2A0"; g.beginPath(); g.ellipse(555, 1488, 5, 10, 0, 0, 2 * PI); g.fill();
    });
    c.layer(0.9, () => actor(c, MAYA, { x: 330, y: 1550, k: 2.6 }, kp([[0, ["sitFront", { view: 0.45, turn: 0.3, pitch: 0.05 }]]], c.rate(8)), ["concern", { lookX: 0.9 }], { dim: 0.2, rim: "#FFC870" }));
    c.grade = { sat: 0.85, tint: [1.04, 1.0, 0.96], vignette: 0.45, fade: kn([[0, 0.5], [0.3, 0]], u), fadeCol: [255, 245, 230] };
    return;
  }
  if (sh.i === 1) {
    // the message he never read: his phone lighting up on the desk, his hand still typing above it
    c.cam = { x: 0, y: 0, z: kn([[0, 1.0], [0.9, 1.08]], u), r: 0 };
    c.layer(0.8, () => {
      grad(g, 0, 0, 0, H, [[0, "#4A3E34"], [1, "#2E2620"]], [0, 0, W, H]);
      for (let i = 0; i < 8; i++) stroke(g, [[-20, 200 + i * 230], [1100, 190 + i * 230]], { w: 2, col: rgba("#1E1814", 0.4), seed: 860 + i, boil: 0 });
      texturize(g, 0, 0, W, H, 0.5);
      painted(g, [[80, -40], [1000, -40], [1000, 380], [80, 380]], "#2E3238", { line: "#0B0C0E", lw: 3, seed: 861, grad: 0.2 });
      for (let r = 0; r < 4; r++) for (let k = 0; k < 10; k++) painted(g, [[110 + k * 88, 20 + r * 86], [180 + k * 88, 20 + r * 86], [180 + k * 88, 90 + r * 86], [110 + k * 88, 90 + r * 86]], "#3E434A", { line: "#16181C", lw: 1.6, seed: 870 + r * 10 + k, round: 0.3 });
    });
    c.layer(1, () => {
      const buzz = Math.floor(c.t * 12) % 4 < 2 ? 3 : -3;
      glow(g, 560, 1150, 360, "#BFD8EC", 0.45);
      phoneProp(g, 560 + buzz, 1150, 230, 0.12, 1, "Mum\nproud of you x\ncall me?");
      const tap = Math.floor(c.t * 10) % 2;
      handTop(c, 330, 520 - tap * 14, 150, 2.9, 1, 0.3);
      handTop(c, 760, 500 - (1 - tap) * 14, 150, -2.9, -1, 0.3);
    });
    c.grade = { sat: 0.8, tint: [0.96, 0.98, 1.03], vignette: 0.42 };
    return;
  }
  if (sh.i === 2) {
    // Sam, waiting outside in the cold under a streetlight, checking the time
    c.cam = { x: 0, y: 260, z: 1.5, r: 0 };
    c.layer(0.6, () => g.drawImage(cached("street_dusk", W, H, 0.5, (gg) => street(gg, 0.85)), 0, 0, W, H));
    c.layer(1, () => {
      actor(c, SAM, { x: 560, y: 1600, k: 2.9 }, kp([[0, ["stand", { view: 0.4, armL: [30, 110, 0], twL: 70, frontL: 1, pitch: 0.4 }]], [0.5, ["stand", { view: 0.5, pitch: -0.1, turn: 0.3, armL: [10, 40, 0] }]]], c.lta), kf([[0, ["concern", { lookY: -0.6 }]], [0.5, ["concern", { lookX: 0.7 }]]], c.lta), { rim: "#FFD58A" });
      for (let i = 0; i < 3; i++) { const tt = (c.t * 0.8 + i * 0.33) % 1; g.fillStyle = rgba("#FFFFFF", 0.25 * (1 - tt)); g.beginPath(); g.ellipse(600 + tt * 50, 1080 - tt * 70, 20 + 30 * tt, 12 + 18 * tt, 0, 0, 2 * PI); g.fill(); }
    });
    c.grade = { sat: 0.8, tint: [0.96, 0.97, 1.04], vignette: 0.42 };
    return;
  }
  // Dad, sitting up in the dark until the door opens; relief he would never say out loud
  const open = tw(c.lt, 3.15, 3.45);
  c.layer(0.6, () => {
    grad(g, 0, 0, 0, H, [[0, "#2A2420"], [1, "#14100E"]], [0, 0, W, H]);
    poly(g, [[820, 500], [1080, 500], [1080, 1400], [820, 1400]], rgba("#F4D9A0", 0.6 * open));
    shaft(g, [[820, 1400], [1080, 1400], [900, 1990], [300, 1990]], "#F4D9A0", 0.35 * open, 20);
    glow(g, 250, 900, 300, "#FFC870", 0.6);
    stroke(g, [[250, 1500], [250, 960]], { w: 6, col: "#1A1A1E", seed: 851, boil: 0 });
    painted(g, [[190, 880], [310, 880], [330, 960], [170, 960]], "#C9A878", { line: "#2A1E12", lw: 2.6, seed: 852, grad: 0.3 });
    painted(g, [[330, 1180], [750, 1180], [770, 1560], [310, 1560]], "#4A3A30", { line: "#14100C", lw: 3, seed: 853, grad: 0.4, round: 0.4 });
    for (const ax of [290, 700]) painted(g, [[ax, 1420], [ax + 90, 1410], [ax + 92, 1640], [ax, 1640]], "#5A4838", { line: "#14100C", lw: 3, seed: 854 + ax, grad: 0.4, round: 0.5 });
  });
  c.layer(1, () => actor(c, DAD, { x: 540, y: 1690, k: 3.0 }, kp([[0, ["sitFront", { view: 0.3, bow: 0.2, pitch: 0.4, armL: [30, 100, 0], armR: [30, 100, 0], twL: 70, twR: 70, frontL: 1, frontR: 1 }]], [3.2, ["sitFront", { view: 0.45, bow: 0.05, pitch: -0.05, turn: 0.35 }], E.out]], c.lta), kf([[0, ["exhaustion", { lookY: -0.4 }]], [3.25, ["relief", { lookX: 0.8 }]]], c.lta), { rim: open > 0 ? "#F4D9A0" : "#FFC870" }));
  c.grade = { sat: 0.8, tint: [1.04, 1.0, 0.96], vignette: 0.48 };
});

// ---------------------------------------------------------------- S30: the treasure was in you
const s30 = sc("S30", (c) => {
  const g = c.g;
  light(-0.55, -0.8);
  const tr = c.cue("treasure2"), iy = c.cue("in_you");
  const sh = shot(c.lt, [1.7]);
  if (sh.i === 0) {
    c.cam = { x: 230, y: 520, z: kn([[0, 2.5], [1.7, 2.7]], c.lt), r: 0 };
    hall(c, { blurBack: 1, arm: 1, spin: 0, swing: 0.4 });
    c.layer(1.08, () => actor(c, ARI, { x: 815, y: 1772, k: 2.3 }, kp([[0, ["sitSide", { view: 0.6, pitch: 0.6, bow: 0.15, armL: [40, 70, 0], armR: [40, 70, 0], twL: 50, twR: 50, frontL: 1, frontR: 1, handL: "palm", handR: "palm" }]]], c.lta), ["regret", { lookY: -0.8 }], { dir: -1, glow: 0.4 }));
    const d = drift(c.lt, 700, 650, { fall: 210, sway: 50, freq: 0.3, seed: 21 });
    c.layer(1.08, () => leaf(g, d.x, d.y, 26, d.rot, d.turn, { seed: 22 }));
    c.grade = mixG(WARM, COLD, 0);
    return;
  }
  // his hands, from above: the leaf settles into his palm, and the light from his chest finds it
  const u = sh.t;
  c.layer(0.6, () => { grad(g, 0, 0, 0, H, [[0, "#3E4A5A"], [1, "#6E5A48"]], [0, 0, W, H]); texturize(g, 0, 0, W, H, 0.5); });
  const land = clamp((c.lt - tr + 0.5) / 0.5);
  const lightK = kn([[tr - 0.1, 0.2], [tr + 0.3, 0.8], [iy, 0.9], [iy + 0.3, 1.25]], c.lt);
  c.layer(1, () => {
    glow(g, 540, 300, 700, "#FFD9A0", 0.25 * lightK);
    handTop(c, 450, 1360, 170, 0.14, -1, 0.3, ARI.top);
    handTop(c, 630, 1360, 170, -0.14, 1, 0.3, ARI.top);
    const lx = lerp(620, 540, E.out(land)) + (1 - land) * Math.sin(c.t * 3) * 50, ly = lerp(500, 1260, E.inOut(land));
    glow(g, lx, ly, 260, "#FFD9A0", 0.45 * lightK);
    leaf(g, lx, ly, 120, lerp(0.9, -0.35, land), lerp(0.4, 1, land), { seed: 31, glow: 0.3 + 0.5 * lightK });
  });
  c.grade = { sat: 1.0, tint: [1.05, 1.0, 0.95], vignette: 0.4 };
});

// ---------------------------------------------------------------- S31: to offer to the world, to help them make it through
const s31 = sc("S31", (c) => {
  const g = c.g;
  light(-0.5, -0.8);
  const sh = shot(c.lt, [0.68, 1.32, 1.96]);
  const u = sh.t, lt = c.lta;
  const warmBg = (a: string, b: string) => c.layer(0.6, () => { grad(g, 0, 0, 0, H, [[0, a], [1, b]], [0, 0, W, H]); glow(g, 300, 500, 700, "#FFE9B0", 0.45); texturize(g, 0, 0, W, H, 0.5); });
  if (sh.i === 0) {
    // he sits with Sam after bad news, a hand on his shoulder
    c.cam = { x: 0, y: 400, z: 1.6, r: 0 };
    warmBg("#8A9AA8", "#4A5460");
    c.layer(1, () => {
      painted(g, [[120, 1380], [960, 1380], [960, 1420], [120, 1420]], "#6A5038", { line: "#2A1A10", lw: 3, seed: 900, grad: 0.3 });
      painted(g, [[120, 1540], [960, 1540], [960, 1580], [120, 1580]], "#6A5038", { line: "#2A1A10", lw: 3, seed: 901, grad: 0.3 });
      for (const lx of [150, 900]) painted(g, [[lx, 1400], [lx + 24, 1400], [lx + 24, 1720], [lx, 1720]], "#4A3424", { line: "#2A1A10", lw: 2.4, seed: 902 + lx });
      actor(c, SAM, { x: 430, y: 1760, k: 3.4 }, kp([[0, ["sitSlump", { view: 0.3 }]], [0.4, ["sitSlump", { view: 0.35, pitch: 0.1, turn: 0.3 }]]], lt), kf([[0, ["grief", { tears: 0.4 }]], [0.4, ["relief", { tears: 0.4, lookX: 0.6 }]]], lt));
      actor(c, ARI, { x: 650, y: 1760, k: 3.4 }, kp([[0, ["sitFront", { view: -0.4, armR: [60, 30, 0], abR: 40, twR: 40, frontR: 1, handR: "relax" }]]], lt), ["concern", { lookX: -0.7 }], { dir: 1 });
    });
    c.grade = { sat: 0.95, vignette: 0.35 };
    return;
  }
  if (sh.i === 1) {
    // a stranger drops her shopping; he is already kneeling to help
    c.cam = { x: 0, y: 380, z: 1.45, r: 0 };
    c.layer(0.6, () => g.drawImage(cached("street_morning", W, H, 0.5, (gg) => street(gg, 0.3)), 0, 0, W, H));
    c.layer(1, () => {
      for (let i = 0; i < 5; i++) { const x = 420 + i * 70 + hash(i) * 30, y = 1640 + hash(i * 3) * 40; g.fillStyle = i % 2 ? "#E08A30" : "#C8553D"; g.beginPath(); g.arc(x - (i < 2 ? u * 60 : 0), y, 22, 0, 2 * PI); g.fill(); g.strokeStyle = "#3A1A0A"; g.lineWidth = 2.4; g.stroke(); }
      actor(c, extra(55, { female: true, age: 70, hair: "#D2CEC6", hairStyle: "bun", outfit: "coat", top: "#6B5A7A" }), { x: 760, y: 1680, k: 3.0 }, kp([[0, ["stand", { view: -0.5, bow: 0.25, pitch: 0.5, armL: [40, 30, 0], frontL: 1 }]]], lt), kf([[0, "concern"], [0.4, ["gratitude", { lookY: 0.5, lookX: -0.4 }]]], lt), { dir: -1 });
      actor(c, ARI, { x: 400, y: 1700, k: 3.0 }, kp([[0, ["kneel", { view: 0.8, bow: 0.3, armR: [40, 20, 0], armL: [30, 30, 0], frontR: 1, handR: "hold", pitch: 0.5 }]], [0.4, ["kneel", { view: 0.8, bow: 0.15, armR: [62, 40, 0], frontR: 1, handR: "palm", pitch: -0.15 }]]], lt), kf([[0, "concern"], [0.35, ["warm", { lookX: 0.8, lookY: -0.4 }]]], lt));
    });
    c.grade = { sat: 1.0, vignette: 0.32 };
    return;
  }
  if (sh.i === 2) {
    // he makes a crying kid laugh: a pulled face, a peek-a-boo
    c.cam = { x: 0, y: 420, z: 1.7, r: 0 };
    warmBg("#E8C48A", "#B0804E");
    c.layer(1, () => {
      poly(g, [[-40, 1700], [1120, 1700], [1120, 1990], [-40, 1990]], "#9A7048");
      actor(c, extra(61, { age: 6, height: 108, headScale: 1.55, outfit: "tee", top: "#E0B33C", female: false, hairStyle: "messy", hair: "#3A2A20" }), { x: 680, y: 1720, k: 3.4 }, kp([[0, ["stand", { view: -0.3, pitch: -0.2 }]]], lt), kf([[0, ["grief", { tears: 0.5 }]], [0.3, ["laugh", { tears: 0.4 }]]], lt), { dir: -1 });
      actor(c, ARI, { x: 400, y: 1730, k: 3.4 }, kp([[0, ["kneel", { view: 0.55, armL: [60, 140, 0], armR: [60, 140, 0], abL: 10, abR: 10, twL: 40, twR: 40, frontL: 1, frontR: 1, handL: "open", handR: "open", pitch: 0.2 }]], [0.3, ["kneel", { view: 0.55, armL: [40, 30, 0], abL: 55, armR: [40, 30, 0], abR: 55, twL: -60, twR: -60, handL: "open", handR: "open", pitch: -0.1 }], E.back]], lt), kf([[0, "neutral"], [0.3, ["beam", { mOpen: 0.5 }]]], lt));
    });
    c.grade = { sat: 1.05, tint: [1.05, 1.0, 0.94], vignette: 0.3 };
    return;
  }
  // he sits beside an old man eating alone on a bench; the old man's face lifts
  c.cam = { x: 0, y: 360, z: kn([[0, 1.5], [1.25, 1.62]], u), r: 0 };
  c.layer(0.6, () => g.drawImage(cached("park", W, H, 1.0, (gg) => park(gg, 1)), 0, 0, W, H));
  c.layer(1, () => {
    painted(g, [[120, 1540], [960, 1540], [960, 1580], [120, 1580]], "#7A5A3A", { line: "#2A1A10", lw: 3, seed: 911, grad: 0.3 });
    painted(g, [[120, 1380], [960, 1380], [960, 1420], [120, 1420]], "#7A5A3A", { line: "#2A1A10", lw: 3, seed: 912, grad: 0.3 });
    for (const lx of [150, 900]) painted(g, [[lx, 1400], [lx + 24, 1400], [lx + 24, 1720], [lx, 1720]], "#4A3424", { line: "#2A1A10", lw: 2.4, seed: 913 + lx });
    actor(c, extra(66, { age: 80, height: 168, hair: "#E6E2DA", hairStyle: "balding", outfit: "cardigan", top: "#8A7A5A", beard: "#D8D4CC" }), { x: 380, y: 1760, k: 3.3 }, kp([[0, ["sitSlump", { view: 0.35, pitch: 0.5 }]], [0.5, ["sitSide", { view: 0.5, pitch: 0.0, turn: 0.35 }], E.inOut]], lt), kf([[0, ["exhaustion", { lookY: -0.6 }]], [0.6, ["gratitude", { lookX: 0.7 }]]], lt));
    actor(c, ARI, { x: 660, y: 1760, k: 3.3 }, kp([[0, ["sitFront", { view: -0.35, pitch: 0.1 }]]], lt), ["warm", { lookX: -0.7 }]);
  });
  c.grade = { sat: 1.05, tint: [1.05, 1.0, 0.94], vignette: 0.3 };
});

export const ACT4: Scene[] = [s26, s27, s28, s29, s30, s31];
void [walk, ARI_TEEN, ARI_SHIRT, DAD_B, NOOR, BACK_SOFT, desk, shaft];
