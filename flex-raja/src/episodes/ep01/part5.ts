/** Act five: out of the badge, full size, one pair of trousers later. Then the phone rings. */
import { type Shot } from "../../core/stage";
import { type G, type P, INK, PAL, at, brush, circ, clamp, ease, ellipse, flat, hash, lerp, lettering, paint, pool, rgba, actor, tube, star } from "../../core/paint";
import { VIS } from "../../cast/face";
import * as H from "../../cast/heads";
import { person, joints, raghuC, aaiC, bhauC, tie, badgeAt, cooker, SAFARI, type Body, type Costume, type Joints } from "../../cast/body";
import { hand, HP } from "../../cast/hands";
import { act, stand, floorFor, type Pose } from "../../cast/act";
import * as T from "../../props/things";
import * as HL from "../../sets/hall";
import { backView } from "../../cast/extras";
import * as FX from "../../fx/portal";
import { tag, rag, headR, thwack, room, halo } from "./kit";
import { RF } from "./part1";

const S0 = 1.08, BX = 400, FLOOR = 1580, HIPY = FLOOR - 500 * S0;
const shorts: Costume = { ...bhauC, pants: H.BHAU.skin, legW: 100 };
/** Boxers printed with his own election symbol. */
function boxers(g: G, J: Joints) {
  const [x, y] = J.hip; paint(g, [[x - 136, y + 4], [x + 136, y + 4], [x + 150, y + 196], [x + 30, y + 206], [x, y + 128], [x - 30, y + 206], [x - 150, y + 196]], "#ff9fc4", { ink: 6.5, seed: 600, round: 0.12, sz: 200, hc: "#ffe0ec", in: (g) => { for (let r = 0; r < 3; r++) for (let i = -2; i <= 2; i++) at(g, x + i * 66 + (r % 2) * 33, y + 92 + r * 52, 0.44, (i + r) % 2 ? 12 : -12, () => cooker(g, 5)); } }); brush(g, [[x - 146, y + 182], [x - 30, y + 192]], 7, { col: "#c21f3a", seed: 601, taper: [0, 0] }); brush(g, [[x + 146, y + 182], [x + 30, y + 192]], 7, { col: "#c21f3a", seed: 602, taper: [0, 0] });
}
/** The trousers on their way down: q 0..1. */
function falling(g: G, J: Joints, q: number) {
  for (const L of [true, false]) { const f = L ? J.fL : J.fR, k = L ? J.kL : J.kR, g0 = L ? J.gL : J.gR, top = lerp(g0[1] - 10, f[1] - 92, q), xt = q < 0.5 ? lerp(g0[0], k[0], q * 2) : lerp(k[0], f[0], q * 2 - 1), w = lerp(66, 80, q), n = 5; const p: P[] = []; for (let i = 0; i <= n; i++) p.push([lerp(xt - w, f[0] - w * 0.9, i / n) - (i % 2) * 12 * q, lerp(top, f[1] + 6, i / n)]); for (let i = n; i >= 0; i--) p.push([lerp(xt + w, f[0] + w * 0.9, i / n) + (i % 2) * 12 * q, lerp(top, f[1] + 6, i / n)]); paint(g, p, SAFARI, { ink: 6.5, seed: 604 + (L ? 0 : 1), round: 0.6, sz: 100, sc: "#a99ccf" }); for (let i = 1; i < 4; i++) brush(g, [[lerp(xt, f[0], i / 4) - w * 0.7, lerp(top, f[1], i / 4)], [lerp(xt, f[0], i / 4), lerp(top, f[1], i / 4) + 10], [lerp(xt, f[0], i / 4) + w * 0.6, lerp(top, f[1], i / 4) - 4]], 4.6, { seed: 606 + i }); }
}
/* 27 — one shot: badge, tie, weight, trousers, microphone */
const claim: Shot["draw"] = (c) => {
  const f = c.f, OUT = 14, HANG = 40, POP = 76, RIP = 96, UP = 112, MIC = 128;
  const wide = c.k1(POP - 2, POP + 12, ease.inOut), push = c.k1(MIC - 4, c.n, ease.sine), BY = HIPY - 0.66 * 304 * S0 - 22 * S0, bxx = BX + 74 * S0;
  c.cam.z = lerp(lerp(2.3, 2.75, c.k1(0, OUT + 10, ease.sine)) - 0.35 * c.k1(HANG - 6, POP, ease.sine), 1, wide) + 0.2 * push; c.cam.x = lerp(bxx - 540 - 10, 0, wide) + 130 * push; c.cam.y = lerp(BY - 960 - 10 + 90 * c.k1(HANG - 6, HANG + 8), 0, wide) - 150 * push; c.shake(OUT, 5, 8); c.shake(POP, 9, 30); c.shake(RIP, 8, 24); c.shake(RIP + 7, 8, 14);
  const pull = f < POP ? 0.14 * c.k(HANG, HANG + 8) : f < RIP ? lerp(0.14, 1, c.k1(POP, POP + 6, ease.back)) : 1 - c.k(RIP, RIP + 6), ripped = f >= RIP, q = c.k1(RIP, RIP + 9, ease.in), know = c.k(OUT + 8, OUT + 15), shame = c.k(RIP + 12, RIP + 24), sob = f < OUT + 6 ? Math.sin(f * 0.55) : 0;
  c.layer(0.62, (g) => { g.save(); g.translate(540, 100); g.scale(1.3, 1.3); g.translate(-540, 0); HL.stagePlate(g); g.restore(); at(g, 520, 330, 0.8, -0.8, () => HL.flexBanner(g, f < POP ? 0.2 : lerp(0.1, 0.75, c.k(RIP, MIC)), 0.9)); paint(g, [[-300, 1490], [1400, 1490], [1400, 1620], [-300, 1620]], "#7a2a4d", { ink: 7, seed: 610, round: 0, sz: 100, hc: "#c2507a" }); });
  c.layer(1, (g) => {
    const br = Math.sin(f * 0.09) * 3, w0 = f < OUT + 8 ? c.k(OUT - 2, OUT + 7) : 1, P0: Body = {
      neck: [pull * 64 + sob * 3, -304 + pull * 78 + 34 * shame + br], sh: [14 * pull + sob * 6 + 18 * shame, 30 * pull + sob * 6 + 18 * shame], w: 1 - 0.1 * pull, bend: 16 * pull, tilt: 6 * pull, fL: [-92 + 34 * shame, 466], fR: [96 - 34 * shame, 466],
      hL: shame > 0 ? [lerp(-230, -44, shame), lerp(-120, 78, shame)] : [lerp(-176, -262, pull), lerp(20, -230, pull)], handL: shame > 0.5 ? HP.flat : pull > 0.4 ? HP.claw : HP.relax, eL: shame > 0.3 ? [1, 0.5] : undefined,
      hR: shame > 0 ? [lerp(220, 40, shame), lerp(-120, 70, shame)] : [lerp(lerp(150, 186, w0), 262, pull), lerp(lerp(-90, 10, w0), -170, pull)], handR: shame > 0.5 ? HP.flat : pull > 0.4 ? HP.claw : HP.relax, eR: shame > 0.3 ? [1, 0.5] : undefined,
      head: { r: 13 * pull - 6 * shame, x: 24 * pull, y: 20 * pull + 6 * shame }, face: { t: lerp(0.05, 0.42, Math.max(know, pull)) - 0.2 * shame, p: know * 0.6 * (1 - pull) - 0.1 * shame, m: f < OUT + 6 ? { ...VIS.S, s: -0.8, o: 0.2 + 0.15 * Math.abs(sob) } : pull > 0.4 ? { ...VIS.AA, o: 0.9 } : shame > 0.4 ? { ...VIS.S, s: 0.7, w: 1.15 } : ripped ? { ...VIS.O, o: 0.8 } : { ...VIS.X, s: -0.5 }, ll: f < OUT + 6 ? 0.35 : 1 + 0.3 * pull + 0.2 * know, lr: f < OUT + 6 ? 0.35 : 1 + 0.3 * pull + 0.2 * know, ir: 1 - 0.4 * Math.max(pull, know * 0.6), ix: know * 0.6 - 1.2 * shame, iy: know * 0.9 * (1 - shame) * (1 - pull), bl: [0.7 + 0.3 * pull, -0.6], br: [0.7 + 0.3 * pull, -0.6], sweat: shame, tear: f < POP ? 0.4 : 0, red: 0.7 * shame },
      hips: ripped ? (z, J) => boxers(z, J) : undefined,
    };
    const CB = ripped ? shorts : bhauC, JB = joints(CB, P0), bd = badgeAt(JB), W = (p: P): P => [BX + p[0] * S0, HIPY + p[1] * S0];
    const sT = 0.28, grow = c.k1(POP, POP + 6, ease.back), sR = f < POP ? sT : lerp(sT, 1.0, grow), badge = W([bd[0], bd[1] - 22]), slide = c.k1(POP + 8, RIP - 1, ease.in);
    const tieEnd: P | undefined = f >= HANG && f < RIP ? (f < POP ? [18, -120 + 30 * c.k(HANG, HANG + 8)] : [lerp(18, 128, grow), lerp(-90, 10, grow)]) : undefined;
    const MX = 1000; brush(g, [[MX, 840], [MX, FLOOR]], 15, { seed: 402, taper: [0, 0] }); paint(g, [[MX - 15, 826], [MX + 15, 826], [MX + 11, 860], [MX - 11, 860]], "#3a2f63", { ink: 5, seed: 403, round: 0.2 }); if (f < UP + 12) at(g, MX, 788, 0.96, 0, () => T.mic(g, 6)); flat(g, ellipse(MX, FLOOR + 4, 70, 14), INK, 1);
    flat(g, ellipse(BX, FLOOR + 6, 230, 26), rgba(INK, 0.3), 1);
    actor(g, (z) => at(z, BX, HIPY, S0, 0, () => { person(z, CB, { ...P0, mid: (y, J) => {
      tie(y, J, 6, tieEnd, sob * 0.3); const b = badgeAt(J), sep = f < OUT ? c.k(3, OUT, ease.in) : 0;
      at(y, b[0], b[1] - 22, 1, f < OUT ? Math.sin(f * 1.5) * 5 * sep : 0, () => T.badge(y, 46, 5, (x) => { const one = (v: G) => headR(v, HL.PRINT, 6); if (f < OUT) { if (sep > 0.02 || f === OUT - 1) FX.separated(x, one, sep * 1.2, f * 0.3, f === OUT - 1); else one(x); } else { flat(x, ellipse(0, 0, 100, 122), "#fff4dc", 1); paint(x, [[-60, 118], [-150, 190], [-190, 300], [190, 300], [150, 190], [60, 118]], "#fff4dc", { ink: 0, seed: 1 }); } }));
      if (ripped) falling(y, J, q);
    } }, JB); }), { drop: [18, 12] });
    /* tiny, then not */
    const R = (x: number, y: number, s: number, r: number, b: Body) => (s < 0.6 ? T.small(g, x, y, s, () => person(g, raghuC, b), r) : at(g, x, y, s, r, () => person(g, raghuC, b)));
    const [px, py] = badge;
    if (f >= OUT && f < HANG) { // head, shoulders, one look each way, one look at the tie
      const e = c.k1(OUT, OUT + 7, ease.back), l1 = c.k(OUT + 9, OUT + 13), l2 = c.k(OUT + 17, OUT + 22); FX.flaps(g, px, py, 24, 1.1, 5, { part: "back", ink: 2.2 }); g.save(); g.beginPath(); g.rect(px - 300, py - 400, 600, 420); g.clip();
      R(px, py + lerp(110, 26, e), sT, 4 * Math.sin(f * 0.3), { ink: 6.5, noLegs: true, hL: [-176, lerp(-40, 0, e)], hR: [168, 0], handR: HP.flat, eL: [1, 0.3], eR: [1, 0.3], head: { r: -4 + 8 * l1 - 6 * l2 }, face: rag(c, { t: lerp(lerp(0.4, -0.4, l1), -0.45, l2), p: 0.5 * l2, bend: 1, m: l2 > 0.5 ? { ...VIS.X, s: 0.7 } : { ...VIS.O, o: 0.35 }, ll: 1.3 - 0.3 * l2, lr: 1.3 - 0.3 * l2, bl: [1 - 0.8 * l2, 0.6 * l2], br: [1, 0], ix: lerp(0.6, -0.8, l1), iy: 0.8 * l2 }) }); g.restore(); FX.flaps(g, px, py, 24, 1.1, 5, { part: "front", ink: 2.2 }); FX.splash(g, px, py, 210, (f - OUT + 1) / 14, 4);
    } else if (f >= HANG && f < POP) { // both hands on the tie, one shoe still in the print
      const te = W(tieEnd ?? [18, -90]), sw = Math.sin((f - HANG) * 0.26 + 0.4) * 19 * Math.exp(-(f - HANG) * 0.016), ra = (sw * Math.PI) / 180, co = Math.cos(ra), si = Math.sin(ra), hx = te[0] + 52 * co - 150 * si, hy = te[1] + 52 * si + 150 * co, last = c.k(POP - 12, POP - 1, ease.in), L = (p: P): P => { const x = (p[0] - hx) / sT, y = (p[1] - hy) / sT; return [x * co + y * si, -x * si + y * co]; }, ft: P = [lerp(px + 9, px + 30, last), lerp(py + 17, py + 58, last)]; FX.flaps(g, px, py, 22, 1, 5, { part: "back", ink: 2.2 });
      R(hx, hy, sT, sw, { ink: 6.5, neck: [6, -292], behind: "R", air: true, side: 0.4, dir: 1, hL: L([te[0] - 4, te[1] - 4]), hR: L([te[0] + 4, te[1] - 28]), eL: [0.6, 1], eR: [0.6, 1], handR: HP.grip, fL: [-60 + Math.sin(f * 0.5) * 95, 455 - Math.abs(Math.sin(f * 0.5)) * 40], legR: [L([lerp(hx, px, 0.3) + 56 + sw * 0.6, lerp(hy, py, 0.34)]), L([px + 44 + sw * 0.4, lerp(hy, py, 0.7)]), L(ft)], fR: L(ft), face: rag(c, { t: 0.3, bend: 1, p: -0.2, m: { ...VIS.S, s: -0.3 }, ll: 1.1, lr: 0.6, bl: [0.1, 0.9], br: [0.1, 0.9], cheek: 0.5, ix: 0.7, iy: -0.5 }) }); FX.flaps(g, px, py, 22, 1, 5, { part: "front", ink: 2.2 }); if (last > 0.15) T.small(g, ft[0], ft[1], sT, () => raghuC.shoe!(g, [0, 0], 1, 0, 6.5, false), 200);
    } else if (f >= POP && f < RIP + 7) { // full weight, all at once: down the tie, into the waistband
      const te = W(f < RIP ? tieEnd ?? [128, 10] : [140, 40]), hx = lerp(te[0] + 176, 720, slide), hy = Math.min(FLOOR - 250, lerp(te[1] + 270, FLOOR - 280, f < RIP ? slide : 1)) + (f >= RIP ? 40 * c.k1(RIP, RIP + 6, ease.in) : 0), hold: P = f < RIP - 7 ? te : W([lerp(128, 118, slide), lerp(20, 34, slide) + (f >= RIP ? 260 * q : 0)]), L = (p: P): P => [(p[0] - hx) / sR, (p[1] - hy) / sR], kick = Math.sin(f * 0.5) * 40 * (1 - slide);
      actor(g, () => R(hx, hy, sR, lerp(8, 20, slide), { neck: [-24, -286], behind: "R", air: true, hL: L([hold[0] + 4, hold[1] + 4]), hR: L([hold[0] + 26, hold[1] - 26]), handR: HP.grip, fL: [lerp(-70, -40, slide) + kick, lerp(440, 300, slide)], fR: [lerp(110, 150, slide) - kick, lerp(460, 250, slide)], drag: 0.6, face: rag(c, { t: -0.5, bend: 1, p: -0.3, m: { ...VIS.AA, o: f < RIP ? 0.6 : 1 }, ll: 1.3, lr: 1.3, bl: [1, -0.5], br: [1, -0.5], ix: -0.6, iy: -0.5, hair: -22 }) }), { drop: [18, 12] });
      if (f < POP + 10) { FX.splash(g, px + 40, py + 60, 520, (f - POP + 1) / 12, 6); FX.scraps(g, px, py, f - POP, 8, 26, 3); }
    } else if (f >= RIP + 7) { // on the floor with a handful of trouser; up; takes the mic
      const got = f >= UP + 12, Lm = c.loudAt("raghu", c.F); flat(g, ellipse(745, FLOOR + 6, 210, 24), rgba(INK, 0.3), 1);
      const p: Pose = act(c, [
        [RIP + 7, { x: 740, y: FLOOR, s: 1, hip: [10, 300], lean: [-30, 60], bend: -14, hL: [-190, 300], hR: [150, 420], handR: HP.flat, fL: [-130, 0], fR: [130, 0], dir: -0.4, head: { r: 6, y: 10 }, face: { ...RF, t: -0.6, p: 0.2, bend: 1, m: { ...VIS.O, o: 0.4 }, ix: -0.7, iy: 0.2, ll: 1.25, lr: 1.25, bl: [1, -0.4], br: [1, -0.4] } }],
        [UP, { hip: [0, 0], lean: [0, 0], bend: 0, hL: [-150, 30], hR: [206, -190], handR: HP.open, fL: [-82, 0], fR: [82, 0], dir: 0.3, head: { r: -3, y: 0 }, face: { t: 0.5, p: 0, ix: 0.8, iy: 0, m: { ...VIS.X, s: -0.4 }, ll: 1, lr: 1, bl: [0.1, 0.8], br: [0.3, 0.6] } }, 13],
        [UP + 9, { hR: [252, -236], handR: HP.grip, lean: [16, 0] }, 6],
        [MIC - 5, { hR: [56, -312], eR: [1, 0.9], lean: [-4, -4], hL: [-206, -120], handL: HP.relax, head: { r: -5 }, face: { t: 0.12, p: -0.1, ix: 0.1, m: { ...VIS.X, s: -0.5 }, bl: [0.1, 0.85], br: [0.5, 0.5] } }, 11]], { who: "raghu", seed: 1 });
      p.absR = f < UP ? undefined : lerp(20, -22, c.k(UP + 12, MIC + 4)); if (got) p.inR = (z) => at(z, 0, -56, 0.98, -6, () => T.mic(z, 6)); p.lean = [p.lean![0], p.lean![1] - 8 * Lm]; p.hL = [p.hL![0] - 14 * Lm, p.hL![1] - 60 * Lm];
      actor(g, (z) => stand(z, raghuC, p), { drop: [18, 12] });
      if (f < RIP + 16) for (const s of [-1, 1]) { const pf = clamp((f - RIP - 7) / 9); if (pf < 1) for (let i = 0; i < 3; i++) paint(g, circ(740 + s * (150 + pf * 130 + i * 38), FLOOR - 6 - i * 14, (28 - i * 5) * (1 - pf)), "#efe3f2", { ink: 5, seed: i }); }
    }
    if (f >= RIP && f < RIP + 7) { const p = W([112, 40]); thwack(g, p[0], p[1], 128, (f - RIP) / 5, PAL.gold, 9); for (let i = 0; i < 7; i++) { const a = hash(i) * 6.28, k = f - RIP + 1, x = p[0] + Math.cos(a) * 40 * k, y = p[1] + Math.sin(a) * 34 * k; flat(g, [[x, y], [x + 16, y + 6], [x + 4, y + 18]], SAFARI); } }
  });
  // the public does what the public does
  c.layer(1.1, (g) => { for (let r = 0; r < 2; r++) for (let i = 0; i < 6 - r; i++) { const id = i + r * 7, u = c.k(RIP + 8 + hash(id) * 12, RIP + 14 + hash(id) * 12, ease.back), x = -40 + i * 220 + r * 110, y = 1700 + r * 110 + Math.sin(c.d * 0.1 + id) * 4; at(g, x, y, 0.8 + r * 0.08, 0, () => backView(g, id + 2, u, { screen: (z) => { z.fillStyle = "#ffb03a"; z.fillRect(-60, -90, 120, 180); flat(z, [[-20, -20], [-2, -24], [2, 40], [-24, 40]], "#f3efe4"); flat(z, circ(-10, -34, 11), "#c98a4a", 1); flat(z, [[14, -14], [34, -14], [38, 40], [12, 40]], "#7a2f9e"); flat(z, circ(24, -28, 12), "#45203f", 1); } })); const fl = (c.f + id * 11) % 23; if (u > 0.95 && fl < 3 && f > RIP + 18) { const fx = x + (70 + 26 * hash(id + 2)) * 0.8, fy = y - 390 + r * 20; flat(g, star(fx, fy, 14, 88 - fl * 22, 8, id), "#ffffff", 0); pool(g, fx, fy, 190, 190, "#fff7d8", 0.7); } } });
};
/* ---------- the call ---------- */
const callScreen = (g: G, w: number, h: number, t: number, live: boolean) => {
  flat(g, [[-w / 2, -h / 2], [w / 2, -h / 2], [w / 2, h / 2], [-w / 2, h / 2]], live ? "#0a2f3f" : "#30409f"); if (!live) for (let i = 0; i < 12; i++) { const a = i * 0.5236 + t * 0.02; flat(g, [[0, -h * 0.16], [Math.cos(a) * h, -h * 0.16 + Math.sin(a) * h], [Math.cos(a + 0.2) * h, -h * 0.16 + Math.sin(a + 0.2) * h]], rgba("#7f8fe8", 0.35)); }
  const L = (s: string, x: number, y: number, z: number, c: string, f = "Baloo") => lettering(g, s, x, y, z, { col: c, edgeW: 0, drop: [0, 0], plate: null, font: f });
  const R = h * 0.17; paint(g, circ(0, -h * 0.17, R, 22), "#ffc23a", { ink: 7, seed: 640 }); g.save(); g.beginPath(); circ(0, -h * 0.17, R * 0.94, 30).forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]))); g.closePath(); g.clip(); at(g, 0, -h * 0.15, R / 175, 0, () => { H.aaiBack(g, {}, 6); H.aai(g, { ll: 0.6, lr: 0.6, paan: 0.9, m: { ...VIS.X, s: -0.5 } }, { ink: 6 }); paint(g, [[-60, 120], [-190, 190], [-200, 300], [200, 300], [190, 190], [60, 120]], "#30409f", { ink: 6, seed: 641 }); }); g.restore();
  L("आई", 0, h * 0.1, h * 0.15, "#fff4dd"); L(live ? "०:०४" : "कॉल आ रही है", 0, h * 0.205, h * 0.05, live ? "#8fd8c8" : "#ffd76a", "Mukta");
};
/* 28 — "आई" is calling */
const ringing: Shot["draw"] = (c) => {
  const up = c.k(0, 7, ease.back), bz = c.f % 14 < 9 ? 1 : 0.1, sh = Math.sin(c.f * 2.2) * 7 * bz, S = 1.62; c.cam.z = 1.02 + 0.07 * c.k1(0, c.n, ease.sine); room(c, { z: 1.7, x: 20, blur: 12, dim: 0.42 });
  c.layer(0.8, (g) => { stand(g, raghuC, { x: 580, y: floorFor(raghuC, 420, S), s: S, hL: [-128, 60], hR: [150, 40], handR: "none", lean: [0, 8], face: { ...RF, t: 0, p: 0.75, bend: 1, m: { ...VIS.X, s: -0.2 }, ll: 0.7, lr: 0.7, iy: 0.9, bl: [0.4, 0.1], br: [0.8, 0] } }); g.fillStyle = rgba("#2a1040", 0.32); g.fillRect(-300, -300, 1700, 2600); });
  c.layer(1, (g) => { const y = lerp(2100, 1190, up); paint(g, tube([[1200, y + 960], [1010, y + 640], [700, y + 380]], [330, 290, 200], 0.7), "#7a2f9e", { ink: 9, seed: 645, hc: "#d667c9", sz: 230 }); at(g, 690, y + 400, 3.5, -26, () => hand(g, H.RAGHU.skin, { f: [[-34, 0.1], [-18, 0.05], [-4, 0.05], [12, 0.1]], th: [-56, 0.05], back: false }, { ink: 3.6 }));
    actor(g, (g) => at(g, 520 + sh, y, 1, -4 + sh * 0.2, () => T.phone(g, 640, 1090, 10, (q) => { callScreen(q, 580, 990, c.f, false); for (const [x, col, r] of [[-150, "#E3261B", 134], [150, "#16a05a", 0]] as [number, string, number][]) { const b = 1 + 0.08 * bz; flat(q, circ(x, 385, 62 * b, 22), col, 1); at(q, x, 385, 1, r, () => brush(q, [[-24, -18], [-14, 14], [20, 26]], 17, { col: "#fff4dd", seed: 5, taper: [0, 0] })); } })), { drop: [26, 18] });
    for (let i = 0; i < 3; i++) for (const s of [-1, 1]) if (bz > 0.5) brush(g, [[520 + s * (380 + i * 46), y - 330 - i * 26], [520 + s * (410 + i * 52), y - 200], [520 + s * (380 + i * 46), y - 70 + i * 26]], 11 - i * 2, { seed: 650 + i, col: "#FF9D16" }); for (let i = 0; i < 4; i++) paint(g, tube([[132 + sh - i * 3, y + 118 + i * 92], [196 + sh - i * 3, y + 104 + i * 92], [250 + sh - i * 3, y + 112 + i * 92]], [76, 74, 58], 0.8), H.RAGHU.skin, { ink: 8.5, seed: 646 + i, sz: 60 }); });
};
/* 29 — Aai is right there, and both her hands are empty */
const empty: Shot["draw"] = (c) => {
  const chew = Math.sin(c.f * 0.34), SR = 1.42, SA = 1.36; c.cam.z = 1.02 + 0.05 * c.k1(0, c.n, ease.sine); room(c, { z: 1.4, x: 20, blur: 9, dim: 0.3 }); halo(c, 760, 780, 560, "#ff9fc4", 0.34);
  c.layer(1, (g) => {
    actor(g, (q) => stand(q, raghuC, act(c, [
      [0, { x: 262, y: floorFor(raghuC, 660, SR), s: SR, hL: [-130, 50], hR: [84, -150], handR: HP.grip, absR: 4, eR: [0.8, 1], lean: [0, 10], dir: 0.2, head: { r: 4, y: 6 }, face: { ...RF, t: 0.1, p: 0.4, bend: 1, ix: 0.2, iy: 0.8, m: { ...VIS.X, s: -0.2 }, bl: [0.7, 0], br: [1, 0] }, inR: (z) => at(z, 0, -56, 1, 0, () => T.phone(z, 122, 206, 5, (x) => callScreen(x, 110, 188, 0, false))) }],
      [6, { lean: [10, 0], head: { r: 2, y: 0 }, face: { t: 0.62, p: 0, ix: 0.95, iy: 0.1, m: { ...VIS.O, o: 0.2 }, ll: 1.15, lr: 1.15, bl: [0.9, -0.2], br: [1.1, -0.2] } }, 8],
      [29, { lean: [-14, 4], head: { r: -4 }, face: { t: 0.1, p: 0.3, ix: 0, iy: 0.7, ir: 0.7, ll: 1.35, lr: 1.35, m: { ...VIS.O, o: 0.4 }, bl: [1.1, -0.5], br: [1.1, -0.5] } }, 8]], { seed: 1, blink: false })), { drop: [20, 14] });
    actor(g, (q) => stand(q, aaiC, act(c, [
      [0, { x: 762, y: floorFor(aaiC, 790, SA), s: SA, hL: [-70, -70], hR: [70, -60], handL: HP.relax, handR: HP.relax, dir: -0.2, tilt: -4, head: { r: 0 }, face: { t: -0.3, m: { ...VIS.X, s: -0.5, o: 0.05 * Math.abs(chew) }, paan: 1.05, ll: 0.6, lr: 0.6, ix: -0.7, bl: [0.2, 0.1], br: [0.5, 0] } }],
      [12, { hL: [-166, -300], hR: [166, -306], handL: HP.open, handR: HP.open, eL: [0.8, 1], eR: [0.8, 1], sh: [14, 14], lean: [0, -4], head: { r: 5, y: 4 }, face: { bl: [0.9, 0], br: [1, 0], ll: 0.75, lr: 0.75 } }, 10, 0.1]], { seed: 2 })), { drop: [20, 14] });
  });
};
/* 30 — the hall goes away. His own voice. */
const voice: Shot["draw"] = (c) => {
  const f = c.f, n = c.n, q = c.k(0, 8), L = c.loudAt("raghu_phone", c.F), D1 = 30, z = c.k1(0, n, ease.sine), S = 2.35; c.cam.z = 1.02 + 0.12 * z; c.cam.y = -26 * z; c.post.vig = 0.32 + 0.16 * q; c.post.sat = 1.04 - 0.16 * q;
  c.layer(0.3, (g) => { const l = g.createLinearGradient(0, 0, 0, 1900); l.addColorStop(0, "#160b22"); l.addColorStop(1, "#2d1746"); g.fillStyle = l; g.fillRect(-300, -300, 1700, 2600); pool(g, 860, 820, 460, 560, "#1b7a78", 0.5); for (let i = 0; i < 7; i++) flat(g, circ(60 + i * 160, 250 + 30 * Math.sin(i), 17), ["#5a4a30", "#5a3350", "#33506a"][i % 3], 1); });
  const p = act(c, [
    [0, { x: 470, y: floorFor(raghuC, 850, S), s: S, hL: [-130, 50], hR: [128, -352], handR: HP.grip, eR: [0.7, 1], absR: 4, lean: [0, 6], head: { r: 6, y: 0 }, face: { ...RF, t: 0.05, p: 0.06, bend: 1, m: { ...VIS.X, s: -0.4 }, ix: 0.75, iy: 0.05, ll: 0.95, lr: 0.95, bl: [0.4, 0], br: [0.6, 0] } }],
    [D1, { lean: [0, -4], head: { r: 3 }, face: { ix: 0, ir: 0.62, ll: 1.3, lr: 1.3, m: { ...VIS.X, s: -0.9 }, bl: [0.9, -0.7], br: [0.9, -0.7] } }, 14],
    [62, { head: { r: 1 }, face: { ix: 0.8, ir: 0.55, m: { ...VIS.X, s: -1, w: 0.9 } } }, 7]], { seed: 1, calm: 0.5 });
  if (f > 40) p.face = { ...p.face, sweat: 0.8 }; p.inR = (g) => at(g, -12, -66, 1, 0, () => T.phone(g, 60, 186, 5.4, () => 0));
  p.after = (g, J) => { if (L > 0.12) for (let i = 0; i < 3; i++) brush(g, [[J.wR[0] + 46 + i * 17, J.wR[1] - 116 - i * 12], [J.wR[0] + 58 + i * 20, J.wR[1] - 76], [J.wR[0] + 46 + i * 17, J.wR[1] - 36 + i * 12]], (5.5 - i) * (0.4 + L), { seed: 662 + i, col: "#8fd8c8" }); };
  c.layer(1, (g) => actor(g, (y) => stand(y, raghuC, p), { drop: [18, 12] }));
  c.layer(1, (g) => { g.save(); g.globalCompositeOperation = "multiply"; const l = g.createLinearGradient(0, 0, 1080, 0); l.addColorStop(0, "#6a4d92"); l.addColorStop(0.6, "#cbb7e0"); l.addColorStop(1, "#d8f0e8"); g.globalAlpha = 0.62 * q; g.fillStyle = l; g.fillRect(-300, -300, 1700, 2600); g.restore(); });
  tag(c, "फ़ोन पर", "रघु की ही आवाज़", 540, 330, 5, n + 9);
};
/* 31 — cut. The line is still open, and somebody spits. */
const line: Shot["draw"] = (c) => {
  const s = c.hit(6, 11); c.post.vig = 0.4; c.layer(0.4, (g) => { g.fillStyle = "#120819"; g.fillRect(-300, -300, 1700, 2600); pool(g, 540, 930, 640, 800, "#14505a", 0.6); });
  c.layer(1, (g) => { at(g, 540, 940, 1, 0, () => { T.phone(g, 640, 1090, 9, (q) => { callScreen(q, 580, 990, 0, true); for (let i = 0; i < 25; i++) { const x = -240 + i * 20, d = Math.abs(i - 12) / 12, a = 5 + 110 * s * (1 - d) * (0.35 + 0.65 * hash(i + (c.f >> 2) * 7)); flat(q, [[x - 5, 370 - a], [x + 5, 370 - a], [x + 5, 370 + a], [x - 5, 370 + a]], i % 3 ? "#8fd8c8" : "#F52879"); } }); }); });
};
export const DRAW5 = { E01_27: claim, E01_28: ringing, E01_29: empty, E01_30: voice, E01_31: line };
