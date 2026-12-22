/** Hands, limbs and full-length figures (flat jointed drawings, posed by 2D angles). */
import { createCanvas, type Canvas } from "@napi-rs/canvas";
import { type G, type P, D, INK, at, brush, form, flat, curve, trace, dots, mix, ellipse, boil, rgba } from "./ink";
import { type Look, type Face, L, lit, sh, head, HAIR } from "./people";
import { clamp } from "../utilities/math";

const area = (p: P[]) => p.reduce((s, a, i) => { const b = p[(i + 1) % p.length]; return s + a[0] * b[1] - b[0] * a[1]; }, 0);
const orient = (p: P[]) => (area(p) < 0 ? p.slice().reverse() : p);
/** Several overlapping forms inked as one silhouette. */
export function union(g: G, paths: P[][], fill: string, ink: number, inner?: (q: G) => void, col = D.ink) {
  const ps = paths.map(orient), k = D.k;
  const all = () => { g.beginPath(); for (const p of ps) { p.forEach((q, i) => (i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1]))); g.closePath(); } };
  g.save();
  g.lineJoin = "round";
  if (ink > 0) { g.strokeStyle = col; g.fillStyle = col; g.lineWidth = (ink * 2) / k; all(); g.stroke(); }
  g.translate((D.reg[0] * 0.6) / k, (D.reg[1] * 0.6) / k);
  all(); g.fillStyle = fill; g.fill();
  if (inner) { g.clip(); inner(g); }
  g.restore();
}
/** Tapered tube along a joint chain. */
export function tube(pts: P[], w: number[], round = 1): P[] {
  const c = curve(pts, false, round, 6), n = c.length, A: P[] = [], B: P[] = [];
  for (let i = 0; i < n; i++) {
    const a = c[Math.max(0, i - 1)], b = c[Math.min(n - 1, i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
    const nx = -(b[1] - a[1]) / l, ny = (b[0] - a[0]) / l, u = (i / (n - 1)) * (w.length - 1), j = Math.min(w.length - 2, Math.floor(u)), h = (w[j] + (w[j + 1] - w[j]) * (u - j)) / 2;
    A.push([c[i][0] + nx * h, c[i][1] + ny * h]); B.push([c[i][0] - nx * h, c[i][1] - ny * h]);
  }
  const e = c[n - 1], s = c[0], cap = (q: P, from: P, to: P, h: number): P[] => { const a0 = Math.atan2(from[1] - q[1], from[0] - q[0]); return [1, 2, 3].map((i) => [q[0] + Math.cos(a0 - (i / 4) * Math.PI) * h, q[1] + Math.sin(a0 - (i / 4) * Math.PI) * h] as P); void to; };
  return [...A, ...cap(e, A[n - 1], B[n - 1], w[w.length - 1] / 2), ...B.reverse(), ...cap(s, B[0] && [2 * s[0] - A[0][0], 2 * s[1] - A[0][1]], A[0], w[0] / 2)];
}
const fing = (x: number, y: number, a: number, len: number, w: number, bend = 0, b2 = bend): P[] => {
  const r = (d: number) => (d * Math.PI) / 180, p1: P = [x + Math.sin(r(a)) * len * 0.45, y - Math.cos(r(a)) * len * 0.45];
  const p2: P = [p1[0] + Math.sin(r(a + bend)) * len * 0.32, p1[1] - Math.cos(r(a + bend)) * len * 0.32], p3: P = [p2[0] + Math.sin(r(a + bend + b2)) * len * 0.23, p2[1] - Math.cos(r(a + bend + b2)) * len * 0.23];
  return tube([[x, y], p1, p2, p3], [w * 1.05, w, w * 0.94, w * 0.72], 0.8);
};
export type HandPose = "open" | "relax" | "point" | "fist" | "cup" | "flat";
export type HandOpt = { spread?: number; curl?: number; sleeve?: string; back?: boolean; paint?: string | null; ink?: number; nails?: string; flip?: boolean; sl?: number; sil?: boolean };
/** A hand, wrist at the origin, fingers towards -y, thumb on the left (flip for the other hand). About 160 units long. */
export function hand(g: G, skin: string, pose: HandPose, o: HandOpt = {}) {
  const ink = o.ink ?? 6, sp = o.spread ?? 1, cu = o.curl ?? 0, base = lit(skin), S = sh(skin, 0.9);
  g.save();
  if (o.flip) g.scale(-1, 1);
  const palm: P[] = [[-22, 6], [-34, -22], [-40, -52], [-34, -80], [-8, -88], [18, -86], [38, -74], [40, -46], [32, -14], [22, 6]];
  const wrist = tube([[0, 46], [0, -10]], [46, 48]);
  let fs: P[][] = [];
  if (pose === "open" || pose === "relax" || pose === "cup") {
    const s = pose === "relax" ? 0.45 : pose === "cup" ? 0.3 : sp, c = pose === "relax" ? 16 : pose === "cup" ? -22 : cu;
    fs = [fing(-27, -74, -15 * s, 74, 20, c * 0.6), fing(-7, -82, -4 * s, 84, 21, c * 0.8), fing(14, -80, 7 * s, 78, 20, c), fing(32, -68, 20 * s, 60, 17, c * 1.1), fing(-30, -26, -30 - 26 * s, 74, 25, 16, 8)];
  } else if (pose === "point") fs = [fing(-26, -74, -2, 92, 21, 2), fing(-6, -80, 4, 34, 21, 60, 60), fing(14, -78, 6, 32, 20, 60, 60), fing(28, -66, 2, 26, 20, 20, 20), fing(-28, -30, -20, 56, 24, 40, 30)];
  else if (pose === "fist") fs = [fing(-26, -70, 0, 32, 23, 40, 60), fing(-6, -76, 2, 34, 23, 40, 60), fing(14, -74, 5, 32, 22, 40, 60), fing(28, -64, 2, 26, 21, 20, 20)];
  else fs = [tube([[-6, -60], [-2, -110], [2, -158]], [66, 58, 26]), fing(-26, -30, -24, 74, 24, 10)];
  union(g, [wrist, curve(boil(palm, 0.6, 3), true, 1), ...fs], base, ink, (q) => {
    const x = L.cur.side * (o.flip ? -1 : 1);
    flat(q, [[x * 14, 60], [x * 22, -20], [x * 16, -80], [x * 30, -180], [x * 90, -180], [x * 90, 60]], S, 0.6);
    if (L.cur.dot) dots(q, [-70, -180, 70, 60], [x * 20, 0], [x * -16, 0], 0.7, 0, S, L.cur.dot);
    if (o.paint) {
      // wet red, not a glove: it stops short of the wrist, runs in streaks and leaves skin showing
      flat(q, [[-110, -190], [80, -190], [80, -58], [42, -44], [30, -62], [18, -36], [16, 22], [10, 30], [4, 20], [2, -34], [-10, -46], [-16, -8], [-22, -4], [-26, -14], [-30, -44], [-60, -60], [-74, -52], [-110, -56]], o.paint, 0.75);
      if (L.cur.dot) dots(q, [-110, -190, 80, 30], [x * 34, 0], [x * -10, 0], 0.55, 0, "#6d0018", L.cur.dot);
      for (const [a, b, u, v, t] of [[-8, -64, 13, 6, 0.3], [21, -52, 8, 5, -0.2], [-24, -84, 5, 9, 0], [6, -112, 4, 8, 0.1], [27, -104, 4, 7, 0.2]] as number[][]) flat(q, ellipse(a, b, u, v, 9, t), x * a > 6 ? S : base, 1);
      for (const f of fs) { const m = f[Math.floor(f.length * 0.3)]; flat(q, ellipse(m[0] + x * 5, m[1] - 6, 3.2, 11), rgba("#ffb0b0", 0.8), 1); }
    }
  });
  const ln = (p: P[], s: number, k = 0.65) => { if (!o.sil) brush(g, p, ink * k, { seed: s, col: INK }); };
  if (pose === "open" || pose === "relax" || pose === "cup") {
    ln([[-17, -76], [-16, -88]], 201); ln([[4, -82], [4, -94]], 202); ln([[24, -78], [26, -90]], 203);
    if (!o.back) { ln([[-30, -60], [-6, -66], [18, -72], [36, -62]], 204, 0.5); ln([[-34, -50], [-10, -42], [4, -18], [2, 2]], 205, 0.6); ln([[-34, -52], [0, -52], [28, -40]], 206, 0.45); }
    else if (o.nails) for (const f of fs) { const m = f[Math.floor(f.length / 2)]; flat(g, ellipse(m[0], m[1] + 4, 6, 9), o.nails, 1); }
  } else if (pose === "fist") { union(g, [fing(-30, -28, 30, 62, 25, 26, 14)], base, ink * 0.8); ln([[-16, -58], [-15, -90]], 207); ln([[5, -62], [5, -95]], 208); ln([[24, -56], [25, -88]], 209); }
  else if (pose === "point") { ln([[-15, -78], [-14, -90]], 210); ln([[-14, -52], [-8, -58], [32, -52]], 211); ln([[5, -56], [6, -96]], 212); ln([[24, -54], [25, -88]], 213); if (o.nails) flat(g, ellipse(-28, -160, 6, 10), o.nails, 1); }
  if (o.sleeve) form(g, [[-34, 18], [34, 18], [44, 62], [46, o.sl ?? 400], [-46, o.sl ?? 400], [-44, 62]], lit(o.sleeve), { ink: ink * 1.05, seed: 214, round: 0.35, in: (q) => { const x = L.cur.side * (o.flip ? -1 : 1); flat(q, [[x * 6, 10], [x * 12, 200], [x * 4, 2000], [x * 80, 2000], [x * 80, 10]], sh(o.sleeve!), 0.4); if (L.cur.dot) dots(q, [-60, 0, 60, o.sl ?? 400], [x * 8, 0], [x * -26, 0], 0.7, 0, sh(o.sleeve!), L.cur.dot); } });
  g.restore();
}

export type Limb = [number, number]; // degrees from straight down (+ = towards screen right): upper, lower (absolute)
export type Pose = {
  face: Face; tilt?: number; headX?: number; headY?: number; lean?: number; width?: number; // width: shoulder width factor (0.55 = side view)
  armL?: Limb; armR?: Limb; legL?: Limb; legR?: Limb; hL?: HandPose; hR?: HandPose; hLr?: number; hRr?: number; frontArm?: "L" | "R" | "both" | "none";
  ink?: number; hood?: boolean; bare?: boolean; after?: (g: G, j: Joints) => void; mid?: (g: G, j: Joints) => void; dir?: 1 | -1; back?: (g: G, j: Joints) => void; paint?: string;
};
export type Joints = { neck: P; hL: P; hR: P; eL: P; eR: P; sL: P; sR: P; kL: P; kR: P; fL: P; fR: P };
const pol = (p: P, a: number, l: number): P => [p[0] + Math.sin((a * Math.PI) / 180) * l, p[1] + Math.cos((a * Math.PI) / 180) * l];
/** Full figure. Origin at the hips; about 1150 units tall (feet at y = +560, crown at y = -590). L/R are screen sides. */
export function figure(g: G, d: Look, p: Pose) {
  const ink = p.ink ?? 6, wf = p.width ?? 1, sw = d.shoulders * 0.62 * wf, hw = (d.lash ? 74 : 70) * (0.75 + 0.25 * wf);
  const lean = p.lean ?? 0, N = pol([0, 0], 180 + -lean, 330), nx = N[0], ny = N[1];
  const sL: P = [nx - sw, ny + 40], sR: P = [nx + sw, ny + 40];
  const aL = p.armL ?? [-8, -4], aR = p.armR ?? [8, 4], lL = p.legL ?? [-5, -3], lR = p.legR ?? [5, 3];
  const eL = pol(sL, aL[0], 176), eR = pol(sR, aR[0], 176), wL = pol(eL, aL[1], 158), wR = pol(eR, aR[1], 158);
  const hipL: P = [-hw * 0.5, 0], hipR: P = [hw * 0.5, 0];
  const kL = pol(hipL, lL[0], 262), kR = pol(hipR, lR[0], 262), fL = pol(kL, lL[1], 262), fR = pol(kR, lR[1], 262);
  const J: Joints = { neck: [nx, ny], hL: wL, hR: wR, eL, eR, sL, sR, kL, kR, fL, fR };
  const x = L.cur.side;
  const shadeTube = (pts: P[], w: number[], c: string, k = 1, seed = 1) => {
    const T = boil(tube(pts, w, 0.3), 0.3, seed);
    union(g, [T], sh(c, k), ink, (q) => {
      trace(q, T.map(([a, b]) => [a - x * w[0] * 0.36, b - 6] as P)); q.fillStyle = lit(c); q.fill();
      if (L.cur.dot && D.k > 0.28) dots(q, [Math.min(...T.map((r) => r[0])), Math.min(...T.map((r) => r[1])), Math.max(...T.map((r) => r[0])), Math.max(...T.map((r) => r[1]))], [pts[0][0] + x * w[0] * 0.2, 0], [pts[0][0] - x * w[0] * 0.3, 0], 0.55, 0, sh(c, k), L.cur.dot);
      const rim = x < 0 ? L.cur.rimA : L.cur.rimB;
      if (rim) brush(q, curve(pts, false, 0.3).map(([a, b]) => [a + x * w[w.length >> 1] * 0.42, b] as P), ink * 1.5, { col: rim, seed: 220 + seed, taper: [0.2, 0.4] });
    });
  };
  const slv = d.outfit === "tank" || d.outfit === "tee" ? d.skin : d.top, W0 = (d.lash ? 54 : 74) * (d.outfit === "robe" ? 1.5 : 1);
  const arm = (S: P, E: P, Wr: P, a: Limb, hp: HandPose, hr: number, left: boolean, patch = false) => {
    shadeTube([S, E, Wr], [W0 * 0.96, W0 * 0.98, W0 * 0.8, W0 * 0.84, d.outfit === "robe" ? W0 * 1.25 : W0 * 0.58], slv, 1, left ? 31 : 32);
    if (patch && wf > 0.8) { const dx = left ? 1 : -1, dark = left ? x < 0 : x > 0; flat(g, ellipse(S[0] + dx * W0 * 0.3, S[1] - W0 * 0.02, W0 * 0.34, W0 * 0.4), dark ? sh(slv) : lit(slv), 1); }
    at(g, Wr[0], Wr[1], 0.62, 180 - a[1] + hr, () => hand(g, d.skin, hp, { ink: ink * 0.85, flip: !left, back: true, paint: p.paint }));
    // cuff
    brush(g, [pol(Wr, a[1] + 90, W0 * 0.33), pol(Wr, a[1] - 90, W0 * 0.33)], ink * 0.9, { seed: 230, taper: [0, 0] });
  };
  const leg = (H: P, K: P, F: P, dir: number, seed: number) => {
    shadeTube([H, K, F], d.outfit === "dress" ? [78, 66, 46, 50, 28] : d.lash ? [92, 82, 58, 60, 42] : [104, 92, 68, 74, 52], d.outfit === "dress" ? d.skin : d.pants, 1, seed);
    const fx = (a: number, b: number): P => [F[0] + a * dir, F[1] + b];
    if (d.lash) form(g, [fx(-22, -14), fx(18, -16), fx(40, 14), fx(74, 40), fx(78, 50), fx(30, 50), fx(4, 26), fx(-14, 30), fx(-16, 50), fx(-26, 50)], lit("#2a1430"), { ink, seed: seed + 3, round: 0.3 });
    else {
      form(g, [fx(-32, -22), fx(22, -26), fx(34, 0), fx(70, 16), fx(86, 34), fx(84, 40), fx(-38, 40), fx(-38, 4)], lit("#f4f1ff"), { ink, seed: seed + 3, round: 0.5, in: (q) => { flat(q, [fx(-44, -30), fx(-8, -30), fx(-20, 44), fx(-44, 44)], lit("#ff2f7e"), 0.3); flat(q, [fx(-44, 14), fx(20, 22), fx(90, 26), fx(90, 50), fx(-44, 50)], sh("#f4f1ff", 0.8), 0.3); } });
      form(g, [fx(-42, 36), fx(90, 36), fx(88, 52), fx(-40, 52)], lit("#ffffff"), { ink: ink * 0.9, seed: seed + 4, round: 0.4 });
      for (let i = 0; i < 3; i++) brush(g, [fx(14 + i * 13, -12 + i * 9), fx(34 + i * 13, -2 + i * 7)], ink * 0.7, { seed: 236 + i });
    }
  };
  const dir = p.dir ?? ((p.face.turn ?? 0) < -0.2 ? -1 : 1), fa = p.frontArm ?? "both";
  p.back?.(g, J);
  if (fa === "R" || fa === "none") arm(sL, eL, wL, aL, p.hL ?? "relax", p.hLr ?? 0, true);
  if (fa === "L" || fa === "none") arm(sR, eR, wR, aR, p.hR ?? "relax", p.hRr ?? 0, false);
  const headAt = (fn: () => void) => at(g, nx + (p.headX ?? 0) + Math.sin((lean * Math.PI) / 180) * 60, ny - 74 + (p.headY ?? 0), 0.7, (p.tilt ?? 0) + lean * 0.4, fn);
  headAt(() => { g.save(); if ((p.face.turn ?? 0) < 0) g.scale(-1, 1); HAIR[d.style](g, d, Math.abs(p.face.turn ?? 0), "back", ink * 0.9); g.restore(); });
  if (d.outfit !== "robe") { leg(hipL, kL, fL, p.width && p.width < 0.8 ? dir : -1, 40); leg(hipR, kR, fR, p.width && p.width < 0.8 ? dir : 1, 44); }
  // neck and torso
  shadeTube([[nx, ny + 30], [nx + Math.sin((lean * Math.PI) / 180) * 40, ny - 40]], [d.lash ? 58 : 76, d.lash ? 54 : 72], d.skin, 1.2, 47);
  const flare = d.outfit === "robe" ? 560 : d.outfit === "dress" ? 250 : 34, fw = d.outfit === "robe" ? 190 : d.outfit === "dress" ? 130 : hw + 8;
  const T: P[] = [[nx - 34, ny - 6], [sL[0] - 20, sL[1] - 8], [sL[0] - 16, sL[1] + 70], [-hw * 1.16 + nx * 0.4, -96], [-fw, flare], [fw, flare], [hw * 1.16 + nx * 0.4, -96], [sR[0] + 16, sR[1] + 70], [sR[0] + 20, sR[1] - 8], [nx + 34, ny - 6]];
  form(g, T, lit(d.outfit === "tank" ? d.top : d.top), { ink, seed: 50, round: 0.5, in: (q) => {
    if (d.outfit === "hoodie" || d.outfit === "cardigan" || d.outfit === "suit") flat(q, [[nx - 30, ny - 10], [nx + 34, ny - 10], d.outfit === "hoodie" ? [nx * 0.6 + 6, -150] : [26 + nx * 0.3, 60], d.outfit === "hoodie" ? [nx * 0.6 - 2, -150] : [-22 + nx * 0.3, 60]], lit(d.topIn ?? "#ffffff"), 0);
    if (d.outfit === "tank") { flat(q, [[nx - 40, ny - 10], [nx + 40, ny - 10], [nx + 30, ny + 62], [nx - 30, ny + 62]], lit(d.skin), 0.6); for (const s of [-1, 1]) flat(q, [[nx + s * sw * 0.72, ny - 20], [nx + s * sw * 0.7, ny + 90], [nx + s * (sw + 60), ny + 120], [nx + s * (sw + 60), ny - 20]], lit(d.skin), 0.3); }
    const e = x * hw * 0.35;
    flat(q, [[nx + e, ny - 30], [e * 1.2 + nx * 0.5, -170], [e, flare + 20], [x * 400, flare + 20], [x * 400, ny - 30]], rgba(sh(d.top), 0.82), 0.4);
    if (L.cur.dot) dots(q, [-260 + nx, ny - 30, 260 + nx, flare], [e, 0], [e - x * 80, 0], 0.6, 0, sh(d.top), L.cur.dot);
    if (d.outfit === "robe") for (let i = -2; i <= 2; i++) brush(q, [[nx + i * 34, ny + 60], [i * 52, 160], [i * 66, 560]], ink * 0.9, { seed: 240 + i, col: mix(INK, "#5a3a8a", 0.5) });
    for (const [r, s, k] of [[L.cur.rimA, x, 1.8], [L.cur.rimB, -x, 1.4]] as [string | null, number, number][]) if (r) brush(q, (s < 0 ? T.slice(1, 5) : T.slice(5, 9)).map(([a, b]) => [a - s * 5, b + 3] as P), ink * k, { col: r, seed: 244, round: 0.5, taper: [0.2, 0.4] });
  } });
  if (d.belly) form(g, ellipse(nx * 0.3 + (p.width && p.width < 0.8 ? dir * 46 : 0), -96, 92 * d.belly, 104 * d.belly, 14), lit(d.topIn ?? "#ffffff"), { ink, seed: 58, in: (q) => { if (L.cur.dot) dots(q, [-160, -220, 160, 40], [x * 70, -20], [-x * 40, -160], 0.8, 0, sh(d.topIn ?? "#ffffff"), L.cur.dot); } });
  if (d.outfit === "robe") { form(g, [[nx - 60, ny - 12], [nx, ny + 22], [nx + 60, ny - 12], [nx + 78, ny + 22], [nx, ny + 60], [nx - 78, ny + 22]], lit(d.topIn ?? "#d01f3c"), { ink, seed: 51, round: 0.4 }); form(g, [[nx - 20, ny + 30], [nx + 20, ny + 30], [nx + 30, ny + 124], [nx - 30, ny + 124]], lit("#fffaf0"), { ink: ink * 0.8, seed: 52, round: 0 }); }
  if (d.outfit === "hoodie") form(g, [[nx - 74, ny - 22], [nx - 30, ny - 34], [nx + 34, ny - 34], [nx + 78, ny - 20], [nx + 52, ny + 26], [nx, ny + 46], [nx - 48, ny + 26]], sh(d.top, 0.75), { ink, seed: 53, round: 0.9 });
  if (d.outfit === "hoodie") { brush(g, [[nx * 0.6 + 2, -150], [4, 30]], ink * 0.8, { seed: 56, taper: [0, 0] }); brush(g, [[-hw - 4, 8], [0, 14], [hw + 4, 8]], ink * 0.8, { seed: 57, taper: [0, 0] }); for (const s of [-1, 1]) brush(g, [[s * 22, -76], [s * 58, -40], [s * 60, 6]], ink * 0.7, { seed: 59 + s }); }
  if (d.outfit === "suit") for (const s of [-1, 1]) form(g, [[nx + s * 30, ny - 10], [nx + s * 64, ny + 20], [nx + s * 58, ny + 70], [nx * 0.6 + s * 6, -130], [nx + s * 26, ny + 60]], sh(d.top, 0.35), { ink: ink * 0.8, seed: 54, round: 0 });
  p.mid?.(g, J);
  headAt(() => head(g, d, p.face, ink * 0.9, false));
  if (fa === "L" || fa === "both") arm(sL, eL, wL, aL, p.hL ?? "relax", p.hLr ?? 0, true, true);
  if (fa === "R" || fa === "both") arm(sR, eR, wR, aR, p.hR ?? "relax", p.hRr ?? 0, false, true);
  p.after?.(g, J);
}
/** Side-view walk: returns arm/leg angles for phase ph (0..1), facing dir. */
export function walk(ph: number, dir: 1 | -1, amp = 1) {
  const a = ph * Math.PI * 2, leg = (o: number): Limb => { const s = Math.sin(a + o), lift = Math.max(0, Math.cos(a + o)); return [dir * s * 28 * amp, dir * (s * 22 - 10 - lift * 46) * amp]; };
  const ar = (o: number): Limb => { const s = Math.sin(a + o); return [dir * s * 26 * amp, dir * (s * 26 + 22) * amp]; };
  return { legL: leg(0), legR: leg(Math.PI), armL: ar(Math.PI), armR: ar(0), bob: Math.abs(Math.cos(a)) * 14 * amp };
}
/** A small child, drawn from its own model sheet: round head, big eyes. Origin between the eyes; body hangs to y = 300. */
export function kid(g: G, skin: string, hair: string, top: string, f: Face, ink = 6, arms?: (g: G) => void) {
  const t = clamp(Math.abs(f.turn ?? 0)), fl = (f.turn ?? 0) < 0;
  form(g, [[-34, 74], [34, 74], [92, 108], [112, 190], [118, 330], [-118, 330], [-112, 190], [-92, 108]], lit(top), { ink, seed: 60, round: 0.7, in: (q) => { const x = L.cur.side; flat(q, [[x * 30, 60], [x * 40, 340], [x * 200, 340], [x * 200, 60]], sh(top), 0.3); if (L.cur.dot) dots(q, [-120, 70, 120, 330], [x * 34, 0], [x * -20, 0], 0.7, 0, sh(top), L.cur.dot); for (let i = 0; i < 4; i++) flat(q, [[-130, 140 + i * 52], [130, 140 + i * 52], [130, 158 + i * 52], [-130, 158 + i * 52]], rgba("#ffffff", 0.35)); } });
  g.save(); if (fl) g.scale(-1, 1);
  const d: Look = { skin, hair, hairHi: mix(hair, "#ffffff", 0.3), iris: "#5a3a1c", brow: 0.3, jaw: 0, style: "bald", top, outfit: "tee", pants: top, shoulders: 100 };
  form(g, [[-96, -10], [-94, 34], [-66, 74], [-18, 92], [26, 92], [70, 70], [92, 32], [94, -12], [84, -70], [40, -112], [-30, -114], [-82, -76]], lit(skin), { ink, seed: 61, in: (q) => { const x = L.cur.side * (fl ? -1 : 1); flat(q, [[x * 52, -120], [x * 40, 0], [x * 54, 40], [x * 20, 110], [x * 140, 110], [x * 140, -120]], sh(skin), 0.6); if (L.cur.dot) dots(q, [-100, -120, 100, 100], [x * 50, 0], [x * 10, 0], 0.7, 0, sh(skin), L.cur.dot); } });
  head; eye2(g, -38 + t * 16, 14, 25, -1, f, d, ink); eye2(g, 38 + t * 14, 14, 25 - t * 4, 1, f, d, ink);
  brush(g, [[2 + t * 22, 34], [10 + t * 26, 40], [0 + t * 22, 44]], ink * 0.7, { seed: 62 });
  mouth2(g, t * 20, 62, 15, f, d, ink);
  form(g, [[-100, 6], [-112, -56], [-74, -122], [-6, -142], [62, -126], [104, -66], [98, 4], [78, -48], [48, -66], [30, -44], [6, -72], [-22, -46], [-50, -70], [-78, -40]], lit(hair), { ink, seed: 63, round: 0.8, in: (q) => { if (L.cur.dot) dots(q, [-110, -140, 110, 0], [60, -130], [-60, -30], 0.6, -0.2, lit(d.hairHi), L.cur.dot); } });
  g.restore();
  arms?.(g);
}
import { eye as eye2, mouth as mouth2 } from "./people";
/** Swaddled baby, origin at the centre of the bundle. */
export function baby(g: G, skin: string, wrapCol: string, asleep: boolean, ink = 6, cry = 0) {
  form(g, [[-60, -92], [-88, -30], [-78, 60], [-36, 140], [30, 146], [74, 70], [86, -28], [56, -94], [0, -116]], lit(wrapCol), { ink, seed: 65, in: (q) => { const x = L.cur.side; flat(q, [[x * 30, -130], [x * 20, 160], [x * 120, 160], [x * 120, -130]], sh(wrapCol), 0.4); if (L.cur.dot) dots(q, [-90, -120, 90, 150], [x * 30, 0], [x * -30, 0], 0.6, 0, sh(wrapCol), L.cur.dot); } });
  form(g, ellipse(0, -44, 54, 52), lit(skin), { ink: ink * 0.9, seed: 66 });
  brush(g, [[-6, -100], [6, -84], [22, -92]], ink * 0.8, { seed: 67 });
  for (const s of [-1, 1]) { if (asleep || cry) brush(g, [[s * 34, -44], [s * 22, cry ? -52 : -36], [s * 10, -44]], ink * 0.8, { seed: 68 }); else { flat(g, ellipse(s * 21, -44, 9, 11), INK, 1); flat(g, ellipse(s * 21 - 3, -48, 3, 3), "#ffffff", 1); } flat(g, ellipse(s * 34, -26, 10, 6), rgba("#ff5b6e", 0.5), 1); }
  if (cry) form(g, ellipse(0, -14, 15, 15 * cry), "#5a0f2a", { ink: ink * 0.7, seed: 69 }); else brush(g, [[-8, -18], [0, -13], [8, -18]], ink * 0.7, { seed: 69 });
  brush(g, [[-74, 30], [-10, 56], [70, 0]], ink * 0.8, { seed: 70 }); brush(g, [[72, -14], [26, 36], [-50, 100]], ink * 0.8, { seed: 71 });
}
/** An arm for close shots: one inked silhouette from shoulder S through elbow E to wrist Wr, with the hand on the end. Bust units. */
let ARM: Canvas | null = null;
/** join: a point inside the torso, in the caller's units. The arm's ink and shading lift off towards it, so sleeve and shoulder are one shape. */
export function reach(g: G, d: Look, S: P, E: P, Wr: P, pose: HandPose, o: HandOpt & { rot?: number; w?: number; hs?: number; bareArm?: boolean; join?: P } = {}) {
  const w = o.w ?? (d.lash ? 74 : 92), ink = o.ink ?? 7, col = o.bareArm || d.outfit === "tank" ? d.skin : d.top, robe = d.outfit === "robe" ? 1.7 : 1;
  const T = boil(tube([S, E, Wr], [w * 1.12, w, w * 0.92 * robe, w * 0.95 * robe, w * 0.7 * robe], 0.45), 0.4, 81), x = L.cur.side;
  const a = (Math.atan2(Wr[1] - E[1], Wr[0] - E[0]) * 180) / Math.PI + 90, r = ((a - 90) * Math.PI) / 180;
  const off = o.paint ? 44 : 14; at(g, Wr[0] + Math.cos(r) * off, Wr[1] + Math.sin(r) * off, o.hs ?? (d.lash ? 0.92 : 1.05), a + (o.rot ?? 0), () => hand(g, d.skin, pose, { ...o, ink: ink * 0.9, sleeve: undefined }));
  const cap = ellipse(E[0], E[1], w * 0.5, w * 0.5, 32); // a round elbow however tightly the arm folds
  const capS = ellipse(S[0], S[1], w * 0.575, w * 0.575, 32);
  const arm = (g: G) => union(g, [T, cap, capS], sh(col), ink, (q) => {
    // shadow edge, then a band of dots, then full light: each is the same limb slid towards the light
    const slide = (dx: number, dy: number) => { for (const t of [T, cap, capS]) { trace(q, t.map(([p, v]) => [p - x * w * dx, v - w * dy] as P)); q.fillStyle = lit(col); q.fill(); } }; slide(0.26, 0.1);
    const xs = T.map((p) => p[0]), ys = T.map((p) => p[1]);
    if (L.cur.dot) { const m = w; dots(q, [Math.min(...xs) - m, Math.min(...ys) - m, Math.max(...xs) + m, Math.max(...ys) + m], [0, 0], [1, 0], 0.5, 0.5, sh(col), L.cur.dot); slide(0.52, 0.24); }
    const rim = x < 0 ? L.cur.rimA : L.cur.rimB; if (rim) brush(q, curve([S, E, Wr], false, 0.45).map(([p, v]) => [p + x * w * 0.42, v] as P), ink * 1.7, { col: rim, seed: 82, taper: [0.2, 0.4] });
  });
  if (!o.join) arm(g);
  else {
    const cw = g.canvas.width, ch = g.canvas.height, l = Math.hypot(o.join[0] - S[0], o.join[1] - S[1]) || 1;
    if (!ARM || ARM.width !== cw || ARM.height !== ch) ARM = createCanvas(cw, ch);
    const q = ARM.getContext("2d"), jx = S[0] + ((o.join[0] - S[0]) / l) * w * 0.72, jy = S[1] + ((o.join[1] - S[1]) / l) * w * 0.72;
    q.setTransform(1, 0, 0, 1, 0, 0); q.clearRect(0, 0, cw, ch); q.setTransform(g.getTransform());
    arm(q);
    // this canvas version clips destination-out fills to positive local coordinates, so erase in device pixels
    const m = g.getTransform(), X = m.a * jx + m.c * jy + m.e, Y = m.b * jx + m.d * jy + m.f, R = w * Math.hypot(m.a, m.b);
    q.setTransform(1, 0, 0, 1, 0, 0);
    const fr = q.createRadialGradient(X, Y, R * 0.8, X, Y, R * 0.92); fr.addColorStop(0, "rgba(0,0,0,1)"); fr.addColorStop(1, "rgba(0,0,0,0)");
    q.globalCompositeOperation = "destination-out"; q.fillStyle = fr; q.fillRect(0, 0, cw, ch); q.globalCompositeOperation = "source-over";
    g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.drawImage(ARM, 0, 0); g.restore();
  }
  const n: P = [Math.cos(r + Math.PI / 2), Math.sin(r + Math.PI / 2)], cw = w * 0.36 * robe;
  if (col !== d.skin) brush(g, [[Wr[0] - n[0] * cw, Wr[1] - n[1] * cw], [Wr[0] + n[0] * cw, Wr[1] + n[1] * cw]], ink, { seed: 83, taper: [0, 0] });
  brush(g, [[E[0] - w * 0.3, E[1] - 8], [E[0], E[1] - 2], [E[0] + w * 0.1, E[1] - 14]], ink * 0.7, { seed: 84 });
}
