/** Props, all flat vector with the ink outline: phones, cords, bulbs and their boxes, clock, sofa, TV, computer, map, calendar,
 * armchair, clouds, aeroplane, paper aeroplane, car parts, kitchen and hall furniture. Coordinates are design px. */
import { type G, type P, INK, ink, fill, inside, line, smooth, poly, rr, ell, tube, shadeOf, lighter, mix, glow, sparkle, text, vgrad, lgrad } from "../draw/flat";
import { rng } from "../utilities/math";
import { SIGN, UI, HAND } from "../render/fonts";
import { drawChar } from "../characters/rig";
import { DAD, BRO } from "../characters/cast";

const rad = (d: number) => (d * Math.PI) / 180;

/* ---------- phones ---------- */
export type Screen = "incoming" | "ended" | "contact" | "calling" | "off" | "incomingBro";
/** Smartphone seen face-on, centred at (x, y), 1 = 300 x 600 px. */
export function mobile(g: G, x: number, y: number, s: number, screen: Screen, t = 0, lw = 9, rot = 0) {
  g.save();
  g.translate(x, y);
  g.rotate(rad(rot));
  g.scale(s, s);
  const L = lw / s;
  ink(g, () => rr(g, -150, -300, 300, 600, 46), "#262a44", L);
  const scr = () => rr(g, -132, -278, 264, 556, 32);
  const bg = screen === "off" ? "#1b1d30" : screen === "ended" ? "#2e3150" : "#3b3f6e";
  fill(g, scr, bg);
  inside(g, scr, () => {
    if (screen === "off") {
      line(g, [[-90, -180], [40, -260]], 14, "rgba(255,255,255,0.06)", false);
      return;
    }
    fill(g, () => rr(g, -132, -278, 264, 556, 0), vgrad(g, -278, 278, [[0, screen === "ended" ? "#3a3d5e" : "#4b4f8a"], [1, screen === "ended" ? "#23253c" : "#2a2c52"]]));
    // status bar
    text(g, "9:41", -96, -252, 22, UI, "#e8e6f4");
    fill(g, () => rr(g, 74, -260, 34, 16, 4), "#e8e6f4");
    const who = screen === "contact" || screen === "calling" || screen === "incomingBro" ? "bro" : "dad";
    // avatar
    ink(g, () => ell(g, 0, -120, 74, 74), who === "dad" ? "#f2c879" : "#9fd0c8", 5);
    inside(g, () => ell(g, 0, -120, 74, 74), () => drawChar(g, who === "dad" ? DAD : BRO, { x: 0, y: -120 + 598 * 0.36 + 20, s: 0.36, hideBody: true, face: { eyes: "happy", mouth: "smile" } }));
    ink(g, () => ell(g, 0, -120, 74, 74), null, 6);
    const name = who === "dad" ? "Dad" : "Robbie";
    text(g, name, 0, -6, 58, SIGN, "#fff6e4");
    if (screen === "incoming" || screen === "incomingBro") {
      text(g, "mobile", 0, 44, 26, UI, "#c9c6e6");
      for (const [bx, col, r] of [[-62, "#e0574a", 135], [62, "#52c27a", 0]] as [number, string, number][]) {
        const pulse = bx > 0 ? 1 + 0.08 * Math.sin(t * 9) : 1;
        ink(g, () => ell(g, bx, 190, 40 * pulse, 40 * pulse), col, 5);
        g.save();
        g.translate(bx, 190);
        g.rotate(rad(r));
        line(g, [[-14, 6], [-10, -6], [10, -6], [14, 6]], 7, "#fff", false);
        g.restore();
      }
    } else if (screen === "ended") {
      text(g, "Call ended", 0, 48, 34, UI, "#e6a3a0");
      text(g, "1:00", 0, 94, 30, UI, "#c9c6e6");
    } else if (screen === "contact") {
      text(g, "last call", 0, 44, 26, UI, "#c9c6e6");
      text(g, "6 months ago", 0, 80, 30, UI, "#f2c879");
      ink(g, () => ell(g, 0, 190, 44, 44), "#52c27a", 5);
      line(g, [[-15, 6], [-11, -7], [11, -7], [15, 6]], 7, "#fff", false);
    } else if (screen === "calling") {
      text(g, "calling…", 0, 48, 30, UI, "#c9c6e6");
      ink(g, () => ell(g, 0, 190, 40, 40), "#e0574a", 5);
    }
  });
  ink(g, scr, null, L * 0.6);
  fill(g, () => rr(g, -36, -270, 72, 14, 7), "#262a44");
  g.restore();
}
/** Vibration marks around a ringing phone (on twos they alternate). */
export function ringMarks(g: G, x: number, y: number, w: number, h: number, t: number, lw = 8, col = "#fff4dc") {
  const k = Math.floor(t * 12) % 2;
  for (const sg of [-1, 1]) {
    for (let i = 0; i < 3; i++) {
      const yy = y - h * 0.18 + i * h * 0.18;
      const off = k ? 10 : 0;
      line(g, [[x + sg * (w / 2 + 22 + off), yy - 16], [x + sg * (w / 2 + 44 + off), yy - 24]], lw, col, false);
    }
  }
}
/** Old rotary telephone, base centred at (x, y) (its bottom), 1 = 240 px wide. Returns the cord socket. */
export function rotaryPhone(g: G, x: number, y: number, s: number, col = "#e9dcc0", lw = 8, withHandset = false): P {
  g.save();
  g.translate(x, y);
  g.scale(s, s);
  const L = lw / s;
  const body = () => smooth(g, [[-120, 0], [-104, -70], [-60, -96], [60, -96], [104, -70], [120, 0]], true, 0.6);
  ink(g, body, col, L);
  inside(g, body, () => fill(g, () => poly(g, [[-140, -110], [-60, -110], [-100, 10], [-140, 10]]), shadeOf(col, 0.2)));
  ink(g, () => ell(g, 0, -56, 48, 30), lighter(col, 0.3), L * 0.8);
  for (let i = 0; i < 8; i++) {
    const a = rad(200 + i * 22);
    fill(g, () => ell(g, Math.cos(a) * 33, -56 + Math.sin(a) * 19, 6, 5), shadeOf(col, 0.4));
  }
  ink(g, () => ell(g, 0, -56, 12, 8), "#e05a4a", L * 0.5);
  if (withHandset) {
    const hs = () => smooth(g, [[-110, -104], [-80, -124], [80, -124], [110, -104], [96, -92], [70, -104], [-70, -104], [-96, -92]], true, 0.7);
    ink(g, hs, col, L);
    ink(g, () => ell(g, -96, -100, 28, 18), col, L);
    ink(g, () => ell(g, 96, -100, 28, 18), col, L);
  }
  g.restore();
  return [x + 110 * s, y - 18 * s];
}
/** Curly phone cord between two points with a sag. */
export function cord(g: G, a: P, b: P, sag: number, lw = 5, col = "#e9dcc0", loops = 26) {
  const n = 160;
  const pts: P[] = [];
  const mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2 + sag;
  for (let i = 0; i <= n; i++) {
    const u = i / n;
    const x = (1 - u) * (1 - u) * a[0] + 2 * (1 - u) * u * mx + u * u * b[0];
    const y = (1 - u) * (1 - u) * a[1] + 2 * (1 - u) * u * my + u * u * b[1];
    pts.push([x, y]);
  }
  const out: P[] = [];
  for (let i = 0; i <= n; i++) {
    const p = pts[i], q = pts[Math.min(n, i + 1)], o = pts[Math.max(0, i - 1)];
    let dx = q[0] - o[0], dy = q[1] - o[1];
    const l = Math.hypot(dx, dy) || 1;
    dx /= l; dy /= l;
    const ph = (i / n) * loops * Math.PI * 2;
    const r = lw * 1.6;
    out.push([p[0] - dy * Math.sin(ph) * r + dx * Math.cos(ph) * r * 0.6, p[1] + dx * Math.sin(ph) * r + dy * Math.cos(ph) * r * 0.6]);
  }
  line(g, out, lw * 1.9, INK, false);
  line(g, out, lw, col, false);
}

