/** Render worker: a contiguous frame range piped as raw RGBA into its own ffmpeg (H.264) segment. */
import { spawn } from "node:child_process";
import { renderFrame } from "./frame";
import { SCENES } from "../scenes";
import { FPS, CFG } from "../config";

const arg = (k: string, d?: string) => {
  const i = process.argv.indexOf(`--${k}`);
  return i >= 0 ? process.argv[i + 1] : d;
};
const f0 = Number(arg("from")), f1 = Number(arg("to"));
const scale = Number(arg("scale", "1"));
const crf = arg("crf", "16");
const out = arg("out")!;
const first = renderFrame(SCENES, f0 / FPS, scale, CFG.render.grain);
const ff = spawn("ffmpeg", ["-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", `${first.w}x${first.h}`, "-r", String(FPS), "-i", "-",
  "-c:v", "libx264", "-preset", "medium", "-crf", crf!, "-pix_fmt", "yuv420p", "-g", "48", "-bf", "2", "-tune", "animation", "-movflags", "+faststart", out], { stdio: ["pipe", "inherit", "inherit"] });
const write = (buf: Uint8ClampedArray) => new Promise<void>((res) => {
  if (ff.stdin.write(Buffer.from(buf.buffer, buf.byteOffset, buf.byteLength))) res();
  else ff.stdin.once("drain", () => res());
});
const t0 = Date.now();
await write(first.data);
for (let f = f0 + 1; f < f1; f++) {
  const { data } = renderFrame(SCENES, f / FPS, scale, CFG.render.grain);
  await write(data);
  if ((f - f0) % 48 === 0) process.stderr.write(`[${out.split("/").pop()}] ${f - f0}/${f1 - f0} frames, ${((Date.now() - t0) / (f - f0 + 1)).toFixed(0)} ms/frame\n`);
}
ff.stdin.end();
await new Promise<void>((res, rej) => ff.on("close", (c) => (c === 0 ? res() : rej(new Error(`ffmpeg exited ${c}`)))));
