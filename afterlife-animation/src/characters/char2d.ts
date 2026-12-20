/**
 * 2D drawn character. A 2D bone rig (pelvis, spine, neck, head, two-segment arms and legs, 2-bone IK) places hand-drawn
 * parts: torso and clothing shapes, tapered limbs, hands (relaxed, open, fist, point, palm-up, hold, wave), shoes, and a
 * head drawn from a construction (the way an animator turns a head on a model sheet): its outline, eyes, brows, nose,
 * mouth, ears, hairline and faceted cel-shadow planes are all laid out for the current view, then inked as 2D shapes.
 * Views: 0 front, 0.5 three-quarter, 1 profile, 1.5 three-quarter back, 2 back (facing right; dir -1 mirrors).
 */
import { DS, Xf, shape, stroke, smooth, shadeOff, rimOff, shadeCol, mixCol, rgba, pathOf, type G, type Pt } from "../draw/brush";
import type { Face } from "./face";
import { NEUTRAL } from "./face";
import { clamp, hash, lerp, noise1 } from "../utilities/math";

const PI = Math.PI, D = PI / 180;

export type HairStyle = "messy" | "curly" | "short" | "bun" | "long" | "bald" | "balding" | "baby" | "wavy";
export type Outfit = "hoodie" | "tee" | "shirt" | "cardigan" | "jumper" | "jacket" | "suit" | "robe" | "onesie" | "coat";
export type Hand = "relax" | "open" | "fist" | "point" | "palm" | "hold" | "wave" | "flat";

export interface Spec {
  id: string;
  height: number; // cm
  headScale: number;
  build: number;
  hipW?: number;
  belly?: number;
  skin: string;
  hair: string;
  hairHi?: string;
  iris: string;
  lip?: string;
  hairStyle: HairStyle;
  hairVol?: number;
  outfit: Outfit;
  top: string;
  inner?: string;
  bottom: string;
  shoes: string;
  trim?: string;
  scarf?: string;
  tie?: string;
  glasses?: boolean;
  beard?: string;
  moustache?: string;
  age: number;
  seed: number;
  female?: boolean;
  eyeScale?: number;
  jaw?: number;
  breathRate?: number;
  stubble?: string; // tint of a shadow of beard
  lids?: number; // resting upper-lid height (heavy lids < 1)
}

export interface Pose2 {
  view: number;
  x: number; y: number; // pelvis offset from the standing position (cm)
  lean: number; // torso tilt in the picture plane (deg, + = clockwise)
  bow: number; // 0..1 bend forward
  neck: number; head: number; // tilts (deg)
  turn: number; // head view relative to the body
  pitch: number; // -1 up .. 1 down
  shL: number; shR: number; // shoulder raise (cm)
  armL: [number, number, number]; armR: [number, number, number]; // shoulder, elbow bend, wrist (deg)
  foreL: [number, number]; foreR: [number, number]; // foreshortening of upper arm / forearm (1 = none)
  handL: Hand; handR: Hand;
  frontL: number; frontR: number; // >0.5: arm drawn in front of the torso
  legL: [number, number, number]; legR: [number, number, number]; // hip flexion (forward), knee bend, ankle (deg)
  abL?: number; abR?: number; // arm abduction (outward from the side, deg)
  twL?: number; twR?: number; // elbow-bend direction: 0 forward, + inward across the body / down, - outward / up (deg)
  legAbL?: number; legAbR?: number; // leg abduction (deg)
  sit: number; // 0..1 seated (front view: thighs foreshortened towards us)
  root: number; // whole-body rotation (deg), e.g. lying down
}
export const REST2: Pose2 = {
  view: 0, x: 0, y: 0, lean: 0, bow: 0, neck: 0, head: 0, turn: 0, pitch: 0, shL: 0, shR: 0,
  armL: [5, 10, 0], armR: [5, 10, 0], foreL: [1, 1], foreR: [1, 1], handL: "relax", handR: "relax", frontL: 0, frontR: 0,
  legL: [2, 0, 0], legR: [2, 0, 0], sit: 0, root: 0, abL: 6, abR: 6, twL: 0, twR: 0, legAbL: 3, legAbR: 3,
};

export interface Opt {
  t: number; // time (breathing, flutter)
  dir?: number; // 1 facing right, -1 facing left
  dim?: number; // 0..1 darken towards the scene's shadow colour
  alpha?: number;
  sway?: number; // hair/cloth drag (cm, + = towards screen right)
  rim?: string | null; // rim-light colour
  rimW?: number;
  ink?: string;
  shadowTint?: string;
  flat?: string; // flat silhouette colour (paper cut-out)
  glow?: number; // warm light at the heart
  reflect?: (g: G, x: number, y: number, r: number) => void; // drawn inside the irises
  lineScale?: number;
  blink?: boolean;
  detail?: number; // 1 normal, >1 close-up extras
}

export interface Out {
  head: Pt; headR: number; // screen centre of the head (eye level) and px per head-unit
  chest: Pt; heart: Pt; pelvis: Pt;
  hand: { L: Pt; R: Pt; Lang: number; Rang: number };
  foot: { L: Pt; R: Pt };
  eyes: Pt;
  k: number;
}

// ------------------------------------------------------------------ helpers
const rot = (p: Pt, a: number): Pt => [p[0] * Math.cos(a) - p[1] * Math.sin(a), p[0] * Math.sin(a) + p[1] * Math.cos(a)];
const add = (a: Pt, b: Pt): Pt => [a[0] + b[0], a[1] + b[1]];
const sub = (a: Pt, b: Pt): Pt => [a[0] - b[0], a[1] - b[1]];
const mul = (a: Pt, k: number): Pt => [a[0] * k, a[1] * k];
const len = (a: Pt) => Math.hypot(a[0], a[1]);
const dirOf = (deg: number): Pt => [Math.sin(deg * D), Math.cos(deg * D)]; // 0 deg = straight down (screen y down)

/** Tapered limb outline through joints with per-joint half-widths. */
function limbPts(pts: Pt[], hw: number[]): Pt[] {
  const L: Pt[] = [], R: Pt[] = [];
  for (let i = 0; i < pts.length; i++) {
    const a = pts[Math.max(0, i - 1)], b = pts[Math.min(pts.length - 1, i + 1)];
    let n: Pt = [-(b[1] - a[1]), b[0] - a[0]];
    const l = len(n) || 1;
    n = [n[0] / l, n[1] / l];
    L.push(add(pts[i], mul(n, hw[i])));
    R.push(add(pts[i], mul(n, -hw[i])));
  }
  // rounded ends
  const end = pts[pts.length - 1], st = pts[0];
  const de = sub(end, pts[pts.length - 2]), ds = sub(st, pts[1]);
  const le = len(de) || 1, ls = len(ds) || 1;
  const tipE = add(end, mul(de, (hw[hw.length - 1] * 0.7) / le));
  const tipS = add(st, mul(ds, (hw[0] * 0.6) / ls));
  return [...L, tipE, ...R.reverse(), tipS];
}

export function mixPose2(a: Pose2, b: Pose2, t: number): Pose2 {
  const o = { ...a } as Pose2;
  for (const k of Object.keys(b) as (keyof Pose2)[]) {
    const va = a[k] as unknown, vb = b[k] as unknown;
    if (typeof va === "number" && typeof vb === "number") (o[k] as number) = va + (vb - va) * t;
    else if (Array.isArray(va) && Array.isArray(vb)) (o[k] as number[]) = (va as number[]).map((x, i) => x + ((vb as number[])[i] - x) * t);
    else (o[k] as unknown) = t < 0.5 ? va : vb;
  }
  return o;
}

// ------------------------------------------------------------------ head construction
// Head space: unit = head height (crown -0.5 .. chin +0.5), origin at eye level on the head's axis, y down.
// theta: around the head, 0 = front, + = towards the character's left (screen right in the front view).
function rxOf(y: number) {
  if (y < 0) return 0.36 * Math.pow(clamp(1 - Math.pow((-y - 0.02) / 0.52, 2), 0, 1), 0.5) + 0.02 * (y < -0.45 ? 0 : 1);
  if (y < 0.22) return 0.355 - 0.02 * y;
  const k = clamp((y - 0.22) / 0.29);
  return 0.351 * (1 - 0.7 * Math.pow(k, 1.3));
}
function rzOf(y: number, front: boolean) {
  if (front) {
    if (y < -0.05) return 0.39 * Math.pow(clamp(1 - Math.pow((-y - 0.05) / 0.47, 2), 0, 1), 0.45) + 0.01;
    if (y < 0.4) return 0.39;
    return 0.39 - 0.6 * Math.pow((y - 0.4), 1.2);
  }
  if (y < 0.05) return 0.44 * Math.pow(clamp(1 - Math.pow((-y + 0.05) / 0.55, 2), 0, 1), 0.5) + 0.01;
  return 0.44 * (1 - 0.75 * clamp((y - 0.05) / 0.4)) + 0.03;
}
type HeadCtx = { a: number; b: number; xf: Xf; jaw: number; young: number };
/** Construction point on the head surface (radius factor rf for features slightly in or out). */
function hp(h: HeadCtx, th: number, y: number, rf = 1, dz = 0): { p: Pt; depth: number; face: number } {
  const [rx, rz] = radii(h, y, Math.cos(th) >= 0);
  const X = rx * Math.sin(th) * rf;
  const Z = rz * Math.cos(th) * rf + dz;
  const ca = Math.cos(h.a), sa = Math.sin(h.a);
  const sx = X * ca + Z * sa;
  let depth = -X * sa + Z * ca;
  const cb = Math.cos(h.b), sb = Math.sin(h.b);
  const sy = y * cb + depth * sb * 0.6;
  depth = -y * sb + depth * cb;
  return { p: h.xf.p([sx, sy]), depth, face: Math.cos(th + h.a) };
}
// central profile (nose, lips, chin) as extra points on the front centre line: [y, extra z]
const PROFILE: [number, number][] = [[-0.1, 0.015], [-0.03, 0.005], [0.03, 0.025], [0.1, 0.055], [0.16, 0.085], [0.19, 0.09], [0.215, 0.055], [0.235, 0.03], [0.27, 0.03], [0.3, 0.035], [0.315, 0.02], [0.335, 0.035], [0.36, 0.03], [0.4, 0.0], [0.45, 0.018], [0.48, 0.0]];

