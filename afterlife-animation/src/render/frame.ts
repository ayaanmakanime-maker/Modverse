/** Deterministic frame renderer: scene lookup, dissolves, colour grade, vignette, film grain (12 Hz). */
import { createCanvas, type Canvas } from "@napi-rs/canvas";
import { W, H } from "../draw/brush";
import { makeCtx, baseTransform, type Grade, type Scene } from "../scenes/base";
import "./fonts";

function drawScene(s: Scene, t: number, scale: number): { cv: Canvas; grade: Grade } {
  const w = Math.round(W * scale), h = Math.round(H * scale);
  const cv = createCanvas(w, h);
  const g = cv.getContext("2d");
  g.fillStyle = "#000";
  g.fillRect(0, 0, w, h);
  baseTransform(g, scale);
  const c = makeCtx(s, t, g, scale);
  s.draw(c);
  g.setTransform(1, 0, 0, 1, 0, 0);
  g.globalAlpha = 1;
  if (c.grade.blur && c.grade.blur > 0.05) {
    const tmp = createCanvas(w, h);
    const tg = tmp.getContext("2d");
    (tg as unknown as { filter: string }).filter = `blur(${(c.grade.blur * scale).toFixed(2)}px)`;
    tg.drawImage(cv, 0, 0);
    return { cv: tmp, grade: c.grade };
  }
  return { cv, grade: c.grade };
}

export function findScene(scenes: Scene[], t: number): number {
  for (let i = 0; i < scenes.length; i++) if (t >= scenes[i].start && t < scenes[i].end) return i;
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
        v[y * w + x] = 1 - k * Math.max(0, dx * dx * 0.75 + dy * dy * 0.55 - 0.12);
      }
    VIG.set(key, v);
  }
  return v;
}
export function gradeName(g: Grade) { return g; }

export function renderFrame(scenes: Scene[], t: number, scale = 1, grainAmt = 7): { data: Uint8ClampedArray; w: number; h: number } {
  const i = findScene(scenes, t);
  const s = scenes[i];
  let { cv, grade } = drawScene(s, t, scale);
  const w = cv.width, h = cv.height;
  if (s.dissolveIn && i > 0 && t < s.start + s.dissolveIn) {
    const k = (t - s.start) / s.dissolveIn;
    const prev = drawScene(scenes[i - 1], t, scale);
    const mix = createCanvas(w, h);
    const mg = mix.getContext("2d");
    mg.drawImage(prev.cv, 0, 0);
    mg.globalAlpha = k * k * (3 - 2 * k);
    mg.drawImage(cv, 0, 0);
    cv = mix;
    // blend the grades too
    const a = prev.grade, b = grade, e = k * k * (3 - 2 * k);
    const L = (x: number | undefined, y: number | undefined, d: number) => (x ?? d) + ((y ?? d) - (x ?? d)) * e;
    grade = {
      sat: L(a.sat, b.sat, 1), lift: L(a.lift, b.lift, 0), gain: L(a.gain, b.gain, 1), vignette: L(a.vignette, b.vignette, 0.22),
      fade: L(a.fade, b.fade, 0), grain: L(a.grain, b.grain, 1),
      tint: [0, 1, 2].map((j) => L(a.tint?.[j], b.tint?.[j], 1)) as [number, number, number],
      fadeCol: [0, 1, 2].map((j) => L(a.fadeCol?.[j], b.fadeCol?.[j], 0)) as [number, number, number],
    };
  }
  const img = cv.getContext("2d").getImageData(0, 0, w, h);
  const px = img.data;
  const sat = grade.sat ?? 1, tint = grade.tint ?? [1, 1, 1], lift = grade.lift ?? 0, gain = grade.gain ?? 1;
  const fade = grade.fade ?? 0, fc = grade.fadeCol ?? [0, 0, 0];
  const V = vignette(w, h, grade.vignette ?? 0.22);
  const gn = grainAmt * (grade.grain ?? 1);
  // per-channel LUTs for tint, gain and lift
  const lut = [0, 1, 2].map((c) => {
    const a = new Float32Array(256);
    for (let v = 0; v < 256; v++) a[v] = v * tint[c] * gain + lift;
    return a;
  });
  // grain changes 12 times a second (film texture, not boiling)
  let seed = ((Math.floor(t * 12 + 1e-6) + 1) * 2654435761) >>> 0 || 1;
  const n = w * h;
  for (let p = 0; p < n; p++) {
    const di = p * 4;
    let r = px[di], g = px[di + 1], b = px[di + 2];
    if (sat !== 1) {
      const l = 0.299 * r + 0.587 * g + 0.114 * b;
      r = l + (r - l) * sat; g = l + (g - l) * sat; b = l + (b - l) * sat;
      r = r < 0 ? 0 : r > 255 ? 255 : r; g = g < 0 ? 0 : g > 255 ? 255 : g; b = b < 0 ? 0 : b > 255 ? 255 : b;
    }
    const v = V[p];
    r = lut[0][r | 0] * v; g = lut[1][g | 0] * v; b = lut[2][b | 0] * v;
    if (fade > 0) { r += (fc[0] - r) * fade; g += (fc[1] - g) * fade; b += (fc[2] - b) * fade; }
    seed ^= seed << 13; seed ^= seed >>> 17; seed ^= seed << 5;
    const nz = (((seed >>> 0) & 1023) / 1023 - 0.5) * gn;
    px[di] = r + nz; px[di + 1] = g + nz; px[di + 2] = b + nz; px[di + 3] = 255;
  }
  return { data: px, w, h };
}
