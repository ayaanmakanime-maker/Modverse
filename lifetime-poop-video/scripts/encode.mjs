// Final encode with FFmpeg: Remotion's JPEG frame sequence + the mastered soundtrack ->
// Your_Lifetime_Poop_And_Pee_Final.mp4 (H.264 High, 1080x1920, 60 fps, BT.709, AAC 48 kHz stereo,
// faststart for Reels / Shorts), followed by automated QC.
//   node scripts/encode.mjs [--target-mb 94]
// --target-mb N: two-pass encode sized to fit N MB (GitHub's 100 MB file limit); otherwise CRF 17.
import fs from "node:fs";
import path from "node:path";
import { execFileSync, spawnSync } from "node:child_process";
import { FFMPEG, FFPROBE, checkFFmpeg } from "./lib/bin.mjs";

checkFFmpeg();
const ROOT = path.resolve(import.meta.dirname, "..");
const TL = JSON.parse(fs.readFileSync(path.join(ROOT, "src/data/timeline.json"), "utf8"));
const FRAMES = path.join(ROOT, "out/frames");
const AUDIO = path.join(ROOT, "public/audio/master.wav");
const OUT = path.join(ROOT, "Your_Lifetime_Poop_And_Pee_Final.mp4");
const TITLE = "How Much Poop and Pee Do You Produce Before You Die?";
if (!fs.existsSync(AUDIO)) throw new Error("public/audio/master.wav missing: run npm run mix");
const files = fs.readdirSync(FRAMES).filter((f) => f.endsWith(".jpeg")).sort();
if (files.length !== TL.durationFrames) throw new Error(`expected ${TL.durationFrames} frames in out/frames, found ${files.length}: run npm run render`);
const digits = files[0].match(/(\d+)\.jpeg$/)[1].length;

const ti = process.argv.indexOf("--target-mb");
const targetMB = ti > 0 ? Number(process.argv[ti + 1]) : 0;
const seconds = TL.durationFrames / TL.fps;
const AUDIO_KBPS = 256;
const videoKbps = targetMB ? Math.floor((targetMB * 8e3) / seconds - AUDIO_KBPS - 40) : 0;
const rate = targetMB ? ["-b:v", `${videoKbps}k`, "-maxrate", `${Math.round(videoKbps * 2)}k`, "-bufsize", `${videoKbps * 4}k`] : ["-crf", "17"];
const passlog = path.join(ROOT, "out/x264pass");
console.log(`Encoding ${files.length} frames${targetMB ? ` (two-pass, ${videoKbps} kb/s video for ~${targetMB} MB)` : " (CRF 17)"}…`);
const encode = (pass) => {
  const first = pass === 1; // analysis pass: video only, output discarded
  execFileSync(FFMPEG, [
    "-hide_banner", "-loglevel", "error", "-stats", "-y",
    "-framerate", String(TL.fps), "-i", path.join(FRAMES, `element-%0${digits}d.jpeg`),
    ...(first ? [] : ["-i", AUDIO]),
    "-map", "0:v", ...(first ? [] : ["-map", "1:a"]),
    "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
    "-c:v", "libx264", "-preset", "slow", "-tune", "animation", ...rate, "-profile:v", "high", "-level", "4.2",
    ...(pass ? ["-pass", String(pass), "-passlogfile", passlog] : []),
    "-g", "120", "-bf", "2", "-r", String(TL.fps),
    "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
    ...(first ? ["-an"] : ["-c:a", "aac", "-b:a", `${AUDIO_KBPS}k`, "-ar", "48000", "-ac", "2"]),
    "-t", String(seconds),
    ...(first ? ["-f", "mp4", process.platform === "win32" ? "NUL" : "/dev/null"] : ["-movflags", "+faststart", "-metadata", `title=${TITLE}`, OUT]),
  ], { stdio: "inherit" });
};
if (targetMB) { encode(1); encode(2); } else encode(0);

