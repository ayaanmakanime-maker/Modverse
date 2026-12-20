/** Scene kit: actors on tracks, the ECU eye, POV lids, sub-shots, focus. */
import { drawChar, type Spec, type Pose2, type Opt, type Out } from "../characters/char2d";
import type { Face } from "../characters/face";
import { NEUTRAL } from "../characters/face";
import { shape, stroke, smooth, pathOf, shadeCol, mixCol, rgba, DS, W, H, type G, type Pt } from "../draw/brush";
import { glow, filt, mottle, radial, PI } from "../draw/paint";
import { clamp, lerp, hash, noise1 } from "../utilities/math";
import type { Ctx } from "./base";
import { resolveFace, type FaceRef } from "../animation/tracks";
import { createCanvas } from "@napi-rs/canvas";

export type Place = { x: number; y: number; k: number };
/** Draw an actor (character) in the current layer. */
export function actor(c: Ctx, sp: Spec, place: Place, pose: Pose2, face: FaceRef, o: Partial<Opt> = {}): Out {
  return drawChar(c.g, sp, pose, resolveFace(face), place, { t: c.t, rim: "#F4D9A0", ...o });
}
/** Where an actor's joints would land, without drawing it (for props that sit behind it, such as a chair). */
const PROBE = createCanvas(2, 2).getContext("2d");
export function probe(c: Ctx, sp: Spec, place: Place, pose: Pose2, o: Partial<Opt> = {}): Out {
  return drawChar(PROBE, sp, pose, {}, place, { t: c.t, ...o, flat: "#000", blink: false, rim: null });
}
/** Which sub-shot of a scene we are in: returns index and local time within it. */
export function shot(lt: number, cuts: number[]): { i: number; t: number; t0: number; t1: number } {
  let i = 0;
  while (i < cuts.length && lt >= cuts[i]) i++;
  const t0 = i === 0 ? 0 : cuts[i - 1];
  const t1 = i < cuts.length ? cuts[i] : 1e9;
  return { i, t: lt - t0, t0, t1 };
}
/** Black eyelids closing from top and bottom (a POV blink); k = 0 open .. 1 shut. */
export function povLids(g: G, k: number) {
  if (k <= 0.001) return;
  const h = (H / 2 + 80) * clamp(k);
  g.save();
  g.fillStyle = "#07060A";
  filt(g, "blur(22px)");
  g.beginPath();
  g.moveTo(-100, -100); g.lineTo(W + 100, -100); g.lineTo(W + 100, h - 60);
  g.quadraticCurveTo(W / 2, h + 120, -100, h - 60); g.closePath(); g.fill();
  g.beginPath();
  g.moveTo(-100, H + 100); g.lineTo(W + 100, H + 100); g.lineTo(W + 100, H - h * 0.85 + 40);
  g.quadraticCurveTo(W / 2, H - h * 0.85 - 90, -100, H - h * 0.85 + 40); g.closePath(); g.fill();
  filt(g, "none");
  g.restore();
}
/** Hall reflected small and curved in a pupil: three bright arches and warm specks. */
export function hallReflection(g: G, x: number, y: number, r: number, a = 1) {
  g.save();
  g.globalAlpha = 0.4 * a;
  for (const [dx, w, h] of [[0, 0.16, 0.34], [-0.3, 0.09, 0.24], [0.3, 0.09, 0.24]] as [number, number, number][]) {
    const cx = x + dx * r * 0.8, bw = w * r, bh = h * r;
    g.fillStyle = "#E8F2F8";
    g.beginPath();
    g.moveTo(cx - bw / 2, y + bh * 0.3);
    g.lineTo(cx - bw / 2, y - bh * 0.3);
    g.arc(cx, y - bh * 0.3, bw / 2, PI, 0);
    g.lineTo(cx + bw / 2, y + bh * 0.3);
    g.closePath();
    g.fill();
  }
  g.globalAlpha = 0.6 * a;
  for (let i = 0; i < 4; i++) { g.fillStyle = "#FFC873"; g.beginPath(); g.arc(x + (i - 1.5) * r * 0.42, y - r * 0.68, r * 0.05, 0, 2 * PI); g.fill(); }
  g.restore();
}

