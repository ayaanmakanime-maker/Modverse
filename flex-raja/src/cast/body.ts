/**
 * Full figures. Drawn, jointed 2D rigs: hands and feet are placed where they touch, elbows and knees follow (ik), cloth is
 * drawn from the joints with a drag term. Units match the heads (head about 320 tall). Origin at the hips, y down.
 */
import { type G, type P, D, INK, PAL, at, brush, circ, clamp, curve, dab, ellipse, flat, hash, ik, lerp, lettering, mix, openEdge, paint, rgba, shadeOf, trace, tube } from "../core/paint";
import { type Face } from "./face";
import * as HD from "./heads";
import { hand, bandaged, HP, type HandSpec } from "./hands";
import { garland } from "../props/flowers";

export type Joints = { neck: P; hip: P; sL: P; sR: P; eL: P; eR: P; wL: P; wR: P; kL: P; kR: P; fL: P; fR: P; aL: number; aR: number; gL: P; gR: P };
export type Body = {
  hip?: P; neck?: P; sh?: [number, number]; w?: number; // shoulder lift, torso width (1 = front, .7 = turned)
  hL?: P; hR?: P; bL?: number; bR?: number; fL?: P; fR?: P; kL?: number; kR?: number; // targets and bend sides (screen left/right limbs)
  handL?: HandSpec | "none"; handR?: HandSpec | "none"; rL?: number; rR?: number; flipL?: boolean; flipR?: boolean;
  behind?: "" | "L" | "R" | "LR"; dL?: number; dR?: number; toe?: number; // arms behind the torso; shoe direction (-1, 0, 1); toe pitch
  head?: { x?: number; y?: number; r?: number; s?: number } | null; face?: Face; drag?: number; ink?: number; bare?: boolean; noLegs?: boolean; armsOnly?: boolean; samosa?: boolean; torn?: number; noGarland?: boolean; print?: boolean; noL?: boolean; noR?: boolean; absL?: number; absR?: number;
  inL?: (g: G) => void; inR?: (g: G) => void; // prop held in a hand: drawn at the wrist, hand axes, before the fingers
  hips?: (g: G, j: Joints) => void; mid?: (g: G, j: Joints) => void; back?: (g: G, j: Joints) => void; after?: (g: G, j: Joints) => void;
};
export type Costume = {
  skin: string; sleeve: string; sleeveHot?: string; short?: boolean; cuff?: string; pants: string; shoe?: (g: G, p: P, d: number, r: number, ink: number, bare: boolean) => void;
  sw: number; neckY: number; arm: [number, number]; armW: number; leg: [number, number]; legW: number; hipW: number; headS: number; headY: number; hs: number; nails?: string; neckW: number; ring?: boolean; bangles?: string; wrapR?: boolean;
  head: (g: G, e: Face, o?: { ink?: number }) => void; headBack?: (g: G, e: Face, ink?: number) => void;
  torso: (g: G, j: Joints, p: Body, ink: number) => void; bandR?: boolean;
};
export function joints(c: Costume, p: Body): Joints {
  const hip = p.hip ?? [0, 0], neck: P = p.neck ?? [hip[0], hip[1] + c.neckY], w = p.w ?? 1, sh = p.sh ?? [0, 0];
  const dx = neck[0] - hip[0], dy = neck[1] - hip[1], l = Math.hypot(dx, dy) || 1, ux = -dy / l, uy = dx / l; // across the shoulders
  const S = (s: number, up: number): P => [neck[0] + ux * s * c.sw * w - (dx / l) * (44 - up), neck[1] + uy * s * c.sw * w - (dy / l) * (44 - up)];
  const sL = S(-1, sh[0]), sR = S(1, sh[1]);
  const A = ik(sL, p.hL ?? [sL[0] - 40, sL[1] + c.arm[0] + c.arm[1] - 14], c.arm[0], c.arm[1], p.bL ?? 1), B = ik(sR, p.hR ?? [sR[0] + 40, sR[1] + c.arm[0] + c.arm[1] - 14], c.arm[0], c.arm[1], p.bR ?? -1);
  const gL: P = [hip[0] - c.hipW * 0.5 * (0.6 + 0.4 * w), hip[1] + 20], gR: P = [hip[0] + c.hipW * 0.5 * (0.6 + 0.4 * w), hip[1] + 20], Lg = c.leg[0] + c.leg[1];
  const K = ik(gL, p.fL ?? [gL[0] - 18, gL[1] + Lg - 6], c.leg[0], c.leg[1], p.kL ?? 1), Q = ik(gR, p.fR ?? [gR[0] + 18, gR[1] + Lg - 6], c.leg[0], c.leg[1], p.kR ?? -1);
  const an = (a: P, b: P) => (Math.atan2(b[1] - a[1], b[0] - a[0]) * 180) / Math.PI + 90;
  return { neck, hip, sL, sR, eL: A.m, wL: A.e, eR: B.m, wR: B.e, kL: K.m, fL: K.e, kR: Q.m, fR: Q.e, aL: an(A.m, A.e), aR: an(B.m, B.e), gL, gR };
}
export function limb(g: G, a: P, b: P, c: P, w: number[], col: string, ink: number, seed: number, open = 0, hc?: string) {
  const m0: P = [lerp(a[0], b[0], 0.7), lerp(a[1], b[1], 0.7)], m1: P = [lerp(b[0], c[0], 0.3), lerp(b[1], c[1], 0.3)];
  const v1 = [a[0] - b[0], a[1] - b[1]], v2 = [c[0] - b[0], c[1] - b[1]], l1 = Math.hypot(v1[0], v1[1]) || 1, l2 = Math.hypot(v2[0], v2[1]) || 1, cs = (v1[0] * v2[0] + v1[1] * v2[1]) / (l1 * l2);
  const nx = v1[0] / l1 + v2[0] / l2, ny = v1[1] / l1 + v2[1] / l2, n = Math.hypot(nx, ny) || 1, W = w[2], bend = clamp((cs + 1) * 0.9);
  const B: P = [b[0] + (nx / n) * W * 0.1 * bend, b[1] + (ny / n) * W * 0.1 * bend];
  if (cs > -0.05) { // folded past a right angle: two overlapping pieces, forearm in front, so the outline never crosses itself
    const an = (p: P, q: P) => (Math.atan2(q[1] - p[1], q[0] - p[0]) * 180) / Math.PI, up = tube([a, m0, b], [w[0], w[1], W * 1.04], 0.8, 6), lo = tube([b, m1, c], [W * 1.02, w[3], w[4]], 0.8, 6);
    paint(g, up, col, { hc, ink: open ? 0 : ink, seed, sz: w[1], round: 0, boil: 0.3, ang: an(a, b) }); if (open) openEdge(g, up, 13, open * 1.6, ink, seed + 1);
    paint(g, lo, col, { hc, ink: 0, seed: seed + 5, sz: w[3], round: 0, boil: 0.3, ang: an(b, c) }); openEdge(g, lo, 13, 0.14, ink, seed + 6); return;
  }
  const spine = [a, m0, B, m1, c], t = tube(spine, w, 0.8, 6);
  paint(g, t, col, { hc, ink: open ? 0 : ink, seed, sz: w[1], round: 0, boil: 0.3, ang: (Math.atan2(c[1] - a[1], c[0] - a[0]) * 180) / Math.PI });
  if (open) openEdge(g, t, 25, open, ink, seed + 1);
  // one soft crease where the joint closes
  if (bend > 0.7) brush(g, [[B[0] + (nx / n) * W * 0.4, B[1] + (ny / n) * W * 0.4], [B[0] + (nx / n) * W * 0.1, B[1] + (ny / n) * W * 0.1]], ink * 0.62, { seed: seed + 3, taper: [0.02, 0.95], heavy: 0 });
}
export function person(g: G, c: Costume, p: Body, J = joints(c, p)): Joints {
  const ink = p.ink ?? 6.5, be = p.behind ?? "";
  const arm = (L: boolean) => {
    if (L ? p.noL : p.noR) return;
    const S = L ? J.sL : J.sR, E = L ? J.eL : J.eR, W = L ? J.wL : J.wR, a = L ? J.aL : J.aR, h = (L ? p.handL : p.handR) ?? HP.relax, ab = L ? p.absL : p.absR, r = ab !== undefined ? ab - a : (L ? p.rL : p.rR) ?? 0, inn = L ? p.inL : p.inR, w = c.armW, sd = L ? 500 : 520;
    const flip = (L ? p.flipL : p.flipR) ?? !L;
    const drawHand = () => at(g, W[0], W[1], c.hs, a + r, () => { inn?.(g); if (h === "none") return; if (!L === false && c.bandR && !p.print) { bandaged(g, { ink: ink * 0.9, tail: p.drag ?? 0, flip }); return; } hand(g, c.skin, h, { ink: ink * 0.9, flip, nails: c.nails, stain: c.nails ? "#d11a8a" : undefined, ring: c.ring && L, wrap: c.wrapR && !L }); if (c.bangles) for (let i = 0; i < 4; i++) brush(g, [[-w * 0.33, 14 + i * 9], [0, 20 + i * 9], [w * 0.33, 14 + i * 9]], 8, { col: i === 1 ? PAL.gold : c.bangles, seed: sd + 30 + i, taper: [0, 0] }); });
    if (c.short) { limb(g, S, E, W, [w * 0.8, w * 0.84, w * 0.78, w * 0.74, w * 0.52], c.skin, ink, sd, 0.02); drawHand(); const m: P = [lerp(S[0], E[0], 0.72), lerp(S[1], E[1], 0.72)]; limb(g, S, [lerp(S[0], m[0], 0.5), lerp(S[1], m[1], 0.5)], m, [w * 1.06, w * 1.08, w * 1.06, w * 1.08, w * 1.1], c.sleeve, ink, sd + 7, 0.3, c.sleeveHot); }
    else { drawHand(); limb(g, S, E, W, [w * 1.02, w, w * 0.94, w * 0.88, w * 0.74], c.sleeve, ink, sd, 0.17, c.sleeveHot); if (c.cuff) { const d = [Math.sin((a * Math.PI) / 180), -Math.cos((a * Math.PI) / 180)], n = [d[1], -d[0]], q = w * 0.4; paint(g, [[W[0] - n[0] * q - d[0] * 14, W[1] - n[1] * q - d[1] * 14], [W[0] + n[0] * q - d[0] * 14, W[1] + n[1] * q - d[1] * 14], [W[0] + n[0] * q + d[0] * 5, W[1] + n[1] * q + d[1] * 5], [W[0] - n[0] * q + d[0] * 5, W[1] - n[1] * q + d[1] * 5]], c.cuff, { ink: ink * 0.75, seed: sd + 12, round: 0 }); } }
  };
  if (p.armsOnly) { arm(true); arm(false); p.after?.(g, J); return J; }
  p.back?.(g, J);
  if (be.includes("L")) arm(true); if (be.includes("R")) arm(false);
  const hx = J.neck[0] + (p.head?.x ?? 0), hy = J.neck[1] + c.headY + (p.head?.y ?? 0), hd = (fn: () => void) => { if (p.head !== null) at(g, hx, hy, c.headS * (p.head?.s ?? 1), p.head?.r ?? 0, fn); };
  hd(() => c.headBack?.(g, p.face ?? {}, ink));
  if (!p.noLegs) for (const L of [true, false]) { const [G0, K, F] = L ? [J.gL, J.kL, J.fL] : [J.gR, J.kR, J.fR], w = c.legW, d = (L ? p.dL : p.dR) ?? (L ? -1 : 1), sr = (Math.atan2(F[1] - K[1], F[0] - K[0]) * 180) / Math.PI - 90; c.shoe?.(g, F, d, clamp(sr, -110, 110) + (p.toe ?? 0) * d, ink, !!p.bare); limb(g, G0, K, F, [w * 1.12, w, w * 0.8, w * 0.74, w * 0.56], c.pants, ink, L ? 540 : 560, 0.04); }
  // neck
  paint(g, tube([[J.neck[0], J.neck[1] + 34], [lerp(J.neck[0], hx, 0.5), J.neck[1] - 20], [hx, hy + 80 * c.headS]], [c.neckW * 1.15, c.neckW, c.neckW * 0.96], 1), c.skin, { ink, seed: 580, sz: c.neckW, shade: 1.6, hot: 0.2 });
  p.hips?.(g, J);
  c.torso(g, J, p, ink);
  p.mid?.(g, J);
  hd(() => c.head(g, p.face ?? {}, { ink: ink * 1.02 }));
  if (!be.includes("L")) arm(true); if (!be.includes("R")) arm(false);
  p.after?.(g, J);
  return J;
}
/** Point across the body: u along hip→neck (0..1), v sideways in local units. */
export const bodyPt = (J: Joints, u: number, v: number): P => { const dx = J.neck[0] - J.hip[0], dy = J.neck[1] - J.hip[1], l = Math.hypot(dx, dy) || 1; return [J.hip[0] + dx * u + (-dy / l) * v, J.hip[1] + dy * u + (dx / l) * v]; };

