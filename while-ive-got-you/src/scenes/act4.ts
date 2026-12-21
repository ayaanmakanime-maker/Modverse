/** Act 4 (79 s - end): the drive home, the little brother, and the hall light. */
import type { Scene } from "./base";
import { scene, push, breathe, mouthFor, span, phoneInHand, heldUpright, tw, ease, lerp, clamp } from "./kit";
import { type G, W, H, INK, ink, fill, inside, line, smooth, poly, rr, ell, tube, glow, sparkle, shadeOf, vgrad, stars } from "../draw/flat";
import { drawChar, blinkAt } from "../characters/rig";
import { SON, BRO } from "../characters/cast";
import { nightRoad, nightSky, carInside, kitchen, pendant, hall, moon } from "../sets/sets";
import { carSide, streetLamp, fourPack, paperPlane, bulb, mug } from "../props/props";

/** Car cabin seen from inside: night window, the door, a seat. side = which way the window is. */
function cabin(g: G, t: number, lampX: number) {
  fill(g, () => rr(g, -300, -300, W + 600, H + 600, 0), "#1c1d33");
  // side window: night sky, a passing street-lamp glow
  const win = () => smooth(g, [[-120, 380], [180, 140], [1200, 120], [1200, 980], [-120, 980]], true, 0.3);
  fill(g, win, vgrad(g, 120, 980, [[0, "#121330"], [1, "#2c3366"]]));
  inside(g, win, () => {
    stars(g, 61, 40, -120, 120, 1320, 600, t);
    moon(g, 860, 340, 54, true);
    fill(g, () => smooth(g, [[-200, 980], [-200, 860], [200, 820], [600, 870], [1000, 800], [1300, 860], [1300, 980]], true, 0.8), "#1c1c3c");
    glow(g, lampX, 640, 260, "#ffd98a", 0.5);
  });
  ink(g, win, null, 12);
  fill(g, () => rr(g, -300, 980, W + 600, 1200, 0), "#2b2d46");
  line(g, [[-300, 980], [W + 300, 980]], 12);
}

