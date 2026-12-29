/** Act one: the memorial. The photo bleeds, complains, sneezes; Raghu falls out of it; his mother is not surprised. */
import { type Shot } from "../../core/stage";
import { type G, type P, INK, PAL, at, brush, circ, clamp, ease, ellipse, flat, hash, lerp, paint, rgba, actor, tube, pool } from "../../core/paint";
import { VIS } from "../../cast/face";
import * as H from "../../cast/heads";
import { person, raghuC, aaiC, panditC, BANDH } from "../../cast/body";
import { hand, HP } from "../../cast/hands";
import { act, stand, onHead, floorFor, type Key } from "../../cast/act";
import { marigold, smoke } from "../../props/flowers";
import * as T from "../../props/things";
import * as HL from "../../sets/hall";
import * as FX from "../../fx/portal";
import { impact, thwack, bouncer, room, halo, sign, tag } from "./kit";
export const RF = { burnt: "L" as const, blood: 1 };
const shut = { ll: 0.08, lr: 0.08 };

/* 1 — a memorial. The photo has a nosebleed. */
const memorial: Shot["draw"] = (c) => {
  const run = c.k1(20, 42, ease.inOut), let_ = c.k1(47, 58, ease.in); c.cam.z = 1 + 0.1 * c.k1(0, c.n, ease.sine); c.cam.y = -20 * c.k1(0, c.n, ease.sine);
  room(c, { z: 1.12, blur: 5, dim: 0.16, p: 0.6 }); halo(c, 540, 760, 640, "#ffc56a", 0.5);
  c.layer(1, (g) => {
    at(g, 540, 1500, 1.24, 0, () => { HL.altar(g); HL.offerings(g, c.d * 0.16); });
    smoke(g, [[800, 1370], [830, 1260], [790, 1140], [830, 1010], [800, 880]], 30, c.f * 0.09, "#e9dcf4", 0.6);
    at(g, 540, 800, 1.5, 0, () => {
      const notice = c.k(26, 33) - c.k(44, 50);
      HL.photo(g, "live", { m: { ...VIS.X, s: lerp(0.6, -0.4, c.k(28, 36)) }, iy: 0.95 * notice, ix: 0.1 * notice, bl: [0.35 + 0.5 * notice, 0.1], br: [0.6 + 0.3 * notice, 0.1], ll: 1, lr: 1, blood: 0.25 + 0.75 * c.k1(12, 22) });
      // real blood on a printed face: it runs down the picture and gathers on the frame
      if (run > 0) { const y1 = lerp(26, 276, run); paint(g, tube([[4, 22], [9, lerp(22, y1, 0.4)], [3, lerp(22, y1, 0.75)], [6, y1]], [10, 11, 13, 19], 1), PAL.blood, { ink: 5, seed: 9, sc: "#9c1220", hc: "#ff6a4a", tex: 0.1, boil: 0 }); }
      HL.frameBox(g); HL.nameplate(g, 332); HL.frameGarland(g, Math.sin(c.f * 0.05) * 1.6);
      if (run > 0.93) { const s = c.k1(41, 47), y = 292 + 26 * s + 620 * let_, r = 15 + 6 * s; paint(g, [[6, y - r * 2.3 * (1 - 0.3 * let_)], [6 + r, y], [6, y + r * 1.1], [6 - r, y]], PAL.blood, { ink: 5, seed: 4, sc: "#9c1220", hc: "#ff6a4a", tex: 0.1 }); flat(g, ellipse(1, y - 2, 3.4, 6), "#ffe0d6", 1); }
    });
  });
  sign(c, "रघु की शोकसभा", "आज रात ८ बजे", 2, 58);
};