/** Per-row silhouette of a point cloud (screen space): right edge top->bottom, then left edge bottom->top. */
function rowHull(pts: Pt[], rows: number, step = 2): Pt[] {
  let ymin = 1e9, ymax = -1e9;
  for (const p of pts) { ymin = Math.min(ymin, p[1]); ymax = Math.max(ymax, p[1]); }
  if (!(ymax > ymin)) return [];
  const ext: { min: Pt | null; max: Pt | null }[] = [];
  for (let r = 0; r <= rows; r++) ext.push({ min: null, max: null });
  for (const p of pts) {
    const e = ext[Math.round(((p[1] - ymin) / (ymax - ymin)) * rows)];
    if (!e.min || p[0] < e.min[0]) e.min = p;
    if (!e.max || p[0] > e.max[0]) e.max = p;
  }
  const filled = ext.filter((e) => e.min && e.max);
  const right = filled.map((e) => e.max!);
  const left = filled.map((e) => e.min!).reverse();
  const out = [...right, ...left];
  const ctrl: Pt[] = [];
  for (let i = 0; i < out.length; i += step) ctrl.push(out[i]);
  return ctrl;
}
const headLocal = (h: HeadCtx) => {
  const ca = Math.cos(h.a), sa = Math.sin(h.a), cb = Math.cos(h.b), sb = Math.sin(h.b);
  return (X: number, y: number, Z: number): [number, number, number] => {
    const sx = X * ca + Z * sa;
    const depth = -X * sa + Z * ca;
    return [sx, y * cb + depth * sb * 0.6, -y * sb + depth * cb];
  };
};
function radii(h: HeadCtx, y: number, front: boolean) {
  let rx = rxOf(y);
  const rz = rzOf(y, front);
  if (y > 0.2) rx *= 1 - (1 - h.jaw) * 0.25 * clamp((y - 0.2) / 0.3);
  if (h.young > 0) { rx *= 1 + 0.06 * h.young; if (y > 0.25) rx *= 1 + 0.25 * h.young * clamp((y - 0.25) / 0.25); }
  return [rx, rz];
}
function headOutline(h: HeadCtx): Pt[] {
  // the head's silhouette in this view: per-row extremes of a dense construction cloud plus the centre profile
  const local = headLocal(h);
  const pts: Pt[] = [];
  for (let j = 0; j <= 100; j++) {
    const y = -0.5 + j / 100;
    for (let i = 0; i < 48; i++) {
      const th = (i / 48) * 2 * PI;
      const [rx, rz] = radii(h, y, Math.cos(th) >= 0);
      const q = local(rx * Math.sin(th), y, rz * Math.cos(th));
      pts.push([q[0], q[1]]);
    }
  }
  for (let i = 0; i < PROFILE.length - 1; i++)
    for (let k = 0; k < 6; k++) {
      const y = lerp(PROFILE[i][0], PROFILE[i + 1][0], k / 6);
      const e = lerp(PROFILE[i][1], PROFILE[i + 1][1], k / 6) * (1 - 0.5 * h.young);
      const q = local(0, y, rzOf(y, true) + e);
      pts.push([q[0], q[1]]);
    }
  return rowHull(pts, 46, 2).map((p) => h.xf.p(p));
}

