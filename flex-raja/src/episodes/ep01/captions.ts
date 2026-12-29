/** Spoken words, one phrase at a time: cream with a dark outline, one keyword picked out. Kept inside x 90..900, y 230..1500. */
import { type Ctx } from "../../core/stage";
import { INK, PAL, at, clamp, ease } from "../../core/paint";
import { ff } from "../../core/fonts";
export type Cap = { from: number; to: number; text: string; key?: string; y?: number };
export function captions(all: Cap[]) {
  return (c: Ctx) => {
    const q = all.find((k) => c.F >= k.from && c.F < k.to); if (!q) return; const g = c.g, lines = q.text.split("\n"), L0 = lines.length > 1 ? 86 : 92; let size = L0;
    const W = (s: string, z: number) => { g.font = `${z}px ${ff("Baloo")}`; return g.measureText(s).width; }; for (const l of lines) while (W(l, size) > 770) size -= 2;
    const t = c.F - q.from, s = t < 4 ? 0.86 + 0.14 * ease.back(clamp((t + 1) / 4)) : 1, lh = size * 1.16, y0 = (q.y ?? 1410) - (lines.length > 1 ? 34 : 0) - ((lines.length - 1) * lh) / 2;
    at(g, 495, 0, 1, 0, () => { lines.forEach((l, i) => {
      g.save(); g.translate(0, y0 + i * lh); g.scale(s, s); g.font = `${size}px ${ff("Baloo")}`; g.textAlign = "left"; g.textBaseline = "middle"; g.lineJoin = "round";
      const k = q.key ? l.indexOf(q.key) : -1, parts: [string, boolean][] = k < 0 ? [[l, false]] : ([[l.slice(0, k), false], [q.key!, true], [l.slice(k + q.key!.length), false]] as [string, boolean][]).filter((p) => p[0]); let x = -g.measureText(l).width / 2;
      const X = parts.map(([p]) => { const v = x; x += g.measureText(p).width; return v; });
      g.strokeStyle = INK; g.lineWidth = size * 0.3; parts.forEach(([p], j) => { g.strokeText(p, X[j] + size * 0.04, size * 0.07); g.strokeText(p, X[j], 0); });
      parts.forEach(([p, on], j) => { g.fillStyle = on ? PAL.gold : "#FFF3DA"; g.fillText(p, X[j], 0); }); g.restore();
    }); });
  };
}
