/**
 * Scene contract. Mixed frame rates: the camera moves on ones (24 a second), drawings are held on twos (12), and a scene
 * can hold a character on threes (8) with c.on(8). Depth is a 2D multiplane: flat layers sliding by their distance.
 */
import { createCanvas, type Canvas } from "@napi-rs/canvas";
import { W, H, D, type G } from "../draw/ink";
import { L, NEON, type Light } from "../draw/people";
import { cue as cueAbs, talk } from "../config";
import { steps, clamp, ease } from "../utilities/math";

/** Print post: ca = colour-plate split in px (grows towards the edges), slip = whole-frame plate slip, glitch 0..1, paper 0..1. */
export type Post = { ca: number; slip: number; glitch: number; paper: number; sat: number; fade: number; fadeCol: [number, number, number]; vig: number; grain: number; gain: number };
export type Cam = { x: number; y: number; z: number; r: number };
export interface Ctx {
  id: string; g: G; scale: number;
  T: number; // absolute time of this frame
  rt: number; // local time on ones (camera)
  lt: number; // local time on twos (drawings)
  dur: number; u: number; ru: number;
  on: (rate: number) => number; // local time held at another rate
  cam: Cam; post: Post;
  cue: (n: string) => number; // local time of a word
  hit: (n: string | number, len?: number) => number; // 1 at the cue, decaying to 0 (on ones)
  since: (n: string | number, len: number, e?: (t: number) => number) => number; // 0..1 ramp from the cue, on twos
  talk: () => number;
  layer: (p: number, fn: () => void) => void;
}
export type Draw = (c: Ctx) => void;
export interface Scene { id: string; start: number; end: number; draw: Draw }
export const OVERSCAN = 1.04;
export function base(g: G, scale: number) {
  const k = scale * OVERSCAN;
  g.setTransform(k, 0, 0, k, (scale * W * (1 - OVERSCAN)) / 2, (scale * H * (1 - OVERSCAN)) / 2);
}
export function makeCtx(s: Scene, T: number, g: G, scale: number): Ctx {
  const on = (r: number) => Math.max(s.start, steps(T, r)) - s.start;
  const lt = on(12), rt = T - s.start, dur = s.end - s.start;
  const loc = (n: string | number) => (typeof n === "number" ? n : cueAbs(`${s.id}.${n}`) - s.start);
  D.k = 1; D.scale = scale; D.d = Math.floor(T * 8 + 1e-6); D.boil = 1; D.reg = [3.5, -2.5]; D.ink = "#120c1f";
  L.cur = { ...NEON };
  const c: Ctx = {
    id: s.id, g, scale, T, rt, lt, dur, u: lt / dur, ru: rt / dur, on,
    cam: { x: 0, y: 0, z: 1, r: 0 },
    post: { ca: 2.2, slip: 0, glitch: 0, paper: 0.5, sat: 1, fade: 0, fadeCol: [18, 12, 31], vig: 0.16, grain: 1, gain: 1 },
    cue: loc,
    hit: (n, len = 0.35) => { const d = rt - loc(n); return d < -1e-6 ? 0 : Math.pow(clamp(1 - d / len), 2); },
    since: (n, len, e = ease.out) => e(clamp((lt - loc(n) + 1e-6) / len)),
    talk: () => talk(Math.max(s.start, steps(T, 12))),
    layer: (p, fn) => {
      const m = c.cam, z = 1 + (m.z - 1) * p;
      g.save();
      base(g, scale);
      g.translate(W / 2, H / 2);
      if (m.r) g.rotate((m.r * (0.4 + 0.6 * p) * Math.PI) / 180);
      g.scale(z, z);
      g.translate(-W / 2 - m.x * p, -H / 2 - m.y * p);
      fn();
      g.restore();
    },
  };
  return c;
}
export const light = (l: Partial<Light>) => { L.cur = { ...L.cur, ...l }; };
const CACHE = new Map<string, Canvas>();
/** Static painting, drawn once per process. ox/oy: where local (0,0) sits, so a painting can extend past the frame. */
export function plate(c: Ctx, key: string, x: number, y: number, w: number, h: number, paint: (g: G) => void, o: { alpha?: number; ghost?: number } = {}) {
  const k = `${key}@${c.scale}`;
  let cv = CACHE.get(k);
  if (!cv) {
    cv = createCanvas(Math.ceil(w * c.scale), Math.ceil(h * c.scale));
    const g = cv.getContext("2d"), s = { ...D };
    g.scale(c.scale, c.scale);
    g.translate(-x, -y);
    D.k = 1; D.d = 0;
    paint(g);
    Object.assign(D, s);
    CACHE.set(k, cv);
    if (CACHE.size > 40) CACHE.delete(CACHE.keys().next().value!);
  }
  const g = c.g, a = g.globalAlpha;
  g.globalAlpha = a * (o.alpha ?? 1);
  g.drawImage(cv, x, y, w, h);
  if (o.ghost) { g.globalAlpha = a * (o.alpha ?? 1) * 0.5; g.drawImage(cv, x + o.ghost, y + o.ghost * 0.25, w, h); } // out of focus = a second, slipped impression
  g.globalAlpha = a;
}