// ------------------------------------------------------------------ main
export function drawChar(g: G, sp: Spec, pose: Pose2, faceIn: Partial<Face>, place: { x: number; y: number; k: number }, o: Opt): Out {
  const dir = o.dir ?? 1;
  const s = sp.height / 176;
  const k = place.k;
  // canonical space: cm, facing right, y down, origin = ground point under the pelvis
  let X = new Xf(k * dir, 0, 0, k, place.x, place.y);
  if (pose.root) X = X.r(pose.root * D * dir);
  const P = pose;
  const sideA = P.view * PI / 2;
  const fr = Math.cos(sideA), sd = Math.sin(sideA);
  const frontZone = Math.abs(sd) < 0.45; // feet and clothing details read as front/back
  const young = clamp(1 - sp.age / 16);
  const breath = Math.sin(2 * PI * o.t * (sp.breathRate ?? 0.22) + sp.seed);
  const ink = o.ink ?? "#1B120F";
  const lw = 3.1 * (o.lineScale ?? 1) * clamp(k / 4.2, 0.55, 2.2);
  const dimCol = o.shadowTint ?? "#2B2433";
  const dk = o.dim ?? 0;
  const C = (c: string) => (o.flat ? o.flat : dk > 0 ? mixCol(c, dimCol, dk) : c);
  const SH = (c: string, kk = 0.7) => (o.flat ? o.flat : shadeCol(C(c), kk, dimCol, 0.3));
  const rimCol = o.flat ? null : o.rim ?? null;
  const sho = shadeOff(5.5 * clamp(k / 4.2, 0.6, 3)), rio = rimOff(1.4 * clamp(k / 4.2, 0.6, 3));
  const rimW = (o.rimW ?? 2.2) * clamp(k / 4.2, 0.6, 2.5);
  const lineOf = o.flat ? undefined : ink;
  const fill = (pts: Pt[], col: string, seed: number, extra?: (g: G, p: Pt[]) => void, opt: { round?: number; shade?: number; noRim?: boolean } = {}) =>
    shape(g, pts, {
      fill: C(col), line: lineOf, lw, seed: sp.seed * 100 + seed, round: opt.round ?? 1,
      shade: o.flat || opt.shade === 0 ? null : { col: SH(col, opt.shade ?? 0.72), off: sho },
      rim: rimCol && !opt.noRim ? { col: rimCol, off: rio, w: rimW } : null, extra,
    });
  const al = g.globalAlpha;
  if (o.alpha !== undefined) g.globalAlpha = al * o.alpha;

  // ---------------- skeleton
  const legLen = 94 * s;
  const sitDrop = P.sit * 0; // the pose's y carries the drop
  const pelvis: Pt = [P.x, -(legLen + 4 * s) + P.y + sitDrop];
  // the bow is a forward tilt of the spine in 3D; seen from the front it mostly shortens the torso
  const bowA = P.bow * 38 * D;
  const bowSide = (Math.atan2(Math.sin(bowA) * sd, Math.cos(bowA)) / D);
  const bowShort = Math.hypot(Math.sin(bowA) * sd, Math.cos(bowA));
  const spineA = (P.lean + bowSide) * D;
  const up: Pt = [Math.sin(spineA), -Math.cos(spineA)];
  const nrm: Pt = [Math.cos(spineA), Math.sin(spineA)];
  const torsoLen = 50 * s * (0.3 + 0.7 * bowShort) * (1 + 0.006 * breath);
  const T = (t: number, x: number): Pt => add(add(pelvis, mul(up, t * torsoLen)), mul(nrm, x));
  const chestTop = T(1, 0);
  // torso widths (half-width w, front depth df, back depth db) by level
  const bw = sp.build, hwF = sp.hipW ?? 1, bel = sp.belly ?? 1;
  const fem = sp.female ? 1 : 0;
  const lv = [
    { t: -0.14, w: 14.5 * hwF, df: 8, db: 10 },
    { t: 0.0, w: 16.2 * hwF * (1 + 0.05 * fem), df: 9, db: 11 + fem },
    { t: 0.26, w: (14.2 - 1.2 * fem) * (0.95 + 0.1 * (bel - 1)), df: 8.5 * bel, db: 8 },
    { t: 0.56, w: 16.6 * bw, df: 11.5 + 1.5 * fem, db: 10.5 },
    { t: 0.8, w: 17.6 * bw, df: 11.5, db: 11 },
    { t: 0.94, w: 19.2 * bw, df: 8.5, db: 9.5 },
    { t: 1.03, w: 6.2, df: 4.5, db: 4.5 },
  ];
  const edge = (l: (typeof lv)[number]) => {
    const w = l.w * s, df = l.df * s, db = l.db * s;
    const c = ((df - db) / 2) * sd;
    const e = Math.sqrt((w * fr) ** 2 + (((df + db) / 2) * sd) ** 2);
    return [c - e, c + e];
  };
  const torsoPts = (t0: number, t1: number): Pt[] => {
    const ls = lv.filter((l) => l.t >= t0 - 1e-6 && l.t <= t1 + 1e-6);
    const R: Pt[] = ls.map((l) => T(l.t, edge(l)[1]));
    const L: Pt[] = ls.map((l) => T(l.t, edge(l)[0])).reverse();
    return [...R, ...L];
  };
  // shoulders / hips (anatomical L = character's left)
  const shX = (side: number) => side * 17.2 * s * bw * fr + (side > 0 ? -1 : 1) * 1.5 * s * sd * (fr >= 0 ? 1 : -1);
  const depthOf = (side: number) => -side * sd; // L (side +1) is far when facing right
  const shoulder = (side: number) => add(T(0.9, shX(side)), [0, -(side > 0 ? P.shL : P.shR) * s - 0.4 * breath * s]);
  const hipJ = (side: number) => T(-0.04, side * 9.2 * s * hwF * fr + (side > 0 ? -1 : 1) * 1 * s * sd);

  // ---------------- legs
  type Leg = { hip: Pt; knee: Pt; ankle: Pt; foot: Pt; side: number; depth: number };
  const legs: Leg[] = [];
  // 3D limb directions (x forward, y down, z = character's left), projected for this view
  const proj = (v: number[]): Pt => [v[0] * sd + v[2] * fr, v[1]];
  const dep = (v: number[]) => v[0] * fr - v[2] * sd;
  const sag3 = (ang: number, abd: number, side: number) => [Math.sin(ang), Math.cos(ang) * Math.cos(abd), side * Math.cos(ang) * Math.sin(abd)];
  for (const side of [1, -1]) {
    const a = side > 0 ? P.legL : P.legR;
    const abd = ((side > 0 ? P.legAbL : P.legAbR) ?? 3) * D;
    const hip = hipJ(side);
    const th = 44 * s, sh = 46 * s;
    const tv = sag3(a[0] * D, abd, side), sv = sag3((a[0] - a[1]) * D, abd, side);
    const knee = add(hip, mul(proj(tv), th));
    const ankle = add(knee, mul(proj(sv), sh));
    const fa = (a[0] - a[1] + 90 + a[2]) * D;
    const foot = add(ankle, mul(proj([Math.sin(fa), Math.cos(fa), 0]), 12 * s));
    legs.push({ hip, knee, ankle, foot, side, depth: depthOf(side) + 0.6 * dep(tv) });
  }

  // ---------------- arms
  type Arm = { sh: Pt; el: Pt; wr: Pt; ang: number; side: number; depth: number; front: boolean; hand: Hand; wristA: number };
  const arms: Arm[] = [];
  for (const side of [1, -1]) {
    const a = side > 0 ? P.armL : P.armR;
    const fo = side > 0 ? P.foreL : P.foreR;
    const abd = ((side > 0 ? P.abL : P.abR) ?? 6) * D;
    const twist = ((side > 0 ? P.twL : P.twR) ?? 0) * D * side;
    const S0 = shoulder(side);
    // upper arm
    const u = sag3((a[0] + P.lean * 0.5) * D, abd, side);
    // elbow bends towards B: "forward" perpendicular to the upper arm, twisted about it
    let B0 = [1 - u[0] * u[0], -u[0] * u[1], -u[0] * u[2]];
    let bl = Math.hypot(B0[0], B0[1], B0[2]);
    if (bl < 0.15) { B0 = [0, -1, 0]; bl = 1; }
    B0 = B0.map((x) => x / bl);
    const ux = [u[1] * B0[2] - u[2] * B0[1], u[2] * B0[0] - u[0] * B0[2], u[0] * B0[1] - u[1] * B0[0]];
    const Bv = B0.map((x, i) => x * Math.cos(twist) + ux[i] * Math.sin(twist));
    const e = a[1] * D;
    const F = u.map((x, i) => x * Math.cos(e) + Bv[i] * Math.sin(e));
    const el = add(S0, mul(proj(u), 30 * s * fo[0]));
    const wr = add(el, mul(proj(F), 25 * s * fo[1]));
    const fv = sub(wr, el);
    const fa = Math.atan2(fv[0], fv[1]) / D;
    const front = (side > 0 ? P.frontL : P.frontR) > 0.5 || dep(F) * 25 + dep(u) * 12 > 9;
    arms.push({ sh: S0, el, wr, ang: fa, side, depth: depthOf(side), front, hand: side > 0 ? P.handL : P.handR, wristA: a[2] });
  }

  // ---------------- head placement
  const neckA = (P.lean + bowSide + P.neck + P.bow * 10 * Math.abs(sd)) * D;
  const neckTop = add(chestTop, mul([Math.sin(neckA), -Math.cos(neckA)], 6.3 * s * (1 - 0.35 * P.bow * Math.abs(fr))));
  const H = 23 * s * sp.headScale * (sp.age > 15 ? 1.07 : 1); // gentle stylisation: slightly large heads
  const headA = neckA + P.head * D;
  const vh = P.view + P.turn;
  const hMir = vh < 0 ? -1 : 1;
  // neck attaches under the skull, behind the jaw
  const attach = rot([-0.07 * Math.sin(Math.abs(vh) * PI / 2) * hMir * (Math.abs(vh) > 1 ? -1 : 1), 0.36], headA);
  const headC = sub(neckTop, mul(attach, H));
  const headXf = X.t(headC[0], headC[1]).r(headA).s(H * hMir, H);

  // ---------------- draw: far limbs, legs, torso, near limbs, head
  const sleeveCol = sp.outfit === "tee" ? sp.skin : sp.top;
  const robe = sp.outfit === "robe";
  const drawLeg = (L: Leg) => {
    if (robe) {
      // only the feet peek out of a robe
      fill(shoeShape(L, s, sd, fr, frontZone), sp.shoes, 30 + L.side);
      return;
    }
    const hw = [8.2 * s, 6.3 * s, 4.6 * s].map((v) => v * (sp.outfit === "onesie" ? 1.15 : 1) * (young > 0.6 ? 1.2 : 1));
    const knee = L.knee;
    const pts = limbPts([L.hip, knee, L.ankle], hw);
    fill(pts.map((p) => X.p(p)), sp.outfit === "onesie" ? sp.top : sp.bottom, 20 + L.side, (gg) => {
      // trouser crease
      if (o.flat) return;
      stroke(gg, [X.p(lerpPt(L.hip, knee, 0.3)), X.p(lerpPt(knee, L.ankle, 0.5))], { w: lw * 0.45, col: rgba(ink, 0.35), seed: 5 + L.side });
    });
    fill(shoeShape(L, s, sd, fr, frontZone).map((p) => p), sp.shoes, 30 + L.side);
  };
  const shoeShape = (L: Leg, s: number, sd: number, fr: number, fz: boolean): Pt[] => {
    const a = L.ankle;
    if (fz) {
      const w = 5 * s, hgt = 9.5 * s;
      const back = fr < 0 ? 0.85 : 1;
      return ([[-w * 0.8, -1.5 * s], [w * 0.8, -1.5 * s], [w * 1.05, hgt * 0.55], [w * 1.12 * back, hgt * 0.92], [w * 0.6, hgt * 1.04], [-w * 0.6, hgt * 1.04], [-w * 1.12 * back, hgt * 0.92], [-w * 1.05, hgt * 0.55]] as Pt[]).map((p) => X.p(add(a, p)));
    }
    const d = sub(L.foot, L.ankle);
    const ln = len(d) || 1;
    const u: Pt = [d[0] / ln, d[1] / ln], n: Pt = [u[1], -u[0]]; // u: heel->toe, n: up the leg
    const f = 0.75 + 0.25 * Math.abs(sd); // foreshortened in three-quarter views
    const P = (x: number, y: number): Pt => add(add(a, mul(u, x * s * f)), mul(n, y * s));
    return [P(-5, -9.5), P(-5.8, -4), P(-3.8, 1.5), P(3, 1.5), P(9, -3), P(16.5, -6), P(19.5, -8.6), P(17.5, -10.2), P(-4.2, -10.2)].map((p) => X.p(p));
  };
  const drawArm = (A: Arm) => {
    const loose = robe ? 1.45 : sp.outfit === "hoodie" || sp.outfit === "coat" ? 1.06 : 1;
    const hw = [5.1 * s * loose, 4.2 * s * loose, 3.5 * s * loose * (robe ? 1.5 : 1)];
    const pts = limbPts([A.sh, A.el, A.wr], hw);
    if (sp.outfit === "tee") {
      // short sleeve over a bare arm
      fill(limbPts([A.sh, A.el, A.wr], [4.6 * s, 3.9 * s, 3.1 * s]).map((p) => X.p(p)), sp.skin, 40 + A.side);
      fill(limbPts([A.sh, lerpPt(A.sh, A.el, 0.55)], [6 * s, 5.2 * s]).map((p) => X.p(p)), sp.top, 42 + A.side);
    } else {
      fill(pts.map((p) => X.p(p)), sleeveCol, 40 + A.side, (gg) => {
        if (o.flat) return;
        // sleeve folds at the elbow
        const e = X.p(A.el);
        stroke(gg, [add(e, [-6, -4]), add(e, [3, 2])], { w: lw * 0.5, col: rgba(ink, 0.45), seed: 9 + A.side });
      });
      if (sp.outfit === "hoodie" || sp.outfit === "jumper" || sp.outfit === "cardigan") {
        const c0 = lerpPt(A.el, A.wr, 0.84);
        fill(limbPts([c0, A.wr], [hw[2] * 1.05, hw[2]]).map((p) => X.p(p)), shadeCol(sleeveCol, 0.86), 44 + A.side, undefined, { shade: 0 });
      }
    }
    drawHand(A);
  };
  const handInfo: Out["hand"] = { L: [0, 0], R: [0, 0], Lang: 0, Rang: 0 };
  const drawHand = (A: Arm) => {
    const ang = A.ang + A.wristA;
    const mirror = Math.abs(fr) > 0.6 ? (fr >= 0 ? A.side : -A.side) : 1;
    const hx = X.t(A.wr[0], A.wr[1]).r(-ang * D).s(s * (young > 0.6 ? 1.15 : 1) * mirror, s);
    handShape(g, hx, A.hand, C(sp.skin), SH(sp.skin), lineOf, lw * 0.8, sp.seed + A.side, !!o.flat);
    if (A.side > 0) { handInfo.L = X.p(A.wr); handInfo.Lang = ang; } else { handInfo.R = X.p(A.wr); handInfo.Rang = ang; }
  };

  // back hair (long hair / bun behind the body)
  const face: Face = { ...NEUTRAL, ...faceIn };
  if (o.blink !== false) {
    const per = 3.2 + 1.6 * hash(sp.seed);
    const ph = (o.t + hash(sp.seed * 9) * per) % per;
    const bl = ph < 0.1 ? 1 - Math.abs(ph - 0.05) / 0.05 : 0;
    face.eyeL *= 1 - 0.97 * bl;
    face.eyeR *= 1 - 0.97 * bl;
  }
  if (dir < 0) face.lookX = -face.lookX;
  const hc: HeadCtx = { a: Math.abs(vh) * PI / 2, b: P.pitch * 0.38, xf: headXf, jaw: sp.jaw ?? 1, young };
  if (sp.hairStyle === "long") longHairBack(g, hc, sp, C, SH, lineOf, lw, o.sway ?? 0, o.t);

  const farArms = arms.filter((A) => A.depth < -0.2 && !A.front);
  const farLegs = legs.filter((L) => L.depth < -0.2);
  const nearLegs = legs.filter((L) => L.depth >= -0.2);
  farArms.forEach(drawArm);
  farLegs.forEach(drawLeg);
  nearLegs.forEach(drawLeg);
  // seated front view: knees towards us are drawn over the lower torso later
  // torso: trousers part then top
  if (!robe) fill(torsoPts(-0.14, 0.26).map((p) => X.p(p)), sp.outfit === "onesie" ? sp.top : sp.bottom, 1);
  const topT0 = sp.outfit === "shirt" || sp.outfit === "suit" ? 0.2 : sp.outfit === "hoodie" || sp.outfit === "coat" ? -0.1 : -0.02;
  if (robe) robeShape(g, X, pelvis, up, nrm, torsoLen, s, sp, fill, legs, o.sway ?? 0, o.t, fr, sd);
  const torso = torsoPts(robe ? 0.2 : topT0, 1.03).map((p) => X.p(p));
  fill(torso, sp.top, 2, (gg, path) => {
    if (o.flat) return;
    clothingDetail(gg, X, T, sp, fr, sd, lw, ink, s, o.sway ?? 0, frontZone, C, SH);
    void path;
  });
  // seated, front view: thighs come towards us over the lower torso
  if (!robe) legs.filter((L) => len(sub(L.knee, L.hip)) < 30 * s && L.knee[1] < L.hip[1] + 30 * s).forEach((L) => {
    fill(limbPts([L.hip, L.knee], [8.8 * s, 8.2 * s]).map((p) => X.p(p)), sp.bottom, 60 + L.side);
  });
  // neck
  if (sp.outfit === "hoodie") {
    // the hood, bunched behind the neck
    const C0 = -6.5 * s * sd, HW = 10.5 * s * Math.abs(fr) + 5.5 * s * sd;
    const hood: Pt[] = [T(0.88, C0 - HW), T(1.05, C0 - HW * 0.85), T(1.13, C0), T(1.05, C0 + HW * 0.85), T(0.88, C0 + HW), T(0.95, C0 + 0.35 * HW), T(0.95, C0 - 0.35 * HW)];
    fill(hood.map((p) => X.p(p)), sp.top, 89, undefined, { shade: 0.6, round: 0.8 });
  }
  const nb = T(0.97, 0);
  const neckPts = limbPts([nb, neckTop, sub(neckTop, mul(rot([0, 1], headA), 0.3 * H))], [5.1 * s * (sp.female ? 0.85 : 1), 4.7 * s * (sp.female ? 0.85 : 1), 4.4 * s]);
  // the neck disappears into the garment: clip its base along the neckline so no end-cap shows on the chest
  g.save();
  {
    const dip = sp.outfit === "shirt" || sp.outfit === "suit" ? 0.95 : 0.982;
    const nl: Pt[] = [T(1.03, -40 * s), T(1.02, -7 * s * Math.abs(fr) + 6 * s * sd), T(dip, 2 * s * sd), T(1.02, 7 * s * Math.abs(fr) + 6 * s * sd), T(1.03, 40 * s), T(4, 40 * s), T(4, -40 * s)];
    pathOf(g, nl.map((p) => X.p(p)));
    g.clip();
  }
  fill(neckPts.map((p) => X.p(p)), sp.skin, 3, (gg) => {
    if (o.flat) return;
    // the jaw's cast shadow across the neck
    const jo = headOutline(hc);
    const dn: Pt = [hc.xf.c * 0.09 - DS.light[0] * H * k * 0.05, hc.xf.d * 0.09];
    gg.fillStyle = SH(sp.skin, 0.6);
    pathOf(gg, smooth(jo.map((p) => add(p, dn)), true, 3, 0.8));
    gg.fill();
  }, { shade: 0.62 });
  g.restore();
  collar(g, X, T, sp, fr, sd, s, fill, C);
  const midArms = arms.filter((A) => A.depth >= -0.2 && !A.front);
  midArms.forEach(drawArm);
  // head
  const ho = drawHead(g, hc, sp, face, { C, SH, ink: lineOf, lw, rimCol, rio, rimW, sho, flat: !!o.flat, sway: o.sway ?? 0, t: o.t, reflect: o.reflect, mir: hMir, detail: o.detail ?? 1 });
  // arms in front of the body
  arms.filter((A) => A.front).forEach(drawArm);
  // warm glow at the heart
  const heart = X.p(T(0.68, (sd > 0.5 ? 6 : 4) * s));
  if (o.glow && o.glow > 0.01) heartGlow(g, heart, o.glow, k);
  g.globalAlpha = al;
  return {
    head: ho.c, headR: H * k, chest: X.p(T(0.75, 0)), heart, pelvis: X.p(pelvis), hand: handInfo,
    foot: { L: X.p(legs[0].ankle), R: X.p(legs[1].ankle) }, eyes: ho.eyes, k,
  };
}
const lerpPt = (a: Pt, b: Pt, t: number): Pt => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];

function heartGlow(g: G, p: Pt, a: number, k: number) {
  const r = 14 * k * (0.7 + 0.6 * a);
  const grd = g.createRadialGradient(p[0], p[1], 0, p[0], p[1], r * 2.4);
  grd.addColorStop(0, `rgba(255,226,160,${0.9 * a})`);
  grd.addColorStop(0.3, `rgba(255,180,100,${0.4 * a})`);
  grd.addColorStop(1, "rgba(255,160,90,0)");
  g.fillStyle = grd;
  g.beginPath(); g.arc(p[0], p[1], r * 2.4, 0, 2 * PI); g.fill();
  g.fillStyle = `rgba(255,244,215,${0.95 * a})`;
  g.beginPath(); g.arc(p[0], p[1], Math.max(2, r * 0.22), 0, 2 * PI); g.fill();
}

