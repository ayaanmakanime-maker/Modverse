/**
 * Orbit maths (brief): theta_i = theta0 + 2*pi*i/N + phase(t), bob = 0.035 * sin(2*theta + phi_i).
 * Here phase(t) is a "stair" with a constant drift: each panel glides into the hero position (front, slightly right of
 * the student), dwells there while the camera racks focus to it, then hands over to the next. Six steps = one full
 * revolution relative to the camera, while the camera itself travels the other way around the ring.
 */
import { FMT, FS, ORBIT, SHOT } from "../src/config/cfg";
import { MODE } from "./mode";
import { clamp, ease, inv, lerp, smooth, V3 } from "../src/lib/anim";
import { ORBIT_C, SCREEN_C, SCREEN_N } from "./layout";

export const N = ORBIT.panels;
const STEP = (2 * Math.PI) / N;
export const O0 = SHOT.orbit.from; // 195
export const O1 = SHOT.collapse.from; // 465
const SEG = (O1 - O0) / N; // 45 frames = 1.5 s per panel
/** Hero position, as an angle relative to the camera's azimuth (positive = screen right). */
export const HERO = 0.14;
const R = ORBIT.radius;

/** Camera azimuth around the ring (0 = directly behind the student). It moves against the panels. */
export function orbitCamAzimuth(f: number) {
  if (MODE.format) return -0.3; // locked-off camera
  const t = inv(SHOT.reveal.from, O1, f);
  return lerp(0.42, -0.62, ease.sine(t));
}

/** Stair phase in units of panel steps: 0 at the start of the orbit, 6 at its end. Keeps moving slowly outside it. */
export function stair(f: number) {
  if (MODE.format) {
    // carousel: glide, then rest with the student framed between two panels
    const u = (f - FS.orbit.from - 4) / FMT.framesPerPanel;
    const k = Math.floor(u), s = u - k;
    return k + 0.22 * s + 0.78 * smooth(0.5, 1, s);
  }
  const u = (f - O0) / SEG;
  if (u < 0) return u * 0.3;
  if (u > N) return N + (u - N) * 0.3;
  const k = Math.floor(u), s = u - k;
  return k + 0.12 * s + 0.88 * smooth(0.56, 1, s);
}

/** Relative angle of panel i: panel k reaches HERO when stair = k. */
export const rel = (i: number, f: number) => (MODE.format ? HERO_F + i * STEP - stair(f) * STEP : HERO - i * STEP + stair(f) * STEP);
/** Format cut: panels cross in front of the student from right to left, centred just right of his head. */
const HERO_F = Math.PI / 6 + 0.04;
const wrap = (a: number) => Math.atan2(Math.sin(a), Math.cos(a));

export function ringPos(i: number, f: number): V3 {
  if (MODE.format) {
    const th = orbitCamAzimuth(f) + rel(i, f);
    const bob = ORBIT.bob * 0.8 * Math.sin(2 * th + i * 1.7 + f * 0.035);
    return [ORBIT_C[0] + Math.sin(th) * FMT.orbitRadius, ORBIT_C[1] + 0.02 + bob, ORBIT_C[2] + Math.cos(th) * FMT.orbitRadius];
  }
  // reveal: the panels open out on the far side of the ring, then sweep round to their places (same direction as the orbit)
  const th = orbitCamAzimuth(f) + rel(i, f) - Math.PI * (1 - ease.inOut(inv(SHOT.reveal.from, O0 + 20, f)));
  const bob = ORBIT.bob * Math.sin(2 * th + i * 1.7 + f * 0.035);
  // the ring opens out of the screen: it starts tight around the student and expands to its full radius
  const r = lerp(0.95, R, ease.out(inv(SHOT.reveal.from, O0 + 10, f)));
  return [ORBIT_C[0] + Math.sin(th) * r, ORBIT_C[1] + bob, ORBIT_C[2] + Math.cos(th) * r];
}