/**
 * Extreme close-up eye (the character's right eye, front view, slightly turned).
 * S = px per cm. open 0..1.2, look in -1..1, pupil 0.3..0.7 (fraction of the iris).
 */
export function eyeECU(g: G, cx: number, cy: number, S: number, o: {
  open: number; lookX?: number; lookY?: number; pupil?: number; iris?: string; skin?: string; brow?: number; browIn?: number;
  reflect?: (g: G, x: number, y: number, r: number) => void; tears?: number; tearBlue?: number; seed?: number; squint?: number; lidTremor?: number; t?: number;
}) {
  const skin = o.skin ?? "#B07A58", iris = o.iris ?? "#7C98A8";
  const ink = "#1B120F";
  const P = (x: number, y: number): Pt => [cx + x * S, cy + y * S];
  const seed = o.seed ?? 1;
  const open = clamp(o.open, 0, 1.25);
  const sq = (o.squint ?? 0) * 0.3;
  // skin field with cel planes: brow ridge light, socket shadow, cheek
  g.save();
  g.fillStyle = skin;
  g.fillRect(cx - 9 * S, cy - 8 * S, 18 * S, 17 * S);
  mottle(g, cx - 9 * S, cy - 8 * S, 18 * S, 17 * S, skin, 0.9, seed);
  const sh = shadeCol(skin, 0.78), deep = shadeCol(skin, 0.62);
  shape(g, [P(-3.6, -0.9), P(-1.2, -1.55), P(1.4, -1.6), P(3.4, -1.1), P(3.9, 0.4), P(2.6, 1.2), P(-2.4, 1.1), P(-3.9, 0.2)], { fill: sh, seed: seed + 1, round: 0.5, boil: 0.3 });
  // eye bag and cheek facet
  shape(g, [P(-1.9, 0.75), P(0.2, 0.95), P(2.1, 0.7), P(2.7, 1.25), P(1.2, 1.75), P(-0.6, 1.8), P(-2.0, 1.3)], { fill: rgba(deep, 0.55), seed: seed + 2, round: 0.9, boil: 0.3 });
  shape(g, [P(-4.2, 2.1), P(-1.5, 2.3), P(1.6, 2.05), P(4.4, 2.6), P(5.2, 9), P(-5.2, 9)], { fill: mixCol(skin, "#FFE6C8", 0.1), seed: seed + 3, round: 0.8, boil: 0.3 });
  // the nose bridge rising at the inner corner (screen right), in shadow
  shape(g, [P(3.0, -1.4), P(4.3, -1.6), P(5.0, 2.5), P(3.6, 2.8), P(3.3, 0.8)], { fill: rgba(deep, 0.7), seed: seed + 5, round: 0.8, boil: 0.3 });
  // brow: a thick band of hair strokes
  const br = (o.brow ?? 0) * 0.6, bi = (o.browIn ?? 0) * 0.5;
  const browPts: Pt[] = [P(-3.6, -2.2 - br * 0.6), P(-1.0, -2.85 - br), P(1.8, -2.75 - br + bi * 0.4), P(3.4, -2.45 - br * 0.8 + bi * 0.8), P(3.2, -2.0 - br * 0.8 + bi * 0.8), P(1.6, -2.15 - br + bi * 0.4), P(-1.0, -2.3 - br), P(-3.4, -1.95 - br * 0.6)];
  shape(g, browPts, { fill: "#17100E", seed: seed + 4, round: 0.6, boil: 0.4 });
  for (let i = 0; i < 14; i++) {
    const u = i / 13;
    const b = P(lerp(-3.1, 3.2, u), lerp(-2.0, -2.3, u) - br * (1 - 0.3 * u) + bi * 0.6 * (1 - u));
    stroke(g, [b, [b[0] + S * 0.5, b[1] - S * (0.35 + 0.15 * hash(i + seed))]], { w: S * 0.09, col: "#2B1F1A", seed: seed + 20 + i, taper: [0.2, 0.9] });
  }
  // lid geometry
  const w = 2.0;
  const up = -0.05 - 1.05 * open + sq + (o.lidTremor ?? 0) * 0.05 * Math.sin((o.t ?? 0) * 40);
  const lo = 0.55 - 0.08 * open - sq * 0.5;
  const almond: Pt[] = smooth([P(-w, 0.12), P(-1.1, up * 0.88), P(0.15, up * 1.02), P(1.25, up * 0.84), P(w + 0.15, -0.1), P(1.2, lo * 0.95), P(0, lo + 0.08), P(-1.2, lo * 0.85)], true, 6, 1);
  if (open > 0.04) {
    g.save();
    pathOf(g, almond);
    g.fillStyle = "#EDE4D4";
    g.fill();
    g.clip();
    // sclera shading: pink corners, shadow under the lid
    g.fillStyle = radial(g, cx - w * S, cy + 0.2 * S, S * 1.1, [[0, "rgba(196,120,110,0.55)"], [1, "rgba(196,120,110,0)"]]);
    g.fillRect(cx - 3 * S, cy - 2 * S, 6 * S, 4 * S);
    const ix = (o.lookX ?? 0) * 0.85 * S, iy = -(o.lookY ?? 0) * 0.45 * S + 0.05 * S;
    const R = 0.95 * S;
    const ip: Pt = [cx + ix, cy + iy];
    // iris fibres
    g.fillStyle = iris; g.beginPath(); g.arc(ip[0], ip[1], R, 0, 2 * PI); g.fill();
    for (let i = 0; i < 64; i++) {
      const a = (i / 64) * 2 * PI + hash(i + seed) * 0.1;
      const r0 = R * (0.4 + 0.1 * hash(i * 3.1)), r1 = R * (0.86 + 0.12 * hash(i * 1.3));
      g.strokeStyle = i % 3 === 0 ? rgba(mixCol(iris, "#FFFFFF", 0.4), 0.6) : rgba(shadeCol(iris, 0.6), 0.55);
      g.lineWidth = Math.max(1, S * 0.035);
      g.beginPath(); g.moveTo(ip[0] + Math.cos(a) * r0, ip[1] + Math.sin(a) * r0); g.lineTo(ip[0] + Math.cos(a) * r1, ip[1] + Math.sin(a) * r1); g.stroke();
    }
    g.strokeStyle = rgba(shadeCol(iris, 0.35), 0.9); g.lineWidth = S * 0.09;
    g.beginPath(); g.arc(ip[0], ip[1], R * 0.97, 0, 2 * PI); g.stroke();
    // pupil
    const pr = R * clamp(o.pupil ?? 0.42, 0.2, 0.8);
    g.fillStyle = "#0B0908"; g.beginPath(); g.arc(ip[0], ip[1], pr, 0, 2 * PI); g.fill();
    if (o.reflect) { g.save(); g.beginPath(); g.arc(ip[0], ip[1], R * 0.98, 0, 2 * PI); g.clip(); o.reflect(g, ip[0], ip[1], R); g.restore(); }
    // catchlights: the reference's single bright pixel, here a small hard square-ish spot
    g.fillStyle = "rgba(255,255,255,0.95)";
    g.beginPath(); g.ellipse(ip[0] - R * 0.34, ip[1] - R * 0.36, R * 0.13, R * 0.11, -0.3, 0, 2 * PI); g.fill();
    g.fillStyle = "rgba(255,255,255,0.5)";
    g.beginPath(); g.arc(ip[0] + R * 0.3, ip[1] + R * 0.32, R * 0.05, 0, 2 * PI); g.fill();
    // the upper lid's shadow across the eyeball
    g.fillStyle = "rgba(40,20,14,0.35)";
    pathOf(g, smooth([P(-w, 0.2), P(-1.1, up * 0.88 + 0.45), P(0.15, up * 1.02 + 0.4), P(1.25, up * 0.84 + 0.4), P(w + 0.2, 0), P(w + 0.2, -3), P(-w, -3)], true, 4, 1));
    g.fill();
    // tears welling on the lower lid
    if ((o.tears ?? 0) > 0.02) {
      const tw = clamp(o.tears ?? 0);
      const tc = mixCol("#BFD7EC", "#3E7BD6", clamp(o.tearBlue ?? 0));
      g.fillStyle = rgba(tc, 0.55 * tw);
      pathOf(g, smooth([P(-1.6, lo * 0.75 - 0.18 * tw), P(0, lo - 0.1 * tw), P(1.6, lo * 0.85 - 0.18 * tw), P(1.2, lo * 0.98), P(0, lo + 0.1), P(-1.2, lo * 0.88)], true, 4, 1));
      g.fill();
      g.fillStyle = rgba("#FFFFFF", 0.8 * tw);
      g.fillRect(cx + 0.6 * S, cy + (lo - 0.12) * S, 0.3 * S, 0.08 * S);
    }
    g.restore();
    // heavy upper lid line with lashes
    const lid: Pt[] = [P(-w - 0.1, 0.16), P(-1.1, up * 0.9), P(0.15, up * 1.06), P(1.3, up * 0.86), P(w + 0.2, -0.12), P(w + 0.75, -0.5)];
    stroke(g, lid, { w: S * 0.3, col: ink, seed: seed + 40, taper: [0.15, 0.3] });
    for (let i = 0; i < 9; i++) {
      const u = 0.2 + (i / 8) * 0.72;
      const a = smooth(lid, false, 6, 1);
      const p = a[Math.floor(u * (a.length - 1))];
      const out = (u - 0.4) * 0.9;
      stroke(g, [p, [p[0] + S * (0.15 + out * 0.35), p[1] - S * 0.24], [p[0] + S * (0.3 + out * 0.6), p[1] - S * 0.32]], { w: S * 0.07, col: ink, seed: seed + 50 + i, taper: [0.1, 0.95] });
    }
    // crease and lower lid
    stroke(g, [P(-1.5, up - 0.55), P(0.2, up - 0.75 - 0.2 * open), P(1.8, up - 0.45)], { w: S * 0.08, col: rgba(ink, 0.55), seed: seed + 60 });
    stroke(g, [P(-1.6, lo * 0.8), P(0, lo + 0.12), P(1.7, lo * 0.6)], { w: S * 0.07, col: rgba(ink, 0.55), seed: seed + 61 });
    for (let i = 0; i < 6; i++) {
      const u = 0.25 + i * 0.12;
      const p = P(lerp(-1.6, 1.7, u), lerp(lo * 0.8, lo * 0.6, u) + 0.12 * Math.sin(u * PI));
      stroke(g, [p, [p[0] + S * 0.12, p[1] + S * 0.22]], { w: S * 0.04, col: rgba(ink, 0.7), seed: seed + 70 + i, taper: [0.1, 0.9] });
    }
  } else {
    // closed: the lid seam, lashes down
    const seam: Pt[] = [P(-w - 0.1, 0.15), P(-0.6, 0.5), P(0.6, 0.52), P(w + 0.2, 0.0), P(w + 0.7, -0.35)];
    shape(g, [P(-w, 0.1), P(-0.8, -0.85), P(0.6, -0.9), P(w + 0.1, -0.15), P(0.6, 0.5), P(-0.6, 0.48)], { fill: mixCol(skin, "#000000", 0.08), seed: seed + 80, round: 0.8, boil: 0.3 });
    stroke(g, seam, { w: S * 0.24, col: ink, seed: seed + 81, taper: [0.15, 0.3] });
    for (let i = 0; i < 9; i++) {
      const u = 0.15 + (i / 8) * 0.75;
      const a = smooth(seam, false, 6, 1);
      const p = a[Math.floor(u * (a.length - 1))];
      stroke(g, [p, [p[0] + S * 0.25, p[1] + S * 0.38]], { w: S * 0.07, col: ink, seed: seed + 90 + i, taper: [0.1, 0.95] });
    }
    stroke(g, [P(-1.5, -0.65), P(0.2, -0.95), P(1.8, -0.55)], { w: S * 0.08, col: rgba(ink, 0.5), seed: seed + 99 });
  }
  g.restore();
}

/** Depth-of-field: draw fn into the frame through a blur filter. */
export function soft(g: G, px: number, fn: () => void) {
  if (px < 0.3) { fn(); return; }
  filt(g, `blur(${px.toFixed(1)}px)`);
  fn();
  filt(g, "none");
}
/** Set the key light direction for the scene's drawings. */
export function light(x: number, y: number) {
  DS.light = [x, y];
}
export const N = NEUTRAL;
export { glow, noise1, lerp, clamp, hash, rgba };