/* 2 — the priest wipes his glasses, then looks up */
const priest: Shot["draw"] = (c) => {
  const LAND = 13, fall = c.k1(4, LAND, ease.in), wipe = c.k(34, 40) * (1 - c.k(60, 65)), rub = Math.sin(c.f * 0.62) * wipe; c.cam.z = 1.02 + 0.06 * c.k1(0, c.n, ease.sine); c.cam.y = -14;
  room(c, { z: 1.15, blur: 6, dim: 0.16, p: 0.6 }); halo(c, 560, 620, 640, "#ffc56a", 0.45);
  const S = 1.5, X = 500, FL = floorFor(panditC, 1010, S);
  c.layer(0.9, (g) => at(g, 600, 470, 0.98, 0, () => { const look = c.k(72, 78); HL.photo(g, "live", { m: { ...VIS.X, s: 0.4 - 0.6 * look }, ix: -0.2 + 0.9 * look, iy: 0.9 * (1 - look) - 0.3 * look, bl: [0.4 + 0.5 * look, 0.1], br: [0.5 + 0.5 * look, 0.1], blood: 1 }); HL.frameBox(g); HL.frameGarland(g, Math.sin(c.f * 0.05) * 1.4); }));
  c.layer(1, (g) => {
    const incense: Key[] = [
      [0, { x: X, y: FL, s: S, hL: [-34, -120], handL: HP.flat, hR: [150, -210], handR: HP.grip, lean: [4, 0], bend: 4, dir: 0.2, head: { r: 2 }, face: { t: 0.18, p: -0.18, glasses: 1, m: { ...VIS.U, o: 0.1 }, ...shut } }],
      [LAND, { lean: [-10, 26], head: { r: -7, y: 12 }, hR: [176, -190], hL: [-90, -210], handL: HP.open, face: { p: 0.25, m: { ...VIS.O, o: 0.55 }, ll: 1.2, lr: 1.2, bl: [0.9, 0], br: [0.9, 0] } }, 5],
      [24, { lean: [0, 4], head: { r: -2, y: 4 }, hL: [-60, -330], handL: HP.pinch, hR: [170, -120], face: { p: 0.1, m: { ...VIS.X, s: -0.5 }, ll: 0.8, lr: 0.8, bl: [-0.2, 0.6], br: [-0.2, 0.6] } }, 9],
      [34, { hL: [-22, -396], lean: [2, 8], head: { r: 3, y: 6 }, face: { t: 0.05, p: 0.3 } }, 6],
      [62, { hL: [-70, -150], handL: HP.relax, lean: [0, 0], head: { r: 0, y: 0 }, face: { p: 0, m: VIS.X, ll: 1, lr: 1, bl: [0.2, 0], br: [0.2, 0] } }, 8],
      [72, { lean: [-14, 8], bend: -10, head: { r: 7, y: 0 }, hR: [176, -200], face: { t: 0.28, p: -0.75, m: { ...VIS.O, o: 0.42 }, ll: 1.35, lr: 1.35, bl: [1, 0], br: [1, 0], ix: 0.3, iy: -0.7 } }, 8, 0.12]];
    const p = act(c, incense, { seed: 3, blink: c.f > 24 && c.f < 70 }); if (wipe) p.hL = [p.hL![0] + rub * 20, p.hL![1] + Math.abs(rub) * 4];
    p.inR = (q) => at(q, 4, -96, 1.05, -4, () => T.agarbatti(q, c.d * 0.2, 3, 5));
    const red = c.f >= LAND ? 1 - c.k(38, 60, ease.lin) : 0;
    p.after = (q, J) => { onHead(q, panditC, J, p, () => { if (red > 0.02) { const t = p.face?.t ?? 0, x = 40 + t * 18, y = -14 + (p.face?.p ?? 0) * 26, k = 0.4 + 0.6 * red; flat(q, [[x - 24 * k, y - 16 * k], [x - 4, y - 27 * k], [x + 24 * k, y - 14 * k], [x + 21 * k, y + 12 * k], [x + 5, y + 42 * red], [x - 7, y + 15 * k], [x - 25 * k, y + 9 * k]], PAL.blood, 1); flat(q, ellipse(x - 8, y - 10, 5 * k, 4 * k), "#ff9a86", 1); } }); if (wipe > 0.05) { const w = J.wL; at(q, w[0] + 4, w[1] - 60, 0.72, 10 + rub * 8, () => { paint(q, [[-46, -30], [6, -46], [48, -18], [54, 44], [26, 120], [0, 60], [-30, 110], [-52, 30]], "#ff8a2a", { ink: 7, seed: 240, hc: "#ffc23a", round: 0.7 }); }); at(q, w[0], w[1], panditC.hs, J.aL + 6, () => hand(q, H.PANDIT.skin, HP.pinch, { ink: 5.6 })); } };
    actor(g, (q) => stand(q, panditC, p), { drop: [20, 12] });
    if (c.f < LAND) { const y = lerp(700, 985, fall); paint(g, [[582, y - 44], [596, y - 6], [582, y + 14], [568, y - 6]], PAL.blood, { ink: 5, seed: 3, tex: 0 }); } thwack(g, 560, 985, 120, (c.f - LAND) / 5, PAL.blood, 5);
    const tip: P = [X + 262, 1010]; smoke(g, [tip, [tip[0] + 26, 900], [tip[0] - 26, 790], [tip[0] - 60, 700], [660, 590], [620, 520]], 26, c.f * 0.1, "#f4e6ff", 0.55 * c.k(64, 76), 3);
  });
  tag(c, "पंडित जी", "शोकसभा के पुजारी", 250, 1250, 2, 34);
};

