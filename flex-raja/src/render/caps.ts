/** Measure every caption as actually drawn: painted box must stay inside x 90..900, y 230..1500. */
import { createCanvas } from "@napi-rs/canvas";
import { readFileSync } from "node:fs";
import { join } from "node:path";
import "../core/fonts";
import { ROOT } from "../episodes/ep01/index";
import { captions, type Cap } from "../episodes/ep01/captions";
const D = JSON.parse(readFileSync(join(ROOT, "data/ep01.cues.json"), "utf8")), all: Cap[] = D.cues.flatMap((c: { captions: Cap[] }) => c.captions), draw = captions(all); let bad = 0;
for (const q of all) {
  const c = createCanvas(1080, 1920), g = c.getContext("2d"); draw({ g, F: q.from + 6, f: 0 } as never); const d = g.getImageData(0, 0, 1080, 1920).data; let x0 = 9999, x1 = -1, y0 = 9999, y1 = -1;
  for (let y = 0; y < 1920; y++) for (let x = 0; x < 1080; x++) if (d[(y * 1080 + x) * 4 + 3] > 40) { if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
  const ok = x0 >= 90 && x1 <= 900 && y0 >= 230 && y1 <= 1500 && q.text.split("\n").length <= 2; if (!ok) bad++; console.log(ok ? "ok " : "OUT", `x ${x0}-${x1}  y ${y0}-${y1}`, `${q.to - q.from} frames`, q.text.replace("\n", " / "));
}
console.log(bad ? `${bad} outside` : "all captions inside the safe area");
