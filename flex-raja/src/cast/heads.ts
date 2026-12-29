/** Head drawings for the cast. Each is posed by a Face: view, brows, lids, irises, painted mouth, cheeks, nose. */
import { type G, type P, D, INK, PAL, brush, clamp, curve, dab, ellipse, flat, form, hash, hotOf, lerp, mix, paint, rgba, shadeOf, trace, tube, at, circ } from "../core/paint";
import { type Face, type Mouth, VIS, view, sides, mirror, eye, brow, mouth, nosebleed, sweat, curls } from "./face";

const lp = (a: P[], b: P[], t: number): P[] => a.map((p, i) => [lerp(p[0], b[i][0], t), lerp(p[1], b[i][1], t)]);
type HeadOpt = { ink?: number; print?: boolean };
const jawOf = (m?: Mouth) => (m ? m.o : 0);
/** Lower the outline's chin as the jaw opens; squash cheeks out. */
const jawed = (o: P[], y0: number, drop: number, cheek: number): P[] => o.map(([x, y]) => [x + (Math.abs(y - 45) < 60 ? Math.sign(x) * cheek * 9 : 0), y > y0 ? y + drop * clamp((y - y0) / 60) : y]);

/* ================= रघु ================= */
export const RAGHU = { skin: "#cf7d3f", hair: "#2a1636", lip: "#b8475a", iris: "#7a3415" };
const R_CURLS: [number, number, number][] = [[-104, -64, 30], [-112, -108, 32], [-92, -150, 36], [-52, -182, 38], [-4, -196, 40], [46, -188, 38], [86, -158, 36], [108, -112, 32], [104, -70, 26], [-70, -122, 34], [-28, -142, 36], [20, -146, 36], [64, -126, 32]];
const R_FRINGE: [number, number, number][] = [[-78, -96, 23], [-46, -108, 27], [-8, -112, 28], [32, -110, 26], [64, -102, 24], [90, -88, 18]];
export function raghuBack(g: G, e: Face, ink = 7) {
  const v = view(e); mirror(g, v.f, () => curls(g, [[-96, -20, 30], [-108, -60, 34], [92 - v.t * 20, -24, 26], [-60, 10, 22]], RAGHU.hair, ink, 90, e.hair ?? 0));
}
export function raghu(g: G, e: Face, o: HeadOpt = {}) {
  const ink = o.ink ?? 7, v = view(e), t = v.t, S = RAGHU.skin, m = e.m ?? VIS.X, d = 38 * jawOf(m), ck = e.cheek ?? 0;
  mirror(g, v.f, () => {
    const z = sides(e, v.f), q = v.q;
    curls(g, R_CURLS.map(([x, y, r]) => [x * lerp(1, 0.94, t) - t * 14, y + v.b * 34, r]), RAGHU.hair, ink, 60, z ? (e.hair ?? 0) * (v.f ? -1 : 1) : 0);
    // near ear
    const ex = -100 + t * 34, ey = 6 - v.b * 30;
    paint(g, [[ex + 10, ey - 30], [ex - 12, ey - 34], [ex - 24, ey - 14], [ex - 18, ey + 14], [ex - 4, ey + 34], [ex + 12, ey + 26]], S, { ink, seed: 50 });
    brush(g, [[ex - 12, ey - 20], [ex - 14, ey], [ex - 2, ey + 16]], ink * 0.6, { seed: 51 });
    if (t < 0.45) { paint(g, [[92, ey - 30], [110, ey - 34], [122, ey - 14], [116, ey + 14], [102, ey + 34], [90, ey + 24]], S, { ink, seed: 52 }); }
    const F: P[] = [[-94, -78], [-100, -14], [-94, 44], [-74, 98], [-38, 138], [0, 150], [38, 138], [74, 98], [94, 44], [100, -14], [94, -78], [58, -126], [0, -138], [-58, -126]];
    const Q: P[] = [[-80, -78], [-86, -10], [-76, 50], [-44, 104], [2, 142], [46, 156], [80, 138], [92, 98], [98, 52], [90, 2], [99, -46], [80, -112], [20, -138], [-46, -124]];
    const out = jawed(lp(F, Q, t), 40, d, ck * (1 - t * 0.5)).map(([x, y]) => [x, y + v.b * (y > 30 ? -14 : 8)] as P);
    const mp = q(0, 86 + d * 0.12, 40), cx = q(0, 128 + d, 46);
    paint(g, out, S, { ink: ink * 1.1, heavy: 0.55, seed: 53, sz: 190, shade: 0.95, hot: 0.55, ang: 70, in: (g) => {
      // stubble: cool green-violet jaw, the painter's trick for a two-day beard
      flat(g, [q(-96, 40), q(-62, 62), q(-34, 104), [cx[0] - 26, cx[1] - 22], [cx[0] + 26, cx[1] - 22], q(40, 100), q(74, 60), [120, 60], [110, 220 + d], [-110, 220 + d]], rgba("#4b4a6c", 0.42), 0.6);
      // cheek and temple dabs in pink and orange
      const nk = q(-56, 40, 12), fk = q(58, 40, 12);
      dab(g, nk[0], nk[1] - ck * 7, 58, 34, -28, "#f0605a", 0.5, 54, 8); dab(g, fk[0], fk[1] - ck * 7, 40 * v.c, 28, 24, "#f0605a", 0.42, 55, 6);
      if (e.red) flat(g, out, rgba("#e3261b", 0.4 * e.red), 1);
      const fh = q(-26, -84, 20); dab(g, fh[0], fh[1], 74, 24, -8, "#ffd58a", 0.55, 56, 6);
      dab(g, nk[0] - 8, nk[1] - 26, 36, 12, -26, "#ffe0a3", 0.75, 57, 4);
      // temple shadow under the fringe
      flat(g, [[-120, -140], [120, -140], [110, -78], [60, -72], [10, -78], [-40, -70], [-110, -76]], rgba("#5a2350", 0.5), 0.9);
      flat(g, [[-130, -170], [130, -170], [118, -92 + v.b * 26], [40, -104 + v.b * 26], [-40, -102 + v.b * 26], [-118, -88 + v.b * 26]], RAGHU.hair, 0.8);
      // eye sockets
      for (const s of [-1, 1]) { const p = q(s * 45, -14, 16); flat(g, ellipse(p[0], p[1] - 4, 38 * (s > 0 ? v.c : 1), 26), rgba("#8a3a4c", 0.42), 1); }
      if (ck > 0.2) for (const s of [-1, 1]) { const p = q(s * 74, 34, 6); brush(g, [[p[0], p[1] - 12], [p[0] + s * 8, p[1] + 4], [p[0] + s * 2, p[1] + 22]], ink * 0.5, { seed: 58 + s, col: rgba(INK, 0.8) }); }
    } });
    // smile folds
    for (const s of [-1, 1]) { const a = q(s * 36, 46, 40), b = q(s * (54 + ck * 8), 78, 26), c = q(s * 50, 104 + d * 0.5, 24); if (s < 0 || t < 0.75) brush(g, [a, b, c], ink * 0.55, { seed: 59 + s, col: mix(INK, S, 0.2), taper: [0.3, 0.6] }); }
    // mouth, then nose, then moustache over both
    mouth(g, mp[0], mp[1], m, { sx: lerp(1, v.c, 0.8), lip: RAGHU.lip, skin: S, ink, x: z.mx, size: 1.02 });
    const chin = q(0, 134 + d, 44); brush(g, [[chin[0] - 14, chin[1] - 12], [chin[0], chin[1] - 17], [chin[0] + 14, chin[1] - 12]], ink * 0.5, { seed: 62 });
    // eyes
    const ch = ck, en = q(-45, -14, 14), er = q(45, -14, 14);
    eye(g, en[0], en[1], -1, z.n.l, z.ix, e.iy ?? 0, e.ir ?? 1, { lid: S, ink, iris: RAGHU.iris, bag: 1, cheek: ch, w: 28, h: 20 });
    g.save(); g.translate(er[0], er[1]); g.scale(lerp(1, v.c, 0.85), 1); eye(g, 0, 0, 1, z.r.l, z.ix, e.iy ?? 0, e.ir ?? 1, { lid: S, ink, iris: RAGHU.iris, bag: 1, cheek: ch, w: 28, h: 20 }); g.restore();
    const bn = q(-47, -52, 22), br = q(47, -52, 22);
    brow(g, bn[0], bn[1], -1, z.n.b[0], z.n.b[1], 36, 15, RAGHU.hair, 63); brow(g, br[0], br[1], 1, z.r.b[0], z.r.b[1], 36 * lerp(1, v.c, 0.8), 15, RAGHU.hair, 64);
    // nose: a proud beak with a round tip
    const bend = z.bend, mash = e.mash ?? 0, B = q(0, -34, 26), K = q(0, 0, 48 - mash * 20), T = q(0, 42 - mash * 4, 82 - mash * 50), wl = q(-31 - mash * 12, 46, 36), wr = q(31 + mash * 12, 46, 36), bs = q(0, 58, 46);
    K[0] += bend * 26; T[0] -= bend * 20; 
    const ns: P[] = [[B[0] - 11, B[1]], [K[0] - 13, K[1]], [wl[0] + 4, wl[1] - 16], [wl[0] - 3, wl[1] + 3], [wl[0] + 11, wl[1] + 12], [bs[0] - 6, bs[1] + 4], [T[0], T[1] + 21], [T[0] + 17, T[1] + 14], ...(t < 0.6 ? [[wr[0] - 8, wr[1] + 12], [wr[0] + 3, wr[1] + 2], [wr[0] - 4, wr[1] - 16]] as P[] : [[T[0] + 23, T[1] + 1], [T[0] + 16, T[1] - 14], [K[0] + 17, K[1] + 12]] as P[]), [K[0] + 13, K[1] - 2], [B[0] + 11, B[1]]];
    paint(g, ns, S, { ink: 0, seed: 65, sz: 58, shade: 1.3, hot: 0.9, hc: "#ffbf6e", tex: 0.8, in: (g) => { flat(g, ellipse(T[0] - 2, T[1] + 6, 22, 16), rgba("#ee5a4e", 0.5 + 0.4 * (mash || Math.abs(bend))), 1); } });
    dab(g, (B[0] + K[0]) / 2 - 2, (B[1] + K[1]) / 2, 42, 9, 88 + bend * 20, "#ffe2a8", 0.85, 66); flat(g, ellipse(T[0] - 7, T[1] - 4, 6.5, 5), "#fff0cd", 1);
    // contour: far side of the ridge, tip and wings
    if (t > 0.25) brush(g, [[B[0] + 10, B[1] - 6], [K[0] + 14, K[1] - 4], [T[0] + 18, T[1] - 12], [T[0] + 23, T[1] + 4], [T[0] + 13, T[1] + 18], [T[0] - 4, T[1] + 21]], ink * 0.95, { seed: 67, taper: [0.25, 0.2] });
    else { brush(g, [[K[0] + 15, K[1] - 20], [K[0] + 13, K[1] + 8], [wr[0] - 6, wr[1] - 18]], ink * 0.6, { seed: 67, taper: [0.5, 0.4] }); brush(g, [[bs[0] - 15, bs[1] + 4], [T[0], T[1] + 21], [bs[0] + 15, bs[1] + 4]], ink * 0.8, { seed: 68, taper: [0.3, 0.3] }); brush(g, [[wr[0] - 7, wr[1] - 15], [wr[0] + 4, wr[1] - 1], [wr[0] - 5, wr[1] + 12]], ink * 0.85, { seed: 69 }); }
    brush(g, [[wl[0] + 7, wl[1] - 16], [wl[0] - 4, wl[1] - 1], [wl[0] + 6, wl[1] + 13]], ink * 0.85, { seed: 70 });
    const n1 = q(-14, 57, 46), n2 = q(15, 57, 46); flat(g, ellipse(n1[0], n1[1], 8.5, 5.4, 10, -0.2), "#3a1026", 1); if (t < 0.85) flat(g, ellipse(n2[0], n2[1], 8 * v.c, 5, 10, 0.2), "#3a1026", 1);
    if (Math.abs(bend) > 0.2) for (let i = 0; i < 2; i++) brush(g, [[K[0] - 12, K[1] - 6 + i * 9], [K[0] + 12, K[1] - 9 + i * 9]], ink * 0.5, { seed: 71 + i });
    // moustache: one proud half, one burnt half
    const mh = q(0, 66 + (m.o > 0.07 ? -3 : 0), 48), up = m.s * 6 + ck * 5;
    for (const s of [-1, 1]) {
      const near = s < 0, k = near ? 1 : lerp(1, v.c, 0.9), burnt = z.burntNear === null ? false : near === z.burntNear;
      const X = (x: number) => mh[0] + s * x * k, Y = (y: number) => mh[1] + y;
      if (!burnt) {
        const p: P[] = [[X(2), Y(2)], [X(24), Y(-9 - up * 0.2)], [X(48), Y(0 - up)], [X(66), Y(6 - up)], [X(82), Y(-8 - up)], [X(80), Y(-26 - up)], [X(70), Y(-24 - up)], [X(72), Y(-10 - up)], [X(64), Y(-3 - up)], [X(56), Y(12 - up)], [X(32), Y(19 - up * 0.4)], [X(8), Y(14)]];
        paint(g, p, RAGHU.hair, { ink: ink * 0.7, seed: 74 + s, sz: 34, hc: "#8d3f6e", tex: 0.8, ang: 10 });
        for (let i = 0; i < 6; i++) brush(g, [[X(8 + i * 8), Y(-1 + (i % 2) * 5)], [X(28 + i * 8), Y(2 + (i % 3) * 5 - up)]], ink * 0.42, { seed: 76 + i, col: i % 2 ? "#7d4a7e" : "#120a1c" });
      } else {
        // singed skin, a few clumps, rust-brown crisped ends
        flat(g, [[X(2), Y(-6)], [X(30), Y(-14 - up * 0.3)], [X(58), Y(-6 - up)], [X(60), Y(10 - up)], [X(30), Y(18)], [X(4), Y(14)]], rgba("#8b2a2c", 0.5), 1);
        for (let i = 0; i < 15; i++) { const x = 3 + i * 3.6, L = (i < 5 ? 15 : 9) * (0.6 + 0.7 * hash(80 + i)) , y = -3 + 8 * hash(90 + i) - up * (i / 15); brush(g, [[X(x), Y(y - 5)], [X(x + 3 + 4 * hash(i)), Y(y + L * 0.5)], [X(x + 1 + 6 * hash(i + 3)), Y(y + L)]], ink * (i < 5 ? 0.85 : 0.6), { seed: 84 + i, col: i % 3 === 1 ? "#a4481c" : RAGHU.hair, taper: [0.1, 0.5] }); }
        if (e.smoke) for (let i = 0; i < 2; i++) { const u = (D.d * 0.09 + i * 0.5) % 1, px = X(40 + i * 12), py = Y(-10); brush(g, [[px, py - u * 26], [px + Math.sin(u * 9 + i) * 8, py - 16 - u * 34], [px + Math.sin(u * 9 + 1 + i) * 11, py - 34 - u * 44]], 7 * (1 - u) * e.smoke, { col: "#8e7fa8", seed: 88 + i, taper: [0.3, 0.6] }); }
      }
    }
    nosebleed(g, n1[0] + 1, n1[1] + 2, e.blood ?? 0, 34);
    if (e.sweat) { sweat(g, q(-78, -40)[0], q(-78, -40)[1] + (D.d % 6) * 3, 8 * e.sweat); }
    // fringe
    curls(g, R_FRINGE.map(([x, y, r]) => [x * lerp(1, 0.9, t) + t * 8, y + v.b * 26, r]), RAGHU.hair, ink * 0.95, 75, (e.hair ?? 0) * 0.5 * (v.f ? -1 : 1));
  });
}