/* 3 — the incense goes up the photo's nose; the photo objects */
const talking: Shot["draw"] = (c) => {
  const L = (c.loudAt("raghu", c.F) + c.loudAt("raghu", c.F - 1) + c.loudAt("raghu", c.F + 1)) / 3, z = c.k1(0, c.n, ease.sine), itch = c.k(c.n - 42, c.n - 18, ease.in), tick = Math.sin(c.f * 0.9) * itch; c.cam.z = lerp(1, 1.16, z); c.cam.y = lerp(0, 24, z);
  room(c, { z: 2, blur: 12, dim: 0.22, p: 0.6 }); halo(c, 540, 800, 760, "#ffc56a", 0.4);
  c.layer(1, (g) => {
    at(g, 540, 1640, 1.9, 0, () => HL.altar(g));
    const second = c.k(42, 50);
    at(g, 540, 860, 2.15, tick * 0.7, () => {
      HL.photo(g, "live", { t: lerp(0.12, 0, second) - 0.04 * tick, p: 0.05 - 0.2 * itch, m: c.say("raghu", itch > 0.05 ? { ...VIS.AA, o: 0.75 * itch, s: -0.4 } : { ...VIS.X, s: -0.7 }), ix: lerp(0.75, 0.1, second), iy: lerp(0.8, 0.1, second), bl: [0.1 + 0.45 * L + 0.5 * itch, 0.75 - 1.3 * itch], br: [0 + 0.55 * L + 0.5 * itch, 0.85 - 1.4 * itch], ll: lerp(0.8, 0.12, itch) + 0.15 * L, lr: lerp(0.7, 0.12, itch) + 0.2 * L, cheek: 0.2 + 0.35 * L + 0.4 * itch, blood: 1 });
      HL.frameBox(g, 6); HL.frameGarland(g, tick * 1.5);
    });
    // the priest's own hand, still waving the sticks under the picture
    const sw = Math.sin(c.f * 0.11) * 26 * (1 - itch), hx = 846 + sw, hy = 1500 + Math.abs(sw) * 0.3; at(g, hx - 36, hy - 170, 2.2, -8, () => T.agarbatti(g, c.d * 0.2, 3, 5));
    actor(g, (q) => { paint(q, tube([[1180, 1960], [1040, 1760], [hx + 24, hy + 26]], [170, 150, 112], 0.8), H.PANDIT.skin, { ink: 9, seed: 330, sz: 150 }); at(q, hx, hy + 34, 2.2, -22, () => hand(q, H.PANDIT.skin, HP.grip, { ink: 4.4, flip: true })); }, { drop: [16, 12] });
    const ph = c.f * 0.09, nx = 548, ny = 884; smoke(g, [[hx - 72, hy - 460], [hx + 2, hy - 520], [hx - 80, hy - 570], [hx - 140, 940], [680, 936], [610, 920], [nx, ny]], 44, ph, "#f4e6ff", 0.9, 3); smoke(g, [[hx - 44, hy - 466], [hx + 30, hy - 540], [hx - 50, hy - 590], [hx - 120, 910], [660, 904], [600, 896], [nx + 4, ny]], 24, ph + 1, "#ffffff", 0.8, 6);
  });
  if (itch > 0.3) { c.cam.x += tick * 5; }
};