export function heroInfo(f: number) {
  let best = 0, bd = 9;
  for (let i = 0; i < N; i++) {
    const d = Math.abs(wrap(rel(i, f) - HERO));
    if (d < bd) { bd = d; best = i; }
  }
  return { index: best, pos: ringPos(best, f), dwell: MODE.format ? 0 : smooth(0.5, 0.15, bd), delta: bd };
}

/** Where the particle outline forms at 4.3 s (it becomes the first panel at the 5.0 s impact). */
export const OUTLINE = { pos: [-0.02, 1.42, -0.66] as V3, scale: 0.42, form: 126, locked: 146 };

export type PanelState = { pos: V3; scale: number; fold: number; opacity: number; stream: number; visible: boolean; local: number; facing: number };

/** Where panel i is at frame f, from the screen (reveal) through the orbit to the stream back into the screen (collapse). */
export function panelState(i: number, f: number): PanelState {
  if (MODE.format) {
    const local = f - (FS.orbit.from + 14 + i * FMT.framesPerPanel) + 22;
    return { pos: ringPos(i, f), scale: FMT.panelScale, fold: 0, opacity: 1, stream: 0, visible: f >= FS.orbit.from && f < FS.laptop.from, local, facing: 1 };
  }
  const ring = ringPos(i, f);
  // local animation clock for the panel's mini animation: starts as it approaches the hero spot
  const local = f - (O0 + i * SEG) + 22;
  if (f < SHOT.reveal.from - 1) return { pos: ring, scale: 0, fold: 1, opacity: 0, stream: 0, visible: false, local, facing: 1 };
  const a0 = SHOT.reveal.from + i * 4;
  const p = ease.out(inv(a0, a0 + 30, f));
  const c = collapseStart(i);
  const q = ease.inCubic(inv(c, c + 24, f));
  const src: V3 = i === 0 ? OUTLINE.pos : [SCREEN_C[0] + SCREEN_N[0] * 0.02, SCREEN_C[1] + SCREEN_N[1] * 0.02, SCREEN_C[2] + SCREEN_N[2] * 0.02];
  if (q > 0) {
    const ring0 = ringPos(i, c);
    const pt = streamPoint(i, ring0, q);
    return { pos: pt, scale: lerp(1, 0.04, ease.in(q)), fold: 0, opacity: clamp(1 - smooth(0.7, 1, q)), stream: q, visible: q < 1, local, facing: 1 };
  }
  const lift = Math.sin(Math.PI * p) * 0.22;
  const pos = [lerp(src[0], ring[0], p), lerp(src[1], ring[1], p) + lift, lerp(src[2], ring[2], p)] as V3;
  if (i === 0) return { pos, scale: lerp(OUTLINE.scale, 1, p), fold: 0, opacity: smooth(0, 0.5, inv(a0 - 6, a0 + 2, f)), stream: 0, visible: f >= a0 - 6, local, facing: 1 };
  return { pos, scale: lerp(0.06, 1, p), fold: 1 - p, opacity: smooth(0, 0.25, p), stream: 0, visible: f >= a0, local, facing: p };
}

export const collapseStart = (i: number) => SHOT.collapse.from + 4 + ((i + N - heroAt(SHOT.collapse.from)) % N) * 3;
const heroAt = (f: number) => heroInfo(f).index;
/** Spiral path from a ring position into the laptop screen (q: 0 -> 1). */
export function streamPoint(i: number, ring0: V3, q: number): V3 {
  const src: V3 = [SCREEN_C[0] + SCREEN_N[0] * 0.01, SCREEN_C[1] + SCREEN_N[1] * 0.01, SCREEN_C[2] + SCREEN_N[2] * 0.01];
  const sw = (1 - q) * Math.sin(q * Math.PI) * 0.45;
  const a = q * 5 + i * 1.1;
  return [lerp(ring0[0], src[0], q) + Math.sin(a) * sw, lerp(ring0[1], src[1], q) + Math.sin(q * Math.PI) * 0.16, lerp(ring0[2], src[2], q) + Math.cos(a) * sw];
}
