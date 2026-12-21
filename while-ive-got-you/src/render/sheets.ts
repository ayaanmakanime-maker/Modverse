/** Character sheets: each design in its key poses and expressions (storyboard/character_sheets/*.png). */
import { createCanvas } from "@napi-rs/canvas";
import { mkdirSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { ROOT } from "../config";
import { drawChar, type Design, type Pose, type Face } from "../characters/rig";
import { SON, DAD, DAD_YOUNG, BRO } from "../characters/cast";
import { text, vgrad, INK } from "../draw/flat";
import { SIGN, UI } from "./fonts";

const out = join(ROOT, "storyboard/character_sheets");
mkdirSync(out, { recursive: true });

function sheet(d: Design, file: string, note: string, extra: Partial<Pose>[] = []) {
  const Wd = 2560, Hd = 1500;
  const cv = createCanvas(Wd, Hd);
  const g = cv.getContext("2d");
  g.fillStyle = vgrad(g, 0, Hd, [[0, "#2a2850"], [0.6, "#5a4a72"], [1, "#e8b48c"]]);
  g.fillRect(0, 0, Wd, Hd);
  text(g, `${d.name}`, 60, 70, 64, SIGN, "#fff4dc", "left");
  text(g, note, 60, 128, 30, UI, "#f2e6d6", "left");
  const poses: Partial<Pose>[] = [
    { face: { eyes: "open", mouth: "smile", brows: "neutral" } },
    { turn: 0.5, tilt: -4, face: { eyes: "open", mouth: "talk", open: 0.7, brows: "up", look: [0.6, 0] }, armR: { a: 40, b: 90, hand: "open" } },
    { legs: "sit", face: { eyes: "sad", mouth: "frown", brows: "sad", look: [0, 0.6] }, armL: { a: 10, b: 40 }, armR: { a: 10, b: 40 } },
    { phone: { side: 1, kind: d === DAD ? "handset" : "mobile" }, face: { eyes: "half", mouth: "smirk", brows: "soft" } },
    ...extra,
  ];
  poses.forEach((pp, i) => {
    const x = 260 + i * 420;
    drawChar(g, d, { x, y: 1380, s: 1.45, ...pp } as Pose);
  });
  // expression strip
  const faces: [string, Face][] = [
    ["neutral", { eyes: "open", mouth: "flat" }], ["happy", { eyes: "happy", mouth: "grin" }], ["laugh", { eyes: "happy", mouth: "laugh", brows: "up" }],
    ["sad", { eyes: "sad", mouth: "frown", brows: "sad" }], ["crying", { eyes: "sad", mouth: "wobble", brows: "worried", tears: 1, well: 1 }],
    ["shock", { eyes: "wide", mouth: "o", brows: "up", open: 0.6 }], ["worried", { eyes: "open", mouth: "frown", brows: "worried" }],
  ];
  faces.forEach(([n, f], i) => {
    const x = 2130 + (i % 2) * 250, y = 230 + Math.floor(i / 2) * 300;
    g.save();
    drawChar(g, d, { x, y: y + 760 * 0.42, s: 0.42 * 1, hideBody: true, face: f });
    g.restore();
    text(g, n, x, y + 140, 26, UI, "#fff4dc");
  });
  writeFileSync(join(out, file), cv.toBuffer("image/png"));
  console.log("wrote", join(out, file));
}

const only = process.argv[2];
const list: [Design, string, string][] = [
  [SON, "sam.png", "\"You\": early thirties, curly brown hair, mustard corduroy jacket, cream tee, charcoal trousers"],
  [DAD, "dad.png", "Dad: retired aircraft engineer, grey moustache, square glasses, green cardigan, slippers"],
  [DAD_YOUNG, "dad_young.png", "Dad, thirty years earlier: dark hair and moustache, orange boiler suit"],
  [BRO, "robbie.png", "Robbie, the little brother: rust beanie, sandy hair, freckles, purple hoodie"],
];
for (const [d, f, n] of list) if (!only || f.startsWith(only)) sheet(d, f, n);
void INK;
