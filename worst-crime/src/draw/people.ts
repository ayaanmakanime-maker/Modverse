/**
 * The cast, drawn as adult comic characters: planed faces, graphic shadow shapes, halftone turning edges and rim light.
 * A head is drawn in head units (0,0 between the eyes, chin at about y=114, crown at y=-134). "turn" slides the drawn
 * features between a front and a three-quarter drawing; it is 2D in-betweening of two flat designs.
 */
import { type G, type P, D, INK, at, brush, form, flat, clipTo, dots, curve, trace, mix, mul, rgba, ellipse, hatch, boil } from "./ink";
import { clamp, lerp, hash } from "../utilities/math";

/** Scene lighting: key multiplies every colour, shade is what shadows lean to, rimA/rimB are the two rim lights. */
export type Light = { key: string; shade: string; deep: number; rimA: string | null; rimB: string | null; side: 1 | -1; dot: number; hatch?: boolean };
export const NEON: Light = { key: "#ffffff", shade: "#4a1b7a", deep: 0.62, rimA: "#22e6ff", rimB: "#ff2f92", side: -1, dot: 11 };
export const PLAIN: Light = { key: "#ffffff", shade: "#8a5a4c", deep: 0.4, rimA: null, rimB: null, side: -1, dot: 0 };
export const L: { cur: Light } = { cur: NEON };
export const withLight = (l: Partial<Light>, fn: () => void) => { const o = L.cur; L.cur = { ...o, ...l }; fn(); L.cur = o; };
export const lit = (c: string) => mul(c, L.cur.key);
export const sh = (c: string, k = 1) => mix(lit(c), mul(mix(c, L.cur.shade, 0.5), L.cur.shade), clamp(L.cur.deep * k));

export type Look = {
  skin: string; hair: string; hairHi: string; lip?: string; iris: string; brow: number; lash?: boolean; jaw: number; // jaw 0 soft .. 1 square
  style: string; top: string; topIn?: string; outfit: "hoodie" | "cardigan" | "suit" | "robe" | "tank" | "tee" | "dress" | "uniform"; pants: string;
  shoulders: number; belly?: number; glasses?: string; ear?: string; stubble?: boolean; age?: number; beard?: string;
};
export type Face = {
  turn?: number; nod?: number; // -1..1 (positive turn = facing screen right)
  open?: number; look?: P; brow?: [number, number, number?]; // brow: inner up(+)/down(-), outer, lift
  mouth?: number; clench?: boolean; curve?: number; mw?: number; teeth?: boolean; tears?: number; sweat?: number; squint?: number; wet?: boolean; blush?: boolean;
};

const FR: P[] = [[-78, -52], [-83, -8], [-77, 38], [-60, 80], [-26, 113], [26, 113], [60, 80], [77, 38], [83, -8], [80, -32], [78, -54], [64, -96], [0, -132], [-64, -96]];
const TQ: P[] = [[-72, -50], [-76, 0], [-68, 42], [-46, 84], [4, 118], [38, 114], [60, 80], [64, 48], [76, 14], [66, -14], [75, -42], [66, -88], [-4, -134], [-76, -98]];

/** Head contour for a design at a given turn 0..1. */
function contour(d: Look, t: number): P[] {
  const p = FR.map((f, i) => [lerp(f[0], TQ[i][0], t), lerp(f[1], TQ[i][1], t)] as P);
  const j = d.jaw - 0.5;
  p[3] = [p[3][0] - j * 14, p[3][1] + j * 12]; p[6] = [p[6][0] + j * 12, p[6][1] + j * 12];
  p[2] = [p[2][0] - j * 6, p[2][1]]; p[7] = [p[7][0] + j * 5, p[7][1]];
  p[4] = [p[4][0] - j * 14, p[4][1] + j * 6]; p[5] = [p[5][0] + j * 12, p[5][1] + j * 6];
  return p;
}

