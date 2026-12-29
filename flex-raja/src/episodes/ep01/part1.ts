/** 00–12 s: the memorial. Nostril, priest, talking photo, rupture, the fall, Aai. */
import { type Shot } from "../../core/stage";
import { plate } from "../../core/stage";
import { type G, type P, D, INK, PAL, LT, at, brush, circ, clamp, curve, dab, dots, ease, ellipse, flat, hash, lerp, mix, paint, pool, rgba, actor, tube, withLight, noise1 } from "../../core/paint";
import { VIS } from "../../cast/face";
import * as H from "../../cast/heads";
import { person, raghuC, aaiC, panditC, bodyPt, BANDH } from "../../cast/body";
import { hand, bandaged, HP, mixH } from "../../cast/hands";
import { marigold, smoke } from "../../props/flowers";
import * as T from "../../props/things";
import * as HL from "../../sets/hall";
import { extra } from "../../cast/extras";
import * as FX from "../../fx/portal";
import { blink, rag, headR, impact, thwack, bouncer, warmWall, speedLines, fore } from "./kit";

/* 1 — inside the printed nostril */
const nostril: Shot["draw"] = (c) => {
  const out = c.k1(9, 20, ease.in), z = 1 + out * 2.6, itch = Math.sin(c.d * 1.9) * (c.f > 3 ? 1 : 0.3), sniff = c.hit(9, 7);
  c.shake(9, 8, 12);
  c.layer(0.4, (g) => { // the hall outside, seen through the opening
    warmWall(g, "#ff9d5a", "#d0447a"); pool(g, 300, 560, 420, 420, "#fff0a8", 0.9); pool(g, 800, 900, 380, 420, "#ffd36b", 0.6);
    at(g, 500, 1120, 1.35, 0, () => withLight({ tex: 0.3 }, () => H.pandit(g, { t: 0.1, p: 0.75, ll: 0.7, lr: 0.7, glasses: 1, m: VIS.U }, { ink: 5 }))); g.fillStyle = rgba("#ff9a62", 0.42); g.fillRect(-200, -200, 1500, 2400);
    smoke(g, [[760, 1600], [700, 1260], [560, 1040], [600, 820], [520, 620], [540, 420]], 96, c.d * 0.14, "#fff0ff", 0.85, 2);
  });
  c.layer(1, (g) => {
    const cx = 530, cy = 800, wall = (r: number, seed: number, sx = 1.06, sy = 0.86): P[] => Array.from({ length: 16 }, (_, i) => { const a = (i / 16) * 6.283, k = r * z * (0.92 + 0.14 * hash(seed + i)) * (1 - 0.05 * sniff); return [cx + Math.cos(a) * k * sx + itch * 3, cy + Math.sin(a) * k * sy + (Math.sin(a) > 0 ? 24 : 0)]; });
    const ring = (p: P[], col: string) => { g.fillStyle = col; g.beginPath(); g.rect(-400, -400, 1900, 2800); const q = curve(p, true, 1).reverse(); q.forEach((u, i) => (i ? g.lineTo(u[0], u[1]) : g.moveTo(u[0], u[1]))); g.closePath(); g.fill("evenodd"); };
    ring(wall(400, 3), "#c4503f"); ring(wall(470, 7), "#93304a"); ring(wall(590, 12), "#5c1d44"); ring(wall(760, 17), "#33103a");
    g.save(); g.beginPath(); g.rect(-400, -400, 1900, 2800); curve(wall(400, 3), true, 1).reverse().forEach((u, i) => (i ? g.lineTo(u[0], u[1]) : g.moveTo(u[0], u[1]))); g.closePath(); g.clip("evenodd"); dots(g, [-100, -100, 1180, 2020], [540, 800], [540, 2000], 0.05, 0.5, "#21132E", 20, 24); dots(g, [-100, -100, 1180, 2020], [540, 800], [1300, 100], 0.02, 0.4, "#ff7a5a", 20, 66); for (let i = 0; i < 10; i++) { const a = i * 0.63 + 0.2; dab(g, cx + Math.cos(a) * 560 * z, cy + Math.sin(a) * 480 * z, 210, 46, (a * 180) / Math.PI + 90, "#f0785a", 0.35, i, 24); } g.restore();
    brush(g, wall(400, 3), 13, { closed: true, seed: 5, col: INK });
    for (let i = 0; i < 17; i++) { const a = 0.35 + i * 0.37, q = wall(400, 3)[0]; void q; const r = (430 + 40 * hash(i)) * z, L = (150 + 90 * hash(i + 4)) * z, sw = itch * 0.09 * (1 + hash(i)), x = cx + Math.cos(a) * r * 1.06, y = cy + Math.sin(a) * r * 0.86; brush(g, [[x, y], [x - Math.cos(a + sw + 0.2) * L * 0.55, y - Math.sin(a + sw + 0.2) * L * 0.5], [x - Math.cos(a + sw * 2.4 + 0.55) * L, y - Math.sin(a + sw * 2.4 + 0.55) * L * 0.86]], 17, { seed: i, col: "#1a0c26", taper: [0.02, 0.8] }); }
    // the real drop: it gathers on the lower rim, stretches, lets go
    const s = c.k1(0, 8, ease.out), fall = c.k1(8, 17, ease.in), bx = cx + 40, by = cy + 340 * z; const hang = 54 + 128 * s;
    if (fall <= 0) { paint(g, [[bx - 96, by + 34], [bx - 58, by - 20 - hang * 0.4], [bx - 30, by - hang], [bx + 12, by - hang - 34], [bx + 48, by - hang + 8], [bx + 62, by - 24 - hang * 0.4], [bx + 104, by + 34]], PAL.blood, { ink: 9, seed: 9, sc: "#9c1220", hc: "#ff6a4a", tex: 0.2 }); flat(g, ellipse(bx - 8, by - hang + 8, 13, 19, 12, 0.3), "#ffe0d6", 1); }
    else { const r = lerp(84, 22, fall); paint(g, [[bx + 8, by - hang - 60 - fall * 250], [bx + r * 0.9, by - hang + 10 - fall * 250], [bx + 6, by - hang + r * 1.1 - fall * 250], [bx - r * 0.82, by - hang + 10 - fall * 250]], PAL.blood, { ink: 8, seed: 9, sc: "#9c1220", hc: "#ff6a4a", tex: 0.2 }); flat(g, ellipse(bx - r * 0.2, by - hang - fall * 250, r * 0.16, r * 0.24), "#ffe0d6", 1); }
  });
  c.post.vig = 0.34;
};

