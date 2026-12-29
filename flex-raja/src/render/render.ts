/**
 * Flex01 renderer.
 *   sheet  --shots E01_01,E01_02 [--n 6] [--scale .25] [--out f.png]   evenly sampled frames of shots
 *   frames --f 0,12,96 [--scale .4] [--cols 6] [--out f.png]           chosen absolute frames
 *   still  --f 168 [--scale 1] [--out f.png]                           one frame
 *   video  --out f.mp4 [--scale 1] [--crf 14] [--workers 4] [--from a --to b]   silent picture, frame-exact
 */
import { createCanvas } from "@napi-rs/canvas";
import { spawn } from "node:child_process";
import { mkdirSync, writeFileSync, rmSync } from "node:fs";
import { join, dirname, resolve } from "node:path";
import { renderFrame, FPS } from "../core/stage";
import { SHOTS, OVERLAY, FRAMES, ROOT } from "../episodes/ep01/index";
const mode = process.argv[2], arg = (k: string, d?: string) => { const i = process.argv.indexOf(`--${k}`); return i >= 0 ? process.argv[i + 1] : d; };
const scale = Number(arg("scale", mode === "still" || mode === "video" ? "1" : "0.28"));
function cv(F: number) { const r = renderFrame(SHOTS, F, scale, OVERLAY), c = createCanvas(r.w, r.h), g = c.getContext("2d"), im = g.createImageData(r.w, r.h); im.data.set(r.data); g.putImageData(im, 0, 0); return c; }
function sheet(it: { F: number; l: string }[], cols: number, out: string) {
  const c = it.map((q) => cv(q.F)), w = c[0].width, h = c[0].height, R = Math.ceil(it.length / cols), S = createCanvas(cols * (w + 6), R * (h + 26)), g = S.getContext("2d"); g.fillStyle = "#15101c"; g.fillRect(0, 0, S.width, S.height);
  c.forEach((q, i) => { const x = (i % cols) * (w + 6), y = Math.floor(i / cols) * (h + 26); g.drawImage(q, x, y); g.fillStyle = "#fff"; g.font = '16px "MuktaLatin"'; g.fillText(it[i].l, x + 4, y + h + 18); });
  mkdirSync(dirname(out), { recursive: true }); writeFileSync(out, S.toBuffer("image/png")); console.log("wrote", out);
}
if (mode === "sheet") { const n = Number(arg("n", "6")), it: { F: number; l: string }[] = []; for (const id of arg("shots")!.split(",")) { const s = SHOTS.find((q) => q.id === id)!; for (let i = 0; i < n; i++) { const F = s.from + Math.min(s.to - s.from - 1, Math.round(((i + 0.3) / n) * (s.to - s.from))); it.push({ F, l: `${id.slice(4)}  f${F}` }); } } sheet(it, Number(arg("cols", String(n))), arg("out", join(ROOT, "renders/sheet.png"))!); }
else if (mode === "frames") sheet(arg("f")!.split(",").map((q) => ({ F: +q, l: `f${q}  ${(+q / FPS).toFixed(2)}s` })), Number(arg("cols", "6")), arg("out", join(ROOT, "renders/frames.png"))!);
else if (mode === "still") { const F = +arg("f")!, o = arg("out", join(ROOT, `renders/f${F}.png`))!; mkdirSync(dirname(o), { recursive: true }); writeFileSync(o, cv(F).toBuffer("image/png")); console.log("wrote", o); }
else if (mode === "worker") {
  const a = +arg("from")!, b = +arg("to")!, w = Math.round(1080 * scale), h = Math.round(1920 * scale), ff = spawn("ffmpeg", ["-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", `${w}x${h}`, "-r", String(FPS), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:v", "libx264", "-preset", "medium", "-crf", arg("crf", "14")!, "-pix_fmt", "yuv420p", "-g", "48", "-tune", "animation", arg("out")!], { stdio: ["pipe", "inherit", "inherit"] });
  for (let F = a; F < b; F++) { const d = renderFrame(SHOTS, F, scale, OVERLAY).data; if (!ff.stdin.write(Buffer.from(d.buffer, d.byteOffset, d.byteLength))) await new Promise<void>((r) => ff.stdin.once("drain", () => r())); }
  ff.stdin.end(); await new Promise<void>((r, j) => ff.on("close", (c) => (c === 0 ? r() : j(new Error(`ffmpeg ${c}`)))));
} else if (mode === "video") {
  const out = resolve(arg("out")!), a = +arg("from", "0")!, b = +arg("to", String(FRAMES))!, W = +arg("workers", "4")!, tmp = join(dirname(out), `.seg_${process.pid}`), t0 = Date.now(); mkdirSync(tmp, { recursive: true });
  // interleaved short chunks keep all workers busy whatever each shot costs
  const chunks: [number, number][] = []; for (let q = a; q < b; q += 48) chunks.push([q, Math.min(b, q + 48)]); let nx = 0;
  const run = async () => { while (nx < chunks.length) { const i = nx++, [x, y] = chunks[i]; await new Promise<void>((r, j) => { const p = spawn(process.execPath, ["--import", "tsx", join(ROOT, "src/render/render.ts"), "worker", "--from", String(x), "--to", String(y), "--scale", String(scale), "--crf", arg("crf", "14")!, "--out", join(tmp, `${String(i).padStart(3, "0")}.mp4`)], { cwd: ROOT, stdio: "inherit" }); p.on("close", (c) => (c === 0 ? r() : j(new Error(`frames ${x}-${y} failed`)))); }); } };
  await Promise.all(Array.from({ length: W }, run)); writeFileSync(join(tmp, "l.txt"), chunks.map((_, i) => `file '${String(i).padStart(3, "0")}.mp4'`).join("\n"));
  await new Promise<void>((r, j) => { const p = spawn("ffmpeg", ["-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", join(tmp, "l.txt"), "-c", "copy", "-movflags", "+faststart", out], { stdio: "inherit" }); p.on("close", (c) => (c === 0 ? r() : j(new Error("concat")))); }); rmSync(tmp, { recursive: true, force: true }); console.log(`wrote ${out}: ${b - a} frames in ${((Date.now() - t0) / 1000).toFixed(0)} s`);
} else console.log("modes: sheet | frames | still | video");