/* ================= सुलू (आई) ================= */
export const AAI = { skin: "#b9693a", hair: "#33203f", grey: "#b9a9b8", lip: "#c21f3a", iris: "#4a2413" };
export function aaiBack(g: G, e: Face, ink = 7) {
  const v = view(e); mirror(g, v.f, () => { paint(g, [[-70, -30], [-128, -52], [-160, -14], [-150, 34], [-108, 48], [-70, 22]], AAI.hair, { ink, seed: 100, hc: "#8a5a86", ang: 30 }); for (let i = 0; i < 4; i++) brush(g, [[-142 + i * 16, -34], [-150 + i * 18, 2], [-128 + i * 14, 36]], ink * 0.5, { seed: 101 + i, col: i === 1 ? AAI.grey : "#160c22" }); for (let i = 0; i < 6; i++) flat(g, circ(-88 - 9 * Math.sin(i), -44 + i * 17, 9.5), i % 2 ? "#fff4dd" : "#ffe1ad", 1); });
}
export function aai(g: G, e: Face, o: HeadOpt = {}) {
  const ink = o.ink ?? 7, v = view(e), t = v.t, S = AAI.skin, m = e.m ?? VIS.X, d = 36 * jawOf(m), ck = e.cheek ?? 0;
  mirror(g, v.f, () => {
    const z = sides(e, v.f), q = v.q, pa = z.paan;
    const F: P[] = [[-98, -70], [-108, -14], [-112, 42], [-96, 94], [-54, 128], [0, 138], [54, 128], [96, 94], [112, 42], [108, -14], [98, -70], [60, -118], [0, -132], [-60, -118]];
    const Q: P[] = [[-88, -70], [-98, -12], [-98, 46], [-70, 98], [-18, 130], [34, 142], [74, 128], [98, 92], [108, 44], [98, 0], [102, -44], [82, -106], [18, -132], [-52, -120]];
    const out = jawed(lp(F, Q, t), 36, d, ck).map(([x, y]) => { let X = x; if (pa && y > 10 && y < 110 && Math.sign(x) === Math.sign(pa)) X += Math.sign(x) * 17 * Math.abs(pa); return [X, y + v.b * (y > 30 ? -12 : 8)] as P; });
    const mp = q(0, 82 + d * 0.1, 34);
    const ex = -108 + t * 38, ey = 8 - v.b * 26;
    paint(g, [[ex + 12, ey - 30], [ex - 10, ey - 32], [ex - 20, ey - 10], [ex - 14, ey + 18], [ex, ey + 32], [ex + 14, ey + 22]], S, { ink, seed: 110 });
    paint(g, out, S, { ink: ink * 1.1, heavy: 0.55, seed: 111, sz: 200, hot: 0.55, ang: 66, in: (g) => {
      const nk = q(-60, 44, 12), fk = q(62, 44, 12);
      dab(g, nk[0], nk[1] - ck * 6, 62, 38, -22, "#e8584f", 0.42, 112, 8); dab(g, fk[0], fk[1] - ck * 6, 44 * v.c, 32, 20, "#e8584f", 0.36, 113, 6);
      if (pa) { const p = q(74 * Math.sign(pa), 56, 24); flat(g, ellipse(p[0], p[1], 30 * Math.abs(pa), 32), rgba("#f6a25f", 0.75), 1); dab(g, p[0] - 6, p[1] - 12, 26, 12, -20, "#ffdba0", 0.9, 114, 5); brush(g, [[p[0] - 26, p[1] + 22], [p[0], p[1] + 33], [p[0] + 24, p[1] + 20]], ink * 0.6, { seed: 115 }); }
      const fh = q(-24, -72, 20); dab(g, fh[0], fh[1], 60, 18, -8, "#ffcf8c", 0.5, 116, 5);
      for (const s of [-1, 1]) { const p = q(s * 46, -10, 14); flat(g, ellipse(p[0], p[1] - 3, 40 * (s > 0 ? v.c : 1), 27), rgba("#6d2c4a", 0.42), 1); }
      flat(g, [[-60, 118 + d], [0, 108 + d], [70, 122 + d], [60, 170 + d], [-60, 170 + d]], rgba("#6d2c4a", 0.35), 0.9);
    } });
    for (const s of [-1, 1]) if (s < 0 || t < 0.75) { const a = q(s * 34, 44, 34), b = q(s * 58, 70, 22), c = q(s * 60, 100 + d * 0.5, 18); brush(g, [a, b, c], ink * 0.6, { seed: 118 + s, col: mix(INK, S, 0.15), taper: [0.3, 0.5] }); }
    brush(g, [q(-30, 118 + d, 30), q(0, 126 + d, 34), q(30, 118 + d, 30)], ink * 0.5, { seed: 121, col: mix(INK, S, 0.2) });
    mouth(g, mp[0], mp[1], m, { sx: lerp(1, v.c, 0.8), lip: AAI.lip, skin: S, ink, size: 0.94, stain: "#f3b9a0", x: z.mx, upper: true });
    const en = q(-46, -10, 12), er = q(46, -10, 12), K = { lid: S, ink, iris: AAI.iris, bag: 2, cheek: ck, w: 30, h: 19, lash: 0.6, heavy: 1 };
    eye(g, en[0], en[1], -1, z.n.l, z.ix, e.iy ?? 0, e.ir ?? 1, K);
    g.save(); g.translate(er[0], er[1]); g.scale(lerp(1, v.c, 0.85), 1); eye(g, 0, 0, 1, z.r.l, z.ix, e.iy ?? 0, e.ir ?? 1, K); g.restore();
    const bn = q(-48, -48, 20), br = q(48, -48, 20);
    brow(g, bn[0], bn[1], -1, z.n.b[0], z.n.b[1], 34, 9, AAI.hair, 122); brow(g, br[0], br[1], 1, z.r.b[0], z.r.b[1], 34 * lerp(1, v.c, 0.8), 9, AAI.hair, 123);
    // broad soft nose with a stud
    const B = q(0, -24, 20), T = q(0, 38, 60), wl = q(-29, 42, 30), wr = q(29, 42, 30);
    paint(g, [[B[0] - 10, B[1]], [T[0] - 18, T[1] - 28], [wl[0] - 2, wl[1] - 4], [wl[0] + 8, wl[1] + 13], [T[0], T[1] + 18], ...(t < 0.6 ? [[wr[0] - 8, wr[1] + 13], [wr[0] + 2, wr[1] - 4]] as P[] : [[T[0] + 18, T[1] + 8], [T[0] + 19, T[1] - 6]] as P[]), [T[0] + 14, T[1] - 28], [B[0] + 10, B[1]]], S, { ink: 0, seed: 124, sz: 56, shade: 1.2, hot: 0.8, tex: 0.7 });
    flat(g, ellipse(T[0] - 6, T[1] - 3, 7, 5), "#ffe2b8", 1);
    if (t > 0.25) brush(g, [[B[0] + 11, B[1] - 4], [T[0] + 13, T[1] - 30], [T[0] + 20, T[1] - 4], [T[0] + 10, T[1] + 14], [T[0] - 6, T[1] + 17]], ink * 0.9, { seed: 125, taper: [0.35, 0.2] });
    else { brush(g, [[T[0] - 16, T[1] + 13], [T[0], T[1] + 19], [T[0] + 16, T[1] + 13]], ink * 0.8, { seed: 126 }); brush(g, [[wr[0] - 6, wr[1] - 14], [wr[0] + 3, wr[1]], [wr[0] - 6, wr[1] + 12]], ink * 0.8, { seed: 127 }); }
    brush(g, [[wl[0] + 7, wl[1] - 15], [wl[0] - 4, wl[1] - 1], [wl[0] + 7, wl[1] + 13]], ink * 0.85, { seed: 128 });
    flat(g, circ(wl[0] - 1, wl[1] - 2, 5.5), INK, 1); flat(g, circ(wl[0] - 1.5, wl[1] - 3, 4), "#ffe9a8", 1);
    // hair: centre parting, a grey streak each side
    const top = q(0, -112, 26), y0 = v.b * 26;
    const Hn: P[] = [[top[0], top[1] - 24], [-46 - t * 6, -146 + y0], [-100, -110 + y0], [-120 + t * 12, -46], [-112 + t * 14, 6], [-94 + t * 10, -30], [-70 + t * 6, -66 + y0], [-34 + t * 10, -88 + y0], [top[0], top[1] + 16]];
    const Hr: P[] = [[top[0], top[1] - 24], [58, -144 + y0], [106 - t * 8, -106 + y0], [118 - t * 12, -48], [110 - t * 8, 2], [96 - t * 2, -34], [76, -68 + y0], [44 + t * 8, -88 + y0], [top[0], top[1] + 16]];
    for (const [h, i] of [[Hr, 0], [Hn, 1]] as [P[], number][]) { paint(g, h, AAI.hair, { ink, seed: 130 + i, sz: 50, hc: "#8a5a86", ang: i ? 120 : 50, round: 0.9 }); const s = i ? -1 : 1; for (let j = 0; j < 4; j++) brush(g, [[top[0] + s * (10 + j * 6), top[1] - 14 + j * 6], [s * (56 + j * 5) , -122 + j * 13 + y0], [s * (104 - j * 6) - s * t * 8, -58 + j * 6]], ink * (j === 1 ? 1.1 : 0.5), { seed: 132 + j + i * 5, col: j === 1 ? AAI.grey : "#160c22", taper: [0.2, 0.5] }); }
    brush(g, [[top[0], top[1] + 14], [top[0], top[1] - 18]], ink * 0.9, { col: "#e0342a", seed: 141 });
    const bi = q(0, -52, 30); flat(g, circ(bi[0], bi[1], 17), INK, 1); paint(g, circ(bi[0], bi[1], 14.5), "#e3201f", { ink: 0, seed: 142, hc: "#ff7a4a" });
    paint(g, circ(ex - 3, ey + 38, 10), "#ffb21c", { ink: ink * 0.6, seed: 143 }); paint(g, [[ex - 11, ey + 48], [ex + 5, ey + 48], [ex + 1, ey + 66], [ex - 7, ey + 66]], "#ffb21c", { ink: ink * 0.6, seed: 144 });
    if (e.sweat) sweat(g, -84, -30, 8 * e.sweat);
  });
}