// ------------------------------------------------------------------ clothing
function clothingDetail(g: G, X: Xf, T: (t: number, x: number) => Pt, sp: Spec, fr: number, sd: number, lw: number, ink: string, s: number, sway: number, fz: boolean, C: (c: string) => string, SH: (c: string, k?: number) => string) {
  const line = (a: Pt, b: Pt, w = 0.55, al = 0.5, seed = 1) => stroke(g, [X.p(a), X.p(b)], { w: lw * w, col: rgba(ink, al), seed });
  const cx = (x: number) => x * fr + 9 * s * sd; // a point on the chest front for this view
  if (sp.outfit === "hoodie") {
    // hem band, kangaroo pocket, drawstrings, centre fold
    line(T(-0.02, -16 * s * Math.abs(fr) - 6 * s * sd), T(-0.02, 16 * s * Math.abs(fr) + 9 * s * sd), 0.5, 0.45, 3);
    if (fr > 0.3) {
      const pk: Pt[] = [T(0.04, cx(-10 * s)), T(0.25, cx(-7.5 * s)), T(0.25, cx(7.5 * s)), T(0.04, cx(10 * s))];
      g.fillStyle = rgba("#000000", 0.08);
      pathOf(g, pk.map((p) => X.p(p)));
      g.fill();
      stroke(g, pk.map((p) => X.p(p)), { w: lw * 0.5, col: rgba(ink, 0.5), seed: 4 });
    }
    if (fr > -0.2) for (const sx of [-1, 1]) {
      const a = T(0.92, cx(sx * 2.6 * s)), b = add(T(0.66 - 0.02 * sx, cx(sx * 3.2 * s)), [sway * 0.3, 0]);
      stroke(g, [X.p(a), X.p(lerpPt(a, b, 0.5)), X.p(b)], { w: lw * 0.55, col: "#E8E2D6", seed: 6 + sx, taper: [0, 0.2] });
      g.fillStyle = "#C9C2B4";
      const e = X.p(b);
      g.beginPath(); g.arc(e[0], e[1], lw * 0.45, 0, 2 * PI); g.fill();
    }
    line(T(0.5, cx(-9 * s)), T(0.36, cx(-5 * s)), 0.4, 0.3, 7);
  }
  if (sp.outfit === "shirt" || sp.outfit === "suit") {
    if (fr > 0.3) {
      line(T(0.95, cx(0)), T(0.2, cx(0)), 0.4, 0.4, 3);
      for (let i = 0; i < 4; i++) {
        const p = X.p(T(0.85 - i * 0.18, cx(0.8 * s)));
        g.fillStyle = rgba("#FFFFFF", 0.7);
        g.beginPath(); g.arc(p[0], p[1], lw * 0.35, 0, 2 * PI); g.fill();
      }
    }
    line(T(0.22, cx(-14 * s)), T(0.2, cx(14 * s)), 0.5, 0.45, 5);
  }
  if ((sp.outfit === "cardigan" || sp.outfit === "jacket" || sp.outfit === "suit" || sp.outfit === "coat") && fr > 0.2) {
    // open front: inner layer strip with lapels
    const inner = sp.inner ?? "#DDD6C8";
    const w0 = 4.5 * s, w1 = sp.outfit === "suit" ? 2 * s : 5 * s;
    const strip: Pt[] = [T(1.0, cx(-w0)), T(1.0, cx(w0)), T(0.55, cx(w1 * 0.6)), T(-0.05, cx(w1)), T(-0.05, cx(-w1)), T(0.55, cx(-w1 * 0.6))];
    shape(g, strip.map((p) => X.p(p)), { fill: C(inner), line: ink, lw: lw * 0.7, seed: sp.seed + 70, shade: { col: SH(inner, 0.8), off: shadeOff(4) } });
    if (sp.tie) {
      const tie: Pt[] = [T(0.95, cx(-1.3 * s)), T(0.95, cx(1.3 * s)), T(0.88, cx(1.8 * s)), T(0.35, cx(2.2 * s)), T(0.3, cx(0)), T(0.35, cx(-2.2 * s)), T(0.88, cx(-1.8 * s))];
      shape(g, tie.map((p) => X.p(p)), { fill: C(sp.tie), line: ink, lw: lw * 0.6, seed: sp.seed + 71, round: 0.3, shade: { col: SH(sp.tie, 0.7), off: shadeOff(3) } });
    }
    if (sp.outfit === "suit" || sp.outfit === "jacket" || sp.outfit === "coat") {
      for (const sx of [-1, 1]) {
        const lap: Pt[] = [T(1.0, cx(sx * w0)), T(0.86, cx(sx * 9 * s)), T(0.55, cx(sx * w1 * 0.6))];
        stroke(g, lap.map((p) => X.p(p)), { w: lw * 0.6, col: rgba(ink, 0.7), seed: 80 + sx });
      }
    }
  }
  if (sp.outfit === "shirt" && sp.tie && fr > 0.3) {
    const tie: Pt[] = [T(0.95, cx(-1.3 * s)), T(0.95, cx(1.3 * s)), T(0.88, cx(1.8 * s)), T(0.32, cx(2.2 * s)), T(0.27, cx(0)), T(0.32, cx(-2.2 * s)), T(0.88, cx(-1.8 * s))];
    shape(g, tie.map((p) => X.p(p)), { fill: C(sp.tie), line: ink, lw: lw * 0.6, seed: sp.seed + 71, round: 0.3 });
  }
  if (sp.outfit === "jumper") {
    line(T(0.0, cx(-15 * s)), T(0.0, cx(15 * s)), 0.5, 0.35, 8);
    line(T(0.06, cx(-15 * s)), T(0.06, cx(15 * s)), 0.4, 0.25, 9);
  }
  void sway; void fz;
}

function collar(g: G, X: Xf, T: (t: number, x: number) => Pt, sp: Spec, fr: number, sd: number, s: number, fill: (pts: Pt[], col: string, seed: number, extra?: (g: G, p: Pt[]) => void, opt?: { round?: number; shade?: number; noRim?: boolean }) => Pt[], C: (c: string) => string) {
  const cx = (x: number) => x * fr + 5 * s * sd;
  if (sp.outfit === "hoodie" && fr > 0.3) {
    // ribbed neckline over the base of the neck
    const pts: Pt[] = [T(1.035, -7.4 * s * fr), T(0.99, 0), T(1.035, 7.4 * s * fr), T(1.0, 8.0 * s * fr), T(0.962, 0), T(1.0, -8.0 * s * fr)];
    shape(g, pts.map((p) => X.p(p)), { fill: C(shadeCol(sp.top, 0.84)), seed: 90, round: 0.6 });
    stroke(g, [T(1.035, -7.4 * s * fr), T(0.99, 0), T(1.035, 7.4 * s * fr)].map((p) => X.p(p)), { w: 2.2, col: "#1B120F", seed: 91 });
  }
  if ((sp.outfit === "tee" || sp.outfit === "jumper" || sp.outfit === "onesie") && fr > 0.3) {
    // the neckline's edge, where the neck goes into the garment
    stroke(g, [T(1.02, -7 * s * Math.abs(fr) + 6 * s * sd), T(0.982, 2 * s * sd), T(1.02, 7 * s * Math.abs(fr) + 6 * s * sd)].map((p) => X.p(p)), { w: 2.2, col: "#1B120F", seed: 92, taper: [0.3, 0.3] });
  }
  if (sp.outfit === "shirt" || sp.outfit === "suit") {
    for (const sx of [-1, 1]) {
      if (fr < 0.2 && sx < 0) continue;
      const pts: Pt[] = [T(1.04, cx(sx * 4.8 * s)), T(0.9, cx(sx * 1 * s)), T(0.95, cx(sx * 7 * s))];
      fill(pts.map((p) => X.p(p)), sp.outfit === "suit" ? sp.inner ?? "#E5E2DA" : sp.top, 91 + sx, undefined, { round: 0.2, shade: 0 });
    }
  }
  if (sp.scarf) {
    const pts: Pt[] = [T(1.06, cx(-8 * s)), T(1.12, cx(0)), T(1.06, cx(8 * s)), T(0.9, cx(7 * s)), T(0.94, cx(0)), T(0.9, cx(-7 * s))];
    fill(pts.map((p) => X.p(p)), sp.scarf, 93);
    const tail: Pt[] = [T(0.94, cx(2 * s)), T(0.95, cx(6 * s)), T(0.55, cx(7 * s)), T(0.52, cx(3 * s))];
    if (fr > 0) fill(tail.map((p) => X.p(p)), sp.scarf, 94);
  }
  void g;
}

function robeShape(g: G, X: Xf, pelvis: Pt, up: Pt, nrm: Pt, tl: number, s: number, sp: Spec, fill: (pts: Pt[], col: string, seed: number, extra?: (g: G, p: Pt[]) => void, opt?: { round?: number; shade?: number; noRim?: boolean }) => Pt[], legs: { knee: Pt; ankle: Pt; hip: Pt }[], sway: number, t: number, fr: number, sd: number) {
  // the skirt falls from the waist round the legs (follows knees when seated or kneeling)
  const waist = add(pelvis, mul(up, 0.22 * tl));
  const ww = 16 * s * (Math.abs(fr) + 0.6 * sd);
  const kn = lerpPt(legs[0].knee, legs[1].knee, 0.5);
  const an = lerpPt(legs[0].ankle, legs[1].ankle, 0.5);
  const spreadK = Math.abs(legs[0].knee[0] - legs[1].knee[0]) / 2 + 13 * s;
  const spreadA = Math.abs(legs[0].ankle[0] - legs[1].ankle[0]) / 2 + 19 * s;
  const wob = 2 * s * Math.sin(t * 1.7 + sp.seed) + sway * 0.6;
  const kx = Math.min(legs[0].knee[0], legs[1].knee[0]) - 4 * s, kX = Math.max(legs[0].knee[0], legs[1].knee[0]) + 4 * s;
  const pts: Pt[] = [
    add(waist, mul(nrm, -ww)), add(waist, mul(nrm, ww)),
    [Math.max(kn[0] + spreadK, kX), kn[1]],
    [an[0] + spreadA + wob, an[1] + 3 * s], [an[0] + wob * 0.5, an[1] + 4 * s], [an[0] - spreadA + wob, an[1] + 3 * s],
    [Math.min(kn[0] - spreadK, kx), kn[1]],
  ];
  fill(pts.map((p) => X.p(p)), sp.top, 95, (gg) => {
    // folds
    for (let i = -1; i <= 1; i++) {
      const a = X.p([kn[0] + i * 6 * s, kn[1] - 6 * s]), b = X.p([an[0] + i * 9 * s + wob, an[1]]);
      stroke(gg, [a, b], { w: 1.6, col: "rgba(40,25,15,0.28)", seed: 96 + i });
    }
    if (sp.trim) {
      const a = X.p([an[0] - spreadA - 2 * s + wob, an[1] - 3 * s]), b = X.p([an[0] + spreadA + 2 * s + wob, an[1] - 3 * s]);
      gg.strokeStyle = sp.trim;
      gg.lineWidth = 6 * s * X.scale;
      gg.beginPath(); gg.moveTo(a[0], a[1]); gg.lineTo(b[0], b[1]); gg.stroke();
    }
  });
  // sash
  const sa = add(pelvis, mul(up, 0.3 * tl));
  if (sp.trim) {
    const sash: Pt[] = [add(sa, mul(nrm, -ww * 0.95)), add(sa, mul(nrm, ww * 0.95)), add(add(sa, mul(nrm, ww * 0.95)), mul(up, -5 * s)), add(add(sa, mul(nrm, -ww * 0.95)), mul(up, -5 * s))];
    fill(sash.map((p) => X.p(p)), sp.trim, 97, undefined, { round: 0.3 });
  }
  void g; void sd;
}