const mojari = (col: string, trim: string) => (g: G, p: P, d: number, r: number, ink: number, bare: boolean) => at(g, p[0], p[1], 1, r, () => {
  if (bare) { barefoot(g, d, "#a85e38", ink); return; }
  const s = d || 1, k = d ? 1 : 0.6; paint(g, [[-24 * s, -20], [20 * s, -20], [40 * s * k, 2], [78 * s * k, 12], [96 * s * k, -6], [92 * s * k, 22], [60 * s * k, 32], [-26 * s, 32], [-32 * s, 6]], col, { ink, seed: 590, sz: 44 }); brush(g, [[-4 * s, -16], [22 * s, 2], [58 * s * k, 14]], ink * 0.7, { col: trim, seed: 591 });
});
export function barefoot(g: G, d: number, skin: string, ink: number) { const s = d || 1; paint(g, [[-20 * s, -26], [16 * s, -26], [34 * s, 2], [70 * s, 14], [84 * s, 26], [60 * s, 34], [-22 * s, 34], [-28 * s, 8]], skin, { ink, seed: 592, sz: 44 }); for (let i = 0; i < 4; i++) flat(g, ellipse((80 - i * 11) * s, 18 - i * 2.4, 6 - i * 0.6, 5), mix(skin, "#ffe6cf", 0.5), 1); }
const blackShoe = (g: G, p: P, d: number, r: number, ink: number, bare: boolean) => at(g, p[0], p[1], 1, r, () => { if (bare) { barefoot(g, d, "#a85e38", ink); return; } const s = d || 1, k = d ? 1 : 0.62; paint(g, [[-28 * s, -22], [24 * s, -22], [44 * s * k, 2], [84 * s * k, 12], [96 * s * k, 30], [-34 * s, 30], [-36 * s, 4]], "#2b2140", { ink, seed: 593, sz: 46, hc: "#8c86c8" }); flat(g, [[-36 * s, 26], [98 * s * k, 26], [96 * s * k, 35], [-34 * s, 35]], INK, 0); });