/* ================= भाऊ बटर ================= */
export const BHAU = { skin: "#d98a4e", hair: "#1f1430", lip: "#b5475a", iris: "#5b3a1a" };
export function bhau(g: G, e: Face, o: HeadOpt = {}) {
  const ink = o.ink ?? 7, v = view(e), t = v.t, S = BHAU.skin, m = e.m ?? VIS.X, d = 38 * jawOf(m), ck = e.cheek ?? 0;
  mirror(g, v.f, () => {
    const z = sides(e, v.f), q = v.q;
    // pear head: small crown, enormous jowls
    const F: P[] = [[-80, -78], [-90, -22], [-122, 34], [-138, 88], [-112, 136], [-50, 154], [0, 158], [50, 154], [112, 136], [138, 88], [122, 34], [90, -22], [80, -78], [46, -122], [0, -132], [-46, -122]];
    const Q: P[] = [[-76, -78], [-86, -20], [-108, 38], [-120, 94], [-84, 142], [-20, 162], [32, 166], [78, 158], [118, 132], [132, 88], [118, 38], [92, -10], [92, -58], [66, -112], [14, -132], [-40, -124]];
    const wob = Math.sin(D.d * 1.7) * 3 * jawOf(m), out = jawed(lp(F, Q, t), 60, d * 0.8, ck).map(([x, y]) => [x + (y > 50 && y < 140 ? Math.sign(x) * wob : 0), y + v.b * (y > 30 ? -12 : 8)] as P);
    const ex = -98 + t * 32, ey = -4 - v.b * 26;
    paint(g, [[ex + 12, ey - 28], [ex - 12, ey - 32], [ex - 24, ey - 10], [ex - 18, ey + 18], [ex - 2, ey + 36], [ex + 12, ey + 24]], S, { ink, seed: 150 });
    if (t < 0.45) paint(g, [[88, ey - 28], [110, ey - 32], [120, ey - 10], [114, ey + 18], [100, ey + 34], [86, ey + 22]], S, { ink, seed: 151 });
    paint(g, out, S, { ink: ink * 1.1, heavy: 0.55, seed: 152, sz: 220, hot: 0.6, ang: 74, in: (g) => {
      const nk = q(-74, 62, 12), fk = q(76, 62, 12), fh = q(-18, -78, 20);
      dab(g, nk[0], nk[1] - ck * 6, 74, 48, -24, "#f0605a", 0.45, 153, 10); dab(g, fk[0], fk[1] - ck * 6, 54 * v.c, 42, 22, "#f0605a", 0.4, 154, 8);
      dab(g, fh[0], fh[1], 62, 26, -10, "#fff0c8", 0.8, 155, 7); dab(g, nk[0] - 12, nk[1] - 28, 44, 17, -26, "#fff0c8", 0.8, 156, 6); // butter shine
      for (const s of [-1, 1]) { const p = q(s * 42, -14, 14); flat(g, ellipse(p[0], p[1] - 3, 36 * (s > 0 ? v.c : 1), 25), rgba("#8a3a4c", 0.42), 1); }
      flat(g, [[-90, 128 + d], [0, 112 + d], [96, 130 + d], [80, 210 + d], [-80, 210 + d]], rgba("#7a3048", 0.4), 0.9);
    } });
    brush(g, [q(-60, 128 + d, 24), q(0, 140 + d, 36), q(60, 128 + d, 24)], ink * 0.7, { seed: 157, col: mix(INK, S, 0.1) });
    for (const s of [-1, 1]) if (s < 0 || t < 0.75) brush(g, [q(s * 34, 42, 36), q(s * 66, 72, 22), q(s * 74, 116 + d * 0.5, 14)], ink * 0.7, { seed: 158 + s, taper: [0.25, 0.4] });
    const mp = q(0, 84 + d * 0.1, 36);
    mouth(g, mp[0], mp[1], m, { sx: lerp(1, v.c, 0.8), lip: BHAU.lip, skin: S, ink, size: 1.08, x: z.mx });
    const en = q(-42, -14, 14), er = q(42, -14, 14), K = { lid: S, ink, iris: BHAU.iris, bag: 2, cheek: ck, w: 25, h: 17, wet: e.tear ?? 0 };
    eye(g, en[0], en[1], -1, z.n.l, z.ix, e.iy ?? 0, e.ir ?? 1, K);
    g.save(); g.translate(er[0], er[1]); g.scale(lerp(1, v.c, 0.85), 1); eye(g, 0, 0, 1, z.r.l, z.ix, e.iy ?? 0, e.ir ?? 1, K); g.restore();
    const bn = q(-44, -50, 20), br = q(44, -50, 20);
    brow(g, bn[0], bn[1], -1, z.n.b[0], z.n.b[1], 32, 13, BHAU.hair, 160); brow(g, br[0], br[1], 1, z.r.b[0], z.r.b[1], 32 * lerp(1, v.c, 0.8), 13, BHAU.hair, 161);
    const B = q(0, -28, 22), T = q(0, 36, 64), wl = q(-32, 42, 32), wr = q(32, 42, 32);
    paint(g, [[B[0] - 9, B[1]], [T[0] - 20, T[1] - 26], [wl[0] - 3, wl[1] - 4], [wl[0] + 7, wl[1] + 14], [T[0], T[1] + 20], ...(t < 0.6 ? [[wr[0] - 7, wr[1] + 14], [wr[0] + 3, wr[1] - 4]] as P[] : [[T[0] + 20, T[1] + 10], [T[0] + 24, T[1] - 6]] as P[]), [T[0] + 16, T[1] - 26], [B[0] + 9, B[1]]], S, { ink: 0, seed: 162, sz: 60, shade: 1.2, hot: 0.9, tex: 0.7, in: (g) => flat(g, ellipse(T[0], T[1] + 6, 24, 15), rgba("#ee5a4e", 0.45), 1) });
    flat(g, ellipse(T[0] - 8, T[1] - 4, 8, 6), "#fff4d4", 1);
    if (t > 0.25) brush(g, [[B[0] + 10, B[1]], [T[0] + 15, T[1] - 28], [T[0] + 25, T[1] - 4], [T[0] + 13, T[1] + 16], [T[0] - 6, T[1] + 19]], ink * 0.9, { seed: 163, taper: [0.35, 0.2] });
    else { brush(g, [[T[0] - 18, T[1] + 14], [T[0], T[1] + 21], [T[0] + 18, T[1] + 14]], ink * 0.85, { seed: 164 }); brush(g, [[wr[0] - 6, wr[1] - 14], [wr[0] + 4, wr[1]], [wr[0] - 6, wr[1] + 13]], ink * 0.8, { seed: 165 }); }
    brush(g, [[wl[0] + 6, wl[1] - 15], [wl[0] - 5, wl[1] - 1], [wl[0] + 6, wl[1] + 14]], ink * 0.85, { seed: 166 });
    // pencil moustache
    const mh = q(0, 64 - (m.o > 0.07 ? 2 : 0), 42); for (const s of [-1, 1]) { const k = s < 0 ? 1 : lerp(1, v.c, 0.9); flat(g, tube([[mh[0] + s * 3 * k, mh[1] + 1], [mh[0] + s * 28 * k, mh[1] - 3], [mh[0] + s * 54 * k, mh[1] + 8 - m.s * 6]], [6, 8, 3], 1), BHAU.hair, 0); }
    // combed-over hair, lacquered
    const y0 = v.b * 26, hp: P[] = [[-88 + t * 8, -10], [-98 + t * 8, -70 + y0], [-72, -132 + y0], [-10, -160 + y0], [60, -148 + y0], [94, -104 + y0], [96 - t * 2, -52], [86, -30], [84, -70 + y0], [58, -98 + y0], [10, -92 + y0], [-40, -102 + y0], [-72, -76 + y0], [-78 + t * 8, -30]];
    paint(g, hp, BHAU.hair, { ink, seed: 168, sz: 60, hc: "#7d6aa8", ang: 14, in: (g) => { for (let i = 0; i < 6; i++) brush(g, [[-78 + i * 5, -84 - i * 9 + y0], [-10 + i * 6, -118 - i * 6 + y0], [66 + i * 3, -92 - i * 9 + y0]], ink * (i % 2 ? 0.95 : 0.5), { seed: 170 + i, col: i % 2 ? "#8c7bc0" : "#0d0716", taper: [0.3, 0.6] }); } });
    const ti = q(0, -62, 30); flat(g, tube([[ti[0], ti[1] - 20], [ti[0], ti[1] + 14]], [6, 12], 1), "#e3201f", 0);
    if (e.tear) for (const [p, s] of [[en, -1], [er, 1]] as [P, number][]) { const u = (D.d * 0.05 + (s > 0 ? 0.4 : 0)) % 1; paint(g, tube([[p[0] + s * 12, p[1] + 12], [p[0] + s * 20, p[1] + 34 + u * 10], [p[0] + s * 23, p[1] + 44 + u * 34]], [6, 8, 13], 1), "#a9e6ff", { ink: ink * 0.45, seed: 177, tex: 0 }); }
    if (e.sweat) for (let i = 0; i < 3; i++) sweat(g, [-84, 78, -54][i] , [-44, -34, -92][i] + ((D.d + i * 2) % 6) * 4, 8 * e.sweat);
  });
}

