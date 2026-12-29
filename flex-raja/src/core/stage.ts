/**
 * Shot contract and frame renderer. Time is counted in whole frames at 24 fps. Cameras move on ones; drawings are held on twos
 * (c.d) unless a shot asks for ones (c.f) in a burst. Depth is a flat multiplane: painted layers slide by their distance.
 */
import { createCanvas, type Canvas } from "@napi-rs/canvas";
import { type G, W, H, D, INK, LT, PAL, clamp, ease, hash, inv, noise1, resetLayers } from "./paint";
import { type Mouth, VIS, mixM } from "../cast/face";
import "./fonts";
export const FPS = 24, OVER = 1.04;
export type Post = { ca: number; slip: number; vig: number; grain: number; fade: number; fadeCol: [number, number, number]; gain: number; sat: number; mono: number };
export interface Ctx {
  id: string; g: G; scale: number; F: number; // absolute frame
  f: number; d: number; n: number; // local frame on ones, on twos; length
  cam: { x: number; y: number; z: number; r: number }; post: Post;
  k: (a: number, b: number, e?: (t: number) => number) => number; // eased 0..1 over local frames a..b, on twos
  k1: (a: number, b: number, e?: (t: number) => number) => number; // the same on ones
  hit: (a: number, len?: number) => number; // 1 at frame a, decaying
  say: (who: string, rest?: Mouth) => Mouth; loud: (who: string) => number; loudAt: (who: string, F: number) => number;
  shake: (a: number, len: number, amp: number) => void;
  layer: (p: number, fn: (g: G) => void) => void; screen: (fn: (g: G) => void) => void;
}
export type Shot = { id: string; from: number; to: number; action: string; draw: (c: Ctx) => void };
export type CueVis = { id: string; speaker: string; startFrame: number; endFrame: number; visemes: [number, string][]; env: number[] };
let CUES: CueVis[] = [];
export const setCues = (c: CueVis[]) => { CUES = c; };
export function mouthAt(who: string, F: number, rest: Mouth): Mouth {
  const c = CUES.find((q) => q.speaker === who && F >= q.startFrame - 1 && F <= q.endFrame + 2);
  if (!c) return rest;
  const V = c.visemes, x = F - c.startFrame;
  let i = -1; while (i + 1 < V.length && V[i + 1][0] <= x + 0.01) i++;
  if (i < 0) return mixM(rest, VIS[V[0]?.[1] ?? "X"], x < -0.5 ? 0.4 : 1);
  const cur = { ...VIS[V[i][1]] ?? VIS.X }, nx = V[i + 1], e = c.env[clamp(x, 0, c.env.length - 1)] ?? 0.6;
  cur.o *= V[i][1] === "M" || V[i][1] === "X" ? 1 : 0.62 + 0.62 * e;
  return nx && nx[0] - x < 0.8 ? mixM(cur, VIS[nx[1]] ?? VIS.X, 0.35) : cur;
}
export const loudAt = (who: string, F: number) => { const c = CUES.find((q) => q.speaker === who && F >= q.startFrame && F <= q.endFrame); return c ? c.env[F - c.startFrame] ?? 0 : 0; };
function base(g: G, s: number) { const k = s * OVER; g.setTransform(k, 0, 0, k, (s * W * (1 - OVER)) / 2, (s * H * (1 - OVER)) / 2); }
export function ctx(s: Shot, F: number, g: G, scale: number): Ctx {
  const f = F - s.from, d = Math.floor(f / 2) * 2;
  D.k = 1; D.scale = scale; D.pen = 1; D.d = Math.floor(F / 4); D.boil = 0.7; D.reg = [0, 0]; D.ink = INK;
  LT.cur = { dir: [-0.62, -0.78], shade: "#7a3f8f", hot: "#ffd36b", rim: null, tex: 0.5 };
  resetLayers();
  const c: Ctx = {
    id: s.id, g, scale, F, f, d, n: s.to - s.from, cam: { x: 0, y: 0, z: 1, r: 0 },
    post: { ca: 1.3, slip: 0, vig: 0.2, grain: 1, fade: 0, fadeCol: [33, 19, 46], gain: 1, sat: 1.04, mono: 0 },
    k: (a, b, e = ease.inOut) => e(inv(a, b, d)), k1: (a, b, e = ease.inOut) => e(inv(a, b, f)),
    hit: (a, len = 8) => (f < a ? 0 : Math.pow(clamp(1 - (f - a) / len), 2)),
    say: (who, rest = VIS.X) => mouthAt(who, F, rest), loud: (who) => loudAt(who, F), loudAt,
    shake: (a, len, amp) => { const h = f < a ? 0 : clamp(1 - (f - a) / len); if (h > 0) { c.cam.x += Math.sin(f * 2.9 + a) * amp * h; c.cam.y += Math.cos(f * 3.7 + a) * amp * h; c.cam.r += Math.sin(f * 2.1) * amp * 0.03 * h; } },
    layer: (p, fn) => { const m = c.cam, z = 1 + (m.z - 1) * p; g.save(); base(g, scale); g.translate(W / 2, H / 2); if (m.r) g.rotate((m.r * (0.4 + 0.6 * p) * Math.PI) / 180); g.scale(z, z); g.translate(-W / 2 - m.x * p, -H / 2 - m.y * p); fn(g); g.restore(); },
    screen: (fn) => { g.save(); g.setTransform(scale, 0, 0, scale, 0, 0); fn(g); g.restore(); },
  };
  return c;
}
/* ---------- cached paintings ---------- */
const CACHE = new Map<string, Canvas>();
/** A static painting made once per process and slid around afterwards. x, y: its top-left in layer space. */
export function plate(g: G, key: string, x: number, y: number, w: number, h: number, paintIt: (g: G) => void) {
  const k = `${key}@${D.scale}`; let cv = CACHE.get(k);
  if (!cv) {
    cv = createCanvas(Math.ceil(w * D.scale * OVER), Math.ceil(h * D.scale * OVER)); const q = cv.getContext("2d"), s = { ...D }, l = { ...LT.cur };
    q.scale(D.scale * OVER, D.scale * OVER); q.translate(-x, -y); D.k = 1; D.d = 0; D.pen = 1; paintIt(q); Object.assign(D, s); LT.cur = l; CACHE.set(k, cv);
    if (CACHE.size > 22) CACHE.delete(CACHE.keys().next().value!);
  }
  g.drawImage(cv, x, y, w, h);
}
/* ---------- print finish ---------- */
let TOOTH: Float32Array | null = null, TK = "";
function tooth(w: number, h: number, s: number) {
  const k = `${w}x${h}`; if (TOOTH && TK === k) return TOOTH;
  const a = new Float32Array(w * h);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const X = x / s, Y = y / s; a[y * w + x] = (Math.sin(X * 1.35) * 0.5 + Math.sin(Y * 1.35 + (Math.floor(X / 2.33) & 1) * 3.14) * 0.5) * 0.55 + noise1(X * 0.05 + Y * 0.008, 3) * 0.5 + (hash(x * 1.7 + y * 311.3) - 0.5) * 0.8; }
  TOOTH = a; TK = k; return a;
}
const shotAt = (S: Shot[], F: number) => S.find((s) => F >= s.from && F < s.to) ?? S[S.length - 1];
export type Overlay = (c: Ctx) => void;
export function renderFrame(shots: Shot[], F: number, scale: number, overlay?: Overlay): { data: Uint8ClampedArray; w: number; h: number } {
  const s = shotAt(shots, F), w = Math.round(W * scale), h = Math.round(H * scale), cv = createCanvas(w, h), g = cv.getContext("2d");
  g.fillStyle = PAL.night; g.fillRect(0, 0, w, h); base(g, scale);
  const c = ctx(s, F, g, scale); s.draw(c);
  const P = c.post, src = g.getImageData(0, 0, w, h).data, out = new Uint8ClampedArray(src.length), T = tooth(w, h, scale), cx = w / 2, cy = h / 2, gr = 6.5 * P.grain, gt = Math.floor(F / 2);
  let seed = ((gt + 1) * 2654435761) >>> 0 || 1; const slip = P.slip * scale;
  for (let y = 0; y < h; y++) {
    const ny = (y - cy) / cy, row = y * w;
    for (let x = 0; x < w; x++) {
      const nx = (x - cx) / cx, q = nx * nx * 0.55 + ny * ny * 0.6, off = P.ca * scale * nx * (0.35 + q) + slip;
      let xr = (x - off + 0.5) | 0, xb = (x + off + 0.5) | 0; if (xr < 0) xr = 0; else if (xr >= w) xr = w - 1; if (xb < 0) xb = 0; else if (xb >= w) xb = w - 1;
      const i = (row + x) * 4; let r = src[(row + xr) * 4], gg = src[i + 1], b = src[(row + xb) * 4 + 2];
      const l = 0.299 * r + 0.587 * gg + 0.114 * b;
      if (P.sat !== 1) { r = l + (r - l) * P.sat; gg = l + (gg - l) * P.sat; b = l + (b - l) * P.sat; }
      if (P.mono > 0) { const m = l / 255; r += (33 + 222 * m - r) * P.mono; gg += (19 + 217 * m - gg) * P.mono; b += (46 + 152 * m - b) * P.mono; }
      const v = (1 - P.vig * Math.max(0, q - 0.18)) * P.gain; r *= v; gg *= v; b *= v;
      if (P.fade > 0) { r += (P.fadeCol[0] - r) * P.fade; gg += (P.fadeCol[1] - gg) * P.fade; b += (P.fadeCol[2] - b) * P.fade; }
      seed ^= seed << 13; seed ^= seed >>> 17; seed ^= seed << 5; const n = (((seed >>> 0) & 1023) / 1023 - 0.5) * gr + T[row + x] * (2.2 + l * 0.024);
      out[i] = r + n; out[i + 1] = gg + n; out[i + 2] = b + n; out[i + 3] = 255;
    }
  }
  if (overlay) { // captions sit above the print finish so they stay crisp
    const im = g.createImageData(w, h); im.data.set(out); g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.globalCompositeOperation = "source-over"; g.putImageData(im, 0, 0);
    g.setTransform(scale, 0, 0, scale, 0, 0); D.k = 1; D.pen = 1; overlay(c); return { data: g.getImageData(0, 0, w, h).data as Uint8ClampedArray, w, h };
  }
  return { data: out, w, h };
}
