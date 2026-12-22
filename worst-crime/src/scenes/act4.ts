/** Act 4: his answer, the house lights, and the woman at the back (S30-S39). */
import type { Draw, Ctx } from "./base";
import { light, plate } from "./base";
import { type G, type P, W, H, D, INK, at, brush, form, flat, trace, dots, tone, hatch, burst, rect, ellipse, linear, radial, fillAll, mix, rgba, clipTo, star, curve, splat, drip } from "../draw/ink";
import { bust, head, eye, L, PLAIN, sh, withLight, type Look } from "../draw/people";
import { figure, hand, reach, union, tube } from "../draw/figure";
import { ADAM, EVE, JURY, JUDGE, BROS, CROWD, LAW } from "../draw/cast";
import { C, blink, courtWall, stageBack, lantern, garland } from "./sets";
import { clamp, ease, hash, lerp, noise1, tw } from "../utilities/math";

/* S30  And with tears in his eyes, he said, */
export const S30: Draw = (c) => {
  const { g, lt, rt } = c, t = c.cue("tears"), e = c.cue("eyes"), sw = clamp((lt - 0.1) / (e - 0.1)), fall = clamp((lt - e) / 0.5);
  c.cam.z = lerp(1.0, 1.13, c.ru); c.post.ca = 3.5; void t;
  c.layer(1, () => {
    const sk = sh(ADAM.skin, 0.25); fillAll(g, sk); dots(g, [-100, -100, W + 100, H + 100], [-100, 0], [900, 0], 1, 0, sh(ADAM.skin, 1.1), 26); dots(g, [-100, 1100, W + 100, H + 100], [0, H], [0, 1200], 0.8, 0, sh(ADAM.skin, 1.1), 26, -12);
    // brow and bridge of the nose
    flat(g, [[130, 520], [480, 350], [900, 430], [1090, 640], [880, 520], [500, 460], [170, 610]], INK, 0.85); for (let i = 0; i < 16; i++) brush(g, [[200 + i * 52, 540 - Math.sin(i / 5) * 90], [250 + i * 54, 400 - Math.sin(i / 5) * 60]], 14, { seed: 1500 + i, taper: [0, 0.8] });
    brush(g, [[60, 560], [10, 820], [40, 1160], [-60, 1500]], 20, { seed: 1520 }); hatch(g, 60, 1000, 200, 100, 7, 24, 7, INK, 3);
    const wob = Math.sin(rt * 7) * 4 * sw; eye(g, 560, 900 + wob * 0.3, 350, 1, { open: 0.98 - 0.12 * fall, look: [0.02, 0.05], wet: false }, ADAM, 24);
    // the court in his eye
    clipTo(g, ellipse(576, 890, 176, 188, 24), 1, () => { g.save(); g.globalAlpha = 0.92; const X = 576, Y = 912; flat(g, rect(X - 200, Y + 60, 400, 200), "#6d0f28"); flat(g, [[X - 46, Y + 60], [X - 60, Y - 20], [X - 26, Y - 54], [X - 30, Y - 100], [X, Y - 124], [X + 30, Y - 100], [X + 26, Y - 54], [X + 60, Y - 20], [X + 46, Y + 60]], C.red, 0.6); for (let i = -3; i <= 3; i++) if (i) flat(g, ellipse(X + i * 44, Y + 62 - 8 * Math.abs(i % 2), 17, 20), "#ff5a6a", 1); flat(g, rect(X - 200, Y + 78, 400, 16), C.gold); g.restore(); flat(g, ellipse(500, 800, 40, 46), "#ffffff", 1); });
    // the tear gathers on the lower lid, then goes
    const lid: P[] = [[250, 966], [400, 1062], [560, 1100], [740, 1062], [905, 900]], up = 70 * sw;
    clipTo(g, [...curve(lid, false, 1, 8), [905, 800], [250, 800]], 0, () => { flat(g, [...lid, [760, 1062 - up * 1.3], [560, 1096 - up * 1.45], [400, 1056 - up * 1.2]], rgba("#d8f8ff", 0.88), 0.9); brush(g, [[330, 1010 - up * 0.7], [560, 1090 - up * 1.4], [800, 1000 - up]], 9, { col: "#ffffff", seed: 1530 }); });
    const y = 1100 + 110 * sw * 0.4 + fall * fall * 700; if (sw > 0.55) { if (fall > 0) brush(g, [[548, 1104], [540, lerp(1104, y, 0.5)], [552, y - 40]], 40, { col: "#c9f6ff", seed: 1531, taper: [0.05, 0] }); const r = 38 + 26 * sw; form(g, [[552, y - r * 1.5], [552 + r, y + r * 0.2], [552, y + r], [552 - r, y + r * 0.2]], "#c9f6ff", { ink: 11, seed: 1532, round: 0.95, in: (q) => { dots(q, [470, y - 110, 640, y + 80], [600, y + 60], [530, y - 40], 0.7, 0, "#4a9ad8", 13); flat(q, ellipse(552 - r * 0.35, y - r * 0.1, r * 0.2, r * 0.36), "#ffffff", 1); } }); }
  });
};