export function eye(g: G, x: number, y: number, w: number, dir: 1 | -1, f: Face, d: Look, ink = 5) {
  const op = clamp(f.open ?? 1, 0, 1.4), h = w * 0.62 * op * (1 - 0.35 * (f.squint ?? 0));
  const inn: P = [x - w * dir, y + w * 0.12], out: P = [x + w * 1.02 * dir, y - w * 0.08];
  const lid: P[] = [inn, [x - w * 0.45 * dir, y - h * 0.78], [x + w * 0.3 * dir, y - h * 0.98], out];
  const low: P[] = [out, [x + w * 0.45 * dir, y + h * 0.62], [x - w * 0.35 * dir, y + h * 0.66 + w * 0.05], inn];
  if (op < 0.12) {
    brush(g, [inn, [x, y + w * 0.3], out], ink * 1.4, { seed: 31, taper: [0.2, 0.2] });
    if (d.lash) for (const u of [0.35, 0.7, 1]) brush(g, [[x + w * u * dir * 0.9, y + w * 0.2], [x + w * (u + 0.25) * dir, y + w * 0.5]], ink * 0.6, { seed: 33 + u });
    return;
  }
  const shape = [...curve(lid, false, 1, 5), ...curve(low, false, 1, 5)];
  flat(g, shape, mix(lit("#fff6ea"), L.cur.shade, 0.06));
  g.save();
  trace(g, shape); g.clip();
  const lk = f.look ?? [0, 0], ir = w * 0.56, ix = x + lk[0] * w * 0.5 + w * 0.04 * dir, iy = y - w * 0.05 + lk[1] * w * 0.36;
  flat(g, ellipse(ix, iy, ir, ir * 1.06), lit(d.iris), 1);
  flat(g, ellipse(ix, iy + ir * 0.42, ir * 0.7, ir * 0.42), rgba("#ffffff", 0.28), 1);
  flat(g, ellipse(ix, iy, ir * 0.52, ir * 0.55), INK, 1);
  brush(g, [...ellipse(ix, iy, ir, ir * 1.06, 12)], ink * 0.5, { closed: true, seed: 5, wob: 0.1 });
  flat(g, [[x - w * 1.2, y - h * 1.3], [x + w * 1.2, y - h * 1.3], [x + w * 1.2, y - h * 0.5], [x, y - h * 0.62], [x - w * 1.2, y - h * 0.3]], rgba("#1b0a2e", 0.32), 0);
  flat(g, ellipse(ix - ir * 0.34, iy - ir * 0.36, ir * 0.27, ir * 0.24), "#ffffff", 1);
  if (f.wet) flat(g, [[x - w, y + h * 0.3], [x, y + h * 0.42], [x + w, y + h * 0.18], [x + w, y + h], [x - w, y + h]], rgba("#bff3ff", 0.85), 0.8);
  g.restore();
  brush(g, d.lash ? [...lid, [x + w * 1.32 * dir, y - w * 0.36]] : lid, ink * (d.lash ? 2.1 : 1.7), { seed: 41, taper: [0.35, d.lash ? 0.3 : 0.12] });
  brush(g, [out, low[1], low[2]], ink * 0.7, { seed: 43, taper: [0.3, 0.7] });
  brush(g, [[x - w * 0.6 * dir, y - h * 0.95 - w * 0.2], [x + w * 0.25 * dir, y - h * 1.1 - w * 0.24], [x + w * 0.9 * dir, y - h * 0.4 - w * 0.3]], ink * 0.55, { seed: 47, taper: [0.5, 0.5] });
}
export function mouth(g: G, x: number, y: number, w: number, f: Face, d: Look, ink = 5) {
  const o = clamp(f.mouth ?? 0, 0, 1.3), c = f.curve ?? 0, up = -c * w * 0.28;
  const Lc: P = [x - w, y + up], Rc: P = [x + w, y + up];
  const lipC = d.lip ? lit(d.lip) : sh(d.skin, 0.55);
  if (o < 0.06) {
    if (d.lip) {
      flat(g, [Lc, [x - w * 0.35, y - w * 0.24], [x, y - w * 0.14], [x + w * 0.35, y - w * 0.24], Rc, [x + w * 0.4, y + w * 0.4], [x - w * 0.4, y + w * 0.4]], lipC, 0.9);
      flat(g, ellipse(x + w * 0.1, y + w * 0.24, w * 0.24, w * 0.06), rgba("#ffffff", 0.35), 1);
    } else brush(g, [[x - w * 0.4, y + w * 0.44], [x + w * 0.05, y + w * 0.52], [x + w * 0.4, y + w * 0.42]], ink * 0.8, { seed: 57 });
    brush(g, [Lc, [x - w * 0.3, y + c * w * 0.12], [x + w * 0.3, y + c * w * 0.12], Rc], ink * 1.25, { seed: 53, taper: [0.25, 0.25] });
    brush(g, [[Lc[0] - 2, Lc[1] - 4], [Lc[0] - 5, Lc[1] + 7]], ink * 0.8, { seed: 54 });
    return;
  }
  const h = w * 1.05 * o;
  const sq = f.teeth ? 0.85 : 0.35;
  const shp: P[] = [Lc, [x - w * 0.5, y - w * 0.2 - h * 0.1], [x, y - w * 0.14 - h * 0.1], [x + w * 0.5, y - w * 0.2 - h * 0.1], Rc, [x + w * (0.55 + 0.25 * sq), y + h * 0.75], [x, y + h], [x - w * (0.55 + 0.25 * sq), y + h * 0.75]];
  if (d.lip) flat(g, shp.map(([a, b]) => [x + (a - x) * 1.18, y + h * 0.35 + (b - y - h * 0.35) * 1.22] as P), lipC, 0.9);
  form(g, shp, "#3a0d2a", { ink: ink * 1.1, seed: 61, reg: 0, round: 0.85, in: (q) => {
    if (f.clench) { flat(q, [[x - w * 1.2, y - w], [x + w * 1.2, y - w], [x + w * 1.2, y + h * 1.4], [x - w * 1.2, y + h * 1.4]], lit("#fff8ee")); for (let i = -4; i <= 4; i++) brush(q, [[x + i * w * 0.24, y - w * 0.5], [x + i * w * 0.23, y + h * 1.2]], ink * 0.4, { seed: 70 + i, taper: [0, 0] }); brush(q, [[x - w, y + h * 0.36], [x, y + h * 0.44], [x + w, y + h * 0.36]], ink * 0.8, { seed: 79, taper: [0, 0] }); return; }
    flat(q, ellipse(x, y + h * 0.95, w * 0.62, h * 0.5), lit("#e0486a"), 1);
    flat(q, [[x - w * 1.1, y - w * 0.6], [x + w * 1.1, y - w * 0.6], [x + w * 0.82, y + h * 0.16], [x, y + h * 0.2], [x - w * 0.82, y + h * 0.16]], lit("#fff8ee"), 0.5);
    if (f.teeth) { flat(q, [[x - w * 0.75, y + h * 1.1], [x + w * 0.75, y + h * 1.1], [x + w * 0.68, y + h * 0.66], [x, y + h * 0.74], [x - w * 0.68, y + h * 0.66]], lit("#fff8ee"), 0.4); for (let i = -2; i <= 2; i++) brush(q, [[x + i * w * 0.32, y - w * 0.4], [x + i * w * 0.31, y + h * 0.18]], ink * 0.35, { seed: 70 + i }); }
  } });
  brush(g, [[x - w * 0.4, y + h + w * 0.26], [x, y + h + w * 0.34], [x + w * 0.4, y + h + w * 0.24]], ink * 0.7, { seed: 58 });
}

