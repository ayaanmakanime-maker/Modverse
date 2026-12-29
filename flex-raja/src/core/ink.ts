/**
 * The print kit: everything the film's comic look is made of, on a plain 2D canvas.
 *  - brush():  variable-width ink with pressure taper; the outline is redrawn ("boils") with every new drawing
 *  - form():   a flat colour plate printed slightly off-register from its ink, with clipped shading inside
 *  - dots() / tone(): halftone. dots() is a linear ramp inside the current clip; tone() turns any soft painting into dots or engraved lines
 *  - wash(), splat(), krackle(), burst(), hatch(), lettering()
 * Widths and halftone cells are given in final 1080-wide pixels and stay constant whatever scale a drawing is placed at.
 */
import { createCanvas, type Canvas, type SKRSContext2D } from "@napi-rs/canvas";
import { hash, noise1, rng, clamp } from "./math";
import { ff } from "./fonts";

export type G = SKRSContext2D;
export type P = [number, number];
export const W = 1080, H = 1920;
export const INK = "#21132E";

/** Per-frame drawing state. k: how many output pixels one local unit covers (tracked by at()). d: drawing number. */
export const D = { k: 1, pen: 1, d: 0, boil: 1, reg: [3.5, -2.5] as P, ink: INK, scale: 1 };

/** Place a drawing: translate, rotate (degrees), scale. Keeps line widths and dot sizes constant on screen. */
export function at(g: G, x: number, y: number, s: number, rot: number, fn: () => void, flip = false) {
  const k0 = D.k;
  g.save();
  g.translate(x, y);
  if (rot) g.rotate((rot * Math.PI) / 180);
  g.scale(flip ? -s : s, s);
  D.k = k0 * s;
  fn();
  D.k = k0;
  g.restore();
}

/* ---------- curves ---------- */
/** Catmull-Rom sampling; round 0 = polygon, 1 = full spline. */
export function curve(pts: P[], closed = false, round = 1, n = 7): P[] {
  if (pts.length < 3 || round <= 0) return pts.slice();
  const N = pts.length, out: P[] = [];
  const get = (i: number) => (closed ? pts[((i % N) + N) % N] : pts[Math.max(0, Math.min(N - 1, i))]);
  for (let i = 0; i < (closed ? N : N - 1); i++) {
    const a = get(i - 1), b = get(i), c = get(i + 1), d = get(i + 2);
    for (let j = 0; j < n; j++) {
      const t = j / n, t2 = t * t, t3 = t2 * t;
      const f = (q: 0 | 1) => 0.5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t2 + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * t3);
      const lx = b[0] + (c[0] - b[0]) * t, ly = b[1] + (c[1] - b[1]) * t;
      out.push([lx + (f(0) - lx) * round, ly + (f(1) - ly) * round]);
    }
  }
  if (!closed) out.push(pts[N - 1]);
  return out;
}
export function boil(pts: P[], px: number, seed: number): P[] {
  const a = (px * D.boil) / D.k;
  if (a <= 0) return pts;
  return pts.map((p, i) => [p[0] + (hash(seed * 7.31 + i * 1.37 + D.d * 3.17) - 0.5) * 2 * a, p[1] + (hash(seed * 3.77 + i * 2.11 + D.d * 5.29) - 0.5) * 2 * a]);
}
export function trace(g: G, pts: P[], closed = true) {
  g.beginPath();
  pts.forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])));
  if (closed) g.closePath();
}
export const ellipse = (x: number, y: number, rx: number, ry: number, n = 14, rot = 0): P[] =>
  Array.from({ length: n }, (_, i) => {
    const a = (i / n) * Math.PI * 2, c = Math.cos(rot), s = Math.sin(rot), u = Math.cos(a) * rx, v = Math.sin(a) * ry;
    return [x + u * c - v * s, y + u * s + v * c] as P;
  });
