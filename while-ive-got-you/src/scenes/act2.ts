/** Act 2 (23.75 - 51.5 s): sitting down in the aisle, a minute left, and the Sunday calls remembered. */
import type { Scene } from "./base";
import { scene, push, breathe, mouthFor, span, heldUpright, memory, tw, ease, lerp, clamp, talk } from "./kit";
import { type G, W, H, INK, ink, fill, inside, line, smooth, poly, rr, ell, tube, glow, text, shadeOf } from "../draw/flat";
import { drawChar, blinkAt } from "../characters/rig";
import { SON, DAD } from "../characters/cast";
import { shopWall, nightSky, cloudBank, moon, armchair, sideTable, rotaryPhone, samFlat, study, desk, wallClock, crt, screenError, calendar } from "../sets/sets";
import { leadsBox, cord, mobile, ringMarks, sofa, tv, screenJapan, mug, paperPlane } from "../props/props";
import { SIGN, UI } from "../render/fonts";

function desktop(g: G, x: number, y: number, w: number, h: number) {
  fill(g, () => rr(g, x, y, w, h, 0), "#3f9ad0");
  fill(g, () => ell(g, x + w * 0.5, y + h * 1.1, w * 0.8, h * 0.5), "#59b07a");
  for (let i = 0; i < 3; i++) {
    ink(g, () => rr(g, x + 20, y + 20 + i * 60, 40, 34, 4), ["#f2b63c", "#f4efe2", "#e0574a"][i], 3);
  }
  fill(g, () => rr(g, x, y + h - 26, w, 26, 0), "#d8dbe6");
}

