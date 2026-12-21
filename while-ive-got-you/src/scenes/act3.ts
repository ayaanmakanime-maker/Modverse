/** Act 3 (51.5 - 79 s): the apology, thirty years of aeroplanes, aisle seven, the excuse, the click. */
import type { Scene } from "./base";
import { scene, push, breathe, mouthFor, span, phoneInHand, heldUpright, memory, tw, ease, lerp, clamp, talk } from "./kit";
import { type G, W, H, INK, ink, fill, inside, line, smooth, poly, rr, ell, tube, glow, shadeOf } from "../draw/flat";
import { drawChar, blinkAt } from "../characters/rig";
import { SON, DAD, DAD_YOUNG } from "../characters/cast";
import { shopWall, aisle, proj, nightSky, cloudBank, moon, armchair, sideTable, rotaryPhone, hangar, study, desk, crt, screenError, wallClock, aisleSign } from "../sets/sets";
import { leadsBox, cord, fourPack, airliner, stepLadder, paperPlane } from "../props/props";

function desktop(g: G, x: number, y: number, w: number, h: number) {
  fill(g, () => rr(g, x, y, w, h, 0), "#3f9ad0");
  fill(g, () => ell(g, x + w * 0.5, y + h * 1.1, w * 0.8, h * 0.5), "#59b07a");
  for (let i = 0; i < 3; i++) ink(g, () => rr(g, x + 20, y + 20 + i * 60, 40, 34, 4), ["#f2b63c", "#f4efe2", "#e0574a"][i], 3);
  fill(g, () => rr(g, x, y + h - 26, w, 26, 0), "#d8dbe6");
}
/** The motif: a paper aeroplane gliding along a gentle S-curve. */
function glider(g: G, lt: number, x0: number, y0: number, x1: number, y1: number, dur: number, s = 1.2, lw = 7) {
  const u = clamp(lt / dur);
  const x = lerp(x0, x1, u), y = lerp(y0, y1, u) + Math.sin(u * Math.PI * 2) * 40;
  const rot = Math.atan2((y1 - y0) / dur + Math.cos(u * Math.PI * 2) * 40 * 2 * Math.PI / dur, (x1 - x0) / dur) * 57.3;
  paperPlane(g, x, y, s, rot, lw);
}