export const rect = (x: number, y: number, w: number, h: number): P[] => [[x, y], [x + w, y], [x + w, y + h], [x, y + h]];

/* ---------- ink ---------- */
export type BrushOpt = { col?: string; taper?: [number, number]; closed?: boolean; seed?: number; round?: number; wob?: number; heavy?: number; boil?: number; light?: P };
/** Ink stroke of width w (output px). heavy > 0 thickens the side facing away from the light. */
export function brush(g: G, ctrl: P[], w: number, o: BrushOpt = {}) {
  if (ctrl.length < 2 || w <= 0) return;
  const seed = o.seed ?? 1, k = D.k;
  const c0 = boil(ctrl, o.boil ?? 0.9, seed);
  const pts = curve(c0, !!o.closed, o.round ?? 1);
  if (o.closed) pts.push(pts[0]);
  const n = pts.length, L = [0];
  for (let i = 1; i < n; i++) L.push(L[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
  const tot = L[n - 1] || 1;
  const [ta, tb] = o.taper ?? (o.closed ? [0, 0] : [0.3, 0.4]);
  const lt = o.light ?? [-0.5, -0.85];
  const A: P[] = [], B: P[] = [];
  for (let i = 0; i < n; i++) {
    const a = pts[Math.max(0, i - 1)], b = pts[Math.min(n - 1, i + 1)];
    let nx = -(b[1] - a[1]), ny = b[0] - a[0];
    const nl = Math.hypot(nx, ny) || 1;
    nx /= nl; ny /= nl;
    const u = L[i] / tot;
    let ww = (w * D.pen) / k;
    if (ta > 0 && u < ta) ww *= 0.12 + 0.88 * Math.sin((u / ta) * Math.PI / 2);
    if (tb > 0 && u > 1 - tb) ww *= 0.12 + 0.88 * Math.sin(((1 - u) / tb) * Math.PI / 2);
    ww *= 1 + (o.wob ?? 0.2) * noise1((L[i] * k) / 30 + seed * 3.1 + D.d * 0.4, seed);
    if (o.heavy) ww *= 1 + o.heavy * Math.max(-0.5, -(nx * lt[0] + ny * lt[1]));
    const h = Math.max(0.35 / k, ww / 2);
    A.push([pts[i][0] + nx * h, pts[i][1] + ny * h]);
    B.push([pts[i][0] - nx * h, pts[i][1] - ny * h]);
  }
  g.fillStyle = o.col ?? D.ink;
  g.beginPath();
  A.forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])));
  for (let i = n - 1; i >= 0; i--) g.lineTo(B[i][0], B[i][1]);
  g.closePath();
  g.fill();
}

export type FormOpt = { ink?: number; round?: number; seed?: number; reg?: number; in?: (g: G) => void; col?: string; heavy?: number; boil?: number };
/** A printed form: colour plate (off-register), clipped inner shading, ink outline. ink = outline px (0 = none). */
export function form(g: G, ctrl: P[], fill: string | null, o: FormOpt = {}) {
  const seed = o.seed ?? 1;
  const c = boil(ctrl, o.boil ?? 0.9, seed);
  const path = curve(c, true, o.round ?? 1);
  g.save();
  if (fill) {
    const r = (o.reg ?? 1) / D.k;
    g.save();
    g.translate(D.reg[0] * r, D.reg[1] * r);
    trace(g, path);
    g.fillStyle = fill;
    g.fill();
    if (o.in) { g.clip(); o.in(g); }
    g.restore();
  }
  g.restore();
  if (o.ink !== 0) brush(g, c, o.ink ?? 6, { closed: true, seed: seed + 11, round: o.round ?? 1, heavy: o.heavy ?? 0.75, boil: 0, col: o.col });
}
/** Flat shape with no ink. */
export function flat(g: G, pts: P[], col: string, round = 0) {
  trace(g, curve(pts, true, round));
  g.fillStyle = col;
  g.fill();
}
export function clipTo(g: G, pts: P[], round: number, fn: () => void) {
  g.save();
  trace(g, curve(pts, true, round));
  g.clip();
  fn();
  g.restore();
}