/* ---------- bulbs ---------- */
export type BulbKind = "classic" | "candle" | "globe" | "spiral" | "tube" | "flame";
/** A light bulb standing on its base at (x, y): 1 = about 120 px tall. lit 0..1 adds a warm glow. */
export function bulb(g: G, x: number, y: number, s: number, kind: BulbKind = "classic", lit = 0, lw = 6, base: "screw" | "bayonet" = "screw", rot = 0) {
  g.save();
  g.translate(x, y);
  g.rotate(rad(rot));
  g.scale(s, s);
  const L = lw / s;
  if (lit > 0) {
    glow(g, 0, -80, 170, "#ffd36b", 0.55 * lit);
    glow(g, 0, -80, 70, "#fff3c0", 0.9 * lit);
  }
  const glass = lit > 0.5 ? "#fff6d0" : "#e8f1f4";
  const shapes: Record<BulbKind, P[]> = {
    classic: [[-18, -26], [-26, -46], [-46, -76], [-44, -108], [-22, -128], [0, -132], [22, -128], [44, -108], [46, -76], [26, -46], [18, -26]],
    globe: [[-16, -26], [-34, -42], [-52, -74], [-48, -110], [-24, -132], [0, -136], [24, -132], [48, -110], [52, -74], [34, -42], [16, -26]],
    candle: [[-14, -26], [-18, -60], [-20, -96], [-10, -128], [0, -140], [10, -128], [20, -96], [18, -60], [14, -26]],
    flame: [[-14, -26], [-24, -58], [-20, -96], [-4, -132], [0, -146], [8, -128], [24, -96], [22, -60], [14, -26]],
    spiral: [[-18, -26], [-24, -36], [24, -36], [18, -26]],
    tube: [[-14, -26], [-16, -130], [-12, -140], [12, -140], [16, -130], [14, -26]],
  };
  if (kind === "spiral") {
    for (let i = 0; i < 5; i++) ink(g, () => rr(g, -30 + (i % 2) * 2, -48 - i * 20, 60, 22, 11), glass, L * 0.8);
  } else {
    const b = () => smooth(g, shapes[kind], true, kind === "tube" ? 0.3 : 0.9);
    fill(g, b, glass);
    inside(g, b, () => {
      fill(g, () => ell(g, 22, -70, 18, 50), lit > 0.5 ? "#ffe9a6" : "#cfdde4");
      line(g, [[-24, -100], [-30, -80]], L * 1.2, "rgba(255,255,255,0.9)", false);
      if (kind === "classic" || kind === "globe") line(g, [[-8, -30], [-6, -62], [0, -70], [6, -62], [8, -30]], L * 0.5, lit > 0.5 ? "#f0a030" : "#8a96a8");
    });
    ink(g, b, null, L);
  }
  // base
  ink(g, () => rr(g, -19, -30, 38, 16, 4), "#b9bcc6", L * 0.8);
  if (base === "screw") {
    for (let i = 0; i < 3; i++) ink(g, () => rr(g, -17 + (i % 2) * 2, -14 + i * 9, 34 - (i % 2) * 4, 9, 4), "#c9ccd4", L * 0.6);
    ink(g, () => ell(g, 0, 15, 7, 5), "#4a4d60", L * 0.5);
  } else {
    ink(g, () => rr(g, -17, -14, 34, 26, 5), "#c9ccd4", L * 0.6);
    ink(g, () => rr(g, -26, -4, 9, 6, 2), "#c9ccd4", L * 0.5);
    ink(g, () => rr(g, 17, -4, 9, 6, 2), "#c9ccd4", L * 0.5);
  }
  g.restore();
}
const BOX_COLS = ["#e9644a", "#f2b63c", "#4d9ad6", "#59b07a", "#f08bb0", "#8f7ad1", "#f4efe2", "#3fb6b0", "#ee8a3c"];
/** A bulb box (front face) at (x, y) top-left. */
export function bulbBox(g: G, x: number, y: number, w: number, h: number, col: string, kind: BulbKind, lw = 4, flat = false) {
  const b = () => rr(g, x, y, w, h, Math.min(6, w * 0.08));
  fill(g, b, col);
  inside(g, b, () => {
    fill(g, () => rr(g, x, y + h * 0.66, w, h * 0.34, 0), shadeOf(col, 0.18));
    fill(g, () => ell(g, x + w / 2, y + h * 0.4, w * 0.3, w * 0.3), "#fffaf0");
    if (!flat && w > 26) bulb(g, x + w / 2, y + h * 0.62, (w * 0.42) / 120 * 1.6, kind, 0, Math.max(1.5, lw * 0.6));
    fill(g, () => rr(g, x + w * 0.15, y + h * 0.78, w * 0.7, h * 0.06, 2), "rgba(255,255,255,0.7)");
  });
  if (lw > 0) ink(g, b, null, lw);
}
/** Blister four-pack of energy-saving bulbs. */
export function fourPack(g: G, x: number, y: number, s: number, lw = 7) {
  g.save();
  g.translate(x, y);
  g.scale(s, s);
  const L = lw / s;
  const card = () => rr(g, -170, -150, 340, 300, 20);
  ink(g, card, "#3fae7c", L);
  inside(g, card, () => {
    fill(g, () => rr(g, -170, 70, 340, 80, 0), "#2f8c62");
    text(g, "ENERGY SAVING", 0, 108, 40, SIGN, "#fff6e0");
    for (let i = 0; i < 4; i++) {
      const bx = -120 + i * 80;
      fill(g, () => rr(g, bx - 34, -126, 68, 180, 28), "rgba(255,255,255,0.35)");
      bulb(g, bx, 40, 0.95, "spiral", 0, L * 0.7);
    }
  });
  ink(g, () => rr(g, -40, -172, 80, 30, 12), "#3fae7c", L);
  fill(g, () => ell(g, 0, -158, 16, 7), INK);
  g.restore();
}

