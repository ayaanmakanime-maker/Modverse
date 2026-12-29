/** A blank painted board for design sheets. */
import { createCanvas } from "@napi-rs/canvas";
import { mkdirSync, writeFileSync } from "node:fs";
import "../core/fonts";
import { D, PAL, INK, at, lettering, texture, type G } from "../core/paint";
export function board(w: number, h: number, scale: number, file: string, fn: (g: G) => void, bg = "#e9c98f") {
  const c = createCanvas(Math.round(w * scale), Math.round(h * scale)), g = c.getContext("2d");
  g.scale(scale, scale); D.scale = scale; D.k = 1; D.d = 3; D.pen = 1;
  g.fillStyle = bg; g.fillRect(0, 0, w, h);
  texture(g, { x0: 0, y0: 0, w, h }, 8, 0.5, 4);
  fn(g);
  mkdirSync("renders", { recursive: true }); writeFileSync(file, c.toBuffer("image/png")); console.log("wrote", file);
}
