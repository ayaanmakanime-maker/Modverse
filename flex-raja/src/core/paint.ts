/**
 * Hoarding paint. Every form is built the way a Mumbai cinema-banner painter blocks one in: a dark violet shadow mass, a body
 * colour laid over it, a hot light plane laid over that, bristle texture, then a dry dark contour. All of it is flat 2D
 * artwork: each plane is the same silhouette slid towards the painted light and re-cut with a ragged brush edge.
 */
import { createCanvas, type Canvas } from "@napi-rs/canvas";
import { type G, type P, D, INK, W, H, at, boil, brush, curve, flat, trace, mix, mul, rgba, ellipse } from "./ink";
import { hash, noise1, clamp, rng } from "./math";
export * from "./ink";
export * from "./math";

export const PAL = { night: "#21132E", gold: "#FF9D16", rani: "#F52879", sea: "#007D78", paper: "#FFECC6", blood: "#E3261B", dusk: "#4A2468" };
export type Light = { dir: P; shade: string; hot: string; rim: string | null; tex: number };
/** dir points towards the light in screen space. */
export const LT = { cur: { dir: [-0.62, -0.78], shade: "#7a3f8f", hot: "#ffd36b", rim: null, tex: 0.5 } as Light };
export const withLight = (l: Partial<Light>, fn: () => void) => { const o = LT.cur; LT.cur = { ...o, ...l }; fn(); LT.cur = o; };