/* ---------- store ---------- */
/** Front-on shelf unit packed with bulb boxes (cached by the caller). x, y = top-left. */
export function shelfFront(g: G, x: number, y: number, w: number, h: number, rows: number, seed: number, lw = 6) {
  const R = rng(seed);
  fill(g, () => rr(g, x, y, w, h, 0), "#d9d2c3");
  const rh = h / rows;
  for (let r = 0; r < rows; r++) {
    const yy = y + r * rh;
    fill(g, () => rr(g, x, yy, w, rh, 0), r % 2 ? "#cfc6b4" : "#d6cebd");
    let xx = x + 8;
    while (xx < x + w - 30) {
      const bw = 44 + R() * 40, bh = rh * (0.58 + R() * 0.26);
      if (xx + bw > x + w - 8) break;
      const kinds: BulbKind[] = ["classic", "candle", "globe", "spiral", "tube", "flame"];
      bulbBox(g, xx, yy + rh - 16 - bh, bw, bh, BOX_COLS[Math.floor(R() * BOX_COLS.length)], kinds[Math.floor(R() * kinds.length)], lw * 0.55);
      xx += bw + 4;
    }
    ink(g, () => rr(g, x - 4, yy + rh - 18, w + 8, 18, 2), "#eef0f2", lw * 0.7);
    // price tags
    for (let k = 0; k < w / 120; k++) fill(g, () => rr(g, x + 30 + k * 120, yy + rh - 15, 30, 12, 2), k % 3 ? "#ffd84a" : "#ff8a6a");
  }
  ink(g, () => rr(g, x, y, w, h, 0), null, lw);
}
/** Hanging aisle sign. */
export function aisleSign(g: G, x: number, y: number, s: number, lw = 7, num = "7", label = "LIGHTING") {
  g.save();
  g.translate(x, y);
  g.scale(s, s);
  const L = lw / s;
  line(g, [[-120, -140], [-120, -40]], L * 0.6);
  line(g, [[120, -140], [120, -40]], L * 0.6);
  ink(g, () => rr(g, -200, -50, 400, 110, 16), "#2f6fb0", L);
  ink(g, () => ell(g, -140, 5, 40, 40), "#ffd84a", L * 0.8);
  text(g, num, -140, 8, 56, SIGN, INK);
  text(g, label, 40, 8, 54, SIGN, "#fff6e4");
  g.restore();
}
/** Cardboard box of extension leads with an orange cable spilling over the side. x, y = bottom centre. */
export function leadsBox(g: G, x: number, y: number, s: number, lw = 8) {
  g.save();
  g.translate(x, y);
  g.scale(s, s);
  const L = lw / s;
  const top = () => poly(g, [[-170, -200], [-120, -240], [190, -240], [170, -200]]);
  ink(g, top, "#d9a96a", L);
  const front = () => rr(g, -170, -200, 340, 200, 6);
  ink(g, front, "#c99456", L);
  inside(g, front, () => {
    fill(g, () => poly(g, [[-170, -200], [-80, -200], [-130, 0], [-170, 0]]), shadeOf("#c99456", 0.25));
    fill(g, () => rr(g, -170, -130, 340, 34, 0), "#b9844a");
    ink(g, () => rr(g, -40, -80, 150, 60, 8), "#fff6e4", L * 0.6);
    text(g, "LEADS", 35, -50, 34, SIGN, "#e8743b");
    // plug icon
    ink(g, () => rr(g, -120, -82, 50, 44, 8), "#e8743b", L * 0.6);
    line(g, [[-106, -82], [-106, -96]], L * 0.6);
    line(g, [[-84, -82], [-84, -96]], L * 0.6);
  });
  ink(g, () => poly(g, [[170, -200], [190, -240], [190, -40], [170, 0]]), "#a97a44", L);
  // cable coil spilling
  line(g, [[150, -232], [210, -210], [236, -150], [214, -90], [240, -40], [232, 0]], L * 2.6, INK);
  line(g, [[150, -232], [210, -210], [236, -150], [214, -90], [240, -40], [232, 0]], L * 1.4, "#ee7d33");
  g.restore();
}
export function wallClock(g: G, x: number, y: number, r: number, hours: number, secs: number, lw = 8) {
  ink(g, () => ell(g, x, y, r, r), "#f7f1e3", lw);
  ink(g, () => ell(g, x, y, r * 0.86, r * 0.86), null, lw * 0.35);
  for (let i = 0; i < 12; i++) {
    const a = rad(i * 30);
    line(g, [[x + Math.sin(a) * r * 0.72, y - Math.cos(a) * r * 0.72], [x + Math.sin(a) * r * 0.82, y - Math.cos(a) * r * 0.82]], lw * (i % 3 ? 0.45 : 0.8), INK, false);
  }
  const hand = (ang: number, l: number, w: number, col = INK) => line(g, [[x, y], [x + Math.sin(ang) * l, y - Math.cos(ang) * l]], w, col, false);
  hand(rad((hours % 12) * 30), r * 0.45, lw * 1.1);
  hand(rad((hours % 1) * 360), r * 0.68, lw * 0.8);
  hand(rad(secs * 6), r * 0.76, lw * 0.4, "#e0574a");
  fill(g, () => ell(g, x, y, lw * 0.9, lw * 0.9), "#e0574a");
}

