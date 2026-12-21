/** Backgrounds: flat painted sets (no outlines on far shapes, ink on near furniture), as in the reference. Design frame 1080 x 1920. */
import { type G, type P, W, H, INK, ink, fill, inside, line, smooth, poly, rr, ell, shadeOf, lighter, mix, glow, stars, text, vgrad, lgrad, sparkle } from "../draw/flat";
import { rng } from "../utilities/math";
import { cached } from "../scenes/base";
import { drawChar } from "../characters/rig";
import { SON, BRO } from "../characters/cast";
import { shelfFront, bulbBox, aisleSign, cloud, picture, floorLamp, armchair, sideTable, rotaryPhone, wallClock, crt, screenError, calendar, stepLadder, streetLamp, paperPlane, airliner } from "../props/props";
import { SIGN, UI } from "../render/fonts";

const RES = (scale: number) => Math.min(2, scale * 1.25);
const BOX_COLS = ["#e9644a", "#f2b63c", "#4d9ad6", "#59b07a", "#f08bb0", "#8f7ad1", "#f4efe2", "#3fb6b0", "#ee8a3c"];

/* ---------- the shop ---------- */
/** Front-on shelf wall behind a medium shot: ceiling strip with tube lights, shelves full of bulb boxes, tiled floor. */
export function shopWall(g: G, scale: number, floorY = 1560, seed = 3) {
  const cv = cached(`shopWall${floorY}_${seed}`, W + 400, H + 200, RES(scale), (q) => {
    q.translate(200, 100);
    fill(q, () => rr(q, -200, -100, W + 400, H + 200, 0), "#e7ecea");
    fill(q, () => rr(q, -200, -100, W + 400, 210, 0), "#cdd6d6");
    for (let i = 0; i < 4; i++) {
      ink(q, () => rr(q, -140 + i * 360, 40, 260, 30, 12), "#fbfff6", 6);
      glow(q, -10 + i * 360, 70, 220, "#ffffff", 0.35);
    }
    shelfFront(q, -200, 160, W + 400, floorY - 200, 5, seed, 7);
    fill(q, () => rr(q, -200, floorY - 40, W + 400, H, 0), "#b9c2c4");
    fill(q, () => rr(q, -200, floorY - 40, W + 400, 40, 0), "#9aa4a8");
    for (let i = 0; i < 10; i++) line(q, [[-200 + i * 180, floorY], [-500 + i * 260, H + 100]], 3, "rgba(255,255,255,0.35)", false);
    for (let j = 0; j < 4; j++) line(q, [[-200, floorY + 70 + j * j * 60], [W + 200, floorY + 70 + j * j * 60]], 3, "rgba(255,255,255,0.3)", false);
  });
  g.drawImage(cv, -200, -100, W + 400, H + 200);
}
/** One-point-perspective aisle. Returns a projector: near-plane point + depth -> screen. */
export const VP: P = [540, 800];
export const proj = (x: number, y: number, z: number): P => [VP[0] + (x - VP[0]) / z, VP[1] + (y - VP[1]) / z];
export function aisle(g: G, scale: number, seed = 5, signZ = 1.9) {
  const cv = cached(`aisle${seed}`, W + 400, H + 400, RES(scale), (q) => {
    q.translate(200, 200);
    const ZF = 4.2;
    // ceiling, floor, back wall
    fill(q, () => poly(q, [proj(-300, -300, 1), proj(1380, -300, 1), proj(1380, -300, ZF), proj(-300, -300, ZF)]), "#cfd8d8");
    fill(q, () => poly(q, [proj(-300, 1800, 1), proj(1380, 1800, 1), proj(1380, 1800, ZF), proj(-300, 1800, ZF)]), "#c3cccc");
    fill(q, () => rr(q, -400, 1790, W + 800, 800, 0), "#c3cccc");
    for (let i = 0; i <= 8; i++) line(q, [proj(-300 + i * 210, 1800, 1), proj(-300 + i * 210, 1800, ZF)], 3, "rgba(255,255,255,0.45)", false);
    for (const z of [1.2, 1.5, 1.9, 2.5, 3.3]) line(q, [proj(-300, 1800, z), proj(1380, 1800, z)], 3, "rgba(255,255,255,0.4)", false);
    fill(q, () => poly(q, [proj(-300, -300, ZF), proj(1380, -300, ZF), proj(1380, 1800, ZF), proj(-300, 1800, ZF)]), "#e2b9a0");
    const bw = proj(-300, -300, ZF), bw2 = proj(1380, 1800, ZF);
    fill(q, () => rr(q, bw[0], bw[1] + (bw2[1] - bw[1]) * 0.35, bw2[0] - bw[0], (bw2[1] - bw[1]) * 0.65, 0), "#d49f86");
    // tube lights converging
    for (const z of [1.15, 1.45, 1.85, 2.4, 3.2]) {
      const a = proj(380, -280, z), b = proj(700, -280, z);
      ink(q, () => rr(q, a[0], a[1] - 8 / z, b[0] - a[0], 22 / z, 6 / z), "#fbfff6", 5 / z);
      glow(q, (a[0] + b[0]) / 2, a[1] + 10, 260 / z, "#ffffff", 0.35);
    }
    // shelf runs on both sides
    for (const side of [-1, 1]) {
      const X = side < 0 ? 0 : 1080;
      const R = rng(seed + (side > 0 ? 17 : 0));
      const zs = [1, 1.18, 1.38, 1.62, 1.9, 2.25, 2.65, 3.1, 3.6, 4.2];
      const rows = [0, 330, 660, 990, 1320, 1650];
      // shelf face base colour
      fill(q, () => poly(q, [proj(X, -40, 1), proj(X, 1760, 1), proj(X, 1760, ZF), proj(X, -40, ZF)]), "#d6cebd");
      for (let r = 0; r < rows.length - 1; r++) {
        for (let i = 0; i < zs.length - 1; i++) {
          const z0 = zs[i], z1 = zs[i + 1];
          const nb = 2 + Math.floor(R() * 2);
          for (let k = 0; k < nb; k++) {
            const za = z0 + ((z1 - z0) * k) / nb + 0.01, zb = z0 + ((z1 - z0) * (k + 1)) / nb - 0.01;
            const top = rows[r] + 70 + R() * 90, bot = rows[r + 1] - 40;
            const col = BOX_COLS[Math.floor(R() * BOX_COLS.length)];
            const quad = () => poly(q, [proj(X, top, za), proj(X, bot, za), proj(X, bot, zb), proj(X, top, zb)]);
            fill(q, quad, col);
            fill(q, () => poly(q, [proj(X, top + (bot - top) * 0.25, za), proj(X, top + (bot - top) * 0.55, za), proj(X, top + (bot - top) * 0.55, zb), proj(X, top + (bot - top) * 0.25, zb)]), "rgba(255,250,240,0.75)");
            line(q, [proj(X, top, zb), proj(X, bot, zb)], 3 / zb, "rgba(21,21,43,0.55)", false);
          }
        }
        // shelf lip
        ink(q, () => poly(q, [proj(X, rows[r + 1] - 40, 1), proj(X + side * -60, rows[r + 1] - 30, 1), proj(X + side * -60, rows[r + 1] - 30, ZF), proj(X, rows[r + 1] - 40, ZF)]), "#eef0f2", 3);
      }
      ink(q, () => poly(q, [proj(X, -40, 1), proj(X, 1760, 1), proj(X, 1760, ZF), proj(X, -40, ZF)]), null, 6);
    }
  });
  g.drawImage(cv, -200, -200, W + 400, H + 400);
  void signZ;
}

