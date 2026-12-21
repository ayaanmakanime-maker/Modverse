/** Scene contract, per-frame context and the 2D multiplane camera (parallax by layer depth). Everything runs on twos. */
import { createCanvas, type Canvas } from "@napi-rs/canvas";
import { W, H, type G } from "../draw/flat";
import { cue as cueAbs } from "../config";
import { steps } from "../utilities/math";

export type Grade = { sat?: number; gain?: number; lift?: number; vignette?: number; fade?: number; fadeCol?: [number, number, number]; grain?: number; tint?: [number, number, number] };
/** Camera on the focus plane: offset of the frame centre (px), zoom, roll (deg). */
export type Cam = { x: number; y: number; z: number; r: number };
export interface Ctx {
  id: string;
  t: number; // absolute seconds, stepped to the drawing grid (12 drawings a second: on twos)
  lt: number; // local seconds since the scene start (stepped)
  dur: number;
  u: number; // 0..1 progress (stepped)
  g: G;
  scale: number;
  grade: Grade;
  cam: Cam;
  cue: (n: string) => number; // local time of a word cue
  /** Draw in a parallax layer: p = 1 moves with the focus plane, 0 is fixed (far sky), > 1 is foreground. */
  layer: (p: number, fn: () => void) => void;
}
export interface Scene {
  id: string;
  start: number;
  end: number;
  draw: (c: Ctx) => void;
}
/** Every frame is drawn 3% larger about its centre, so a painting's edge never shows as a sliver at the frame line. */
export const OVERSCAN = 1.03;
export function baseTransform(g: G, scale: number) {
  const k = scale * OVERSCAN;
  g.setTransform(k, 0, 0, k, (scale * W * (1 - OVERSCAN)) / 2, (scale * H * (1 - OVERSCAN)) / 2);
}
export const DRAW_RATE = 12;
export function makeCtx(s: Scene, tReal: number, g: G, scale: number): Ctx {
  // the drawing grid: hold each drawing for two frames, but never step back before the scene's first frame
  const t = Math.max(s.start, steps(tReal, DRAW_RATE));
  const c: Ctx = {
    id: s.id, t, lt: t - s.start, dur: s.end - s.start, u: (t - s.start) / (s.end - s.start), g, scale, grade: {},
    cam: { x: 0, y: 0, z: 1, r: 0 },
    cue: (n: string) => cueAbs(n) - s.start,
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
  return c;
}

/** Per-process cache of static layers (drawn once at the render scale). */
const CACHE = new Map<string, Canvas>();
export function cached(key: string, w: number, h: number, res: number, paint: (g: G) => void): Canvas {
  const k = `${key}@${res}`;
  let cv = CACHE.get(k);
  if (!cv) {
    cv = createCanvas(Math.ceil(w * res), Math.ceil(h * res));
    const g = cv.getContext("2d");
    g.scale(res, res);
    paint(g);
    CACHE.set(k, cv);
  }
  return cv;
}