/* ---------- colour ---------- */
export type RGB = [number, number, number];
export const rgb = (h: string): RGB => {
  const n = parseInt(h.length === 4 ? h.slice(1).replace(/./g, "$&$&") : h.slice(1), 16);
  return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
};
export const hexs = (c: number[]) => "#" + c.slice(0, 3).map((v) => Math.round(clamp(v, 0, 255)).toString(16).padStart(2, "0")).join("");
export const mix = (a: string, b: string, t: number) => { const A = rgb(a), B = rgb(b); return hexs(A.map((v, i) => v + (B[i] - v) * t)); };
export const mul = (a: string, b: string) => { const A = rgb(a), B = rgb(b); return hexs(A.map((v, i) => (v * B[i]) / 255)); };
export const rgba = (h: string, a: number) => { const c = rgb(h); return `rgba(${c[0]},${c[1]},${c[2]},${a})`; };

/* ---------- halftone ---------- */
/**
 * Halftone ramp inside the current clip. Covers the box [x0,y0,x1,y1]; dot size grows from a at point A to b at point B
 * (0 = nothing, 1 = solid). cell in output px.
 */
export function dots(g: G, box: [number, number, number, number], A: P, B: P, a: number, b: number, col: string, cell = 13, ang = 24) {
  const s = cell / D.k, r = (ang * Math.PI) / 180, c = Math.cos(r), n = Math.sin(r);
  const [x0, y0, x1, y1] = box, cx = (x0 + x1) / 2, cy = (y0 + y1) / 2;
  const R = Math.hypot(x1 - x0, y1 - y0) / 2, m = Math.ceil(R / s), mj = Math.ceil(m / 0.87) + 1;
  const dx = B[0] - A[0], dy = B[1] - A[1], dd = dx * dx + dy * dy || 1;
  g.fillStyle = col;
  g.beginPath();
  for (let i = -m; i <= m; i++)
    for (let j = -mj; j <= mj; j++) {
      const u = (i + (j & 1 ? 0.5 : 0)) * s, v = j * s * 0.87;
      const x = cx + u * c - v * n, y = cy + u * n + v * c;
      if (x < x0 - s || x > x1 + s || y < y0 - s || y > y1 + s) continue;
      const t = clamp(((x - A[0]) * dx + (y - A[1]) * dy) / dd), q = a + (b - a) * t;
      if (q <= 0.015) continue;
      const rad = s * 0.62 * Math.sqrt(Math.min(1.15, q));
      g.moveTo(x + rad, y);
      g.arc(x, y, rad, 0, Math.PI * 2);
    }
  g.fill();
}
let TB: Canvas | null = null;
export type ToneOpt = { col: string; cell?: number; ang?: number; kind?: "dots" | "lines"; op?: GlobalCompositeOperation; gain?: number };
type GlobalCompositeOperation = "source-over" | "multiply" | "screen" | "lighter" | "overlay";
/** Paint anything soft (alpha = how much ink) and print it as halftone over the whole frame. The painting uses the current transform. */
export function tone(g: G, paint: (q: G) => void, o: ToneOpt) {
  const q = 0.2, w = Math.ceil(W * q), h = Math.ceil(H * q);
  if (!TB) TB = createCanvas(w, h);
  const t = TB.getContext("2d");
  t.setTransform(1, 0, 0, 1, 0, 0);
  t.clearRect(0, 0, w, h);
  const m = g.getTransform(), f = q / D.scale;
  t.setTransform(m.a * f, m.b * f, m.c * f, m.d * f, m.e * f, m.f * f);
  t.save();
  paint(t);
  t.restore();
  const px = t.getImageData(0, 0, w, h).data;
  const A = (x: number, y: number) => {
    const i = (x * q) | 0, j = (y * q) | 0;
    return i < 0 || j < 0 || i >= w || j >= h ? 0 : (px[(j * w + i) * 4 + 3] / 255) * (o.gain ?? 1);
  };
  g.save();
  g.setTransform(D.scale, 0, 0, D.scale, 0, 0);
  if (o.op) g.globalCompositeOperation = o.op;
  g.fillStyle = o.col;
  g.beginPath();
  const s = o.cell ?? 14, r = ((o.ang ?? 24) * Math.PI) / 180, c = Math.cos(r), n = Math.sin(r);
  const R = Math.hypot(W, H) / 2 + s, mm = Math.ceil(R / s);
  if ((o.kind ?? "dots") === "dots") {
    for (let i = -mm; i <= mm; i++)
      for (let j = -mm * 1.2; j <= mm * 1.2; j++) {
        const jj = Math.round(j), u = (i + (jj & 1 ? 0.5 : 0)) * s, v = jj * s * 0.87;
        const x = W / 2 + u * c - v * n, y = H / 2 + u * n + v * c;
        if (x < -s || x > W + s || y < -s || y > H + s) continue;
        const a = A(clamp(x, 0, W - 1), clamp(y, 0, H - 1));
        if (a < 0.02) continue;
        const rad = s * 0.62 * Math.sqrt(Math.min(1.15, a));
        g.moveTo(x + rad, y);
        g.arc(x, y, rad, 0, Math.PI * 2);
      }
  } else {
    // engraved lines: the line swells with the tone
    const st = 9;
    for (let j = -mm; j <= mm; j++) {
      const v = j * s;
      let up: P[] = [], dn: P[] = [];
      const flush = () => {
        if (up.length > 1) {
          g.moveTo(up[0][0], up[0][1]);
          for (const p of up) g.lineTo(p[0], p[1]);
          for (let i = dn.length - 1; i >= 0; i--) g.lineTo(dn[i][0], dn[i][1]);
          g.closePath();
        }
        up = []; dn = [];
      };
      for (let u = -R; u <= R; u += st) {
        const x = W / 2 + u * c - v * n, y = H / 2 + u * n + v * c;
        const a = x < -st || x > W + st || y < -st || y > H + st ? 0 : A(clamp(x, 0, W - 1), clamp(y, 0, H - 1));
        if (a < 0.04) { flush(); continue; }
        const hw = s * 0.5 * Math.min(1.05, a) * (1 + 0.16 * noise1(u / 38 + j * 9.7, j & 63));
        up.push([x - -n * hw, y - c * hw]);
        dn.push([x + -n * hw, y + c * hw]);
      }
      flush();
    }
  }
  g.fill();
  g.restore();
}
export function radial(g: G, x: number, y: number, r0: number, r1: number, stops: [number, string][]) {
  const gr = g.createRadialGradient(x, y, r0, x, y, r1);
  for (const [p, c] of stops) gr.addColorStop(p, c);
  return gr;
}
export function linear(g: G, x0: number, y0: number, x1: number, y1: number, stops: [number, string][]) {
  const gr = g.createLinearGradient(x0, y0, x1, y1);
  for (const [p, c] of stops) gr.addColorStop(p, c);
  return gr;
}
export function fillAll(g: G, col: string | ReturnType<typeof linear>, m = 600) {
  g.fillStyle = col;
  g.fillRect(-m, -m, W + 2 * m, H + 2 * m);
}

