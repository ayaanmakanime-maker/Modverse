/** Painting helpers for backgrounds: textured washes, soft light, hatching, perspective, the blue leaf, lettering. */
import { createCanvas, type Canvas } from "@napi-rs/canvas";
import { shape, stroke, smooth, pathOf, shadeCol, mixCol, rgba, rgbOf, DS, type G, type Pt } from "./brush";
import { hash, clamp, lerp, rng } from "../utilities/math";

export const PI = Math.PI;
export const filt = (g: G, f: string) => ((g as unknown as { filter: string }).filter = f);

/** Linear gradient fill of a rectangle. */
export function grad(g: G, x0: number, y0: number, x1: number, y1: number, stops: [number, string][], rect?: [number, number, number, number]) {
  const gr = g.createLinearGradient(x0, y0, x1, y1);
  for (const [o, c] of stops) gr.addColorStop(o, c);
  g.fillStyle = gr;
  if (rect) g.fillRect(...rect);
}
export function radial(g: G, x: number, y: number, r: number, stops: [number, string][]) {
  const gr = g.createRadialGradient(x, y, 0, x, y, r);
  for (const [o, c] of stops) gr.addColorStop(o, c);
  return gr;
}
/** Flat polygon (no smoothing), optional soft edge. */
export function poly(g: G, pts: Pt[], fill: string | object, blur = 0) {
  if (blur > 0) filt(g, `blur(${blur}px)`);
  g.fillStyle = fill as string;
  pathOf(g, pts);
  g.fill();
  if (blur > 0) filt(g, "none");
}
/** Painted polygon: base colour, a darker wash pooled on the shadow side, mottled texture, a coloured (not black) line. */
export function painted(g: G, pts: Pt[], col: string, o: { line?: string | null; lw?: number; shade?: number; seed?: number; round?: number; mottle?: number; light?: Pt; grad?: number } = {}) {
  const seed = o.seed ?? 1;
  const sm = smooth(pts, true, 4, o.round ?? 0.15);
  g.save();
  pathOf(g, sm);
  g.fillStyle = col;
  g.fill();
  g.clip();
  // shading gradient away from the light
  let minx = 1e9, miny = 1e9, maxx = -1e9, maxy = -1e9;
  for (const p of sm) { minx = Math.min(minx, p[0]); maxx = Math.max(maxx, p[0]); miny = Math.min(miny, p[1]); maxy = Math.max(maxy, p[1]); }
  const L = o.light ?? DS.light;
  const cx = (minx + maxx) / 2, cy = (miny + maxy) / 2, R = Math.max(maxx - minx, maxy - miny) / 2;
  const k = o.grad ?? 0.22;
  if (k > 0) {
    const gr = g.createLinearGradient(cx + L[0] * R, cy + L[1] * R, cx - L[0] * R, cy - L[1] * R);
    gr.addColorStop(0, rgba(mixCol(col, "#FFF4DC", 0.5), k * 0.6));
    gr.addColorStop(0.5, rgba(col, 0));
    gr.addColorStop(1, rgba(shadeCol(col, 0.6), k));
    g.fillStyle = gr;
    g.fillRect(minx, miny, maxx - minx, maxy - miny);
  }
  // mottled paint texture
  const m = o.mottle ?? 0.5;
  if (m > 0) mottle(g, minx, miny, maxx - minx, maxy - miny, col, m, seed);
  g.restore();
  if (o.line !== null) stroke(g, pts, { w: o.lw ?? 2.2, col: o.line ?? shadeCol(col, 0.55), closed: true, seed: seed + 7, round: o.round ?? 0.15, boil: 0, wobble: 0.35 });
}
/** Soft blotches of lighter/darker paint inside the current clip. */
export function mottle(g: G, x: number, y: number, w: number, h: number, col: string, amt: number, seed: number) {
  const r = rng(seed * 7919 + 13);
  const n = Math.min(60, Math.max(6, Math.round((w * h) / 9000)));
  filt(g, `blur(${Math.max(4, Math.min(w, h) * 0.06).toFixed(1)}px)`);
  for (let i = 0; i < n; i++) {
    const px = x + r() * w, py = y + r() * h, rr = (0.08 + 0.22 * r()) * Math.min(w, h) + 6;
    g.fillStyle = r() < 0.5 ? rgba(shadeCol(col, 0.82), 0.18 * amt) : rgba(mixCol(col, "#FFFFFF", 0.35), 0.16 * amt);
    g.beginPath();
    g.ellipse(px, py, rr * (0.8 + r()), rr * (0.5 + 0.6 * r()), r() * PI, 0, 2 * PI);
    g.fill();
  }
  filt(g, "none");
}
/** Hatched shadow inside a polygon. */
export function hatch(g: G, pts: Pt[], col: string, o: { ang?: number; gap?: number; w?: number; alpha?: number; seed?: number } = {}) {
  g.save();
  pathOf(g, pts);
  g.clip();
  let minx = 1e9, miny = 1e9, maxx = -1e9, maxy = -1e9;
  for (const p of pts) { minx = Math.min(minx, p[0]); maxx = Math.max(maxx, p[0]); miny = Math.min(miny, p[1]); maxy = Math.max(maxy, p[1]); }
  const a = ((o.ang ?? 60) * PI) / 180, gap = o.gap ?? 9;
  const dx = Math.cos(a), dy = Math.sin(a);
  const D = Math.hypot(maxx - minx, maxy - miny);
  const cx = (minx + maxx) / 2, cy = (miny + maxy) / 2;
  g.globalAlpha = o.alpha ?? 0.35;
  let i = 0;
  for (let s = -D / 2; s < D / 2; s += gap, i++) {
    const ox = cx - dy * s, oy = cy + dx * s;
    const j = (hash((o.seed ?? 1) * 31 + i) - 0.5) * gap * 0.5;
    stroke(g, [[ox - dx * D / 2 + j, oy - dy * D / 2], [ox + dx * D / 2, oy + dy * D / 2 + j]], { w: o.w ?? 1.6, col, seed: i + (o.seed ?? 1), boil: 0, wobble: 0.5, taper: [0.3, 0.3] });
  }
  g.restore();
}
/** Light shaft (screen blend, soft). */
export function shaft(g: G, pts: Pt[], col: string, alpha: number, blur = 18) {
  g.save();
  g.globalCompositeOperation = "screen";
  filt(g, `blur(${blur}px)`);
  const [x0, y0] = pts[0], [x1, y1] = pts[Math.floor(pts.length / 2)];
  const gr = g.createLinearGradient(x0, y0, x1, y1);
  gr.addColorStop(0, rgba(col, alpha));
  gr.addColorStop(1, rgba(col, 0));
  g.fillStyle = gr;
  pathOf(g, pts);
  g.fill();
  filt(g, "none");
  g.restore();
}
export function glow(g: G, x: number, y: number, r: number, col: string, a: number, op: string = "screen") {
  g.save();
  g.globalCompositeOperation = op as "screen";
  g.fillStyle = radial(g, x, y, r, [[0, rgba(col, a)], [0.4, rgba(col, a * 0.45)], [1, rgba(col, 0)]]);
  g.fillRect(x - r, y - r, 2 * r, 2 * r);
  g.restore();
}
/** Catenary-ish sag between two points. */
export function sag(a: Pt, b: Pt, depth: number, n = 16): Pt[] {
  const out: Pt[] = [];
  for (let i = 0; i <= n; i++) {
    const t = i / n;
    out.push([lerp(a[0], b[0], t), lerp(a[1], b[1], t) + depth * 4 * t * (1 - t)]);
  }
  return out;
}