/* 4 — the sneeze: printing plates part, one frame reversed, and he is through the paper */
const rupture: Shot["draw"] = (c) => {
  const f = c.f, B = 14, part = c.k1(2, B - 1, ease.in), t = c.k1(B, B + 9, ease.back), u = f - B; c.shake(B, 16, 30); c.cam.z = 1.04 + 0.12 * c.k1(B, B + 10, ease.out);
  const wallBack = () => { room(c, { z: 2, blur: 12, dim: 0.22, p: 0.6 }); halo(c, 540, 800, 760, "#ffc56a", 0.4); };
  if (f === B - 1) { c.layer(1, (g) => { g.fillStyle = "#6d4a8c"; g.fillRect(-300, -300, 1700, 2600); g.save(); g.translate(1080, 0); g.scale(-1, 1); at(g, 540, 860, 2.4, 0, () => HL.photo(g, "live", { m: VIS.AA, ...shut })); g.restore(); }); c.post.mono = 1; c.post.slip = 26; return; }
  if (f < B) { wallBack(); c.layer(1, (g) => { at(g, 540, 1640, 1.9, 0, () => HL.altar(g)); at(g, 540, 860, 2.15 + part * 0.2, Math.sin(f * 1.9) * 1.8 * part, () => { FX.separated(g, (q) => HL.photo(q, "live", { p: -0.35 * part, m: { ...VIS.AA, o: 0.75 + 0.5 * part, s: -0.4 }, bl: [0.7, -0.6], br: [0.7, -0.6], ll: 0.1, lr: 0.1, cheek: 0.7 }), part * 1.1, f * 0.3); HL.frameBox(g, 6); HL.frameGarland(g, Math.sin(f * 1.6) * 5 * part); }); }); return; }
  const cx = 540, cy = 880; c.layer(0.6, (g) => impact(g, cx, cy, u < 3 ? "#FFECC6" : "#F52879", u < 3 ? "#F52879" : "#ffb8cf", 3));
  c.layer(1, (g) => {
    at(g, cx, cy, 2.15, -2 + u * 0.12, () => { HL.photo(g, "empty", {}, { clue: 0 }); HL.frameBox(g, 6); });
    const R = 340 * clamp(t, 0.2, 1.12); flat(g, FX.holePath(cx, cy + 40, R, 4, 1.05, 1.2), "#1a0c26", 0.2); FX.flaps(g, cx, cy + 40, R, clamp(t * 1.1, 0, 1.2), 4, { sx: 1.05, sy: 1.2, part: "back", ink: 8 });
    // head and both arms first, reaching for anything
    const s = lerp(0.9, 1.75, t), p = act(c, [[0, { lean: [0, 0], hL: [-150, -300], hR: [150, -300], handR: HP.open, eL: [1, 0.4], eR: [1, 0.4], face: { ...RF, t: 0, m: { ...VIS.AA, o: 1.15 }, ll: 1.3, lr: 1.3, ir: 0.75, bl: [1, 0], br: [1, 0] } }], [B, { hL: [-250, -430], hR: [262, -410], head: { r: -4 } }, 12]], { blink: false });
    at(g, cx, cy + 60 + 340 * s, s, 0, () => { person(g, raghuC, { ...p, noLegs: true, neck: [0, -292], drag: Math.sin(f * 0.8) }); });
    FX.flaps(g, cx, cy + 40, R, clamp(t * 1.1, 0, 1.2), 4, { sx: 1.05, sy: 1.2, part: "front", ink: 8 }); at(g, cx, cy + 60 + 340 * s, s, 0, () => person(g, raghuC, { ...p, armsOnly: true, neck: [0, -292], drag: Math.sin(f * 0.8) }));
    FX.splash(g, cx, cy, 860, u / 15, 2); FX.shards(g, cx, cy, u, 14, 48); FX.scraps(g, cx, cy, u, 12, 36);
    for (let i = 0; i < 9; i++) { const a = hash(i) * 6.28, v = 26 + 30 * hash(i + 3); marigold(g, cx + Math.cos(a) * v * u * 1.2, cy + Math.sin(a) * v * u + 1.1 * u * u, 38 + 30 * hash(i + 6), i, 6, u * 0.2); }
  });
  c.post.slip = 8 * c.hit(B, 7);
};