export const ACT4: Scene[] = [
  // S30 — "On the drive home you pull over, you ring your little brother,"
  scene("S30", (c) => {
    push(c, 1.0, 1.05, 0, 30, 0, 0);
    const t = c.t, lt = c.lt;
    const stop = c.cue("pull") + 0.35;
    const k = ease.out(clamp(lt / stop));
    c.layer(0.4, () => nightSky(c.g, t, false, 23));
    c.layer(1, () => {
      const g = c.g;
      nightRoad(g, c.scale, t);
      streetLamp(g, 860, 1340, 1.25, 10, 1);
      const x = lerp(-420, 560, k);
      carSide(g, x, 1640, 1.0, 10, "#4d9ad6", lt > stop ? (lt - stop) * 1.5 : 0, lt > stop + 0.8 ? 1 : 0);
      if (lt < stop) for (let i = 0; i < 3; i++) line(g, [[x - 360 - i * 30, 1480 + i * 40], [x - 460 - i * 30, 1480 + i * 40]], 8, "rgba(255,255,255,0.5)", false);
    });
  }),

  // S31 — "it's been six months."
  scene("S31", (c) => {
    push(c, 1.0, 1.05);
    const t = c.t, lt = c.lt;
    c.layer(0.5, () => {
      cabin(c.g, t, 300);
      fill(c.g, () => rr(c.g, -400, -400, W + 800, H + 800, 0), "rgba(15,15,35,0.35)");
    });
    c.layer(1, () => {
      glow(c.g, 540, 900, 700, "#9fb4ff", 0.18);
      phoneInHand(c.g, SON, 540, 900, 1.55, lt > 1.2 ? "calling" : "contact", t, { thumb: tw(lt, 0.7, 1.15, ease.inOut) });
    });
  }),

  // S32 — "He answers a bit worried, you all right mate, what's up?"
  scene("S32", (c) => {
    push(c, 1.0, 1.06, 0, 0, 0, -30);
    const t = c.t, lt = c.lt;
    c.layer(0.6, () => kitchen(c.g, c.scale));
    c.layer(1, () => {
      const g = c.g;
      pendant(g, 540, 80, 1.3, 10, 1);
      const answer = tw(lt, 0, 0.5, ease.back);
      drawChar(g, BRO, {
        x: 540, y: 2420, s: 2.2, bob: breathe(t, 4), tilt: lt > 2 ? -5 : -2, turn: 0.05,
        phone: answer > 0.5 ? { side: -1, kind: "mobile", color: "#e0574a" } : undefined,
        armL: answer > 0.5 ? {} : { to: [-150, -380], hand: "grip" },
        armR: { to: [40, -440], elbow: "down", hand: "grip", prop: heldUpright((q, lw) => mug(q, -48, 56, 0.85, lw, "#f2b63c")) },
        face: { eyes: "open", brows: "worried", ...mouthFor("bro", t, "frown"), blink: blinkAt(t, 19), look: [0, 0] },
      });
    });
  }),

  // S33 — "You look at the empty passenger seat,"
  scene("S33", (c) => {
    push(c, 1.0, 1.1, 0, 0, 0, 30);
    const t = c.t, lt = c.lt;
    c.layer(0.5, () => cabin(c.g, t, lerp(1100, 200, c.u)));
    c.layer(1, () => {
      const g = c.g;
      // the passenger seat
      ink(g, () => rr(g, 330, 420, 420, 220, 70), "#4a4f6e", 12);
      fill(g, () => rr(g, 500, 640, 80, 90, 0), "#3a3e58");
      ink(g, () => smooth(g, [[180, 760], [240, 700], [840, 700], [900, 760], [900, 1500], [180, 1500]], true, 0.4), "#4a4f6e", 12);
      inside(g, () => smooth(g, [[180, 760], [240, 700], [840, 700], [900, 760], [900, 1500], [180, 1500]], true, 0.4), () => {
        fill(g, () => poly(g, [[160, 680], [300, 680], [260, 1520], [160, 1520]]), shadeOf("#4a4f6e", 0.3));
        for (const x of [400, 680]) line(g, [[x, 760], [x, 1480]], 6, shadeOf("#4a4f6e", 0.25), false);
      });
      ink(g, () => smooth(g, [[120, 1480], [180, 1420], [960, 1420], [1010, 1480], [1010, 1760], [120, 1760]], true, 0.4), "#555a7a", 12);
      // a little warmth on the empty seat
      glow(g, 560, 1150, 380, "#ffc36a", 0.18 + 0.04 * Math.sin(t * 3));
      g.save();
      g.translate(560, 1480);
      g.rotate(-0.08);
      fourPack(g, 0, -150, 1.05, 11);
      g.restore();
      paperPlane(g, 640, 1250, 1.6, -14, 9);
      if (lt > 1.0) sparkle(g, 720, 1160, 26, "#fff3c4", clamp((lt - 1.0) * 2));
      // seat belt
      line(g, [[820, 520], [760, 1100], [700, 1430]], 26, INK, false);
      line(g, [[820, 520], [760, 1100], [700, 1430]], 14, "#2a2c40", false);
    });
  }),

  // S34 — "you smile. You say listen, while I've got you."
  scene("S34", (c) => {
    push(c, 1.0, 1.07);
    const t = c.t, lt = c.lt;
    const smile = lt > c.cue("smile") - 0.05;
    c.layer(0.5, () => cabin(c.g, t, lerp(300, 900, c.u)));
    c.layer(1, () => {
      const g = c.g;
      // driver's seat behind him
      ink(g, () => rr(g, 260, 560, 520, 300, 80), "#4a4f6e", 12);
      ink(g, () => smooth(g, [[160, 900], [220, 820], [860, 820], [920, 900], [920, 2100], [160, 2100]], true, 0.4), "#4a4f6e", 12);
      drawChar(g, SON, {
        x: 540, y: 2480, s: 2.3, legs: "none", bob: breathe(t, 3), tilt: smile ? -4 : 2, turn: -0.15,
        phone: { side: 1, kind: "mobile" }, armL: { to: [-150, -300], hand: "rest" },
        face: { eyes: smile ? (lt < 2.0 ? "happy" : "open") : "down", brows: "soft", ...mouthFor("son", t, smile ? "smile" : "flat"), tears: smile ? 0 : 0.25, blink: blinkAt(t, 20) },
      });
      // steering wheel in the foreground
      g.save();
      g.lineWidth = 70;
      g.strokeStyle = INK;
      g.beginPath();
      g.ellipse(-60, 1900, 420, 400, 0, -1.2, 0.6);
      g.stroke();
      g.lineWidth = 50;
      g.strokeStyle = "#30324a";
      g.stroke();
      g.restore();
    });
  }),

  // S35 — "Do you know anything about light bulbs?"
  scene("S35", (c) => {
    push(c, 1.04, 1.0, 0, 0, -20, 0);
    const t = c.t, lt = c.lt;
    const laugh = lt > 1.75;
    c.layer(0.6, () => kitchen(c.g, c.scale));
    c.layer(1, () => {
      const g = c.g;
      pendant(g, 540, 80, 1.3, 10, 1);
      drawChar(g, BRO, {
        x: 540, y: 2440, s: 2.25, bob: laugh ? (Math.floor(t * 12) % 2 ? -8 : 0) : breathe(t, 3), tilt: laugh ? -7 : lt > 0.6 ? 6 : 0, turn: 0.05,
        phone: { side: -1, kind: "mobile", color: "#e0574a" },
        armR: { to: [40, -440], elbow: "down", hand: "grip", prop: heldUpright((q, lw) => mug(q, -48, 56, 0.85, lw, "#f2b63c")) },
        face: laugh
          ? { eyes: "happy", brows: "up", mouth: "laugh", open: Math.floor(t * 12) % 2 ? 1 : 0.6 }
          : { eyes: "open", look: lt > 0.6 ? [0.2, -1] : [0, 0], brows: "up", mouth: lt > 0.6 ? "smirk" : "flat", blink: blinkAt(t, 21) },
      });
    });
  }),

  // S36 — music to the end: the hall light comes on.
  scene("S36", (c) => {
    const t = c.t, lt = c.lt;
    const on = 1.25;
    const L = clamp((lt - on) / 0.25);
    push(c, 1.1, 1.0, 0, 0, -60, 0, ease.inOut);
    if (lt > c.dur - 0.7) {
      c.grade.fade = clamp((lt - (c.dur - 0.7)) / 0.7) * 0.85;
    }
    c.layer(0.7, () => hall(c.g, c.scale, L));
    c.layer(1, () => {
      const g = c.g;
      const bx = 455, by = 600;
      line(g, [[bx, -300], [bx, by - 150]], 10);
      ink(g, () => rr(g, bx - 22, by - 160, 44, 40, 8), "#f4ead8", 9);
      if (L > 0) {
        glow(g, bx, by - 70, 900, "#ffcf7a", 0.42 * L);
        if (lt < on + 0.5) for (let i = 0; i < 10; i++) {
          const a = (i / 10) * Math.PI * 2;
          line(g, [[bx + Math.cos(a) * 150, by - 70 + Math.sin(a) * 150], [bx + Math.cos(a) * 220, by - 70 + Math.sin(a) * 220]], 10, "#fff4c8", false);
        }
      }
      const twist = lt < on ? (Math.floor(t * 6) % 2 ? 14 : -10) : 0;
      // the bulb in the socket, then the step stool, Sam on it, Robbie holding it
      g.save();
      g.translate(bx, by - 120);
      g.rotate(Math.PI + (twist * Math.PI) / 180);
      bulb(g, 0, 0, 1.0, "classic", L, 8);
      g.restore();
      // stool
      ink(g, () => rr(g, 510, 1330, 260, 36, 8), "#e0574a", 10);
      for (const x of [530, 730]) ink(g, () => poly(g, [[x, 1366], [x + 20, 1366], [x + (x < 640 ? -10 : 40), 1600], [x + (x < 640 ? -30 : 20), 1600]]), "#c9463c", 9);
      ink(g, () => rr(g, 520, 1470, 240, 26, 6), "#e0574a", 8);
      const reach = L > 0 ? tw(lt, on + 0.3, on + 0.8, ease.inOut) : 0;
      drawChar(g, SON, {
        x: 640, y: 1335, s: 1.2, bob: breathe(t, 2),
        tilt: -8, turn: 0.1,
        armL: L > 0 && reach > 0.5 ? { a: 12, b: 10 } : { to: [-150 + (twist > 0 ? 6 : 0), -670], hand: "grip", elbow: "out" },
        armR: { a: 14, b: 12 },
        face: { eyes: L > 0 ? (lt > on + 0.6 ? "happy" : "wide") : "open", look: L > 0 && lt > on + 0.6 ? [0, 0] : [-0.6, -1], brows: L > 0 ? "up" : "neutral", mouth: L > 0 ? "grin" : "flat", blink: blinkAt(t, 22) },
      });
      const cheer = L > 0 && lt > on + 0.4;
      drawChar(g, BRO, {
        x: 300, y: 1610, s: 1.15, bob: cheer ? (Math.floor(t * 6) % 2 ? -10 : 0) : breathe(t, 2), tilt: 6, turn: 0.3,
        armR: { to: [170, -330], hand: "grip" },
        armL: cheer ? { to: [-160, -800], hand: "open" } : { a: 10, b: 8 },
        face: { eyes: cheer ? "happy" : "open", look: [0.5, -1], brows: "up", mouth: cheer ? "laugh" : "o", open: 0.5, blink: blinkAt(t, 23) },
      });
    });
  }),
];
void tube; void poly; void H; void span; void carInside; void bulb;
