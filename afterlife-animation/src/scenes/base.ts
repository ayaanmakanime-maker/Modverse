/** Scene contract, per-frame context and the 2D multiplane camera (parallax by layer depth). */
import { createCanvas, type Canvas, type SKRSContext2D } from "@napi-rs/canvas";
import { W, H, DS } from "../draw/brush";
import type { RGB } from "../utilities/math";
import { cue as cueAbs } from "../config";
import { steps } from "../utilities/math";

export type G = SKRSContext2D;
export type Grade = { sat?: number; tint?: RGB; lift?: number; gain?: number; vignette?: number; blur?: number; fade?: number; fadeCol?: RGB; grain?: number };
/** Camera on the focus plane: offset of the frame centre (px), zoom, roll (deg). */
export type Cam = { x: number; y: number; z: number; r: number };
export interface Ctx {
  id: string;
  t: number; // absolute seconds (continuous at 24 fps: camera, light, particles)
  lt: number; // local seconds since scene start
  dur: number;
  u: number; // 0..1 progress
  ta: number; // absolute, stepped to the character cadence (on twos)
  lta: number; // local, stepped
  g: G;
  scale: number; // output px per design px (1 final, 0.5 preview)
  grade: Grade;
  cam: Cam;
  cue: (n: string) => number; // local time of a word cue
  rate: (r: number) => number; // local time stepped at a custom pose rate (8 for quiet moments)
  /** Draw in a parallax layer: p = 1 moves with the focus plane, 0 is fixed (far sky), > 1 is foreground. */
  layer: (p: number, fn: () => void) => void;
}
export interface Scene {
  id: string;
  start: number;
  end: number;
  draw: (c: Ctx) => void;
  dissolveIn?: number; // seconds of cross-dissolve from the previous scene
  rate?: number; // pose cadence for the scene (12 = twos, 8 = threes)
}
/** Every frame is drawn 3% larger about its centre, so a painting's edge never shows as a sliver at the frame line. */
export const OVERSCAN = 1.03;
export function baseTransform(g: G, scale: number) {
  const k = scale * OVERSCAN;
  g.setTransform(k, 0, 0, k, (scale * W * (1 - OVERSCAN)) / 2, (scale * H * (1 - OVERSCAN)) / 2);
}
export function makeCtx(s: Scene, t: number, g: G, scale: number): Ctx {
  const rate = s.rate ?? 12;
  const ta = steps(t, rate);
  const c: Ctx = {
    id: s.id, t, lt: t - s.start, dur: s.end - s.start, u: (t - s.start) / (s.end - s.start), ta, lta: ta - s.start, g, scale, grade: {},
    cam: { x: 0, y: 0, z: 1, r: 0 },
    cue: (n: string) => cueAbs(n) - s.start,
    rate: (rr: number) => steps(t, rr) - s.start,
    layer: (p: number, fn: () => void) => {
      const cam = c.cam;
      const z = 1 + (cam.z - 1) * p;
      g.save();
      baseTransform(g, scale);
      g.translate(W / 2, H / 2);
      if (cam.r) g.rotate((cam.r * p * Math.PI) / 180);
      g.scale(z, z);
      g.translate(-W / 2 - cam.x * p, -H / 2 - cam.y * p);
      fn();
      g.restore();
    },
  };
  // line boil follows the drawings: a new drawing every pose step
  DS.drawing = Math.floor(t * rate + 1e-6);
  return c;
}

/** Per-process cache of painted layers (backgrounds do not boil: they are paintings). */
const CACHE = new Map<string, Canvas>();
export function cached(key: string, w: number, h: number, res: number, paint: (g: G) => void): Canvas {
  const k = `${key}@${res}`;
  let cv = CACHE.get(k);
  if (!cv) {
    cv = createCanvas(Math.ceil(w * res), Math.ceil(h * res));
    const g = cv.getContext("2d");
    g.scale(res, res);
    const keep = DS.drawing;
    DS.drawing = 0;
    paint(g);
    DS.drawing = keep;
    CACHE.set(k, cv);
  }
  return cv;
}
/** Draw a cached painting at (x, y) in design px. */
export function blit(g: G, cv: Canvas, x: number, y: number, w: number, h: number) {
  g.drawImage(cv, x, y, w, h);
}