/* 5 — one wide shot: he hangs from his own frame, drops, becomes full size, stands up */
const alive: Shot["draw"] = (c) => {
  const POP = 32, LAND = 42, f = c.f, X = 590, Y = 1660, S = 1.12; c.shake(LAND, 9, 18); c.cam.z = 1 + 0.05 * c.k1(LAND + 14, c.n, ease.sine); c.cam.x = 20 * c.k1(LAND + 14, c.n, ease.sine);
  room(c, { z: 1, blur: 4, dim: 0.12, p: 0.6 }); halo(c, 590, 900, 700, "#ffc56a", 0.35 * c.k(60, 72));
  const fx = 726, fy = 640, wob = Math.sin(f * 0.62) * 5 * Math.exp(-f * 0.03);
  c.layer(0.9, (g) => {
    at(g, 560, 1130, 0.9, 0, () => { HL.altar(g); HL.offerings(g, c.d * 0.16); });
    at(g, fx, fy, 1.06, wob * 0.5, () => { HL.photo(g, "empty"); HL.frameBox(g); HL.frameGarland(g, wob, 1); });
  });
  c.layer(0.95, (g) => { // the priest gives the miracle some room
    flat(g, ellipse(150, 1600, 170, 22), rgba(INK, 0.25), 1);
    actor(g, (q) => stand(q, panditC, act(c, [
      [0, { x: 176, y: 1590, s: 0.98, hL: [-150, -300], hR: [120, -290], handL: HP.open, handR: HP.open, lean: [-16, 8], bend: -8, dir: 0.6, face: { t: 0.55, p: -0.2, glasses: 1, m: { ...VIS.O, o: 0.6 }, ll: 1.3, lr: 1.3, bl: [1, 0], br: [1, 0] } }],
      [LAND, { x: 140, lean: [-34, 14], bend: -14, hL: [-160, -330], hR: [96, -340], head: { r: -5 } }, 9],
      [74, { lean: [-10, 4], bend: -6, hL: [-30, -200], hR: [26, -190], handL: HP.flat, handR: HP.flat, head: { r: 0 }, face: { m: { ...VIS.X, s: -0.3 } } }, 14]], { seed: 4 })), { drop: [14, 10] });
  });
  c.layer(1, (g) => {
    if (f < POP) { // small as the print, ankles still behind the paper
      const sw = Math.sin(f * 0.34) * 9 * Math.exp(-f * 0.02), last = c.k1(POP - 7, POP, ease.in); FX.flaps(g, fx, fy + 158, 88, 1, 6, { sx: 1.3, sy: 0.7, part: "back" });
      g.save(); g.beginPath(); g.rect(fx - 420, fy + 150, 840, 1200); g.clip(); at(g, fx, fy + 158, 1, sw, () => at(g, 0, 214 + 50 * last, 0.47, 180, () => { const q = act(c, [[0, { hL: [-130, -520], hR: [140, -520], handR: HP.open, lean: [0, 0], face: { ...RF, t: -0.1, m: { ...VIS.AA, o: 0.5 }, ll: 1.35, lr: 1.35, bl: [1, -0.4], br: [1, -0.4] } }], [10, { hL: [-210, -430], hR: [90, -540], face: { t: 0.4 } }, 9], [19, { hL: [-90, -540], hR: [220, -420], face: { t: -0.4 } }, 9]], { blink: false }); person(g, raghuC, { ...q, neck: [0, -292], fL: [-30, 480], fR: [34, 484], air: true, dir: 0.2, drag: Math.sin(f * 0.34) * 0.5 }); })); g.restore();
      FX.flaps(g, fx, fy + 158, 88, 1, 6, { sx: 1.3, sy: 0.7, part: "front" }); FX.scraps(g, fx, fy + 160, f, 7, 13, 9);
    } else if (f < LAND) { // both feet out: full size, and falling
      const t = c.k1(POP, LAND, ease.in), g0 = c.k1(POP, POP + 4, ease.out), s = lerp(0.47, S, g0); actor(g, (q) => at(q, lerp(fx, X, c.k1(POP, LAND, ease.sine)), lerp(fy + 372, Y - 330 * S, t), s, lerp(180, 356, c.k1(POP, LAND)), () => person(q, raghuC, { neck: [0, -270], hL: [-250, -330], hR: [250, -300], handR: HP.open, fL: [-110, 330], fR: [130, 350], air: true, drag: -0.6, face: { ...RF, t: 0.2, m: { ...VIS.AA, o: 1.1 }, ll: 1.35, lr: 1.35, ir: 0.7, bl: [1, 0], br: [1, 0], hair: -20 } })), { drop: [18, 12] });
      if (f < POP + 7) { FX.splash(g, fx, fy + 170, 330, (f - POP + 1) / 9, 6); FX.scraps(g, fx, fy + 170, f - POP, 8, 20, 3); }
    } else {
      flat(g, ellipse(X, Y + 4, 260, 32), rgba(INK, 0.32), 1); const pf = clamp((f - LAND) / 10); if (pf < 1) for (const s of [-1, 1]) for (let i = 0; i < 4; i++) paint(g, circ(X + s * (170 + pf * 170 + i * 40), Y - 14 - i * 15 - pf * 22, (32 - i * 5) * (1 - pf)), "#efe3f2", { ink: 5, seed: i });
      const p = act(c, [
        [LAND, { x: X, y: Y, s: S, hip: [0, 270], lean: [24, 96], bend: 20, hL: [-150, 420], hR: [170, 430], handR: HP.flat, fL: [-120, 0], fR: [118, 0], dir: 0.3, face: { ...RF, t: 0.2, p: 0.5, m: { ...VIS.E, s: -0.6 }, ...shut, hair: 24, cheek: 0.5 }, head: { r: 6, y: 20 }, drag: 0.5 }],
        [52, { hip: [0, 190], lean: [6, 40], bend: 10, hL: [-140, 230], hR: [150, 230], face: { t: 0.5, p: 0, m: { ...VIS.O, o: 0.3 }, ll: 1.2, lr: 1.2, bl: [0.8, -0.3], br: [0.8, -0.3], hair: 0, cheek: 0.1 }, head: { r: -2, y: 0 }, drag: 0 }, 10],
        [62, { hip: [0, 60], lean: [10, 6], bend: 4, hL: [-190, -40], hR: [196, -300], handR: HP.open, fL: [-84, 0], fR: [84, 0], face: { t: 0.55, m: { ...VIS.X, s: 0.4 }, bl: [0.9, -0.2], br: [1, -0.1] } }, 10],
        [79, { hip: [0, 0], lean: [0, -10], bend: -10, tilt: 4, hL: [-228, -470], hR: [232, -462], handR: HP.open, fL: [-70, 0], fR: [70, 0], face: { t: 0.35, p: -0.2, m: { ...VIS.S, s: 1 }, cheek: 0.6, ll: 1.05, lr: 1.05 }, head: { r: -3 } }, 11, 0.16],
        [106, { hL: [-206, -400], hR: [214, -396], lean: [0, 2], face: { t: 0.55, p: 0, m: { ...VIS.X, s: 0.5 }, cheek: 0.2, ix: 0.4 } }, 14]], { who: "raghu", seed: 1 });
      actor(g, (q) => stand(q, raghuC, p), { drop: [22, 16] });
    }
    for (let i = 0; i < 6; i++) bouncer(g, 720 + (hash(i) - 0.5) * 200, 780, (hash(i + 5) - 0.5) * 20 - 4, 6 + 10 * hash(i + 2), 1640 + 80 * hash(i + 7), f * 0.8 + 4 * hash(i), 26 + 12 * hash(i + 1), i + 40);
  });
};

