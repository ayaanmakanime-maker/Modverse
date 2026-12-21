/**
 * Flat chibi character rig (about 3.2 heads tall). Each character is a set of flat, ink-outlined 2D shapes
 * (legs, torso, sleeves, hands, neck, head, hair) posed by joint angles or a wrist target (two-bone IK), with
 * a face built from simple marks (almond eyes with highlights, bar brows, angled nose, hatched blush).
 * Local units: the ground point between the feet is (0, 0); the head is about 210 units wide.
 */
import { type G, type P, INK, ST, ink, fill, inside, line, smooth, poly, rr, ell, tube, blush, shadeOf, lighter, glow } from "../draw/flat";

/* ---------- tiny affine kit (for drawing and for probing joint positions) ---------- */
export type M = [number, number, number, number, number, number]; // a b c d e f (canvas order)
const I: M = [1, 0, 0, 1, 0, 0];
const mul = (A: M, B: M): M => [A[0] * B[0] + A[2] * B[1], A[1] * B[0] + A[3] * B[1], A[0] * B[2] + A[2] * B[3], A[1] * B[2] + A[3] * B[3], A[0] * B[4] + A[2] * B[5] + A[4], A[1] * B[4] + A[3] * B[5] + A[5]];
const Tr = (x: number, y: number): M => [1, 0, 0, 1, x, y];
const Ro = (deg: number): M => {
  const a = (deg * Math.PI) / 180, c = Math.cos(a), s = Math.sin(a);
  return [c, s, -s, c, 0, 0];
};
const Sc = (x: number, y: number): M => [x, 0, 0, y, 0, 0];
export const ap = (A: M, p: P): P => [A[0] * p[0] + A[2] * p[1] + A[4], A[1] * p[0] + A[3] * p[1] + A[5]];
const inv = (A: M): M => {
  const det = A[0] * A[3] - A[1] * A[2];
  return [A[3] / det, -A[1] / det, -A[2] / det, A[0] / det, (A[2] * A[5] - A[3] * A[4]) / det, (A[1] * A[4] - A[0] * A[5]) / det];
};
function withM(g: G, A: M, fn: () => void) {
  g.save();
  g.transform(A[0], A[1], A[2], A[3], A[4], A[5]);
  fn();
  g.restore();
}

/* ---------- types ---------- */
export type Hand = "rest" | "open" | "fist" | "point" | "grip" | "none";
export type Arm = {
  a?: number; // shoulder angle from straight down (deg, + = outward)
  b?: number; // elbow bend (deg, + = forearm swings inward / up)
  to?: P; // wrist target in upper-body coordinates (overrides a/b)
  elbow?: "down" | "out" | "in"; // IK elbow preference (default down, then outward)
  hand?: Hand;
  top?: boolean; // draw after the head (hand in front of the face)
  prop?: (g: G, lw: number, ang: number) => void; // drawn in hand space (origin at the wrist, +x toward the fingers), before the fingers
};
export type Eyes = "open" | "half" | "closed" | "happy" | "wide" | "sad" | "down";
export type Brows = "neutral" | "sad" | "up" | "angry" | "worried" | "soft";
export type Mouth = "smile" | "grin" | "frown" | "flat" | "o" | "talk" | "laugh" | "wobble" | "smirk" | "open";
export type Face = { eyes?: Eyes; look?: P; brows?: Brows; mouth?: Mouth; open?: number; tears?: number; blush?: number; blink?: number; wink?: boolean; well?: number };
export type Pose = {
  x: number; y: number; s: number; flip?: boolean;
  lean?: number; bob?: number;
  tilt?: number; turn?: number; nod?: number;
  armL?: Arm; armR?: Arm; // L = viewer-left
  legs?: "stand" | "sit" | "apart" | "none";
  face?: Face;
  light?: 1 | -1; // -1: light from the right, shade on the viewer-left (the reference's usual set-up)
  phone?: { side: -1 | 1; kind: "mobile" | "handset"; color?: string; screen?: string };
  hideBody?: boolean; // head and neck only (used behind car doors, phone screens)
};
export type Design = {
  name: string;
  skin: string; hair: string; hairHi: string; brow: string;
  hairStyle: "curly" | "bald" | "parted" | "beanie";
  outfit: "jacket" | "cardigan" | "hoodie" | "overalls";
  top: string; top2: string; trim: string; pants: string; shoes: string; sole: string;
  glasses?: boolean; moustache?: string; freckles?: boolean; wrinkles?: boolean; beanie?: string; beanie2?: string;
};

/* ---------- skeleton ---------- */
const HIP_Y = -232, NECK_P = -492, HEAD_C = -598;
const SHO: P = [92, -450];
const L1 = 112, L2 = 104;
const SIT_DY = 98;
export const RIG = { HIP_Y, NECK_P, HEAD_C, SHO, L1, L2, SIT_DY };

const rad = (d: number) => (d * Math.PI) / 180;
const dir = (aDeg: number, sg: number): P => [sg * Math.sin(rad(aDeg)), Math.cos(rad(aDeg))];

export type Probe = { head: P; neck: P; wristL: P; wristR: P; handset?: P; phone?: P; ub: M; hd: M; base: M };