/* 2 — the priest cleans his glasses */
const priest: Shot["draw"] = (c) => {
  const land = 7, drop = c.k1(0, land, ease.in), up = c.k(16, 24), wipe = c.d > 15 ? Math.sin(c.f * 1.25) : 0, look = c.k(27, 33);
  c.cam.z = 1.03 + 0.05 * c.k1(0, c.n, ease.lin); c.cam.y = 6;
  c.layer(0.55, (g) => { HL.hallPlate(g); });
  c.layer(0.8, (g) => { at(g, 690, 590, 1.16, 0, () => { HL.photo(g, "live", { blood: c.f < 3 ? 1 : 0.55 + 0.45 * c.k(8, 30), iy: look > 0 || c.d > 8 ? 0.7 : 0, ix: -0.3, m: c.say("raghu", { ...VIS.X, s: 0.3 }), bl: [0.4, 0.3], br: [0.1, 0.5], ll: 0.8, lr: 0.8 }); HL.frameBox(g); HL.nameplate(g, 306); HL.frameGarland(g, Math.sin(c.d * 0.12) * 2); }); at(g, 540, 940, 1.05, 0, () => { HL.altar(g); HL.offerings(g, c.d * 0.2); }); smoke(g, [[866, 850], [900, 760], [820, 700], [790, 660], [712, 640]], 26, c.d * 0.12); HL.hallTop(g, c.F / 24); });
  c.layer(1, (g) => {
    const back = c.f < land + 3, turn = c.k1(land + 3, land + 7, ease.out), wet = c.d >= land, fl = c.hit(land, 9), specs = up < 0.5, hx = lerp(0, -8, up), P0: P = [372, 1690 + Math.sin(c.d * 0.25) * 3 + fl * 20];
    if (c.f < land) { const x = lerp(692, 452, drop), y = lerp(640, 880, drop); paint(g, [[x, y - 34], [x + 12, y - 6], [x, y + 12], [x - 12, y - 6]], PAL.blood, { ink: 4, seed: 3, tex: 0 }); }
    thwack(g, 400, 860, 330, (c.f - land) / 5, PAL.blood, 5);
    // glasses off, in the hands, rubbed with the end of his cloth
    actor(g, (g) => at(g, P0[0], P0[1], 1.86, 0, () => {
      const y = lerp(60, -112, up), hold: P = [lerp(-20, 34, up) + wipe * 5, y];
      person(g, panditC, { neck: [0, -262 + fl * 14], head: back ? null : { r: -4 + fl * 9 + look * -5, y: fl * 10 }, mid: back ? (g, J) => at(g, J.neck[0] - 4, J.neck[1] + panditC.headY + 4 + fl * 14, panditC.headS, -3 + fl * 10, () => H.panditBack(g, 6.5)) : undefined, hL: [hold[0] - 124, hold[1] + 44], hR: [hold[0] + 128 + wipe * 14, hold[1] + 46], handL: HP.pinch, handR: HP.pinch, bL: 1, bR: -1, absL: up > 0.02 ? lerp(120, 48, Math.min(1, up * 2)) : undefined, absR: up > 0.02 ? lerp(-120, -46, Math.min(1, up * 2)) + wipe * 5 : undefined,
        face: { t: lerp(lerp(-0.95, 0.12, turn), -0.05, up) + look * 0.42, p: fl * 0.3 + up * 0.4 - look * 0.95, glasses: specs ? 1 : 0, m: fl > 0.1 ? VIS.O : look > 0 ? { ...VIS.O, o: 0.5 } : { ...VIS.X, s: -0.4 }, ll: fl > 0.3 ? 0.1 : specs ? 1 : 0.5 + look * 0.8, lr: fl > 0.3 ? 0.1 : specs ? 1 : 0.42 + look * 0.9, bl: [fl + look * 0.9, specs ? 0 : -0.3], br: [fl + look, specs ? 0 : -0.3], ix: look * 0.4, iy: -look * 0.8 },
        after: (g) => {
          if (back) return; if (specs) { if (wet) { const b: P = [34, -392]; flat(g, [[b[0] - 24, b[1] - 16], [b[0] - 4, b[1] - 27], [b[0] + 22, b[1] - 14], [b[0] + 20, b[1] + 10], [b[0] + 4, b[1] + 40], [b[0] - 6, b[1] + 14], [b[0] - 24, b[1] + 8]], PAL.blood, 1); } }
          else { at(g, hold[0], hold[1] - 26, 1.18, wipe * 4, () => { for (const s of [-1, 1]) { const E = ellipse(s * 38, 0, 33, 32, 18); flat(g, E, rgba("#bfeaff", 0.7), 1); flat(g, [[s * 38 - 18, -8], [s * 38 + 2, -24], [s * 38 + 8, -20], [s * 38 - 12, -2]], "#ffffff", 0.5); if (s > 0) flat(g, ellipse(38, 2, 20 * (1 - c.k(17, 31)), 16 * (1 - c.k(17, 31))), PAL.blood, 1); brush(g, E, 8, { closed: true, seed: 218, col: "#5a2f1a" }); } brush(g, [[-6, -4], [0, -10], [6, -4]], 7, { col: "#5a2f1a", seed: 219 }); });
            const q: P = [hold[0] + 62 + wipe * 15, hold[1] - 6 + Math.abs(wipe) * 5]; paint(g, [[q[0] - 22, q[1] - 18], [q[0] + 10, q[1] - 26], [q[0] + 34, q[1] + 6], [q[0] + 62, q[1] + 70], [q[0] + 40, q[1] + 124], [q[0] + 14, q[1] + 60], [q[0] - 16, q[1] + 16]], "#ff8a2a", { ink: 6, seed: 240, hc: "#ffc23a", round: 0.7 }); }
        },
      });
      void hx;
    }), { drop: [20, 12] });
  });
};