/* ---------- Dad's sky ---------- */
export function nightSky(g: G, t: number, warm = true, seed = 11) {
  fill(g, () => rr(g, -300, -300, W + 600, H + 600, 0), vgrad(g, -300, H + 300, warm
    ? [[0, "#161634"], [0.38, "#2e2858"], [0.62, "#6a4f84"], [0.82, "#c98a8e"], [1, "#f2c29a"]]
    : [[0, "#11122c"], [0.5, "#24275a"], [0.8, "#3d4f86"], [1, "#6d86b8"]]));
  stars(g, seed, 170, -300, -300, W + 600, H * 0.75, t);
}
export function cloudBank(g: G, y: number, t: number, cols = ["#f3dcc0", "#fbefd8"], seed = 2) {
  const R = rng(seed);
  for (let layer = 0; layer < 2; layer++) {
    const yy = y + layer * 120;
    const drift = (t * (8 + layer * 6)) % 260;
    for (let i = -2; i < 7; i++) cloud(g, -200 + i * 260 + drift * (layer ? -1 : 1) + R() * 60, yy + R() * 40, 360 + R() * 120, 170 + R() * 60, cols[layer], seed * 10 + i + layer * 50);
    fill(g, () => rr(g, -400, yy - 10, W + 800, H, 0), cols[layer]);
  }
}
export function moon(g: G, x: number, y: number, r: number, crescent = false, col = "#fbefd2") {
  glow(g, x, y, r * 2.6, "#fff1c8", 0.25);
  if (crescent) {
    g.save();
    g.beginPath();
    ell(g, x, y, r, r);
    ell(g, x + r * 0.45, y - r * 0.2, r * 0.9, r * 0.9);
    g.fillStyle = col;
    g.fill("evenodd");
    g.restore();
  } else fill(g, () => ell(g, x, y, r, r), col);
}