/* ---------- comic devices ---------- */
/** Parallel pen hatching: n strokes of length len at angle ang, spaced gap (local units), centred on x,y. */
export function hatch(g: G, x: number, y: number, len: number, ang: number, n: number, gap: number, w = 3, col?: string, seed = 5) {
  const a = (ang * Math.PI) / 180, c = Math.cos(a), s = Math.sin(a);
  for (let i = 0; i < n; i++) {
    const o = (i - (n - 1) / 2) * gap, l = (len / 2) * (0.7 + 0.5 * hash(seed + i * 3.3)), sh = (hash(seed + i * 9.1) - 0.5) * len * 0.15;
    const cx = x - s * o + c * sh, cy = y + c * o + s * sh;
    brush(g, [[cx - c * l, cy - s * l], [cx + c * l, cy + s * l]], w, { col, taper: [0.2, 0.6], seed: seed + i, wob: 0.3 });
  }
}
/** Radial wedges (impact or speed lines) between radii r0 and r1. */
export function burst(g: G, x: number, y: number, r0: number, r1: number, n: number, col: string, seed = 1, fat = 0.5, jit = 0.35) {
  g.fillStyle = col;
  g.beginPath();
  for (let i = 0; i < n; i++) {
    const a = ((i + (hash(seed + i * 1.7) - 0.5) * 0.8) / n) * Math.PI * 2, hw = (Math.PI / n) * fat * (0.35 + hash(seed + i * 5.1));
    const ri = r0 * (1 + (hash(seed + i * 2.9) - 0.3) * jit);
    g.moveTo(x + Math.cos(a) * ri, y + Math.sin(a) * ri);
    g.lineTo(x + Math.cos(a - hw) * r1, y + Math.sin(a - hw) * r1);
    g.lineTo(x + Math.cos(a + hw) * r1, y + Math.sin(a + hw) * r1);
    g.closePath();
  }
  g.fill();
}
/** Star burst balloon outline. */
export const star = (x: number, y: number, r0: number, r1: number, n: number, seed = 1, sx = 1): P[] =>
  Array.from({ length: n * 2 }, (_, i) => {
    const a = (i / (n * 2)) * Math.PI * 2 - Math.PI / 2, r = (i & 1 ? r0 : r1) * (0.86 + 0.28 * hash(seed + i * 3.1));
    return [x + Math.cos(a) * r * sx, y + Math.sin(a) * r] as P;
  });
