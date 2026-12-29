/** Small helpers shared by the shots of Episode 1. */
import { type G, type P, D, INK, PAL, LT, at, brush, circ, clamp, curve, dab, ease, ellipse, flat, hash, lerp, paint, pool, rgba, actor, burst, star, tube } from "../../core/paint";
import { createCanvas } from "@napi-rs/canvas";
import { type Ctx, plate } from "../../core/stage";
import { ff } from "../../core/fonts";
import * as HL from "../../sets/hall";
import * as PL from "../../sets/places";
import { type Face, VIS } from "../../cast/face";
import * as H from "../../cast/heads";
import { marigold } from "../../props/flowers";
import { backView } from "../../cast/extras";
export const F1 = (a: number, b: number, t: number) => lerp(a, b, t);
/** Eyelids: closes for a beat at each frame listed. */
export const blink = (c: Ctx, ...at: number[]) => { for (const a of at) { const u = c.f - a; if (u >= 0 && u < 5) return [0.45, 0.04, 0.04, 0.4, 0.8][u]; } return 1; };
/** Raghu in the flesh: burnt half on screen left, blood at the nose, mouth from the voice track. */
export const rag = (c: Ctx, e: Face = {}): Face => ({ burnt: "L", blood: 1, ...e, m: c.say("raghu", e.m ?? VIS.X) });
export const headR = (g: G, e: Face, ink = 7) => { H.raghuBack(g, e, ink); H.raghu(g, e, { ink }); };
export const headA = (g: G, e: Face, ink = 7) => { H.aaiBack(g, e, ink); H.aai(g, e, { ink }); };
/** Flat two-colour impact frame: radial wedges behind the drawing. */
export function impact(g: G, x: number, y: number, a: string, b: string, seed = 1) { g.fillStyle = a; g.fillRect(-300, -300, 1700, 2600); burst(g, x, y, 260, 2200, 22, b, seed, 0.9, 0.4); }
export function thwack(g: G, x: number, y: number, r: number, t: number, col = "#FF9D16", seed = 1) { if (t < 0 || t >= 1) return; const k = ease.out(clamp(t * 2.2)); paint(g, star(x, y, r * 0.55 * k, r * k, 11, seed), col, { ink: 8, round: 0, seed, tex: 0.5, hc: "#fff0a0" }); paint(g, star(x, y, r * 0.3 * k, r * 0.6 * k, 9, seed + 4), "#fff6e2", { ink: 0, round: 0, seed: seed + 1 }); }
export function speedLines(g: G, x: number, y: number, n: number, col: string, seed: number, r0 = 420) { burst(g, x, y, r0, 2200, n, col, seed, 0.35, 0.5); }
/** A bouncing marigold: ballistic arcs with a squash on each floor contact. */
export function bouncer(g: G, x0: number, y0: number, vx: number, vy: number, floor: number, t: number, r: number, seed: number) {
  let y = y0, v = vy, x = x0, sq = 0; const G0 = 5.2; for (let i = 0; i < t; i++) { v += G0; y += v; x += vx; if (y > floor) { y = floor; v = -v * 0.62; vx *= 0.86; sq = 1; if (Math.abs(v) < 8) v = 0; } else sq *= 0.4; }
  g.save(); g.translate(x, y); flat(g, ellipse(6, floor - y + r * 0.8, r * 1.1, r * 0.26), rgba(INK, 0.28), 1); g.scale(1 + sq * 0.28, 1 - sq * 0.3); marigold(g, 0, 0, r, seed, 6, t * 0.22 * Math.sign(vx || 1)); g.restore();
}
/** Ring of marigolds that closes or opens over the picture: Episode 1's iris wipe. r = clear radius. */
export function iris(c: Ctx, x: number, y: number, r: number, spin = 0) {
  if (r > 1500) return;
  c.screen((g) => {
    g.fillStyle = PAL.night; g.beginPath(); g.rect(0, 0, 1080, 1920); if (r > 0) { for (let i = 0; i <= 60; i++) { const a = -(i / 60) * 6.2832; const X = x + Math.cos(a) * r, Y = y + Math.sin(a) * r; i ? g.lineTo(X, Y) : g.moveTo(X, Y); } g.closePath(); } g.fill("evenodd");
    for (let ring = 0; ring < 3; ring++) { const R = r + ring * 78 + 20, m = 46 - ring * 2, n = Math.max(5, Math.round((6.2832 * R) / (m * 1.62))); if (R > 1500) continue; for (let i = 0; i < n; i++) { const a = (i / n) * 6.2832 + spin * (ring & 1 ? -1 : 1) + ring; const X = x + Math.cos(a) * R, Y = y + Math.sin(a) * R; if (X < -60 || X > 1140 || Y < -60 || Y > 1980) continue; marigold(g, X, Y, m, i * 3 + ring * 7, 6, a); } }
  });
}
/** A flash cut printed as a torn ticket: perforated edge, slight tilt. */
export function ticket(c: Ctx, rot: number, col = PAL.paper) {
  c.screen((g) => { at(g, 540, 960, 1, rot, () => { const W = 560, H2 = 985, n = 26, p: P[] = [], r = 19; const X0 = -W + 46, X1 = W - 46, Y0 = -H2 + 60, Y1 = H2 - 60; for (let i = 0; i < 16; i++) { const x = lerp(X0, X1, i / 16); p.push([x, Y0], [x + r, Y0 + r], [x + 2 * r, Y0]); } for (let i = 0; i < n; i++) { const y = lerp(Y0, Y1, i / n); p.push([X1, y], [X1 - r, y + r], [X1, y + 2 * r]); } for (let i = 0; i < 16; i++) { const x = lerp(X1, X0, i / 16); p.push([x, Y1], [x - r, Y1 - r], [x - 2 * r, Y1]); } for (let i = 0; i < n; i++) { const y = lerp(Y1, Y0, i / n); p.push([X0, y], [X0 + r, y - r], [X0, y - 2 * r]); }
    g.fillStyle = col; g.beginPath(); g.rect(-900, -1300, 1800, 2600); const q = curve(p, true, 0.5, 3).reverse(); q.forEach((u, i) => (i ? g.lineTo(u[0], u[1]) : g.moveTo(u[0], u[1]))); g.closePath(); g.fill("evenodd"); brush(g, p, 6, { closed: true, round: 0.5, seed: 3, boil: 0 }); }); });
}
export function warmWall(g: G, a = "#5a2f7c", b = "#8d4488", seed = 1) { const l = g.createLinearGradient(0, 0, 0, 1900); l.addColorStop(0, a); l.addColorStop(1, b); g.fillStyle = l; g.fillRect(-400, -400, 1900, 2800); for (let i = 0; i < 26; i++) dab(g, -200 + 1500 * hash(seed + i), -100 + 2000 * hash(seed + i + 40), 420, 110, -24 + 20 * hash(seed + i), i % 2 ? "#ffffff" : INK, 0.05, i, 12); }
/** Shoulders in front, so nobody ends in mid-air. */
export const fore = (c: Ctx, xs: number[], y = 1760, s = 1.12) => c.layer(1.15, (g) => xs.forEach((x, i) => at(g, x, y + (i % 2) * 36 + Math.sin(c.d * 0.2 + i * 2) * 3, s, 0, () => backView(g, i * 5 + 3, 0))));
/* ---------- calm rooms: the same painted sets thrown out of focus, so the people read first ---------- */
type SetName = "hall" | "stage" | "wedding" | "press";
function softSet(g: G, set: SetName, blur: number) {
  plate(g, `soft-${set}-${blur}`, -160, -140, 1400, 2200, (q) => {
    const w = q.canvas.width, h = q.canvas.height, t = createCanvas(w, h), r = t.getContext("2d"), k = w / 1400; r.scale(k, k); r.translate(160, 140);
    if (set === "hall") { HL.hallPlate(r); HL.hallTop(r, 0); } else if (set === "stage") HL.stagePlate(r); else if (set === "wedding") PL.weddingPlate(r); else PL.pressPlate(r);
    q.save(); q.setTransform(1, 0, 0, 1, 0, 0); q.drawImage(t, 0, 0); if (blur) { q.filter = `blur(${blur * k}px)`; q.drawImage(t, 0, 0); q.filter = "none"; } q.restore();
  });
}
/** Background: z zooms the painted set about the middle, x and y slide it, dim lays the shadow colour over it. */
export function room(c: Ctx, o: { set?: SetName; z?: number; x?: number; y?: number; p?: number; blur?: number; dim?: number; col?: string } = {}) {
  const z = o.z ?? 1.5; c.layer(o.p ?? 0.4, (g) => { g.save(); g.translate(540, 960); g.scale(z, z); g.translate(-540 - (o.x ?? 0), -960 - (o.y ?? 0)); softSet(g, o.set ?? "hall", o.blur ?? 9); g.restore(); if (o.dim) { g.fillStyle = rgba(o.col ?? "#2d1746", o.dim); g.fillRect(-400, -400, 1900, 2800); } });
}
/** Warm light behind whoever is speaking. */
export const halo = (c: Ctx, x: number, y: number, r = 620, col = "#ffb45a", a = 0.42) => c.layer(0.5, (g) => pool(g, x, y, r, r * 1.1, col, a));
const wide = (g: G, s: string, z: number, f: string) => { g.font = `${z}px ${ff(f)}`; return g.measureText(s).width; };
const word = (g: G, s: string, x: number, y: number, z: number, col: string, f = "Baloo") => { g.font = `${z}px ${ff(f)}`; g.textAlign = "center"; g.textBaseline = "middle"; g.fillStyle = col; g.fillText(s, x, y); };
const drop = (f: number, a: number, b: number) => ease.back(clamp((f - a) / 9)) * (1 - ease.in(clamp((f - b + 6) / 6)));
/** A painted board let down on two strings: where and when we are. */
export function sign(c: Ctx, a: string, b = "", f0 = 3, f1 = c.n - 2) {
  const k = drop(c.f, f0, f1); if (k <= 0.01) return;
  c.screen((g) => { const w = Math.max(wide(g, a, 66, "Baloo"), b ? wide(g, b, 44, "Baloo") : 0) / 2 + 52, h = b ? 86 : 58, y = lerp(-140, b ? 322 : 296, k); D.k = c.scale; at(g, 495, y, 1, -1.1 + Math.sin(c.f * 0.13) * 0.5, () => { for (const s of [-1, 1]) brush(g, [[s * w * 0.7, -h], [s * w * 0.66, -h - 420]], 6, { col: "#e8dcc0", seed: 900 + s, taper: [0, 0], boil: 0 }); paint(g, [[-w, -h], [w, -h], [w, h], [-w, h]], "#1f2f5c", { ink: 8, seed: 902, round: 0.03, sz: 180, hc: "#3f5aa0", boil: 0 }); brush(g, [[-w + 15, -h + 15], [w - 15, -h + 15], [w - 15, h - 15], [-w + 15, h - 15]], 5, { closed: true, col: PAL.gold, seed: 903, round: 0, taper: [0, 0], boil: 0 }); word(g, a, 0, b ? -24 : 6, 66, "#FFF3DA"); if (b) word(g, b, 0, 44, 44, "#ffd36b"); }); });
}
/** Who this is, the first time we meet them: a strip of printed flex under or beside the face. */
export function tag(c: Ctx, name: string, role: string, x: number, y: number, f0: number, f1: number, rot = -3) {
  const k = drop(c.f, f0, f1); if (k <= 0.01) return;
  c.screen((g) => { const w = Math.max(wide(g, name, 70, "Baloo"), wide(g, role, 40, "Baloo")) / 2 + 40, X = clamp(x, 90 + w, 900 - w); D.k = c.scale; at(g, X, y, 1, rot, () => { g.scale(k, 0.6 + 0.4 * k); paint(g, [[-w, -66], [w, -72], [w + 6, 64], [-w - 6, 70]], PAL.rani, { ink: 8, seed: 905, round: 0.04, sz: 120, hc: "#ff9fc4", boil: 0 }); word(g, name, 0, -20, 70, "#FFF3DA"); word(g, role, 0, 38, 40, "#ffe08a"); }); });
}
export { VIS, D, INK, PAL, LT, circ, tube, pool, actor, clamp, ease, hash, lerp };
export type { Face, P, G, Ctx };