/* 3 — the photo complains; the smoke leads the eye to its mouth */
const talking: Shot["draw"] = (c) => {
  const L = c.loud("raghu"), z = c.k1(0, c.n, ease.sine); c.cam.z = lerp(1.0, 1.24, z); c.cam.y = lerp(0, 40, z);
  const tw = Math.sin(c.d * 1.3), gag = c.k(20, 24) * (1 - c.k(30, 34));
  c.layer(0.7, (g) => { g.save(); g.translate(540, 800); g.scale(2.15, 2.15); g.translate(-540, -700); HL.hallPlate(g); g.restore(); });
  c.layer(1, (g) => {
    at(g, 540, 1560, 1.9, 0, () => HL.altar(g));
    at(g, 540, 900, 2.3, tw * 0.25, () => {
      HL.photo(g, "live", { t: -0.12, p: 0.05, m: c.say("raghu", { ...VIS.X, s: -0.6 }), ix: 0.75, iy: 0.75 - gag * 0.4, ir: 0.92, bl: [0.2 + L * 0.5, 0.75], br: [-0.1 + L * 0.7, 0.9], ll: 0.86 * blink(c, 16), lr: (0.66 + 0.2 * L) * blink(c, 16), cheek: 0.25 + 0.3 * L, blood: 1 });
      HL.frameBox(g, 6); HL.frameGarland(g, tw * 1.5);
    });
    // three sticks, right under his nose: the smoke threads up into the nostril
    at(g, 800, 1560, 2.6, 8 - 2 * L, () => T.agarbatti(g, c.d * 0.2, 3, 5));
    const ph = c.d * 0.16, nx = 566, ny = 962; smoke(g, [[806, 1226], [862, 1156], [812, 1088], [742, 1096], [700, 1048], [634, 1034], [592, 1000], [nx, ny]], 46, ph, "#f4e6ff", 0.9, 3); smoke(g, [[852, 1214], [906, 1120], [856, 1044], [782, 1040], [736, 994], [662, 1000], [612, 978], [nx + 6, ny + 2]], 26, ph + 1, "#ffffff", 0.8, 6);
  });
  if (c.f > c.n - 6) { c.shake(c.n - 6, 9, 16); }
};

