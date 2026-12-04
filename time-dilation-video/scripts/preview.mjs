// Preview / QC tool: renders stills at given times (seconds) and tiles them into a contact sheet.
//   node scripts/preview.mjs out/preview/hook.png 0.8 2.5 4.6 7
import path from "node:path";
import fs from "node:fs";
import { execFileSync } from "node:child_process";
import { bundle } from "@remotion/bundler";
import { renderStill, selectComposition } from "@remotion/renderer";
import { BROWSER, GL } from "./lib/browser.mjs";

const ROOT = path.resolve(import.meta.dirname, "..");
const [outFile, ...times] = process.argv.slice(2);
const scale = Number(process.env.PREVIEW_SCALE ?? 0.4);
const serveUrl = process.env.SERVE_URL ?? (await bundle({ entryPoint: path.join(ROOT, "src/index.ts"), publicDir: path.join(ROOT, "public") }));
const comp = await selectComposition({ serveUrl, id: "TimeDilation", browserExecutable: BROWSER, chromiumOptions: { gl: GL }, inputProps: { withAudio: false } });
const tmp = fs.mkdtempSync(path.join(ROOT, "out/.stills-"));
const files = [];
for (const s of times) {
  const frame = Math.min(comp.durationInFrames - 1, Math.round(Number(s) * comp.fps));
  const f = path.join(tmp, `f${frame}.png`);
  await renderStill({ composition: comp, serveUrl, output: f, frame, scale, browserExecutable: BROWSER, chromiumOptions: { gl: GL }, inputProps: { withAudio: false } });
  files.push(f);
}
fs.mkdirSync(path.dirname(path.resolve(outFile)), { recursive: true });
const inputs = files.flatMap((f) => ["-i", f]);
const filter = files.length > 1 ? [`-filter_complex`, `${files.map((_, i) => `[${i}:v]`).join("")}hstack=inputs=${files.length}`] : [];
execFileSync("ffmpeg", ["-loglevel", "error", "-y", ...inputs, ...filter, outFile]);
fs.rmSync(tmp, { recursive: true });
console.log(`wrote ${outFile} (${times.join(", ")} s)`);