/** Clusters of energy dots (black circles crowding along a curve). */
export function krackle(g: G, pts: P[], spread: number, n: number, rmax: number, col: string, seed = 1) {
  const c = curve(pts, false, 1, 16);
  g.fillStyle = col;
  g.beginPath();
  for (let i = 0; i < n; i++) {
    const p = c[Math.floor(hash(seed + i * 1.1) * c.length)], a = hash(seed + i * 2.3) * 6.283, d = Math.pow(hash(seed + i * 4.7), 1.5) * spread;
    const r = rmax * (0.15 + 0.85 * Math.pow(hash(seed + i * 6.1), 2)) * (1 - 0.6 * (d / spread));
    const x = p[0] + Math.cos(a) * d, y = p[1] + Math.sin(a) * d;
    g.moveTo(x + r, y);
    g.arc(x, y, r, 0, 6.2832);
  }
  g.fill();
}
/** Ink or paint splatter. */
export function splat(g: G, x: number, y: number, r: number, col: string, seed = 1, drops = 26) {
  const n = 22, pts: P[] = [];
  for (let i = 0; i < n; i++) {
    const a = (i / n) * 6.283, k = i % 3 === 0 ? 1.1 + 0.7 * hash(seed + i) : 0.62 + 0.2 * hash(seed + i * 2.2);
    pts.push([x + Math.cos(a) * r * k, y + Math.sin(a) * r * k]);
  }
  flat(g, pts, col, 1);
  g.beginPath();
  for (let i = 0; i < drops; i++) {
    const a = hash(seed + i * 7.7) * 6.283, d = r * (1.2 + 1.6 * hash(seed + i * 3.9)), q = r * 0.13 * Math.pow(hash(seed + i * 5.5), 2) + r * 0.012;
    g.moveTo(x + Math.cos(a) * d + q, y + Math.sin(a) * d);
    g.arc(x + Math.cos(a) * d, y + Math.sin(a) * d, q, 0, 6.2832);
  }
  g.fill();
}
/** Watercolour wash: many thin, differently frayed layers, so edges pool and the middle stays uneven. */
export function wash(g: G, pts: P[], col: string, seed = 1, layers = 22, fray = 0.22, alpha = 0.055) {
  const R = rng(seed * 977 + 13);
  const deform = (p: P[], v: number, it: number): P[] => {
    let q = p;
    for (let k = 0; k < it; k++) {
      const o: P[] = [];
      for (let i = 0; i < q.length; i++) {
        const a = q[i], b = q[(i + 1) % q.length], l = Math.hypot(b[0] - a[0], b[1] - a[1]), t = 0.3 + 0.4 * R();
        const s = (R() + R() + R() - 1.5) * l * v, nx = -(b[1] - a[1]) / (l || 1), ny = (b[0] - a[0]) / (l || 1);
        o.push(a, [a[0] + (b[0] - a[0]) * t + nx * s, a[1] + (b[1] - a[1]) * t + ny * s]);
      }
      q = o;
    }
    return q;
  };
  const base = deform(pts, fray, 3);
  g.fillStyle = rgba(col, alpha);
  for (let i = 0; i < layers; i++) { trace(g, deform(base, fray * 1.2, 3)); g.fill(); }
  g.strokeStyle = rgba(col, 0.16);
  g.lineWidth = 3 / D.k;
  trace(g, deform(base, fray * 0.5, 2));
  g.stroke();
}
/** Paint drip running down from (x, y). */
export function drip(g: G, x: number, y: number, len: number, w: number, col: string) {
  if (len <= 0) return;
  flat(g, [[x - w * 0.8, y - w], [x - w * 0.55, y + w * 1.2], [x - w * 0.42, y + len * 0.8], [x - w * 0.75, y + len - w * 0.4], [x, y + len + w * 0.5], [x + w * 0.75, y + len - w * 0.4], [x + w * 0.42, y + len * 0.8], [x + w * 0.55, y + w * 1.2], [x + w * 0.8, y - w]], col, 1);
}

