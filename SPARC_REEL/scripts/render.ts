/**
 * SPARC render CLI (Remotion, Node side). Bundles once per run.
 *   npx tsx scripts/render.ts stills <frame|a-b/step>... [--scale 0.5] [--out dir] [--comp SPARC]
 *   npx tsx scripts/render.ts video <out.mp4> [--range a-b] [--comp SPARC] [--scale 1]
 *   npx tsx scripts/render.ts scenes            (renders each scene S1..S7 to scenes/renders/Sx.mp4)
 */
import { bundle } from "@remotion/bundler";
import { renderMedia, renderStill, selectComposition } from "@remotion/renderer";
import fs from "node:fs";
import path from "node:path";

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const BROWSER = process.env.REMOTION_BROWSER ?? "/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell";
const browserExecutable = fs.existsSync(BROWSER) ? BROWSER : null;
const chromiumOptions = { gl: "angle" as const };
const args = process.argv.slice(2);
const opt = (k: string, d?: string) => {
  const i = args.indexOf(`--${k}`);
  return i >= 0 ? args[i + 1] : d;
};
const positional = args.filter((a, i) => !a.startsWith("--") && !(i > 0 && args[i - 1].startsWith("--")));

async function main() {
  const [cmd, ...rest] = positional;
  const t0 = Date.now();
  const serveUrl = await bundle({ entryPoint: path.join(ROOT, "scenes/index.ts"), publicDir: path.join(ROOT, "assets") });
  const id = opt("comp", "SPARC")!;
  const composition = await selectComposition({ serveUrl, id, browserExecutable, chromiumOptions });
  if (cmd === "stills") {
    const out = opt("out", path.join(ROOT, "cache/stills"))!;
    fs.mkdirSync(out, { recursive: true });
    const frames: number[] = [];
    for (const r of rest) {
      const m = r.match(/^(\d+)-(\d+)(?:\/(\d+))?$/);
      if (m) for (let f = +m[1]; f <= +m[2]; f += +(m[3] ?? 10)) frames.push(f);
      else frames.push(+r);
    }
    for (const frame of frames) {
      const output = path.join(out, `f${String(frame).padStart(4, "0")}.png`);
      await renderStill({ serveUrl, composition, frame, output, scale: +opt("scale", "0.5")!, browserExecutable, chromiumOptions });
      process.stdout.write(`${output}\n`);
    }
  } else if (cmd === "video") {
    const output = rest[0];
    const range = opt("range");
    fs.mkdirSync(path.dirname(output), { recursive: true });
    let last = -1;
    await renderMedia({
      serveUrl, composition, codec: "h264", outputLocation: output, scale: +opt("scale", "1")!,
      crf: +opt("crf", "14")!, pixelFormat: "yuv420p", colorSpace: "bt709", x264Preset: "slow",
      imageFormat: "jpeg", jpegQuality: 95, muted: true,
      frameRange: range ? (range.split("-").map(Number) as [number, number]) : null,
      concurrency: +opt("concurrency", "4")!, browserExecutable, chromiumOptions, timeoutInMilliseconds: 120000,
      onProgress: ({ progress, renderedFrames }) => {
        const pct = Math.floor(progress * 100);
        if (pct >= last + 5) {
          last = pct;
          process.stdout.write(`  render ${pct}% frames=${renderedFrames} (${((Date.now() - t0) / 1000).toFixed(0)}s)\n`);
        }
      },
    });
    process.stdout.write(`${output}\n`);
  } else {
    throw new Error(`unknown command ${cmd}`);
  }
  process.stdout.write(`done in ${((Date.now() - t0) / 1000).toFixed(1)}s\n`);
}
main().catch((e) => {
  console.error(e);
  process.exit(1);
});