/* S31  I'm sorry, but don't tell me what to do with my body. */
export const S31: Draw = (c) => {
  const { g, lt } = c, dn = c.cue("dont") - 0.05, my = c.cue("my") - 0.05, bd = c.cue("body"), out = c.since(dn, 0.35), all = c.since(my, 0.3, ease.back);
  c.cam.z = lerp(1.0, 1.2, tw(c.rt, 0, 2.9, ease.sine)); c.post.slip = 12 * c.hit("dont", 0.25) + 18 * c.hit(my, 0.35); c.post.ca = 2 + 4 * all;
  c.layer(0.35, () => {
    if (out < 1) { plate(c, "court31", -200, -200, W + 400, H + 400, (q) => { courtWall(q, -200, -200, W + 400, H + 400); q.fillStyle = rgba("#1a0420", 0.45); q.fillRect(-200, -200, W + 400, H + 400); }); }
    if (out > 0) { g.save(); const R = out * 2300; trace(g, star(540, 900, R * 0.8, R, 14, 3 + Math.floor(lt * 8))); g.clip(); fillAll(g, "#120c1f"); tone(g, (q) => { q.fillStyle = radial(q, 540, 860, 100, 900, [[0, "rgba(255,255,255,0.8)"], [1, "rgba(255,255,255,0)"]]); q.fillRect(-300, -300, W + 600, H + 600); }, { col: "#5b2bd0", cell: 24 });
      if (all > 0.02) { // every print style in the film, fanned out behind him
        const cols: [string, string, number][] = [["#ff2f7e", "#8a0f5a", 0], ["#ffcf2a", "#ff5a1c", 1], ["#22c8e0", "#1a3ac8", 0], ["#f3ead6", "#2c1a14", 2], ["#5b2bd0", "#22e6ff", 0], ["#ff8a3a", "#c81e2e", 1], ["#2ad0a0", "#0f4a5a", 0], ["#fff2d8", "#ff2f7e", 2]]; const n = cols.length, sp = lt * 0.16;
        cols.forEach(([a, b, k], i) => { const a0 = (i / n) * 6.283 + sp, a1 = a0 + 6.283 / n + 0.01, r = 2200 * all, w: P[] = [[540, 900], [540 + Math.cos(a0) * r, 900 + Math.sin(a0) * r], [540 + Math.cos((a0 + a1) / 2) * r * 1.05, 900 + Math.sin((a0 + a1) / 2) * r * 1.05], [540 + Math.cos(a1) * r, 900 + Math.sin(a1) * r]]; g.save(); trace(g, w); g.clip(); fillAll(g, a); const m = (a0 + a1) / 2, mx = 540 + Math.cos(m) * 700, my2 = 900 + Math.sin(m) * 700; if (k === 0) dots(g, [-100, -100, W + 100, H + 100], [540 + Math.cos(m) * 1300, 900 + Math.sin(m) * 1300], [540, 900], 0.95, 0, b, 22, i * 13); else if (k === 1) burst(g, 540, 900, 300, 2300, 60, b, i, 0.5); else hatch(g, mx, my2, 1500, (m * 180) / Math.PI + 60, 50, 30, 7, b, i); g.restore(); brush(g, [[540, 900], w[1]], 12, { seed: 1540 + i, taper: [0, 0] }); });
      }
      g.restore(); }
  });
  light(all > 0.5 ? { rimA: "#22e6ff", rimB: "#ff2f92", key: "#ffffff" } : out > 0.5 ? { rimA: "#8a6aff", rimB: "#8a6aff" } : { rimA: "#ffcf6a", rimB: "#ff2f92", shade: "#4a0a4a" });
  const sob = Math.sin(lt * 13) * 3 * (1 - out), gr = tw(lt, my, bd, ease.out);
  c.layer(1, () => at(g, 540, 830 + sob, 1.78, 0, () => bust(g, ADAM, { face: { turn: lerp(-0.12, 0, out), nod: lerp(0.7, 0, out), open: lerp(0.85, 1.08, out) * blink(lt + 0.4, 9), look: [0, lerp(0.4, 0, out)], brow: [lerp(1.2, 0.25, out), lerp(-0.6, 0.1, out), 0.2], mouth: c.talk() * 0.95, curve: lerp(-0.7, -0.15, out), wet: true, tears: 1 }, tilt: lerp(5, 0, out), ink: 8, breath: Math.sin(lt * 5) * 5, arms: gr > 0 ? (q) => { reach(q, ADAM, [186, 266], [lerp(256, 318, gr), 505], [lerp(262, 120, gr), lerp(740, 396, gr)], "open", { join: [0, 270], flip: true, back: true, rot: lerp(0, -8, gr), spread: 0.7, hs: 1.1 }); } : undefined })));
};