export const bbox = (p: P[]) => {
  let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
  for (const [x, y] of p) { if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
  return { x0, y0, x1, y1, w: x1 - x0, h: y1 - y0 };
};
/** The light direction in the current local axes, so a rotated or mirrored drawing is still lit from the same side of the frame. */
export function lightHere(g: G): P {
  const m = g.getTransform(), d = m.a * m.d - m.b * m.c || 1, [x, y] = LT.cur.dir;
  const u = (m.d * x - m.c * y) / d, v = (-m.b * x + m.a * y) / d, l = Math.hypot(u, v) || 1;
  return [u / l, v / l];
}
/* ---------- bristles ---------- */
let BR: Canvas[] | null = null;
function bristles(i: number) {
  if (!BR) BR = [0, 1, 2].map((k) => {
    const n = 640, c = createCanvas(n, n), g = c.getContext("2d"), R = rng(77 + k * 31);
    g.fillStyle = "#808080"; g.fillRect(0, 0, n, n);
    for (let j = 0; j < 2600; j++) {
      const y = R() * n, x = R() * n, l = 60 + R() * 260, w = 0.6 + R() * 3.4, a = 0.05 + R() * 0.3;
      g.strokeStyle = R() < 0.5 ? `rgba(255,255,255,${a})` : `rgba(20,0,30,${a})`; g.lineWidth = w; g.lineCap = "round";
      for (const ox of [0, -n]) for (const oy of [0, -n]) { g.beginPath(); g.moveTo(x + ox, y + oy); g.quadraticCurveTo(x + ox + l / 2, y + oy + (R() - 0.5) * 10, x + ox + l, y + oy + (R() - 0.5) * 8); g.stroke(); }
    }
    return c;
  });
  return BR[i % 3];
}
/** One pattern per texture for the whole run: making one copies 1.6 MB, and a frame has hundreds of brush strokes. */
const BP: ReturnType<G["createPattern"]>[] = [];
function bristlePattern(i: number) { const k = ((i % 3) + 3) % 3; return (BP[k] ??= createCanvas(8, 8).getContext("2d").createPattern(bristles(k) as never, "repeat")); }
/** Brush texture over the current clip. ang in degrees; anchored to the drawing so it travels with it. */
export function texture(g: G, B: { x0: number; y0: number; w: number; h: number }, ang: number, amt: number, seed = 0, scale = 1) {
  if (amt <= 0.01) return;
  const k = D.k, r = (Math.hypot(B.w, B.h) / 2) * k + 4, cx = B.x0 + B.w / 2, cy = B.y0 + B.h / 2;
  g.save();
  g.translate(cx, cy); g.rotate((ang * Math.PI) / 180); g.scale(scale / k, scale / k);
  g.globalCompositeOperation = "soft-light"; g.globalAlpha = clamp(amt);
  g.fillStyle = bristlePattern(Math.round(seed) + Math.floor(D.d / 4));
  g.translate(-r + (hash(seed) * 300), -r + hash(seed + 5) * 300);
  g.fillRect(-400, -400, (2 * r + 700) / scale, (2 * r + 700) / scale);
  g.restore();
}
/** Ragged copy of a path: the edge a loaded flat brush leaves. */
const rag = (p: P[], dx: number, dy: number, a: number, seed: number): P[] =>
  p.map((q, i) => { const n = (noise1(i * 0.9 + seed * 3.3, seed) * 0.7 + (hash(i * 1.9 + seed * 7 + Math.floor(D.d / 2) * 0.37) - 0.5) * 0.8) * a; return [q[0] + dx * (1 + n), q[1] + dy * (1 + n)]; });

export type PaintOpt = {
  ink?: number; round?: number; seed?: number; sz?: number; shade?: number; hot?: number; tex?: number; ang?: number; heavy?: number; boil?: number;
  sc?: string; hc?: string; col?: string; in?: (g: G) => void; rim?: string | null; flatFill?: boolean;
};
export const shadeOf = (c: string, k = 1) => mix(c, mul(c, LT.cur.shade), k);
/** Warm colours go towards the lamp; cool cloth lifts and leans pink instead, so it never turns to mud. */
export const hotOf = (c: string, k = 1) => { const n = parseInt(c.slice(1), 16), r = n >> 16, b = n & 255; return mix(c, r - b > 40 ? mix(c, LT.cur.hot, 0.55) : mix(mix(c, "#ffffff", 0.34), LT.cur.hot, 0.14), k); };
/** One painted form. sz: how thick the form reads (sets the width of its shadow and light planes). */
export function paint(g: G, ctrl: P[], base: string, o: PaintOpt = {}): P[] {
  const seed = o.seed ?? 1, c = boil(ctrl, o.boil ?? 0.7, seed), path = curve(c, true, o.round ?? 1), B = bbox(path);
  const sz = o.sz ?? Math.min(B.w, B.h), l = lightHere(g), s = o.shade ?? 1, h = o.hot ?? 1;
  g.save();
  trace(g, path);
  g.fillStyle = o.flatFill ? base : o.sc ?? shadeOf(base); g.fill(); g.clip();
  if (!o.flatFill) {
    const dense = path.length < 60 ? curve(c, true, o.round ?? 1, 14) : path;
    trace(g, rag(dense, l[0] * sz * 0.17 * s, l[1] * sz * 0.17 * s, 0.32, seed)); g.fillStyle = base; g.fill();
    if (h > 0) { trace(g, rag(dense, l[0] * sz * 0.5, l[1] * sz * 0.5, 0.2, seed + 3)); g.fillStyle = rgba(o.hc ?? hotOf(base), 0.85 * Math.min(1, h)); g.fill(); }
  }
  o.in?.(g);
  texture(g, B, o.ang ?? 62, (o.tex ?? 1) * LT.cur.tex, seed);
  const rim = o.rim === undefined ? LT.cur.rim : o.rim;
  if (rim) { const t = rag(path, -l[0] * sz * 0.05, -l[1] * sz * 0.05, 0.5, seed + 9); g.save(); g.beginPath(); path.forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]))); g.closePath(); const u = t.map(([x, y]) => [x + l[0] * (sz * 0.05 + 11 / D.k), y + l[1] * (sz * 0.05 + 11 / D.k)] as P).reverse(); u.forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]))); g.closePath(); g.fillStyle = rim; g.fill("evenodd"); g.restore(); }
  g.restore();
  if (o.ink !== 0) brush(g, c, o.ink ?? 6, { closed: true, seed: seed + 11, round: o.round ?? 1, heavy: o.heavy ?? 0.9, boil: 0, col: o.col, wob: 0.34, light: l });
  return path;
}
/** A loaded-brush dab: parallel bristle lines with uneven ends. Local units; ang in degrees. */
export function dab(g: G, x: number, y: number, len: number, w: number, ang: number, col: string, a = 0.85, seed = 1, bend = 0) {
  const n = Math.max(3, Math.min(26, Math.round((w * D.k) / 3.2)));
  g.save(); g.translate(x, y); g.rotate((ang * Math.PI) / 180); g.strokeStyle = rgba(col, a); g.lineCap = "round"; g.lineWidth = (w / n) * 1.55;
  g.beginPath();
  for (let i = 0; i < n; i++) {
    const v = ((i + 0.5) / n - 0.5) * w, e = 1 - Math.pow(Math.abs((i + 0.5) / n - 0.5) * 2, 3) * 0.35, h0 = hash(seed + i * 1.7), h1 = hash(seed + i * 3.1);
    const x0 = (-len / 2) * e - h0 * len * 0.05, x1 = (len / 2) * e - h1 * h1 * len * 0.34;
    g.moveTo(x0, v + bend * 0.2); g.quadraticCurveTo((x0 + x1) / 2, v - bend, x1, v + bend * 0.2);
  }
  g.stroke(); g.restore();
}
/** Tapered tube along a joint chain (limbs, straps, ropes). */
export function tube(pts: P[], w: number[], round = 1, n = 6): P[] {
  const c = curve(pts, false, round, n), N = c.length, A: P[] = [], B: P[] = [];
  let a0 = 0, a1 = 0;
  for (let i = 0; i < N; i++) {
    const a = c[Math.max(0, i - 1)], b = c[Math.min(N - 1, i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
    const nx = -(b[1] - a[1]) / l, ny = (b[0] - a[0]) / l, u = (i / (N - 1)) * (w.length - 1), j = Math.min(w.length - 2, Math.floor(u)), h = (w[j] + (w[j + 1] - w[j]) * (u - j)) / 2;
    if (!i) a0 = Math.atan2(ny, nx); if (i === N - 1) a1 = Math.atan2(ny, nx);
    A.push([c[i][0] + nx * h, c[i][1] + ny * h]); B.push([c[i][0] - nx * h, c[i][1] - ny * h]);
  }
  const cap = (q: P, ang: number, h: number): P[] => [1, 2, 3].map((i) => [q[0] + Math.cos(ang - (i / 4) * Math.PI) * h, q[1] + Math.sin(ang - (i / 4) * Math.PI) * h] as P);
  return [...A, ...cap(c[N - 1], a1, w[w.length - 1] / 2), ...B.reverse(), ...cap(c[0], a0 + Math.PI, w[0] / 2)];
}
/** Outline of a tube with its root left open, so a sleeve grows out of the shoulder instead of being pinned on. skip = share of the length left bare. */
export function openEdge(g: G, t: P[], n: number, skip: number, ink: number, seed: number) {
  const k = Math.round((n - 1) * skip), p = t.slice(k, n + 3 + n - k), st = Math.max(1, Math.floor(p.length / 26));
  brush(g, p.filter((_, i) => i % st === 0 || i === p.length - 1), ink, { seed, heavy: 0.9, boil: 0, wob: 0.34, light: lightHere(g), taper: [0.07, 0.07] });
}
/** Two-bone reach: elbow or knee position for a limb from S to T. bend picks the side. Returns the joint and the reachable end. */
export function ik(S: P, T: P, l1: number, l2: number, bend: number): { m: P; e: P } {
  const dx = T[0] - S[0], dy = T[1] - S[1], d0 = Math.hypot(dx, dy) || 1, d = clamp(d0, Math.abs(l1 - l2) + 2, l1 + l2 - 1);
  const e: P = [S[0] + (dx / d0) * d, S[1] + (dy / d0) * d], a = Math.atan2(dy, dx), c = Math.acos(clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1));
  return { m: [S[0] + Math.cos(a + c * bend) * l1, S[1] + Math.sin(a + c * bend) * l1], e };
}
/** Soft pool of colour (light on a wall, breath, glow of a tube light). */
export function pool(g: G, x: number, y: number, rx: number, ry: number, col: string, a: number, op: "screen" | "multiply" | "source-over" | "overlay" | "soft-light" = "screen") {
  g.save(); g.globalCompositeOperation = op; g.translate(x, y); g.scale(1, ry / rx);
  const r = g.createRadialGradient(0, 0, 0, 0, 0, rx); r.addColorStop(0, rgba(col, a)); r.addColorStop(0.55, rgba(col, a * 0.42)); r.addColorStop(1, rgba(col, 0));
  g.fillStyle = r; g.beginPath(); g.arc(0, 0, rx, 0, 7); g.fill(); g.restore();
}

/* ---------- actors as cut paper layers ---------- */
const POOL: Canvas[] = []; let used = 0;
export const resetLayers = () => { used = 0; };
export function scratch(w: number, h: number): Canvas {
  let c = POOL[used];
  if (!c || c.width !== w || c.height !== h) { c = createCanvas(w, h); POOL[used] = c; }
  used++;
  const g = c.getContext("2d"); g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.globalCompositeOperation = "source-over"; g.clearRect(0, 0, w, h);
  return c;
}
/** Paint fn on its own layer with the caller's transform. */
export function layerOf(g: G, fn: (q: G) => void): Canvas {
  const c = scratch(g.canvas.width, g.canvas.height), q = c.getContext("2d");
  q.setTransform(g.getTransform()); fn(q); q.setTransform(1, 0, 0, 1, 0, 0);
  return c;
}
/** The silhouette of a layer in one flat colour. */
export function tint(cv: Canvas, col: string): Canvas {
  const c = scratch(cv.width, cv.height), q = c.getContext("2d");
  q.drawImage(cv, 0, 0); q.globalCompositeOperation = "source-in"; q.fillStyle = col; q.fillRect(0, 0, cv.width, cv.height); q.globalCompositeOperation = "source-over";
  return c;
}
export function stamp(g: G, cv: Canvas, dx = 0, dy = 0, a = 1, op: GOp = "source-over") {
  g.save(); g.setTransform(1, 0, 0, 1, dx * D.scale, dy * D.scale); g.globalAlpha = a; g.globalCompositeOperation = op; g.drawImage(cv, 0, 0); g.restore();
}
export type GOp = "source-over" | "multiply" | "screen" | "lighter" | "darken" | "lighten" | "overlay" | "source-atop";
/** An actor printed over the set with an off-register shadow plate behind (screen-print drop). */
export function actor(g: G, fn: (q: G) => void, o: { drop?: P; col?: string; a?: number } = {}) {
  const mark = used, cv = layerOf(g, fn), d = o.drop ?? [16, 14];
  if (d[0] || d[1]) stamp(g, tint(cv, o.col ?? INK), d[0], d[1], o.a ?? 0.55, "multiply");
  stamp(g, cv);
  used = mark;
}
/**
 * The printing plates of a layer pulled apart: real cyan, magenta and yellow separations (each keeps one channel of the art and is
 * white elsewhere), multiplied back together. In register they rebuild the picture exactly; k is how far they have slipped, in px.
 */
export function plates(g: G, cv: Canvas, k: number, ang = 0, a = 1) {
  const mark = used, w = cv.width, h = cv.height;
  stamp(g, tint(cv, "#fff6e2"), 0, 0, a);
  ["#00ffff", "#ff00ff", "#ffff00", "#000000"].forEach((c, i) => {
    const t = scratch(w, h), q = t.getContext("2d"); q.drawImage(cv, 0, 0);
    if (i < 3) { q.globalCompositeOperation = "screen"; q.fillStyle = c; q.fillRect(0, 0, w, h); q.globalCompositeOperation = "destination-in"; q.drawImage(cv, 0, 0); q.globalCompositeOperation = "source-over"; }
    const r = ang + i * 2.1 + 0.4; stamp(g, t, Math.cos(r) * k * (i === 3 ? 0.4 : 1), Math.sin(r) * k * (i === 3 ? 0.4 : 1), i === 3 ? 0.22 * a : a, "multiply");
  });
  used = mark;
}
export const circ = (x: number, y: number, r: number, n = 14) => ellipse(x, y, r, r, n);
export { at, flat, W, H };