function armJoints(arm: Arm, sg: number): { S: P; E: P; Wr: P } {
  const S: P = [sg * SHO[0], SHO[1]];
  if (arm.to) {
    const T = arm.to;
    let dx = T[0] - S[0], dy = T[1] - S[1];
    let d = Math.hypot(dx, dy);
    const dc = Math.max(Math.abs(L1 - L2) + 1, Math.min(L1 + L2 - 0.5, d));
    dx /= d || 1; dy /= d || 1;
    d = dc;
    const th = Math.acos(Math.max(-1, Math.min(1, (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d))));
    const cand = [th, -th].map((a): P => {
      const c = Math.cos(a), s = Math.sin(a);
      return [S[0] + L1 * (dx * c - dy * s), S[1] + L1 * (dx * s + dy * c)];
    });
    const pref = arm.elbow ?? "down";
    const score = (p: P) => (pref === "down" ? p[1] + sg * p[0] * 0.2 : pref === "out" ? sg * p[0] + p[1] * 0.1 : -sg * p[0] + p[1] * 0.1);
    const E = cand.sort((p, q) => score(q) - score(p))[0];
    const Wr: P = [S[0] + dx * d, S[1] + dy * d];
    return { S, E, Wr };
  }
  const a = arm.a ?? 8, b = arm.b ?? 6;
  const u = dir(a, sg), f = dir(a - b, sg);
  const E: P = [S[0] + u[0] * L1, S[1] + u[1] * L1];
  return { S, E, Wr: [E[0] + f[0] * L2, E[1] + f[1] * L2] };
}

/* ---------- parts ---------- */
function hand(g: G, d: Design, kind: Hand, sg: number, lw: number) {
  // hand space: origin at the wrist, +x toward the fingertips; t = side of the thumb (+y or -y)
  const sk = d.skin, sh = shadeOf(d.skin, 0.28);
  const t = sg;
  if (kind === "none") return;
  if (kind === "fist" || kind === "point" || kind === "grip") {
    if (kind === "point") ink(g, () => tube(g, [[30, -8 * t], [50, -10 * t], [66, -11 * t]], 14, 12), sk, lw * 0.9);
    const palm = () => smooth(g, [[2, -16 * t], [22, -21 * t], [40, -15 * t], [44, 2 * t], [38, 17 * t], [18, 22 * t], [2, 15 * t]], true, 0.9);
    ink(g, palm, sk, lw);
    inside(g, palm, () => fill(g, () => ell(g, 18, 20 * t, 26, 8), sh));
    line(g, [[31, -12 * t], [36, 0]], lw * 0.5);
    line(g, [[22, -15 * t], [26, 0]], lw * 0.5);
    return;
  }
  if (kind === "open") {
    for (let i = 0; i < 4; i++) {
      const a = rad((-30 + i * 19) * t);
      ink(g, () => tube(g, [[28, -4 * t], [28 + Math.cos(a) * 30, -4 * t + Math.sin(a) * 30]], 13, 11), sk, lw * 0.8);
    }
    ink(g, () => tube(g, [[12, 10 * t], [22, 30 * t]], 14, 12), sk, lw * 0.8);
    ink(g, () => smooth(g, [[2, -14 * t], [24, -18 * t], [38, -8 * t], [36, 12 * t], [18, 18 * t], [2, 12 * t]], true, 0.9), sk, lw);
    return;
  }
  // rest: a rounded mitt with the thumb folded in and two finger creases at the tip
  const mitt = () => smooth(g, [[0, -15 * t], [22, -19 * t], [42, -14 * t], [50, -2 * t], [46, 12 * t], [32, 18 * t], [24, 24 * t], [12, 24 * t], [2, 15 * t]], true, 0.9);
  ink(g, mitt, sk, lw);
  inside(g, mitt, () => fill(g, () => ell(g, 22, -20 * t, 30, 8), sh));
  line(g, [[38, -7 * t], [47, -6 * t]], lw * 0.48);
  line(g, [[37, 4 * t], [46, 5 * t]], lw * 0.48);
  line(g, [[24, 18 * t], [30, 12 * t]], lw * 0.48);
}

function drawArm(g: G, d: Design, arm: Arm, sg: number, lw: number, light: number) {
  const { S, E, Wr } = armJoints(arm, sg);
  const u: P = [E[0] - S[0], E[1] - S[1]], f: P = [Wr[0] - E[0], Wr[1] - E[1]];
  const ang = Math.acos(Math.max(-1, Math.min(1, (u[0] * f[0] + u[1] * f[1]) / (Math.hypot(...u) * Math.hypot(...f)))));
  const sleeve = d.outfit === "overalls" ? d.top : d.top;
  const cuff = d.outfit === "jacket" ? d.trim : shadeOf(d.top, 0.16);
  const sh = shadeOf(sleeve, 0.3);
  const fl = Math.hypot(...f) || 1;
  const cuffA: P = [Wr[0] - (f[0] / fl) * 18, Wr[1] - (f[1] / fl) * 18];
  const drawSeg = (pts: P[], w0: number, w1: number) => {
    const b = () => tube(g, pts, w0, w1, false);
    fill(g, b, sleeve);
    inside(g, b, () => fill(g, () => tube(g, pts.map((p): P => [p[0] + light * -0.55 * w0, p[1]]), w0, w1, false), sh));
    ink(g, b, null, lw);
  };
  if (ang < rad(70)) {
    const m1: P = [(S[0] + E[0]) / 2, (S[1] + E[1]) / 2], m2: P = [(E[0] + Wr[0]) / 2, (E[1] + Wr[1]) / 2];
    drawSeg([S, m1, E, m2, cuffA], 70, 60);
    // elbow crease
    const n: P = [-(f[1] / fl), f[0] / fl];
    line(g, [[E[0] + n[0] * 14, E[1] + n[1] * 14], [E[0] + n[0] * 26 + (f[0] / fl) * 8, E[1] + n[1] * 26 + (f[1] / fl) * 8]], lw * 0.55);
  } else {
    drawSeg([S, [(S[0] + E[0]) / 2, (S[1] + E[1]) / 2], E], 70, 64);
    drawSeg([[E[0] - (f[0] / fl) * 20, E[1] - (f[1] / fl) * 20], cuffA], 62, 58);
  }
  ink(g, () => tube(g, [cuffA, [Wr[0] + (f[0] / fl) * 2, Wr[1] + (f[1] / fl) * 2]], 58, 56, false), cuff, lw);
  const A = Math.atan2(f[1], f[0]);
  g.save();
  g.translate(Wr[0], Wr[1]);
  g.rotate(A);
  if (arm.prop) arm.prop(g, lw, A);
  hand(g, d, arm.hand ?? "rest", sg * (Math.cos(A) < 0 ? -1 : 1), lw);
  g.restore();
}

