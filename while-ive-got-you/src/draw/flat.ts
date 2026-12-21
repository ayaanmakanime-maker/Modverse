/**
 * Flat-vector drawing kit: smooth paths, flat fills with an even ink outline, one hard-edged cel shade per form,
 * hatched blush, star dots, sparkles, gradients and hand-lettered text. Everything is plain 2D canvas drawing.
 */
import type { SKRSContext2D } from "@napi-rs/canvas";
type CanvasGradient = ReturnType<SKRSContext2D["createLinearGradient"]>;
import { hex, mixRGB, css, rng, type RGB } from "../utilities/math";

export type G = SKRSContext2D;
export type P = [number, number];
export type Fill = string | CanvasGradient;
export const W = 1080, H = 1920;
export const INK = "#15152b";
/** Current outline width in the current transform's units (set per character or per set). */
export const ST = { lw: 8 };

/** Cel-shade tone of a fill: darker and pulled toward plum, as in the reference's skin and cloth shades. */
export function shadeOf(c: string, k = 0.3): string {
  return css(mixRGB(hex(c), hex("#4a2452"), k));
}
export function lighter(c: string, k = 0.3): string {
  return css(mixRGB(hex(c), [255, 248, 236] as RGB, k));
}
export function mix(a: string, b: string, k: number): string {
  return css(mixRGB(hex(a), hex(b), k));
}

/* ---------- paths ---------- */
/** Catmull-Rom spline through the points as cubic Béziers (closed or open). k < 1 tightens the curve. */
export function smooth(g: G, pts: P[], closed = true, k = 1, move = true) {
  const n = pts.length;
  if (n < 2) return;
  const p = (i: number) => (closed ? pts[(i + n) % n] : pts[Math.max(0, Math.min(n - 1, i))]);
  if (move) g.moveTo(pts[0][0], pts[0][1]);
  const segs = closed ? n : n - 1;
  for (let i = 0; i < segs; i++) {
    const p0 = p(i - 1), p1 = p(i), p2 = p(i + 1), p3 = p(i + 2);
    g.bezierCurveTo(
      p1[0] + ((p2[0] - p0[0]) / 6) * k, p1[1] + ((p2[1] - p0[1]) / 6) * k,
      p2[0] - ((p3[0] - p1[0]) / 6) * k, p2[1] - ((p3[1] - p1[1]) / 6) * k,
      p2[0], p2[1],
    );
  }
  if (closed) g.closePath();
}
export function poly(g: G, pts: P[], closed = true) {
  g.moveTo(pts[0][0], pts[0][1]);
  for (let i = 1; i < pts.length; i++) g.lineTo(pts[i][0], pts[i][1]);
  if (closed) g.closePath();
}
export function rr(g: G, x: number, y: number, w: number, h: number, r: number) {
  r = Math.min(r, Math.abs(w) / 2, Math.abs(h) / 2);
  g.moveTo(x + r, y);
  g.arcTo(x + w, y, x + w, y + h, r);
  g.arcTo(x + w, y + h, x, y + h, r);
  g.arcTo(x, y + h, x, y, r);
  g.arcTo(x, y, x + w, y, r);
  g.closePath();
}
export function ell(g: G, cx: number, cy: number, rx: number, ry: number, rot = 0) {
  g.moveTo(cx + rx * Math.cos(rot), cy + rx * Math.sin(rot));
  g.ellipse(cx, cy, Math.abs(rx), Math.abs(ry), rot, 0, Math.PI * 2);
  g.closePath();
}
/** A tube along a polyline (sleeves, cables, trunks): offsets both sides and smooths the outline. */
export function tube(g: G, pts: P[], w0: number, w1: number, capEnd = true) {
  const n = pts.length;
  const L: P[] = [], R: P[] = [];
  for (let i = 0; i < n; i++) {
    const a = pts[Math.max(0, i - 1)], b = pts[Math.min(n - 1, i + 1)];
    let dx = b[0] - a[0], dy = b[1] - a[1];
    const l = Math.hypot(dx, dy) || 1;
    dx /= l; dy /= l;
    const w = (w0 + (w1 - w0) * (i / (n - 1))) / 2;
    L.push([pts[i][0] - dy * w, pts[i][1] + dx * w]);
    R.push([pts[i][0] + dy * w, pts[i][1] - dx * w]);
  }
  const ring: P[] = [...L];
  if (capEnd) {
    const e = pts[n - 1], q = pts[n - 2];
    const l = Math.hypot(e[0] - q[0], e[1] - q[1]) || 1;
    ring.push([e[0] + ((e[0] - q[0]) / l) * w1 * 0.42, e[1] + ((e[1] - q[1]) / l) * w1 * 0.42]);
  }
  ring.push(...R.reverse());
  const s = pts[0], s2 = pts[1];
  const l0 = Math.hypot(s2[0] - s[0], s2[1] - s[1]) || 1;
  ring.push([s[0] - ((s2[0] - s[0]) / l0) * w0 * 0.42, s[1] - ((s2[1] - s[1]) / l0) * w0 * 0.42]);
  smooth(g, ring, true, 0.85);
}