let PAPER: Canvas | null = null;
/** A full-frame paper/paint texture (multiplied over paintings). */
export function paperTexture(): Canvas {
  if (PAPER) return PAPER;
  const w = 1080, h = 1920;
  PAPER = createCanvas(w, h);
  const g = PAPER.getContext("2d");
  g.fillStyle = "#808080";
  g.fillRect(0, 0, w, h);
  const r = rng(4242);
  filt(g, "blur(14px)");
  for (let i = 0; i < 380; i++) {
    const v = Math.round(128 + (r() - 0.5) * 34);
    g.fillStyle = `rgba(${v},${v},${v},0.5)`;
    g.beginPath();
    g.ellipse(r() * w, r() * h, 20 + r() * 90, 14 + r() * 60, r() * PI, 0, 2 * PI);
    g.fill();
  }
  filt(g, "none");
  // fine fibres
  for (let i = 0; i < 2600; i++) {
    const v = Math.round(128 + (r() - 0.5) * 50);
    g.strokeStyle = `rgba(${v},${v},${v},0.35)`;
    g.lineWidth = 0.8;
    const x = r() * w, y = r() * h, a = r() * PI;
    g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * 6, y + Math.sin(a) * 6); g.stroke();
  }
  return PAPER;
}
/** Overlay the paper texture (soft-light) on the current canvas region. */
export function texturize(g: G, x: number, y: number, w: number, h: number, amt = 0.55) {
  g.save();
  g.globalCompositeOperation = "soft-light";
  g.globalAlpha = amt;
  const P = paperTexture();
  for (let yy = y; yy < y + h; yy += 1920) for (let xx = x; xx < x + w; xx += 1080) g.drawImage(P, xx, yy);
  g.restore();
}

// ------------------------------------------------------------------ the blue leaf (motif)
export const LEAF = { col: "#3E7BD6", vein: "#A9C8F2", dark: "#22488C" };
/**
 * A leaf, hand drawn: x,y = stem end; len in px; rot (rad, 0 = tip pointing up); turn = cos of the flip (1 face, -1 back, ~0 edge-on).
 */