/* ---- the theatre ---- */
/** Turn every print effect off. */
const plainLight = (c: Ctx) => { L.cur = { ...PLAIN, shade: "#9a6a58", deep: 0.3 }; D.reg = [0, 0]; D.boil = 0.25; c.post.ca = 0; c.post.paper = 0.12; c.post.grain = 0.4; c.post.vig = 0.05; };
const setFlat = (q: G) => { courtWall(q, -520, -900, 1040, 1300, { dotsOn: false, wall: "#c04a5a" }); brush(q, rect(-520, -900, 1040, 1300), 10, { closed: true, round: 0, seed: 1550, boil: 0 }); };
/* S32  Then the lights came on, */
export const S32: Draw = (c) => {
  const { g, lt } = c, on = c.cue("lights"), k = lt - on;
  if (k < -1e-6) { // the last seconds of the picture we believed in, going dark
    c.cam.z = 1.2; c.post.ca = 6; fillAll(g, "#120c1f"); const d = clamp(lt / on); tone(g, (q) => { q.fillStyle = radial(q, 540, 860, 60, lerp(900, 420, d), [[0, "rgba(255,255,255,0.8)"], [1, "rgba(255,255,255,0)"]]); q.fillRect(-300, -300, W + 600, H + 600); }, { col: "#5b2bd0", cell: 24 });
    light({ rimA: "#22e6ff", rimB: "#ff2f92", key: mix("#ffffff", "#3a2a6a", d) }); c.layer(1, () => at(g, 540, 830, 1.78, 0, () => bust(g, ADAM, { face: { turn: 0, open: 1, brow: [0.5, 0], tears: 1, wet: true, curve: -0.2 }, ink: 8 }))); return;
  }
  plainLight(c); c.cam.z = lerp(1.2, 1.0, tw(c.rt, on, c.dur, ease.out)); c.post.gain = 1 + 0.55 * c.hit(on, 0.35); c.post.sat = 0.94;
  c.layer(0.7, () => { plate(c, "st32", -300, -300, W + 600, H + 600, (q) => { q.fillStyle = "#4a4048"; q.fillRect(-300, -300, W + 600, H + 600); stageBack(q, -300, 1700); at(q, 540, 1230, 1.0, 0, () => setFlat(q)); for (const s of [-1, 1]) { brush(q, [[540 + s * 520, 330], [540 + s * 640, 1660]], 16, { seed: 1551, col: "#a88a5a", taper: [0, 0], boil: 0 }); } q.fillStyle = "#8a6a50"; q.fillRect(-300, 1640, W + 600, 700); for (let i = 0; i < 12; i++) brush(q, [[-300 + i * 160, 1640], [-560 + i * 210, 2300]], 5, { col: "#5a4234", seed: i, boil: 0, taper: [0, 0] }); }); });
  c.layer(0.9, () => { brush(g, [[-200, 120], [W + 200, 120]], 20, { seed: 1552, taper: [0, 0] }); [0, 1, 2, 3].forEach((i) => lantern(g, 150 + i * 260, 230, 1.15, k > i * 0.07 ? 1 : 0)); });
  const sq = Math.exp(-Math.max(0, k - 0.1) * 2.2), arm = tw(lt, on + 0.12, on + 0.36) * (1 - tw(lt, on + 0.78, on + 0.98));
  c.layer(1, () => at(g, 540, 880, 1.6, 0, () => bust(g, ADAM, { face: { turn: lerp(0, 0.4, tw(lt, on + 0.5, on + 0.9)), open: lerp(1, 0.25, sq), look: [0.3, -0.5], brow: [lerp(0.2, -0.6, sq), 0.2], squint: sq, curve: 0.05, mouth: 0.12, wet: false, tears: 0.55 }, ink: 7 })));
  if (arm > 0) c.layer(1, () => at(g, 540, 880, 1.6, 0, () => { flat(g, [[-70, -52], [90, -58], [84, 6], [40, 18], [-30, 16], [-74, 0]], rgba("#5a2a3a", 0.4 * arm), 0.6); reach(g, ADAM, [186, 264], [lerp(256, 338, arm), lerp(500, 236, arm)], [lerp(262, 176, arm), lerp(740, -48, arm)], "flat", { join: [0, 270], flip: true, back: true, rot: -50 * arm }); }));
};
/* S33  and the walls collapsed, */
export const S33: Draw = (c) => {
  const { g, lt, rt } = c, w = c.cue("walls") - 0.02, hit = c.cue("collapsed") + 0.22; plainLight(c); c.cam.y = 14 * Math.sin(rt * 60) * c.hit(hit, 0.3); c.cam.z = lerp(1.06, 1.0, c.ru);
  c.layer(1, () => { plate(c, "st33", -100, -100, W + 200, H + 200, (q) => { stageBack(q, -100, 1330); q.fillStyle = linear(q, 0, 1320, 0, H, [[0, "#8a6a50"], [1, "#a8845f"]]); q.fillRect(-100, 1320, W + 200, 800); for (let i = 0; i < 13; i++) brush(q, [[60 + i * 80, 1320], [-560 + i * 184, 2040]], 5, { col: "#6a4e3a", seed: i, boil: 0, taper: [0, 0] }); }); brush(g, [[-100, 90], [W + 100, 90]], 16, { seed: 1560, taper: [0, 0] }); for (let i = 0; i < 5; i++) lantern(g, 90 + i * 225, 170, 0.8, 1); });
  // each flat tips backwards: its height shrinks to a sliver on the boards
  const F: [number, number, number, number][] = [[540, 1330, 0.98, 0.1], [170, 1480, 0.62, 0], [910, 1480, 0.62, 0.05]];
  c.layer(1, () => { F.forEach(([x, y, s, dl], i) => { const q = tw(rt, w - 0.05 + dl, hit + dl * 0.6, (t) => Math.pow(t, 2.3)), sy = Math.max(0.05, Math.cos((q * Math.PI) / 2)); g.save(); g.translate(x, y); g.transform(1 - 0.0 * q, 0, (i === 1 ? -0.25 : i === 2 ? 0.25 : 0) * q, 1, 0, 0); g.scale(s * (1 - 0.1 * q), s * sy); g.translate(0, -400); const cv = "flat33" + (i ? "b" : "a"); void cv; plate(c, "flat33", -530, -910, 1060, 1320, setFlat); if (q > 0.02) { g.fillStyle = rgba("#2a1a24", 0.5 * q); g.fillRect(-520, -900, 1040, 1300); } g.restore(); });
    const d = lt - hit; if (d > 0) for (let i = 0; i < 26; i++) { const s = hash(i * 3) * 2 - 1, u = 1 - Math.exp(-d * 4), X = 540 + s * (300 + 420 * u), Y = 1390 - 120 * u * hash(i * 5) + 60 * hash(i), r = (30 + 70 * hash(i * 7)) * (0.5 + u); g.globalAlpha = 0.8 * Math.max(0, 1 - d * 0.7); form(g, ellipse(X, Y, r, r * 0.72, 9), "#d8c4ac", { ink: 4, col: "#a08a74", seed: 1570 + i }); g.globalAlpha = 1; }
    // Adam and a stagehand
    const duck = tw(lt, w + 0.12, w + 0.4) * (1 - tw(lt, hit + 0.12, hit + 0.45));
    at(g, 540, 1395 + duck * 30, 0.62, 0, () => figure(g, ADAM, { face: { turn: lerp(0.5, -0.7, tw(lt, w, w + 0.25)), open: 1.2, brow: [0.3, 0, 1], look: [-0.4, -0.5], mouth: 0.35, tears: 0.4 }, armL: [lerp(-10, -70, duck), lerp(-4, -160, duck)], armR: [lerp(10, 70, duck), lerp(4, 160, duck)], hL: "open", hR: "open", legL: [-5 - duck * 18, -3 + duck * 12], legR: [5 + duck * 18, 3 - duck * 12], headY: duck * 16, ink: 5 }));
  });
};
/* S34  and the audience cheered, and everyone clapped, */
export const S34: Draw = (c) => {
  const { g, lt } = c, ch = c.since(c.cue("cheered") - 0.45, 0.4, ease.back), cl = c.cue("clapped") - 0.6; plainLight(c); c.cam.z = lerp(1.1, 1.0, tw(c.rt, 0, 1.6, ease.out)); c.cam.x = lerp(-30, 30, c.ru);
  c.layer(0.4, () => { fillAll(g, "#7a3a42"); plate(c, "aud34", -200, -200, W + 400, 1100, (q) => { q.fillStyle = "#6a2f3a"; q.fillRect(-200, -200, W + 400, 1100); for (let i = 0; i < 6; i++) { form(q, rect(-160 + i * 250, 90, 210, 250), "#8a4650", { ink: 6, seed: i, boil: 0, round: 0.05 }); form(q, rect(-170 + i * 250, 320, 230, 60), "#d8b06a", { ink: 6, seed: 20 + i, boil: 0, round: 0 }); } }); });
  const rows: [number, number, number, number, number][] = [[5, 560, 0.72, 0.8, 236], [4, 900, 0.95, 1, 290], [3, 1330, 1.35, 1.15, 390]]; let n = 0;
  rows.forEach(([m, y, s, p, gap], r) => c.layer(p, () => { for (let i = 0; i < m; i++) { const k = n++, d = [CROWD[1], CROWD[4], BROS[3], CROWD[5], CROWD[7], CROWD[0], JURY[8], CROWD[6], CROWD[3], CROWD[2], JURY[5], { ...BROS[3], outfit: "tee", top: "#e8a03a" } as Look][k % 12], x = 540 + (i - (m - 1) / 2) * gap, up = Math.abs(Math.sin(lt * (7 + hash(k) * 2) + k)) * 22 * ch, clap = lt > cl || k % 3 === 0, w = Math.abs(Math.sin(lt * (13 + 3 * hash(k * 3)) + k * 1.3)) * 60;
    at(g, x, y - up + (1 - ch) * 90, s, Math.sin(lt * 4 + k) * 2.5, () => bust(g, d, { face: { turn: (hash(k * 5) - 0.5) * 0.9, open: hash(k * 7) > 0.6 ? 0.15 : 0.8 * blink(lt, k + 90), brow: [0.2, 0.2, 0.6 * ch], mouth: ch * (0.72 + 0.4 * noise1(lt * 7 + k * 3, k)), mw: 1.2, teeth: k % 2 === 0, curve: 1 }, ink: 6, arms: (q) => { if (clap) for (const e of [-1, 1]) reach(q, d, [e * 168, 270], [e * 250, 450], [e * (40 + w), 380], "flat", { join: [0, 270], flip: e > 0, back: true, rot: e * 62, ink: 6 }); else for (const e of [-1, 1]) reach(q, d, [e * 172, 260], [e * 276, 170], [e * 236, -30 - up], e > 0 ? "fist" : "open", { join: [0, 270], flip: e > 0, ink: 6 }); } })); }
    if (r < 2) { form(g, rect(-200, y + 360 * s, W + 400, 70), "#a84a54", { ink: 6, seed: 1580 + r, round: 0 }); } }));
  for (let i = 0; i < 26; i++) { const u = ((lt * (0.3 + 0.25 * hash(i)) + hash(i * 3)) % 1), x = hash(i * 7) * W + Math.sin(lt * 3 + i) * 40; at(g, x, u * (H + 200) - 100, 1, lt * 200 + i * 50, () => flat(g, rect(-9, -5 - 6 * Math.abs(Math.sin(lt * 6 + i)), 18, 10 + 12 * Math.abs(Math.sin(lt * 6 + i))), ["#e8a03a", "#d85a6a", "#5aa0b8", "#fff2d8"][i % 4])); }
};
/* S35  and the all-woman jury sat back and relaxed, */
export const S35: Draw = (c) => {
  const { g, lt } = c, sit = c.since(c.cue("sat") - 0.1, 0.5, ease.back), rx = c.since(c.cue("relaxed") - 0.1, 0.4); plainLight(c); c.cam.z = lerp(1.08, 1.0, c.ru); c.cam.y = lerp(-40, 20, c.ru);
  c.layer(0.6, () => plate(c, "st35", -200, -200, W + 400, H + 400, (q) => { stageBack(q, -200, 1500); q.fillStyle = "#8a6a50"; q.fillRect(-200, 1500, W + 400, 800); }));
  const br = (k: number) => Math.sin(lt * 1.8 + k) * 3;
  // back row, wigs of concentration off
  c.layer(0.95, () => { [[JURY[1], 140, 700, 1.0], [JURY[2], 400, 650, 1.0], [JURY[7], 690, 660, 1.0], [JURY[4], 950, 700, 1.0]].forEach(([d, x, y, s], i) => at(g, x as number, (y as number) + sit * 44, s as number, [-5, 4, -4, 6][i] * sit, () => bust(g, d as Look, { face: { turn: [0.5, -0.4, 0.6, -0.5][i], open: i === 1 ? lerp(0.8, 0, rx) : 0.75 * blink(lt, i + 110), curve: 0.8, mouth: i === 0 || i === 3 ? 0.3 * Math.abs(Math.sin(lt * 7 + i)) : 0, brow: [0.1, 0.1, 0.3] }, breath: br(i), ink: 6, arms: i === 2 ? (q) => { reach(q, d as Look, [150, 260], [240, 420], [96, 300], "fist", { join: [0, 270], flip: true, back: true, ink: 6 }); form(q, rect(40, 120, 96, 160), "#33303c", { ink: 6, round: 0.12, seed: 1590 }); } : i === 1 ? (q) => { for (const e of [-1, 1]) reach(q, d as Look, [e * 150, 250], [e * lerp(230, 300, rx), lerp(430, 60, rx)], [e * lerp(80, 150, rx), lerp(480, -80, rx)], "relax", { join: [0, 270], flip: e > 0, back: true, ink: 6, rot: e * -60 * rx }); } : undefined }))); });
  c.layer(1, () => { form(g, rect(-80, 1090, W + 160, 60), "#c89a5a", { ink: 7, round: 0, seed: 1591 }); form(g, rect(-80, 1150, W + 160, 420), "#a84a54", { ink: 7, round: 0, seed: 1592 }); });
  // front row: the judge without her wig, tea, feet up
  const J2: Look = { ...JUDGE, style: "crop", hair: "#6a5a62", hairHi: "#a89aa2" };
  c.layer(1.1, () => {
    at(g, 330, 1210 + sit * 54, 1.42, -6 * sit, () => bust(g, J2, { face: { turn: 0.4, open: lerp(0.8, 0.1, rx), curve: 0.8, look: [0.3, 0.1], mouth: 0 }, breath: br(3), ink: 7, arms: (q) => { const s = tw(lt, 0.9, 1.35) * (1 - tw(lt, 1.8, 2.1)); reach(q, J2, [-190, 260], [-300, 420], [lerp(-90, -54, s), lerp(330, 190, s)], "fist", { back: true, ink: 7, w: 84 }); at(q, lerp(-70, -34, s), lerp(250, 112, s), 1, 0, () => { brush(q, ellipse(-56, 6, 26, 30, 12), 14, { closed: true, seed: 1593 }); brush(q, ellipse(-56, 6, 26, 30, 12), 7, { closed: true, seed: 1593, col: "#f4f1ff" }); form(q, [[-52, -50], [52, -50], [44, 60], [-44, 60]], "#f4f1ff", { ink: 7, round: 0.1, seed: 1594 }); flat(q, ellipse(0, -48, 46, 9), "#8a5a3a", 1); for (let i = 0; i < 2; i++) brush(q, [[-12 + i * 26, -70], [-24 + i * 26 + Math.sin(lt * 4 + i) * 8, -104], [-8 + i * 26, -136]], 6, { col: "#ffffff", seed: 1595 + i }); }); } }));
    // the wig, on its owner's knee
    at(g, 640, 1500 + sit * 20, 1.15, 10, () => { withLight({}, () => { const w: P[] = [[-104, 60], [-112, -20], [-70, -90], [0, -112], [70, -90], [112, -20], [104, 60], [60, 40], [0, 54], [-60, 40]]; form(g, w, JUDGE.hair, { ink: 7, round: 0.9, seed: 1600 }); for (const s of [-1, 1]) for (let i = 0; i < 4; i++) form(g, ellipse(s * 104, 70 + i * 32, 30, 17), JUDGE.hair, { ink: 6, seed: 1601 + i }); for (let i = -2; i <= 2; i++) brush(g, [[i * 30, -96 + Math.abs(i) * 10], [i * 26, -50]], 5, { seed: 1605 + i }); }); });
    at(g, 850, 1230 + sit * 50, 1.4, 6 * sit, () => bust(g, LAW[0], { face: { turn: -0.5, open: 0.8 * blink(lt, 77), curve: 1, mouth: 0.25 + 0.3 * Math.abs(Math.sin(lt * 8)), look: [-0.4, 0.1] }, breath: br(5), ink: 7 }));
    // shoes off, bare soles up on the rail
    for (const e of [0, 1]) at(g, 716 + e * 168, lerp(2160, 1730, sit), 1.3, -9 + e * 18 + Math.sin(lt * 4 + e * 2) * 4 * rx, () => { const m = e ? 1 : -1, sk = LAW[0].skin; union(g, [tube([[0, 420], [0, 60]], [120, 96]), curve([[-46, 80], [-50, 0], [-60, -70], [-44, -116], [0, -128], [44, -112], [58, -66], [44, 0], [46, 80], [0, 104]], true, 1), ...[0, 1, 2, 3, 4].map((k) => ellipse(m * (-40 + k * 22), -132 + Math.abs(k) * 7 - (k ? 4 : 14), k ? 13 : 21, k ? 18 : 25, 10))], sk, 8, (q) => { flat(q, ellipse(0, -76, 46, 28), mix(sk, "#e06a6a", 0.3), 1); flat(q, ellipse(0, 58, 36, 30), mix(sk, "#e06a6a", 0.25), 1); flat(q, [[m * 60, 100], [m * 20, 10], [m * 60, -50]], sh(sk, 0.4), 0.8); }); brush(g, [[m * -30, -30], [m * -14, 0], [m * -20, 30]], 5, { seed: 1612 }); });
  });
};