/** Aai's chappal in her fist. */
const chappal = (g: G) => at(g, -4, -52, 1, -6, () => T.chappal(g, 6));
/* 6 — Aai */
const aaiMeet: Shot["draw"] = (c) => {
  const S = 1.62, FL = floorFor(aaiC, 720, S), ch = Math.sin(c.f * 0.3); c.cam.z = 1.01 + 0.05 * c.k1(0, c.n, ease.sine); room(c, { z: 1.5, x: -120, blur: 10, dim: 0.3 }); halo(c, 520, 700, 640, "#ff9fc4", 0.32);
  c.layer(1, (g) => actor(g, (q) => stand(q, aaiC, { ...act(c, [
    [0, { x: 520, y: FL, s: S, hL: [-128, 20], hR: [120, -6], handL: HP.grip, handR: HP.fist, eR: [1, 0.1], lean: [6, 0], tilt: -5, bend: 5, dir: -0.3, head: { r: 2 }, face: { t: -0.22, p: 0.06, m: { ...VIS.X, s: -0.4 }, paan: 1, ll: 0.62, lr: 0.62, bl: [0, 0.2], br: [0.3, 0.1], ix: -0.5 } }],
    [8, { hL: [-196, -300], lean: [-4, 0], head: { r: -4 }, face: { bl: [-0.2, 0.3], br: [0.6, 0] } }, 13],
    [30, { hL: [-190, -320], lean: [-10, 4], head: { r: -6, y: 3 }, face: { p: 0.12, br: [0.8, 0] } }, 10]], { who: "aai", seed: 2 }), inL: chappal, rL: 10 + ch * 1.5 }), { drop: [24, 14] }));
  tag(c, "आई", "रघु की माँ", 740, 1240, 4, 46);
};