export function leaf(g: G, x: number, y: number, len: number, rot: number, turn = 1, o: { col?: string; vein?: string; ink?: string; seed?: number; glow?: number; alpha?: number } = {}) {
  const col = o.col ?? LEAF.col, vein = o.vein ?? LEAF.vein;
  const ink = o.ink ?? "#13213A";
  const sx = Math.max(0.08, Math.abs(turn)) * (turn < 0 ? -1 : 1);
  const c = Math.cos(rot), s = Math.sin(rot);
  const P = (u: number, v: number): Pt => {
    const X = u * len * 0.36 * sx, Y = -v * len;
    return [x + X * c - Y * s, y + X * s + Y * c];
  };
  const al = g.globalAlpha;
  if (o.alpha !== undefined) g.globalAlpha = al * o.alpha;
  if (o.glow) glowLeaf(g, P(0, 0.55), len, o.glow);
  const outline: Pt[] = [P(0, 0.08), P(0.75, 0.3), P(0.95, 0.55), P(0.6, 0.85), P(0.02, 1.08), P(-0.55, 0.84), P(-0.95, 0.52), P(-0.7, 0.26)];
  const lw = Math.max(1.2, len * 0.045);
  shape(g, outline, {
    fill: turn >= 0 ? col : shadeCol(col, 0.78), line: ink, lw, seed: o.seed ?? 3, round: 0.9, boil: 0.5,
    shade: { col: shadeCol(col, 0.62), off: [-DS.light[0] * lw * 1.6, -DS.light[1] * lw * 1.6] },
    extra: (gg) => {
      stroke(gg, [P(0, 0.06), P(0.04, 0.55), P(0.0, 1.0)], { w: lw * 0.8, col: vein, seed: (o.seed ?? 3) + 1, taper: [0.1, 0.8] });
      for (let i = 0; i < 4; i++) {
        const v = 0.25 + i * 0.17;
        for (const sd of [1, -1]) stroke(gg, [P(0.02 * sd, v), P(0.45 * sd, v + 0.12), P(0.7 * sd, v + 0.2 - i * 0.02)], { w: lw * 0.45, col: rgba(vein, 0.85), seed: (o.seed ?? 3) + 10 + i * 2 + sd, taper: [0.2, 0.9] });
      }
    },
  });
  stroke(g, [P(0, 0.1), P(0.02, -0.05), P(-0.04, -0.16)], { w: lw * 0.9, col: ink, seed: (o.seed ?? 3) + 5, taper: [0.2, 0.5] });
  g.globalAlpha = al;
}
function glowLeaf(g: G, p: Pt, len: number, a: number) {
  glow(g, p[0], p[1], len * 1.3, "#8DB8F5", 0.45 * a);
}
/** A drifting leaf path: sway, slow fall, turning over. Returns position, rotation and flip. */
export function drift(t: number, x0: number, y0: number, o: { fall?: number; sway?: number; freq?: number; seed?: number } = {}) {
  const sd = o.seed ?? 1;
  const f = o.freq ?? 0.55;
  const x = x0 + Math.sin(t * f * 2 * PI + sd) * (o.sway ?? 90) + t * 18 * Math.sin(sd);
  const y = y0 + t * (o.fall ?? 120) + Math.sin(t * f * 4 * PI + sd) * 14;
  const rot = Math.sin(t * f * 2 * PI + sd + 0.8) * 0.9 + 0.3;
  const turn = Math.cos(t * f * 1.3 * PI + sd);
  return { x, y, rot, turn };
}

// ------------------------------------------------------------------ hand lettering
/** Letters laid along a polyline (banner sag), each with a little hand-placed wobble. */
export function letters(g: G, text: string, path: Pt[], o: { font: string; size: number; col: string; seed?: number; line?: string; wobble?: number; spacing?: number }) {
  g.font = `${o.size}px "${o.font}"`;
  const widths = [...text].map((ch) => g.measureText(ch).width * (o.spacing ?? 1.04));
  const total = widths.reduce((a, b) => a + b, 0);
  // arc length param
  const segs: number[] = [0];
  for (let i = 1; i < path.length; i++) segs.push(segs[i - 1] + Math.hypot(path[i][0] - path[i - 1][0], path[i][1] - path[i - 1][1]));
  const L = segs[segs.length - 1];
  const at = (d: number): { p: Pt; a: number } => {
    d = clamp(d, 0, L - 1e-3);
    let i = 1;
    while (i < segs.length - 1 && segs[i] < d) i++;
    const t = (d - segs[i - 1]) / (segs[i] - segs[i - 1] || 1);
    const a = path[i - 1], b = path[i];
    return { p: [lerp(a[0], b[0], t), lerp(a[1], b[1], t)], a: Math.atan2(b[1] - a[1], b[0] - a[0]) };
  };
  let d = (L - total) / 2;
  [...text].forEach((ch, i) => {
    const w = widths[i];
    const { p, a } = at(d + w / 2);
    const wob = (o.wobble ?? 0.06) * (hash((o.seed ?? 1) * 17 + i) - 0.5) * 2;
    g.save();
    g.translate(p[0], p[1]);
    g.rotate(a + wob);
    g.textAlign = "center";
    g.textBaseline = "middle";
    if (o.line) { g.strokeStyle = o.line; g.lineWidth = o.size * 0.06; g.lineJoin = "round"; g.strokeText(ch, 0, 0); }
    g.fillStyle = o.col;
    g.fillText(ch, 0, (hash(i * 3.7 + (o.seed ?? 1)) - 0.5) * o.size * 0.06);
    g.restore();
    d += w;
  });
}
export { rgbOf };
