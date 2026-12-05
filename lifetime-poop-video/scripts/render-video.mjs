// Renders every frame with Remotion (Three.js on WebGL) to a JPEG sequence in out/frames.
// FFmpeg then does the final encode (scripts/encode.mjs).
//   node scripts/render-video.mjs [--from N] [--to N] [--scene id]
// Concurrency adapts to CPU count and memory (2-3 tabs on an 8 GB MacBook Air);
// RENDER_CONCURRENCY overrides it.
import path from "node:path";
import fs from "node:fs";
import { bundle } from "@remotion/bundler";
import { renderFrames, selectComposition } from "@remotion/renderer";
import { BROWSER, GL, concurrency } from "./lib/browser.mjs";

const ROOT = path.resolve(import.meta.dirname, "..");
const OUT = path.join(ROOT, "out/frames");
const arg = (k) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : undefined; };
const TL = JSON.parse(fs.readFileSync(path.join(ROOT, "src/data/timeline.json"), "utf8"));

console.log("Bundling composition...");
const serveUrl = await bundle({ entryPoint: path.join(ROOT, "src/index.ts"), publicDir: path.join(ROOT, "public") });
const opts = { browserExecutable: BROWSER, chromiumOptions: { gl: GL }, inputProps: { withAudio: false } };
const composition = await selectComposition({ serveUrl, id: "LifetimePoop", ...opts });
let from = Number(arg("--from") ?? 0), to = Number(arg("--to") ?? composition.durationInFrames - 1);
if (arg("--scene")) {
  const i = TL.scenes.findIndex((s) => s.id === arg("--scene"));
  from = TL.scenes[i].startFrame;
  to = Math.min(composition.durationInFrames - 1, from + TL.scenes[i].durationFrames - 1);
}
const conc = concurrency();
console.log(`${composition.width}x${composition.height} @ ${composition.fps} fps, frames ${from}-${to} of ${composition.durationInFrames}, ${conc} tabs, GL=${GL}`);
if (from === 0 && to === composition.durationInFrames - 1) fs.rmSync(OUT, { recursive: true, force: true });
fs.mkdirSync(OUT, { recursive: true });
const t0 = Date.now();
let last = 0;
await renderFrames({
  composition, serveUrl, outputDir: OUT, imageFormat: "jpeg", jpegQuality: 93, frameRange: [from, to],
  concurrency: conc, timeoutInMilliseconds: 180000,
  onFrameUpdate: (done) => {
    const now = Date.now();
    if (now - last > 30000 || done === to - from + 1) {
      last = now;
      const el = (now - t0) / 1000;
      console.log(`  ${done}/${to - from + 1} frames  ${(done / el).toFixed(2)} fps  eta ${(((to - from + 1 - done) / Math.max(0.01, done / el)) / 60).toFixed(1)} min`);
    }
  },
  ...opts,
});
console.log(`Rendered in ${((Date.now() - t0) / 60000).toFixed(1)} min -> ${path.relative(ROOT, OUT)}`);