function legs(g: G, d: Design, kind: Pose["legs"], lw: number, light: number) {
  if (kind === "none") return;
  const sh = shadeOf(d.pants, 0.3);
  if (kind === "sit") {
    const top = HIP_Y + SIT_DY;
    for (const sg of [-1, 1]) {
      const leg = () => smooth(g, [[sg * 6, top - 16], [sg * 104, top - 16], [sg * 108, top + 28], [sg * 96, -30], [sg * 24, -30], [sg * 12, top + 28]], true, 0.35);
      fill(g, leg, d.pants);
      if (sg === light * -1) inside(g, leg, () => fill(g, () => poly(g, [[sg * 120, top - 30], [sg * 70, top - 30], [sg * 76, 0], [sg * 120, 0]]), sh));
      ink(g, leg, null, lw);
      line(g, [[sg * 22, top + 34], [sg * 60, top + 42], [sg * 100, top + 34]], lw * 0.6);
    }
  } else {
    const sp = kind === "apart" ? 22 : 0;
    const pants = () => poly(g, [[-102, HIP_Y - 8], [-94 - sp * 0.5, -130], [-88 - sp, -28], [-16 - sp, -28], [-9, -140], [-5, -150], [0, -152], [5, -150], [9, -140], [16 + sp, -28], [88 + sp, -28], [94 + sp * 0.5, -130], [102, HIP_Y - 8]]);
    fill(g, pants, d.pants);
    inside(g, pants, () => fill(g, () => poly(g, [[light * 140, HIP_Y - 20], [light * 62, HIP_Y - 20], [light * 56, -150], [light * 64, 0], [light * 140, 0]]), sh));
    ink(g, pants, null, lw);
  }
  // shoes
  const sp = kind === "apart" ? 22 : 0;
  for (const sg of [-1, 1]) {
    const cx = sg * (52 + sp * 0.8);
    const shoe = () => smooth(g, [[cx - 46, -2], [cx - 44, -22], [cx - 20, -38], [cx + 20, -38], [cx + 44, -22], [cx + 46, -2]], true, 0.5);
    ink(g, shoe, d.shoes, lw);
    ink(g, () => rr(g, cx - 48, -12, 96, 14, 6), d.sole, lw * 0.8);
  }
}

function torsoPath(g: G) {
  smooth(g, [[-38, -478], [-84, -472], [-104, -452], [-107, -404], [-108, -320], [-110, -248], [-60, -240], [0, -238], [60, -240], [110, -248], [108, -320], [107, -404], [104, -452], [84, -472], [38, -478], [0, -470]], true, 0.6);
}

