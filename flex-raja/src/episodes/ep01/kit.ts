/** Small helpers shared by the shots of Episode 1. */
import { type G, type P, D, INK, PAL, LT, at, brush, circ, clamp, curve, dab, ease, ellipse, flat, hash, lerp, paint, pool, rgba, actor, burst, star, tube } from "../../core/paint";
import { type Ctx } from "../../core/stage";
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
export { VIS, D, INK, PAL, LT, circ, tube, pool, actor, clamp, ease, hash, lerp };
export type { Face, P, G, Ctx };