/* ---------- Dad's house ---------- */
export function wallpaper(g: G, base = "#d9b98c", stripe = "#e4c79c", y0 = -300, y1 = 1500) {
  fill(g, () => rr(g, -300, y0, W + 600, y1 - y0, 0), base);
  for (let x = -300; x < W + 300; x += 90) fill(g, () => rr(g, x, y0, 30, y1 - y0, 0), stripe);
  for (let x = -255; x < W + 300; x += 90) for (let y = y0 + 40; y < y1; y += 110) fill(g, () => ell(g, x, y, 7, 7), shadeOf(base, 0.12));
}
export function dadRoom(g: G, scale: number, dusk = 0) {
  const cv = cached(`dadRoom`, W + 600, H + 600, RES(scale), (q) => {
    q.translate(300, 300);
    wallpaper(q);
    // window with evening sky
    const wx = 70, wy = 330, ww = 330, wh = 520;
    ink(q, () => rr(q, wx - 24, wy - 24, ww + 48, wh + 48, 10), "#f4ead8", 7);
    inside(q, () => rr(q, wx, wy, ww, wh, 4), () => {
      fill(q, () => rr(q, wx, wy, ww, wh, 0), vgrad(q, wy, wy + wh, [[0, "#3a3a72"], [0.6, "#a77a9a"], [1, "#f2b98a"]]));
      stars(q, 4, 14, wx, wy, ww, wh * 0.5, 0);
      fill(q, () => poly(q, [[wx, wy + wh], [wx, wy + wh - 120], [wx + 80, wy + wh - 160], [wx + 160, wy + wh - 120], [wx + 240, wy + wh - 170], [wx + ww, wy + wh - 130], [wx + ww, wy + wh]]), "#4a3d6a");
    });
    ink(q, () => rr(q, wx, wy, ww, wh, 4), null, 6);
    line(q, [[wx + ww / 2, wy], [wx + ww / 2, wy + wh]], 7);
    line(q, [[wx, wy + wh / 2], [wx + ww, wy + wh / 2]], 7);
    for (const sx of [wx - 60, wx + ww + 10]) ink(q, () => smooth(q, [[sx, wy - 60], [sx + 50, wy - 60], [sx + 60, wy + wh + 90], [sx - 10, wy + wh + 90]], true, 0.3), "#4f7d5c", 7);
    ink(q, () => rr(q, wx - 100, wy - 80, ww + 200, 26, 10), "#8a5a3c", 6);
    // framed photo of an aeroplane
    picture(q, 820, 470, 230, 160, 7, () => {
      fill(q, () => rr(q, 690, 380, 260, 180, 0), "#a8d8ef");
      cloud(q, 780, 520, 160, 50, "#ffffff", 3);
      paperPlane(q, 830, 460, 1.1, -8, 5);
    });
    // wainscot and floor
    fill(q, () => rr(q, -300, 1180, W + 600, 330, 0), "#8a5a3c");
    line(q, [[-300, 1180], [W + 300, 1180]], 8);
    for (let x = -300; x < W + 300; x += 150) line(q, [[x, 1200], [x, 1490]], 4, shadeOf("#8a5a3c", 0.3), false);
    fill(q, () => rr(q, -300, 1500, W + 600, 900, 0), "#6e4a36");
    line(q, [[-300, 1500], [W + 300, 1500]], 8);
    ink(q, () => ell(q, 540, 1740, 520, 120), "#b5483e", 6);
    ink(q, () => ell(q, 540, 1740, 420, 86), null, 4);
  });
  g.drawImage(cv, -300, -300, W + 600, H + 600);
  if (dusk > 0) fill(g, () => rr(g, -300, -300, W + 600, H + 600, 0), `rgba(40,40,90,${(0.35 * dusk).toFixed(3)})`);
}
/** Dad's study: wallpaper, shelf with a model aeroplane, desk with the computer. Desk top at deskY. */
export function study(g: G, scale: number, deskY = 1300) {
  const cv = cached(`study${deskY}`, W + 600, H + 600, RES(scale), (q) => {
    q.translate(300, 300);
    wallpaper(q, "#cfae84", "#dabb90", -300, deskY + 200);
    ink(q, () => rr(q, 560, 300, 460, 26, 6), "#8a5a3c", 7);
    for (const [bx, bh, col] of [[600, 150, "#e0574a"], [640, 170, "#2f6fb0"], [684, 140, "#f2b63c"], [722, 160, "#59b07a"]] as [number, number, string][]) ink(q, () => rr(q, bx, 300 - bh, 36, bh, 4), col, 5);
    // model aeroplane on the shelf
    q.save();
    q.translate(880, 250);
    q.scale(0.22, 0.22);
    airliner(q, 0, 0, 1, 26, 0);
    q.restore();
    // a photo of his two boys
    picture(q, 260, 380, 200, 250, 7, () => {
      fill(q, () => rr(q, 150, 250, 220, 270, 0), "#bfe0ef");
      fill(q, () => ell(q, 260, 560, 200, 110), "#8cc47a");
      ink(q, () => ell(q, 212, 492, 52, 58), "#e3a63b", 4);
      ink(q, () => ell(q, 310, 500, 46, 52), "#7a5aa6", 4);
      drawChar(q, SON, { x: 212, y: 392 + 598 * 0.27, s: 0.27, hideBody: true, face: { eyes: "happy", mouth: "grin" } });
      drawChar(q, BRO, { x: 310, y: 410 + 598 * 0.24, s: 0.24, hideBody: true, face: { eyes: "happy", mouth: "grin" } });
    });
    fill(q, () => rr(q, -300, deskY + 200, W + 600, 900, 0), "#6e4a36");
  });
  g.drawImage(cv, -300, -300, W + 600, H + 600);
}
export function desk(g: G, y: number, lw = 8) {
  ink(g, () => rr(g, -200, y, W + 400, 60, 10), "#9a6a48", lw);
  fill(g, () => rr(g, -200, y + 60, W + 400, 1000, 0), "#7a5038");
  line(g, [[-200, y + 60], [W + 200, y + 60]], lw);
  for (const x of [120, 960]) ink(g, () => rr(g, x - 110, y + 140, 220, 120, 10), "#8a5a3c", lw * 0.8);
}