export const ACT2: Scene[] = [
  // S10 — "You sit down on a box of extension leads."
  scene("S10", (c) => {
    push(c, 1.0, 1.05, 0, 0, 0, 40);
    const t = c.t, lt = c.lt;
    c.layer(0.55, () => shopWall(c.g, c.scale, 1500, 8));
    c.layer(1, () => {
      const g = c.g;
      fill(g, () => ell(g, 540, 1740, 300, 34), "rgba(21,21,43,0.18)");
      leadsBox(g, 540, 1740, 1.1, 9);
      const sd = c.cue("sit") + 0.15;
      const sitting = lt >= sd;
      const drop = lt >= sd && lt < sd + 0.17 ? -70 : 0;
      drawChar(g, SON, {
        x: 540, y: sitting ? 1740 + drop : 1760, s: 1.4, legs: sitting ? "sit" : "stand", bob: sitting ? breathe(t, 3) : 0,
        tilt: sitting ? 3 : 0, phone: { side: 1, kind: "mobile" },
        armL: sitting ? { to: [-70, -250], hand: "rest" } : { a: 10, b: 8 },
        face: { eyes: sitting ? "down" : "open", brows: "sad", mouth: "flat", blink: blinkAt(t, 6) },
      });
    });
  }),

  // S11 — "You ask him how long you've got."
  scene("S11", (c) => {
    push(c, 1.0, 1.08, 0, 0, 0, -50);
    const t = c.t, lt = c.lt;
    c.layer(0.55, () => shopWall(c.g, c.scale, 1500, 8));
    c.layer(1, () => {
      const asking = lt > c.cue("howlong") - 0.4 && lt < c.cue("howlong") + 0.9;
      const k = Math.floor(t * 12) % 3;
      drawChar(c.g, SON, {
        x: 540, y: 2520, s: 2.45, legs: "sit", bob: breathe(t, 3), tilt: 4, turn: -0.05,
        phone: { side: 1, kind: "mobile" }, armL: { to: [-60, -250], hand: "rest" },
        face: { eyes: "sad", brows: "worried", mouth: asking ? "talk" : "frown", open: asking ? [0.2, 0.55, 0.35][k] : 0, well: 0.5, look: [0, 0.3], blink: blinkAt(t, 7) },
      });
    });
  }),

  // S12 — "He says about a minute,"
  scene("S12", (c) => {
    push(c, 1.0, 1.05);
    const t = c.t, lt = c.lt;
    c.layer(0.45, () => {
      nightSky(c.g, t, true, 13);
      moon(c.g, 860, 420, 110);
    });
    c.layer(0.8, () => cloudBank(c.g, 1640, t, undefined, 4));
    c.layer(1, () => {
      const g = c.g;
      armchair(g, 540, 1980, 1.75, "#9a4b3c", 11);
      const up = tw(lt, 0.2, 0.7, ease.back);
      drawChar(g, DAD, {
        x: 540, y: 1900, s: 1.75, legs: "sit", bob: breathe(t, 3), tilt: 3,
        phone: { side: 1, kind: "handset" },
        armL: { to: [lerp(-120, -175, up), lerp(-300, -620, up)], hand: up > 0.5 ? "point" : "rest" },
        face: { eyes: "open", brows: "sad", ...mouthFor("dad", t, "smile"), blink: blinkAt(t, 8) },
      });
    });
  }),

  // S13 — "and you think a minute."
  scene("S13", (c) => {
    push(c, 1.0, 1.1);
    const t = c.t;
    c.layer(0.6, () => {
      const g = c.g;
      fill(g, () => rr(g, -300, -300, W + 600, H + 600, 0), "#dfe6e4");
      for (let i = 0; i < 3; i++) {
        ink(g, () => rr(g, -100 + i * 460, 120, 320, 34, 14), "#fbfff6", 7);
        glow(g, 60 + i * 460, 140, 260, "#ffffff", 0.45);
      }
      fill(g, () => rr(g, -300, 1500, W + 600, 900, 0), "#cfd6d6");
      line(g, [[-300, 1500], [W + 300, 1500]], 8);
    });
    c.layer(1, () => {
      const g = c.g;
      line(g, [[540, -200], [540, 470]], 10);
      wallClock(g, 540, 900, 400, 4 + 59 / 60, Math.floor(t) % 60, 16);
      // tick marks pulse beside the second hand on each new second
      if ((t % 1) < 0.17) for (const sg of [-1, 1]) line(g, [[540 + sg * 440, 640], [540 + sg * 490, 600]], 12, INK, false);
    });
  }),

  // S14 — "I've spent longer than that trying to get off the phone to you."
  scene("S14", (c) => {
    memory(c);
    push(c, 1.0, 1.05);
    const t = c.t, lt = c.lt;
    c.layer(0.6, () => {
      samFlat(c.g, c.scale);
      wallClock(c.g, 300, 520, 110, 6 + lt * 2.5, (lt * 600) % 60, 8);
    });
    c.layer(1, () => {
      const g = c.g;
      sofa(g, 540, 1720, 1.35, "#e07b54", 10);
      const ext = tw(lt, 0, 0.5, ease.out);
      drawChar(g, SON, {
        x: 470, y: 1690, s: 1.45, legs: "sit", lean: -3, tilt: -6, bob: breathe(t, 3),
        armR: { to: [lerp(140, 270, ext), lerp(-400, -560, ext)], hand: "grip", elbow: "out", prop: heldUpright((q, lw) => mobile(q, 0, -50, 0.22, "calling", t, lw)) },
        armL: { to: [-80, -260], hand: "rest" },
        face: { eyes: "half", look: [0.4, -1], brows: "neutral", mouth: "flat", blink: 0 },
      });
      // Dad going on and on: a speech balloon of squiggles that keeps growing
      const grow = clamp(lt / 2.6);
      const bx = 800, by = 760;
      const bw = lerp(160, 260, grow), bh = lerp(110, 230, grow);
      ink(g, () => smooth(g, [[bx - bw, by], [bx - bw * 0.7, by - bh], [bx + bw * 0.7, by - bh], [bx + bw, by], [bx + bw * 0.6, by + bh * 0.8], [bx - 40, by + bh * 0.85], [bx - 120, by + bh * 1.4], [bx - 120, by + bh * 0.7], [bx - bw * 0.8, by + bh * 0.6]], true, 0.9), "#fff8ea", 9);
      const lines = Math.floor(1 + grow * 4.99);
      for (let i = 0; i < lines; i++) {
        const yy = by - bh * 0.55 + i * bh * 0.32;
        const pts: [number, number][] = [];
        for (let k = 0; k <= 10; k++) pts.push([bx - bw * 0.65 + k * bw * 0.13, yy + (k % 2 ? -9 : 9) + Math.sin(t * 6 + i) * 3]);
        line(g, pts, 6, "#6a6f8a", false);
      }
    });
  }),

  // S15 — "He used to ring every Sunday, just as the football started."
  scene("S15", (c) => {
    memory(c);
    push(c, 1.0, 1.04);
    const t = c.t, lt = c.lt;
    const ring = lt > 0.25;
    c.layer(0.6, () => {
      samFlat(c.g, c.scale);
      calendar(c.g, 300, 560, 1.0, 8, "SUN", "14");
    });
    c.layer(1, () => {
      const g = c.g;
      sofa(g, 600, 1640, 1.3, "#e07b54", 10);
      glow(g, 140, 1250, 520, "#7fe08f", 0.18 + (Math.floor(t * 12) % 2) * 0.04);
      drawChar(g, SON, {
        x: 610, y: 1610, s: 1.4, legs: "sit", tilt: ring ? 8 : -3, bob: breathe(t, 3), turn: ring ? -0.3 : -0.5,
        armL: { to: [-130, -300], hand: "rest" }, armR: { to: [120, -330], hand: "fist" },
        face: { eyes: ring ? "half" : "open", look: ring ? [-0.6, 0.8] : [-1, 0], brows: ring ? "sad" : "up", mouth: ring ? "frown" : "smile", blink: blinkAt(t, 9) },
      });
    });
    c.layer(1.25, () => {
      const g = c.g;
      // TV at the left edge, coffee table with the buzzing phone in the foreground
      tv(g, 130, 1180, 460, 330, 10, t);
      ink(g, () => rr(g, 260, 1800, 700, 60, 16), "#8a5a3c", 10);
      fill(g, () => rr(g, 280, 1860, 660, 300, 0), "#6e452e");
      const k = ring ? (Math.floor(t * 12) % 2 ? 6 : -6) : 0;
      g.save();
      g.translate(620 + k, 1760);
      g.scale(1, 0.55);
      mobile(g, 0, 0, 0.42, "incoming", t, 9, 90);
      g.restore();
      if (ring) ringMarks(g, 620, 1760, 300, 120, t, 8, "#fff4dc");
    });
  }),

  // S16 — "Always something wrong with the computer."
  scene("S16", (c) => {
    memory(c);
    push(c, 1.0, 1.05);
    const t = c.t, lt = c.lt;
    c.layer(0.6, () => study(c.g, c.scale));
    c.layer(1, () => {
      const g = c.g;
      drawChar(g, DAD, {
        x: 700, y: 1570, s: 1.5, legs: "sit", tilt: -4, turn: -0.35, bob: breathe(t, 3),
        phone: { side: 1, kind: "handset" },
        armL: { to: [-210, -300], hand: "rest" },
        face: { eyes: "open", look: [-1, 0.3], brows: "worried", mouth: lt > 1.2 ? "o" : "frown", open: 0.3, blink: blinkAt(t, 10) },
      });
      desk(g, 1360, 10);
      crt(g, 300, 1380, 0.95, 10, (x, y, w, h) => screenError(g, x, y, w, h, 6));
      const sock = rotaryPhone(g, 960, 1380, 0.6, "#e9dcc0", 8);
      cord(g, [870, 1140], sock, 120, 4);
      ink(g, () => smooth(g, [[520, 1372], [560, 1344], [600, 1350], [600, 1380]], true, 0.6), "#e6dcc4", 7);
    });
  }),

  // S17 — "Dad, press escape. Dad, that's the space bar."
  scene("S17", (c) => {
    memory(c);
    c.cam.z = 1.0;
    const t = c.t, lt = c.lt;
    const sp = c.cue("space");
    const pressing = lt >= sp - 0.1;
    c.layer(1, () => {
      const g = c.g;
      fill(g, () => rr(g, -300, -300, W + 600, H + 600, 0), "#9a6a48");
      for (let y = -300; y < H + 300; y += 140) line(g, [[-300, y], [W + 300, y + 40]], 5, shadeOf("#9a6a48", 0.12), false);
      // the keyboard, close
      ink(g, () => rr(g, -80, 520, W + 160, 1060, 40), "#e6dcc4", 14);
      const key = (x: number, y: number, w: number, label: string, down = false) => {
        ink(g, () => rr(g, x, y + (down ? 14 : 0), w, 150 - (down ? 14 : 0), 18), down ? "#d8ceb4" : "#f7f1e3", 10);
        if (!down) fill(g, () => rr(g, x + 8, y + 118, w - 16, 18, 8), "#e2d8c0");
        if (label) text(g, label, x + w / 2, y + 62 + (down ? 10 : 0), label.length > 3 ? 44 : 50, SIGN, "#4a4d60");
      };
      key(-20, 600, 190, "Esc");
      const row1 = ["F1", "F2", "F3", "F4", "F5"];
      row1.forEach((l, i) => key(200 + i * 180, 600, 160, l));
      const row2 = ["Q", "W", "E", "R", "T", "Y"];
      row2.forEach((l, i) => key(-40 + i * 190, 790, 170, l));
      const row3 = ["A", "S", "D", "F", "G", "H"];
      row3.forEach((l, i) => key(10 + i * 190, 980, 170, l));
      key(-40, 1170, 230, "Ctrl");
      key(210, 1170, 680, "", pressing);
      key(910, 1170, 230, "Alt");
      text(g, "space", 550, 1250 + (pressing ? 10 : 0), 40, UI, "#9a9cae");
      if (pressing && lt < sp + 0.4) for (let i = 0; i < 5; i++) {
        const a = Math.PI + (i / 4) * Math.PI;
        line(g, [[550 + Math.cos(a) * 380, 1260 + Math.sin(a) * 140], [550 + Math.cos(a) * 450, 1260 + Math.sin(a) * 175]], 10, INK, false);
      }
      // Dad's pointing hand: searches, drifts toward Esc, then jabs the space bar
      const wander: [number, number][] = [[760, 780], [600, 900], [380, 720], [200, 640], [120, 660], [300, 760]];
      let hx: number, hy: number;
      if (!pressing) {
        const f = lt * 2.4;
        const i = Math.floor(f) % wander.length, j = (i + 1) % wander.length;
        const u = ease.inOut(f - Math.floor(f));
        hx = lerp(wander[i][0], wander[j][0], u);
        hy = lerp(wander[i][1], wander[j][1], u) + 30;
      } else {
        const u = tw(lt, sp - 0.1, sp + 0.05, ease.in);
        hx = lerp(600, 560, u);
        hy = lerp(1060, 1215, u);
      }
      // (hx, hy) is the fingertip; the arm comes in from the top right
      const A = 2.15, K = 3.2;
      g.save();
      g.translate(hx - Math.cos(A) * 78 * K, hy - Math.sin(A) * 78 * K);
      g.rotate(A);
      g.scale(K, K);
      const lw = 11 / 3.2;
      ink(g, () => tube(g, [[-300, 0], [-120, 0], [-10, 0]], 80, 70, false), DAD.top, lw);
      ink(g, () => tube(g, [[-26, 0], [-4, 0]], 72, 70, false), shadeOf(DAD.top, 0.16), lw);
      ink(g, () => tube(g, [[30, -8], [54, -10], [78, -12]], 16, 14), DAD.skin, lw);
      ink(g, () => smooth(g, [[0, -20], [24, -24], [44, -14], [46, 6], [38, 20], [14, 22], [0, 14]], true, 0.9), DAD.skin, lw);
      line(g, [[30, -6], [36, 6]], lw * 0.5);
      line(g, [[22, -10], [26, 4]], lw * 0.5);
      g.restore();
    });
  }),

  // S18 — "Dad, how the hell have you opened a map of Japan?"
  scene("S18", (c) => {
    memory(c);
    push(c, 1.0, 1.08, 0, -20, 0, 0);
    const t = c.t, lt = c.lt;
    c.layer(0.6, () => study(c.g, c.scale, 1500));
    c.layer(1, () => {
      const g = c.g;
      const peek = tw(lt, 0.3, 0.9, ease.back);
      drawChar(g, DAD, {
        x: lerp(1200, 860, peek), y: 840 + 598 * 1.7, s: 1.7, hideBody: true, tilt: -12, turn: -0.5,
        face: { eyes: "wide", look: [-1, 0.2], brows: "up", mouth: lt > c.cue("japan") ? "grin" : "o", open: 0.5, blink: blinkAt(t, 11) },
      });
      crt(g, 430, 1780, 1.9, 14, (x, y, w, h) => screenJapan(g, x, y, w, h, 6, 1), 1);
      ink(g, () => rr(g, -200, 1720, W + 400, 300, 0), "#9a6a48", 12);
    });
  }),

  // S19 — "And every week you'd fix it."
  scene("S19", (c) => {
    memory(c);
    c.cam.z = 1.02;
    const t = c.t, lt = c.lt;
    c.layer(0.6, () => samFlat(c.g, c.scale));
    c.layer(1, () => {
      const g = c.g;
      const dates = ["14", "21", "28", "4", "11", "18", "25"];
      const per = 0.3;
      const i = Math.min(dates.length - 1, Math.floor(lt / per));
      const f = (lt - i * per) / per;
      const flip = i < dates.length - 1 ? clamp(f * 1.6) : 0;
      calendar(g, 540, 820, 2.6, 12, "SUN", flip > 0 ? dates[i + 1] : dates[i]);
      if (flip > 0 && flip < 1) {
        // the old page lifting up and over the rings
        g.save();
        g.translate(540, 820 - 56 * 2.6);
        g.scale(2.6, 2.6 * (1 - flip));
        ink(g, () => rr(g, -100, 0, 200, 176, 6), "#fffaf0", 12 / 2.6);
        text(g, dates[i], 0, 76, 110, SIGN, INK);
        g.restore();
      }
      // a tick for every fix
      for (let k = 0; k < i; k++) {
        const x = 200 + k * 120;
        line(g, [[x, 1480], [x + 24, 1510], [x + 70, 1440]], 14, "#52c27a", false);
      }
      // the phone on the shelf below, buzzing each Sunday
      ink(g, () => rr(g, 330, 1640, 420, 26, 8), "#f4ead8", 9);
      const buzz = f < 0.5;
      g.save();
      g.translate(540 + (buzz ? (Math.floor(t * 12) % 2 ? 5 : -5) : 0), 1620);
      g.scale(1, 0.5);
      mobile(g, 0, 0, 0.32, buzz ? "incoming" : "off", t, 8, 90);
      g.restore();
      if (buzz) ringMarks(g, 540, 1600, 220, 90, t, 7, "#fff4dc");
    });
  }),

  // S20 — "Every week he'd say, while I've got you, son, how's things?"
  scene("S20", (c) => {
    memory(c);
    push(c, 1.0, 1.06, 0, 0, 0, -20);
    const t = c.t;
    c.layer(0.6, () => study(c.g, c.scale));
    c.layer(1, () => {
      const g = c.g;
      glow(g, 760, 820, 640, "#ffc36a", 0.22);
      crt(g, 230, 1420, 0.8, 9, (x, y, w, h) => desktop(g, x, y, w, h), 0.4);
      drawChar(g, DAD, {
        x: 650, y: 1720, s: 1.75, legs: "sit", lean: 5, tilt: 6, bob: breathe(t, 3),
        phone: { side: 1, kind: "handset" },
        armL: { to: [-150, -340], hand: "grip", prop: heldUpright((q, lw) => mug(q, -50, 58, 0.9, lw, "#e0574a", t)) },
        face: { eyes: talk("dad", t) > 0.05 ? "happy" : "open", brows: "soft", ...mouthFor("dad", t, "smile"), blink: blinkAt(t, 12) },
      });
      desk(g, 1500, 11);
      paperPlane(g, 860, 1480, 0.9, -6, 7);
    });
  }),
];
void inside; void poly; void cloudBank; void sideTable; void H; void span; void talk;