// ------------------------------------------------------------------ hands
function handShape(g: G, X: Xf, kind: Hand, skin: string, skinD: string, line: string | undefined, lw: number, seed: number, flat: boolean) {
  // hand space: wrist at origin, fingers along +y (down), palm facing +x (towards the body for a hanging arm), cm
  const sh = (pts: Pt[], sd: number) => shape(g, X.ps(pts), { fill: skin, line, lw, seed: seed * 10 + sd, shade: flat ? null : { col: skinD, off: shadeOff(3) } });
  const fing = (pts: Pt[], w: number, sd: number) => {
    if (line) stroke(g, X.ps(pts), { w: (w + 1.0) * X.scale * 1 + lw * 1.0, col: line, seed: seed * 10 + sd, taper: [0, 0.1], round: 1 });
    stroke(g, X.ps(pts), { w: w * X.scale, col: skin, seed: seed * 10 + sd, taper: [0, 0.12], round: 1, boil: 0.5 });
  };
  switch (kind) {
    case "fist":
      sh([[-3.2, 0], [3.2, 0], [4.4, 5], [4, 9.5], [0, 10.5], [-4, 9], [-4.4, 4]], 1);
      if (line) for (let i = 0; i < 3; i++) stroke(g, X.ps([[1.5, 4 + i * 2], [4, 4.3 + i * 2]]), { w: lw * 0.5, col: line, seed: seed + i });
      break;
    case "point":
      sh([[-3.2, 0], [3.2, 0], [4.2, 5], [3.6, 9], [-0.5, 9.5], [-4, 8], [-4.2, 3.5]], 1);
      fing([[2.2, 8], [2.6, 13], [2.6, 17]], 2.2, 2);
      break;
    case "open":
    case "wave": {
      sh([[-3.8, 0], [3.8, 0], [4.6, 8], [-4.6, 8]], 1);
      const spread = kind === "wave" ? 1.4 : 1;
      for (let i = 0; i < 4; i++) {
        const x = -3.3 + i * 2.2;
        const a = (i - 1.5) * 0.09 * spread;
        fing([[x, 7.5], [x + Math.sin(a) * 4, 7.5 + Math.cos(a) * 4.5], [x + Math.sin(a) * 7.5, 7.5 + Math.cos(a) * 8 * (i === 3 ? 0.8 : 1)]], 2.1, 3 + i);
      }
      fing([[4, 2.5], [6.5, 5.5], [8.2, 8]], 2.4, 8);
      break;
    }
    case "palm": {
      // cupped hand seen from the side, palm up (fingers along +y, palm normal facing -x i.e. up when rotated)
      sh([[0, -1], [3.2, 0], [4.2, 9], [3, 15], [1, 16], [-1.2, 12], [-2.6, 6], [-2.8, 1]], 1);
      if (line) stroke(g, X.ps([[0.5, 4], [-0.5, 10], [1.2, 14]]), { w: lw * 0.5, col: line, seed: seed + 3 });
      break;
    }
    case "hold":
      sh([[-3.2, 0], [3.2, 0], [4.6, 6], [3.8, 10], [-0.5, 10.5], [-4.2, 8.5], [-4.4, 3]], 1);
      fing([[-3.8, 4], [-6, 7], [-5, 9.5]], 2.3, 2);
      break;
    case "flat":
      sh([[-1.6, 0], [1.6, 0], [2, 9], [1.4, 17], [-0.6, 17.5], [-1.8, 9]], 1);
      break;
    default: {
      // relaxed: side view of a loosely curled hand
      sh([[-1.9, 0], [2.2, 0], [3, 6], [2.4, 11.5], [0.6, 15], [-1.2, 14.5], [-0.8, 11], [-2.6, 9.5], [-2.8, 4]], 1);
      if (line) {
        stroke(g, X.ps([[-0.6, 9.8], [1.2, 12.6]]), { w: lw * 0.45, col: line, seed: seed + 4 });
        stroke(g, X.ps([[-2.2, 7], [-0.9, 8.6]]), { w: lw * 0.45, col: line, seed: seed + 5 });
      }
    }
  }
}

// ------------------------------------------------------------------ head
type HeadDraw = {
  C: (c: string) => string; SH: (c: string, k?: number) => string; ink?: string; lw: number; rimCol: string | null; rio: Pt; rimW: number; sho: Pt;
  flat: boolean; sway: number; t: number; reflect?: Opt["reflect"]; mir: number; detail: number;
};
function hairline(style: HairStyle, th: number): number {
  const a = Math.abs(Math.atan2(Math.sin(th), Math.cos(th))) / D; // 0 front .. 180 back
  const tab: Record<string, [number, number][]> = {
    messy: [[0, -0.27], [30, -0.25], [55, -0.15], [72, 0.0], [82, 0.12], [95, -0.02], [125, 0.12], [180, 0.26]],
    curly: [[0, -0.3], [35, -0.27], [60, -0.15], [80, 0.06], [95, 0.0], [130, 0.16], [180, 0.28]],
    wavy: [[0, -0.31], [30, -0.27], [60, -0.12], [80, 0.12], [100, 0.16], [140, 0.3], [180, 0.32]],
    short: [[0, -0.33], [35, -0.3], [60, -0.2], [78, -0.02], [92, -0.06], [130, 0.1], [180, 0.22]],
    bun: [[0, -0.33], [35, -0.3], [62, -0.18], [80, 0.02], [95, -0.04], [130, 0.1], [180, 0.2]],
    long: [[0, -0.32], [30, -0.28], [60, -0.12], [80, 0.14], [100, 0.2], [140, 0.32], [180, 0.34]],
    balding: [[0, -0.12], [40, -0.1], [70, -0.05], [90, -0.06], [130, 0.08], [180, 0.2]],
    baby: [[0, -0.36], [60, -0.32], [100, -0.2], [180, -0.05]],
  };
  const T = tab[style] ?? tab.short;
  for (let i = 0; i < T.length - 1; i++) if (a <= T[i + 1][0]) return lerp(T[i][1], T[i + 1][1], (a - T[i][0]) / (T[i + 1][0] - T[i][0]));
  return T[T.length - 1][1];
}

function drawHead(g: G, h: HeadCtx, sp: Spec, f: Face, d: HeadDraw): { c: Pt; eyes: Pt } {
  const skin = sp.skin;
  const style = sp.hairStyle;
  const vol = (sp.hairVol ?? 1) * (style === "curly" ? 0.11 : style === "messy" ? 0.075 : style === "wavy" ? 0.06 : style === "short" || style === "balding" ? 0.035 : style === "baby" ? 0.01 : 0.045);
  const hairOn = style !== "bald";
  const centre = h.xf.p([0, 0]);
  const S = h.xf.scale; // px per head unit
  const lwH = d.lw;
  const seed = sp.seed * 1000;
  // --- hair behind the head (back clumps / bun when it is on the far side)
  const bunP = hp(h, PI, -0.36, 1.12);
  if (style === "bun" && bunP.depth < 0) bun(g, bunP.p, S, sp, d);
  // --- ears (far ear first)
  const ears = [1, -1].map((sx) => ({ sx, q: hp(h, sx * PI / 2, 0.07, 1.0) }));
  for (const e of ears) if (e.q.depth < 0 && e.q.face > -0.5) ear(g, h, e.sx, sp, d);
  // --- skull + face fill
  const outline = headOutline(h);
  const lightX = DS.light[0];
  shape(g, outline, {
    fill: d.C(skin), line: d.ink, lw: lwH, seed: seed + 1, round: 0.9,
    shade: null,
    rim: d.rimCol ? { col: d.rimCol, off: d.rio, w: d.rimW } : null,
    extra: d.flat ? undefined : (gg) => faceShading(gg, h, sp, d, lightX),
  });
  for (const e of ears) if (e.q.depth >= 0 && e.q.face > -0.6) ear(g, h, e.sx, sp, d);
  // --- beard (under the mouth), then the face features
  if (sp.beard && !d.flat) beard(g, h, sp, d);
  let eyesAt: Pt = centre;
  if (!d.flat) eyesAt = features(g, h, sp, f, d);
  // --- hair
  if (hairOn && !d.flat) hair(g, h, sp, d, vol);
  else if (hairOn && d.flat) hair(g, h, sp, d, vol);
  if (style === "bun" && bunP.depth >= 0) bun(g, bunP.p, S, sp, d);
  if (sp.glasses && !d.flat) glasses(g, h, d);
  return { c: centre, eyes: eyesAt };
}

function ear(g: G, h: HeadCtx, sx: number, sp: Spec, d: HeadDraw) {
  const q = (dy: number, out: number, dth = 0) => hp(h, sx * (PI / 2 + dth), 0.07 + dy, 1 + out).p;
  const pts: Pt[] = [q(-0.09, 0.0, 0.05), q(-0.1, 0.12, -0.1), q(0.0, 0.16, -0.2), q(0.1, 0.1, -0.15), q(0.14, 0.0, -0.05)];
  shape(g, pts, { fill: d.C(sp.skin), line: d.ink, lw: d.lw * 0.8, seed: sp.seed * 1000 + 30 + sx, shade: d.flat ? null : { col: d.SH(sp.skin, 0.7), off: d.sho } });
  if (d.ink && !d.flat) stroke(g, [q(-0.05, 0.07, -0.08), q(0.03, 0.09, -0.12), q(0.08, 0.04, -0.1)], { w: d.lw * 0.5, col: d.ink, seed: sp.seed + 31 + sx });
}

/** Faceted cel-shadow planes on the side away from the light (reference: hard 3-4 tone planes). */
function faceShading(g: G, h: HeadCtx, sp: Spec, d: HeadDraw, lightX: number) {
  const sh = d.SH(sp.skin, 0.77), deep = d.SH(sp.skin, 0.6);
  // shadow side in head space (theta sign), from screen light direction
  const sdir = lightX < 0 ? 1 : -1; // light from the left -> shadow on the screen-right side of the face
  // convert screen side to theta side for the current view
  const th = (base: number) => {
    // pick the theta on the shadow side: screen right = +theta in the front view (before mirroring)
    return sdir * d.mir * base;
  };
  const poly = (pts: [number, number, number?][], col: string, sd: number, facial = true) => {
    const Q = pts.map(([t, y, r]) => hp(h, t, y, r ?? 1));
    if (facial && Math.min(...Q.map((q) => q.face)) < 0.04) return;
    const P = Q.map((q) => q.p);
    g.fillStyle = col;
    pathOf(g, smooth(P, true, 3, 0.35));
    g.fill();
    void sd;
  };
  // big shadow plane: a faceted terminator from the light (temple, cheekbone notch, hollow, jaw)
  const ROWS = [-0.56, -0.4, -0.24, -0.08, 0.06, 0.14, 0.24, 0.34, 0.44, 0.56];
  const BIAS = [0.02, 0.0, -0.02, -0.04, -0.1, 0.06, 0.16, 0.1, 0.12, 0.14];
  const term = terminator(h, ROWS, BIAS, -0.14);
  if (term) { g.fillStyle = sh; pathOf(g, smooth(term, true, 3, 0.3)); g.fill(); }
  // under-cheekbone deep facet: a second, darker terminator over the cheek only
  const deepT = terminator(h, [0.1, 0.17, 0.27, 0.36, 0.42], [0.0, 0.22, 0.3, 0.2, 0.0], -0.3);
  if (deepT) { g.fillStyle = deep; pathOf(g, smooth(deepT, true, 3, 0.3)); g.fill(); }
  // nose side plane + under-nose
  poly([[0, -0.02, 1.02], [th(0.05), 0.18, 1.2], [th(0.2), 0.21], [th(0.14), 0.02]], sh, 3);
  poly([[th(-0.12), 0.215, 1.04], [th(0.12), 0.215, 1.04], [0, 0.25, 1.03]], deep, 4);
  // eye sockets under the brows
  for (const s of [1, -1]) poly([[s * 0.18, -0.06], [s * 0.62, -0.07], [s * 0.6, -0.03], [s * 0.2, -0.025]], sh, 5 + s);
  // a shadow of stubble round the jaw and upper lip
  if (sp.stubble) {
    const Q: [number, number][] = [[-1.45, 0.16], [-0.9, 0.3], [-0.42, 0.24], [0, 0.27], [0.42, 0.24], [0.9, 0.3], [1.45, 0.16], [1.5, 0.6], [-1.5, 0.6]];
    const pts = Q.map(([t, y]) => hp(h, t, y, 1.0));
    if (pts.some((q) => q.depth > 0)) {
      g.fillStyle = rgba(sp.stubble, 0.16);
      pathOf(g, smooth(pts.map((q) => q.p), true, 3, 0.6));
      g.fill();
    }
  }
  // under the lower lip and the chin facet
  poly([[-0.14, 0.355, 1.02], [0.14, 0.355, 1.02], [0.1, 0.4], [-0.1, 0.4]], sh, 7);
}