/* ================= पिंट्या ================= */
export const PINTYA = { skin: "#a85e38", hair: "#241536", lip: "#9c3b4e", iris: "#3d2313" };
export function pintya(g: G, e: Face, o: HeadOpt = {}) {
  const ink = o.ink ?? 7, v = view(e), t = v.t, S = PINTYA.skin, m = e.m ?? VIS.X, d = 22 * jawOf(m), ck = e.cheek ?? 0;
  mirror(g, v.f, () => {
    const z = sides(e, v.f), q = (x: number, y: number, k = 0): P => v.q(x * 0.74, y * 0.78 + 6, k); // a small face in a big head
    const F: P[] = [[-104, -76], [-118, -10], [-128, 52], [-124, 108], [-86, 150], [-30, 164], [30, 164], [86, 150], [124, 108], [128, 52], [118, -10], [104, -76], [60, -120], [0, -130], [-60, -120]];
    const Q: P[] = [[-98, -76], [-110, -10], [-116, 56], [-104, 114], [-62, 154], [-4, 168], [52, 168], [100, 150], [124, 110], [126, 56], [114, 0], [104, -66], [76, -114], [14, -130], [-50, -122]];
    const out = jawed(lp(F, Q, t), 70, d, ck).map(([x, y]) => [x, y + v.b * (y > 30 ? -12 : 8)] as P);
    const ex = -118 + t * 34, ey = 4 - v.b * 26;
    paint(g, [[ex + 12, ey - 22], [ex - 10, ey - 26], [ex - 22, ey - 6], [ex - 14, ey + 18], [ex + 12, ey + 22]], S, { ink, seed: 180 });
    if (t < 0.4) paint(g, [[108, ey - 22], [128, ey - 26], [140, ey - 6], [132, ey + 18], [108, ey + 22]], S, { ink, seed: 181 });
    paint(g, out, S, { ink: ink * 1.1, heavy: 0.55, seed: 182, sz: 230, hot: 0.5, ang: 70, in: (g) => {
      for (const s of [-1, 1]) { const p = q(s * 82, 54, 8); dab(g, p[0], p[1], 60 * (s > 0 ? v.c : 1), 46, s * 20, "#e8584f", 0.36, 183 + s, 8); }
      dab(g, q(-36, -96, 20)[0], q(-36, -96, 20)[1], 56, 20, -12, "#ffc98c", 0.5, 185, 6);
      // buzz cut
      flat(g, [[-130, -30], [-112, -60 + v.b * 24], [-72, -84 + v.b * 26], [0, -92 + v.b * 26], [74, -84 + v.b * 26], [110, -56 + v.b * 24], [130, -30], [120, -170], [-120, -170]], mix(PINTYA.hair, S, 0.12), 0.8);
      for (let i = 0; i < 46; i++) { const x = -108 + 216 * hash(i), y = -86 - 46 * hash(i + 60) + v.b * 24; brush(g, [[x, y], [x + 3, y - 8]], 3, { col: i % 3 ? "#100818" : "#6a4a7a", seed: i, boil: 0.3 }); }
      flat(g, [[-90, 134 + d], [0, 122 + d], [90, 134 + d], [80, 220], [-80, 220]], rgba("#5c2440", 0.4), 0.9);
      for (const s of [-1, 1]) { const p = q(s * 42, -10, 14); flat(g, ellipse(p[0], p[1] - 2, 30 * (s > 0 ? v.c : 1), 22), rgba("#5c2440", 0.42), 1); }
    } });
    brush(g, [[-78 + t * 30, 124 + d], [0 + t * 30, 138 + d], [78 + t * 16, 124 + d]], ink * 0.75, { seed: 186 });
    const mp = q(0, 82, 30); mouth(g, mp[0], mp[1], m, { sx: lerp(1, v.c, 0.8), lip: PINTYA.lip, skin: S, ink, size: 0.66, gold: true, x: z.mx });
    const en = q(-42, -10, 12), er = q(42, -10, 12), K = { lid: S, ink, iris: PINTYA.iris, bag: 0, cheek: ck, w: 20, h: 16, lash: 0.8 };
    eye(g, en[0], en[1], -1, z.n.l, z.ix, e.iy ?? 0, e.ir ?? 1, K);
    g.save(); g.translate(er[0], er[1]); g.scale(lerp(1, v.c, 0.85), 1); eye(g, 0, 0, 1, z.r.l, z.ix, e.iy ?? 0, e.ir ?? 1, K); g.restore();
    const bn = q(-44, -50, 18), br = q(44, -50, 18); brow(g, bn[0], bn[1], -1, z.n.b[0], z.n.b[1], 22, 10, PINTYA.hair, 187); brow(g, br[0], br[1], 1, z.r.b[0], z.r.b[1], 22 * lerp(1, v.c, 0.8), 10, PINTYA.hair, 188);
    const T = q(0, 34, 46); paint(g, ellipse(T[0], T[1], 19, 15, 10), S, { ink: 0, seed: 189, shade: 1.3 }); brush(g, [[T[0] - 20, T[1] - 3], [T[0] - 14, T[1] + 12], [T[0], T[1] + 13], [T[0] + 14, T[1] + 12], [T[0] + 20, T[1] - 3]], ink * 0.85, { seed: 190, taper: [0.25, 0.25] }); flat(g, ellipse(T[0] - 5, T[1] - 5, 5, 3.6), "#ffd9a8", 1);
    // three neat hairs of a moustache on each side
    for (const s of [-1, 1]) for (let i = 0; i < 4; i++) { const p = q(s * (8 + i * 9), 60, 38); brush(g, [p, [p[0] + s * 7, p[1] + 8]], ink * 0.55, { seed: 191 + i, col: PINTYA.hair }); }
    // scar through a brow
    const sc = q(-54, -62, 16); brush(g, [[sc[0] - 4, sc[1] - 8], [sc[0] + 4, sc[1] + 16]], ink * 0.7, { col: "#e59a7a", seed: 195 });
    if (e.sweat) sweat(g, -96, -40, 8 * e.sweat);
  });
}