/* the empty house */
const auditorium = (g: G, lt: number, y0: number) => {
  for (let r = 0; r < 9; r++) { const k = r / 8, y = y0 + 1180 * k * k + 40 * r, s = 0.2 + 0.85 * k, col = mix("#1c0f3a", "#0a0618", k); const n = Math.ceil(12 / (0.4 + s)); for (let i = -n; i <= n; i++) { const x = 540 + i * 210 * s + (r % 2) * 105 * s; at(g, x, y, s, 0, () => form(g, [[-92, 200], [-96, -20], [-70, -92], [0, -110], [70, -92], [96, -20], [92, 200]], col, { ink: 7, round: 0.6, seed: 1620 + r, col: "#05030f", in: (q) => brush(q, [[-88, -20], [-64, -84], [0, -101], [64, -84]], 9, { col: rgba("#8a6aff", 0.55 - 0.35 * k), seed: 1621 }) })); } }
  void lt;
};
const darkLight = () => light({ key: "#b8a0d8", shade: "#0a0626", deep: 0.92, rimA: "#ffb81c", rimB: "#8a6aff", dot: 13 });
/* S36  and some pregnant woman sat right at the back. */
export const S36: Draw = (c) => {
  const { g, lt, rt } = c, p = c.cue("pregnant") - 0.15, z = tw(rt, p - 0.1, c.dur, ease.inOut); c.post.ca = 2.5; c.post.vig = 0.4; c.post.paper = 0.5;
  c.cam.z = lerp(1.0, 2.5, z); c.cam.y = lerp(0, -330, z);
  c.layer(1, () => {
    fillAll(g, "#120a2a", 1600); dots(g, [-100, -100, W + 100, 900], [0, 0], [0, 900], 0.1, 0.9, "#1f1048", 22);
    // one work-light left on at the back
    tone(g, (q) => { q.fillStyle = radial(q, 540, 470, 20, 420, [[0, "rgba(255,255,255,0.95)"], [1, "rgba(255,255,255,0)"]]); q.fillRect(0, 0, W, 1100); }, { col: "#4a2a9a", cell: 15 }); beam(g, lt);
    form(g, rect(200, 250, 110, 260), "#0a0618", { ink: 5, round: 0, seed: 1630 }); form(g, rect(770, 250, 110, 260), "#0a0618", { ink: 5, round: 0, seed: 1631 });
    darkLight(); L.cur = { ...L.cur, key: "#ffffff", shade: "#2a0a5a", deep: 0.7, dot: 8 };
    clipTo(g, rect(200, 0, 680, 706), 0, () => at(g, 540, 560, 0.42, 0, () => bust(g, EVE, { face: { turn: 0.85, open: 0.9, look: [0.3, 0.1], curve: -0.15, brow: [0.3, -0.1] }, ink: 5, breath: Math.sin(lt * 2) * 4, arms: (q) => { reach(q, EVE, [150, 270], [220, 470], [60, 520], "relax", { join: [0, 270], flip: true, back: true, ink: 5 }); reach(q, EVE, [-150, 270], [-220, 460], [-40, 600], "relax", { join: [0, 270], back: true, ink: 5 }); } })));
    g.save(); g.translate(0, 0); auditorium(g, lt, 690); g.restore();
  });
  // hands still clapping in the front rows, silhouettes, sliding out of the way
  c.layer(1.7, () => { L.cur = { ...L.cur, key: "#ffffff", shade: "#120a2a", rimA: "#8a6aff", rimB: null, dot: 9 }; for (let i = 0; i < 5; i++) { const w = Math.abs(Math.sin(lt * 14 + i * 1.7)) * 70, x = 60 + i * 240; for (const e of [-1, 1]) at(g, x + e * (20 + w), 1720 + 60 * (i % 2) + 560 * z, 1.5, e * 14, () => hand(g, "#4a34a0", "flat", { sleeve: "#2c1c6a", flip: e > 0, back: true, sl: 900, ink: 5 })); } });
};
const beam = (g: G, lt: number) => { g.save(); g.globalCompositeOperation = "screen"; g.fillStyle = linear(g, 0, 60, 0, 760, [[0, rgba("#ffcf7a", 0.5)], [1, rgba("#ffcf7a", 0)]]); trace(g, [[508, 40], [572, 40], [820, 780], [260, 780]]); g.fill(); g.restore(); void lt; };
/* S37  She turned to the camera with blood in her hands, */
const darkHouse = (c: Ctx, red = 0) => { const { g } = c; c.layer(0.3, () => { fillAll(g, mix("#120a2a", "#1a0410", red)); tone(g, (q) => { q.fillStyle = radial(q, 540, 640, 80, 1000, [[0, "rgba(255,255,255,0.85)"], [1, "rgba(255,255,255,0)"]]); q.fillRect(-300, -300, W + 600, H + 600); }, { col: mix("#3a2080", "#6d0018", red), cell: 26 }); }); c.layer(0.5, () => { for (let i = 0; i < 5; i++) at(g, -40 + i * 290, 1180, 1.5, 0, () => form(g, [[-92, 700], [-96, -20], [-70, -92], [0, -110], [70, -92], [96, -20], [92, 700]], "#0d0720", { ink: 8, round: 0.6, seed: 1640 + i, col: "#05030f", in: (q) => brush(q, [[-88, 0], [-64, -80], [0, -100], [64, -80]], 9, { col: rgba("#8a6aff", 0.4), seed: 1641 }) })); }); };
const RED = "#e0102e";
const eveLight = () => light({ key: "#fff4e8", shade: "#2a0a4a", deep: 0.72, rimA: "#ffb81c", rimB: "#8a6aff", dot: 13 });
export const S37: Draw = (c) => {
  const { g, lt, rt } = c, a = c.cue("camera") - 0.5, tn = tw(lt, 0.12, c.cue("camera") + 0.05, ease.inOut), ha = c.cue("blood") - 0.2, up = c.since(ha - 0.08, 0.85, ease.inOut); void a;
  c.cam.z = lerp(1.0, 1.1, c.ru); c.post.ca = 3; c.post.slip = 10 * c.hit("hands", 0.4); c.post.vig = 0.35; c.post.sat = 1; darkHouse(c, up); eveLight();
  const lk: P = [lerp(0.9, 0, tw(lt, 0.02, 0.45)), 0.02];
  c.layer(1, () => at(g, 540, 700, 1.62, 0, () => { if (up > 0) { for (const s of [-1, 1]) reach(g, EVE, [s * 148, 270], [s * lerp(220, 292, up), lerp(600, 556, up)], [s * lerp(130, 232, up), lerp(800, 236, up)], "open", { flip: s > 0, rot: s * lerp(0, 14, up), spread: 0.8, paint: RED, hs: 1.25 }); } bust(g, EVE, { face: { turn: lerp(0.95, 0.0, tn), open: (0.95 + 0.06 * up) * (lt > 0.3 && lt < 0.42 ? 0.15 : 1), look: lt < 0.45 ? lk : [0, 0], curve: -0.2, brow: [0.45, -0.1, 0.1] }, tilt: lerp(0, -2, tn), breath: Math.sin(rt * 2) * 4, ink: 8 }); }));
  if (up > 0.9) c.layer(1, () => { for (const s of [-1, 1]) for (let i = 0; i < 3; i++) { const t0 = ha + 0.75 + i * 0.17, l = clamp((lt - t0) / 1.1); drip(g, 540 + s * (376 + (i - 1) * 24), 1050 + (i % 2) * 14, 230 * l * (0.5 + 0.5 * hash(i + s)), 7, RED); } });
};
/* S38  said, your body is yours? */
export const S38: Draw = (c) => {
  const { g, lt } = c, y = c.cue("yours"); c.cam.z = lerp(1.0, 1.1, tw(c.rt, 0, c.dur, ease.sine)); c.post.ca = 3; c.post.vig = 0.4; darkHouse(c, 1); eveLight();
  const q1 = tw(lt, y - 0.05, y + 0.25);
  c.layer(1, () => at(g, 540, 860, 2.6, 0, () => bust(g, EVE, { face: { turn: lerp(0, 0.08, q1), open: (1 + 0.08 * q1) * (lt > 1.42 && lt < 1.54 ? 0.12 : 1), look: [0, 0], brow: [0.35, lerp(-0.1, 0.45, q1), 0.35 * q1], mouth: c.talk() * 0.62, curve: lerp(-0.2, 0.1, q1) }, tilt: lerp(-2, 5, q1), hy: Math.sin(lt * 2) * 2, ink: 10 })));
  c.layer(1.25, () => { for (const s of [-1, 1]) at(g, 540 + s * 452, 1700 + Math.sin(lt * 2 + s) * 8, 2.0, s * 10, () => hand(g, EVE.skin, "open", { flip: s > 0, paint: RED, sleeve: EVE.top, spread: 0.7, ink: 9 })); });
};
/* S39  Oh, you do understand. */
const PR: [number, number, number, number, number][] = []; // pads of a printed hand: x, y, rx, ry, rot
[[-150, -318, -14], [-52, -372, -4], [52, -356, 7], [146, -276, 20]].forEach(([x, y, a], f) => { const r = (a * Math.PI) / 180, l = [118, 128, 122, 100][f]; for (let j = 0; j < 3; j++) { const d = -30 + j * l * 0.88; PR.push([x + Math.sin(r) * d * 1.05, y - Math.cos(r) * d, 40 - j * 2.2 - (f === 3 ? 6 : 0), (j === 2 ? 52 : 50) - (f === 3 ? 8 : 0), r]); } });
PR.push([-205, 6, 44, 56, -0.85], [-268, -50, 40, 52, -0.8]);
export const S39: Draw = (c) => {
  const { g, lt, rt } = c, go = c.cue("understand") + 0.62, hit = go + 0.62, r = lt - hit;
  if (r < -1e-6) {
    c.cam.z = lerp(1.0, 1.05, rt / hit); c.post.ca = 3 + 6 * tw(lt, go, hit); c.post.vig = 0.4; darkHouse(c, 1); eveLight(); const k = tw(rt, go - 0.2, hit - 0.05, (x) => x * x), sm = tw(lt, 0.7, 1.2);
    c.layer(1, () => at(g, 540, 860, 2.6, 0, () => bust(g, EVE, { face: { turn: 0.08, open: (lt > 0.92 && lt < 1.05 ? 0.12 : 0.92), look: [0, 0], brow: [0.6, 0.0, 0], mouth: c.talk() * 0.55, curve: lerp(0.05, 0.4, sm), wet: true, tears: 0.7 * tw(lt, 0.95, 1.6) }, tilt: lerp(5, 0, sm), ink: 10 })));
    if (k > 0) at(g, lerp(1080, 560, k), lerp(2280, 1560, k), lerp(1.9, 8.6, k), lerp(26, 0, k), () => hand(g, EVE.skin, "open", { flip: true, paint: RED, sleeve: EVE.top, spread: 0.85, ink: 12, sl: 900 }));
    else c.layer(1.25, () => { for (const s of [-1, 1]) at(g, 540 + s * 452, 1700 + Math.sin(lt * 2 + s) * 8, 2.0, s * 10, () => hand(g, EVE.skin, "open", { flip: s > 0, paint: RED, sleeve: EVE.top, spread: 0.7, ink: 9 })); });
    return;
  }
  // the page itself: white paper, one ink
  c.post.slip = 20 * c.hit(hit, 0.45); c.post.ca = 1.2; c.post.vig = lerp(0.05, 0.3, c.ru); c.post.paper = 1.5; c.cam.z = lerp(1.08, 1.0, tw(rt, hit, c.dur, ease.out)); D.boil = 0;
  c.layer(1, () => {
    fillAll(g, C.paper); const gr = tw(rt, hit + 0.5, c.dur, ease.in); dots(g, [-60, -60, W + 60, H + 60], [540, 900], [540, H + 200], 0, 0.55 * (0.5 + 0.5 * gr), "#f0a8a0", 24); dots(g, [-60, -60, W + 60, 900], [540, 900], [540, -200], 0, 0.4 * (0.5 + 0.5 * gr), "#f0a8a0", 24);
    at(g, 532, 1010, 1.5, -3, () => {
      const pads = PR.map(([x, y, a, b, q], i) => { const p = ellipse(x, y, a, b, 16, q); return curve(p.map(([u, v], j) => [u + (hash(i * 13 + j) - 0.5) * 5, v + (hash(i * 17 + j) - 0.5) * 5] as P), true, 1); });
      const palm: P[] = [[-176, -206], [-90, -240], [10, -244], [110, -216], [176, -150], [186, -40], [168, 90], [120, 196], [30, 222], [-50, 208], [-96, 150], [-120, 70], [-196, 70], [-206, -10], [-170, -80]];
      const all = [...pads, curve(palm.map(([u, v], j) => [u + (hash(j) - 0.5) * 16, v + (hash(j * 3) - 0.5) * 16] as P), true, 1)];
      const draw = (col: string, dx: number, dy: number) => { g.save(); g.translate(dx, dy); for (const p of all) flat(g, p, col, 0.8); g.restore(); };
      draw("#ff9a8a", 9, -6); draw(RED, 0, 0);
      for (const p of all) clipTo(g, p, 0.8, () => { const xs = p.map((q) => q[0]), ys = p.map((q) => q[1]), b: [number, number, number, number] = [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)], cx = (b[0] + b[2]) / 2; dots(g, b, [cx, b[3]], [cx, b[1]], 0.62, 0.05, "#8a0018", 15); });
      // where the ink did not take: creases and starved patches
      for (const p of [[[-170, -110], [-60, -130], [60, -150], [176, -120]], [[-180, -70], [-70, -50], [10, 30], [30, 200]], [[-160, -90], [0, -70], [120, 10]]] as P[][]) brush(g, p, 13, { col: C.paper, seed: 1660, wob: 0.6 });
      for (let i = 0; i < 90; i++) { const a = hash(i * 3) * 6.283, d = Math.sqrt(hash(i * 5)) * 180; flat(g, ellipse(Math.cos(a) * d, -10 + Math.sin(a) * d, 2 + 6 * hash(i * 7), 2 + 5 * hash(i * 9), 7), C.paper); }
      const dr: [number, number, number, number][] = [[-60, 196, 420, 10], [40, 214, 560, 12], [128, 176, 300, 9], [172, -10, 210, 7], [-190, 58, 330, 8]];
      dr.forEach(([x, y, l, w], i) => { const u = 1 - Math.exp(-Math.max(0, r - 0.12 - i * 0.13) * (0.9 + 0.3 * hash(i))); drip(g, x, y - 14, l * u, w, RED); });
      for (const [a, b, q] of [[300, -300, 13], [318, -262, 6], [286, -250, 4], [-292, 236, 11], [-276, 268, 5], [246, 320, 8], [262, 344, 4], [-250, -330, 6]]) flat(g, ellipse(a, b, q, q * 1.15, 12), RED, 1);
    }, true); // mirrored: we see the print from the far side of the glass
  });
  if (r < 0.1) burst(g, 548, 960, 760, 2300, 40, RED, 4, 0.5);
};
void head; void splat; void garland; void S37;
