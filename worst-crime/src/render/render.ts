/**
 * Render CLI.
 *   still   --t 1.0,2.5 [--scale 0.5] [--dir renders/stills]          PNG frames at given times
 *   contact --scenes S01,S02 [--n 6] [--scale 0.25] [--out file.png]  contact sheet of sampled frames
 *   around  [--scale 0.25] [--out file.png]                           frames either side of every scene boundary
 *   video   --out file.mp4 [--scale 1] [--crf 16] [--workers 4] [--from s --to s]   silent video, parallel segments + concat copy
 */
import { createCanvas, ImageData } from "@napi-rs/canvas";
import { spawn } from "node:child_process";
import { mkdirSync, writeFileSync, rmSync } from "node:fs";
import { join, dirname, resolve } from "node:path";
import { renderFrame } from "./frame";
import { SCENES } from "../scenes";
import { FPS, NFRAMES, CFG, ROOT } from "../config";
import { UI as FONT } from "./fonts";

const mode = process.argv[2];
const arg = (k: string, d?: string) => {
  const i = process.argv.indexOf(`--${k}`);
  return i >= 0 ? process.argv[i + 1] : d;
};
const scale = Number(arg("scale", mode === "contact" || mode === "around" ? "0.25" : "0.5"));
function frameCanvas(t: number) {
  const f = renderFrame(SCENES, t, scale, CFG.render.grain);
  const cv = createCanvas(f.w, f.h);
  cv.getContext("2d").putImageData(new ImageData(f.data, f.w, f.h), 0, 0);
  return cv;
}
function sheet(items: { t: number; label: string }[], cols: number, out: string) {
  const cvs = items.map((it) => frameCanvas(it.t));
  const fw = cvs[0].width, fh = cvs[0].height;
  const rows = Math.ceil(items.length / cols);
  const S = createCanvas(cols * fw, rows * (fh + 22));
  const g = S.getContext("2d");
  g.fillStyle = "#111"; g.fillRect(0, 0, S.width, S.height);
  cvs.forEach((cv, i) => {
    const x = (i % cols) * fw, y = Math.floor(i / cols) * (fh + 22);
    g.drawImage(cv, x, y);
    g.fillStyle = "#ddd"; g.font = `14px "${FONT}"`;
    g.fillText(items[i].label, x + 4, y + fh + 16);
  });
  mkdirSync(dirname(out), { recursive: true });
  writeFileSync(out, S.toBuffer("image/png"));
  console.log("wrote", out);
}
if (mode === "still") {
  const dir = arg("dir", join(ROOT, "renders/stills"))!;
  mkdirSync(dir, { recursive: true });
  for (const ts of arg("t")!.split(",")) {
    const t = Number(ts);
    const p = join(dir, `t${t.toFixed(2)}.png`);
    writeFileSync(p, frameCanvas(t).toBuffer("image/png"));
    console.log("wrote", p);
  }
} else if (mode === "times") {
  const ts = arg("t")!.split(",").map(Number);
  sheet(ts.map((t) => ({ t, label: `${t.toFixed(2)}s` })), Number(arg("cols", "4")), arg("out", join(ROOT, "renders/times.png"))!);
} else if (mode === "contact") {
  const ids = arg("scenes")!.split(",");
  const n = Number(arg("n", "6"));
  const items: { t: number; label: string }[] = [];
  for (const id of ids) {
    const s = SCENES.find((x: { id: string }) => x.id === id)!;
    for (let i = 0; i < n; i++) {
      const t = s.start + ((i + 0.5) / n) * (s.end - s.start);
      items.push({ t, label: `${id} ${t.toFixed(2)}s` });
    }
  }
  sheet(items, Number(arg("cols", String(n))), arg("out", join(ROOT, `renders/contact_${ids.join("_")}.png`))!);
} else if (mode === "around") {
  const items: { t: number; label: string }[] = [];
  for (let i = 1; i < SCENES.length; i++) {
    const b = SCENES[i].start;
    items.push({ t: b - 2 / FPS, label: `${SCENES[i - 1].id}|${b.toFixed(2)}-` }, { t: b + 1 / FPS, label: `|${SCENES[i].id} +` });
  }
  sheet(items, 10, arg("out", join(ROOT, "renders/boundaries.png"))!);
} else if (mode === "video") {
  const out = resolve(arg("out")!); // absolute: the concat list resolves paths relative to itself
  const workers = Number(arg("workers", String(CFG.render.workers)));
  const f0 = Math.round(Number(arg("from", "0")) * FPS);
  const f1 = arg("to") ? Math.round(Number(arg("to")) * FPS) : NFRAMES;
  const crf = arg("crf", scale >= 1 ? String(CFG.render.crf_final) : String(CFG.render.crf_preview))!;
  const tmp = join(dirname(out), `.seg_${Date.now()}`);
  mkdirSync(tmp, { recursive: true });
  const n = f1 - f0;
  const segs: string[] = [];
  const jobs: Promise<void>[] = [];
  const t0 = Date.now();
  for (let w = 0; w < workers; w++) {
    const a = f0 + Math.floor((n * w) / workers), b = f0 + Math.floor((n * (w + 1)) / workers);
    if (b <= a) continue;
    const seg = join(tmp, `seg${w}.mp4`);
    segs.push(seg);
    jobs.push(new Promise((res, rej) => {
      const p = spawn("npx", ["tsx", join(ROOT, "src/render/worker.ts"), "--from", String(a), "--to", String(b), "--scale", String(scale), "--crf", crf, "--out", seg], { stdio: "inherit", cwd: ROOT });
      p.on("close", (c) => (c === 0 ? res() : rej(new Error(`worker ${w} exited ${c}`))));
    }));
  }
  await Promise.all(jobs);
  const list = join(tmp, "list.txt");
  writeFileSync(list, segs.map((s) => `file '${s}'`).join("\n"));
  await new Promise<void>((res, rej) => {
    const p = spawn("ffmpeg", ["-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", list, "-c", "copy", "-movflags", "+faststart", out], { stdio: "inherit" });
    p.on("close", (c) => (c === 0 ? res() : rej(new Error(`concat exited ${c}`))));
  });
  rmSync(tmp, { recursive: true, force: true });
  console.log(`wrote ${out}: ${n} frames in ${((Date.now() - t0) / 1000).toFixed(0)} s`);
} else {
  console.log("modes: still | contact | around | video");
}
