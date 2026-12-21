/** Deterministic frame renderer: scene lookup, light grade, soft vignette and film grain (changes 12 times a second). */
import { createCanvas } from "@napi-rs/canvas";
import { W, H } from "../draw/flat";
import { makeCtx, baseTransform, type Scene } from "../scenes/base";
import "./fonts";

export function findScene(scenes: Scene[], t: number): number {
  for (let i = 0; i < scenes.length; i++) if (t >= scenes[i].start - 1e-6 && t < scenes[i].end - 1e-6) return i;
  return t < scenes[0].start ? 0 : scenes.length - 1;
}
const VIG = new Map<string, Float32Array>();
function vignette(w: number, h: number, k: number) {
  const key = `${w}x${h}:${k.toFixed(3)}`;
  let v = VIG.get(key);
  if (!v) {
    v = new Float32Array(w * h);
    for (let y = 0; y < h; y++)
      for (let x = 0; x < w; x++) {
        const dx = (x - w / 2) / (w / 2), dy = (y - h / 2) / (h / 2);
        v[y * w + x] = 1 - k * Math.max(0, dx * dx * 0.6 + dy * dy * 0.5 - 0.18);
      }
    VIG.set(key, v);
  }
  return v;
}

export function renderFrame(scenes: Scene[], t: number, scale = 1, grainAmt = 5): { data: Uint8ClampedArray; w: number; h: number } {
  const s = scenes[findScene(scenes, t)];
  const w = Math.round(W * scale), h = Math.round(H * scale);
  const cv = createCanvas(w, h);
  const g = cv.getContext("2d");
  g.fillStyle = "#15152b";
  g.fillRect(0, 0, w, h);
  baseTransform(g, scale);
  const c = makeCtx(s, t, g, scale);
  s.draw(c);
  const grade = c.grade;
  const img = g.getImageData(0, 0, w, h);
  const px = img.data;
  const sat = grade.sat ?? 1, gain = grade.gain ?? 1, lift = grade.lift ?? 0, tint = grade.tint ?? [1, 1, 1];
  const fade = grade.fade ?? 0, fc = grade.fadeCol ?? [21, 21, 43];
  const V = vignette(w, h, grade.vignette ?? 0.1);
  const gn = grainAmt * (grade.grain ?? 1);
  const lut = [0, 1, 2].map((ch) => {
    const a = new Float32Array(256);
    for (let v = 0; v < 256; v++) a[v] = v * tint[ch] * gain + lift;
    return a;
  });
  let seed = ((Math.floor(t * 12 + 1e-6) + 1) * 2654435761) >>> 0 || 1;
  const n = w * h;
  for (let p = 0; p < n; p++) {
    const di = p * 4;
    let r = px[di], gg = px[di + 1], b = px[di + 2];
    if (sat !== 1) {
      const l = 0.299 * r + 0.587 * gg + 0.114 * b;
      r = Math.max(0, Math.min(255, l + (r - l) * sat)); gg = Math.max(0, Math.min(255, l + (gg - l) * sat)); b = Math.max(0, Math.min(255, l + (b - l) * sat));
    }
    const v = V[p];
    r = lut[0][r | 0] * v; gg = lut[1][gg | 0] * v; b = lut[2][b | 0] * v;
    if (fade > 0) { r += (fc[0] - r) * fade; gg += (fc[1] - gg) * fade; b += (fc[2] - b) * fade; }
    seed ^= seed << 13; seed ^= seed >>> 17; seed ^= seed << 5;
    const nz = (((seed >>> 0) & 1023) / 1023 - 0.5) * gn;
    px[di] = r + nz; px[di + 1] = gg + nz; px[di + 2] = b + nz; px[di + 3] = 255;
  }
  return { data: px, w, h };
}
