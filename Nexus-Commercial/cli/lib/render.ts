/**
 * Final video rendering system + still/QA renderer (Node side).
 * Bundles once per process and renders stills or full videos through @remotion/renderer.
 */
import { bundle } from "@remotion/bundler";
import { renderMedia, renderStill, selectComposition } from "@remotion/renderer";
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";

export const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), "../..");
const BROWSER = process.env.REMOTION_BROWSER ?? "/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell";
const browserExecutable = fs.existsSync(BROWSER) ? BROWSER : null;
const chromiumOptions = { gl: "angle" as const };

let bundled: string | null = null;
export async function getBundle() {
  if (bundled) return bundled;
  bundled = await bundle({ entryPoint: path.join(ROOT, "src/index.ts"), publicDir: path.join(ROOT, "assets") });
  return bundled;
}

export async function stills(compId: string, frames: number[], outDir: string, opts: { scale?: number; props?: Record<string, unknown>; prefix?: string } = {}) {
  const serveUrl = await getBundle();
  const composition = await selectComposition({ serveUrl, id: compId, inputProps: opts.props ?? {}, browserExecutable, chromiumOptions });
  fs.mkdirSync(outDir, { recursive: true });
  const files: string[] = [];
  for (const frame of frames) {
    const output = path.join(outDir, `${opts.prefix ?? "f"}_${String(frame).padStart(5, "0")}.png`);
    await renderStill({ serveUrl, composition, frame, output, scale: opts.scale ?? 0.5, inputProps: opts.props ?? {}, browserExecutable, chromiumOptions });
    files.push(output);
    process.stdout.write(`  still ${frame} → ${path.relative(ROOT, output)}\n`);
  }
  return files;
}

export function contactSheet(files: string[], out: string, cols = 4, labelFrames = true) {
  if (!files.length) return;
  const args: string[] = ["-y", "-v", "error"];
  files.forEach((f) => args.push("-i", f));
  const n = files.length;
  const rows = Math.ceil(n / cols);
  // tile size follows the first frame's aspect (portrait frames get tall tiles)
  const [fw, fh] = execFileSync("ffprobe", ["-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", files[0]]).toString().trim().split(",").map(Number);
  const TW = fh > fw ? 360 : 480, TH = Math.round((TW * fh) / fw / 2) * 2;
  const pads: string[] = [];
  files.forEach((f, i) => {
    const label = labelFrames ? `,drawtext=text='${path.basename(f, ".png")}':x=10:y=10:fontsize=18:fontcolor=white:box=1:boxcolor=black@0.5` : "";
    pads.push(`[${i}:v]scale=${TW}:${TH}${label}[v${i}]`);
  });
  const blanks = rows * cols - n;
  for (let b = 0; b < blanks; b++) pads.push(`color=black:s=${TW}x${TH}:d=1[b${b}]`);
  const inputs = [...files.map((_, i) => `[v${i}]`), ...Array.from({ length: blanks }, (_, b) => `[b${b}]`)].join("");
  const layout = Array.from({ length: rows * cols }, (_, i) => `${(i % cols) * TW}_${Math.floor(i / cols) * TH}`).join("|");
  const filter = `${pads.join(";")};${inputs}xstack=inputs=${rows * cols}:layout=${layout}[out]`;
  args.push("-filter_complex", filter, "-map", "[out]", "-frames:v", "1", out);
  execFileSync("ffmpeg", args);
}

export async function video(compId: string, output: string, opts: { scale?: number; props?: Record<string, unknown>; crf?: number; frameRange?: [number, number]; concurrency?: number; muted?: boolean } = {}) {
  const serveUrl = await getBundle();
  const composition = await selectComposition({ serveUrl, id: compId, inputProps: opts.props ?? {}, browserExecutable, chromiumOptions });
  fs.mkdirSync(path.dirname(output), { recursive: true });
  let last = -1;
  const t0 = Date.now();
  await renderMedia({
    serveUrl,
    composition,
    codec: "h264",
    outputLocation: output,
    inputProps: opts.props ?? {},
    scale: opts.scale ?? 1,
    crf: opts.crf ?? 16,
    pixelFormat: "yuv420p",
    colorSpace: "bt709", // limited-range BT.709 (plain yuv420p, not full-range yuvj420p)
    audioCodec: "aac",
    audioBitrate: "320k",
    x264Preset: "slow",
    imageFormat: "jpeg",
    jpegQuality: 95,
    frameRange: opts.frameRange ?? null,
    concurrency: opts.concurrency ?? 4,
    muted: opts.muted ?? false,
    browserExecutable,
    chromiumOptions,
    onProgress: ({ progress }) => {
      const pct = Math.floor(progress * 100);
      if (pct >= last + 5) {
        last = pct;
        const el = (Date.now() - t0) / 1000;
        process.stdout.write(`  render ${pct}%  (${el.toFixed(0)}s elapsed)\n`);
      }
    },
  });
  return output;
}