/* 4 — rupture: plates part, one reversed frame, ink, paper */
const rupture: Shot["draw"] = (c) => {
  const f = c.f, part = c.k1(0, 8, ease.in), burstT = f - 9; c.shake(9, 14, 34); c.cam.z = 1.05 + 0.18 * c.k1(8, 13, ease.out);
  if (f === 8) { // the frame printed in the wrong direction
    c.layer(1, (g) => { g.fillStyle = "#6d4a8c"; g.fillRect(-300, -300, 1700, 2600); at(g, 540, 1560, 1.9, 0, () => HL.altar(g)); g.save(); g.translate(1080, 0); g.scale(-1, 1); at(g, 540, 900, 2.5, 0, () => { HL.photo(g, "live", { m: VIS.AA, ll: 1.3, lr: 1.3 }); }); g.restore(); }); c.post.mono = 1; c.post.slip = 26; return;
  }
  if (f < 8) { c.layer(0.7, (g) => { g.save(); g.translate(540, 800); g.scale(2.15, 2.15); g.translate(-540, -700); HL.hallPlate(g); g.restore(); }); c.layer(1, (g) => at(g, 540, 1560, 1.9, 0, () => HL.altar(g))); c.layer(1, (g) => at(g, 540, 900, 2.3 + part * 0.24, Math.sin(f * 2.4) * 2.2 * part, () => { FX.separated(g, (q) => HL.photo(q, "live", { blood: 1, m: { ...VIS.AA, o: 0.5 + part * 0.6 }, bl: [1, 0.3], br: [1, 0.3], ll: 1.35, lr: 1.35, ir: 0.75, cheek: part * 0.4 }), part * 1.25, f * 0.35); HL.frameBox(g, 6); HL.frameGarland(g, Math.sin(f * 2) * 6 * part); })); c.layer(1, (g) => { at(g, 800, 1560, 2.6, 8 + Math.sin(f * 2.4) * 5 * part, () => T.agarbatti(g, c.d * 0.2, 3, 5)); smoke(g, [[806, 1226], [862, 1156], [812, 1088], [830, 1000], [790, 900]], 40 * (1 - part * 0.6), c.d * 0.16, "#f4e6ff", 0.8, 3); }); return; }
  const t = c.k1(9, 15, ease.back), cx = 540, cy = 880;
  c.layer(0.6, (g) => { impact(g, cx, cy, "#F52879", "#FFECC6", 3 + (f >> 1)); });
  c.layer(1, (g) => {
    at(g, cx, cy, 2.24, -3 + burstT * 0.3, () => { HL.photo(g, "empty", {}, { clue: 0 }); HL.frameBox(g, 6); });
    const hole = FX.holePath(cx, cy + 40, 330 * clamp(t, 0.2, 1.15), 4, 1.05, 1.2); flat(g, hole, "#1a0c26", 0.2); FX.flaps(g, cx, cy + 40, 335 * clamp(t, 0.2, 1.1), clamp(t * 1.1, 0, 1.2), 4, { sx: 1.05, sy: 1.2, part: "back", ink: 8 });
    // he comes at the lens: fist first, then the face
    at(g, cx - 10, cy + 70, lerp(0.7, 1.95, t), Math.sin(f) * 3, () => { paint(g, [[-150, 420], [-190, 250], [-90, 150], [90, 150], [190, 250], [150, 420]], "#7a2f9e", { ink: 9, seed: 5, hc: "#d667c9" }); headR(g, { t: 0.08, p: 0.1, burnt: "L", blood: 1, m: { ...VIS.AA, o: 1.25 }, bl: [1, -0.2], br: [0.9, 0.3], ll: 1.35, lr: 1.35, ir: 0.7, hair: Math.sin(f * 1.7) * 16, cheek: 0.2, smoke: 1 }, 6); });
    FX.flaps(g, cx, cy + 40, 335 * clamp(t, 0.2, 1.1), clamp(t * 1.1, 0, 1.2), 4, { sx: 1.05, sy: 1.2, part: "front", ink: 8 });
    const p = c.k1(10, 16, ease.out); const fx = lerp(330, 170, p), fy = lerp(1080, 1210, p), s = lerp(1.2, 3.5, p);
    paint(g, tube([[430, 1560], [lerp(360, 300, p), lerp(1460, 1440, p)], [fx + 60, fy + 70]], [150, 190, 230 * p + 60], 0.8), "#7a2f9e", { ink: 9, seed: 6, hc: "#d667c9", sz: 170 }); at(g, fx + 30, fy + 60, s * 1.15, -24 + p * 8, () => bandaged(g, { ink: 6, tail: Math.sin(f * 1.3) }));
    const p2 = c.k1(12, 18, ease.out); paint(g, tube([[700, 1400], [lerp(740, 890, p2), 1360], [lerp(760, 950, p2), lerp(1240, 960, p2)]], [130, 150, 150], 0.8), "#7a2f9e", { ink: 9, seed: 7, hc: "#d667c9", sz: 130 }); at(g, lerp(760, 952, p2), lerp(1240, 955, p2), lerp(1, 2.3, p2), 16, () => hand(g, H.RAGHU.skin, HP.claw, { ink: 6, flip: true }));
    FX.splash(g, cx, cy, 900, burstT / 13, 2); FX.shards(g, cx, cy, burstT, 20, 62); FX.scraps(g, cx, cy, burstT, 14, 46);
    for (let i = 0; i < 11; i++) { const a = hash(i) * 6.28, v = 34 + 40 * hash(i + 3); marigold(g, cx + Math.cos(a) * v * burstT * 1.2, cy + Math.sin(a) * v * burstT + 1.4 * burstT * burstT, 38 + 34 * hash(i + 6), i, 6, burstT * 0.3); }
  });
  c.post.slip = 9 * c.hit(9, 8);
};

