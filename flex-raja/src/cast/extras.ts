/** The crowd: mourners from the front (simplified versions of the same face kit) and from behind with phones up. */
import { type G, type P, INK, PAL, at, brush, circ, ellipse, flat, hash, mix, paint, rgba, shadeOf, tube, clipTo } from "../core/paint";
import { type Face, VIS, view, sides, mirror, eye, brow, mouth, curls } from "./face";
import { hand, HP } from "./hands";
import { phone } from "../props/things";
const SK = ["#c07a45", "#a3623a", "#d49255", "#8d5232", "#b86f42"], HR = ["#241536", "#33203f", "#8d7f96", "#1b1028"];
export function extra(g: G, seed: number, e: Face, o: { cloth?: string; ink?: number; shades?: boolean; kind?: number; bust?: boolean; long?: boolean; sit?: boolean } = {}) {
  const ink = o.ink ?? 6, S = SK[Math.floor(hash(seed) * 5)], hc = HR[Math.floor(hash(seed + 2) * 4)], K = o.kind ?? Math.floor(hash(seed + 5) * 5), wd = 0.86 + 0.32 * hash(seed + 7), v = view(e), lg = o.long ? 460 : 0, m = e.m ?? VIS.X, d = 32 * m.o, cl = o.cloth ?? ["#f6efdf", "#e9e2f2", "#fff8e6", "#dfe9ec"][Math.floor(hash(seed + 9) * 4)];
  if (o.bust !== false) { paint(g, [[-40, 96], [-150 * wd, 146], [-186 * wd, 230], [-200 * wd, 460 + lg], [200 * wd, 460 + lg], [186 * wd, 230], [150 * wd, 146], [40, 96]], cl, { ink, seed: 940 + seed, sz: 220, round: 0.6, ...(o.cloth ? {} : { sc: "#a99ccf", hc: "#ffffff" }) }); paint(g, tube([[0, 160], [0, 80]], [70, 66], 0), S, { ink, seed: 941 + seed, shade: 1.6 }); if (K === 1) { paint(g, [[-150, 190], [-60, 100], [0, 210], [60, 104], [150, 190], [80, 470], [-80, 470]], cl, { ink, seed: 942, sc: "#a99ccf", sz: 140 }); } else brush(g, [[-44, 108], [0, 170], [44, 108]], ink * 0.8, { seed: 943 }); }
  if (o.sit) { // cross-legged on the floor: far shin, near shin over it, feet tucked under the knees, hands resting on them
    const cw = { ink, sc: "#a99ccf", hc: "#ffffff", round: 0.5, sz: 130 };
    for (const s of [-1, 1]) { paint(g, tube([[s * 60, 440], [s * 210, 452], [s * 292, 500]], [150, 140, 104], 0.8), cl, { ...cw, seed: 960 + s }); }
    for (const s of [1, -1]) { const F: P = [s * -150, 566]; paint(g, [[F[0] - 52, F[1] - 22], [F[0] + 40, F[1] - 26], [F[0] + 62, F[1] + 4], [F[0] + 44, F[1] + 26], [F[0] - 56, F[1] + 24]], S, { ink, seed: 963 + s, sz: 60, round: 0.7 }); paint(g, tube([[s * 292, 506], [s * 120, 548], [s * -96, 556]], [104, 100, 70], 0.8), cl, { ...cw, seed: 966 + s, ang: s * -10 }); }
    for (const s of [-1, 1]) { paint(g, tube([[s * 208, 462], [s * 246, 486]], [44, 58], 0.9), S, { ink, seed: 970 + s, sz: 50 }); for (let i = 0; i < 3; i++) brush(g, [[s * 240 + (i - 1) * 13, 486], [s * 250 + (i - 1) * 15, 512]], ink * 0.6, { seed: 972 + i }); paint(g, tube([[s * 150 * wd, 200], [s * 236, 330], [s * 206, 462]], [92, 84, 62], 0.8), cl, { ...cw, seed: 976 + s }); }
  }
  mirror(g, v.f, () => {
    const z = sides(e, v.f), q = v.q, t = v.t;
    if (K === 1) paint(g, [[0, -170], [-90, -146], [-136, -40], [-140, 90], [-90, 150], [90, 150], [136, 90], [132, -40], [90, -146]], cl, { ink, seed: 944, sz: 180, sc: "#a99ccf" });
    if (K === 2) curls(g, [[-90, -70, 34], [-62, -120, 38], [0, -140, 42], [60, -122, 38], [92, -70, 32]], hc, ink, 95 + seed);
    const F: P[] = [[-88, -74], [-94, -12], [-92, 44], [-72, 98], [-34, 136], [0, 142], [34, 136], [72, 98], [92, 44], [94, -12], [88, -74], [50, -122], [0, -132], [-50, -122]];
    const out = F.map(([x, y]) => [x * wd * (1 - 0.06 * t) + t * (y > 40 ? 22 : 6), y + (y > 40 ? d : 0)] as P);
    if (K !== 1) paint(g, [[-92 * wd + t * 26, -26], [-114 * wd + t * 26, -26], [-112 * wd + t * 26, 22], [-90 * wd + t * 26, 28]], S, { ink, seed: 945 });
    paint(g, out, S, { ink, seed: 946, sz: 170, heavy: 0.5, in: (g) => { for (const s of [-1, 1]) { const p = q(s * 42, -10, 14); flat(g, ellipse(p[0], p[1], 32, 23), rgba("#5c2440", 0.35), 1); } } });
    const mp = q(0, 82, 34); mouth(g, mp[0], mp[1], m, { lip: shadeOf("#c0566a", 0.2), skin: S, ink: ink * 0.9, size: 0.82, sx: v.c });
    for (const s of [-1, 1]) { const p = q(s * 42, -12, 14), l = s < 0 ? z.n : z.r; g.save(); g.translate(p[0], p[1]); g.scale(s > 0 ? v.c : 1, 1); eye(g, 0, 0, s as 1, l.l, z.ix, e.iy ?? 0, e.ir ?? 1, { lid: S, ink: ink * 0.9, w: 23, h: 16 }); g.restore(); const b = q(s * 44, -48, 20); brow(g, b[0], b[1], s as 1, l.b[0], l.b[1], 30, 11, hc, 950); if (o.shades) { paint(g, [[p[0] - 40, p[1] - 24], [p[0] + 40, p[1] - 24], [p[0] + 36, p[1] + 22], [p[0] - 30, p[1] + 26]], "#130a1d", { ink, seed: 951, round: 0.6, hc: "#4b3a78" }); brush(g, [[p[0] - 24, p[1] - 12], [p[0] - 6, p[1] + 10]], ink * 0.9, { col: "#b9aee0", seed: 952 }); } }
    if (o.shades) { const a = q(0, -24, 24); brush(g, [[a[0] - 14, a[1]], [a[0], a[1] - 5], [a[0] + 14, a[1]]], ink * 1.4, { seed: 953, taper: [0, 0] }); }
    const T = q(0, 38, 60); brush(g, [q(8, -20, 24), [T[0] + 12, T[1] - 14], [T[0] + 13, T[1] + 5], [T[0] - 6, T[1] + 12]], ink * 0.85, { seed: 954, taper: [0.4, 0.2] });
    if (K === 0) { paint(g, [[-96 * wd, -40], [-104 * wd, -84], [-60, -140], [10, -150], [76, -132], [102 * wd, -80], [94 * wd, -40], [80, -76], [20, -92], [-50, -84]], hc, { ink, seed: 955, hc: "#8a6aa0" }); }
    if (K === 3) { paint(g, [[-104 * wd, -72], [-92 * wd, -98], [-60, -150], [40, -158], [98 * wd, -104], [104 * wd, -72], [0, -92]], "#fff8e6", { ink, seed: 956, sc: "#a99ccf", round: 0.4 }); }
    if (K === 4) { paint(g, [[-104 * wd, 30], [-116 * wd, -60], [-70, -146], [0, -156], [70, -146], [116 * wd, -60], [104 * wd, 30], [88 * wd, -50], [40, -96], [0, -104], [-40, -96], [-88 * wd, -50]], hc, { ink, seed: 957, hc: "#8a6aa0" }); flat(g, circ(q(0, -56, 28)[0], q(0, -56, 28)[1], 9), "#e3201f", 1); }
    if (K === 0 || K === 3) { const mh = q(0, 62, 40); for (const s of [-1, 1]) flat(g, tube([[mh[0], mh[1]], [mh[0] + s * 26, mh[1] - 4], [mh[0] + s * 46, mh[1] + 10]], [12, 15, 4], 1), hc, 0); }
    if (K === 1) brush(g, [[-86, -104], [0, -128], [86, -104]], ink, { seed: 958 });
  });
}
/** Seen from behind: hair, shoulders, and maybe a phone held up. up 0..1 raises it. */
export function backView(g: G, seed: number, up: number, o: { ink?: number; col?: string; screen?: (g: G) => void } = {}) {
  const ink = o.ink ?? 6, dark = (c: string) => mix(c, "#2a1748", 0.5), S = dark(SK[Math.floor(hash(seed) * 5)]), K = Math.floor(hash(seed + 3) * 4), cl = o.col ?? dark(["#f6efdf", "#e9e2f2", "#fff0cf", "#cfe4e6"][Math.floor(hash(seed + 9) * 4)]);
  if (up > 0.02) { const h: P = [70 + 26 * hash(seed), 110 - 330 * up]; paint(g, tube([[118, 220], [128, 110 - 120 * up], h], [70, 60, 44], 0.7), cl, { ink, seed: 960 }); at(g, h[0], h[1] - 124, 1, (hash(seed + 1) - 0.5) * 16, () => { phone(g, 104, 170, ink, (q) => { flat(q, [[-60, -90], [60, -90], [60, 90], [-60, 90]], "#8fd8ff", 0); o.screen?.(q); }); }); at(g, h[0], h[1], 0.72, 4, () => hand(g, S, HP.grip, { ink: ink * 0.9, flip: true })); }
  paint(g, [[-44, 90], [-150, 150], [-190, 250], [-204, 520], [204, 520], [190, 250], [150, 150], [44, 90]], cl, { ink, seed: 961, sz: 220, round: 0.6, shade: 0.6 });
  paint(g, tube([[0, 150], [0, 70]], [72, 74], 0), S, { ink, seed: 962 });
  for (const s of [-1, 1]) paint(g, [[s * 84, -20], [s * 106, -26], [s * 104, 18], [s * 84, 30]], S, { ink, seed: 963 });
  if (K === 0) paint(g, [[0, -146], [-76, -120], [-96, -40], [-88, 40], [-50, 88], [50, 88], [88, 40], [96, -40], [76, -120]], "#241536", { ink, seed: 964, hc: "#6b4a86" });
  else if (K === 1) { paint(g, [[0, -146], [-76, -120], [-96, -40], [-80, 60], [80, 60], [96, -40], [76, -120]], "#33203f", { ink, seed: 965, hc: "#7d5a92" }); paint(g, circ(0, 34, 50), "#33203f", { ink, seed: 966, hc: "#7d5a92" }); for (let i = 0; i < 9; i++) { const a = Math.PI + (i / 8) * Math.PI; flat(g, circ(Math.cos(a) * 50, 34 + Math.sin(a) * 50, 9), "#fff4dd", 1); } }
  else if (K === 2) { paint(g, [[0, -130], [-80, -96], [-92, -10], [-70, 76], [70, 76], [92, -10], [80, -96]], S, { ink, seed: 967 }); paint(g, [[-94, -10], [-86, 50], [-40, 84], [40, 84], [86, 50], [94, -10], [60, 26], [0, 38], [-60, 26]], "#8d7f96", { ink, seed: 968 }); }
  else { paint(g, [[-94, -10], [-84, 70], [84, 70], [94, -10]], "#241536", { ink, seed: 969 }); paint(g, [[-100, 0], [-94, -60], [-70, -112], [66, -120], [94, -60], [100, 0], [0, 14]], "#fff8e6", { ink, seed: 970, sc: "#a99ccf", round: 0.4 }); }
}
void PAL; void INK; void clipTo;
