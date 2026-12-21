/** Act 1 (0 - 23.75 s): the call in the lighting aisle. */
import type { Scene } from "./base";
import { scene, push, breathe, mouthFor, span, phoneInHand, heldUpright, sweat, tw, ease, lerp, clamp } from "./kit";
import { type G, W, H, INK, ink, fill, inside, line, smooth, poly, rr, ell, glow, sparkle, text } from "../draw/flat";
import { drawChar, blinkAt } from "../characters/rig";
import { SON, DAD } from "../characters/cast";
import { shopWall, aisle, proj, nightSky, cloudBank, moon, dadRoom, picture, armchair, sideTable, rotaryPhone, floorLamp, aisleSign } from "../sets/sets";
import { bulb, cord, paperPlane, shelfFront, bulbBox } from "../props/props";
import { cached } from "./base";
import { SIGN } from "../render/fonts";

const softFocus = (g: G, a = 0.4) => fill(g, () => rr(g, -400, -400, W + 800, H + 800, 0), `rgba(232,238,236,${a})`);

/** Dad's place: an armchair on a cloud bank under the stars, his phone on a side table, its cord trailing down into the clouds. */
export function dadSkySet(g: G, t: number, scale: number, chairX = 540, chairY = 1640, s = 1.2) {
  nightSky(g, t, true, 11);
  moon(g, 860, 520, 120);
  void scale;
  cloudBank(g, 1520, t);
  armchair(g, chairX, chairY, s, "#9a4b3c", 9);
}

