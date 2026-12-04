// Renders every frame of the composition with Remotion (Three.js on software WebGL)
// to a JPEG sequence in out/frames. FFmpeg then does the final encode (scripts/encode.mjs).
//   node scripts/render-video.mjs [--from N] [--to N]
import path from "node:path";
import fs from "node:fs";
import os from "node:os";
import { bundle } from "@remotion/bundler";
import { renderFrames, selectComposition } from "@remotion/renderer";
import { BROWSER, GL } from "./lib/browser.mjs";

const ROOT = path.resolve(import.meta.dirname, "..");
const OUT = path.join(ROOT, "out/frames");
const arg = (k) => { const i = process.argv.indexOf(k); return i > 0 ? Number(process.argv[i + 1]) : undefined; };

console.log("Bundling composition...");
const serveUrl = await bundle({ entryPoint: path.join(ROOT, "src/index.ts"), publicDir: path.join(ROOT, "public") });
const opts = { browserExecutable: BROWSER, chromiumOptions: { gl: GL }, inputProps: { withAudio: false } };
const composition = await selectComposition({ serveUrl, id: "TimeDilation", ...opts });
const from = arg("--from") ?? 0;
const to = arg("--to") ?? composition.durationInFrames - 1;
console.log(`${composition.width}x${composition.height} @ ${composition.fps} fps, frames ${from}-${to} of ${composition.durationInFrames}`);
if (from === 0) fs.rmSync(OUT, { recursive: true, force: true });
fs.mkdirSync(OUT, { recursive: true });

const t0 = Date.now();
let last = 0;
await renderFrames({
  composition,
  serveUrl,
  outputDir: OUT,
  imageFormat: "jpeg",
  jpegQuality: 94,
  frameRange: [from, to],
  concurrency: Math.max(1, Math.min(6, os.cpus().length)),
  timeoutInMilliseconds: 120000,
  onFrameUpdate: (done) => {
    const now = Date.now();
    if (now - last > 15000 || done === to - from + 1) {
      last = now;
      const el = (now - t0) / 1000;
      console.log(`  ${done}/${to - from + 1} frames  ${(done / el).toFixed(1)} fps  eta ${(((to - from + 1 - done) / Math.max(0.01, done / el)) / 60).toFixed(1)} min`);
    }
  },
  ...opts,
});
console.log(`Rendered in ${((Date.now() - t0) / 60000).toFixed(1)} min -> ${path.relative(ROOT, OUT)}`);
