// Audio mastering with FFmpeg:
//  - per-scene narration WAVs placed on the timeline, voice EQ / de-ess / compression / subtle room
//  - music ducked under the voice with a sidechain compressor
//  - SFX bed
//  - two-pass EBU R128 loudness normalisation to -14 LUFS, -1.5 dBTP (social video targets)
//   node scripts/mix-audio.mjs  ->  public/audio/master.wav
import fs from "node:fs";
import path from "node:path";
import { execFileSync, spawnSync } from "node:child_process";

const ROOT = path.resolve(import.meta.dirname, "..");
const TL = JSON.parse(fs.readFileSync(path.join(ROOT, "src/data/timeline.json"), "utf8"));
const pub = (p) => path.join(ROOT, "public", p);
const OUT = pub("audio/master.wav");
const DUR = TL.duration;

const inputs = [];
const parts = [];
TL.scenes.forEach((s, i) => {
  inputs.push("-i", pub(s.audio));
  const ms = Math.round(s.narrationStart * 1000);
  parts.push(`[${i}:a]aresample=48000,aformat=channel_layouts=mono,adelay=${ms}:all=1[n${i}]`);
});
const nv = TL.scenes.length;
inputs.push("-i", pub("audio/music.wav"), "-i", pub("audio/sfx.wav"));
const mIdx = nv, sIdx = nv + 1;

const graph = [
  ...parts,
  `${TL.scenes.map((_, i) => `[n${i}]`).join("")}amix=inputs=${nv}:normalize=0:duration=longest,apad,atrim=0:${DUR}[vraw]`,
  // voice chain: clean low end, warmth, presence, de-ess, gentle compression, small room
  `[vraw]highpass=f=70,equalizer=f=150:t=q:w=0.9:g=2.5,equalizer=f=3200:t=q:w=1.2:g=1.5,deesser=i=0.4,acompressor=threshold=-21dB:ratio=3:attack=8:release=160:makeup=3dB,aecho=0.85:0.6:38|71:0.10|0.06,pan=stereo|c0=c0|c1=c0,asplit=2[voice][key]`,
  // music: lower overall, then duck under narration
  `[${mIdx}:a]atrim=0:${DUR},volume=0.42[mus]`,
  `[mus][key]sidechaincompress=threshold=0.018:ratio=7:attack=90:release=850:knee=4[duck]`,
  `[${sIdx}:a]atrim=0:${DUR},volume=0.55[sfx]`,
  `[voice][duck][sfx]amix=inputs=3:normalize=0:duration=first,afade=t=out:st=${(DUR - 1.2).toFixed(2)}:d=1.2[mix]`,
];

const ff = (args) => execFileSync("ffmpeg", ["-hide_banner", "-y", ...args], { stdio: ["ignore", "pipe", "pipe"], maxBuffer: 1 << 26 });
const pre = path.join(ROOT, "out/premaster.wav");
fs.mkdirSync(path.dirname(pre), { recursive: true });
ff([...inputs, "-filter_complex", graph.join(";"), "-map", "[mix]", "-ar", "48000", "-c:a", "pcm_s24le", pre]);

// loudness: pass 1 measures, pass 2 applies linear normalisation with the measured values
const loud = (file, extra = "") => {
  const r = spawnSync("ffmpeg", ["-hide_banner", "-i", file, "-af", `loudnorm=I=-14:TP=-1.5:LRA=11${extra}:print_format=json`, "-f", "null", "-"], { encoding: "utf8" });
  return JSON.parse(r.stderr.slice(r.stderr.lastIndexOf("{"), r.stderr.lastIndexOf("}") + 1));
};
const m = loud(pre);
const lin = `:measured_I=${m.input_i}:measured_TP=${m.input_tp}:measured_LRA=${m.input_lra}:measured_thresh=${m.input_thresh}:offset=${m.target_offset}:linear=true`;
ff(["-i", pre, "-af", `loudnorm=I=-14:TP=-1.5:LRA=11${lin},alimiter=limit=0.84:level=false`, "-ar", "48000", "-c:a", "pcm_s16le", OUT]);
const after = loud(OUT);
console.log(`premaster ${m.input_i} LUFS / ${m.input_tp} dBTP  ->  master ${after.input_i} LUFS / ${after.input_tp} dBTP (LRA ${after.input_lra})`);
console.log(`wrote ${path.relative(ROOT, OUT)}`);