/* ---------- रघु: purple wedding bandhgala ---------- */
export const BANDH = "#7a2f9e";
export const raghuC: Costume = {
  skin: HD.RAGHU.skin, sleeve: BANDH, sleeveHot: "#d667c9", cuff: PAL.gold, pants: "#efe0c4", shoe: mojari("#b5531f", PAL.gold), sw: 96, neckY: -290, arm: [172, 158], armW: 74, leg: [250, 240], legW: 92, hipW: 96, headS: 0.94, headY: -128, hs: 0.86, neckW: 66, bandR: true,
  head: HD.raghu, headBack: HD.raghuBack,
  torso: (g, J, p, ink) => {
    const B = (u: number, v: number) => bodyPt(J, u, v), w = p.w ?? 1, dr = (p.drag ?? 0) * 30, k = 0.55 + 0.45 * w;
    const T: P[] = [B(1.03, -30), [J.sL[0] - 6, J.sL[1] - 24], [J.sL[0] - 20, J.sL[1] + 30], B(0.5, -80 * k), B(0.24, -72 * k), [B(-0.02, -88 * k)[0] + dr * 0.4, B(-0.02, -88 * k)[1]], [B(-0.3, -108 * k)[0] + dr, B(-0.3, -108 * k)[1]], [B(-0.33, 0)[0] + dr, B(-0.33, 0)[1]], [B(-0.3, 108 * k)[0] + dr, B(-0.3, 108 * k)[1]], [B(-0.02, 88 * k)[0] + dr * 0.4, B(-0.02, 88 * k)[1]], B(0.24, 72 * k), B(0.5, 80 * k), [J.sR[0] + 20, J.sR[1] + 30], [J.sR[0] + 6, J.sR[1] - 24], B(1.03, 30)];
    paint(g, T, BANDH, { ink: ink * 1.05, seed: 600, sz: 170, round: 0.55, hc: "#d667c9", ang: 84, in: (g) => {
      for (let i = -3; i <= 3; i++) { const a = B(-0.26, i * 32 * k); flat(g, circ(a[0] + dr, a[1], 9), PAL.gold, 1); flat(g, circ(a[0] + dr, a[1], 4), PAL.rani, 1); }
      const h0 = B(-0.21, -130), h1 = B(-0.21, 130); brush(g, [[h0[0] + dr, h0[1]], [h1[0] + dr, h1[1]]], ink * 0.8, { col: PAL.gold, seed: 601, taper: [0, 0] });
      for (const s of [-1, 1]) { brush(g, [B(0.72, s * 74), B(0.46, s * 40), B(0.3, s * 44)], ink * 0.7, { seed: 602 + s, taper: [0.1, 0.7] }); brush(g, [B(0.2, s * 60), B(0.02, s * 48), [B(-0.2, s * 60)[0] + dr, B(-0.2, s * 60)[1]]], ink * 0.6, { seed: 604 + s, taper: [0.2, 0.7] }); }
    } });
    const vx = (w < 0.9 ? 16 : 0) * Math.sign(p.face?.t ?? 1); brush(g, [B(1, vx), B(0.5, vx * 1.3), [B(-0.3, vx)[0] + dr, B(-0.3, vx)[1]]], ink * 0.8, { seed: 606, taper: [0, 0.1] });
    for (let i = 0; i < 5; i++) { const b = B(0.86 - i * 0.2, vx * 1.2 - 14); flat(g, circ(b[0], b[1], 9.5), INK, 1); flat(g, circ(b[0], b[1], 7), "#ffc23a", 1); flat(g, circ(b[0] - 2, b[1] - 2, 2.4), "#fff3c4", 1); }
    const c0 = B(1.13, -36), c1 = B(1.13, 36), c2 = B(0.97, 44), c3 = B(0.97, -44); paint(g, [c0, B(1.09, 0), c1, c2, B(0.93, 0), c3], BANDH, { ink, seed: 607, sz: 40, round: 0.5 }); brush(g, [B(1.1, -34), B(1.06, 0), B(1.1, 34)], ink * 0.7, { col: PAL.gold, seed: 608, taper: [0, 0] });
    if (!p.noGarland) { const s = 1; garland(g, [[J.sR[0] - 22 * s, J.sR[1] - 32], [B(0.55, 34 * k)[0] + dr * 0.4, B(0.55, 34 * k)[1]], [B(0.16, -34 * k)[0] + dr * 0.8, B(0.16, -34 * k)[1] + 6], [B(-0.02, -92 * k)[0] + dr, B(-0.02, -92 * k)[1]]], 28, 7, { ink: ink * 0.7 }); }
  },
};
/* ---------- आई: indigo sari, rani blouse ---------- */
export const aaiC: Costume = {
  skin: HD.AAI.skin, sleeve: "#d02a78", sleeveHot: "#ff7fae", short: true, pants: "#30409f", sw: 88, neckY: -250, arm: [146, 138], armW: 84, leg: [220, 214], legW: 100, hipW: 120, headS: 0.92, headY: -116, hs: 0.8, nails: "#e0189a", neckW: 72, bangles: "#12a05a",
  head: HD.aai, headBack: HD.aaiBack,
  torso: (g, J, p, ink) => {
    const B = (u: number, v: number) => bodyPt(J, u, v), dr = (p.drag ?? 0) * 30, IN = "#30409f", GO = "#ffb52b";
    if (!p.noLegs) { const y = J.hip[1] + 440; const sk: P[] = [B(0.24, -112), [J.hip[0] - 142, J.hip[1] + 60], [J.hip[0] - 150 + dr * 0.6, y - 120], [J.hip[0] - 162 + dr, y], [J.hip[0] - 60 + dr, y + 12], [J.hip[0] + 50 + dr, y + 6], [J.hip[0] + 158 + dr, y], [J.hip[0] + 146 + dr * 0.6, y - 120], [J.hip[0] + 138, J.hip[1] + 60], B(0.24, 112)];
      for (const s of [-1, 1]) paint(g, [[J.hip[0] + s * 66 - 40, y - 6], [J.hip[0] + s * 66 + 40, y - 6], [J.hip[0] + s * 66 + 50, y + 28], [J.hip[0] + s * 66 - 50, y + 28]], HD.AAI.skin, { ink, seed: 620 + s });
      paint(g, sk, IN, { ink: ink * 1.05, seed: 622, sz: 260, round: 0.6, hc: "#7f8fe8", ang: 86, in: (g) => { for (let i = -3; i <= 3; i++) brush(g, [[J.hip[0] + i * 26, J.hip[1] + 40], [J.hip[0] + i * 32 + dr * 0.5, J.hip[1] + 240], [J.hip[0] + i * 46 + dr, y + 10]], ink * 0.65, { seed: 624 + i, taper: [0.4, 0.05] }); brush(g, [[J.hip[0] - 190 + dr, y - 26], [J.hip[0] + dr, y - 16], [J.hip[0] + 190 + dr, y - 26]], 26 * D.k, { col: GO, seed: 632, taper: [0, 0], wob: 0.1 }); for (let i = -6; i <= 6; i++) flat(g, circ(J.hip[0] + i * 26 + dr, y - 20, 6), "#c21f3a", 1); } }); }
    const T: P[] = [B(1.02, -34), [J.sL[0] - 4, J.sL[1] - 22], [J.sL[0] - 22, J.sL[1] + 34], B(0.42, -112), B(0.1, -126), B(-0.08, -122), B(-0.08, 122), B(0.1, 126), B(0.42, 112), [J.sR[0] + 22, J.sR[1] + 34], [J.sR[0] + 4, J.sR[1] - 22], B(1.02, 34)];
    paint(g, T, "#d02a78", { ink: ink * 1.05, seed: 634, sz: 180, round: 0.7, in: (g) => { flat(g, [B(0.34, -140), B(0.3, 140), B(0.12, 140), B(0.14, -140)], HD.AAI.skin, 0.4); flat(g, [B(1.04, -30), B(0.88, 0), B(1.04, 30)], HD.AAI.skin, 0.6); } });
    // pallu across the chest, thrown over the far shoulder
    paint(g, [B(0.08, -132), B(0.3, -126), B(0.62, -78), [J.sR[0] - 52, J.sR[1] - 36], [J.sR[0] + 22, J.sR[1] - 30], [J.sR[0] + 30, J.sR[1] + 22], B(0.5, 84), B(0.16, 128), B(-0.1, 130), B(-0.14, 0), B(-0.1, -130)], IN, { ink, seed: 636, sz: 190, round: 0.7, hc: "#7f8fe8", ang: 130, in: (g) => { for (let i = 0; i < 5; i++) brush(g, [B(0.02 + i * 0.05, -130), B(0.36 + i * 0.05, -20 + i * 12), [J.sR[0] - 40 + i * 14, J.sR[1] - 30]], ink * 0.6, { seed: 638 + i, taper: [0.2, 0.3] }); } });
    brush(g, [B(0.3, -124), B(0.62, -76), [J.sR[0] - 48, J.sR[1] - 34]], 17 * D.k, { col: GO, seed: 644, taper: [0, 0], wob: 0.08 }); brush(g, [B(0.3, -124), B(0.62, -76), [J.sR[0] - 48, J.sR[1] - 34]], 4 * D.k, { col: "#c21f3a", seed: 645, taper: [0, 0] });
    // green bangles are drawn with the arms in after()
  },
};
/* ---------- भाऊ: butter-white safari suit ---------- */
export const SAFARI = "#f3efe4";
export const badgeAt = (J: Joints): P => bodyPt(J, 0.66, 74);
export const bhauC: Costume = {
  skin: HD.BHAU.skin, sleeve: SAFARI, sleeveHot: "#ffffff", short: true, pants: SAFARI, shoe: blackShoe, sw: 122, neckY: -300, arm: [164, 150], armW: 98, leg: [224, 214], legW: 124, hipW: 130, headS: 0.9, headY: -124, hs: 0.88, neckW: 104, ring: true,
  head: HD.bhau,
  torso: (g, J, p, ink) => {
    const B = (u: number, v: number) => bodyPt(J, u, v), dr = (p.drag ?? 0) * 24, by = Math.sin(D.d * 0.8) * 2;
    const T: P[] = [B(1.02, -44), [J.sL[0] - 4, J.sL[1] - 28], [J.sL[0] - 26, J.sL[1] + 36], B(0.5, -142), B(0.2, -170 - by), B(-0.04, -160), [B(-0.2, -140)[0] + dr, B(-0.2, -140)[1]], [B(-0.24, 0)[0] + dr, B(-0.24, 0)[1]], [B(-0.2, 140)[0] + dr, B(-0.2, 140)[1]], B(-0.04, 160), B(0.2, 170 + by), B(0.5, 142), [J.sR[0] + 26, J.sR[1] + 36], [J.sR[0] + 4, J.sR[1] - 28], B(1.02, 44)];
    paint(g, T, SAFARI, { ink: ink * 1.1, seed: 650, sz: 250, round: 0.7, sc: "#a99ccf", hc: "#ffffff", ang: 80, in: (g) => {
      flat(g, [B(0.2, 180), B(0.3, 60), B(0.06, 30), B(-0.3, 60), B(-0.3, 200)], rgba("#8d80bd", 0.28), 1); dab(g, B(0.34, -84)[0], B(0.34, -84)[1], 90, 26, -70, "#ffffff", 0.95, 651, 14);
      for (const s of [-1, 1]) brush(g, [B(0.06, s * 150), B(0.12, s * 96), B(0.1, s * 60)], ink * 0.6, { seed: 652 + s, taper: [0.1, 0.8] });
    } });
    brush(g, [B(0.94, 0), B(0.3, 6), [B(-0.22, 0)[0] + dr, B(-0.22, 0)[1]]], ink * 0.8, { seed: 654, taper: [0, 0] });
    for (let i = 0; i < 4; i++) { const b = B(0.24 - i * 0.14, 15); flat(g, circ(b[0], b[1], 8), INK, 1); flat(g, circ(b[0], b[1], 5.5), "#e8dcc0", 1); }
    for (const [s, u] of [[-1, 0.66], [-1, 0.06], [1, 0.06]] as [number, number][]) { const pc = B(u, s * 76), w = 40, h = 50; paint(g, [[pc[0] - w, pc[1] - h * 0.6], [pc[0] + w, pc[1] - h * 0.6], [pc[0] + w, pc[1] + h * 0.7], [pc[0] - w, pc[1] + h * 0.7]], SAFARI, { ink: ink * 0.75, seed: 656 + s, sc: "#a99ccf", round: 0.15, sz: 60 }); brush(g, [[pc[0] - w, pc[1] - h * 0.2], [pc[0], pc[1] - h * 0.02], [pc[0] + w, pc[1] - h * 0.2]], ink * 0.7, { seed: 658, taper: [0, 0] }); }
    // three mobiles: two riding in the breast pocket, one in the hand
    const pk = B(0.66, -76); for (const [dx, r, c] of [[-20, -8, "#2b2140"], [14, 7, "#c21f3a"]] as [number, number, string][]) at(g, pk[0] + dx, pk[1] - 40, 1, r, () => { paint(g, [[-14, -26], [14, -26], [14, 24], [-14, 24]], c, { ink: ink * 0.7, seed: 660, round: 0.2 }); flat(g, circ(-6, -17, 4), "#8fd8ff", 1); });
    for (const s of [-1, 1]) paint(g, [B(1.05, s * 8), B(1.08, s * 50), B(0.94, s * 78), B(0.82, s * 30)], SAFARI, { ink, seed: 662 + s, sc: "#a99ccf", round: 0.15, sz: 50 });
  },
};
/** Bhau's tie: a wide rani-pink one with a gold pressure cooker. pull stretches the lower end to a point (body units). */
export function tie(g: G, J: Joints, ink: number, end?: P, sway = 0) {
  const B = (u: number, v: number) => bodyPt(J, u, v), a = B(0.9, 0), e: P = end ?? [B(0.26, 6)[0] + sway * 26, B(0.26, 6)[1]], dx = e[0] - a[0], dy = e[1] - a[1], l = Math.hypot(dx, dy) || 1, n: P = [-dy / l, dx / l], w = end ? 24 : 30;
  const m = (u: number, k: number): P => [a[0] + dx * u + n[0] * k + (end ? 0 : sway * 8 * Math.sin(u * 3)), a[1] + dy * u + n[1] * k];
  paint(g, [m(0.02, -13), m(0.7, -w), m(0.88, -w * 1.1), m(1.02, 0), m(0.88, w * 1.1), m(0.7, w), m(0.02, 13)], PAL.rani, { ink, seed: 670, round: 0.25, sz: 40, hc: "#ff9fc4", in: (g) => { for (let i = 0; i < 6; i++) brush(g, [m(0.05 + i * 0.17, -50), m(0.16 + i * 0.17, 50)], ink * 1.2, { col: "#9c1f6d", seed: 671 + i, taper: [0, 0] }); } });
  if (!end) at(g, m(0.72, 0)[0], m(0.72, 0)[1], 0.5, 0, () => cooker(g, ink * 0.8));
  paint(g, [B(0.97, -17), B(0.97, 17), B(0.86, 13), B(0.86, -13)], PAL.rani, { ink, seed: 678, round: 0.3 });
}
/** The election symbol. */
export function cooker(g: G, ink = 6, steam = 0) {
  paint(g, [[-40, -16], [40, -16], [36, 40], [-36, 40]], "#ffc23a", { ink, seed: 680, round: 0.3 }); paint(g, [[-46, -20], [-30, -34], [30, -34], [46, -20]], "#ffd76a", { ink, seed: 681, round: 0.4 }); paint(g, [[-7, -34], [7, -34], [7, -50], [-7, -50]], "#8b7fa6", { ink, seed: 682, round: 0 }); paint(g, [[40, -26], [92, -34], [92, -20], [42, -10]], INK, { ink, seed: 683, round: 0.2 });
  if (steam) for (const s of [-1, 1]) brush(g, [[s * 8, -56], [s * 18, -76], [s * 8, -98]], ink, { col: "#ffffff", seed: 684 + s });
}
/* ---------- पिंट्या: a small sweet face on a wardrobe ---------- */
export const pintyaC: Costume = {
  skin: HD.PINTYA.skin, sleeve: "#0c8f86", sleeveHot: "#6fd6b4", short: true, pants: "#3a2f63", shoe: blackShoe, sw: 170, neckY: -320, arm: [186, 168], armW: 128, leg: [232, 220], legW: 140, hipW: 150, headS: 0.72, headY: -92, hs: 1.06, neckW: 130, wrapR: true,
  head: HD.pintya,
  torso: (g, J, p, ink) => {
    const B = (u: number, v: number) => bodyPt(J, u, v), T: P[] = [B(1.04, -60), [J.sL[0] + 6, J.sL[1] - 46], [J.sL[0] - 40, J.sL[1] + 30], B(0.56, -186), B(0.22, -176), B(-0.1, -166), B(-0.16, 0), B(-0.1, 166), B(0.22, 176), B(0.56, 186), [J.sR[0] + 40, J.sR[1] + 30], [J.sR[0] - 6, J.sR[1] - 46], B(1.04, 60)];
    paint(g, T, "#0c8f86", { ink: ink * 1.1, seed: 690, sz: 280, round: 0.75, hc: "#6fd6b4", ang: 80, in: (g) => { for (let i = 0; i < 6; i++) brush(g, [B(0.9 - i * 0.18, -230), B(0.84 - i * 0.18, 0), B(0.9 - i * 0.18, 230)], 13 * D.k, { col: i % 2 ? "#ffc23a" : "#0a5f63", seed: 691 + i, taper: [0, 0], wob: 0.1 }); for (const s of [-1, 1]) brush(g, [B(0.66, s * 140), B(0.56, s * 60), B(0.6, s * 10)], ink * 0.8, { seed: 698 + s, taper: [0.1, 0.6] }); } });
    paint(g, [B(0.61, 36), B(0.61, 150), B(0.21, 144), B(0.125, 94), B(0.21, 44)], "#0c8f86", { ink, seed: 431, hc: "#6fd6b4", round: 0.15 }); if (p.samosa) { const q = B(0.35, 94); flat(g, ellipse(q[0], q[1], 30, 22), rgba("#c98a2a", 0.55), 1); }
    paint(g, [B(1.06, -58), B(0.94, 0), B(1.06, 58), B(0.98, 74), B(0.84, 0), B(0.98, -74)], "#0a5f63", { ink, seed: 700, round: 0.5 });
    const ch = curve([B(1.02, -52), B(0.7, -18), B(0.66, 10), B(1.02, 52)], false, 1, 7); ch.forEach(([x, y], i) => { if (i % 2) return; flat(g, circ(x, y, 9), INK, 1); flat(g, circ(x, y, 6.5), "#ffc23a", 1); });
  },
};
/* ---------- पंडित ---------- */
export const panditC: Costume = {
  skin: HD.PANDIT.skin, sleeve: HD.PANDIT.skin, pants: "#fbf3df", shoe: (g, p, d, r, ink) => at(g, p[0], p[1], 1, r, () => barefoot(g, d, HD.PANDIT.skin, ink)), sw: 84, neckY: -270, arm: [160, 150], armW: 52, leg: [230, 220], legW: 100, hipW: 100, headS: 0.86, headY: -128, hs: 0.78, neckW: 48,
  head: HD.pandit,
  torso: (g, J, p, ink) => {
    const B = (u: number, v: number) => bodyPt(J, u, v); paint(g, [B(1.02, -26), [J.sL[0] - 4, J.sL[1] - 18], [J.sL[0] - 14, J.sL[1] + 26], B(0.5, -74), B(0, -90), B(-0.12, 0), B(0, 90), B(0.5, 74), [J.sR[0] + 14, J.sR[1] + 26], [J.sR[0] + 4, J.sR[1] - 18], B(1.02, 26)], HD.PANDIT.skin, { ink, seed: 710, sz: 150, round: 0.7, in: (g) => { for (let i = 0; i < 4; i++) for (const s of [-1, 1]) brush(g, [B(0.72 - i * 0.12, s * 62), B(0.66 - i * 0.12, s * 34), B(0.7 - i * 0.12, s * 12)], ink * 0.5, { seed: 711 + i, col: "#7a3a50" }); } });
    paint(g, [[J.sL[0] - 18, J.sL[1] - 22], [J.sL[0] + 34, J.sL[1] - 30], B(0.5, -8), B(0.04, 40), B(-0.1, 100), B(-0.14, 40), B(0.1, -40), B(0.5, -72)], "#ff8a2a", { ink, seed: 716, sz: 60, round: 0.7 }); brush(g, [[J.sR[0] - 24, J.sR[1] - 26], B(0.4, -20), B(0.1, -80)], ink * 0.7, { col: "#fff4dd", seed: 717, taper: [0, 0] });
    if (!p.noLegs) paint(g, [B(0.06, -92), B(0.06, 92), [J.hip[0] + 170, J.hip[1] + 160], [J.hip[0] + 120, J.hip[1] + 220], [J.hip[0] - 120, J.hip[1] + 220], [J.hip[0] - 170, J.hip[1] + 160]], "#fbf3df", { ink, seed: 718, sz: 160, round: 0.6, sc: "#a99ccf" });
  },
};
export { hand, bandaged, HP, rgba, shadeOf, trace, lettering };