/* 5 — marigolds ricochet across the floor; a head arrives */
const floorShot: Shot["draw"] = (c) => {
  const hit = 6, t = c.k1(1, hit, ease.in), rec = c.f - hit, sq = c.f < hit ? 0 : Math.exp(-rec * 0.5) * Math.cos(rec * 1.4); c.shake(hit, 10, 26);
  c.layer(0.4, (g) => { warmWall(g, "#3a2160", "#7d3f86"); g.save(); g.translate(540, 560); g.scale(1.7, 1.7); g.translate(-540, -1130); at(g, 540, 1130, 1, 0, () => HL.altar(g)); g.restore(); });
  c.layer(0.8, (g) => { HL.lowFloor(g, 910); });
  c.layer(1, (g) => {
    const fl = 1290, y = lerp(-520, 905, t) + (c.f >= hit ? -Math.max(0, Math.sin(Math.min(rec, 6) / 6 * Math.PI)) * 46 : 0);
    for (let i = 0; i < 7; i++) bouncer(g, 540 + (i - 3) * 60, 200 + 60 * hash(i), (i - 3) * 17 + 6, 22 + 20 * hash(i + 4), 1050 + 60 * hash(i + 2), c.f + 2, 34 + 12 * hash(i), i + 2);
    flat(g, ellipse(520, fl - 6, 330 * t, 52 * t), rgba(INK, 0.35), 1);
    actor(g, (g) => { g.save(); g.translate(520, fl); g.scale(1 + sq * 0.2, 1 - sq * 0.24); g.translate(-520, -fl); at(g, 520, y, 2.0, 180 + Math.sin(c.d * 0.7) * 1.5, () => { paint(g, [[-70, 130], [-250, 210], [-330, 800], [330, 800], [250, 210], [70, 130]], "#7a2f9e", { ink: 7, seed: 8, hc: "#d667c9" }); for (let i = 0; i < 4; i++) marigold(g, 190 - i * 66, 262 + i * 74, 36, i + 4, 5); for (const s of [-1, 1]) { const el = c.f < hit ? 0 : 1, sp = lerp(-40, 0, el), hx = s * lerp(300, 214, el), hy = lerp(210, -66, el); if (s < 0) at(g, hx, hy, 0.95, s * -8, () => bandaged(g, { ink: 6 })); else at(g, hx, hy, 0.95, s * -10, () => hand(g, H.RAGHU.skin, HP.open, { ink: 6, flip: true })); paint(g, tube([[s * 176, 262], [s * (272 + sp), 176], [hx, hy + 6]], [104, 88, 62], 0.8), BANDH, { ink: 6.5, seed: 12 + s, sz: 100, hc: "#d667c9" }); if (el) paint(g, [[hx - 36, hy + 2], [hx + 36, hy + 2], [hx + 38, hy + 22], [hx - 38, hy + 22]], PAL.gold, { ink: 5, seed: 14 + s, round: 0 }); }
      headR(g, { t: 0.1, p: -0.1, burnt: "L", blood: c.f < hit ? 0.6 : 1, m: c.f < hit ? VIS.AA : { ...VIS.S, s: -0.9, tb: 1 }, ll: c.f < hit ? 1.3 : rec < 9 ? 0.05 : 1.1, lr: c.f < hit ? 1.3 : rec < 7 ? 0.05 : 0.8, bl: [0.6, -0.9], br: [0.5, -0.9], cheek: 0.5, ix: rec > 8 ? 0.6 : 0, hair: 0 }, 6); }); g.restore(); }, { drop: [22, 10] });
    if (c.f >= hit) for (let i = 0; i < 6; i++) bouncer(g, 540, 700, [-46, 44, -24, 62, 20, -66][i], -34 - 20 * hash(i), 1420 + 70 * hash(i + 9), Math.max(0, c.f - hit + 1), 58 + 26 * hash(i + 3), i + 20);
    if (c.f < hit) for (let i = 0; i < 13; i++) { const x = 60 + i * 80 + 30 * hash(i), l = 300 + 420 * hash(i + 5), y0 = -100 + ((hash(i + 9) * 900 + c.f * 260) % 1000); flat(g, [[x, y0], [x + 5, y0 + l * 0.5], [x + 2, y0 + l], [x - 4, y0 + l * 0.5]], "#fff6e2", 0.3); }
    if (rec > 8) { const b = clamp((rec - 8) / 3); marigold(g, lerp(900, 505, b), lerp(700, 1080, b) - (rec > 11 ? (rec - 11) * 26 : 0), 44, 31, 6, rec * 0.4); }
  });
};

