/**
 * QA pipeline: technical validation of a rendered file against the project's delivery spec.
 * Checks container/codec/pixel format/size/fps/duration, loudness (EBU R128), true peak, black
 * frames and frozen frames, and samples a contact sheet so a human (or agent) inspects real frames.
 */
import { execFileSync, spawnSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { contactSheet } from "./render";

export type Spec = { width: number; height: number; fps: number; minDuration: number; maxDuration: number; lufs: number; truePeak: number };
export type Check = { name: string; ok: boolean; value: string; expected: string };

const num = (s: string | undefined) => (s === undefined ? NaN : Number(s));

export function probe(file: string) {
  const out = execFileSync("ffprobe", ["-v", "error", "-show_streams", "-show_format", "-of", "json", file]).toString();
  return JSON.parse(out) as { streams: Array<Record<string, string>>; format: Record<string, string> };
}

export function loudness(file: string) {
  const r = spawnSync("ffmpeg", ["-hide_banner", "-nostats", "-i", file, "-filter_complex", "ebur128=peak=true", "-f", "null", "-"], { encoding: "utf8" });
  const log = r.stderr;
  const summary = log.slice(log.lastIndexOf("Summary:"));
  const I = num(/I:\s+(-?[\d.]+) LUFS/.exec(summary)?.[1]);
  const LRA = num(/LRA:\s+([\d.]+) LU/.exec(summary)?.[1]);
  const TP = num(/Peak:\s+(-?[\d.]+) dBFS/.exec(summary)?.[1]);
  return { I, LRA, TP };
}

export function detect(file: string) {
  const r = spawnSync(
    "ffmpeg",
    ["-hide_banner", "-nostats", "-i", file, "-vf", "blackdetect=d=0.25:pix_th=0.04,freezedetect=n=0.0008:d=1.2", "-an", "-f", "null", "-"],
    { encoding: "utf8", maxBuffer: 64 * 1024 * 1024 },
  );
  const black = [...r.stderr.matchAll(/black_start:([\d.]+) black_end:([\d.]+)/g)].map((m) => [Number(m[1]), Number(m[2])]);
  const freezeStarts = [...r.stderr.matchAll(/freeze_start: ([\d.]+)/g)].map((m) => Number(m[1]));
  const freezeEnds = [...r.stderr.matchAll(/freeze_end: ([\d.]+)/g)].map((m) => Number(m[1]));
  const freeze = freezeStarts.map((s, i) => [s, freezeEnds[i] ?? NaN]);
  return { black, freeze };
}

export function qa(file: string, spec: Spec, outDir: string, sampleEvery = 2) {
  fs.mkdirSync(outDir, { recursive: true });
  const p = probe(file);
  const v = p.streams.find((s) => s.codec_type === "video")!;
  const a = p.streams.find((s) => s.codec_type === "audio");
  const [fn, fd] = String(v.r_frame_rate).split("/").map(Number);
  const fps = fn / (fd || 1);
  const dur = Number(p.format.duration);
  const L = loudness(file);
  const D = detect(file);
  const checks: Check[] = [
    { name: "video codec", ok: v.codec_name === "h264", value: v.codec_name, expected: "h264" },
    { name: "pixel format", ok: v.pix_fmt === "yuv420p", value: v.pix_fmt, expected: "yuv420p" },
    { name: "resolution", ok: Number(v.width) === spec.width && Number(v.height) === spec.height, value: `${v.width}x${v.height}`, expected: `${spec.width}x${spec.height}` },
    { name: "frame rate", ok: Math.abs(fps - spec.fps) < 0.01, value: fps.toFixed(3), expected: String(spec.fps) },
    { name: "duration", ok: dur >= spec.minDuration && dur <= spec.maxDuration, value: `${dur.toFixed(2)} s`, expected: `${spec.minDuration.toFixed(2)}–${spec.maxDuration.toFixed(2)} s` },
    { name: "audio codec", ok: a?.codec_name === "aac", value: a?.codec_name ?? "none", expected: "aac" },
    { name: "integrated loudness", ok: Math.abs(L.I - spec.lufs) <= 1, value: `${L.I} LUFS`, expected: `${spec.lufs} ±1 LUFS` },
    { name: "true peak", ok: L.TP <= spec.truePeak + 0.3, value: `${L.TP} dBTP`, expected: `≤ ${spec.truePeak} dBTP (AAC tolerance 0.3)` },
    // black is allowed only at the very end (fade to black)
    {
      name: "unintended black",
      ok: D.black.every(([s]) => s > dur - 1.0),
      value: D.black.length ? D.black.map(([s, e]) => `${s.toFixed(2)}–${e.toFixed(2)}`).join(", ") : "none",
      expected: "none except final fade",
    },
    {
      name: "frozen video (>1.2 s)",
      ok: D.freeze.every(([s]) => s > dur - 3.5),
      value: D.freeze.length ? D.freeze.map(([s, e]) => `${s.toFixed(2)}–${Number.isNaN(e) ? "end" : e.toFixed(2)}`).join(", ") : "none",
      expected: "none except end hold",
    },
  ];
  // sampled frames for inspection
  const frames: string[] = [];
  for (let t = 0.5, i = 0; t < dur; t += sampleEvery, i++) {
    const out = path.join(outDir, `t_${t.toFixed(1).padStart(5, "0")}.png`);
    execFileSync("ffmpeg", ["-y", "-v", "error", "-ss", t.toFixed(2), "-i", file, "-frames:v", "1", "-vf", "scale=960:-1", out]);
    frames.push(out);
  }
  const sheets: string[] = [];
  for (let k = 0; k < frames.length; k += 12) {
    const sheet = path.join(outDir, `sheet_${String(k / 12 + 1).padStart(2, "0")}.png`);
    contactSheet(frames.slice(k, k + 12), sheet, 4);
    sheets.push(sheet);
  }
  const report = { file, probedAt: new Date().toISOString(), duration: dur, fps, loudness: L, black: D.black, freeze: D.freeze, checks, sheets };
  fs.writeFileSync(path.join(outDir, "qa.json"), JSON.stringify(report, null, 2));
  return report;
}
