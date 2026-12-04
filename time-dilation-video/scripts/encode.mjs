// Final encode with FFmpeg: JPEG frame sequence + mastered audio -> Time_Dilation_Final.mp4
// (H.264 High, 1080x1920, 60 fps, BT.709 TV range, AAC 256k, faststart), then automated QC.
//   node scripts/encode.mjs
import fs from "node:fs";
import path from "node:path";
import { execFileSync, spawnSync } from "node:child_process";

const ROOT = path.resolve(import.meta.dirname, "..");
const TL = JSON.parse(fs.readFileSync(path.join(ROOT, "src/data/timeline.json"), "utf8"));
const FRAMES = path.join(ROOT, "out/frames");
const OUT = path.join(ROOT, "Time_Dilation_Final.mp4");
const files = fs.readdirSync(FRAMES).filter((f) => f.endsWith(".jpeg")).sort();
if (files.length !== TL.durationFrames) throw new Error(`expected ${TL.durationFrames} frames, found ${files.length}`);
const digits = files[0].match(/(\d+)\.jpeg$/)[1].length;

// --target-mb N: two-pass encode sized to fit N MB (e.g. GitHub's 100 MB file limit);
// default is constant quality (CRF 17).
const ti = process.argv.indexOf("--target-mb");
const targetMB = ti > 0 ? Number(process.argv[ti + 1]) : 0;
const seconds = TL.durationFrames / TL.fps;
const videoKbps = targetMB ? Math.floor((targetMB * 8e3) / seconds - 256 - 40) : 0;
const rate = targetMB ? ["-b:v", `${videoKbps}k`, "-maxrate", `${Math.round(videoKbps * 1.8)}k`, "-bufsize", `${videoKbps * 3}k`] : ["-crf", "17"];
const passlog = path.join(ROOT, "out/x264pass");
console.log(`Encoding ${files.length} frames${targetMB ? ` (two-pass, ${videoKbps} kb/s video for ~${targetMB} MB)` : " (CRF 17)"}...`);
const encode = (pass) => {
  const first = pass === 1; // analysis pass: video only, discarded output
  const args = [
    "-hide_banner", "-loglevel", "error", "-stats", "-y",
    "-framerate", String(TL.fps), "-i", path.join(FRAMES, `element-%0${digits}d.jpeg`),
    ...(first ? [] : ["-i", path.join(ROOT, "public/audio/master.wav")]),
    "-map", "0:v", ...(first ? [] : ["-map", "1:a"]),
    "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
    "-c:v", "libx264", "-preset", "slow", ...rate, "-profile:v", "high", "-level", "4.2",
    ...(pass ? ["-pass", String(pass), "-passlogfile", passlog] : []),
    "-g", "120", "-bf", "2", "-r", String(TL.fps),
    "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
    ...(first ? ["-an"] : ["-c:a", "aac", "-b:a", "256k", "-ar", "48000"]),
    "-t", String(seconds),
    ...(first ? ["-f", "mp4", "/dev/null"] : ["-movflags", "+faststart", "-metadata", "title=Time Dilation: Why Time Is an Illusion of Perspective", OUT]),
  ];
  execFileSync("ffmpeg", args, { stdio: "inherit" });
};
if (targetMB) { encode(1); encode(2); } else encode(0);

// ---- QC ---------------------------------------------------------------------
const probe = JSON.parse(execFileSync("ffprobe", ["-v", "error", "-show_streams", "-show_format", "-of", "json", OUT]).toString());
const v = probe.streams.find((s) => s.codec_type === "video");
const a = probe.streams.find((s) => s.codec_type === "audio");
const dur = Number(probe.format.duration);
const issues = [];
if (v.width !== 1080 || v.height !== 1920) issues.push(`resolution ${v.width}x${v.height}`);
if (v.r_frame_rate !== "60/1") issues.push(`frame rate ${v.r_frame_rate}`);
if (Number(v.nb_frames) !== TL.durationFrames) issues.push(`frame count ${v.nb_frames} != ${TL.durationFrames}`);
if (!a) issues.push("no audio stream");
if (dur < 90 || dur > 125) issues.push(`duration ${dur}s outside target`);
if (targetMB && fs.statSync(OUT).size > targetMB * 1.06e6) issues.push(`size above ${targetMB} MB target`);

// black / frozen segments (the opening fade-up and closing fade-out are intentional)
const det = spawnSync("ffmpeg", ["-hide_banner", "-i", OUT, "-vf", "blackdetect=d=0.25:pix_th=0.04,freezedetect=n=0.0008:d=1.5", "-an", "-f", "null", "-"], { encoding: "utf8" }).stderr;
const blacks = [...det.matchAll(/black_start:([\d.]+) black_end:([\d.]+)/g)].map((m) => [Number(m[1]), Number(m[2])]);
const freezes = [...det.matchAll(/freeze_start: ([\d.]+)[\s\S]*?freeze_end: ([\d.]+)/g)].map((m) => [Number(m[1]), Number(m[2])]);
const badBlack = blacks.filter(([s, e]) => !(s < 0.05 && e < 1.0) && !(e > dur - 1.5));
if (badBlack.length) issues.push(`unexpected black segments: ${JSON.stringify(badBlack)}`);
if (freezes.length) issues.push(`frozen segments: ${JSON.stringify(freezes)}`);
const loud = spawnSync("ffmpeg", ["-hide_banner", "-i", OUT, "-vn", "-af", "loudnorm=I=-14:TP=-1.5:print_format=json", "-f", "null", "-"], { encoding: "utf8" }).stderr;
const L = JSON.parse(loud.slice(loud.lastIndexOf("{"), loud.lastIndexOf("}") + 1));

const report = {
  file: path.basename(OUT),
  sizeMB: +(fs.statSync(OUT).size / 1e6).toFixed(1),
  duration: +dur.toFixed(3),
  video: `${v.codec_name} ${v.profile} ${v.width}x${v.height} ${v.r_frame_rate} fps ${v.pix_fmt}, ${v.nb_frames} frames, ${(Number(v.bit_rate) / 1e6).toFixed(1)} Mb/s`,
  audio: a ? `${a.codec_name} ${a.sample_rate} Hz ${a.channels}ch ${(Number(a.bit_rate) / 1e3).toFixed(0)} kb/s` : "none",
  loudness: `${L.input_i} LUFS integrated, ${L.input_tp} dBTP`,
  blackSegments: blacks,
  frozenSegments: freezes,
  issues,
};
fs.writeFileSync(path.join(ROOT, "out/final-qc.json"), JSON.stringify(report, null, 2));
console.log(JSON.stringify(report, null, 2));
if (issues.length) {
  console.error("QC FAILED");
  process.exit(1);
}
console.log("QC passed");