/* ---------- home ---------- */
export function sofa(g: G, x: number, y: number, s: number, col = "#c8574d", lw = 8) {
  g.save();
  g.translate(x, y);
  g.scale(s, s);
  const L = lw / s;
  const sh = shadeOf(col, 0.25);
  ink(g, () => rr(g, -330, -300, 660, 200, 50), col, L); // back
  ink(g, () => rr(g, -300, -150, 600, 110, 30), lighter(col, 0.08), L); // seat
  for (const sg of [-1, 1]) ink(g, () => rr(g, sg * 330 - 70, -220, 140, 200, 50), col, L);
  ink(g, () => rr(g, -330, -60, 660, 60, 20), sh, L);
  line(g, [[0, -146], [0, -50]], L * 0.6);
  g.restore();
}
export function armchair(g: G, x: number, y: number, s: number, col = "#9a4b3c", lw = 8, behind = true, front = true) {
  g.save();
  g.translate(x, y);
  g.scale(s, s);
  const L = lw / s;
  const sh = shadeOf(col, 0.28);
  if (behind) {
    const back = () => smooth(g, [[-190, -150], [-200, -470], [-150, -560], [0, -580], [150, -560], [200, -470], [190, -150]], true, 0.7);
    ink(g, back, col, L);
    inside(g, back, () => {
      fill(g, () => poly(g, [[-220, -600], [-120, -600], [-150, -100], [-220, -100]]), sh);
      for (const bx of [-80, 0, 80]) fill(g, () => ell(g, bx, -420, 7, 7), shadeOf(col, 0.45));
    });
    ink(g, back, null, L);
    ink(g, () => rr(g, -60, -560, 120, 60, 10), "#f4ead8", L * 0.6); // doily
  }
  if (front) {
    ink(g, () => rr(g, -190, -200, 380, 110, 30), lighter(col, 0.06), L);
    for (const sg of [-1, 1]) {
      const arm = () => rr(g, sg * 200 - 60, -300, 120, 290, 50);
      ink(g, arm, col, L);
      if (sg < 0) inside(g, arm, () => fill(g, () => rr(g, -270, -300, 50, 300, 0), sh));
    }
    ink(g, () => rr(g, -200, -100, 400, 90, 20), sh, L);
    for (const sg of [-1, 1]) ink(g, () => rr(g, sg * 180 - 14, -14, 28, 30, 8), "#4a2c24", L * 0.8);
  }
  g.restore();
}
/** Cream cumulus cloud (bumps along the top, flat-ish bottom). */
export function cloud(g: G, x: number, y: number, w: number, h: number, col = "#fbefd2", seed = 1, outline = 0) {
  const R = rng(seed);
  const pts: P[] = [[x - w / 2, y]];
  const n = 5 + Math.floor(R() * 3);
  for (let i = 0; i <= n; i++) {
    const u = i / n;
    const bump = h * (0.55 + 0.45 * Math.sin(Math.PI * u)) * (0.75 + R() * 0.35);
    pts.push([x - w / 2 + w * u, y - bump]);
  }
  pts.push([x + w / 2, y]);
  const b = () => smooth(g, pts, true, 1);
  if (outline > 0) ink(g, b, col, outline);
  else fill(g, b, col);
}
export function sideTable(g: G, x: number, y: number, s: number, lw = 8) {
  g.save();
  g.translate(x, y);
  g.scale(s, s);
  const L = lw / s;
  ink(g, () => rr(g, -90, -190, 180, 26, 8), "#8a5a3c", L);
  for (const sg of [-1, 1]) ink(g, () => rr(g, sg * 60 - 8, -166, 16, 166, 4), "#6e452e", L * 0.8);
  g.restore();
}
export function floorLamp(g: G, x: number, y: number, s: number, on = 1, lw = 8) {
  g.save();
  g.translate(x, y);
  g.scale(s, s);
  const L = lw / s;
  if (on > 0) glow(g, 0, -560, 320, "#ffc36a", 0.4 * on);
  line(g, [[0, 0], [0, -560]], L * 1.4);
  line(g, [[0, 0], [0, -560]], L * 0.6, "#a98a5c");
  ink(g, () => ell(g, 0, -4, 70, 14), "#6e452e", L * 0.8);
  ink(g, () => poly(g, [[-70, -520], [-46, -640], [46, -640], [70, -520]]), on > 0 ? "#ffe3a0" : "#e8d3a6", L);
  g.restore();
}
export function picture(g: G, x: number, y: number, w: number, h: number, lw: number, paint: () => void, frame = "#b98a4a") {
  ink(g, () => rr(g, x - w / 2 - 18, y - h / 2 - 18, w + 36, h + 36, 6), frame, lw);
  inside(g, () => rr(g, x - w / 2, y - h / 2, w, h, 2), paint);
  ink(g, () => rr(g, x - w / 2, y - h / 2, w, h, 2), null, lw * 0.6);
}
export function tv(g: G, x: number, y: number, w: number, h: number, lw: number, t: number, on = true) {
  ink(g, () => rr(g, x - w / 2, y - h / 2, w, h, 14), "#262a44", lw);
  const scr = () => rr(g, x - w / 2 + 16, y - h / 2 + 16, w - 32, h - 32, 6);
  fill(g, scr, on ? "#3f9a52" : "#1b1d30");
  if (on)
    inside(g, scr, () => {
      for (let i = 0; i < 6; i++) fill(g, () => rr(g, x - w / 2 + i * (w / 6), y - h / 2, w / 12, h, 0), "#47a65a");
      g.strokeStyle = "rgba(255,255,255,0.85)";
      g.lineWidth = lw * 0.4;
      g.beginPath();
      g.moveTo(x, y - h / 2);
      g.lineTo(x, y + h / 2);
      g.stroke();
      g.beginPath();
      g.arc(x, y, h * 0.2, 0, Math.PI * 2);
      g.stroke();
      // players and the ball
      const R = rng(7);
      for (let i = 0; i < 12; i++) {
        const px = x - w * 0.38 + R() * w * 0.76 + Math.sin(t * 3 + i) * 6, py = y - h * 0.3 + R() * h * 0.6;
        fill(g, () => ell(g, px, py, 6, 9), i % 2 ? "#e0574a" : "#4d9ad6");
      }
      fill(g, () => ell(g, x + Math.sin(t * 2) * 30, y + 8, 5, 5), "#fff");
      fill(g, () => rr(g, x - w / 2 + 28, y - h / 2 + 24, 120, 28, 4), "rgba(20,20,40,0.7)");
      text(g, "0 - 0", x - w / 2 + 88, y - h / 2 + 39, 20, UI, "#fff");
    });
  ink(g, scr, null, lw * 0.5);
  ink(g, () => rr(g, x - 50, y + h / 2, 100, 30, 4), "#262a44", lw * 0.8);
}
/** Beige desktop computer: CRT monitor on the desk, screen drawn by `screen` in the screen's own box. */
export function crt(g: G, x: number, y: number, s: number, lw: number, screen: (sx: number, sy: number, sw: number, sh: number) => void, glowA = 0.6) {
  g.save();
  g.translate(x, y);
  g.scale(s, s);
  const L = lw / s;
  const beige = "#e6dcc4";
  ink(g, () => rr(g, -60, -40, 120, 40, 8), shadeOf(beige, 0.15), L);
  ink(g, () => rr(g, -230, -420, 460, 380, 30), beige, L);
  inside(g, () => rr(g, -230, -420, 460, 380, 30), () => fill(g, () => poly(g, [[-260, -440], [-180, -440], [-210, 0], [-260, 0]]), shadeOf(beige, 0.22)));
  const scr = () => rr(g, -190, -390, 380, 290, 18);
  g.save();
  g.translate(0, 0);
  inside(g, scr, () => screen(-190, -390, 380, 290));
  g.restore();
  ink(g, scr, null, L * 0.8);
  if (glowA > 0) glow(g, 0, -245, 380, "#9fd4ff", 0.16 * glowA);
  fill(g, () => ell(g, 170, -70, 9, 9), "#52c27a");
  g.restore();
}
export function screenError(g: G, x: number, y: number, w: number, h: number, lw: number) {
  fill(g, () => rr(g, x, y, w, h, 0), "#3f78c2");
  ink(g, () => rr(g, x + w * 0.14, y + h * 0.24, w * 0.72, h * 0.5, 8), "#f2f0ea", lw);
  fill(g, () => rr(g, x + w * 0.14, y + h * 0.24, w * 0.72, h * 0.12, 0), "#2f5f9e");
  ink(g, () => ell(g, x + w * 0.27, y + h * 0.5, 22, 22), "#e0574a", lw * 0.6);
  text(g, "!", x + w * 0.27, y + h * 0.5, 34, SIGN, "#fff");
  for (let i = 0; i < 3; i++) fill(g, () => rr(g, x + w * 0.4, y + h * (0.43 + i * 0.07), w * (0.36 - i * 0.08), 8, 4), "#9aa0b4");
  ink(g, () => rr(g, x + w * 0.58, y + h * 0.64, w * 0.2, h * 0.07, 4), "#d8dbe6", lw * 0.5);
}
/** A cartoon map of Japan in a map window. */
export function screenJapan(g: G, x: number, y: number, w: number, h: number, lw: number, pin = 1) {
  fill(g, () => rr(g, x, y, w, h, 0), "#8fd0ec");
  g.save();
  g.translate(x + w * 0.5, y + h * 0.52);
  const k = Math.min(w, h) / 300;
  g.scale(k, k);
  const land = "#9fd57a";
  const L = lw / k;
  // Hokkaido, Honshu, Shikoku, Kyushu (simplified outlines)
  ink(g, () => smooth(g, [[60, -120], [92, -140], [120, -128], [130, -104], [104, -92], [84, -98], [66, -90], [56, -106]], true, 0.9), land, L * 0.6);
  ink(g, () => smooth(g, [[58, -70], [72, -54], [70, -24], [58, 6], [36, 30], [6, 50], [-30, 62], [-62, 70], [-86, 74], [-92, 62], [-70, 50], [-40, 38], [-10, 26], [18, 8], [36, -16], [44, -44], [48, -66]], true, 0.9), land, L * 0.6);
  ink(g, () => smooth(g, [[-52, 82], [-26, 80], [-22, 92], [-48, 96]], true, 0.9), land, L * 0.6);
  ink(g, () => smooth(g, [[-104, 74], [-86, 84], [-84, 108], [-100, 122], [-114, 104], [-112, 84]], true, 0.9), land, L * 0.6);
  if (pin > 0) {
    ink(g, () => smooth(g, [[14, 10], [0, -10], [0, -22], [14, -32], [28, -22], [28, -10]], true, 0.8), "#e0574a", L * 0.5);
    fill(g, () => ell(g, 14, -18, 5, 5), "#fff");
  }
  g.restore();
  fill(g, () => rr(g, x, y, w, h * 0.1, 0), "#e8e8ee");
  for (let i = 0; i < 3; i++) fill(g, () => ell(g, x + 18 + i * 20, y + h * 0.05, 6, 6), ["#e0574a", "#f2b63c", "#52c27a"][i]);
  ink(g, () => rr(g, x + w * 0.82, y + h * 0.18, 34, 34, 6), "#fff", lw * 0.4);
  text(g, "+", x + w * 0.82 + 17, y + h * 0.18 + 17, 26, SIGN, INK);
}
export function keyboard(g: G, x: number, y: number, s: number, lw: number) {
  g.save();
  g.translate(x, y);
  g.scale(s, s);
  const L = lw / s;
  ink(g, () => rr(g, -220, -50, 440, 70, 12), "#e6dcc4", L);
  for (let r = 0; r < 3; r++) for (let c = 0; c < 12; c++) fill(g, () => rr(g, -204 + c * 34, -40 + r * 20, 28, 15, 3), "#f6f0e2");
  g.restore();
}
export function calendar(g: G, x: number, y: number, s: number, lw: number, day: string, num: string, flip = 0) {
  g.save();
  g.translate(x, y);
  g.scale(s, s);
  const L = lw / s;
  ink(g, () => rr(g, -100, -120, 200, 240, 12), "#f7f1e3", L);
  inside(g, () => rr(g, -100, -120, 200, 240, 12), () => fill(g, () => rr(g, -100, -120, 200, 64, 0), "#e0574a"));
  text(g, day, 0, -88, 40, SIGN, "#fff6e4");
  text(g, num, 0, 20, 110, SIGN, INK);
  for (let i = -2; i <= 2; i++) ink(g, () => rr(g, i * 36 - 5, -136, 10, 30, 5), "#9aa0b4", L * 0.5);
  if (flip > 0) {
    // the page lifting away
    g.save();
    g.translate(0, -56);
    g.scale(1, Math.max(0.02, 1 - flip));
    ink(g, () => rr(g, -100, 0, 200, 176, 6), "#fffaf0", L);
    g.restore();
  }
  g.restore();
}
export function mug(g: G, x: number, y: number, s: number, lw: number, col = "#e0574a", steam = -1) {
  g.save();
  g.translate(x, y);
  g.scale(s, s);
  const L = lw / s;
  ink(g, () => smooth(g, [[34, -70], [64, -62], [66, -26], [34, -18]], false, 1), null, L * 1.6);
  ink(g, () => rr(g, -40, -90, 80, 90, 14), col, L);
  fill(g, () => ell(g, 0, -86, 34, 8), "#7a4a30");
  if (steam >= 0) for (let i = -1; i <= 1; i++) line(g, [[i * 18, -110], [i * 18 + 8 * Math.sin(steam * 4 + i), -140], [i * 18 - 6, -170]], L * 0.6, "rgba(255,255,255,0.7)");
  g.restore();
}