type HairFn = (g: G, d: Look, t: number, part: "back" | "front", ink: number) => void;
const hairShape = (g: G, d: Look, pts: P[], ink: number, seed: number, streaks: P[][] = [], round = 0.8) =>
  form(g, pts, lit(d.hair), { ink, seed, round, in: (q) => {
    const xs = pts.map((p) => p[0]), ys = pts.map((p) => p[1]);
    const x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
    if (L.cur.dot) dots(q, [x0, y0, x1, y1], [x1, y0], [x0 + (x1 - x0) * 0.35, y1], 0.55, -0.25, lit(d.hairHi), L.cur.dot * 0.8);
    streaks.forEach((s, i) => brush(q, s, ink * 1.6, { col: lit(d.hairHi), seed: seed + 60 + i, taper: [0.5, 0.6] }));
  } });
/** Hair designs. t = 0 front .. 1 three-quarter. */
export const HAIR: Record<string, HairFn> = {
  // Adam: faded sides, thick swept-up quiff breaking over the brow
  quiff: (g, d, t, part, ink) => {
    if (part === "back") return;
    const s = lerp(0, -8, t);
    flat(g, [[-82 + s * 0.5, -10], [-86 + s, -60], [-66 + s, -104], [-50 + s, -70], [-66, -34]], sh(d.hair, 0.7), 0.7);
    if (t < 0.7) flat(g, [[82, -14], [86, -58], [66, -104], [52, -70], [68, -36]], sh(d.hair, 0.7), 0.7);
    hairShape(g, d, [[-74 + s, -62], [-92 + s, -112], [-70 + s, -158], [-20 + s, -182], [46 + s, -186], [92, -158], [104, -120], [84, -96], [72, -64], [58, -92], [40, -74], [26, -98], [2, -80], [-18, -100], [-44, -78], [-58, -92]], ink, 91,
      [[[-60 + s, -120], [-10, -160], [60, -164]], [[-34, -108], [14, -140], [80, -136]], [[10, -100], [48, -118], [84, -112]]], 0.72);
  },
  // Eve: long dark waves, side parting
  waves: (g, d, t, part, ink) => {
    const s = lerp(0, -14, t);
    if (part === "back") {
      hairShape(g, d, [[-60 + s, -120], [-104 + s, -60], [-108 + s, 10], [-126 + s, 80], [-112 + s, 150], [-134 + s, 220], [-88 + s, 262], [-40, 236], [30, 240], [80, 258], [118 - t * 26, 206], [104 - t * 26, 140], [116 - t * 30, 70], [100 - t * 22, 0], [98 - t * 18, -60], [60, -122]], ink, 93,
        [[[-100 + s, -10], [-112 + s, 90], [-104 + s, 200]], [[-80 + s, 40], [-88 + s, 130], [-76 + s, 230]], [[96 - t * 26, 20], [100 - t * 26, 110], [86 - t * 26, 210]]], 1);
    } else {
      hairShape(g, d, [[-86 + s, 40], [-100 + s, -40], [-84 + s, -112], [-30, -158], [36, -156], [86, -112], [98 - t * 14, -44], [90 - t * 12, 34], [80 - t * 8, -8], [66, -58], [34, -92], [4 + t * 8, -112], [-16, -78], [-52, -44], [-72 + s * 0.6, -2]], ink, 95,
        [[[-10, -140], [-60, -92], [-84 + s, -20]], [[20, -142], [70, -98], [88 - t * 12, -30]]], 0.95);
    }
  },
  bob: (g, d, t, part, ink) => {
    if (part === "back") hairShape(g, d, [[-60, -122], [-108, -60], [-114, 30], [-104, 100], [-50, 108], [50, 108], [100, 98], [110 - t * 20, 26], [102 - t * 16, -60], [60, -122]], ink, 97, [], 0.8);
    else hairShape(g, d, [[-88, 74], [-106, 0], [-96, -80], [-54, -142], [6, -156], [66, -140], [98, -78], [104 - t * 18, 0], [88 - t * 12, 72], [80, 0], [74, -46], [30, -58], [-20, -54], [-70, -50], [-78, 10]], ink, 98, [[[-60, -120], [0, -138], [62, -120]]], 0.7);
  },
  bun: (g, d, t, part, ink) => {
    if (part === "back") hairShape(g, d, [[-40, -150], [-62, -190], [-30, -226], [26, -228], [58, -194], [36, -150]], ink, 99, [[[-36, -196], [0, -214], [36, -200]]], 1);
    else hairShape(g, d, [[-84, 0], [-96, -56], [-74, -118], [-8, -152], [66, -122], [92 - t * 10, -58], [82 - t * 8, -4], [72, -52], [40, -88], [0, -98], [-44, -84], [-72, -46]], ink, 100, [[[-60, -100], [-10, -130], [52, -108]]], 0.9);
  },
  afro: (g, d, t, part, ink) => {
    if (part === "back") { const p: P[] = []; for (let i = 0; i < 22; i++) { const a = (i / 22) * 6.283; p.push([Math.cos(a) * 150 * (0.95 + 0.1 * hash(i * 3)) - t * 10, -62 + Math.sin(a) * 138 * (0.95 + 0.1 * hash(i * 5))]); } hairShape(g, d, p, ink, 101, [], 1); }
    else hairShape(g, d, [[-88, -8], [-106, -70], [-70, -130], [0, -150], [70, -130], [102, -70], [86 - t * 8, -10], [70, -60], [30, -84], [-10, -88], [-50, -76], [-74, -50]], ink, 102, [], 1);
  },
  crop: (g, d, t, part, ink) => { if (part === "front") hairShape(g, d, [[-84, -8], [-94, -70], [-64, -130], [0, -150], [62, -132], [90, -74], [82 - t * 6, -14], [74, -62], [44, -88], [6, -78], [-36, -92], [-70, -58]], ink, 103, [[[-50, -112], [0, -128], [48, -112]]], 0.75); },
  pony: (g, d, t, part, ink) => {
    if (part === "back") hairShape(g, d, [[-40, -140], [-110, -150], [-170, -90], [-180, 10], [-150, 110], [-170, 170], [-118, 130], [-108, 40], [-100, -40], [-60, -90]], ink, 104, [[[-120, -120], [-152, -40], [-146, 90]]], 1);
    else HAIR.bun(g, d, t, "front", ink);
  },
  long: (g, d, t, part, ink) => {
    if (part === "back") hairShape(g, d, [[-60, -124], [-108, -50], [-112, 60], [-118, 230], [-50, 250], [50, 250], [112 - t * 20, 226], [108 - t * 22, 60], [102 - t * 16, -50], [60, -124]], ink, 105, [[[-98, 20], [-100, 200]], [[92 - t * 20, 20], [94 - t * 20, 200]]], 0.7);
    else HAIR.bun(g, d, t, "front", ink);
  },
  wig: (g, d, t, part, ink) => {
    const roll = (q: G, x: number, y: number, s: number) => { form(q, ellipse(x, y, 30, 17), lit(d.hair), { ink: ink * 0.8, seed: s }); brush(q, [[x - 14, y], [x, y - 6], [x + 13, y + 1]], ink * 0.5, { seed: s + 1 }); };
    if (part === "back") for (let i = 0; i < 6; i++) { roll(g, -98 - i * 3, -40 + i * 34, 110 + i); roll(g, 98 - t * 16 + i * 3, -40 + i * 34, 120 + i); }
    else { hairShape(g, d, [[-90, -6], [-106, -70], [-70, -138], [0, -164], [70, -138], [104, -70], [90 - t * 10, -8], [76, -54], [40, -88], [0, -72], [-40, -88], [-74, -52]], ink, 130, [], 0.9); for (let i = -2; i <= 2; i++) brush(g, [[i * 30, -152 + Math.abs(i) * 10], [i * 26, -112]], ink * 0.6, { seed: 140 + i }); }
  },
  bald: () => {},
  cap: (g, d, t, part, ink) => { if (part === "front") { form(g, [[-88, -40], [-92, -96], [-56, -146], [10, -156], [70, -138], [92, -92], [88, -44]], lit(d.hairHi), { ink, seed: 150, round: 0.9, in: (q) => { if (L.cur.dot) dots(q, [-95, -160, 95, -30], [80, -130], [-80, -40], 0, 0.6, sh(d.hairHi), L.cur.dot); } }); form(g, [[-92, -40], [-30, -58], [60, -58], [112 + t * 40, -34], [70, -24], [-20, -30]], lit(d.hair), { ink, seed: 151, round: 0.8 }); } },
};