// ---- QC -----------------------------------------------------------------------------------
const probe = JSON.parse(execFileSync(FFPROBE, ["-v", "error", "-count_frames", "-show_streams", "-show_format", "-of", "json", OUT]).toString());
const v = probe.streams.find((s) => s.codec_type === "video");
const a = probe.streams.find((s) => s.codec_type === "audio");
const dur = Number(probe.format.duration);
const issues = [], notes = [];
if (v.width !== 1080 || v.height !== 1920) issues.push(`resolution ${v.width}x${v.height}`);
if (v.r_frame_rate !== "60/1") issues.push(`frame rate ${v.r_frame_rate}`);
if (Number(v.nb_read_frames) !== TL.durationFrames) issues.push(`frame count ${v.nb_read_frames} != ${TL.durationFrames}`);
if (!a || a.channels !== 2) issues.push("no stereo audio stream");
if (dur < 120 || dur > 180) issues.push(`duration ${dur}s outside 120-180 s`);
if (targetMB && fs.statSync(OUT).size > 99e6) issues.push("file above 99 MB");

// black / frozen picture (the closing flush-to-black is intentional), silent audio
const det = spawnSync(FFMPEG, ["-hide_banner", "-i", OUT, "-vf", "blackdetect=d=0.3:pix_th=0.05,freezedetect=n=0.0005:d=2", "-af", "silencedetect=n=-50dB:d=1.5", "-f", "null", "-"], { encoding: "utf8", maxBuffer: 1 << 26 }).stderr;
const blacks = [...det.matchAll(/black_start:([\d.]+) black_end:([\d.]+)/g)].map((m) => [+m[1], +m[2]]);
const freezes = [...det.matchAll(/freeze_start: ([\d.]+)[\s\S]*?freeze_end: ([\d.]+)/g)].map((m) => [+m[1], +m[2]]);
const silences = [...det.matchAll(/silence_start: ([\d.]+)[\s\S]*?silence_end: ([\d.]+)/g)].map((m) => [+m[1], +m[2]]);
const badBlack = blacks.filter(([s]) => s < dur - 1.5);
if (badBlack.length) issues.push(`unexpected black picture: ${JSON.stringify(badBlack)}`);
if (freezes.length) notes.push(`held frames >= 2 s (check they are intentional): ${JSON.stringify(freezes)}`);
if (silences.filter(([s]) => s < dur - 1.5).length) issues.push(`silent audio: ${JSON.stringify(silences)}`);

const r128 = spawnSync(FFMPEG, ["-hide_banner", "-nostats", "-i", OUT, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"], { encoding: "utf8" }).stderr;
const sum = r128.slice(r128.lastIndexOf("Summary:"));
const I = Number(sum.match(/I:\s+(-?[\d.]+) LUFS/)[1]), TP = Number(sum.match(/Peak:\s+(-?[\d.]+) dBFS/)[1]);
if (Math.abs(I + 14) > 1) issues.push(`loudness ${I} LUFS (target -14)`);
if (TP > -1.0) issues.push(`true peak ${TP} dBTP (target <= -1)`);

const report = {
  file: path.basename(OUT),
  sizeMB: +(fs.statSync(OUT).size / 1e6).toFixed(1),
  duration: +dur.toFixed(3),
  video: `${v.codec_name} ${v.profile} ${v.width}x${v.height} ${v.r_frame_rate} fps ${v.pix_fmt} ${v.color_space}, ${v.nb_read_frames} frames, ${(Number(v.bit_rate) / 1e6).toFixed(1)} Mb/s`,
  audio: a ? `${a.codec_name} ${a.sample_rate} Hz ${a.channels}ch ${(Number(a.bit_rate) / 1e3).toFixed(0)} kb/s` : "none",
  loudness: `${I} LUFS integrated, ${TP} dBTP true peak`,
  blackSegments: blacks, heldFrames: freezes, silences, notes, issues,
};
fs.mkdirSync(path.join(ROOT, "out"), { recursive: true });
fs.writeFileSync(path.join(ROOT, "out/final-qc.json"), JSON.stringify(report, null, 2));
console.log(JSON.stringify(report, null, 2));
if (issues.length) { console.error("QC FAILED"); process.exit(1); }
console.log("QC passed");