export const ACT3: Scene[] = [
  // S21 — "You tell him you're sorry for getting impatient, for making him feel a bit thick."
  scene("S21", (c) => {
    push(c, 1.0, 1.1, 0, 0, 0, -60);
    const t = c.t;
    c.layer(0.55, () => shopWall(c.g, c.scale, 1500, 9));
    c.layer(1, () => {
      drawChar(c.g, SON, {
        x: 540, y: 2560, s: 2.5, legs: "sit", bob: breathe(t, 3), tilt: 7, nod: 10, turn: -0.08,
        phone: { side: 1, kind: "mobile" }, armL: { to: [-40, -250], hand: "rest" },
        face: { eyes: "down", brows: "worried", ...mouthFor("son", t, "frown"), well: 0.7, blink: blinkAt(t, 13) },
      });
    });
  }),

  // S22 — "He says son, I spent thirty years repairing aeroplanes."
  scene("S22", (c) => {
    memory(c);
    push(c, 1.04, 1.04, -120, 60, 0, 0, ease.inOut);
    const t = c.t, lt = c.lt;
    c.layer(0.5, () => hangar(c.g, c.scale));
    c.layer(1, () => {
      const g = c.g;
      fill(g, () => ell(g, 420, 1330, 640, 40), "rgba(21,21,43,0.15)");
      airliner(g, 380, 1260, 1.15, 12, 0);
      stepLadder(g, 620, 1720, 430, 10);
      const wave = Math.floor(lt * 3) % 2;
      drawChar(g, DAD_YOUNG, {
        x: 620, y: 1280, s: 1.05, bob: breathe(t, 3), turn: 0.2, tilt: 3,
        armL: { to: [-250, -430], hand: "grip", prop: (q, lw, A) => { q.save(); q.translate(30, 0); q.rotate(-A - 0.6); ink(q, () => rr(q, -8, -90, 16, 120, 6), "#9aa0b4", lw * 0.8); ink(q, () => smooth(q, [[-26, -96], [-14, -126], [14, -126], [26, -96], [10, -100], [0, -112], [-10, -100]], true, 0.6), "#9aa0b4", lw * 0.8); q.restore(); } },
        armR: lt > 1.6 ? { to: [190, wave ? -660 : -620], hand: "open" } : { a: 10, b: 10 },
        face: { eyes: lt > 1.6 ? "happy" : "open", look: lt > 1.6 ? [0, 0] : [-1, 0], brows: "soft", mouth: "grin", blink: blinkAt(t, 14) },
      });
    });
  }),

  // S23 — "I knew where the fucking space bar was."
  scene("S23", (c) => {
    push(c, 1.0, 1.06);
    const t = c.t, lt = c.lt;
    c.layer(0.45, () => {
      nightSky(c.g, t, true, 15);
      moon(c.g, 200, 420, 100);
      glider(c.g, lt, -100, 700, 1200, 380, c.dur, 1.1, 7);
    });
    c.layer(0.8, () => cloudBank(c.g, 1760, t, undefined, 5));
    c.layer(1, () => {
      armchair(c.g, 540, 2240, 2.1, "#9a4b3c", 12);
      const tap = lt > 0.35;
      const wink = lt > c.cue("knew") + 0.55 && lt < c.cue("knew") + 1.3;
      drawChar(c.g, DAD, {
        x: 540, y: 2150, s: 2.1, legs: "sit", bob: breathe(t, 3), tilt: tap ? -5 : 0, turn: 0.1,
        phone: { side: 1, kind: "handset" },
        armL: tap ? { to: [-170, -640 + (Math.floor(t * 6) % 2 ? 0 : 14)], hand: "point" } : { to: [-120, -300], hand: "rest" },
        face: { eyes: "open", wink, brows: tap ? "up" : "soft", ...mouthFor("dad", t, "grin"), blink: wink ? 0 : blinkAt(t, 15) },
      });
    });
  }),

  // S24 — "And there you are in aisle seven,"
  scene("S24", (c) => {
    push(c, 1.18, 1.0, 0, 0, -380, 0, ease.inOut);
    const t = c.t;
    c.layer(1, () => {
      const g = c.g;
      aisle(g, c.scale, 5);
      const z = 2.3;
      const [fx, fy] = proj(540, 1800, z);
      leadsBox(g, fx, fy, 1.1 / z, 9 / Math.sqrt(z));
      drawChar(g, SON, { x: fx, y: fy - 4 / z, s: 1.4 / z, legs: "sit", tilt: 8, nod: 8, phone: { side: 1, kind: "mobile" }, armL: { to: [-60, -250], hand: "rest" }, face: { eyes: "down", brows: "sad", mouth: "frown", blink: blinkAt(t, 16) }, bob: breathe(t, 2) });
      const sp = proj(540, 180, 1.25);
      aisleSign(g, sp[0], sp[1], 1.15, 9, "7", "LIGHTING");
    });
  }),

  // S25 — "crying into a four-pack of energy-saving bulbs."
  scene("S25", (c) => {
    push(c, 1.0, 1.08, 0, 0, 0, -40);
    const t = c.t;
    const sob = Math.floor(t * 12 / 3) % 2;
    c.layer(0.55, () => shopWall(c.g, c.scale, 1500, 10));
    c.layer(1, () => {
      const g = c.g;
      const p = drawChar(g, SON, {
        x: 540, y: 2500, s: 2.4, legs: "sit", bob: sob ? -8 : 0, tilt: 5, nod: 14,
        phone: { side: 1, kind: "mobile" }, armL: { to: [-10, -330], hand: "none" },
        face: { eyes: "closed", brows: "worried", mouth: "wobble", tears: clamp(0.4 + c.lt / 2), blush: 1.4 },
      });
      g.save();
      void p;
      g.translate(470, 1730 + (sob ? -8 : 0));
      g.rotate(-0.12);
      fourPack(g, 0, 0, 1.25, 11);
      // fingers over the top of the pack
      for (let i = 0; i < 3; i++) ink(g, () => rr(g, -170 + i * 52, -200, 44, 80, 20), SON.skin, 11);
      g.restore();
    });
  }),

  // S26 — "Because all those years, you thought he needed a hand."
  scene("S26", (c) => {
    memory(c);
    c.grade.gain = 0.86;
    c.grade.tint = [0.95, 0.96, 1.08];
    push(c, 1.0, 1.12, 0, 60, 0, -40);
    const t = c.t, lt = c.lt;
    c.layer(0.6, () => {
      study(c.g, c.scale);
      wallClock(c.g, 820, 560, 90, 8 + lt / 60, Math.floor(t) % 60, 7);
    });
    c.layer(1, () => {
      const g = c.g;
      glow(g, 980, 900, 560, "#ffc36a", 0.25);
      drawChar(g, DAD, {
        x: 640, y: 1570, s: 1.5, legs: "sit", tilt: -3, turn: -0.4, bob: breathe(t, 2),
        // the computer is fine; he drums his fingers and keeps glancing at the phone that doesn't ring
        armL: { to: [-230, -280], hand: "rest" }, armR: { to: [90, Math.floor(lt * 6) % 2 ? -262 : -276], hand: "rest" },
        face: { eyes: "half", look: lt > 1.3 && lt < 2.6 ? [1, 0.4] : [-1, 0.2], brows: "soft", mouth: "flat", blink: blinkAt(t, 17) },
      });
      desk(g, 1360, 10);
      crt(g, 290, 1380, 0.95, 10, (x, y, w, h) => desktop(g, x, y, w, h), 0.8);
      rotaryPhone(g, 960, 1380, 0.6, "#e9dcc0", 8, true);
      ink(g, () => smooth(g, [[500, 1372], [540, 1340], [586, 1346], [588, 1380]], true, 0.6), "#e6dcc4", 7);
    });
  }),

  // S27 — "He just needed an excuse."
  scene("S27", (c) => {
    memory(c);
    push(c, 1.0, 1.06);
    const t = c.t, lt = c.lt;
    const pull = lt > 0.75;
    c.layer(0.6, () => study(c.g, c.scale, 1400));
    c.layer(1, () => {
      const g = c.g;
      glow(g, 980, 900, 560, "#ffc36a", 0.25);
      const glance = lt < 0.75 ? (Math.floor(lt * 4) % 2 ? 1 : -1) : 0;
      const up = tw(lt, 0.75, 1.0, ease.back);
      const p = drawChar(g, DAD, {
        x: 600, y: 1800, s: 1.9, legs: "sit", tilt: pull ? -4 : 2, turn: glance * 0.35, bob: breathe(t, 2),
        armL: pull ? { to: [lerp(-200, -230, up), lerp(-300, -560, up)], hand: "grip" } : { to: [-200, -300], hand: "rest" },
        armR: { to: [80, -260], hand: "rest" },
        face: { eyes: "open", look: [glance, 0], wink: lt > c.cue("excuse") - 0.1, brows: pull ? "up" : "neutral", mouth: pull ? "smirk" : "flat", blink: blinkAt(t, 18) },
      });
      if (pull) {
        // the keyboard plug, yanked out, its cable dropping to the desk
        const [hx, hy] = p.wristL;
        line(g, [[hx - 20, hy + 40], [hx - 60, hy + 260], [hx - 20, 1620]], 16);
        line(g, [[hx - 20, hy + 40], [hx - 60, hy + 260], [hx - 20, 1620]], 8, "#e6dcc4");
        ink(g, () => rr(g, hx - 48, hy - 20, 56, 70, 10), "#c9a64a", 9);
        for (const dx of [-36, -12]) line(g, [[hx + dx, hy - 20], [hx + dx, hy - 50]], 8, "#c9ccd4", false);
        if (lt < 1.3) for (let i = 0; i < 3; i++) line(g, [[hx + 40, hy - 80 + i * 40], [hx + 80, hy - 100 + i * 50]], 8, INK, false);
      }
      desk(g, 1640, 11);
      crt(g, 150, 1650, 0.85, 10, (x, y, w, h) => (pull ? screenError(g, x, y, w, h, 6) : desktop(g, x, y, w, h)), 0.6);
    });
  }),

  // S28 — "You hear a little click,"
  scene("S28", (c) => {
    push(c, 1.0, 1.05);
    const t = c.t, lt = c.lt;
    const ck = c.cue("click");
    c.layer(0.45, () => {
      nightSky(c.g, t, true, 16);
      glider(c.g, lt, 1180, 360, -120, 560, c.dur * 1.4, 0.9, 6);
    });
    c.layer(0.8, () => cloudBank(c.g, 1500, t, undefined, 6));
    c.layer(1, () => {
      const g = c.g;
      sideTable(g, 540, 1900, 2.4, 12);
      rotaryPhone(g, 540, 1446, 2.0, "#e9dcc0", 12);
      const d = 1 - tw(lt, 0, ck - 0.05, ease.inOut);
      const hy = 1446 - 2.0 * 104 - d * 360;
      // the handset coming down onto the cradle, Dad's hand on it
      g.save();
      g.translate(540, hy);
      g.scale(2.0, 2.0);
      const L = 12 / 2;
      const col = "#e9dcc0";
      ink(g, () => smooth(g, [[-110, 0], [-80, -20], [80, -20], [110, 0], [96, 12], [70, 0], [-70, 0], [-96, 12]], true, 0.7), col, L);
      ink(g, () => ell(g, -96, 4, 28, 18), col, L);
      ink(g, () => ell(g, 96, 4, 28, 18), col, L);
      ink(g, () => tube(g, [[260, -280], [120, -120], [40, -40]], 80, 70, false), DAD.top, L);
      ink(g, () => smooth(g, [[-30, -40], [10, -56], [50, -44], [56, -10], [20, 6], [-24, 2]], true, 0.9), DAD.skin, L);
      for (const x of [-14, 6, 26]) line(g, [[x, -6], [x + 4, 6]], L * 0.5);
      g.restore();
      if (lt >= ck - 0.05 && lt < ck + 0.4)
        for (let i = 0; i < 6; i++) {
          const a = Math.PI + (i / 5) * Math.PI;
          line(g, [[540 + Math.cos(a) * 300, 1250 + Math.sin(a) * 120], [540 + Math.cos(a) * 380, 1250 + Math.sin(a) * 160]], 12, "#fff4dc", false);
        }
      cord(g, [740, 1420], [1200, 2100], 80, 6);
    });
  }),

  // S29 — "the line goes dead."
  scene("S29", (c) => {
    push(c, 1.0, 1.06);
    const t = c.t, lt = c.lt;
    c.layer(0.5, () => {
      shopWall(c.g, c.scale, 1560, 11);
      fill(c.g, () => rr(c.g, -400, -400, W + 800, H + 800, 0), "rgba(40,44,80,0.45)");
    });
    c.layer(1, () => {
      const g = c.g;
      phoneInHand(g, SON, 540, 900, 1.55, "ended", t, { rot: -3 });
      // a single tear lands on the glass
      const fall = span(lt, 0.4, 0.85);
      if (lt > 0.4) {
        const y = lerp(-80, 1000, ease.in(fall));
        if (fall < 1) ink(g, () => smooth(g, [[540, y - 44], [562, y], [556, y + 20], [540, y + 28], [524, y + 20], [518, y]], true, 0.8), "#8fd3ff", 7);
        else {
          ink(g, () => ell(g, 560, 1020, 40, 26), "rgba(143,211,255,0.8)", 5);
          for (let i = 0; i < 5; i++) {
            const a = -Math.PI * 0.9 + i * 0.45;
            fill(g, () => ell(g, 560 + Math.cos(a) * 70, 1020 + Math.sin(a) * 40, 7, 7), "#8fd3ff");
          }
        }
      }
    });
  }),
];
void inside; void poly; void H; void talk; void sideTable; void heldUpright; void shadeOf; void span;