function torso(g: G, d: Design, lw: number, light: number) {
  const T = () => torsoPath(g);
  const shadePts: P[] = [[light * 130, -500], [light * 64, -500], [light * 82, -380], [light * 58, -310], [light * 74, -220], [light * 130, -220]];
  if (d.outfit === "hoodie") {
    // hood bunched behind the neck
    ink(g, () => smooth(g, [[-96, -470], [-84, -512], [-40, -530], [40, -530], [84, -512], [96, -470], [40, -486], [-40, -486]], true, 0.8), shadeOf(d.top, 0.22), lw);
  }
  if (d.outfit === "jacket") {
    fill(g, T, d.top2); // tee
    inside(g, T, () => {
      line(g, [[-30, -470], [0, -452], [30, -470]], lw * 0.7);
      for (const sg of [-1, 1]) {
        const panel = () => poly(g, [[sg * 36, -480], [sg * 90, -480], [sg * 120, -440], [sg * 120, -200], [sg * 22, -200], [sg * 24, -300], [sg * 30, -400], [sg * 28, -440]]);
        fill(g, panel, d.top);
        if (sg === -light) inside(g, panel, () => fill(g, () => smooth(g, shadePts, true, 0.6), shadeOf(d.top, 0.3)));
        ink(g, panel, null, lw * 0.75);
        ink(g, () => poly(g, [[sg * 36, -480], [sg * 28, -440], [sg * 50, -414], [sg * 62, -470]]), shadeOf(d.top, 0.16), lw * 0.7);
        line(g, [[sg * 58, -316], [sg * 92, -320]], lw * 0.6);
      }
    });
  } else if (d.outfit === "cardigan") {
    fill(g, T, d.top);
    inside(g, T, () => {
      fill(g, () => smooth(g, shadePts, true, 0.6), shadeOf(d.top, 0.3));
      ink(g, () => poly(g, [[-36, -482], [0, -378], [36, -482]]), d.top2, lw * 0.7);
      for (const sg of [-1, 1]) ink(g, () => poly(g, [[0, -470], [sg * 38, -482], [sg * 30, -440]]), lighter(d.top2, 0.35), lw * 0.6);
      line(g, [[4, -378], [4, -210]], lw * 0.6);
      for (let i = 0; i < 4; i++) ink(g, () => ell(g, 18, -356 + i * 38, 7, 7), d.trim, lw * 0.5);
      line(g, [[-112, -262], [112, -262]], lw * 0.55);
      ink(g, () => rr(g, -86, -338, 46, 40, 6), null, lw * 0.5);
    });
  } else if (d.outfit === "hoodie") {
    fill(g, T, d.top);
    inside(g, T, () => {
      fill(g, () => smooth(g, shadePts, true, 0.6), shadeOf(d.top, 0.3));
      ink(g, () => smooth(g, [[-62, -336], [62, -336], [78, -262], [-78, -262]], true, 0.25), shadeOf(d.top, 0.12), lw * 0.65);
      line(g, [[-112, -262], [112, -262]], lw * 0.55);
      for (const sg of [-1, 1]) {
        line(g, [[sg * 22, -468], [sg * 24, -420], [sg * 26, -392]], lw * 0.55, d.top2);
        ink(g, () => rr(g, sg * 26 - 5, -394, 10, 18, 4), d.top2, lw * 0.45);
      }
    });
  } else {
    // overalls (boiler suit)
    fill(g, T, d.top);
    inside(g, T, () => {
      fill(g, () => smooth(g, shadePts, true, 0.6), shadeOf(d.top, 0.3));
      line(g, [[0, -470], [0, -214]], lw * 0.6);
      ink(g, () => rr(g, -84, -420, 52, 50, 6), shadeOf(d.top, 0.1), lw * 0.6);
      ink(g, () => rr(g, -76, -444, 6, 34, 3), d.trim, lw * 0.4);
      ink(g, () => rr(g, 34, -416, 56, 22, 5), "#f4efe2", lw * 0.5);
      for (const sg of [-1, 1]) ink(g, () => poly(g, [[0, -472], [sg * 44, -482], [sg * 30, -446]]), shadeOf(d.top, 0.12), lw * 0.6);
      line(g, [[-112, -264], [112, -264]], lw * 0.6, shadeOf(d.top, 0.45));
    });
  }
  ink(g, T, null, lw);
}

/* ---------- face ---------- */
const FACE: P[] = [[0, -108], [62, -101], [98, -64], [106, -6], [99, 46], [72, 88], [32, 107], [0, 110], [-32, 107], [-72, 88], [-99, 46], [-106, -6], [-98, -64], [-62, -101]];
const facePath = (g: G) => smooth(g, FACE, true, 1);

function eye(g: G, d: Design, cx: number, cy: number, sg: number, f: Face, lw: number) {
  const e = f.eyes ?? "open";
  const blink = (f.blink ?? 0) > 0.5;
  const kind: Eyes = blink ? "closed" : f.wink && sg > 0 ? "happy" : e;
  if (kind === "closed" || kind === "happy") {
    const b = kind === "happy" ? -10 : 8;
    line(g, [[cx - sg * 20, cy + 2], [cx + sg * 1, cy + 2 + b], [cx + sg * 22, cy - 1]], lw * 1.2);
    if (kind === "closed") line(g, [[cx + sg * 22, cy - 1], [cx + sg * 29, cy - 6]], lw * 0.9);
    return;
  }
  const wide = kind === "wide";
  const rx = wide ? 24 : 23, ry = wide ? 23 : 19.5;
  const scl = () => ell(g, cx + sg * 1.5, cy + 1, rx, ry);
  fill(g, scl, "#fbf3e3");
  const look = f.look ?? [0, 0];
  const down = kind === "down" ? 5 : kind === "sad" ? 3 : 0;
  const ir = wide ? 11.5 : 15.5;
  const ix = cx + look[0] * 7, iy = cy + 3 + look[1] * 4 + down;
  inside(g, scl, () => {
    fill(g, () => ell(g, ix, iy, ir, ir * 1.04), "#1d1a36");
    fill(g, () => ell(g, ix, iy + ir * 0.42, ir * 0.78, ir * 0.42), "#33407c");
    fill(g, () => ell(g, ix + ir * 0.34, iy - ir * 0.36, ir * 0.36, ir * 0.36), "#ffffff");
    fill(g, () => ell(g, ix - ir * 0.36, iy + ir * 0.4, ir * 0.15, ir * 0.15), "#8fd3ff");
    if (kind === "half" || kind === "sad" || kind === "down") {
      const drop = kind === "half" ? 9 : kind === "down" ? 12 : 5;
      const slant = kind === "sad" ? 6 : 0;
      fill(g, () => poly(g, [[cx - 40, cy - 40], [cx + 40, cy - 40], [cx + 40, cy - ry + drop + sg * slant], [cx - 40, cy - ry + drop - sg * slant]]), d.skin);
    }
    if ((f.well ?? 0) > 0) fill(g, () => ell(g, cx + sg * 1.5, cy + ry - 2, rx * 0.9, 6 * (f.well ?? 0)), "rgba(130,205,250,0.85)");
  });
  // upper lid with an outer flick, short lower lash
  const drop = kind === "half" ? 9 : kind === "down" ? 12 : kind === "sad" ? 5 : 0;
  const slant = kind === "sad" ? 6 : 0;
  const top = cy - ry + 1 + drop;
  line(g, [[cx - sg * 21, cy - 3 + drop * 0.6 - sg * slant * 0.6], [cx - sg * 6, top - sg * slant * 0.3], [cx + sg * 12, top + 1 + sg * slant * 0.4], [cx + sg * 24, cy - 6 + drop * 0.5 + sg * slant]], lw * 1.25);
  if (!wide) line(g, [[cx + sg * 23, cy - 6 + drop * 0.5 + sg * slant], [cx + sg * 31, cy - 12 + drop * 0.5 + sg * slant]], lw * 0.95);
  line(g, [[cx - sg * 6, cy + ry + 1], [cx + sg * 8, cy + ry]], lw * 0.5);
}