/* ---------- painting ---------- */
/** Fill a path and give it the even ink outline. */
export function ink(g: G, build: () => void, fill: Fill | null, lw = ST.lw, stroke: string = INK) {
  g.beginPath();
  build();
  if (fill) {
    g.fillStyle = fill;
    g.fill();
  }
  if (lw > 0) {
    g.lineWidth = lw;
    g.strokeStyle = stroke;
    g.lineJoin = "round";
    g.lineCap = "round";
    g.stroke();
  }
}
export function fill(g: G, build: () => void, f: Fill, alpha = 1) {
  g.beginPath();
  build();
  const a = g.globalAlpha;
  g.globalAlpha = a * alpha;
  g.fillStyle = f;
  g.fill();
  g.globalAlpha = a;
}
/** Run fn clipped to a path (for cel shades and details that must stay inside a form). */
export function inside(g: G, build: () => void, fn: () => void) {
  g.save();
  g.beginPath();
  build();
  g.clip();
  fn();
  g.restore();
}
/** A filled form with one hard-edged shade region (the shade polygon is clipped to the form), then the outline on top. */
export function form(g: G, build: () => void, base: Fill, shadeCol: string | null, shadePts: P[] | null, lw = ST.lw, extra?: () => void) {
  fill(g, build, base);
  if (shadeCol && shadePts) inside(g, build, () => fill(g, () => smooth(g, shadePts, true, 0.6), shadeCol));
  if (extra) inside(g, build, extra);
  ink(g, build, null, lw);
}
export function line(g: G, pts: P[], lw = ST.lw, color: string = INK, curved = true) {
  g.beginPath();
  if (curved && pts.length > 2) smooth(g, pts, false, 1);
  else poly(g, pts, false);
  g.lineWidth = lw;
  g.strokeStyle = color;
  g.lineCap = "round";
  g.lineJoin = "round";
  g.stroke();
}
export function vgrad(g: G, y0: number, y1: number, stops: [number, string][]) {
  const gr = g.createLinearGradient(0, y0, 0, y1);
  for (const [o, c] of stops) gr.addColorStop(o, c);
  return gr;
}
export function lgrad(g: G, x0: number, y0: number, x1: number, y1: number, stops: [number, string][]) {
  const gr = g.createLinearGradient(x0, y0, x1, y1);
  for (const [o, c] of stops) gr.addColorStop(o, c);
  return gr;
}
/** Soft round glow (lamps, the heart of a light bulb, screens). */
export function glow(g: G, x: number, y: number, r: number, color: string, a = 1) {
  const c = hex(color);
  const gr = g.createRadialGradient(x, y, 0, x, y, r);
  gr.addColorStop(0, css(c, a));
  gr.addColorStop(0.35, css(c, a * 0.45));
  gr.addColorStop(1, css(c, 0));
  g.fillStyle = gr;
  g.fillRect(x - r, y - r, r * 2, r * 2);
}
/** Four-point sparkle. */
export function sparkle(g: G, x: number, y: number, r: number, color = "#fff6d8", a = 1) {
  const k = r * 0.22;
  g.save();
  g.globalAlpha *= a;
  g.beginPath();
  g.moveTo(x, y - r);
  g.quadraticCurveTo(x + k, y - k, x + r, y);
  g.quadraticCurveTo(x + k, y + k, x, y + r);
  g.quadraticCurveTo(x - k, y + k, x - r, y);
  g.quadraticCurveTo(x - k, y - k, x, y - r);
  g.fillStyle = color;
  g.fill();
  g.restore();
}
/** Star dots over a region; a few become sparkles. `tw` (stepped time) makes some of them twinkle. */
export function stars(g: G, seed: number, n: number, x0: number, y0: number, w: number, h: number, tw = 0, color = "#fff4dc") {
  const R = rng(seed);
  for (let i = 0; i < n; i++) {
    const x = x0 + R() * w, y = y0 + R() * h;
    const big = R() < 0.07;
    const ph = R() * 6.28;
    const a = 0.55 + 0.45 * Math.sin(tw * 2.2 + ph);
    if (big) sparkle(g, x, y, 9 + R() * 7, color, 0.6 + 0.4 * a);
    else {
      g.globalAlpha = 0.35 + 0.5 * a * R();
      g.fillStyle = color;
      g.beginPath();
      g.arc(x, y, 1.4 + R() * 2.2, 0, Math.PI * 2);
      g.fill();
      g.globalAlpha = 1;
    }
  }
}
/** Blush: soft pink oval with three short hatch strokes (the reference's cheek mark). */
export function blush(g: G, x: number, y: number, s: number, a = 1, col = "#e8867c") {
  if (a <= 0) return;
  g.save();
  g.globalAlpha *= 0.55 * a;
  fill(g, () => ell(g, x, y, 21 * s, 11.5 * s), col);
  g.globalAlpha = (g.globalAlpha / 0.55) * 0.6;
  for (let i = -1; i <= 1; i++) line(g, [[x + i * 9 * s - 3 * s, y + 6 * s], [x + i * 9 * s + 3 * s, y - 6 * s]], 2.4 * s, INK, false);
  g.restore();
}
/** Hand-lettered text. */
export function text(g: G, s: string, x: number, y: number, size: number, font: string, color: string, align: "left" | "center" | "right" = "center", rot = 0) {
  g.save();
  g.translate(x, y);
  if (rot) g.rotate((rot * Math.PI) / 180);
  g.font = `${size}px "${font}"`;
  g.textAlign = align;
  g.textBaseline = "middle";
  g.fillStyle = color;
  g.fillText(s, 0, 0);
  g.restore();
}
/** Short dashes (wave glints, speed marks, ring lines around a buzzing phone). */
export function dashes(g: G, seed: number, n: number, x0: number, y0: number, w: number, h: number, len: number, lw: number, color: string, drift = 0) {
  const R = rng(seed);
  g.strokeStyle = color;
  g.lineWidth = lw;
  g.lineCap = "round";
  for (let i = 0; i < n; i++) {
    const x = x0 + ((R() * w + drift * (0.5 + R())) % w), y = y0 + R() * h, l = len * (0.5 + R());
    g.beginPath();
    g.moveTo(x, y);
    g.lineTo(x + l, y);
    g.stroke();
  }
}
