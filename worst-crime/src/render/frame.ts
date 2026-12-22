/**
 * Deterministic frame renderer and print post-process: colour-plate split that grows towards the frame edge (instead of
 * lens blur), whole-plate slips and sliced glitches on hits, paper tooth, vignette, grain at 12 a second.
 */
import { createCanvas } from "@napi-rs/canvas";
import { W, H } from "../draw/ink";
import { makeCtx, base, type Scene } from "../scenes/base";
import { hash, noise1 } from "../utilities/math";
import "./fonts";

export function findScene(scenes: Scene[], t: number): number {
  for (let i = 0; i < scenes.length; i++) if (t >= scenes[i].start - 1e-6 && t < scenes[i].end - 1e-6) return i;
  return t < scenes[0].start ? 0 : scenes.length - 1;
}
let PAPER: Float32Array | null = null, PK = "";
function paper(w: number, h: number, s: number) {
  const k = `${w}x${h}`;
  if (PAPER && PK === k) return PAPER;
  const a = new Float32Array(w * h);
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w; x++) {
      const X = x / s, Y = y / s;
      const fib = noise1(X * 0.09 + Y * 0.013, 3) * 0.35 + noise1(Y * 0.11 - X * 0.02, 5) * 0.35;
      a[y * w + x] = fib * 0.5 + (hash(x * 1.7 + y * 311.3) - 0.5) * 0.9;
    }
  PAPER = a; PK = k;
  return a;
}
export function renderFrame(scenes: Scene[], t: number, scale = 1, grainAmt = 1): { data: Uint8ClampedArray; w: number; h: number } {
  const s = scenes[findScene(scenes, t)];
  const w = Math.round(W * scale), h = Math.round(H * scale);
  const cv = createCanvas(w, h);
  const g = cv.getContext("2d");
  g.fillStyle = "#120c1f";
  g.fillRect(0, 0, w, h);
  base(g, scale);
  const c = makeCtx(s, t, g, scale);
  s.draw(c);
  const P = c.post, src = g.getImageData(0, 0, w, h).data, out = new Uint8ClampedArray(src.length);
  const PA = paper(w, h, scale), pk = P.paper * 9, gr = 7 * grainAmt * P.grain;
  let seed = ((Math.floor(t * 12 + 1e-6) + 1) * 2654435761) >>> 0 || 1;
  const gt = Math.floor(t * 12 + 1e-6);
  const cx = w / 2, cy = h / 2;
  // glitch: a few horizontal bands slide sideways and pull their plates apart
  const band = new Int32Array(h), bandCa = new Float32Array(h);
  if (P.glitch > 0.01) {
    const n = 7;
    for (let i = 0; i < n; i++) {
      const y0 = hash(gt * 3.3 + i * 7.1) * h, bh = (0.01 + 0.09 * hash(gt * 1.9 + i * 3.7)) * h, dx = (hash(gt * 5.1 + i * 2.3) - 0.5) * 0.3 * w * P.glitch;
      for (let y = Math.max(0, y0 | 0); y < Math.min(h, y0 + bh); y++) { band[y] = dx | 0; bandCa[y] = 16 * scale * P.glitch; }
    }
  }
  const slip = P.slip * scale;
  for (let y = 0; y < h; y++) {
    const ny = (y - cy) / cy, row = y * w, b0 = band[y];
    for (let x = 0; x < w; x++) {
      const nx = (x - cx) / cx, q = nx * nx * 0.55 + ny * ny * 0.6;
      const off = P.ca * scale * nx * (0.3 + q) + slip + bandCa[y];
      let xs = x + b0; if (xs < 0) xs += w; else if (xs >= w) xs -= w;
      let xr = (xs - off + 0.5) | 0, xb = (xs + off + 0.5) | 0;
      if (xr < 0) xr = 0; else if (xr >= w) xr = w - 1;
      if (xb < 0) xb = 0; else if (xb >= w) xb = w - 1;
      let r = src[(row + xr) * 4], gg = src[(row + xs) * 4 + 1], b = src[(row + xb) * 4 + 2];
      if (P.sat !== 1) { const l = 0.299 * r + 0.587 * gg + 0.114 * b; r = l + (r - l) * P.sat; gg = l + (gg - l) * P.sat; b = l + (b - l) * P.sat; }
      const v = (1 - P.vig * Math.max(0, q - 0.15)) * P.gain;
      r *= v; gg *= v; b *= v;
      if (P.fade > 0) { r += (P.fadeCol[0] - r) * P.fade; gg += (P.fadeCol[1] - gg) * P.fade; b += (P.fadeCol[2] - b) * P.fade; }
      seed ^= seed << 13; seed ^= seed >>> 17; seed ^= seed << 5;
      const n = (((seed >>> 0) & 1023) / 1023 - 0.5) * gr + PA[row + x] * pk, di = (row + x) * 4;
      out[di] = r + n; out[di + 1] = gg + n; out[di + 2] = b + n; out[di + 3] = 255;
    }
  }
  return { data: out, w, h };
}