/* 7 — "the tattoo on your corpse was wrong" */
const tattoo: Shot["draw"] = (c) => {
  const HIT = 62, f = c.f, rec = f - HIT; c.shake(HIT, 9, 20); c.cam.z = 1.01 + 0.03 * c.k1(0, HIT, ease.sine) + 0.03 * c.hit(HIT, 12);
  room(c, { z: 1.1, x: 40, blur: 5, dim: 0.2, p: 0.6 }); halo(c, 540, 860, 760, "#ffc56a", 0.3);
  const S = 1.24, FR = 1740, FA = 1770;
  c.layer(1, (g) => {
    for (const x of [268, 826]) flat(g, ellipse(x, 1750, 230, 26), rgba(INK, 0.28), 1);
    const r = act(c, [
      [0, { x: 268, y: FR, s: S, hL: [-128, 40], hR: [150, -60], handR: HP.open, lean: [6, 0], dir: 0.5, face: { ...RF, t: 0.6, m: { ...VIS.X, s: 0.4 }, ll: 1.1, lr: 1.1, bl: [0.7, -0.2], br: [0.7, -0.2], ix: 0.6 } }],
      [10, { lean: [0, 6], head: { r: 5 }, face: { m: { ...VIS.X, s: -0.5 }, bl: [0.9, -0.5], br: [0.2, 0.3] } }, 9],
      [22, { hL: [-52, -128], hR: [-6, -176], handR: HP.fist, lean: [8, 14], bend: 8, head: { r: 7, y: 8 }, face: { t: 0.2, p: 0.55, ix: 0.2, iy: 0.8, m: { ...VIS.O, o: 0.16 }, ll: 1, lr: 1 } }, 11],
      [46, { hR: [118, -160], hL: [-60, -60], lean: [2, 2], bend: 0, head: { r: -3, y: 0 }, face: { t: 0.5, p: 0, ix: 0.6, iy: 0, m: { ...VIS.S, s: 0.9 }, bl: [0.8, 0], br: [0.8, 0], cheek: 0.4 } }, 9],
      [HIT, { lean: [-74, 26], hip: [-20, 10], bend: -20, head: { r: -20, x: -16 }, hL: [-200, -80], hR: [120, -150], handR: HP.claw, face: { t: -0.2, m: { ...VIS.E, s: -0.9 }, ...shut, cheek: 0.9, hair: -40, bl: [0.2, -0.9], br: [0.2, -0.9] } }, 4],
      [HIT + 9, { lean: [-10, 12], hip: [0, 6], bend: -4, head: { r: -8, x: 0 }, hR: [80, -470], handR: HP.flat, hL: [-140, 20], face: { t: 0.35, ll: 0.9, lr: 0.35, hair: 0, cheek: 0.4, ix: 0.7, m: { ...VIS.S, s: -0.7 } } }, 11]], { seed: 1 });
    actor(g, (q) => stand(q, raghuC, r), { drop: [18, 14] });
    const a = act(c, [
      [0, { x: 826, y: FA, s: S, hL: [-164, -70], hR: [122, -8], eR: [1, 0.1], handL: HP.grip, handR: HP.fist, lean: [0, 0], tilt: -4, dir: -0.5, face: { t: -0.55, m: { ...VIS.X, s: -0.4 }, paan: 1, ll: 0.62, lr: 0.62, bl: [0.2, 0.1], br: [0, 0.3], ix: -0.6 } }],
      [HIT - 13, { hL: [-150, -480], lean: [26, -4], bend: 12, head: { r: 4 }, rL: 34 }, 10],
      [HIT - 3, { hL: [-318, -330], lean: [-70, 16], bend: -14, hip: [-14, 6], head: { r: -7 }, rL: -30 }, 4],
      [HIT + 7, { hL: [-150, -130], lean: [0, 0], bend: 0, hip: [0, 0], head: { r: -1 }, rL: 0, face: { m: { ...VIS.X, s: -0.2 } } }, 13]], { who: "aai", seed: 2 }); a.inL = chappal;
    actor(g, (q) => stand(q, aaiC, a), { drop: [18, 14] });
    thwack(g, 372, 610, 180, rec / 7, PAL.gold, 3);
    if (rec > 3 && rec < 20) for (let i = 0; i < 3; i++) { const a = rec * 0.35 + i * 2.1; flat(g, circ(236 + Math.cos(a) * 130, 440 + Math.sin(a) * 34, 11), PAL.gold, 1); }
  });
};
export const DRAW1 = { E01_01: memorial, E01_02: priest, E01_03: talking, E01_04: rupture, E01_05: alive, E01_06: aaiMeet, E01_07: tattoo };
void BANDH; void brush; void pool;