/** Head at the current origin. */
export function head(g: G, d: Look, f: Face, ink = 6, back = true) {
  const flip = (f.turn ?? 0) < 0, t = Math.min(1, Math.abs(f.turn ?? 0));
  g.save();
  if (flip) g.scale(-1, 1);
  const side = (L.cur.side * (flip ? -1 : 1)) as 1 | -1; // which side of the drawing is in shadow
  const lk: P = [(f.look?.[0] ?? 0) * (flip ? -1 : 1), f.look?.[1] ?? 0];
  const ff = { ...f, look: lk };
  const ny = (f.nod ?? 0) * 9;
  if (back) HAIR[d.style]?.(g, d, t, "back", ink);
  const C = contour(d, t), hw = 84;
  // ears
  const ear = (x: number, dir: number) => { form(g, [[x, -22], [x + 15 * dir, -30], [x + 23 * dir, -10], [x + 15 * dir, 20], [x + 2 * dir, 26]], sh(d.skin, 0.35), { ink: ink * 0.85, seed: 7 }); brush(g, [[x + 13 * dir, -18], [x + 15 * dir, -2], [x + 8 * dir, 10]], ink * 0.5, { seed: 8 }); if (d.ear) flat(g, ellipse(x + 13 * dir, 30, 6, 6), lit(d.ear), 1); };
  ear(lerp(-82, -74, t), -1);
  if (t < 0.6) ear(82, 1);
  form(g, C, lit(d.skin), { ink, seed: 9, round: 0.72, in: (q) => {
    const S = sh(d.skin), s = side;
    // shadow plane down the side of the face with a broken, planed edge
    const e = s < 0 ? lerp(-44, -40, t) : lerp(46, 58, t);
    const edge: P[] = [[e + 12 * s, -140], [e + 4 * s, -60], [e + 18 * s, -26], [e - 8 * s, 12], [e + 8 * s, 40], [e - 14 * s, 74], [e - 30 * s, 126]];
    flat(q, [...edge, [s * 130, 130], [s * 130, -140]], S, 0.35);
    if (L.cur.dot) {
      const p = edge.map(([a, b]) => [a - s * 26, b] as P);
      clipTo(q, [...p, ...edge.slice().reverse()], 0.35, () => dots(q, [-90, -140, 90, 130], [e + 4 * s, 0], [e - 28 * s, 0], 0.75, 0.12, S, L.cur.dot));
    }
    if (d.stubble) dots(q, [-80, 44, 80, 124], [0, 40], [0, 110], 0, 0.3, sh(d.hair, 0.4), Math.max(7, L.cur.dot * 0.7), 40);
    if (f.blush) for (const x of [lerp(-46, -36, t), lerp(46, 52, t)]) hatch(q, x, 34, 20, -62, 4, 8, ink * 0.55, sh("#ff5b6e", 0.4), 12);
    for (const [x, w, k] of [[lerp(-37, -18, t), 1, -1], [lerp(37, 45, t), lerp(1, 0.76, t), 1]]) // eye sockets
      flat(q, [[x - 31 * w, -22 + ny], [x, -34 + ny], [x + 31 * w, -24 + ny], [x + 25 * w, 2 + ny], [x + k * -14 * w, 12 + ny], [x - 25 * w, 0 + ny]], rgba(S, 0.42), 1);
  } });
  const ex = [lerp(-37, -18, t), lerp(37, 45, t)], ew = [lerp(23, 23, t), lerp(23, 17, t)], ey = -8 + ny;
  // nose
  const nx = lerp(0, 30, t), nt: P = [lerp(3, 50, t), 32 + ny];
  flat(g, [[lerp(-3, 24, t), -16 + ny], nt, [nx + lerp(8, 8, t), 42 + ny], [nx - lerp(16, 12, t), 40 + ny], [nx - lerp(8, 6, t), 20 + ny]], rgba(sh(d.skin), 0.75), 0.45);
  brush(g, [[lerp(8, 30, t), -18 + ny], [lerp(9, 38, t), 8 + ny], nt, [lerp(-1, 36, t), 42 + ny]], ink * 0.95, { seed: 21, taper: [0.75, 0.25], round: 0.6 });
  brush(g, [[nx - lerp(17, 15, t), 33 + ny], [nx - lerp(13, 9, t), 42 + ny], [nx - 3, 40 + ny]], ink * 0.7, { seed: 22 });
  eye(g, ex[0], ey, ew[0], -1, ff, d, ink * 0.8);
  eye(g, ex[1], ey, ew[1], 1, ff, d, ink * 0.8);
  // brows: tapered slabs
  const [bi, bo, bl = 0] = f.brow ?? [0, 0, 0];
  for (const [i, dir] of [[0, -1], [1, 1]] as [number, 1 | -1][]) {
    const w = ew[i], x = ex[i], y = ey - w * 1.32 - bl * 9 - d.brow * 2, th = 5.5 + d.brow * 7;
    flat(g, boil([[x - w * 1.0 * dir, y - bi * 11 + th * 0.5], [x - w * 0.95 * dir, y - bi * 11 - th * 0.55], [x + w * 0.35 * dir, y - w * 0.24 - bo * 5 - th * 0.55], [x + w * 1.35 * dir, y - bo * 10 + w * 0.12], [x + w * 0.35 * dir, y - w * 0.2 - bo * 5 + th * 0.4]], 0.7, 25 + i), lit(d.hair === "#f4ead8" ? "#5c4a58" : mix(d.hair, INK, 0.45)), 0.5);
  }
  if (d.glasses) {
    for (const i of [0, 1]) { const x = ex[i], w = ew[i]; form(g, [[x - w * 1.35, ey - w * 0.95], [x + w * 1.35, ey - w * 0.95], [x + w * 1.2, ey + w * 1.05], [x - w * 1.2, ey + w * 1.05]], null, { ink: ink * 1.1, seed: 26 + i, col: d.glasses, round: 0.5, heavy: 0 }); }
    brush(g, [[ex[0] + ew[0] * 1.3, ey - 6], [ex[1] - ew[1] * 1.3, ey - 6]], ink, { col: d.glasses, seed: 28 });
  }
  mouth(g, lerp(0, 27, t), 68 + ny, (f.mw ?? 1) * lerp(24, 21, t), ff, d, ink * 0.85);
  if (d.beard) flat(g, [[-60, 40], [-52, 78], [-24, 108], [24, 108], [54, 78], [62, 40], [40, 62], [0, 52], [-38, 62]], d.beard, 0.8);
  // light under a cheekbone, graphic accents
  if (!d.lash || d.age) brush(g, [[lerp(-60, -48, t), 26], [lerp(-50, -34, t), 46], [lerp(-46, -32, t), 58]], ink * 0.55, { seed: 23 });
  if ((d.age ?? 0) > 0) { brush(g, [[lerp(-28, -8, t), 46], [lerp(-36, -14, t), 62], [lerp(-34, -12, t), 78]], ink * 0.6, { seed: 24 }); brush(g, [[lerp(28, 52, t), 46], [lerp(36, 56, t), 62], [lerp(34, 52, t), 78]], ink * 0.6, { seed: 29 }); }
  const tr = f.tears ?? 0;
  if (tr > 0) for (const i of [0, 1]) {
    const x = ex[i] + (i ? 5 : -7), y0 = ey + ew[i] * 0.5, l = 96 * tr, b = (i ? 1 : -1) * 7;
    brush(g, [[x, y0], [x + b * 0.5, y0 + l * 0.35], [x + b * 1.1, y0 + l * 0.7], [x + b * 0.9, y0 + l]], ink * 1.25, { col: "#c9f6ff", seed: 80 + i, taper: [0.1, 0.05], wob: 0.5 });
    const q = Math.min(8, 3 + l * 0.08);
    flat(g, [[x + b * 0.9, y0 + l - q * 1.7], [x + b * 0.9 + q, y0 + l + q * 0.3], [x + b * 0.9, y0 + l + q * 1.2], [x + b * 0.9 - q, y0 + l + q * 0.3]], "#c9f6ff", 1);
    brush(g, [[x + b * 0.9 + q, y0 + l], [x + b * 0.9 + q * 0.3, y0 + l + q * 1.3], [x + b * 0.9 - q, y0 + l + q * 0.5]], ink * 0.45, { seed: 82 + i });
  }
  if (f.sweat) for (let i = 0; i < 3; i++) flat(g, [[-70 + i * 60, -96 + i * 9], [-64 + i * 60, -78 + i * 9], [-70 + i * 60, -70 + i * 9], [-77 + i * 60, -78 + i * 9]], "#aef0ff", 0.9);
  // rim lights ride the contour
  g.save();
  trace(g, curve(C, true, 0.72)); g.clip();
  if (L.cur.rimA) brush(g, (side < 0 ? [C[0], C[1], C[2], C[3], C[4]] : [C[8], C[7], C[6], C[5]]).map(([a, b]) => [a - side * -4, b - 2] as P), ink * 2.3, { col: L.cur.rimA, seed: 27, taper: [0.2, 0.5], round: 0.72 });
  if (L.cur.rimB) brush(g, (side < 0 ? [C[8], C[7], C[6]] : [C[1], C[2], C[3]]).map(([a, b]) => [a - side * 3, b] as P), ink * 1.7, { col: L.cur.rimB, seed: 28, taper: [0.4, 0.6], round: 0.72 });
  g.restore();
  HAIR[d.style]?.(g, d, t, "front", ink);
  g.restore();
  void hw;
}

