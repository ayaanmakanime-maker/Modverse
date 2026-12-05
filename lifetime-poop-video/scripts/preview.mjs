// Low-resolution preview stills for QC: renders frames at the given times and tiles them.
//   node scripts/preview.mjs out/sheet.png hook:3.2 lab:5 120.5 ...   (scene:seconds or absolute seconds)
// PREVIEW_SCALE (default 0.4) sets the resolution.
import path from "node:path";
import fs from "node:fs";
import { execFileSync } from "node:child_process";
import { bundle } from "@remotion/bundler";
import { renderStill, selectComposition } from "@remotion/renderer";
import { BROWSER, GL } from "./lib/browser.mjs";
import { FFMPEG } from "./lib/bin.mjs";

const ROOT = path.resolve(import.meta.dirname, "..");
const [out, ...times] = process.argv.slice(2);
const TL = JSON.parse(fs.readFileSync(path.join(ROOT, "src/data/timeline.json"), "utf8"));
const scale = Number(process.env.PREVIEW_SCALE ?? 0.4);
const serveUrl = await bundle({ entryPoint: path.join(ROOT, "src/index.ts"), publicDir: path.join(ROOT, "public") });
const opts = { browserExecutable: BROWSER, chromiumOptions: { gl: GL }, inputProps: { withAudio: false } };
const composition = await selectComposition({ serveUrl, id: "LifetimePoop", ...opts });
const files = [];
const tmp = path.join(ROOT, "out/preview");
fs.mkdirSync(tmp, { recursive: true });
for (const [i, spec] of times.entries()) {
  let sec = Number(spec);
  if (spec.includes(":")) { const [id, s] = spec.split(":"); sec = TL.scenes.find((x) => x.id === id).start + Number(s); }
  const frame = Math.min(composition.durationInFrames - 1, Math.round(sec * TL.fps));
  const f = path.join(tmp, `p${i}.png`);
  const t0 = Date.now();
  await renderStill({ composition, serveUrl, output: f, frame, scale, timeoutInMilliseconds: 120000, ...opts });
  console.log(`${spec} -> frame ${frame} (${Date.now() - t0} ms)`);
  files.push(f);
}
if (files.length === 1) fs.copyFileSync(files[0], out);
else execFileSync(FFMPEG, ["-loglevel", "error", "-y", ...files.flatMap((f) => ["-i", f]), "-filter_complex", `hstack=inputs=${files.length}`, out]);
console.log("wrote", out);