/* ---------- Sam's flat (flashbacks) ---------- */
export function samFlat(g: G, scale: number) {
  const cv = cached(`samFlat`, W + 600, H + 600, RES(scale), (q) => {
    q.translate(300, 300);
    fill(q, () => rr(q, -300, -300, W + 600, 1800, 0), "#6aa39b");
    for (let y = -300; y < 1500; y += 160) line(q, [[-300, y], [W + 300, y]], 3, shadeOf("#6aa39b", 0.08), false);
    // window with afternoon light
    ink(q, () => rr(q, 650, 260, 360, 460, 10), "#f4ead8", 7);
    inside(q, () => rr(q, 674, 284, 312, 412, 4), () => {
      fill(q, () => rr(q, 674, 284, 312, 412, 0), vgrad(q, 284, 696, [[0, "#9fd4ef"], [1, "#fde6b8"]]));
      cloud(q, 800, 420, 200, 60, "#ffffff", 9);
      fill(q, () => poly(q, [[674, 696], [674, 600], [760, 560], [860, 610], [986, 570], [986, 696]]), "#8fbf8a");
    });
    line(q, [[830, 284], [830, 696]], 7);
    // shelf, plant, poster
    ink(q, () => rr(q, 60, 520, 400, 24, 6), "#f4ead8", 6);
    ink(q, () => rr(q, 110, 440, 70, 80, 10), "#e8743b", 6);
    for (const [a, l] of [[-40, 90], [-10, 110], [25, 95], [50, 70]] as [number, number][]) {
      const r = (a * Math.PI) / 180;
      ink(q, () => smooth(q, [[145, 440], [145 + Math.sin(r) * l * 0.5 - 14, 440 - l * 0.5], [145 + Math.sin(r) * l, 440 - l], [145 + Math.sin(r) * l * 0.5 + 14, 440 - l * 0.5]], true, 0.9), "#59b07a", 5);
    }
    picture(q, 300, 300, 160, 200, 6, () => {
      fill(q, () => rr(q, 210, 190, 180, 220, 0), "#f2b63c");
      fill(q, () => ell(q, 300, 300, 50, 50), "#e0574a");
    }, "#262a44");
    fill(q, () => rr(q, -300, 1500, W + 600, 900, 0), "#b98a66");
    line(q, [[-300, 1500], [W + 300, 1500]], 8);
    for (let x = -300; x < W + 300; x += 120) line(q, [[x, 1500], [x - 200, 2300]], 3, shadeOf("#b98a66", 0.2), false);
  });
  g.drawImage(cv, -300, -300, W + 600, H + 600);
}