/* ---------- aeroplanes ---------- */
/** Paper aeroplane, the film's motif. Nose points along +x before rotation. */
export function paperPlane(g: G, x: number, y: number, s: number, rot: number, lw = 6) {
  g.save();
  g.translate(x, y);
  g.rotate(rad(rot));
  g.scale(s, s);
  const L = lw / s;
  ink(g, () => poly(g, [[60, 0], [-46, -30], [-30, 2]]), "#fffdf6", L);
  ink(g, () => poly(g, [[60, 0], [-30, 2], [-40, 30]]), "#e6e2d8", L);
  ink(g, () => poly(g, [[60, 0], [-30, 2], [-20, 12]]), "#cfc9bd", L * 0.8);
  g.restore();
}
/** Big friendly propeller airliner, side view, nose to the right. (x, y) = under the fuselage centre; 1 = 1000 px long. */
export function airliner(g: G, x: number, y: number, s: number, lw: number, t: number) {
  g.save();
  g.translate(x, y);
  g.scale(s, s);
  const L = lw / s;
  const body = "#f2f0ea", stripe = "#2f6fb0", red = "#e0574a";
  // tail
  ink(g, () => poly(g, [[-430, -170], [-520, -420], [-430, -420], [-320, -180]]), body, L);
  inside(g, () => poly(g, [[-430, -170], [-520, -420], [-430, -420], [-320, -180]]), () => fill(g, () => poly(g, [[-560, -440], [-400, -440], [-330, -300], [-500, -300]]), red));
  // far wing
  ink(g, () => poly(g, [[-40, -190], [120, -330], [190, -330], [110, -190]]), shadeOf(body, 0.15), L);
  // fuselage
  const fus = () => smooth(g, [[-470, -150], [-300, -230], [200, -240], [420, -220], [500, -170], [510, -120], [440, -80], [200, -60], [-300, -70], [-470, -120]], true, 0.75);
  ink(g, fus, body, L);
  inside(g, fus, () => {
    fill(g, () => rr(g, -520, -150, 1100, 30, 0), stripe);
    fill(g, () => poly(g, [[-520, -60], [560, -60], [560, -110], [-520, -100]]), shadeOf(body, 0.15));
    for (let i = 0; i < 12; i++) fill(g, () => rr(g, -260 + i * 52, -205, 26, 30, 12), "#3b4a7a");
    fill(g, () => smooth(g, [[400, -212], [460, -200], [480, -176], [420, -180]], true, 0.8), "#3b4a7a");
  });
  ink(g, fus, null, L);
  // near wing and engine
  ink(g, () => poly(g, [[-60, -120], [180, 10], [260, 10], [120, -120]]), shadeOf(body, 0.06), L);
  const eng = () => rr(g, 120, -60, 230, 90, 40);
  ink(g, eng, "#c9ccd4", L);
  inside(g, eng, () => fill(g, () => rr(g, 120, 0, 230, 40, 0), shadeOf("#c9ccd4", 0.2)));
  ink(g, () => ell(g, 356, -15, 26, 34), red, L);
  // propeller (blur disc + two blades on twos)
  fill(g, () => ell(g, 372, -15, 16, 150), "rgba(220,230,240,0.35)");
  const a = t * 40;
  for (const k of [0, 1]) {
    const yy = Math.sin(a + k * Math.PI) * 130;
    ink(g, () => rr(g, 362, -15 + Math.min(0, yy) - 6, 20, Math.abs(yy) + 12, 10), "#3b3f56", L * 0.6);
  }
  // landing gear
  for (const gx of [-160, 220]) {
    line(g, [[gx, -70], [gx, 30]], L * 1.6);
    ink(g, () => ell(g, gx, 50, 34, 34), "#2b2d40", L);
    fill(g, () => ell(g, gx, 50, 12, 12), "#9aa0b4");
  }
  g.restore();
}
export function stepLadder(g: G, x: number, y: number, h: number, lw: number, col = "#9aa0b4") {
  for (const sg of [-1, 1]) ink(g, () => poly(g, [[x + sg * 70, y], [x + sg * 34, y - h], [x + sg * 22, y - h], [x + sg * 56, y]]), col, lw);
  for (let i = 1; i < 5; i++) {
    const u = i / 5, w = 70 - 40 * u;
    ink(g, () => rr(g, x - w, y - h * u - 8, w * 2, 16, 4), lighter(col, 0.2), lw * 0.8);
  }
  ink(g, () => rr(g, x - 40, y - h - 14, 80, 22, 6), col, lw);
}