/** Screen-space illumination of the head surface at (theta, y), for the scene's key light. */
function illum(h: HeadCtx, th: number, y: number) {
  const nx = Math.sin(th), ny = y * 1.7, nz = Math.cos(th);
  const ca = Math.cos(h.a), sa = Math.sin(h.a), cb = Math.cos(h.b), sb = Math.sin(h.b);
  const x1 = nx * ca + nz * sa, z1 = -nx * sa + nz * ca;
  const y2 = ny * cb + z1 * sb, z2 = -ny * sb + z1 * cb;
  const S = h.xf.scale || 1;
  const vx = (h.xf.a * x1 + h.xf.c * y2) / S, vy = (h.xf.b * x1 + h.xf.d * y2) / S;
  const L = DS.light, lz = 0.55;
  const ln = Math.hypot(L[0], L[1], lz);
  const nn = Math.hypot(vx, vy, z2) || 1;
  return (vx * L[0] + vy * L[1] + z2 * lz) / (ln * nn);
}
/** Shadow region bounded by the terminator, row by row (each row: terminator point -> dark silhouette edge). */
function terminator(h: HeadCtx, rows: number[], bias: number[], thr: number): Pt[] | null {
  const termP: Pt[] = [], edgeP: Pt[] = [];
  let darkSide = 0;
  const per: { ths: number[]; il: number[] }[] = [];
  for (let r = 0; r < rows.length; r++) {
    const y = rows[r];
    const ths: number[] = [], il: number[] = [];
    for (let i = 0; i <= 64; i++) {
      const th = -h.a - PI * 0.62 + (i / 64) * PI * 1.24;
      if (hp(h, th, clamp(y, -0.5, 0.5)).depth <= 0) continue;
      ths.push(th); il.push(illum(h, th, y) - thr - bias[r]);
    }
    per.push({ ths, il });
    if (ths.length > 1) darkSide += il[0] < il[il.length - 1] ? -1 : 1;
  }
  if (!per.some((p) => p.ths.length > 1)) return null;
  for (let r = 0; r < rows.length; r++) {
    const { ths, il } = per[r];
    if (ths.length < 2) continue;
    const y = clamp(rows[r], -0.5, 0.52);
    const n = ths.length;
    // walk from the dark end towards the lit end, find the crossing
    const idx = (i: number) => (darkSide < 0 ? i : n - 1 - i);
    let tT = ths[idx(n - 1)];
    if (il[idx(0)] >= 0) tT = ths[idx(0)]; // fully lit row
    else for (let i = 1; i < n; i++) {
      const a = il[idx(i - 1)], b = il[idx(i)];
      if (b >= 0) { const f = a / (a - b); tT = lerp(ths[idx(i - 1)], ths[idx(i)], f); break; }
    }
    termP.push(hp(h, tT, y, 1.0).p);
    edgeP.push(hp(h, ths[idx(0)] + (darkSide < 0 ? -0.35 : 0.35), y, 1.3).p);
  }
  if (termP.length < 2) return null;
  // close above and below with extended rows so the region covers crown and chin
  return [...termP, ...edgeP.reverse()];
}

function features(g: G, h: HeadCtx, sp: Spec, f: Face, d: HeadDraw): Pt {
  const S = h.xf.scale;
  const young = h.young;
  const old = clamp((sp.age - 45) / 30);
  const es = (sp.eyeScale ?? 1) * 1.12 * (1 + 0.2 * young);
  const ink = d.ink ?? "#1B120F";
  const skin = sp.skin;
  const eyeY = 0.0 + 0.03 * young;
  // unit for feature drawing: 1/23 of head height (≈ 1 cm on an adult)
  const U = S / 23;
  const local = (th: number, y: number, rf = 0.97) => {
    const q = hp(h, th, y, rf);
    // local axes: horizontal foreshortening by facing, vertical by pitch
    const qa = hp(h, th + 0.08, y, rf), qb = hp(h, th, y + 0.04, rf);
    let ex: Pt = sub(qa.p, q.p), ey: Pt = sub(qb.p, q.p);
    const lx = len(ex) || 1, ly = len(ey) || 1;
    // scale so that 1 unit = U px along the surface
    ex = mul(ex, (U / lx) * clamp(q.face * 1.05, 0.12, 1));
    ey = mul(ey, U / ly);
    return { q, xf: new Xf(ex[0], ex[1], ey[0], ey[1], q.p[0], q.p[1]) };
  };
  let eyesAt: Pt = h.xf.p([0, 0]);
  // ---- eyes
  for (const side of [1, -1]) {
    const L = local(side * 0.42, eyeY);
    if (L.q.face < 0.06) continue;
    const open = clamp((side > 0 ? f.eyeL : f.eyeR) * (sp.lids ?? 1), 0, 1.4);
    const xs = side * d.mir; // outer corner direction on screen
    const X = L.xf.s(es * (side > 0 ? 1 : -1), es);
    eye(g, X, open, f, sp, ink, skin, d, xs, old, young);
    if (side < 0 || L.q.face > 0.5) eyesAt = L.q.p;
  }
  // ---- brows
  for (const side of [1, -1]) {
    const L = local(side * 0.43, -0.095 + 0.02 * young);
    if (L.q.face < 0.02) continue;
    const raise = side > 0 ? f.browL : f.browR;
    const X = L.xf.s(es * 0.98 * (side > 0 ? 1 : -1), es);
    const inY = -1.15 * raise - 1.05 * f.browIn + 1.0 * f.browAng;
    const outY = -1.0 * raise + 0.4 * f.browIn - 0.2 * f.browAng;
    const midY = (inY + outY) / 2 - 0.25 - 0.1 * raise;
    const th0 = (sp.female ? 0.34 : 0.55) * (1 - 0.3 * young);
    const pts: Pt[] = [[-1.5, inY + 0.05], [-0.2, midY - 0.06], [1.7, outY + 0.28], [1.5, outY + 0.3 + th0 * 0.5], [-0.2, midY + th0], [-1.5, inY + th0 * 1.05]];
    const browCol = sp.age > 60 ? mixCol(sp.hair, "#1B120F", 0.35) : "#17100E";
    shape(g, X.ps(pts), { fill: d.C(browCol), seed: sp.seed + 60 + side, round: 0.25, boil: 0.4 });
  }
  // ---- forehead lines (age / worry)
  const fl = old * 0.8 + Math.max(0, f.browIn * 0.6 + Math.max(0, (f.browL + f.browR) / 2) * 0.5 - 0.3);
  if (fl > 0.05 && sp.age > 12) {
    const L = local(0, -0.26);
    if (L.q.face > 0.3) for (let i = 0; i < 2; i++) stroke(g, L.xf.ps([[-2, i * 0.7], [0, -0.35 + i * 0.7 - 0.3 * f.browIn], [2, i * 0.7]]), { w: d.lw * 0.45, col: rgba(ink, 0.45 * clamp(fl)), seed: sp.seed + 70 + i });
  }
  // ---- nose: nostrils / bridge line (the silhouette carries the profile)
  {
    const L = local(0, 0.205 + 0.02 * young, 1.05);
    if (L.q.face > 0.05) {
      const k = 1 - 0.4 * young;
      stroke(g, L.xf.ps([[-0.9 * k, -0.15], [-0.45 * k, 0.12]]), { w: d.lw * 0.6, col: ink, seed: sp.seed + 80 });
      stroke(g, L.xf.ps([[0.9 * k, -0.15], [0.45 * k, 0.12]]), { w: d.lw * 0.6, col: ink, seed: sp.seed + 81 });
    }
    // nose ridge line on three-quarter views
    const a = Math.abs(h.a);
    if (a > 0.25 && a < 1.3 && young < 0.5) {
      const b0 = hp(h, 0, 0.02, 1.02).p, b1 = hp(h, 0, 0.18, 1.0, 0.085 * (1 - 0.5 * young)).p, b2 = hp(h, 0, 0.215, 1.0, 0.05).p;
      stroke(g, [b0, b1, b2], { w: d.lw * 0.75, col: ink, seed: sp.seed + 82, taper: [0.6, 0.1] });
    }
  }
  // ---- mouth
  {
    const L = local(0, 0.315 + 0.015 * young, 1.02);
    if (L.q.face > 0.03) mouth(g, L.xf, f, sp, d, ink, skin, young, old);
  }
  // ---- blush
  if (f.blush > 0.02) for (const sd of [1, -1]) {
    const L = local(sd * 0.7, 0.16);
    if (L.q.face < 0.15) continue;
    g.fillStyle = `rgba(200,80,70,${0.22 * f.blush})`;
    const p = L.q.p;
    g.beginPath(); g.ellipse(p[0], p[1], U * 1.6 * L.q.face, U * 0.7, 0, 0, 2 * PI); g.fill();
  }
  return eyesAt;
}