export const ACT1: Scene[] = [
  // S01 — "Three years after your dad dies,"
  scene("S01", (c) => {
    push(c, 1.0, 1.07, 0, 0, 40, 0);
    c.grade.gain = 0.9;
    c.layer(0.6, () => {
      dadRoom(c.g, c.scale, 0.55);
      picture(c.g, 540, 560, 180, 220, 8, () => {
        fill(c.g, () => rr(c.g, 440, 440, 200, 240, 0), "#f1d6a8");
        // head and shoulders, like a studio portrait: cardigan shoulders, shirt collar, then the head
        ink(c.g, () => smooth(c.g, [[452, 690], [470, 628], [540, 602], [610, 628], [628, 690]], true, 0.6), "#4f7d5c", 6);
        fill(c.g, () => poly(c.g, [[520, 606], [560, 606], [540, 650]]), "#bcd7ee");
        drawChar(c.g, DAD, { x: 540, y: 548 + 598 * 0.46, s: 0.46, hideBody: true, face: { eyes: "happy", mouth: "grin" } });
      });
    });
    c.layer(1, () => {
      const g = c.g;
      floorLamp(g, 150, 1700, 1.25, 0, 9);
      armchair(g, 520, 1720, 1.3, "#9a4b3c", 9);
      // his glasses left on the arm of the chair
      ink(g, () => rr(g, 720, 1305, 60, 40, 12), "rgba(255,255,255,0.15)", 6);
      ink(g, () => rr(g, 790, 1305, 60, 40, 12), "rgba(255,255,255,0.15)", 6);
      line(g, [[780, 1318], [790, 1318]], 6);
      sideTable(g, 900, 1720, 1.25, 9);
      rotaryPhone(g, 900, 1482, 0.85, "#e9dcc0", 8, true);
      paperPlane(g, 960, 1460, 0.75, -10, 6);
      fill(g, () => rr(g, -400, -400, W + 800, H + 800, 0), "rgba(30,30,80,0.18)");
    });
  }),

  // S02 — "you get a phone call from him."
  scene("S02", (c) => {
    push(c, 1.0, 1.05);
    c.layer(0.5, () => {
      shopWall(c.g, c.scale);
      softFocus(c.g, 0.5);
    });
    c.layer(1, () => phoneInHand(c.g, SON, 540, 900, 1.55, "incoming", c.t, { ring: true, jitter: 1 }));
  }),

  // S03 — "And the first thing you say is, dad, which bloody light bulb goes in the hall."
  scene("S03", (c) => {
    push(c, 1.0, 1.06, 0, 30, 0, -40);
    const t = c.t, lt = c.lt;
    c.layer(0.55, () => shopWall(c.g, c.scale));
    c.layer(1, () => {
      const shake = lt > c.cue("bloody") && lt < c.cue("bloody") + 0.45 ? (Math.floor(t * 12) % 2 ? 9 : -9) : 0;
      const lift = tw(lt, 0, 0.6, ease.back);
      drawChar(c.g, SON, {
        x: 560, y: 2420, s: 2.3, bob: breathe(t, 5), tilt: lt > c.cue("dad1") ? -4 : -2, turn: -0.18,
        phone: { side: 1, kind: "mobile" },
        armL: { to: [lerp(-190, -175, lift), lerp(-330, -560, lift)], hand: "grip", prop: heldUpright((g, lw) => bulb(g, 0, 30, 1.15, "classic", 0, lw), shake), elbow: "down" },
        face: {
          eyes: lt < 1.4 ? "open" : "open", look: lt < 1.55 ? [-0.7, -0.4] : [0.1, 0],
          brows: lt > c.cue("bloody") - 0.1 && lt < c.cue("hall") ? "angry" : "worried",
          ...mouthFor("son", t, "frown"), blink: blinkAt(t, 1),
        },
      });
    });
  }),

  // S04 — "Now in your defence, you're in the lighting aisle."
  scene("S04", (c) => {
    push(c, 1.14, 1.0, 0, 0, -30, 0, ease.out);
    const t = c.t;
    c.layer(1, () => {
      const g = c.g;
      aisle(g, c.scale);
      const z = 2.05;
      const [fx, fy] = proj(540, 1800, z);
      // little shadow, then Sam looking up and down the shelves
      fill(g, () => ell(g, fx, fy, 120 / z, 22 / z), "rgba(21,21,43,0.2)");
      const look = Math.floor(c.lt * 1.6) % 2 ? 0.5 : -0.5;
      drawChar(g, SON, { x: fx, y: fy, s: 1.3 / z, turn: look * 0.6, phone: { side: 1, kind: "mobile" }, armL: { a: 12, b: 10 }, face: { eyes: "open", look: [look, -0.6], brows: "worried", mouth: "flat", blink: blinkAt(t, 2) }, bob: breathe(t, 3) });
      const sp = proj(540, 170, 1.55);
      aisleSign(g, sp[0], sp[1], 0.95, 8, "7", "LIGHTING");
    });
  }),

  // S05 — "And there's about 900 of the little bastards."
  scene("S05", (c) => {
    const k = ease.inOut(clamp(c.u));
    c.cam.y = lerp(900, -900, k);
    c.cam.z = 1.04;
    c.layer(1, () => {
      const g = c.g;
      const cv = cached("bulbWall", W + 200, 3800, Math.min(2, c.scale * 1.2), (q) => {
        q.translate(100, 900);
        fill(q, () => rr(q, -100, -900, W + 200, 3800, 0), "#d9d2c3");
        shelfFront(q, -60, -860, W + 120, 1500, 4, 71, 8);
        // pegboard display of every kind of bulb, some lit
        fill(q, () => rr(q, -60, 660, W + 120, 1000, 0), "#efe6d2");
        for (let y = 700; y < 1640; y += 40) for (let x = -40; x < W + 60; x += 40) fill(q, () => ell(q, x, y, 4, 4), "#cfc4ac");
        const kinds = ["classic", "candle", "globe", "spiral", "tube", "flame"] as const;
        for (let r = 0; r < 4; r++)
          for (let i = 0; i < 7; i++) {
            const x = 40 + i * 150 + (r % 2) * 40, y = 880 + r * 230;
            line(q, [[x, y - 150], [x, y - 120]], 6);
            bulb(q, x, y, 0.95, kinds[(i + r * 2) % 6], (i + r) % 3 === 0 ? 1 : 0, 6, (i + r) % 2 ? "screw" : "bayonet");
            ink(q, () => rr(q, x - 26, y + 24, 52, 24, 4), (i + r) % 4 ? "#ffd84a" : "#ff8a6a", 4);
          }
        shelfFront(q, -60, 1700, W + 120, 1200, 3, 72, 8);
      });
      g.drawImage(cv, -100, -900 + 0, W + 200, 3800);
      // the count, hand-lettered on a shelf strip
      const a = span(c.lt, c.cue("nine") - 0.1, c.cue("nine") + 0.3);
      if (a > 0) {
        g.save();
        g.translate(540, -200 + 0);
        g.restore();
      }
    });
  }),

  // S06 — "He says is it a screw?"
  scene("S06", (c) => {
    push(c, 1.0, 1.05, 0, 0, 0, -30);
    const t = c.t, lt = c.lt;
    c.layer(0.45, () => {
      nightSky(c.g, t, true, 11);
      moon(c.g, 860, 480, 130);
    });
    c.layer(0.8, () => cloudBank(c.g, 1560, t));
    c.layer(1, () => {
      const g = c.g;
      armchair(g, 480, 1660, 1.2, "#9a4b3c", 9);
      sideTable(g, 860, 1680, 1.15, 9);
      const sock = rotaryPhone(g, 860, 1462, 0.8, "#e9dcc0", 8);
      cord(g, [sock[0] - 6, sock[1] + 6], [1120, 2100], 80, 5);
      const p = drawChar(g, DAD, {
        x: 480, y: 1600, s: 1.2, legs: "sit", bob: breathe(t, 3), tilt: lt > 0.6 ? 5 : 0,
        phone: { side: 1, kind: "handset" },
        armL: { to: lt > 0.5 ? [-170, -520] : [-120, -280], hand: lt > 0.5 ? "open" : "rest" },
        face: { eyes: "open", brows: "up", ...mouthFor("dad", t, "smile"), blink: blinkAt(t, 3), look: [0.2, 0] },
      });
      cord(g, p.handset!, sock, 160, 4.5);
    });
  }),

  // S07 — "You say I don't know dad, I wasn't particularly close to it."
  scene("S07", (c) => {
    push(c, 1.04, 1.0);
    const t = c.t, lt = c.lt;
    c.layer(0.55, () => shopWall(c.g, c.scale, 1560, 4));
    c.layer(1, () => {
      const peer = lt < 1.25;
      const shrug = span(lt, c.cue("close") - 0.5, c.cue("close"));
      drawChar(c.g, SON, {
        x: 540, y: 2440, s: 2.3, bob: breathe(t, 5) - shrug * 14, tilt: peer ? -6 : 3 + shrug * 3, turn: peer ? -0.3 : 0.05,
        phone: { side: 1, kind: "mobile" },
        armL: peer ? { to: [-118, -600], hand: "grip", prop: heldUpright((g, lw) => bulb(g, 0, 30, 1.15, "classic", 0, lw), 180) } : { to: [-200, -380], hand: "grip", prop: heldUpright((g, lw) => bulb(g, 0, 30, 1.15, "classic", 0, lw)) },
        face: { eyes: peer ? "half" : "open", look: peer ? [-0.8, -0.2] : [0, 0], brows: peer ? "angry" : shrug > 0 ? "up" : "worried", ...mouthFor("son", t, "flat"), blink: blinkAt(t, 4) },
      });
    });
  }),

  // S08 — "He laughs,"
  scene("S08", (c) => {
    c.cam.z = 1.0;
    const t = c.t;
    const jig = Math.floor(t * 12) % 2;
    c.layer(0.45, () => {
      nightSky(c.g, t, true, 12);
      moon(c.g, 180, 600, 110);
    });
    c.layer(0.8, () => cloudBank(c.g, 1700, t, undefined, 3));
    c.layer(1, () => {
      armchair(c.g, 540, 2060, 1.9, "#9a4b3c", 12);
      drawChar(c.g, DAD, {
        x: 540, y: 1980, s: 1.9, legs: "sit", bob: jig ? -12 : 0, tilt: jig ? -9 : -5, lean: jig ? -2 : 0,
        phone: { side: 1, kind: "handset" },
        armL: { to: [-60, -300], hand: "rest" },
        face: { eyes: "happy", mouth: "laugh", brows: "up", open: jig ? 1 : 0.6 },
      });
    });
  }),

  // S09 — "and that's when you realise, oh shit."
  scene("S09", (c) => {
    const t = c.t, lt = c.lt;
    const oh = c.cue("oh");
    const hit = lt >= oh - 0.05;
    c.cam.z = hit ? 1.12 : lerp(1.0, 1.04, clamp(lt / oh));
    c.layer(0.55, () => {
      const g = c.g;
      if (!hit) shopWall(g, c.scale, 1560, 6);
      else {
        fill(g, () => rr(g, -400, -400, W + 800, H + 800, 0), "#d8453a");
        const grow = clamp((lt - oh) / 0.5);
        for (let i = 0; i < 14; i++) {
          const a = (i / 14) * Math.PI * 2 + 0.2;
          const r0 = 520, r1 = 520 + 900 * grow;
          const pts: [number, number][] = [];
          for (let k = 0; k <= 4; k++) {
            const r = lerp(r0, r1, k / 4);
            const wob = (k % 2 ? 1 : -1) * 0.08;
            pts.push([540 + Math.cos(a + wob) * r, 900 + Math.sin(a + wob) * r]);
          }
          line(g, pts, 10, "#fff3e6", false);
        }
        for (let i = 0; i < 9; i++) {
          const a = (i / 9) * Math.PI * 2;
          const r = 820 + (i % 3) * 120;
          g.save();
          g.translate(540 + Math.cos(a) * r, 900 + Math.sin(a) * r);
          g.rotate(a);
          fill(g, () => poly(g, [[0, -60], [70, -10], [30, 50], [-50, 20]]), "#2a1a2e");
          g.restore();
        }
      }
    });
    c.layer(1, () => {
      const g = c.g;
      const realize = lt >= c.cue("realize");
      const p = drawChar(g, SON, {
        x: 540, y: 900 + 598 * 3.3, s: 3.3, tilt: hit ? 0 : realize ? -1 : -4, bob: hit ? 0 : breathe(t, 4),
        phone: { side: 1, kind: "mobile" },
        face: hit
          ? { eyes: "wide", brows: "up", mouth: "o", open: 0.9, look: [0, 0] }
          : realize ? { eyes: "open", brows: "neutral", mouth: "flat", look: [0, 0], blink: blinkAt(t, 5) } : { eyes: "happy", brows: "soft", mouth: "smile" },
      });
      if (hit) sweat(g, p.head[0] - 330, p.head[1] - 170 + clamp((lt - oh) / 0.8) * 60, 2.2, 10);
    });
  }),
];
void inside; void smooth; void sparkle; void text; void SIGN; void bulbBox; void INK; void glow; void dadSkySet; void tw;