export type BodyPose = { face: Face; tilt?: number; hx?: number; hy?: number; lean?: number; breath?: number; arms?: (g: G) => void; ink?: number; hood?: boolean };
/** Neck, shoulders and chest down to y = 620 (bust framing). Origin = head origin at rest. */
export function bust(g: G, d: Look, p: BodyPose) {
  const ink = p.ink ?? 7, w = d.shoulders, br = p.breath ?? 0, t = clamp(Math.abs(p.face.turn ?? 0)) * Math.sign(p.face.turn ?? 1);
  const sd = L.cur.side, hx = p.hx ?? 0, hy = p.hy ?? 0;
  const S = (c: string, k = 1) => sh(c, k);
  const nw = lerp(40, 54, d.jaw), sy = 176 - br;
  const drawHead = () => at(g, hx, hy, 1, p.tilt ?? 0, () => head(g, d, p.face, ink * 0.9, false));
  at(g, hx, hy, 1, p.tilt ?? 0, () => { g.save(); if (t < 0) g.scale(-1, 1); HAIR[d.style](g, d, Math.abs(t), "back", ink * 0.9); g.restore(); });
  // neck
  if (d.outfit === "hoodie") form(g, [[-nw - 30, sy - 50], [-w * 0.62, sy - 6], [-w * 0.5, sy + 60], [0, sy + 70], [w * 0.5, sy + 60], [w * 0.62, sy - 6], [nw + 30, sy - 50]], S(d.top, 1.2), { ink, seed: 164, round: 0.9 });
  form(g, [[-nw + hx * 0.6 - 4, 70 + hy], [nw + hx * 0.6, 70 + hy], [nw + 6, 160], [nw + 34, sy + 12], [nw, sy + 64], [-nw, sy + 64], [-nw - 34, sy + 12], [-nw - 6, 160]], lit(d.skin), { ink, seed: 160, round: 0.5, in: (q) => {
    flat(q, [[-90, 40], [90, 40], [70, 112 + hy], [20 + t * 20, 158 + hy], [-60, 140 + hy]], S(d.skin, 1.15), 0.6);
    if (L.cur.dot) dots(q, [-90, 60, 90, 230], [0, 130 + hy], [20, 200], 0.7, 0, S(d.skin, 1.15), L.cur.dot);
  } });
  const torso: P[] = [[-nw - 22, sy - 22], [-w * 0.72, sy + 12], [-w, sy + 62], [-w - 18, sy + 200], [-w * 0.95, 780], [w * 0.95, 780], [w + 18, sy + 200], [w, sy + 62], [w * 0.72, sy + 12], [nw + 22, sy - 22], [0, sy + 40]];
  const cloth = (c: string, extra?: (q: G) => void) => form(g, torso, lit(c), { ink: ink * 1.1, seed: 161, round: 0.55, in: (q) => {
    const x = sd * w * 0.42;
    flat(q, [[x, sy - 40], [x + sd * 20, sy + 120], [x - sd * 24, sy + 260], [x + sd * 10, 800], [sd * w * 1.4, 800], [sd * w * 1.4, sy - 40]], S(c), 0.5);
    if (L.cur.dot) clipTo(q, [[x, sy - 40], [x + sd * 20, sy + 120], [x - sd * 24, sy + 260], [x + sd * 10, 800], [x - sd * 70, 800], [x - sd * 96, sy + 260], [x - sd * 50, sy + 120], [x - sd * 70, sy - 40]], 0.5, () => dots(q, [-w * 1.2, sy - 40, w * 1.2, 800], [x, 0], [x - sd * 84, 0], 0.72, 0.05, S(c), L.cur.dot));
    extra?.(q);
    if (L.cur.rimA) brush(q, (sd < 0 ? torso.slice(1, 5) : torso.slice(5, 9)).map(([a, b]) => [a - sd * 7, b + 4] as P), ink * 2.6, { col: L.cur.rimA, seed: 162, round: 0.55, taper: [0.2, 0.5] });
    if (L.cur.rimB) brush(q, (sd < 0 ? torso.slice(6, 9) : torso.slice(2, 5)).map(([a, b]) => [a + sd * 7, b + 4] as P), ink * 2, { col: L.cur.rimB, seed: 163, round: 0.55, taper: [0.4, 0.5] });
  } });
  const fold = (pts: P[], k = 0.7, s = 170) => brush(g, pts, ink * k, { seed: s });
  if (d.outfit === "hoodie" || d.outfit === "cardigan") {
    cloth(d.top, (q) => {
      // open front showing the shirt
      form(q, [[-nw - 10, sy - 30], [nw + 10, sy - 30], [w * 0.3, sy + 180], [w * 0.36, 800], [-w * 0.36, 800], [-w * 0.3, sy + 180]], lit(d.topIn ?? "#f7efe2"), { ink: ink * 0.9, seed: 165, round: 0.4, in: (z) => { flat(z, [[-nw, sy - 40], [nw, sy - 40], [nw * 0.6, sy + 40], [0, sy + 66], [-nw * 0.8, sy + 36]], S(d.skin, 0.5), 0.8); const bl = d.belly ?? 0; if (L.cur.dot) dots(z, [-w, sy, w, 800], [0, 380 - bl * 40], [sd * w * 0.4, 560], 0, 0.55, S(d.topIn ?? "#f7efe2"), L.cur.dot); } });
    });
    if (d.belly) { // the shirt rounds out and pushes the cardigan aside
      const b = d.belly, tc = d.topIn ?? "#f7efe2", R: P[] = [[w * 0.33, sy + 150], [w * 0.42, 380], [w * (0.42 + 0.17 * b), 450], [w * (0.5 + 0.26 * b), 540], [w * (0.54 + 0.28 * b), 640], [w * (0.52 + 0.26 * b), 740], [w * 0.7, 830]], Lf = R.map(([a, v]) => [-a, v] as P);
      clipTo(g, [...R, ...[...Lf].reverse()], 0.8, () => { flat(g, [[-w * 1.2, sy + 100], [w * 1.2, sy + 100], [w * 1.2, 900], [-w * 1.2, 900]], lit(tc)); flat(g, [[sd * w * 0.22, 420], [sd * w * 0.44, 520], [sd * w * 0.46, 620], [sd * w * 0.3, 800], [sd * w * 1.2, 800], [sd * w * 1.2, 300], [sd * w * 0.3, 330]], S(tc), 0.9); if (L.cur.dot) dots(g, [-w, 260, w, 840], [sd * w * 0.8, 700], [sd * w * -0.25, 400], 0.85, 0, S(tc), L.cur.dot); });
      for (const e of [Lf, R]) brush(g, e, ink * 1.15, { seed: 166, taper: [0.1, 0] }); brush(g, [[-w * 0.36, 424], [-w * 0.12, 396], [w * 0.14, 398]], ink * 0.6, { seed: 175 }); brush(g, [[sd * -w * 0.5, 540], [sd * -w * 0.54, 600], [sd * -w * 0.48, 660]], ink * 0.6, { seed: 176 });
    }
    if (d.outfit === "hoodie") { brush(g, [[-nw + 4, sy + 26], [-nw - 2, sy + 110], [-nw + 8, sy + 168]], ink * 0.9, { col: lit("#fff"), seed: 167, taper: [0, 0.1] }); brush(g, [[nw - 4, sy + 26], [nw + 8, sy + 100], [nw - 2, sy + 150]], ink * 0.9, { col: lit("#fff"), seed: 168, taper: [0, 0.1] }); }
    fold([[-w * 0.92, sy + 150], [-w * 0.7, sy + 170], [-w * 0.52, sy + 230]]); fold([[w * 0.92, sy + 150], [w * 0.72, sy + 176], [w * 0.6, sy + 220]], 0.7, 171);
  } else if (d.outfit === "suit") {
    cloth(d.top, (q) => {
      flat(q, [[-nw - 6, sy - 30], [nw + 6, sy - 30], [w * 0.22, sy + 90], [0, sy + 250], [-w * 0.22, sy + 90]], lit(d.topIn ?? "#ffffff"), 0);
      flat(q, [[-9, sy + 20], [9, sy + 20], [16, sy + 160], [0, sy + 240], [-16, sy + 160]], lit(d.ear ?? "#d8213b"), 0);
    });
    for (const s of [-1, 1]) form(g, [[s * (nw + 14), sy - 26], [s * w * 0.4, sy + 30], [s * w * 0.42, sy + 96], [s * 4, sy + 262], [s * w * 0.2, sy + 84]], S(d.top, 0.35), { ink: ink * 0.8, seed: 172 + s, round: 0 });
  } else if (d.outfit === "robe") {
    cloth(d.top);
    for (const s of [-1, 1]) { fold([[s * w * 0.3, sy + 60], [s * w * 0.36, sy + 220], [s * w * 0.3, 640]], 0.9, 174 + s); fold([[s * w * 0.62, sy + 50], [s * w * 0.7, sy + 220], [s * w * 0.66, 640]], 0.8, 177 + s); }
    form(g, [[-nw - 14, sy - 34], [-w * 0.42, sy + 16], [-w * 0.2, sy + 50], [0, sy + 30], [w * 0.2, sy + 50], [w * 0.42, sy + 16], [nw + 14, sy - 34], [0, sy + 8]], lit(d.topIn ?? "#d01f3c"), { ink, seed: 179, round: 0.6 });
    for (const s of [-1, 1]) form(g, [[0, sy + 12], [s * 34, sy + 24], [s * 44, sy + 150], [s * 6, sy + 150]], lit("#fffaf0"), { ink: ink * 0.7, seed: 180 + s, round: 0 });
  } else if (d.outfit === "tank") {
    cloth(d.skin, (q) => {
      form(q, [[-w * 0.52, sy - 10], [-w * 0.34, sy - 10], [-w * 0.2, sy + 96], [w * 0.2, sy + 96], [w * 0.34, sy - 10], [w * 0.52, sy - 10], [w * 0.62, sy + 190], [w * 0.8, 660], [-w * 0.8, 660], [-w * 0.62, sy + 190]], lit(d.top), { ink: ink * 0.9, seed: 182, round: 0.5, in: (z) => { flat(z, [[sd * w * 0.3, sy], [sd * w * 0.24, 400], [sd * w * 0.34, 660], [sd * w, 660], [sd * w, sy]], S(d.top), 0.4); } });
    });
    fold([[-30, sy + 40], [0, sy + 48], [30, sy + 40]], 0.6, 183);
  } else if (d.outfit === "uniform") {
    cloth(d.top, (q) => { flat(q, [[-9, sy], [9, sy], [14, 660], [-14, 660]], S(d.top, 0.8), 0); });
    for (const s of [-1, 1]) form(g, [[s * 6, sy + 30], [s * (nw + 20), sy - 30], [s * w * 0.42, sy + 30], [s * 40, sy + 86]], lit(d.top), { ink: ink * 0.8, seed: 184 + s, round: 0 });
    form(g, [[w * 0.42, sy + 110], [w * 0.62, sy + 120], [w * 0.6, sy + 160], [w * 0.51, sy + 184], [w * 0.42, sy + 156]], lit("#ffd23a"), { ink: ink * 0.7, seed: 187, round: 0.2 });
  } else {
    cloth(d.top, (q) => { form(q, d.outfit === "dress" ? [[-w * 0.4, sy - 30], [w * 0.4, sy - 30], [0, sy + 110]] : ellipse(0, sy - 22, nw + 26, 62), lit(d.skin), { ink: ink * 0.9, seed: 188, reg: 0, round: d.outfit === "dress" ? 0.4 : 1 }); });
    fold([[-w * 0.9, sy + 150], [-w * 0.68, sy + 172], [-w * 0.5, sy + 230]]);
  }
  p.arms?.(g);
  drawHead();
}
