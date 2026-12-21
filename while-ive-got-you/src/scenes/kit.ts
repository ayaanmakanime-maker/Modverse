/** Shared scene helpers: scene factory, timing, camera moves, held phones and hands in close-up. */
import { SCN, talk } from "../config";
import type { Ctx, Scene } from "./base";
import { type G, type P, INK, ink, fill, inside, line, smooth, rr, ell, tube, shadeOf, glow } from "../draw/flat";
import { clamp, ease, inv, lerp, tw } from "../utilities/math";
import { mobile, ringMarks, type Screen } from "../props/props";
import type { Design, Face } from "../characters/rig";

export function scene(id: string, draw: (c: Ctx) => void): Scene {
  const s = SCN[id];
  if (!s) throw new Error(`no scene ${id} in config`);
  return { id, start: s.start, end: s.end, draw };
}
export { tw, ease, inv, lerp, clamp, talk };
/** Slow push / pull across the whole shot. */
export function push(c: Ctx, z0: number, z1: number, x0 = 0, x1 = 0, y0 = 0, y1 = 0, e = ease.sine) {
  const k = e(clamp(c.u));
  c.cam.z = lerp(z0, z1, k);
  c.cam.x = lerp(x0, x1, k);
  c.cam.y = lerp(y0, y1, k);
}
/** Breathing: a small rise and fall on twos. */
export const breathe = (t: number, amp = 4, f = 1.6, ph = 0) => Math.sin(t * f * Math.PI * 2 * 0.5 + ph) * amp;
/** Mouth for a character in this shot: talk flaps inside their quoted lines, else the given resting mouth. */
export function mouthFor(who: string, t: number, rest: Face["mouth"] = "smile"): Partial<Face> {
  const o = talk(who, t);
  if (o > 0.05) return { mouth: "talk", open: o };
  return { mouth: rest };
}
/** Between cue times a..b (local), returns 0..1. */
export const span = (lt: number, a: number, b: number) => clamp((lt - a) / Math.max(1e-6, b - a));

/** A big hand holding a phone face-on in close-up (sleeve from the bottom edge). */
export function phoneInHand(g: G, d: Design, x: number, y: number, s: number, screen: Screen, t: number, opts: { ring?: boolean; jitter?: number; thumb?: number; rot?: number } = {}) {
  const lw = 10;
  const jit = opts.jitter ?? 0;
  const k = Math.floor(t * 12) % 2 ? 1 : -1;
  const jx = jit * k * 6, rot = (opts.rot ?? 0) + jit * k * 1.6;
  const sleeve = d.top;
  // sleeve and cuff
  ink(g, () => tube(g, [[x + 40 * s, y + 1400 * s], [x + 30 * s, y + 620 * s]], 330 * s, 300 * s, false), sleeve, lw);
  inside(g, () => tube(g, [[x + 40 * s, y + 1400 * s], [x + 30 * s, y + 620 * s]], 330 * s, 300 * s, false), () => fill(g, () => rr(g, x - 200 * s, y + 500 * s, 110 * s, 1000 * s, 0), shadeOf(sleeve, 0.3)));
  ink(g, () => tube(g, [[x + 30 * s, y + 650 * s], [x + 28 * s, y + 560 * s]], 310 * s, 300 * s, false), d.trim, lw);
  // palm behind the phone
  ink(g, () => smooth(g, [[x - 190 * s, y + 360 * s], [x - 140 * s, y + 160 * s], [x + 170 * s, y + 160 * s], [x + 230 * s, y + 380 * s], [x + 160 * s, y + 580 * s], [x - 120 * s, y + 590 * s]], true, 0.9), d.skin, lw);
  if (opts.ring) ringMarks(g, x + jx, y, 300 * s, 600 * s, t, lw);
  mobile(g, x + jx, y, s, screen, t, lw, rot);
  // fingers over the right edge, thumb over the left
  for (let i = 0; i < 4; i++) {
    const fy = y + (40 + i * 82) * s;
    ink(g, () => smooth(g, [[x + 120 * s + jx, fy - 26 * s], [x + 178 * s + jx, fy - 34 * s], [x + 196 * s + jx, fy], [x + 178 * s + jx, fy + 34 * s], [x + 120 * s + jx, fy + 28 * s]], true, 0.9), d.skin, lw);
  }
  const th = opts.thumb ?? 0; // 0 resting on the edge, 1 over the screen's call button
  const tx = lerp(x - 150 * s, x + 50 * s, th) + jx, ty = lerp(y + 300 * s, y + 210 * s, th);
  ink(g, () => tube(g, [[x - 160 * s + jx, y + 520 * s], [lerp(x - 190 * s, x - 40 * s, th) + jx, lerp(y + 420 * s, y + 300 * s, th)], [tx, ty]], 86 * s, 74 * s), d.skin, lw);
  inside(g, () => tube(g, [[x - 160 * s + jx, y + 520 * s], [lerp(x - 190 * s, x - 40 * s, th) + jx, lerp(y + 420 * s, y + 300 * s, th)], [tx, ty]], 86 * s, 74 * s), () => fill(g, () => ell(g, tx, ty - 26 * s, 26 * s, 14 * s), "rgba(255,255,255,0.35)"));
}
/** A bulb held in a fist, upright regardless of the arm angle (prop callback for an Arm). */
export function heldUpright(draw: (g: G, lw: number) => void, extraRot = 0) {
  return (g: G, lw: number, A: number) => {
    g.save();
    g.translate(26, 0);
    g.rotate(-A - Math.PI / 2 + (extraRot * Math.PI) / 180 + Math.PI / 2);
    draw(g, lw);
    g.restore();
  };
}
/** Blue sweat drop (cartoon shorthand for alarm). */
export function sweat(g: G, x: number, y: number, s: number, lw: number) {
  ink(g, () => smooth(g, [[x, y - 40 * s], [x + 18 * s, y], [x + 14 * s, y + 18 * s], [x, y + 24 * s], [x - 14 * s, y + 18 * s], [x - 18 * s, y]], true, 0.8), "#8fd3ff", lw);
  fill(g, () => ell(g, x - 5 * s, y + 4 * s, 5 * s, 8 * s), "#e6f6ff");
}
/** Flashback wash: warm paper tone and a soft rounded vignette, so remembered scenes read as memories. */
export function memory(c: Ctx) {
  c.grade.tint = [1.05, 1.0, 0.9];
  c.grade.sat = 0.9;
  c.grade.vignette = 0.32;
}
export { INK, glow, line, ink, fill, ell, rr };
export type { P };