function brow(g: G, d: Design, cx: number, sg: number, kind: Brows, lw: number, lift = 0) {
  const y = -34 - lift;
  const shapes: Record<Brows, P[]> = {
    neutral: [[cx - sg * 21, y + 6], [cx, y], [cx + sg * 22, y + 5]],
    soft: [[cx - sg * 21, y + 4], [cx, y], [cx + sg * 22, y + 6]],
    sad: [[cx - sg * 21, y - 6], [cx, y + 1], [cx + sg * 22, y + 10]],
    worried: [[cx - sg * 22, y - 9], [cx - sg * 6, y - 4], [cx + sg * 22, y + 8]],
    up: [[cx - sg * 21, y - 6], [cx, y - 14], [cx + sg * 22, y - 7]],
    angry: [[cx - sg * 21, y + 10], [cx, y + 4], [cx + sg * 22, y - 3]],
  };
  const pts = shapes[kind];
  if (d.wrinkles) {
    line(g, pts, lw * 2.3, INK);
    line(g, pts, lw * 1.2, d.brow);
  } else line(g, pts, lw * 1.45, d.brow);
}

function mouth(g: G, d: Design, mx: number, my: number, f: Face, lw: number) {
  const m = f.mouth ?? "smile";
  const o = f.open ?? 0;
  const dark = "#5b1f2e", tongue = "#e0707a";
  if (m === "talk" || m === "open" || m === "o") {
    const h = m === "o" ? 10 + o * 6 : 5 + o * 17;
    const w = m === "o" ? 9 + o * 3 : 17 - o * 3;
    if (h < 6.5 && m === "talk") {
      line(g, [[mx - 14, my], [mx, my + 3], [mx + 14, my]], lw * 0.85);
      return;
    }
    const b = () => smooth(g, [[mx - w, my - h * 0.3], [mx, my - h * 0.55], [mx + w, my - h * 0.3], [mx + w * 0.8, my + h * 0.5], [mx, my + h * 0.72], [mx - w * 0.8, my + h * 0.5]], true, 0.8);
    ink(g, b, dark, lw * 0.8);
    inside(g, b, () => fill(g, () => ell(g, mx, my + h * 0.7, w * 0.8, h * 0.45), tongue));
    return;
  }
  if (m === "grin" || m === "laugh") {
    const w = m === "laugh" ? 30 : 24, h = m === "laugh" ? 30 + o * 6 : 17;
    const b = () => smooth(g, [[mx - w, my - 4], [mx, my - 1], [mx + w, my - 4], [mx + w * 0.6, my + h * 0.65], [mx, my + h], [mx - w * 0.6, my + h * 0.65]], true, 0.7);
    ink(g, b, dark, lw * 0.85);
    inside(g, b, () => {
      fill(g, () => rr(g, mx - w, my - 10, w * 2, 12, 3), "#fffaf0");
      fill(g, () => ell(g, mx, my + h * 0.95, w * 0.62, h * 0.38), tongue);
    });
    ink(g, b, null, lw * 0.85);
    return;
  }
  const shapes: Record<string, P[]> = {
    smile: [[mx - 17, my - 3], [mx, my + 8], [mx + 17, my - 3]],
    smirk: [[mx - 14, my + 2], [mx + 4, my + 5], [mx + 18, my - 5]],
    frown: [[mx - 16, my + 6], [mx, my - 5], [mx + 16, my + 6]],
    flat: [[mx - 12, my + 1], [mx + 12, my]],
    wobble: [[mx - 18, my + 6], [mx - 8, my - 2], [mx, my + 2], [mx + 8, my - 2], [mx + 18, my + 6]],
  };
  line(g, shapes[m] ?? shapes.smile, lw * 0.9);
}