/* ---------- the hangar ---------- */
export function hangar(g: G, scale: number) {
  const cv = cached(`hangar`, W + 1600, H + 600, RES(scale), (q) => {
    q.translate(800, 300);
    fill(q, () => rr(q, -800, -300, W + 1600, 1700, 0), "#9aa6b8");
    for (let x = -800; x < W + 800; x += 46) line(q, [[x, -300], [x, 1400]], 4, shadeOf("#9aa6b8", 0.15), false);
    // open hangar door: sky and runway
    inside(q, () => rr(q, -500, 200, 1900, 1100, 0), () => {
      fill(q, () => rr(q, -500, 200, 1900, 1100, 0), vgrad(q, 200, 1300, [[0, "#7cc3ea"], [1, "#fde2b0"]]));
      cloud(q, -200, 600, 420, 120, "#ffffff", 5);
      cloud(q, 900, 520, 360, 100, "#ffffff", 6);
      fill(q, () => rr(q, -500, 1180, 1900, 140, 0), "#8fbf8a");
    });
    ink(q, () => rr(q, -500, 200, 1900, 1100, 0), null, 8);
    // roof trusses
    for (let x = -800; x < W + 800; x += 300) line(q, [[x, -300], [x + 150, 120], [x + 300, -300]], 10, "#5a6478", false);
    line(q, [[-800, 120], [W + 800, 120]], 14, "#5a6478", false);
    for (let i = 0; i < 5; i++) {
      ink(q, () => poly(q, [[-560 + i * 520, 130], [-480 + i * 520, 130], [-450 + i * 520, 190], [-590 + i * 520, 190]]), "#3b4256", 5);
      glow(q, -520 + i * 520, 200, 200, "#fff5d6", 0.5);
    }
    fill(q, () => rr(q, -800, 1300, W + 1600, 1000, 0), "#bdb6a6");
    line(q, [[-800, 1300], [W + 800, 1300]], 8);
    for (const y of [1520, 1780]) fill(q, () => rr(q, -800, y, W + 1600, 18, 0), "#f2c94c");
  });
  g.drawImage(cv, -800, -300, W + 1600, H + 600);
}

/* ---------- the night road ---------- */
export function nightRoad(g: G, scale: number, t: number) {
  nightSky(g, t, false, 23);
  moon(g, 820, 360, 70, true);
  const cv = cached(`roadland`, W + 600, H + 600, RES(scale), (q) => {
    q.translate(300, 300);
    // far hills and a town on the horizon
    fill(q, () => smooth(q, [[-300, 1180], [0, 1060], [300, 1120], [640, 1020], [1000, 1110], [1400, 1060], [1400, 2400], [-300, 2400]], true, 0.8), "#24244a");
    const R = rng(31);
    for (let i = 0; i < 26; i++) {
      const bx = -100 + i * 52, bh = 40 + R() * 120;
      fill(q, () => rr(q, bx, 1130 - bh, 44, bh + 20, 0), "#1c1c3c");
      for (let k = 0; k < 4; k++) if (R() < 0.5) fill(q, () => rr(q, bx + 8 + (k % 2) * 18, 1140 - bh + 14 + Math.floor(k / 2) * 26, 8, 10, 1), "#ffd27a");
    }
    fill(q, () => rr(q, -300, 1150, W + 600, 1200, 0), "#1f3a3a");
    // road
    fill(q, () => rr(q, -300, 1330, W + 600, 420, 0), "#2b2d40");
    line(q, [[-300, 1330], [W + 300, 1330]], 7);
    line(q, [[-300, 1750], [W + 300, 1750]], 7);
    for (let x = -300; x < W + 300; x += 200) fill(q, () => rr(q, x, 1535, 110, 14, 6), "#e8e2cf");
    for (let x = -280; x < W + 300; x += 37) line(q, [[x, 1330], [x + 6, 1300 - (x % 3) * 6]], 4, "#2c5050", false);
  });
  g.drawImage(cv, -300, -300, W + 600, H + 600);
}
export function carInside(g: G, t: number, scale: number) {
  // windscreen view: night sky and lamps passing, dashboard below
  nightSky(g, t, false, 29);
  fill(g, () => rr(g, -300, 900, W + 600, 300, 0), "#1c1c3c");
  fill(g, () => rr(g, -300, 1100, W + 600, 300, 0), "#2b2d40");
  void scale;
}