/* ================= पंडित ================= */
export const PANDIT = { skin: "#c88a55", lip: "#a9505a", iris: "#4a2c1a" };
/** The priest from behind: ears, thin white fringe, the tuft, the arms of his glasses. */
export function panditBack(g: G, ink = 7) {
  const S = PANDIT.skin; for (const s of [-1, 1]) { paint(g, [[s * 76, -34], [s * 102, -40], [s * 116, -14], [s * 108, 20], [s * 90, 42], [s * 74, 28]], S, { ink, seed: 260 + s }); brush(g, [[s * 82, -16], [s * 104, -20]], 7, { col: "#5a2f1a", seed: 262 + s, taper: [0, 0.3] }); }
  paint(g, [[-78, -82], [-87, -20], [-82, 40], [-64, 92], [-40, 124], [40, 124], [64, 92], [82, 40], [87, -20], [78, -82], [46, -134], [0, -146], [-46, -134]], S, { ink: ink * 1.1, seed: 264, sz: 170, hot: 0.5, ang: 72, in: (g) => { flat(g, [[-96, 18], [-60, 44], [0, 52], [60, 44], [96, 18], [90, 74], [48, 96], [0, 102], [-48, 96], [-90, 74]], "#f3ead8", 0.6); for (let i = -4; i <= 4; i++) brush(g, [[i * 17, 56 - Math.abs(i) * 4], [i * 15, 92 - Math.abs(i) * 5]], ink * 0.5, { seed: 266 + i }); dab(g, -24, -104, 54, 22, -8, "#fff0c8", 0.7, 265, 6); } });
  brush(g, [[0, -84], [24, -52], [8, -12], [22, 34]], 34, { seed: 268, col: INK, taper: [0.1, 0.5] }); brush(g, [[0, -82], [24, -52], [8, -12], [21, 26]], 21, { seed: 268, col: "#f3ead8", taper: [0.1, 0.5] });
}
export function pandit(g: G, e: Face, o: HeadOpt = {}) {
  const ink = o.ink ?? 7, v = view(e), t = v.t, S = PANDIT.skin, m = e.m ?? VIS.X, d = 40 * jawOf(m), ck = e.cheek ?? 0;
  mirror(g, v.f, () => {
    const z = sides(e, v.f), q = v.q;
    const F: P[] = [[-78, -82], [-86, -20], [-80, 40], [-66, 92], [-34, 142], [0, 154], [34, 142], [66, 92], [80, 40], [86, -20], [78, -82], [46, -134], [0, -146], [-46, -134]], Q: P[] = [[-72, -82], [-78, -16], [-70, 44], [-44, 98], [-2, 146], [34, 160], [62, 144], [76, 98], [84, 44], [80, 0], [84, -52], [66, -124], [14, -146], [-40, -134]];
    const out = jawed(lp(F, Q, t), 40, d, ck).map(([x, y]) => [x, y + v.b * (y > 30 ? -14 : 8)] as P), ex = -86 + t * 30, ey = 2 - v.b * 26;
    brush(g, [[-6 - t * 40, -140], [-20 - t * 50, -186], [6 - t * 50, -204], [14 - t * 44, -176]], 15, { seed: 200, col: "#f3ead8", taper: [0.1, 0.5] });
    paint(g, [[ex + 10, ey - 32], [ex - 16, ey - 38], [ex - 30, ey - 12], [ex - 22, ey + 22], [ex - 4, ey + 44], [ex + 12, ey + 30]], S, { ink, seed: 201 });
    if (t < 0.45) paint(g, [[76, ey - 32], [102, ey - 38], [116, ey - 12], [108, ey + 22], [90, ey + 44], [74, ey + 30]], S, { ink, seed: 202 });
    paint(g, out, S, { ink: ink * 1.1, seed: 203, sz: 170, hot: 0.55, ang: 72, in: (g) => {
      for (const s of [-1, 1]) { const p = q(s * 54, 50, 8); flat(g, [[p[0] - 16, p[1] - 22], [p[0] + 16, p[1] - 22], [p[0] + 8, p[1] + 34], [p[0] - 8, p[1] + 34]], rgba("#7a3a50", 0.35), 0.9); const k = q(s * 43, -12, 14); flat(g, ellipse(k[0], k[1], 34, 24), rgba("#7a3a50", 0.35), 1); }
      dab(g, q(-20, -96, 20)[0], q(-20, -96, 20)[1], 54, 22, -8, "#fff0c8", 0.7, 204, 6);
      for (let i = 0; i < 3; i++) { const a = q(-42, -72 + i * 13, 16), b = q(0, -76 + i * 13, 28), c = q(42, -72 + i * 13, 16); brush(g, [a, b, c], 8, { col: "#fff4dd", seed: 205 + i, taper: [0.1, 0.1] }); }
      const r = q(0, -62, 30); flat(g, ellipse(r[0], r[1], 7, 13), "#e3201f", 1);
    } });
    for (const s of [-1, 1]) if (s < 0 || t < 0.75) brush(g, [q(s * 30, 46, 36), q(s * 48, 78, 22), q(s * 42, 112 + d * 0.5, 18)], ink * 0.6, { seed: 208 + s });
    const mp = q(0, 92 + d * 0.1, 34); mouth(g, mp[0], mp[1], m, { sx: lerp(1, v.c, 0.8), lip: PANDIT.lip, skin: S, ink, size: 0.84, x: z.mx });
    const en = q(-43, -10, 14), er = q(43, -10, 14), K = { lid: S, ink, iris: PANDIT.iris, bag: 1, cheek: ck, w: 24, h: 17 };
    const big = e.glasses ? 1.18 : 0.82;
    at(g, en[0], en[1], big, 0, () => eye(g, 0, 0, -1, z.n.l, z.ix, e.iy ?? 0, e.ir ?? 1, K));
    g.save(); g.translate(er[0], er[1]); g.scale(lerp(1, v.c, 0.85) * big, big); eye(g, 0, 0, 1, z.r.l, z.ix, e.iy ?? 0, e.ir ?? 1, K); g.restore();
    const bn = q(-44, -52, 20), br = q(44, -52, 20); brow(g, bn[0], bn[1], -1, z.n.b[0], z.n.b[1], 30, 13, "#f3ead8", 211); brow(g, br[0], br[1], 1, z.r.b[0], z.r.b[1], 30 * lerp(1, v.c, 0.8), 13, "#f3ead8", 212);
    const B = q(0, -30, 24), T = q(0, 44, 74), wl = q(-23, 46, 34);
    paint(g, [[B[0] - 8, B[1]], [T[0] - 13, T[1] - 28], [wl[0], wl[1]], [wl[0] + 8, wl[1] + 11], [T[0], T[1] + 17], [T[0] + 14, T[1] + 10], [T[0] + 15, T[1] - 6], [T[0] + 9, T[1] - 30], [B[0] + 8, B[1]]], S, { ink: 0, seed: 213, sz: 44, shade: 1.2, tex: 0.7 });
    brush(g, [[B[0] + 9, B[1]], [T[0] + 9, T[1] - 30], [T[0] + 16, T[1] - 4], [T[0] + 8, T[1] + 14], [T[0] - 8, T[1] + 15]], ink * 0.85, { seed: 214, taper: [0.35, 0.2] }); brush(g, [[wl[0] + 5, wl[1] - 12], [wl[0] - 3, wl[1] + 1], [wl[0] + 7, wl[1] + 11]], ink * 0.75, { seed: 215 });
    // white moustache
    const mh = q(0, 70, 44); for (const s of [-1, 1]) { const k = s < 0 ? 1 : lerp(1, v.c, 0.9); paint(g, [[mh[0], mh[1] - 4], [mh[0] + s * 26 * k, mh[1] - 8], [mh[0] + s * 54 * k, mh[1] + 16], [mh[0] + s * 48 * k, mh[1] + 24], [mh[0] + s * 24 * k, mh[1] + 14], [mh[0], mh[1] + 12]], "#f3ead8", { ink: ink * 0.7, seed: 216 + s, sz: 26, tex: 0.7 }); }
    if (e.glasses) { for (const [p, k] of [[en, 1], [er, lerp(1, v.c, 0.85)]] as [P, number][]) { const E = ellipse(p[0], p[1] + 2, 36 * k, 35, 18); flat(g, E, rgba("#bfeaff", 0.28), 1); brush(g, E, ink * 1.15, { closed: true, seed: 218, col: "#5a2f1a" }); brush(g, [[p[0] - 20 * k, p[1] - 8], [p[0] - 8 * k, p[1] - 20]], ink * 0.8, { col: "#ffffff", seed: 219, taper: [0.2, 0.2] }); } brush(g, [[en[0] + 34, en[1]], [(en[0] + er[0]) / 2, en[1] - 9], [er[0] - 34 * v.c, er[1]]], ink * 0.9, { col: "#5a2f1a", seed: 220, taper: [0, 0] }); }
    if (e.sweat) sweat(g, -70, -40, 8);
  });
}