function hairFront(g: G, d: Design, lw: number, fx: number) {
  const hx = fx * 0.4;
  if (d.hairStyle === "curly") {
    const pts: P[] = [];
    const N = 12;
    for (let i = 0; i <= N; i++) {
      const th = rad(168 + (204 * i) / N);
      const r = i % 2 === 0 ? 1.0 : 1.1;
      pts.push([hx + Math.cos(th) * 116 * r, -22 + Math.sin(th) * 104 * r]);
    }
    const fringe: P[] = [[106 + hx, 10], [96 + hx, -22], [74 + hx, -40], [56 + hx, -26], [36 + hx, -48], [16 + hx, -30], [-6 + hx, -52], [-28 + hx, -34], [-50 + hx, -54], [-72 + hx, -38], [-94 + hx, -22], [-108 + hx, 8]];
    const b = () => smooth(g, [...pts, ...fringe], true, 0.9);
    ink(g, b, d.hair, lw);
    inside(g, b, () => {
      fill(g, () => smooth(g, [[-140, -20], [-90, -40], [-60, -110], [-140, -140]], true, 0.8), shadeOf(d.hair, 0.25));
      g.strokeStyle = d.hairHi;
      g.lineWidth = lw * 0.7;
      g.lineCap = "round";
      for (const [x, y, r] of [[-40, -92, 14], [10, -106, 13], [58, -88, 13], [86, -54, 10], [-80, -62, 11], [24, -70, 10], [-14, -74, 10]] as [number, number, number][]) {
        g.beginPath();
        g.arc(x + hx, y, r, rad(200), rad(330));
        g.stroke();
      }
    });
  } else if (d.hairStyle === "bald") {
    for (const sg of [-1, 1]) {
      const b = () => smooth(g, [[sg * 98, -58], [sg * 116, -40], [sg * 118, -10], [sg * 110, 16], [sg * 98, 8], [sg * 94, -18], [sg * 90, -44]], true, 0.8);
      ink(g, b, d.hair, lw * 0.9);
      line(g, [[sg * 106, -38], [sg * 110, -16]], lw * 0.5, d.hairHi);
    }
    line(g, [[30 + hx, -94], [58 + hx, -84], [76 + hx, -66]], lw * 1.1, lighter(d.skin, 0.45));
  } else if (d.hairStyle === "parted") {
    const outer: P[] = [];
    for (let i = 0; i <= 10; i++) {
      const th = rad(172 + (196 * i) / 10);
      outer.push([hx + Math.cos(th) * 112, -20 + Math.sin(th) * 100]);
    }
    const b = () => smooth(g, [...outer, [104 + hx, 4], [92 + hx, -40], [52 + hx, -60], [-14 + hx, -66], [-34 + hx, -56], [-64 + hx, -40], [-96 + hx, -18], [-108 + hx, 8]], true, 0.9);
    ink(g, b, d.hair, lw);
    inside(g, b, () => {
      line(g, [[-30 + hx, -118], [-18 + hx, -70]], lw * 0.6);
      line(g, [[10 + hx, -112], [50 + hx, -96], [76 + hx, -70]], lw * 0.8, d.hairHi);
    });
  }
}

function beanie(g: G, d: Design, lw: number, fx: number) {
  const hx = fx * 0.4;
  // hair tufts under the band
  for (const sg of [-1, 1]) ink(g, () => smooth(g, [[sg * 112 + hx, -44], [sg * 116 + hx, -12], [sg * 104 + hx, 10], [sg * 96 + hx, -8], [sg * 88 + hx, -40]], true, 0.8), d.hair, lw * 0.8);
  ink(g, () => smooth(g, [[-40 + hx, -46], [-30 + hx, -18], [-14 + hx, -34], [2 + hx, -14], [14 + hx, -36], [30 + hx, -22], [40 + hx, -46]], true, 0.7), d.hair, lw * 0.8);
  const dome: P[] = [];
  for (let i = 0; i <= 10; i++) {
    const th = rad(180 + (180 * i) / 10);
    dome.push([hx + Math.cos(th) * 114, -48 + Math.sin(th) * 92]);
  }
  const bd = () => smooth(g, dome, true, 0.9);
  ink(g, bd, d.beanie!, lw);
  inside(g, bd, () => {
    fill(g, () => smooth(g, [[-140, -40], [-80, -60], [-50, -150], [-140, -160]], true, 0.8), shadeOf(d.beanie!, 0.25));
    for (let i = -3; i <= 3; i++) line(g, [[hx + i * 26, -58], [hx + i * 20, -120]], lw * 0.45, shadeOf(d.beanie!, 0.2));
  });
  const band = () => smooth(g, [[-118 + hx, -72], [0 + hx, -84], [118 + hx, -72], [120 + hx, -38], [0 + hx, -48], [-120 + hx, -38]], true, 0.45);
  ink(g, band, d.beanie2!, lw);
  inside(g, band, () => {
    for (let i = -8; i <= 8; i++) line(g, [[hx + i * 14, -78], [hx + i * 14, -42]], lw * 0.4, shadeOf(d.beanie2!, 0.22));
  });
  const pom: P[] = [];
  for (let i = 0; i < 18; i++) {
    const th = rad((360 * i) / 18), r = i % 2 ? 25 : 29;
    pom.push([hx + Math.cos(th) * r, -146 + Math.sin(th) * r]);
  }
  ink(g, () => smooth(g, pom, true, 0.9), d.beanie2!, lw * 0.9);
}