/* ---------- Robbie's kitchen ---------- */
export function kitchen(g: G, scale: number) {
  const cv = cached(`kitchen`, W + 600, H + 600, RES(scale), (q) => {
    q.translate(300, 300);
    fill(q, () => rr(q, -300, -300, W + 600, 1800, 0), "#e9e0c9");
    for (let x = -300; x < W + 300; x += 80) line(q, [[x, 560], [x, 1300]], 3, "#d6ccb2", false);
    for (let y = 560; y < 1300; y += 80) line(q, [[-300, y], [W + 300, y]], 3, "#d6ccb2", false);
    // upper cabinets
    for (let i = 0; i < 4; i++) {
      ink(q, () => rr(q, -200 + i * 260, 60, 240, 380, 12), "#7fb0a6", 7);
      ink(q, () => rr(q, -200 + i * 260 + 200, 230, 12, 60, 6), "#f4ead8", 4);
    }
    // window at night
    ink(q, () => rr(q, 620, 560, 360, 380, 10), "#f4ead8", 7);
    inside(q, () => rr(q, 644, 584, 312, 332, 4), () => {
      fill(q, () => rr(q, 644, 584, 312, 332, 0), vgrad(q, 584, 916, [[0, "#1b1d44"], [1, "#4a4f8a"]]));
      stars(q, 41, 22, 644, 584, 312, 220, 0);
      moon(q, 900, 660, 34, true);
    });
    line(q, [[800, 584], [800, 916]], 7);
    // counter
    ink(q, () => rr(q, -300, 1290, W + 600, 50, 8), "#c9a27a", 7);
    fill(q, () => rr(q, -300, 1340, W + 600, 1200, 0), "#7fb0a6");
    line(q, [[-300, 1340], [W + 300, 1340]], 7);
    for (let i = 0; i < 6; i++) {
      ink(q, () => rr(q, -260 + i * 240, 1380, 220, 420, 12), "#86b8ae", 6);
      ink(q, () => rr(q, -160 + i * 240, 1420, 30, 10, 5), "#f4ead8", 4);
    }
    // kettle on the counter
    ink(q, () => smooth(q, [[140, 1290], [130, 1190], [170, 1150], [250, 1150], [290, 1190], [280, 1290]], true, 0.6), "#e0574a", 7);
    ink(q, () => rr(q, 190, 1126, 40, 26, 8), "#262a44", 5);
  });
  g.drawImage(cv, -300, -300, W + 600, H + 600);
}
/** Hanging pendant lamp (kitchen) */
export function pendant(g: G, x: number, y: number, s: number, lw: number, on = 1, col = "#2f6fb0") {
  line(g, [[x, -400], [x, y - 80 * s]], lw * 0.7);
  if (on > 0) glow(g, x, y + 30 * s, 420 * s, "#ffd98a", 0.45 * on);
  ink(g, () => poly(g, [[x - 40 * s, y - 80 * s], [x + 40 * s, y - 80 * s], [x + 110 * s, y], [x - 110 * s, y]]), col, lw);
  fill(g, () => ell(g, x, y + 4 * s, 60 * s, 14 * s), on > 0 ? "#fff3c4" : "#9aa0b4");
}