function eye(g: G, X: Xf, open: number, f: Face, sp: Spec, ink: string, skin: string, d: HeadDraw, xs: number, old: number, young: number) {
  const w = 1.45, h = 0.8 * open - 0.1;
  const sq = f.squint * 0.25;
  const up = -h - 0.1;
  const lowY = 0.42 * Math.min(1, open + 0.4) - sq;
  const shadow = d.SH(skin, 0.8 - 0.12 * clamp(1 - open));
  // eye-bag facet
  shape(g, X.ps([[-1.3, 0.38], [1.5, 0.28], [1.0, 0.95 - 0.15 * young], [-0.9, 0.92 - 0.15 * young]]), { fill: shadow, seed: sp.seed + 10, round: 0.2, boil: 0.3 });
  if (old > 0) {
    stroke(g, X.ps([[-0.8, 1.15], [0.2, 1.38], [1.2, 1.0]]), { w: d.lw * 0.4, col: rgba(ink, 0.35 * old), seed: sp.seed + 11 });
    stroke(g, X.ps([[1.75, -0.05], [2.25, -0.35]]), { w: d.lw * 0.35, col: rgba(ink, 0.35 * old), seed: sp.seed + 12 });
    stroke(g, X.ps([[1.8, 0.2], [2.3, 0.25]]), { w: d.lw * 0.35, col: rgba(ink, 0.35 * old), seed: sp.seed + 13 });
  }
  if (open < 0.08) {
    stroke(g, X.ps([[-w, 0.05], [0, 0.36 - sq], [w * 1.05, 0.0], [w * 1.25, 0.12]]), { w: d.lw * 0.9, col: ink, seed: sp.seed + 14, taper: [0.2, 0.3] });
    tearDrop(g, X, f, d);
    return;
  }
  const almond = (): Pt[] => {
    const top: Pt[] = [[-w, 0.08], [-0.55, up * 0.85], [0.1, up * 1.02], [0.7, up * 0.85], [w, -0.12]];
    const bot: Pt[] = [[0.7, lowY * 0.9], [0, lowY + 0.06], [-0.6, lowY * 0.8]];
    return smooth([...top, ...bot], true, 5, 1);
  };
  const A = X.ps(almond());
  g.save();
  pathOf(g, A);
  g.fillStyle = d.C("#ECE3D2");
  g.fill();
  g.clip();
  const ix = f.lookX * 0.62 * Math.sign(X.a || 1) * 1, iy = -f.lookY * 0.3 - 0.05;
  const P = X.p([ix, iy]);
  const R = 0.6 * X.scale;
  const iris = sp.iris;
  g.fillStyle = d.C(iris);
  g.beginPath(); g.arc(P[0], P[1], R, 0, 2 * PI); g.fill();
  g.fillStyle = d.C(shadeCol(iris, 0.6));
  g.beginPath(); g.arc(P[0], P[1] - R * 0.25, R, PI * 1.05, PI * 1.95); g.fill();
  g.fillStyle = ink;
  g.beginPath(); g.arc(P[0], P[1], R * 0.44, 0, 2 * PI); g.fill();
  if (d.reflect) {
    g.save();
    g.beginPath(); g.arc(P[0], P[1], R, 0, 2 * PI); g.clip();
    d.reflect(g, P[0], P[1], R);
    g.restore();
  }
  g.fillStyle = "rgba(255,255,255,0.95)";
  g.beginPath(); g.arc(P[0] + R * 0.28 * (DS.light[0] < 0 ? -1 : 1), P[1] - R * 0.38, Math.max(1.2, R * 0.17), 0, 2 * PI); g.fill();
  // lid shadow on the eyeball
  g.fillStyle = "rgba(30,15,10,0.25)";
  pathOf(g, X.ps([[-w, up + 0.32], [0, up + 0.12], [w, -0.08], [w, up - 1], [-w, up - 1]]));
  g.fill();
  g.restore();
  // heavy upper lid band with the outer flick
  stroke(g, X.ps([[-w - 0.05, 0.12], [-0.55, up * 0.9], [0.1, up * 1.05], [0.75, up * 0.85], [w + 0.1, -0.14], [w + 0.45, -0.36]]), { w: d.lw * 1.25, col: ink, seed: sp.seed + 15, taper: [0.15, 0.25] });
  // crease and lower lid
  stroke(g, X.ps([[-w * 0.65, up - 0.3 * open], [0.1, up - 0.55 * open - 0.1], [w * 0.95, up - 0.02]]), { w: d.lw * 0.45, col: rgba(ink, 0.45), seed: sp.seed + 16 });
  stroke(g, X.ps([[-w * 0.75, lowY * 0.6], [0, lowY + 0.16], [w * 0.9, lowY * 0.2]]), { w: d.lw * 0.4, col: rgba(ink, 0.5), seed: sp.seed + 17 });
  tearDrop(g, X, f, d);
}
function tearDrop(g: G, X: Xf, f: Face, d: HeadDraw) {
  if (f.tears < 0.02) return;
  const tw = clamp(f.tears);
  g.fillStyle = `rgba(175,210,238,${0.75 * tw})`;
  const p = X.p([0.2, 0.45]);
  g.beginPath(); g.ellipse(p[0], p[1], 1.1 * tw * X.scale, 0.17 * X.scale, 0, 0, 2 * PI); g.fill();
  g.fillStyle = `rgba(255,255,255,${0.8 * tw})`;
  const p2 = X.p([0.55, 0.38]);
  g.fillRect(p2[0], p2[1], 0.25 * X.scale, 0.12 * X.scale);
  if (f.tears > 1) {
    const run = clamp(f.tears - 1);
    stroke(g, X.ps([[-0.2, 0.55], [-0.35, 0.5 + 1.5 * run], [-0.1, 0.5 + 3.4 * run]]), { w: 0.16 * X.scale, col: "rgba(175,210,238,0.6)", seed: 3, taper: [0.1, 0.1] });
    const q = X.p([-0.1, 0.6 + 3.4 * run]);
    g.fillStyle = "rgba(205,228,246,0.9)";
    g.beginPath(); g.ellipse(q[0], q[1], 0.14 * X.scale, 0.2 * X.scale, 0, 0, 2 * PI); g.fill();
  }
  void d;
}

function mouth(g: G, X: Xf, f: Face, sp: Spec, d: HeadDraw, ink: string, skin: string, young: number, old: number) {
  const w = 1.95 * f.mWide * (1 + 0.1 * f.smile) * (1 - 0.25 * young);
  const cyL = -0.95 * f.smile - 0.7 * f.sneer;
  const cyR = -0.95 * f.smile + 0.2 * f.sneer;
  const op = clamp(f.mOpen, 0, 1.2) * 1.05;
  const lip = sp.lip ? d.C(sp.lip) : d.SH(skin, 0.6);
  if (op > 0.06) {
    const inner: Pt[] = [[-w, cyR], [0, -0.14 - 0.1 * op], [w, cyL], [0.2, op * 2.3 + 0.15 - 0.5 * f.smile]];
    g.save();
    pathOf(g, X.ps(smooth(inner, true, 6, 0.9)));
    g.fillStyle = d.C("#3A1216");
    g.fill();
    g.clip();
    if (op > 0.2) {
      g.fillStyle = d.C("#E6DCCB");
      pathOf(g, X.ps([[-w * 0.8, -0.4], [w * 0.8, -0.4], [w * 0.8, 0.05 + 0.06 * f.smile], [-w * 0.8, 0.05 + 0.06 * f.smile]]));
      g.fill();
    }
    g.restore();
    stroke(g, X.ps(smooth(inner, true, 6, 0.9)), { w: d.lw * 0.6, col: ink, closed: true, seed: sp.seed + 90 });
    stroke(g, X.ps([[-w * 0.6, op * 1.2 + 0.32 - 0.3 * f.smile], [0, op * 1.25 + 0.5 - 0.3 * f.smile], [w * 0.6, op * 1.2 + 0.32 - 0.3 * f.smile]]), { w: d.lw * 0.9, col: lip, seed: sp.seed + 91 });
  } else {
    shape(g, X.ps([[-w, cyR], [-0.3, -0.36], [0, -0.26], [0.3, -0.36], [w, cyL], [0, 0.06]]), { fill: lip, seed: sp.seed + 92, round: 0.7, boil: 0.3 });
    stroke(g, X.ps([[-w, cyR], [0, 0.1 + 0.35 * f.smile], [w, cyL]]), { w: d.lw * 0.75, col: ink, seed: sp.seed + 93, taper: [0.3, 0.3] });
    shape(g, X.ps([[-w * 0.5, 0.32], [0, 0.56 - 0.1 * f.smile], [w * 0.5, 0.32], [0, 0.4]]), { fill: d.C(mixCol(skin, "#FFFFFF", 0.12)), seed: sp.seed + 94, boil: 0.2 });
  }
  const cr = Math.abs(f.smile) + 0.6 * old;
  if (cr > 0.25 && sp.age > 10) for (const sx of [-1, 1])
    stroke(g, X.ps([[sx * (w + 0.65), -1.6], [sx * (w + 0.8), -0.5], [sx * (w + 0.35), 0.4 + (f.smile < 0 ? 0.3 : 0)]]), { w: d.lw * 0.45, col: rgba(ink, 0.4 * clamp(cr - 0.2)), seed: sp.seed + 95 + sx });
  if (sp.moustache) shape(g, X.ps([[-w - 0.4, cyR + 0.15], [-0.3, -1.05], [0.3, -1.05], [w + 0.4, cyL + 0.15], [w * 0.6, -0.28], [-w * 0.6, -0.28]]), { fill: d.C(sp.moustache), line: ink, lw: d.lw * 0.5, seed: sp.seed + 96, round: 0.4 });
}

function beard(g: G, h: HeadCtx, sp: Spec, d: HeadDraw) {
  // a full beard round the jaw and mouth; the mouth is drawn over it afterwards
  const top: [number, number, number][] = [[-1.45, 0.02, 1.03], [-1.1, 0.15, 1.03], [-0.72, 0.22, 1.03], [-0.45, 0.235, 1.04], [-0.2, 0.225, 1.06], [0, 0.235, 1.07], [0.2, 0.225, 1.06], [0.45, 0.235, 1.04], [0.72, 0.22, 1.03], [1.1, 0.15, 1.03], [1.45, 0.02, 1.03]];
  const bot: [number, number, number][] = [[1.3, 0.42, 1.05], [0.9, 0.55, 1.08], [0.42, 0.63, 1.12], [0, 0.66, 1.15], [-0.42, 0.63, 1.12], [-0.9, 0.55, 1.08], [-1.3, 0.42, 1.05]];
  const pts = [...top, ...bot].map(([t, y, r]) => hp(h, t, y, r).p);
  shape(g, pts, { fill: d.C(sp.beard!), line: d.ink, lw: d.lw * 0.8, seed: sp.seed + 100, round: 0.7, shade: { col: d.SH(sp.beard!, 0.7), off: d.sho } });
  // a few strand marks
  for (let i = 0; i < 5; i++) {
    const t0 = -0.8 + i * 0.4;
    const q = hp(h, t0, 0.45, 1.1), q2 = hp(h, t0 * 0.9, 0.56, 1.12);
    if (q.face > 0.15) stroke(g, [q.p, q2.p], { w: d.lw * 0.45, col: d.SH(sp.beard!, 0.6), seed: sp.seed + 110 + i });
  }
}

function glasses(g: G, h: HeadCtx, d: HeadDraw) {
  const U = h.xf.scale / 23;
  for (const sx of [1, -1]) {
    const q = hp(h, sx * 0.42, 0.0, 1.06);
    if (q.face < 0.1) continue;
    const w = 1.9 * U * q.face, hh = 1.2 * U;
    g.strokeStyle = d.ink ?? "#1B120F";
    g.lineWidth = d.lw * 0.7;
    g.fillStyle = "rgba(225,238,245,0.12)";
    g.beginPath(); g.rect(q.p[0] - w, q.p[1] - hh, w * 2, hh * 2); g.fill(); g.stroke();
  }
  const a = hp(h, 0.2, -0.01, 1.07), b = hp(h, -0.2, -0.01, 1.07);
  stroke(g, [a.p, b.p], { w: d.lw * 0.6, col: d.ink ?? "#1B120F", seed: 7 });
}

function bun(g: G, p: Pt, S: number, sp: Spec, d: HeadDraw) {
  const r = 0.17 * S;
  const pts: Pt[] = [];
  for (let i = 0; i < 9; i++) { const a = (i / 9) * 2 * PI; pts.push([p[0] + Math.cos(a) * r * (1 + 0.06 * Math.sin(i * 3)), p[1] + Math.sin(a) * r * 0.85]); }
  shape(g, pts, { fill: d.C(sp.hair), line: d.ink, lw: d.lw, seed: sp.seed + 110, shade: d.flat ? null : { col: d.SH(sp.hair, 0.6), off: d.sho }, rim: d.rimCol ? { col: d.rimCol, off: d.rio, w: d.rimW } : null });
}

