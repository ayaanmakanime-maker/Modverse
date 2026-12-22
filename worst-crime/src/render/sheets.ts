import { createCanvas } from "@napi-rs/canvas";
import { writeFileSync, mkdirSync } from "node:fs";
import "./fonts";
import { at, D, fillAll, dots, type G } from "../draw/ink";
import { bust, type Look, type Face, L, NEON } from "../draw/people";
import { figure, hand, walk, kid, baby } from "../draw/figure";
import { ADAM, EVE, JUDGE, GIRL, WIFE, LAW, JURY, BROS, COP } from "../draw/cast";
const mode = process.argv[2] ?? "a";
const cv = createCanvas(2400, 1350), g = cv.getContext("2d") as unknown as G;
D.k = 1; D.scale = 1;
const bg = (c: string, x: number, y: number, w: number, h: number) => { g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip(); g.fillStyle = c; g.fillRect(x, y, w, h); dots(g, [x, y, x + w, y + h], [x, y + h], [x + w, y], 0.5, 0, "#00000033", 16); g.restore(); };
const cell = (d: Look, f: Face, x: number, y: number, w: number, h: number, s: number, c: string, o = {}) => { g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip(); bg(c, x, y, w, h); at(g, x + w / 2, y + h * 0.4, s, 0, () => bust(g, d, { face: f, ...o })); g.restore(); };
if (mode === "a") {
  const F: Face[] = [{ turn: 0.0 }, { turn: 0.9, look: [0.6, 0] }, { turn: -0.9, brow: [1, -0.4], wet: true, tears: 0.6, mouth: 0.4, curve: -0.6 }, { turn: 0.5, brow: [-1, 0.5], mouth: 0.8, teeth: true, squint: 0.4 }];
  F.forEach((f, i) => cell(ADAM, f, i * 600, 0, 600, 675, 1.35, ["#5b2bd0", "#0fb5c9", "#ff2f7e", "#231240"][i]));
  F.forEach((f, i) => cell(EVE, i === 3 ? { turn: 0, brow: [0.4, 0], look: [0, 0] } : f, i * 600, 675, 600, 675, 1.35, ["#ff2f7e", "#231240", "#0fb5c9", "#c9c4d8"][i]));
} else if (mode === "b") {
  const all = [JUDGE, WIFE, GIRL, ...LAW, COP, ...BROS, JURY[0]];
  all.forEach((d, i) => cell(d, { turn: [0, 0.7, -0.6, 0.3][i % 4], curve: 0.4, brow: [0, 0.4] }, (i % 6) * 400, Math.floor(i / 6) * 675, 400, 675, 0.95, ["#7a0f2a", "#ffb81c", "#5b2bd0", "#0fb5c9"][i % 4]));
} else if (mode === "d") {
  bg("#5b2bd0", 0, 0, 2400, 1350);
  const w1 = walk(0.12, 1), w2 = walk(0.4, 1);
  at(g, 200, 600, 0.95, 0, () => figure(g, ADAM, { face: { turn: 0 } }));
  at(g, 560, 600, 0.95, 0, () => figure(g, ADAM, { face: { turn: 0.9 }, width: 0.6, lean: 5, ...w1, frontArm: "L" }));
  at(g, 920, 600, 0.95, 0, () => figure(g, ADAM, { face: { turn: 0.9 }, width: 0.6, lean: 5, ...w2, frontArm: "L" }));
  at(g, 1280, 600, 0.95, 0, () => figure(g, JUDGE, { face: { turn: 0.4 }, armR: [40, 130], hR: "point" }));
  at(g, 1600, 600, 0.95, 0, () => figure(g, EVE, { face: { turn: -0.6 }, armL: [-30, 60], armR: [30, -70] }));
  at(g, 1900, 600, 0.95, 0, () => figure(g, LAW[0], { face: { turn: 0.5 }, armR: [30, -110], hR: "fist", legL: [-12, -6], legR: [12, 4] }));
  at(g, 2200, 600, 0.95, 0, () => figure(g, BROS[0], { face: { turn: -0.4, mouth: 0.6, curve: -0.5, tears: 1 }, armL: [-60, -150], armR: [60, 150], hL: "fist", hR: "fist" }));
} else if (mode === "e") {
  bg("#0fb5c9", 0, 0, 2400, 1350);
  (["open", "relax", "point", "fist", "cup", "flat"] as const).forEach((p, i) => { at(g, 200 + i * 400, 560, 2.2, 0, () => hand(g, i % 2 ? EVE.skin : ADAM.skin, p, { sleeve: "#ffb81c", paint: i === 0 ? "#d8102e" : null })); at(g, 200 + i * 400, 1150, 1.6, 0, () => hand(g, WIFE.skin, p, { flip: true, back: true, nails: "#ff2f6a", ink: 6 })); });
  at(g, 2150, 1080, 1, 0, () => kid(g, GIRL.skin, "#3b1a4a", "#19c8b4", { turn: 0.4, mouth: 0.4 }));
  at(g, 1800, 1200, 1, 0, () => baby(g, GIRL.skin, "#fff2c8", true));
} else JURY.forEach((d, i) => cell(d, { turn: [0, 0.7, -0.6, 0.3][i % 4], curve: 0.5 }, (i % 6) * 400, Math.floor(i / 6) * 675, 400, 675, 0.95, ["#7a0f2a", "#ffb81c", "#5b2bd0", "#0fb5c9"][i % 4]));
void L; void NEON; void fillAll;
mkdirSync("renders", { recursive: true });
writeFileSync(`renders/sheet_${mode}.png`, cv.toBuffer("image/png"));