function head(g: G, d: Design, p: Pose, lw: number, light: number) {
  const f = p.face ?? {};
  const turn = p.turn ?? 0;
  const fx = turn * 26;
  // ears (behind the face)
  for (const sg of [-1, 1]) {
    const vis = Math.max(0, 1 - Math.max(0, sg * turn) * 1.3);
    if (vis <= 0.05) continue;
    const ex = sg * (100 - Math.max(0, -sg * turn) * 6);
    ink(g, () => ell(g, ex, 16, 22 * vis, 27), d.skin, lw);
    line(g, [[ex - sg * 4 * vis, 4], [ex + sg * 6 * vis, 14], [ex - sg * 2 * vis, 26]], lw * 0.5);
  }
  if (d.hairStyle === "beanie" || d.hairStyle === "parted" || d.hairStyle === "curly") {
    // back of the hair peeking around the head
    const back = () => ell(g, fx * 0.3, -26, 112, 96);
    if (d.hairStyle !== "beanie") ink(g, back, d.hair, lw);
  }
  const sh = shadeOf(d.skin, 0.3);
  const shadePts: P[] = light < 0
    ? [[-150, -140], [-60, -120], [-92 + fx, -40], [-86 + fx, 34], [-44 + fx, 92], [26, 140], [-150, 150]]
    : [[150, -140], [60, -120], [92 + fx, -40], [86 + fx, 34], [44 + fx, 92], [-26, 140], [150, 150]];
  fill(g, () => facePath(g), d.skin);
  inside(g, () => facePath(g), () => {
    fill(g, () => smooth(g, shadePts, true, 0.7), sh);
    if (d.wrinkles) {
      line(g, [[-30 + fx, -66], [0 + fx, -72], [30 + fx, -66]], lw * 0.45, sh);
      line(g, [[-22 + fx, -55], [22 + fx, -55]], lw * 0.45, sh);
      for (const sg of [-1, 1]) line(g, [[sg * 30 + fx, 48], [sg * 38 + fx, 70], [sg * 34 + fx, 84]], lw * 0.45, sh);
    }
  });
  ink(g, () => facePath(g), null, lw);
  // features
  const ey = 8;
  for (const sg of [-1, 1]) {
    const cx = sg * 44 + fx;
    eye(g, d, cx, ey, sg, f, lw);
    brow(g, d, cx, sg, f.brows ?? "neutral", lw);
  }
  blush(g, -60 + fx * 0.9, 46, 1, f.blush ?? 1);
  blush(g, 60 + fx * 1.1, 46, 1, f.blush ?? 1);
  if (d.freckles) for (const sg of [-1, 1]) for (const [a, b] of [[-14, -16], [4, -20], [16, -12], [-4, -8]]) fill(g, () => ell(g, sg * 60 + fx + a, 40 + b + 18, 2.6, 2.6), shadeOf(d.skin, 0.45));
  line(g, [[fx + 7, 24], [fx - 3, 41], [fx + 8, 44]], lw * 0.8);
  const my = d.moustache ? 80 : 70;
  mouth(g, d, fx + 2, my, f, lw);
  if (d.moustache) {
    const b = () => smooth(g, [[fx - 40, 64], [fx - 24, 48], [fx, 54], [fx + 24, 48], [fx + 40, 64], [fx + 24, 70], [fx, 64], [fx - 24, 70]], true, 0.8);
    ink(g, b, d.moustache, lw * 0.85);
    line(g, [[fx - 18, 56], [fx - 8, 60]], lw * 0.4, lighter(d.moustache, 0.4));
  }
  // tears
  const tr = f.tears ?? 0;
  if (tr > 0) {
    for (const sg of [-1, 1]) {
      const cx = sg * 44 + fx;
      const len = 16 + tr * 70;
      const b = () => smooth(g, [[cx + sg * 10, ey + 18], [cx + sg * 17, ey + 18], [cx + sg * 18, ey + 18 + len], [cx + sg * 13, ey + 24 + len], [cx + sg * 8, ey + 18 + len]], true, 0.8);
      ink(g, b, "#86cdf3", lw * 0.45);
      line(g, [[cx + sg * 12, ey + 24], [cx + sg * 12, ey + 14 + len * 0.6]], lw * 0.4, "#e6f6ff");
    }
  }
  hairFront(g, d, lw, fx);
  if (d.glasses) {
    for (const sg of [-1, 1]) {
      const cx = sg * 44 + fx;
      const lens = () => rr(g, cx - 32, ey - 25, 64, 50, 16);
      fill(g, lens, "rgba(255,255,255,0.13)");
      inside(g, lens, () => line(g, [[cx - 6, ey - 30], [cx + 24, ey + 4]], lw * 0.9, "rgba(255,255,255,0.45)", false));
      ink(g, lens, null, lw * 0.85);
      line(g, [[sg * 76 + fx, ey - 8], [sg * 104, ey - 2]], lw * 0.75);
    }
    line(g, [[-12 + fx, ey - 8], [fx, ey - 14], [12 + fx, ey - 8]], lw * 0.75);
  }
  if (d.hairStyle === "beanie") beanie(g, d, lw, fx);
}