/** Hair: a cap following the skull down to the hairline, then clumps (fringe, tufts, curls) drawn over it. */
function hair(g: G, h: HeadCtx, sp: Spec, d: HeadDraw, vol: number) {
  const style = sp.hairStyle;
  const hc = d.C(sp.hair), hcs = d.SH(sp.hair, 0.62);
  const hi = d.C(sp.hairHi ?? mixCol(sp.hair, "#8A7060", 0.3));
  const seed = sp.seed * 1000 + 200;
  const sway = d.sway / 23;
  // cap = silhouette of the visible (volume-inflated) scalp, minus the face below the visible hairline
  const S = h.xf.scale;
  const pts: Pt[] = [];
  const NT = 72;
  const yTop = style === "balding" ? -0.2 : -0.56;
  for (let i = 0; i < NT; i++) {
    const th = (i / NT) * 2 * PI;
    const hl = hairline(style, th);
    const bump = style === "curly" ? 0.5 + 0.5 * Math.sin(th * 7) : style === "messy" ? hash(sp.seed + i * 3) : 0.5;
    for (let y = -0.56; y <= hl + 1e-6; y += 0.01) {
      if (y < yTop) continue;
      const rf = 1 + vol * (0.75 + 0.5 * bump) * (y < 0 ? 1 : 0.65) * (style === "balding" ? 0.4 : 1);
      const q = hp(h, th, y, rf);
      if (q.depth < -0.1) continue;
      const kk = y + 0.5;
      // the hair's volume lifts the crown too, so the top of the cap is a dome, not a flat cut
      const lift = vol * (0.07 + 0.05 * bump) * Math.pow(clamp(-y / 0.56), 2.2);
      pts.push([q.p[0] + d.sway * 0.12 * kk * kk * S / 23 - h.xf.c * lift, q.p[1] - h.xf.d * lift]);
    }
  }
  // visible hairline, walked from one silhouette edge to the other (centred on the facing direction)
  const line: Pt[] = [];
  for (let i = 0; i <= 96; i++) {
    const th = -h.a - PI + (i / 96) * 2 * PI;
    const q = hp(h, th, hairline(style, th), 1.0 + vol * 0.3);
    if (q.depth > 0) line.push(q.p);
  }
  if (style === "balding") {
    for (const sgn of [1, -1]) {
      const side: Pt[] = [];
      for (let i = 0; i < NT; i++) {
        const th = (i / NT) * 2 * PI;
        if (Math.sin(th) * sgn < 0 || Math.cos(th) > 0.3) continue;
        const hl = hairline(style, th);
        for (let y = -0.2; y <= hl + 1e-6; y += 0.01) {
          const q = hp(h, th, y, 1 + vol * 0.8);
          if (q.depth < -0.1) continue;
          side.push(q.p);
        }
      }
      const hull = rowHull(side, 30, 2);
      if (hull.length >= 3) shape(g, hull, { fill: hc, line: d.ink, lw: d.lw * 0.9, seed: seed + sgn, round: 0.85, shade: d.flat ? null : { col: hcs, off: mul(d.sho, 1.2) } });
    }
    return;
  }
  const cap = rowHull(pts, 44, 2);
  if (cap.length >= 3 && (style === "messy" || style === "curly") && !d.flat) {
    let cx = 0, cy = 0;
    for (const p of cap) { cx += p[0]; cy += p[1]; }
    cx /= cap.length; cy /= cap.length;
    const n = style === "messy" ? 7 : 14;
    for (let i = 0; i < n; i++) {
      const j = Math.floor(((i + 0.5 + (hash(sp.seed * 17 + i) - 0.5) * 0.6) / n) * cap.length);
      const p = cap[j % cap.length];
      if (p[1] > cy + 0.1 * S) continue; // only round the upper half
      const q0 = cap[(j + cap.length - 1) % cap.length], q1 = cap[(j + 1) % cap.length];
      const out = [p[0] - cx, p[1] - cy];
      const ol = Math.hypot(out[0], out[1]) || 1;
      const L = S * (0.022 + 0.026 * hash(sp.seed * 19 + i));
      const bend = 0.95 + (hash(sp.seed * 23 + i) - 0.5) * 0.5 + d.sway * 0.02; // all curl the same way, like a comb-over
      const ux = out[0] / ol, uy = out[1] / ol;
      const tip: Pt = [p[0] + ux * L - uy * L * bend, p[1] + uy * L + ux * L * bend];
      const mid: Pt = [p[0] + ux * L * 0.75, p[1] + uy * L * 0.75];
      const base = (q: Pt, k: number): Pt => { const dx = q[0] - p[0], dy = q[1] - p[1], dl = Math.hypot(dx, dy) || 1, m = Math.min(dl * k * 1.4, 0.075 * S); return [p[0] + (dx / dl) * m, p[1] + (dy / dl) * m]; };
      shape(g, [base(q0, 2.2), mid, tip, base(q1, 1.2)], { fill: hc, line: d.ink, lw: d.lw * 0.8, seed: seed + 120 + i, round: 0.8 });
    }
  }
  if (cap.length >= 3) {
    g.save();
    if (line.length >= 2) {
      // clip away the face: everything below the visible hairline
      const down: Pt = [h.xf.c * 3, h.xf.d * 3]; // the head's own "down", 3 head-heights long
      const first = line[0], last = line[line.length - 1];
      g.beginPath();
      g.rect(-1e5, -1e5, 2e5, 2e5);
      const hole = [...line, add(last, down), add(first, down)];
      g.moveTo(hole[0][0], hole[0][1]);
      for (const p of hole.slice(1)) g.lineTo(p[0], p[1]);
      g.closePath();
      g.clip("evenodd");
    }
    shape(g, cap, {
      fill: hc, line: d.ink, lw: d.lw * 1.05, seed, round: 0.85,
      shade: d.flat ? null : { col: hcs, off: mul(d.sho, 1.4) },
      rim: d.rimCol ? { col: d.rimCol, off: d.rio, w: d.rimW } : null,
      extra: d.flat ? undefined : (gg) => {
        // comma-shaped strand strokes in a lighter dark
        const n = style === "curly" ? 18 : 9;
        for (let i = 0; i < n; i++) {
          const th = (hash(sp.seed * 11 + i) - 0.5) * 2 * PI;
          const y = lerp(-0.45, hairline(style, th) - 0.05, hash(sp.seed * 13 + i * 2.3));
          const q = hp(h, th, y, 1 + vol);
          if (q.depth < 0.05) continue;
          const U = S / 23;
          const sx = hash(i * 3.3) > 0.5 ? 1 : -1;
          stroke(gg, [[q.p[0] - 0.8 * U * sx, q.p[1] - 0.6 * U], [q.p[0] + 0.9 * U * sx, q.p[1] - 0.5 * U], [q.p[0] + 0.5 * U * sx, q.p[1] + 0.7 * U]], { w: d.lw * 0.9, col: hi, seed: seed + 20 + i, taper: [0.1, 0.5] });
        }
      },
    });
    g.restore();
    // the hairline itself, inked
    if (line.length >= 2 && d.ink && style !== "baby") stroke(g, line, { w: d.lw * 0.9, col: d.ink, seed: seed + 5, taper: [0.4, 0.4] });
  }
  // fringe / clumps across the forehead
  if (style === "messy" || style === "curly" || style === "wavy" || style === "short") {
    const nC = style === "curly" ? 7 : style === "short" ? 3 : 6;
    for (let i = 0; i < nC; i++) {
      const th = -0.95 + (i / (nC - 1)) * 1.9 + (hash(sp.seed + i) - 0.5) * 0.15;
      const hl = hairline(style, th);
      const root = hp(h, th, hl - 0.1, 1 + vol * 0.9);
      if (root.depth < 0.02) continue;
      const lenC = (style === "short" ? 0.035 : style === "curly" ? 0.1 : 0.15) * (0.45 + 1.0 * hash(sp.seed * 3 + i));
      const sweep = style === "messy" ? -0.26 + 0.22 * hash(sp.seed * 5 + i * 1.7) : (hash(i * 7.7) - 0.5) * 0.25;
      const tip = hp(h, th + sweep + sway * 0.5, hl + lenC, 1 + vol * 0.4);
      const wL = hp(h, th - 0.17, hl - 0.06, 1 + vol * 0.7), wR = hp(h, th + 0.17, hl - 0.06, 1 + vol * 0.7);
      const pts: Pt[] = style === "curly" ? [wL.p, root.p, wR.p, lerpPt(wR.p, tip.p, 0.7), tip.p, lerpPt(wL.p, tip.p, 0.7)] : [wL.p, root.p, wR.p, tip.p];
      const lum = (() => { const c = parseInt(sp.hair.slice(1), 16); return (((c >> 16) & 255) * 0.3 + ((c >> 8) & 255) * 0.59 + (c & 255) * 0.11) / 255; })();
      shape(g, pts, { fill: hc, line: style === "short" ? undefined : lum > 0.4 ? d.SH(sp.hair, 0.55) : d.ink, lw: d.lw * (lum > 0.4 ? 0.6 : 0.85), seed: seed + 40 + i, round: style === "curly" ? 1 : 0.55, shade: d.flat ? null : { col: hcs, off: mul(d.sho, 0.8) } });
    }
  }
  if (style === "long" || style === "wavy") {
    // side locks framing the face
    for (const sx of [1, -1]) {
      const L = style === "long" ? 0.9 : 0.55;
      const a = hp(h, sx * 0.62, -0.3, 1 + vol), a2 = hp(h, sx * 1.35, -0.12, 1 + vol * 1.4), b = hp(h, sx * 1.4, 0.35, 1 + vol * 1.6);
      const c2 = hp(h, sx * 1.2, L, 1 + vol * 2.2);
      const dd = hp(h, sx * 0.95, L * 0.55, 1 + vol * 0.8), ee = hp(h, sx * 0.82, 0.05, 1 + vol * 0.5);
      if (a.depth < -0.05) continue;
      const sw = d.sway * 0.3 * h.xf.scale / 23;
      shape(g, [a.p, a2.p, [b.p[0] + sw * 0.5, b.p[1]], [c2.p[0] + sw, c2.p[1]], [dd.p[0] + sw * 0.3, dd.p[1]], ee.p], { fill: hc, line: d.ink, lw: d.lw * 0.9, seed: seed + 80 + sx, shade: d.flat ? null : { col: hcs, off: d.sho } });
    }
  }
  if (style === "baby") {
    const q = hp(h, 0.1, -0.48, 1.02);
    stroke(g, [q.p, [q.p[0] + 0.05 * h.xf.scale, q.p[1] - 0.05 * h.xf.scale], [q.p[0] + 0.02 * h.xf.scale, q.p[1] - 0.09 * h.xf.scale]], { w: d.lw, col: hc, seed: seed + 90 });
  }
}

function longHairBack(g: G, h: HeadCtx, sp: Spec, C: (c: string) => string, SH: (c: string, k?: number) => string, ink: string | undefined, lw: number, sway: number, t: number) {
  const S = h.xf.scale;
  const a = hp(h, PI * 0.5, -0.1, 1.15), b = hp(h, -PI * 0.5, -0.1, 1.15);
  const top = hp(h, PI, -0.45, 1.12);
  const sw = sway * 0.6 * S / 23 + Math.sin(t * 1.3 + sp.seed) * 0.01 * S;
  const pts: Pt[] = [a.p, top.p, b.p, [b.p[0] - 0.05 * S + sw, b.p[1] + 0.75 * S], [lerp(a.p[0], b.p[0], 0.5) + sw, lerp(a.p[1], b.p[1], 0.5) + 0.85 * S], [a.p[0] + 0.05 * S + sw, a.p[1] + 0.75 * S]];
  shape(g, pts, { fill: C(sp.hair), line: ink, lw, seed: sp.seed + 300, shade: { col: SH(sp.hair, 0.6), off: shadeOff(6) } });
}