export type LetterOpt = { col?: string; edge?: string; edgeW?: number; drop?: P; dropCol?: string; skew?: number; rot?: number; font?: string; align?: "center" | "left" | "right"; dotsCol?: string; sx?: number; plate?: P | null };
/** Hand-set comic lettering: extruded drop, thick edge, halftone in the face, one plate off-register. */
export function lettering(g: G, str: string, x: number, y: number, size: number, o: LetterOpt = {}) {
  g.save();
  g.translate(x, y);
  if (o.rot) g.rotate((o.rot * Math.PI) / 180);
  g.transform(o.sx ?? 1, 0, o.skew ?? 0, 1, 0, 0);
  g.font = `${size}px ${ff(o.font ?? "Baloo")}`;
  g.textAlign = o.align ?? "center";
  g.textBaseline = "middle";
  g.lineJoin = "round";
  const ew = o.edgeW ?? size * 0.1, dr = o.drop ?? [size * 0.07, size * 0.08];
  if (dr[0] || dr[1]) {
    g.strokeStyle = g.fillStyle = o.dropCol ?? D.ink;
    g.lineWidth = ew;
    for (let i = 6; i > 0; i--) { g.strokeText(str, (dr[0] * i) / 6, (dr[1] * i) / 6); g.fillText(str, (dr[0] * i) / 6, (dr[1] * i) / 6); }
  }
  if (ew > 0) { g.strokeStyle = o.edge ?? D.ink; g.lineWidth = ew; g.strokeText(str, 0, 0); }
  if (o.plate !== null) { const p = o.plate ?? [size * 0.03, -size * 0.02]; g.fillStyle = "#26e0ff"; g.fillText(str, -p[0], -p[1]); g.fillStyle = "#ff2b7a"; g.fillText(str, p[0], p[1]); }
  g.fillStyle = o.col ?? "#fff";
  g.fillText(str, 0, 0);
  g.restore();
}