/* 6 — both feet out: full size at once. Behind him his place in the photo is empty. */
const alive: Shot["draw"] = (c) => {
  const POP = 9, f = c.f, big = f >= POP, land = POP + 5, st = c.k(land + 2, land + 9, ease.back), L = c.loud("raghu"); c.shake(land, 9, 20);
  const push = c.k1(land, c.n, ease.sine); c.cam.z = 1 + 0.05 * push;
  c.layer(0.6, (g) => HL.hallPlate(g));
  c.layer(0.85, (g) => {
    at(g, 716, 640, 1.06, -4 + Math.sin(f * 0.9) * 3 * Math.exp(-Math.max(0, f - POP) * 0.16), () => {
      HL.photo(g, "empty"); HL.frameBox(g); HL.frameGarland(g, Math.sin(f * 0.5) * 7 * Math.exp(-f * 0.04), 1);
    });
    at(g, 540, 1010, 1, 0, () => { HL.altar(g); HL.offerings(g, c.d * 0.2); });
    if (!big) at(g, 716, 640, 1.06, -4 + Math.sin(f * 0.9) * 3, () => { // small as the print, ankles still behind the paper
        FX.flaps(g, 0, 150, 84, 1, 6, { sx: 1.3, sy: 0.7, part: "back" }); at(g, Math.sin(f * 1.4) * 9, 408, 0.46, 180 + Math.sin(f * 1.4) * 9, () => person(g, raghuC, { hip: [0, 0], fL: [-30, 480], fR: [34, 484], hL: [-190, -420], hR: [190, -440], handR: HP.claw, bL: -1, bR: 1, face: rag(c, { t: 0.1, m: VIS.AA, ll: 1.3, lr: 1.3, bl: [1, 0], br: [1, 0] }), drag: Math.sin(f) })); FX.flaps(g, 0, 150, 84, 1, 6, { sx: 1.3, sy: 0.7, part: "front" });
    });
  });
  c.layer(0.92, (g) => { HL.hallTop(g, c.F / 24); const bk = c.k(POP - 4, POP + 5, ease.back), tr = Math.sin(c.f * 1.9) * 3 * bk; flat(g, ellipse(138, 1660, 150, 24), rgba(INK, 0.28), 1); at(g, lerp(176, 138, bk), 1244, 0.86, -5 * bk, () => person(g, panditC, { neck: [-14 * bk, -268], hL: [lerp(-150, -196, bk) + tr, lerp(-40, -470, bk)], hR: [lerp(120, 168, bk) + tr, lerp(-30, -440, bk)], bL: bk > 0.4 ? -1 : 1, bR: bk > 0.4 ? 1 : -1, handL: HP.open, handR: HP.open, flipL: true, face: { t: 0.5, m: { ...VIS.O, o: 0.7 }, glasses: 1, ll: 1.2, lr: 1.2, bl: [1, 0], br: [1, 0], ix: 0.5 } })); at(g, 965, 1330, 0.86, 3, () => extra(g, 11, { t: -0.6, m: VIS.O, ll: 1.35, lr: 1.35, bl: [1, 0], br: [1, 0] }, { kind: 4, sit: true })); });
  c.layer(1, (g) => {
    FX.scraps(g, 716, 780, f, 12, 22, 9);
    if (big) {
      const drop = c.k1(POP, land, ease.in), sq = f < land ? -0.12 : 0.24 * Math.exp(-(f - land) * 0.35) * Math.cos((f - land) * 0.9), crouch = 1 - st, sw = Math.sin(c.d * 0.33) * 6;
      const x = lerp(600, 356, drop), y = lerp(760, 1190, drop) + crouch * 120 * (f >= land ? 1 : 0), foot = 1640;
      if (f >= land) { flat(g, ellipse(356, foot + 34, 330, 44), rgba(INK, 0.32), 1); const pf = clamp((f - land) / 9); if (pf < 1) for (const s of [-1, 1]) for (let i = 0; i < 4; i++) paint(g, circ(356 + s * (190 + pf * 170 + i * 42), foot + 16 - i * 16 - pf * 26, (34 - i * 5) * (1 - pf)), "#efe3f2", { ink: 5, seed: i }); }
      actor(g, (g) => { g.save(); g.translate(x, foot); g.scale(1 + sq, 1 - sq); g.translate(-x, -foot); at(g, x, y, 1.02, f < land ? lerp(150, 0, drop) : 0, () => {
        const h = L * 14; person(g, raghuC, { hip: [0, 0], neck: [sw, -286 + crouch * 40], w: 0.96, fL: f < land ? [-90, 380] : [-128, (foot - y) / 1.02 - 6], fR: f < land ? [120, 420] : [132, (foot - y) / 1.02 - 6], kL: 1, kR: -1, hL: [lerp(-210, -196, st) + sw, lerp(60, -512, st) - h], hR: [lerp(200, 26, st) + sw, lerp(80, -196, st) - h * 0.6], rR: -30 * st, bL: st > 0.4 ? -1 : 1, bR: -1, handR: mixH(HP.claw, HP.back, st), drag: Math.sin(c.d * 0.5) * Math.exp(-Math.max(0, f - land) * 0.08), sh: [L * 10, L * 10],
          face: rag(c, { t: 0.42, p: -0.05 - L * 0.1, m: { ...VIS.E, s: 0.6 }, bl: [0.7 + L * 0.4, -0.2], br: [0.9 + L * 0.3, -0.1], ll: 1.18 * blink(c, 40), lr: 1.18 * blink(c, 40), ix: 0.5, cheek: 0.25, hair: Math.sin(f * 0.8) * 26 * Math.exp(-Math.max(0, f - land) * 0.16), smoke: 1 }), head: { r: sw * 0.4 } }); }); g.restore(); }, { drop: [22, 16] });
    }
    for (let i = 0; i < 9; i++) { const q = f * 1.0 + 6 * hash(i); bouncer(g, 640 + (hash(i) - 0.5) * 300, 780, (hash(i + 5) - 0.5) * 24, 6 + 12 * hash(i + 2), 1640 + 90 * hash(i + 7), q, 26 + 12 * hash(i + 1), i + 40); }
  });
};