/* ---------- the hall ---------- */
/** The hall at night. light 0..1 brings the warm bulb up. Bulb socket hangs at (540, bulbY). */
export function hall(g: G, scale: number, light: number) {
  const dark = cached(`hallDark`, W + 600, H + 600, RES(scale), (q) => hallPaint(q, 0));
  const lit = cached(`hallLit`, W + 600, H + 600, RES(scale), (q) => hallPaint(q, 1));
  g.drawImage(dark, -300, -300, W + 600, H + 600);
  if (light > 0) {
    g.save();
    g.globalAlpha = Math.min(1, light);
    g.drawImage(lit, -300, -300, W + 600, H + 600);
    g.restore();
  }
}
function hallPaint(q: G, L: number) {
  q.translate(300, 300);
  const C = (a: string, b: string) => (L > 0.5 ? b : a);
  fill(q, () => rr(q, -300, -300, W + 600, 1900, 0), C("#2c3358", "#e7c58e"));
  for (let x = -300; x < W + 300; x += 120) fill(q, () => rr(q, x, -300, 44, 1900, 0), C("#30385f", "#edcf9c"));
  // front door
  ink(q, () => rr(q, 60, 520, 330, 1080, 10), C("#1d2a4a", "#2f6fb0"), 8);
  inside(q, () => rr(q, 60, 520, 330, 1080, 10), () => {
    fill(q, () => rr(q, 110, 580, 230, 220, 6), C("#3b4a7a", "#a8d8ef"));
    if (L < 0.5) stars(q, 51, 8, 110, 580, 230, 220, 0);
    line(q, [[225, 580], [225, 800]], 6);
    ink(q, () => rr(q, 110, 880, 230, 300, 6), null, 5);
    ink(q, () => rr(q, 110, 1240, 230, 300, 6), null, 5);
  });
  ink(q, () => ell(q, 340, 1100, 16, 16), "#f2c94c", 5);
  // stairs on the right
  for (let i = 0; i < 8; i++) {
    const y = 1600 - i * 130, x = 640 + i * 70;
    ink(q, () => rr(q, x, y - 130, W + 300 - x, 130, 0), C("#3b2f4a", "#a8734e"), 6);
    fill(q, () => rr(q, x, y - 130, W + 300 - x, 26, 0), C("#4a3d5c", "#c9905e"));
  }
  line(q, [[600, 1500], [1180, 560]], 16, C("#1f1a2c", "#6e452e"), false);
  for (let i = 0; i < 9; i++) line(q, [[620 + i * 62, 1500 - i * 101], [620 + i * 62, 1600 - i * 101 + 20]], 7, C("#1f1a2c", "#6e452e"), false);
  // little table with Dad's photo and a paper aeroplane
  ink(q, () => rr(q, 400, 1350, 220, 26, 6), C("#3b2f4a", "#8a5a3c"), 7);
  for (const x of [420, 580]) ink(q, () => rr(q, x, 1376, 18, 230, 4), C("#3b2f4a", "#6e452e"), 5);
  picture(q, 470, 1270, 80, 100, 5, () => {
    fill(q, () => rr(q, 420, 1210, 100, 120, 0), C("#3b4a7a", "#f1d6a8"));
    fill(q, () => ell(q, 470, 1300, 36, 30), C("#2c4a3a", "#4f7d5c"));
    fill(q, () => ell(q, 470, 1255, 18, 20), C("#5a4040", "#d4936a"));
    fill(q, () => rr(q, 456, 1262, 28, 6, 3), C("#6a6a7a", "#c9cad3"));
  }, C("#5a4a3a", "#b98a4a"));
  paperPlane(q, 565, 1325, 0.7, -12, 5);
  // floor
  fill(q, () => rr(q, -300, 1600, W + 600, 1000, 0), C("#1f2240", "#9a6a48"));
  line(q, [[-300, 1600], [W + 300, 1600]], 8);
  for (let x = -300; x < W + 300; x += 110) line(q, [[x, 1600], [x - 160, 2300]], 3, C("#262a4a", "#8a5a3c"), false);
  // ceiling rose
  ink(q, () => ell(q, 540, -40, 60, 18), C("#3a4166", "#f4ead8"), 6);
}

export { stepLadder, streetLamp, sparkle, text, SIGN, UI, lgrad, mix, lighter, bulbBox, aisleSign, floorLamp, armchair, sideTable, rotaryPhone, wallClock, crt, screenError, calendar, picture, cloud, paperPlane, airliner };
