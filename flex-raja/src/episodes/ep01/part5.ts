/** 45–56 s: out of the badge, full size, one pair of trousers later. Then the phone rings. */
import { type Shot } from "../../core/stage";
import { type G, type P, INK, PAL, at, brush, circ, clamp, curve, dots, ease, ellipse, flat, hash, lerp, lettering, paint, pool, rgba, actor, tube, star } from "../../core/paint";
import { VIS } from "../../cast/face";
import * as H from "../../cast/heads";
import { person, joints, raghuC, aaiC, bhauC, tie, badgeAt, cooker, SAFARI, type Body, type Costume, type Joints } from "../../cast/body";
import { hand, bandaged, HP } from "../../cast/hands";
import { marigold } from "../../props/flowers";
import * as T from "../../props/things";
import * as HL from "../../sets/hall";
import { backView } from "../../cast/extras";
import * as FX from "../../fx/portal";
import { blink, rag, headR, thwack, warmWall, speedLines, fore, type Ctx } from "./kit";
import { softHall } from "./part2";

const S0 = 1.12, BX = 410, FLOOR = 1560, HIPY = FLOOR - 438 * S0;
const shorts: Costume = { ...bhauC, pants: H.BHAU.skin, legW: 100 };
/** Boxers printed with his own election symbol. */
function boxers(g: G, J: Joints) {
  const [x, y] = J.hip; paint(g, [[x - 136, y + 4], [x + 136, y + 4], [x + 150, y + 196], [x + 30, y + 206], [x, y + 128], [x - 30, y + 206], [x - 150, y + 196]], "#ff9fc4", { ink: 6.5, seed: 600, round: 0.12, sz: 200, hc: "#ffe0ec", in: (g) => { for (let r = 0; r < 3; r++) for (let i = -2; i <= 2; i++) at(g, x + i * 66 + (r % 2) * 33, y + 92 + r * 52, 0.44, (i + r) % 2 ? 12 : -12, () => cooker(g, 5)); } }); brush(g, [[x - 146, y + 182], [x - 30, y + 192]], 7, { col: "#c21f3a", seed: 601, taper: [0, 0] }); brush(g, [[x + 146, y + 182], [x + 30, y + 192]], 7, { col: "#c21f3a", seed: 602, taper: [0, 0] });
}
/** The trousers on their way down: q 0..1. */
function falling(g: G, J: Joints, q: number) {
  for (const L of [true, false]) { const f = L ? J.fL : J.fR, k = L ? J.kL : J.kR, g0 = L ? J.gL : J.gR, top = lerp(g0[1] - 10, f[1] - 92, q), xt = q < 0.5 ? lerp(g0[0], k[0], q * 2) : lerp(k[0], f[0], q * 2 - 1), w = lerp(66, 80, q), n = 5; const p: P[] = []; for (let i = 0; i <= n; i++) p.push([lerp(xt - w, f[0] - w * 0.9, i / n) - (i % 2) * 12 * q, lerp(top, f[1] + 6, i / n)]); for (let i = n; i >= 0; i--) p.push([lerp(xt + w, f[0] + w * 0.9, i / n) + (i % 2) * 12 * q, lerp(top, f[1] + 6, i / n)]); paint(g, p, SAFARI, { ink: 6.5, seed: 604 + (L ? 0 : 1), round: 0.6, sz: 100, sc: "#a99ccf" }); for (let i = 1; i < 4; i++) brush(g, [[lerp(xt, f[0], i / 4) - w * 0.7, lerp(top, f[1], i / 4)], [lerp(xt, f[0], i / 4), lerp(top, f[1], i / 4) + 10], [lerp(xt, f[0], i / 4) + w * 0.6, lerp(top, f[1], i / 4) - 4]], 4.6, { seed: 606 + i }); }
}
/* 26 — one shot: badge, tie, weight, trousers */
const claim: Shot["draw"] = (c) => {
  const f = c.f, OUT = 9, HANG = 22, POP = 46, RIP = 60, UP = 76, MIC = 88;
  const wide = c.k1(POP - 2, POP + 10, ease.inOut), push = c.k1(MIC, c.n, ease.sine), BY = HIPY - 0.66 * 300 * S0 - 22 * S0, bxx = BX + 74 * S0;
  c.cam.z = lerp(lerp(2.7, 3.0, c.k1(0, OUT + 8, ease.sine)) - 0.25 * c.k1(HANG - 2, POP, ease.sine), 1, wide) + 0.16 * push; c.cam.x = lerp(bxx - 540 - 20, 0, wide) + 100 * push; c.cam.y = lerp(BY - 960 - 20 + 90 * c.k1(HANG - 4, HANG + 5), 0, wide) - 130 * push; c.shake(OUT, 5, 8); c.shake(POP, 9, 30); c.shake(RIP, 8, 24); c.shake(RIP + 6, 8, 14);
  const pull = f < POP ? 0.12 * c.k(HANG, HANG + 6) : f < RIP ? lerp(0.12, 1, c.k1(POP, POP + 4, ease.back)) : 1 - c.k(RIP, RIP + 5), ripped = f >= RIP, q = c.k1(RIP, RIP + 7, ease.in), know = c.k(OUT + 5, OUT + 9), shame = c.k(RIP + 10, RIP + 18), sob = f < OUT + 4 ? Math.sin(f * 0.9) : 0;
  c.layer(0.62, (g) => { g.save(); g.translate(540, 100); g.scale(1.3, 1.3); g.translate(-540, 0); HL.stagePlate(g); g.restore(); at(g, 470, 330, 0.84, -0.8, () => HL.flexBanner(g, f < POP ? 0.2 : lerp(0.1, 0.75, c.k(RIP, MIC)), 0.9)); });
  c.layer(0.62, (g) => { paint(g, [[-300, 1468], [1400, 1468], [1400, 1590], [-300, 1590]], "#7a2a4d", { ink: 7, seed: 610, round: 0, sz: 100, hc: "#c2507a" }); });
  c.layer(1, (g) => {
    const micUp = f >= UP + 4, hipB: P = [0, 0], P0: Body = {
      hip: hipB, neck: [pull * 60 + sob * 3, -300 + pull * 74], sh: [14 * pull + sob * 8, 30 * pull], w: 1 - 0.1 * pull, fL: [-86, 432], fR: [88, 432], kL: 1, kR: -1,
      hL: shame > 0 ? [lerp(-230, -40, shame), lerp(-200, 118, shame)] : [lerp(-190, -260, pull), lerp(-20, -240, pull)], bL: 1, handL: shame > 0.5 ? HP.flat : pull > 0.4 ? HP.claw : HP.relax,
      hR: shame > 0 ? [lerp(230, 44, shame), lerp(-160, 112, shame)] : f < OUT + 6 ? [lerp(150, 176, c.k(OUT - 2, OUT + 4)), lerp(-120, -60, c.k(OUT - 2, OUT + 4))] : [lerp(176, 262, pull), lerp(-60, -190, pull)], bR: -1, handR: shame > 0.5 ? HP.flat : pull > 0.4 ? HP.claw : HP.relax,
      head: { r: 14 * pull - 6 * shame, x: 26 * pull, y: 20 * pull }, face: { t: lerp(0.05, 0.42, Math.max(know, pull)) - 0.2 * shame, p: know * 0.6 * (1 - pull) - 0.1 * shame, m: f < OUT + 4 ? { ...VIS.S, s: -0.8, o: 0.25 + 0.2 * Math.abs(sob) } : pull > 0.4 ? { ...VIS.AA, o: 0.9 } : shame > 0.4 ? { ...VIS.S, s: 0.7, w: 1.15 } : ripped ? { ...VIS.O, o: 0.8 } : { ...VIS.X, s: -0.5 }, ll: f < OUT + 4 ? 0.35 : 1 + 0.3 * pull + 0.2 * know, lr: f < OUT + 4 ? 0.35 : 1 + 0.3 * pull + 0.2 * know, ir: 1 - 0.4 * Math.max(pull, know * 0.6), ix: know * 0.6 - 1.2 * shame, iy: know * 0.9 * (1 - shame) * (1 - pull), bl: [0.7 + 0.3 * pull, -0.6], br: [0.7 + 0.3 * pull, -0.6], sweat: shame, tear: f < POP ? 0.4 : 0, red: 0.7 * shame },
      hips: ripped ? (g, J) => boxers(g, J) : undefined,
    };
    const CB = ripped ? shorts : bhauC, JB = joints(CB, P0), bd = badgeAt(JB), W = (p: P): P => [BX + p[0] * S0, HIPY + p[1] * S0];
    // where the passenger is
    const sT = 0.28, grow = c.k1(POP, POP + 4, ease.back), sR = f < POP ? sT : lerp(sT, 1.0, grow), badge = W([bd[0], bd[1] - 22]);
    const tieEnd: P | undefined = f >= HANG && f < RIP ? (f < POP ? [18, -120 + 30 * c.k(HANG, HANG + 6)] : [lerp(18, 128, grow), lerp(-90, 10, grow)]) : undefined;
    const slide = c.k1(POP + 7, RIP - 2, ease.in);
    const MX = 988; brush(g, [[MX, 860], [MX, FLOOR]], 15, { seed: 402, taper: [0, 0] }); paint(g, [[MX - 15, 846], [MX + 15, 846], [MX + 11, 880], [MX - 11, 880]], "#3a2f63", { ink: 5, seed: 403, round: 0.2 }); if (f < UP + 8) at(g, MX, 808, 0.96, 0, () => T.mic(g, 6)); flat(g, ellipse(MX, FLOOR + 4, 70, 14), INK, 1);
    flat(g, ellipse(BX, FLOOR + 6, 230, 26), rgba(INK, 0.3), 1);
    actor(g, (g) => at(g, BX, HIPY, S0, 0, () => { person(g, CB, { ...P0, mid: (g, J) => {
      tie(g, J, 6, tieEnd, sob * 0.4); const b = badgeAt(J), sep = f < OUT ? c.k(2, OUT, ease.in) : 0;
      at(g, b[0], b[1] - 22, 1, f < OUT ? Math.sin(f * 2.4) * 5 * sep : 0, () => T.badge(g, 46, 5, (z) => { const one = (z: G) => headR(z, HL.PRINT, 6); if (f < OUT) { if (sep > 0.02 || f === OUT - 1) FX.separated(z, one, sep * 1.2, f * 0.4, f === OUT - 1); else one(z); } else { flat(z, ellipse(0, 0, 100, 122), "#fff4dc", 1); paint(z, [[-60, 118], [-150, 190], [-190, 300], [190, 300], [150, 190], [60, 118]], "#fff4dc", { ink: 0, seed: 1 }); } }));
      if (ripped) falling(g, J, q);
    } }, JB); }), { drop: [18, 12] });
    /* tiny, then not */
    const R = (x: number, y: number, s: number, r: number, b: Body) => (s < 0.6 ? T.small(g, x, y, s, () => person(g, raghuC, b), r) : at(g, x, y, s, r, () => person(g, raghuC, b)));
    const [px, py] = badge;
    if (f >= OUT && f < HANG) { const e = c.k1(OUT, OUT + 5, ease.back); FX.flaps(g, px, py, 24, 1.1, 5, { part: "back", ink: 2.2 }); g.save(); g.beginPath(); g.rect(px - 300, py - 400, 600, 400 + 20); g.clip(); R(px, py + lerp(110, 26, e), sT, 6 * Math.sin(f * 0.5), { ink: 6.5, noLegs: true, hL: [-190, lerp(-100, -40, e)], hR: [170, -40], bL: 1, bR: -1, handR: HP.flat, face: rag(c, { t: f < OUT + 8 ? 0.3 : -0.5, bend: 1, m: { ...VIS.O, o: 0.35 }, ll: 1.3, lr: 1.3, bl: [1, 0], br: [1, 0], ix: f < OUT + 8 ? 0.6 : -0.7, iy: f < OUT + 8 ? -0.4 : 0.6 }) }); g.restore(); FX.flaps(g, px, py, 24, 1.1, 5, { part: "front", ink: 2.2 }); FX.splash(g, px, py, 210, (f - OUT + 1) / 12, 4); }
    else if (f >= HANG && f < POP) { // both hands on the tie, one shoe still in the print
      const te = W(tieEnd ?? [18, -90]), hx = te[0] + 62, hy = te[1] + 142, sw = Math.sin(f * 0.42) * 7, last = c.k(POP - 8, POP - 1, ease.in), L = (p: P): P => [(p[0] - hx) / sT, (p[1] - hy) / sT]; FX.flaps(g, px, py, 22, 1, 5, { part: "back", ink: 2.2 });
      const ft: P = [lerp(px, px + 26, last), lerp(py + 2, py + 60, last)]; R(hx + sw * 0.3, hy, sT, sw, { ink: 6.5, neck: [6, -286], behind: "R", hL: L([te[0] - 4, te[1] - 4]), hR: L([te[0] + 4, te[1] - 28]), bL: -1, bR: -1, handR: HP.grip, fL: [-70 + Math.sin(f * 0.9) * 90, 400], fR: L(ft), kR: 1, kL: 1, face: rag(c, { t: 0.3, bend: 1, p: -0.2, m: { ...VIS.S, s: -0.3 }, ll: 1.1, lr: 0.6, bl: [0.1, 0.9], br: [0.1, 0.9], cheek: 0.5, ix: 0.7, iy: -0.5 }) }); FX.flaps(g, px, py, 22, 1, 5, { part: "front", ink: 2.2 });
    } else if (f >= POP && f < RIP + 6) { // full weight, all at once: down the tie, into the waistband
      const te = W(f < RIP ? tieEnd ?? [128, 10] : [140, 40]), hx = lerp(te[0] + 190, 740, slide), hy = lerp(te[1] + 250, FLOOR - 190, f < RIP ? slide : 1) + (f >= RIP ? 60 * c.k1(RIP, RIP + 5, ease.in) : 0), hold: P = f < RIP - 6 ? te : W([lerp(128, 118, slide), lerp(20, 34, slide) + (f >= RIP ? 300 * q : 0)]), L = (p: P): P => [(p[0] - hx) / sR, (p[1] - hy) / sR];
      actor(g, () => R(hx, hy, sR, lerp(10, 26, slide), { neck: [-20, -282], behind: "R", hL: L([hold[0] + 4, hold[1] + 4]), hR: L([hold[0] + 26, hold[1] - 26]), bL: 1, bR: -1, handR: HP.grip, fL: [lerp(-60, 40, slide), lerp(400, 250, slide)], fR: [lerp(120, 260, slide), lerp(420, 190, slide)], kL: 1, kR: -1, drag: 0.6, face: rag(c, { t: -0.5, bend: 1, p: -0.3, m: { ...VIS.AA, o: f < RIP ? 0.6 : 1 }, ll: 1.3, lr: 1.3, bl: [1, -0.5], br: [1, -0.5], ix: -0.6, iy: -0.5, hair: -22 }) }), { drop: [18, 12] });
      if (f < POP + 8) { FX.splash(g, px + 40, py + 60, 520, (f - POP + 1) / 10, 6); FX.scraps(g, px, py, f - POP, 8, 26, 3); }
    } else if (f >= RIP + 6) { // on the floor with a handful of trouser; up; takes the mic
      const st = c.k(UP - 2, UP + 8, ease.back), rc = c.k(UP + 1, UP + 7), mc = c.k(UP + 8, UP + 16, ease.back), got = f >= UP + 8, Lm = c.loud("raghu"), x = lerp(740, 790, st), y = lerp(FLOOR - 76, FLOOR - 478, st); flat(g, ellipse(x, FLOOR + 6, 210, 24), rgba(INK, 0.3), 1);
      actor(g, () => R(x, y, 1, lerp(8, 0, st), { neck: [lerp(-30, 6, st) - 8 * Lm, -288], sh: [8 * Lm, 14 * mc], fL: [lerp(-250, -110, st), lerp(56, 474, st)], fR: [lerp(230, 118, st), lerp(60, 474, st)], kL: 1, kR: -1, hL: st < 0.4 ? [-190, -70] : [lerp(-190, -206, mc), lerp(-70, -96 - 60 * Lm, mc)], bL: 1, hR: got ? [lerp(196, 116, mc), lerp(-212, -262, mc)] : [lerp(180, 196, rc), lerp(-30, -212, rc)], bR: rc > 0.25 ? 1 : -1, handR: rc > 0.6 ? HP.grip : HP.relax, absR: rc > 0.02 ? lerp(lerp(150, 0, rc), -46, mc) : undefined, inR: got ? (g) => at(g, 0, -56, 0.98, -6, () => T.mic(g, 6)) : undefined, inL: st < 0.9 ? (g) => paint(g, [[-40, -90], [40, -100], [90, 10], [60, 120], [10, 60], [-30, 140], [-70, 40]], SAFARI, { ink: 6, seed: 620, sc: "#a99ccf", round: 0.3 }) : undefined, drag: Math.sin(f * 0.5) * (1 - st), head: { r: -6 * Lm - 3 * mc, y: -6 * Lm },
        face: rag(c, { t: st < 0.5 ? -0.6 : lerp(-0.2, 0.22, mc), bend: 1, p: -0.08 - 0.14 * Lm, m: st < 0.5 ? { ...VIS.O, o: 0.4 } : { ...VIS.X, s: 0.3 }, bl: [0.2 + 0.3 * Lm, st < 0.5 ? -0.5 : 0.8], br: [0.7 + 0.4 * Lm, st < 0.5 ? -0.5 : 0.35], ll: 1.1 * blink(c, UP, 120), lr: 1.1 * blink(c, UP, 120), ix: st < 0.5 ? -0.7 : 0.15, iy: st < 0.5 ? -0.5 : 0.1, hair: 16 * Lm }) }), { drop: [18, 12] });
      if (f < RIP + 14) for (const s of [-1, 1]) { const pf = clamp((f - RIP - 6) / 8); if (pf < 1) for (let i = 0; i < 3; i++) paint(g, circ(740 + s * (150 + pf * 130 + i * 38), FLOOR - 6 - i * 14, (28 - i * 5) * (1 - pf)), "#efe3f2", { ink: 5, seed: i }); }
    }
    if (f >= RIP && f < RIP + 7) { const p = W([112, 40]); thwack(g, p[0], p[1], 128, (f - RIP) / 3, PAL.gold, 9); for (let i = 0; i < 7; i++) { const a = hash(i) * 6.28; flat(g, [[p[0] + Math.cos(a) * 40 * (f - RIP + 1), p[1] + Math.sin(a) * 34 * (f - RIP + 1)], [p[0] + Math.cos(a) * 40 * (f - RIP + 1) + 16, p[1] + Math.sin(a) * 34 * (f - RIP + 1) + 6], [p[0] + Math.cos(a) * 40 * (f - RIP + 1) + 4, p[1] + Math.sin(a) * 34 * (f - RIP + 1) + 18]], SAFARI); } }
  });
  // the public does what the public does
  c.layer(1.1, (g) => { for (let r = 0; r < 2; r++) for (let i = 0; i < 6 - r; i++) { const id = i + r * 7, u = c.k(RIP + 8 + hash(id) * 12, RIP + 14 + hash(id) * 12, ease.back), x = -40 + i * 220 + r * 110, y = 1700 + r * 110 + Math.sin(c.d * 0.25 + id) * 4; at(g, x, y, 0.8 + r * 0.08, 0, () => backView(g, id + 2, u, { screen: (z) => { z.fillStyle = "#ffb03a"; z.fillRect(-60, -90, 120, 180); flat(z, [[-20, -20], [-2, -24], [2, 40], [-24, 40]], "#f3efe4"); flat(z, circ(-10, -34, 11), "#c98a4a", 1); flat(z, [[14, -14], [34, -14], [38, 40], [12, 40]], "#7a2f9e"); flat(z, circ(24, -28, 12), "#45203f", 1); } })); const fl = (c.f + id * 11) % 23; if (u > 0.95 && fl < 3 && f > RIP + 18) { const fx = x + (70 + 26 * hash(id + 2)) * 0.8, fy = y - 390 + r * 20; flat(g, star(fx, fy, 14, 88 - fl * 22, 8, id), "#ffffff", 0); pool(g, fx, fy, 190, 190, "#fff7d8", 0.7); } } });
};
/* ---------- the call ---------- */
const callScreen = (g: G, w: number, h: number, t: number, live: boolean) => {
  flat(g, [[-w / 2, -h / 2], [w / 2, -h / 2], [w / 2, h / 2], [-w / 2, h / 2]], live ? "#0a2f3f" : "#30409f"); if (!live) for (let i = 0; i < 12; i++) { const a = i * 0.5236 + t * 0.02; flat(g, [[0, -h * 0.16], [Math.cos(a) * h, -h * 0.16 + Math.sin(a) * h], [Math.cos(a + 0.2) * h, -h * 0.16 + Math.sin(a + 0.2) * h]], rgba("#7f8fe8", 0.35)); }
  const L = (s: string, x: number, y: number, z: number, c: string, f = "Baloo") => lettering(g, s, x, y, z, { col: c, edgeW: 0, drop: [0, 0], plate: null, font: f });
  const R = h * 0.17; paint(g, circ(0, -h * 0.17, R, 22), "#ffc23a", { ink: 7, seed: 640 }); g.save(); g.beginPath(); circ(0, -h * 0.17, R * 0.94, 30).forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]))); g.closePath(); g.clip(); at(g, 0, -h * 0.15, R / 175, 0, () => { H.aaiBack(g, {}, 6); H.aai(g, { ll: 0.6, lr: 0.6, paan: 0.9, m: { ...VIS.X, s: -0.5 } }, { ink: 6 }); paint(g, [[-60, 120], [-190, 190], [-200, 300], [200, 300], [190, 190], [60, 120]], "#30409f", { ink: 6, seed: 641 }); }); g.restore();
  L("आई", 0, h * 0.1, h * 0.15, "#fff4dd"); L(live ? "०:०४" : "कॉल आ रही है", 0, h * 0.205, h * 0.05, live ? "#8fd8c8" : "#ffd76a", "Mukta");
};
/* 27 — "आई" is calling */
const ringing: Shot["draw"] = (c) => {
  const up = c.k(0, 5, ease.back), bz = c.f % 8 < 5 ? 1 : 0.15, sh = Math.sin(c.f * 3.1) * 9 * bz; softHall(c, 20); c.cam.z = 1.02 + 0.07 * c.k1(0, c.n, ease.sine);
  c.layer(0.8, (g) => { at(g, 560, 1840, 2.5, 0, () => person(g, raghuC, { hL: [-176, 40], bL: 1, hR: [196, 30], bR: -1, handR: "none", face: rag(c, { t: 0, p: 0.75, bend: 1, m: { ...VIS.X, s: -0.2 }, ll: 0.7, lr: 0.7, iy: 0.9, bl: [0.4, 0.1], br: [0.8, 0] }) })); g.fillStyle = rgba("#2a1040", 0.4); g.fillRect(-300, -300, 1700, 2600); });
  c.layer(1, (g) => { const y = lerp(1900, 960, up); paint(g, tube([[1180, y + 980], [980, y + 640], [700, y + 380]], [330, 290, 200], 0.7), "#7a2f9e", { ink: 9, seed: 645, hc: "#d667c9", sz: 230 }); at(g, 690, y + 400, 3.5, -26, () => hand(g, H.RAGHU.skin, { f: [[-34, 0.1], [-18, 0.05], [-4, 0.05], [12, 0.1]], th: [-56, 0.05], back: false }, { ink: 3.6 })); actor(g, (g) => at(g, 520 + sh, y, 1, -4 + sh * 0.2, () => T.phone(g, 640, 1090, 10, (q) => { callScreen(q, 580, 990, c.f, false); for (const [x, col, r] of [[-150, "#E3261B", 134], [150, "#16a05a", 0]] as [number, string, number][]) { const b = 1 + 0.08 * bz; flat(q, circ(x, 385, 62 * b, 22), col, 1); at(q, x, 385, 1, r, () => brush(q, [[-24, -18], [-14, 14], [20, 26]], 17, { col: "#fff4dd", seed: 5, taper: [0, 0] })); } })), { drop: [26, 18] });
    for (let i = 0; i < 3; i++) for (const s of [-1, 1]) if (bz > 0.5) brush(g, [[520 + s * (380 + i * 46), y - 330 - i * 26], [520 + s * (410 + i * 52), y - 200], [520 + s * (380 + i * 46), y - 70 + i * 26]], 11 - i * 2, { seed: 650 + i, col: "#FF9D16" }); for (let i = 0; i < 4; i++) paint(g, tube([[132 + sh - i * 3, y + 118 + i * 92], [196 + sh - i * 3, y + 104 + i * 92], [250 + sh - i * 3, y + 112 + i * 92]], [76, 74, 58], 0.8), H.RAGHU.skin, { ink: 8.5, seed: 646 + i, sz: 60 }); });
};
/* 28 — Aai is right there, and her hands are empty */
const empty: Shot["draw"] = (c) => {
  const tn = c.k(0, 4), up = c.k(5, 11, ease.back), back = c.k(16, 20), ch = Math.sin(c.d * 0.42); softHall(c); c.cam.z = 1.02 + 0.05 * c.k1(0, c.n, ease.sine);
  c.layer(1, (g) => {
    actor(g, (g) => at(g, 716, 1630, 1.42, 0, () => person(g, aaiC, { hL: [lerp(-60, -196, up), lerp(-60, -300, up)], hR: [lerp(60, 168, up), lerp(-60, -312, up)], bL: up > 0.4 ? -1 : 1, bR: up > 0.4 ? 1 : -1, handL: HP.open, handR: HP.open, flipL: true, flipR: false, rL: -4, rR: 4, head: { r: 3 * up, y: Math.abs(ch) * 3 }, face: { t: -0.24, m: { ...VIS.X, s: -0.6, o: 0.05 * Math.abs(ch) }, paan: 1, ll: 0.66 * blink(c, 14), lr: 0.66 * blink(c, 14), ix: -0.6, bl: [0.5 + 0.4 * up, 0], br: [0.7 + 0.4 * up, 0] } })), { drop: [20, 14] });
    actor(g, (g) => at(g, 232, 1700, 1.66, 0, () => person(g, raghuC, { neck: [6, -286], hL: [-170, 30], bL: 1, hR: [74, -136], bR: -1, rR: 72, handR: HP.grip, inR: (g) => at(g, 0, -52, 1, 0, () => T.phone(g, 118, 200, 5, (q) => callScreen(q, 108, 184, 0, false))), head: { r: 4 - 4 * back }, face: rag(c, { t: lerp(0.1, 0.62, tn) - 0.62 * back, bend: 1, m: { ...VIS.O, o: 0.2 + 0.15 * back }, ll: 1.05 + 0.25 * up, lr: 1.05 + 0.25 * up, ir: 1 - 0.3 * up, ix: lerp(0, 0.9, tn) * (1 - back), iy: 0.2 * back, bl: [0.7, -0.2], br: [1, -0.2] }) })), { drop: [20, 14] });
  });
  fore(c, [40, 400, 760, 1080], 1800);
};
/* 29 — the hall goes away. His own voice. */
const voice: Shot["draw"] = (c) => {
  const f = c.f, n = c.n, q = c.k(0, 6), L = c.loud("raghu_phone"), dread = c.k(20, 34), z = c.k1(0, n, ease.sine); c.cam.z = 1.02 + 0.13 * z; c.cam.y = -30 * z; c.post.vig = 0.32 + 0.16 * q; c.post.sat = 1.04 - 0.16 * q;
  c.layer(0.3, (g) => { const l = g.createLinearGradient(0, 0, 0, 1900); l.addColorStop(0, "#160b22"); l.addColorStop(1, "#2d1746"); g.fillStyle = l; g.fillRect(-300, -300, 1700, 2600); pool(g, 860, 820, 460, 560, "#1b7a78", 0.5); for (let i = 0; i < 7; i++) flat(g, circ(60 + i * 160, 250 + 30 * Math.sin(i), 17), ["#5a4a30", "#5a3350", "#33506a"][i % 3], 1); });
  c.layer(1, (g) => actor(g, (g) => at(g, 470, 2060 + Math.sin(c.d * 0.16) * 3, 2.55, 0, () => person(g, raghuC, { sh: [4, 10], hL: [-170, 40], bL: 1, noR: true, head: { r: 4 + 1.5 * dread, s: 1.02 }, face: rag(c, { t: 0.02, p: 0.06, bend: 1, m: { ...VIS.X, s: -0.5 - 0.3 * dread, o: 0.1 * dread }, ll: (0.92 + 0.3 * dread) * blink(c, 10), lr: (0.92 + 0.3 * dread) * blink(c, 10), ir: 1 - 0.4 * dread, ix: lerp(0.75, 0, dread), iy: 0.05, bl: [0.4 + 0.4 * dread, -0.25 - 0.5 * dread], br: [0.5 + 0.4 * dread, -0.25 - 0.5 * dread], sweat: dread > 0.6 ? 0.8 : 0 }),
    after: (g, J) => { const hx = J.neck[0] + 142, hy = J.neck[1] - 112; paint(g, tube([[J.sR[0], J.sR[1] + 10], [250, -110], [hx + 26, hy + 84]], [80, 86, 60], 0.9), "#7a2f9e", { ink: 6, seed: 660, hc: "#d667c9", sz: 90 }); at(g, hx - 8, hy + 6, 1, 8, () => T.phone(g, 62, 190, 5.4, () => 0)); at(g, hx + 20, hy + 78, 0.86, -8, () => hand(g, H.RAGHU.skin, HP.grip, { ink: 5.4 })); if (L > 0.12) for (let i = 0; i < 3; i++) brush(g, [[hx + 52 + i * 17, hy - 60 - i * 12], [hx + 64 + i * 20, hy - 20], [hx + 52 + i * 17, hy + 20 + i * 12]], (5.5 - i) * (0.4 + L), { seed: 662 + i + (f >> 1), col: "#8fd8c8" }); } })), { drop: [18, 12] }));
  c.layer(1, (g) => { g.save(); g.globalCompositeOperation = "multiply"; const l = g.createLinearGradient(0, 0, 1080, 0); l.addColorStop(0, "#6a4d92"); l.addColorStop(0.6, "#cbb7e0"); l.addColorStop(1, "#d8f0e8"); g.globalAlpha = 0.62 * q; g.fillStyle = l; g.fillRect(-300, -300, 1700, 2600); g.restore(); });
};
/* 30 — cut. The line is still open, and somebody spits. */
const line: Shot["draw"] = (c) => {
  const s = c.hit(2, 9); c.post.vig = 0.4; c.layer(0.4, (g) => { g.fillStyle = "#120819"; g.fillRect(-300, -300, 1700, 2600); pool(g, 540, 930, 640, 800, "#14505a", 0.6); });
  c.layer(1, (g) => { at(g, 540, 940, 1, 0, () => { T.phone(g, 640, 1090, 9, (q) => { callScreen(q, 580, 990, 0, true); for (let i = 0; i < 25; i++) { const x = -240 + i * 20, d = Math.abs(i - 12) / 12, a = 5 + 110 * s * (1 - d) * (0.35 + 0.65 * hash(i + (c.f >> 1) * 7)); flat(q, [[x - 5, 370 - a], [x + 5, 370 - a], [x + 5, 370 + a], [x - 5, 370 + a]], i % 3 ? "#8fd8c8" : "#F52879"); } }); }); });
};
export const PART5: Shot[] = [
  { id: "E01_26", from: 1080, to: 1224, action: "एक ही शॉट: बैज से नन्हा रघु, टाई, दोनों पैर बाहर, पूरा वज़न, भाऊ की पैंट फटे, जनता के मोबाइल, माइक", draw: claim },
  { id: "E01_27", from: 1224, to: 1246, action: "फ़ोन बजे; कॉलर: आई", draw: ringing },
  { id: "E01_28", from: 1246, to: 1270, action: "आई बग़ल में दोनों खाली हाथ दिखाए", draw: empty },
  { id: "E01_29", from: 1270, to: 1332, action: "अचानक सन्नाटा; क्लोज़-अप; फ़ोन पर रघु की अपनी आवाज़", draw: voice },
  { id: "E01_30", from: 1332, to: 1344, action: "कट; लाइन चालू है; पान थूकने की आवाज़", draw: line },
];
void bandaged; void marigold; void curve; void dots; void warmWall; void speedLines; type _C = Ctx; void (0 as unknown as _C);