/* 7 — Aai, unmoved, loading the chappal */
const aaiClose: Shot["draw"] = (c) => {
  const up = c.k(0, 9, ease.back), L = c.loud("aai"), ch = Math.sin(c.d * 0.42); c.cam.z = 1.02 + 0.07 * c.k1(0, c.n, ease.sine);
  c.layer(0.4, (g) => { warmWall(g, "#4a2570", "#a34a80", 4); HL.grille(g, 60, 160, 980, 1000, -0.1, "#ffcf8a", 0.2, 8); });
  c.layer(0.6, (g) => { at(g, 940, 1180, 0.9, 4, () => extra(g, 3, { t: -0.7, m: VIS.O, ll: 1.3, lr: 1.3, bl: [1, -0.3], br: [1, -0.3] }, { kind: 1, long: true })); g.fillStyle = rgba("#4a2570", 0.35); g.fillRect(-200, -200, 1500, 2400); });
  c.layer(1, (g) => actor(g, (g) => at(g, 610, 1770 + Math.sin(c.d * 0.2) * 3, 2.2, 0, () => {
    const sway = Math.sin(c.d * 0.6) * 3; person(g, aaiC, { hR: [150, -60], bR: -1, handR: HP.fist, hL: [lerp(-120, -190, up), lerp(-60, -400, up) + L * 6], bL: -1, handL: HP.grip, rL: 14 - sway, sh: [10 * up, 0], inL: (g) => at(g, -4, -52, 1, -6, () => T.chappal(g, 6)), head: { r: -3 + 4 * L, x: 8 },
      face: { t: -0.24, p: 0.08, m: c.say("aai", { ...VIS.X, s: -0.5 }), paan: 0.95 + 0.12 * ch, ll: 0.62 * blink(c, 6, 36), lr: 0.62 * blink(c, 6, 36), bl: [-0.25 + 0.3 * L, 0.3], br: [0.35 + 0.5 * L, 0.05], ix: -0.55, iy: 0.1 } });
  }), { drop: [24, 14] }));
};