/* ---------- car ---------- */
/** Small hatchback, side view, nose to the right; (x, y) = road contact under the middle; 1 = 600 px long. */
export function carSide(g: G, x: number, y: number, s: number, lw: number, col = "#4d9ad6", hazard = 0, interiorLit = 0) {
  g.save();
  g.translate(x, y);
  g.scale(s, s);
  const L = lw / s;
  const body = () => smooth(g, [[-300, -50], [-296, -150], [-250, -186], [-170, -290], [60, -294], [150, -196], [280, -170], [306, -110], [300, -50]], true, 0.55);
  ink(g, body, col, L);
  inside(g, body, () => {
    fill(g, () => poly(g, [[-320, -120], [330, -120], [330, -40], [-320, -40]]), shadeOf(col, 0.22));
    const win = () => poly(g, [[-236, -186], [-168, -270], [-50, -272], [-50, -186]]);
    const win2 = () => poly(g, [[-36, -186], [-36, -272], [50, -272], [128, -186]]);
    for (const w of [win, win2]) {
      fill(g, w, interiorLit > 0 ? mix("#2b3156", "#f6c56a", 0.35 * interiorLit) : "#2b3156");
      inside(g, w, () => line(g, [[-200, -170], [-120, -280]], L * 2, "rgba(255,255,255,0.12)", false));
      ink(g, w, null, L * 0.6);
    }
    line(g, [[-44, -186], [-44, -60]], L * 0.6);
    line(g, [[-240, -120], [290, -120]], L * 0.5, shadeOf(col, 0.4));
    fill(g, () => rr(g, -14, -168, 30, 10, 5), shadeOf(col, 0.5));
  });
  ink(g, body, null, L);
  // lights
  ink(g, () => rr(g, 270, -160, 34, 28, 10), "#fff3c4", L * 0.6);
  const blink = hazard > 0 && Math.floor(hazard * 2) % 2 === 0;
  ink(g, () => rr(g, -306, -160, 24, 32, 8), blink ? "#ffb02e" : "#d94a3a", L * 0.6);
  if (blink) {
    glow(g, -300, -144, 90, "#ffb02e", 0.8);
    glow(g, 290, -146, 70, "#ffb02e", 0.6);
  }
  for (const wx of [-180, 190]) {
    ink(g, () => ell(g, wx, -40, 58, 58), "#24263a", L);
    ink(g, () => ell(g, wx, -40, 26, 26), "#c9ccd4", L * 0.6);
  }
  g.restore();
}
export function streetLamp(g: G, x: number, y: number, s: number, lw: number, on = 1) {
  g.save();
  g.translate(x, y);
  g.scale(s, s);
  const L = lw / s;
  if (on) {
    g.save();
    g.globalAlpha = 0.25 * on;
    fill(g, () => poly(g, [[60, -560], [120, -560], [330, 0], [-150, 0]]), "#ffd98a");
    g.restore();
    glow(g, 90, -560, 160, "#ffd98a", 0.7 * on);
  }
  line(g, [[0, 0], [0, -600], [30, -640], [100, -640]], L * 2.2);
  line(g, [[0, 0], [0, -600], [30, -640], [100, -640]], L * 1, "#5a5f7a");
  ink(g, () => smooth(g, [[60, -640], [140, -640], [124, -560], [76, -560]], true, 0.4), "#3b3f56", L);
  fill(g, () => ell(g, 100, -566, 26, 8), "#fff3c4");
  g.restore();
}

/* ---------- small helpers ---------- */
export { sparkle, lgrad, HAND };