function phoneAtEar(g: G, d: Design, ph: NonNullable<Pose["phone"]>, lw: number) {
  const sg = ph.side;
  if (ph.kind === "mobile") {
    g.save();
    g.translate(sg * 104, 34);
    g.rotate(rad(sg * -14));
    ink(g, () => rr(g, -24, -58, 48, 112, 12), ph.color ?? "#2b2f4a", lw * 0.9);
    g.restore();
    // hand wrapped around the phone
    const b = () => smooth(g, [[sg * 134, 44], [sg * 140, 100], [sg * 136, 150], [sg * 108, 152], [sg * 98, 110], [sg * 82, 86], [sg * 84, 56], [sg * 106, 38]], true, 0.9);
    ink(g, b, d.skin, lw);
    inside(g, b, () => fill(g, () => ell(g, sg * 140, 110, 16, 50), shadeOf(d.skin, 0.28)));
    for (const yy of [62, 78]) line(g, [[sg * 84, yy], [sg * 98, yy + 2]], lw * 0.5);
  } else {
    const col = ph.color ?? "#e9dcc0";
    // classic handset against the cheek: earpiece over the ear, mouthpiece by the mouth
    const bar = () => smooth(g, [[sg * 84, -12], [sg * 118, -8], [sg * 132, 30], [sg * 118, 86], [sg * 78, 122], [sg * 58, 108], [sg * 88, 78], [sg * 100, 34], [sg * 86, 16]], true, 0.85);
    ink(g, bar, col, lw);
    inside(g, bar, () => fill(g, () => poly(g, [[sg * 112, -30], [sg * 170, -30], [sg * 170, 160], [sg * 90, 160]]), shadeOf(col, 0.22)));
    ink(g, () => ell(g, sg * 100, 0, 30, 21, rad(sg * 15)), col, lw);
    ink(g, () => ell(g, sg * 70, 112, 28, 19, rad(sg * -38)), col, lw);
    const hb = () => smooth(g, [[sg * 140, 20], [sg * 148, 80], [sg * 140, 140], [sg * 112, 146], [sg * 104, 100], [sg * 92, 66], [sg * 100, 36], [sg * 120, 20]], true, 0.9);
    ink(g, hb, d.skin, lw);
    inside(g, hb, () => fill(g, () => ell(g, sg * 146, 100, 16, 60), shadeOf(d.skin, 0.28)));
    for (const yy of [46, 62]) line(g, [[sg * 94, yy], [sg * 106, yy + 2]], lw * 0.5);
  }
}

/** Draw a character; returns joint positions in the caller's coordinates (for cords, props, contact points). */
export function drawChar(g: G, d: Design, p: Pose): Probe {
  const s = p.s;
  const lw = 9 * Math.pow(s, -0.45);
  const light = p.light ?? -1;
  const base: M = mul(Tr(p.x, p.y), Sc(p.flip ? -s : s, s));
  const dy = p.legs === "sit" ? SIT_DY : 0;
  const ub: M = mul(base, mul(Tr(0, HIP_Y + dy), mul(Ro(p.lean ?? 0), Tr(0, -HIP_Y + (p.bob ?? 0)))));
  const hd: M = mul(ub, mul(Tr(0, NECK_P), mul(Ro(p.tilt ?? 0), Tr(0, HEAD_C - NECK_P + (p.nod ?? 0)))));
  const armL: Arm = { ...(p.armL ?? {}) }, armR: Arm = { ...(p.armR ?? {}) };
  // phone held to the ear: the wrist follows the head
  if (p.phone) {
    const sg = p.phone.side;
    const target = ap(mul(inv(ub), hd), p.phone.kind === "mobile" ? [sg * 124, 156] : [sg * 140, 148]);
    const a = sg < 0 ? armL : armR;
    a.to = target;
    a.hand = "none";
  }
  if (!p.hideBody) {
    withM(g, base, () => legs(g, d, p.legs ?? "stand", lw, light));
    withM(g, ub, () => {
      // neck
      ink(g, () => rr(g, -28, -520, 56, 72, 12), d.skin, lw);
      inside(g, () => rr(g, -28, -520, 56, 72, 12), () => fill(g, () => ell(g, 0, -512, 40, 20), shadeOf(d.skin, 0.32)));
      torso(g, d, lw, light);
      for (const [arm, sg] of [[armL, -1], [armR, 1]] as [Arm, number][]) if (!arm.top) drawArm(g, d, arm, sg, lw, light);
    });
  } else {
    withM(g, ub, () => ink(g, () => rr(g, -28, -520, 56, 72, 12), d.skin, lw));
  }
  withM(g, hd, () => head(g, d, p, lw, light));
  if (!p.hideBody) withM(g, ub, () => {
    for (const [arm, sg] of [[armL, -1], [armR, 1]] as [Arm, number][]) if (arm.top) drawArm(g, d, arm, sg, lw, light);
  });
  if (p.phone) withM(g, hd, () => phoneAtEar(g, d, p.phone!, lw));
  const jl = armJoints(armL, -1), jr = armJoints(armR, 1);
  const sg = p.phone?.side ?? 1;
  return {
    head: ap(hd, [0, 0]), neck: ap(ub, [0, NECK_P]), wristL: ap(ub, jl.Wr), wristR: ap(ub, jr.Wr),
    handset: p.phone?.kind === "handset" ? ap(hd, [sg * 62, 126]) : undefined,
    phone: p.phone ? ap(hd, [sg * 104, 34]) : undefined,
    ub, hd, base,
  };
}

/** Blinks: closed for one drawing (1/12 s) at irregular moments, about every 3 s. */
export function blinkAt(t: number, seed = 0): number {
  const k = Math.floor(t * 12);
  const period = 34 + Math.floor(((seed * 7919) % 13) + 0);
  const ph = (k + seed * 17) % period;
  return ph === 0 ? 1 : 0;
}
export function glowHeart(g: G, x: number, y: number, r: number, a = 1) {
  glow(g, x, y, r * 3.2, "#ffb347", 0.55 * a);
  glow(g, x, y, r * 1.5, "#ffd27a", 0.7 * a);
}
export { INK, ST };