/* 8 — "the tattoo on your corpse was wrong" */
const tattoo: Shot["draw"] = (c) => {
  const HIT = 37, f = c.f, L = c.loud("aai"), chk = c.k(4, 13), wind = c.k(26, 32), sm = c.k1(32, HIT, ease.in), rec = f - HIT, hit = c.hit(HIT, 12); c.shake(HIT, 9, 26); c.cam.z = 1.02 + 0.05 * hit;
  const jig = rec >= 0 ? Math.sin(rec * 1.3) * Math.exp(-rec * 0.22) : 0;
  c.layer(0.6, (g) => HL.hallPlate(g)); c.layer(0.8, (g) => { at(g, 800, 560, 0.9, -5, () => { HL.photo(g, "empty"); HL.frameBox(g); HL.frameGarland(g, 0, 1); }); HL.hallTop(g, c.F / 24); });
  c.layer(1, (g) => {
    actor(g, (g) => at(g, 300, 1450, 1.42, -jig * 5, () => person(g, raghuC, { neck: [-10 - jig * 30, -282], w: 0.86, sh: [18 * chk, 0], hL: [-150, -20], bL: 1, hR: [lerp(150, 40, chk), lerp(-40, -190, chk)], bR: -1, handR: HP.point, rR: -20 * chk,
      face: rag(c, { t: lerp(0.6, -0.1, chk) + 0.55 * c.k(20, 25) - jig * 0.5, p: 0.5 * chk * (1 - c.k(20, 25)), m: rec >= 0 ? { ...VIS.E, s: -0.9 } : { ...VIS.O, o: 0.3 }, bl: [0.5 + chk * 0.4, -0.7], br: [0.6 + chk * 0.4, -0.5], ll: rec >= 0 && rec < 8 ? 0.05 : 1.1 * blink(c, 16), lr: rec >= 0 && rec < 8 ? 0.05 : 1.1 * blink(c, 16), ix: chk > 0.5 && f < 20 ? -0.2 : 0.7, iy: chk > 0.5 && f < 20 ? 0.8 : 0, hair: jig * 60, cheek: rec >= 0 ? 0.7 * hit : 0 }), head: { r: -jig * 16, x: -jig * 34 } })), { drop: [18, 14] });
    actor(g, (g) => at(g, 800, 1540, 1.5, 0, () => { const hx = lerp(lerp(-222, -172, wind), -250, sm), hy = lerp(lerp(-205, -486, wind), -330, sm); person(g, aaiC, { neck: [-30 * sm, -250], hR: [130, -40], bR: -1, handR: HP.fist, hL: [f < 26 ? lerp(-190, -222, c.k(0, 5)) : hx * (rec > 3 ? lerp(1, 0.7, c.k(HIT + 3, HIT + 9)) : 1), f < 26 ? -205 - L * 16 : hy], bL: f < 28 ? 1 : -1, handL: HP.grip, absL: lerp(lerp(-58 + 8 * L, 26, wind), -64, sm), inL: (g) => at(g, 0, -52, 1, -6, () => T.chappal(g, 6)), head: { r: -5 + 3 * L - 6 * sm }, face: { t: -0.55, m: c.say("aai", { ...VIS.X, s: -0.4 }), paan: 0.95, ll: 0.6 * blink(c, 22), lr: 0.6 * blink(c, 22), bl: [0.3 + 0.5 * L, 0.1], br: [-0.1, 0.35 + 0.6 * wind], ix: -0.7 } }); }), { drop: [18, 14] });
    thwack(g, 372, 905, 190, rec / 7, PAL.gold, 3);
    if (sm > 0 && sm < 1) speedLines(g, 372, 905, 16, rgba("#fff6e2", 0.55), 5, 300);
  });
  fore(c, [40, 380, 760, 1080], 1790);
};
export const PART1: Shot[] = [
  { id: "E01_01", from: 0, to: 20, action: "प्रिंटेड नथुने के अंदर; ख़ून की बूँद बने और गिरे", draw: nostril },
  { id: "E01_02", from: 20, to: 56, action: "बूँद पंडित के चश्मे पर; पंडित चश्मा साफ़ करे, ऊपर देखे", draw: priest },
  { id: "E01_03", from: 56, to: 96, action: "अगरबत्ती का धुआँ नथुने में; फ़ोटो बोले", draw: talking },
  { id: "E01_04", from: 96, to: 120, action: "चार प्लेटें अलग, एक फ़्रेम उलटा, फ़्रेम फटे", draw: rupture },
  { id: "E01_05", from: 120, to: 140, action: "गेंदे फ़र्श पर टकराएँ; रघु उल्टा गिरे", draw: floorShot },
  { id: "E01_06", from: 140, to: 196, action: "दोनों पैर बाहर, पूरा साइज़; पीछे खाली सिलहट में उलटा सुराग", draw: alive },
  { id: "E01_07", from: 196, to: 244, action: "आई चप्पल उठाए", draw: aaiClose },
  { id: "E01_08", from: 244, to: 288, action: "रघु टैटू ढूँढे; चप्पल पड़े", draw: tattoo },
];
void D; void LT; void mix; void noise1; void bodyPt; void bandaged;
