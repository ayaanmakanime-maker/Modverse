// Final audio mix and master with FFmpeg.
//
//   node scripts/mix-audio.mjs
//
// Inputs (all on the absolute film timeline):
//   public/audio/stems/narration.wav  mono, Kokoro narrator         (scripts/generate-voices.mjs)
//   public/audio/stems/dialogue.wav   stereo, characters panned     (scripts/generate-voices.mjs)
//   public/audio/stems/music.wav      stereo, procedural score      (audio/build_audio.py)
//   public/audio/stems/sfx.wav        stereo, synced effects        (audio/build_audio.py)
//   public/audio/stems/ambience.wav   stereo, room tones            (audio/build_audio.py)
//
// Chain:
//   voices  -> high-pass, EQ (warmth / presence / air), de-esser, compressor; the narrator stays
//              dry and centred, the characters get a short room
//   music   -> carved at 2-4 kHz to leave room for words, then ducked by a sidechain keyed on voice
//   ambience-> low bed, ducked more gently
//   sfx     -> lightly ducked so effects never mask a word
//   bus     -> glue compressor, two-pass EBU R128 loudness normalisation to -14 LUFS, true-peak
//              limiting (-1.5 dBTP target; measured afterwards)
//
// Outputs: public/audio/master.wav (Studio preview + encode), Your_Lifetime_Poop_And_Pee_Soundtrack.wav,
//          stems/*.flac (the five stems, 16-bit FLAC, for re-editing), out/loudness.json
import fs from "node:fs";
import path from "node:path";
import { execFileSync, spawnSync } from "node:child_process";
import { FFMPEG, checkFFmpeg } from "./lib/bin.mjs";

checkFFmpeg();
const ROOT = path.resolve(import.meta.dirname, "..");
const TL = JSON.parse(fs.readFileSync(path.join(ROOT, "src/data/timeline.json"), "utf8"));
const DUR = TL.duration;
const STEM = (n) => path.join(ROOT, "public/audio/stems", `${n}.wav`);
const MASTER = path.join(ROOT, "public/audio/master.wav");
const SOUNDTRACK = path.join(ROOT, "Your_Lifetime_Poop_And_Pee_Soundtrack.wav");
const PRE = path.join(ROOT, "out/premaster.wav");
for (const n of ["narration", "dialogue", "music", "sfx", "ambience"])
  if (!fs.existsSync(STEM(n))) throw new Error(`missing stem ${n}.wav — run "npm run voices" and "npm run audio" first`);
fs.mkdirSync(path.join(ROOT, "out"), { recursive: true });

const ff = (args) => execFileSync(FFMPEG, ["-hide_banner", "-y", ...args], { stdio: ["ignore", "pipe", "pipe"], maxBuffer: 1 << 26 });
const fit = `aresample=48000,atrim=0:${DUR},apad=whole_dur=${DUR}`;

const graph = [
  // narration: mono, dry, centred
  `[0:a]${fit},highpass=f=75,equalizer=f=170:t=q:w=1:g=2,equalizer=f=380:t=q:w=1.4:g=-1.5,equalizer=f=3300:t=q:w=1.3:g=2.5,` +
    `highshelf=f=9500:g=1.5,deesser=i=0.45,acompressor=threshold=-24dB:ratio=3:attack=6:release=140:makeup=6dB,` +
    `pan=stereo|c0=c0|c1=c0[narr]`,
  // dialogue: already panned by where each character stands; a short room around them
  `[1:a]${fit},highpass=f=90,equalizer=f=220:t=q:w=1:g=1.5,equalizer=f=3000:t=q:w=1.3:g=2,deesser=i=0.45,` +
    `acompressor=threshold=-22dB:ratio=3:attack=6:release=140:makeup=1.5dB,aecho=0.9:0.55:23|41:0.09|0.05[dlg]`,
  `[narr][dlg]amix=inputs=2:normalize=0:duration=first,asplit=4[voice][k1][k2][k3]`,
  // music: make space for consonants, then duck under speech
  `[2:a]${fit},equalizer=f=2800:t=q:w=1.1:g=-3.5,volume=-6dB[mus0]`,
  `[mus0][k1]sidechaincompress=threshold=0.02:ratio=6:attack=60:release=700:knee=4:makeup=1[mus]`,
  `[3:a]${fit},volume=-4dB[sfx0]`,
  `[sfx0][k2]sidechaincompress=threshold=0.05:ratio=2:attack=15:release=300:knee=6[sfx]`,
  `[4:a]${fit},highpass=f=40,volume=-13dB[amb0]`,
  `[amb0][k3]sidechaincompress=threshold=0.03:ratio=3:attack=80:release=900:knee=6[amb]`,
  `[voice][mus][sfx][amb]amix=inputs=4:normalize=0:duration=first,` +
    `acompressor=threshold=-16dB:ratio=1.8:attack=25:release=250:makeup=1dB,` +
    `afade=t=in:st=0:d=0.02,afade=t=out:st=${(DUR - 0.6).toFixed(3)}:d=0.6[mix]`,
];
console.log("mixing stems…");
ff([...["narration", "dialogue", "music", "sfx", "ambience"].flatMap((n) => ["-i", STEM(n)]),
  "-filter_complex", graph.join(";"), "-map", "[mix]", "-ar", "48000", "-c:a", "pcm_f32le", PRE]);

// loudness: pass 1 measures, pass 2 normalises linearly with the measured values, then a true-peak limiter
const TARGET_I = -14, TARGET_TP = -1.5;
const loudnorm = (file, extra = "") => {
  const r = spawnSync(FFMPEG, ["-hide_banner", "-i", file, "-af", `loudnorm=I=${TARGET_I}:TP=${TARGET_TP}:LRA=11${extra}:print_format=json`, "-f", "null", "-"], { encoding: "utf8" });
  return JSON.parse(r.stderr.slice(r.stderr.lastIndexOf("{"), r.stderr.lastIndexOf("}") + 1));
};
const m = loudnorm(PRE);
const lin = `:measured_I=${m.input_i}:measured_TP=${m.input_tp}:measured_LRA=${m.input_lra}:measured_thresh=${m.input_thresh}:offset=${m.target_offset}:linear=true`;
console.log("mastering…");
ff(["-i", PRE, "-af", `loudnorm=I=${TARGET_I}:TP=${TARGET_TP}:LRA=11${lin},aresample=48000,alimiter=limit=0.84:attack=3:release=60:level=false:asc=1`,
  "-ar", "48000", "-c:a", "pcm_s16le", MASTER]);
fs.copyFileSync(MASTER, SOUNDTRACK);

// independent measurement of the result (EBU R128 integrated loudness + 4x oversampled true peak)
export function measure(file) {
  const r = spawnSync(FFMPEG, ["-hide_banner", "-nostats", "-i", file, "-af", "ebur128=peak=true", "-f", "null", "-"], { encoding: "utf8" });
  const s = r.stderr.slice(r.stderr.lastIndexOf("Summary:"));
  const num = (re) => Number((s.match(re) ?? [])[1]);
  return { integratedLUFS: num(/I:\s+(-?[\d.]+) LUFS/), truePeakDBTP: num(/Peak:\s+(-?[\d.]+) dBFS/), lraLU: num(/LRA:\s+(-?[\d.]+) LU/) };
}
const res = measure(MASTER);
fs.writeFileSync(path.join(ROOT, "out/loudness.json"), JSON.stringify({ premaster: { I: +m.input_i, TP: +m.input_tp }, master: res }, null, 2));
console.log(`premaster ${m.input_i} LUFS / ${m.input_tp} dBTP  ->  master ${res.integratedLUFS} LUFS / ${res.truePeakDBTP} dBTP, LRA ${res.lraLU} LU`);

// stems for re-editing (16-bit FLAC, 48 kHz)
const STEMS_OUT = path.join(ROOT, "stems");
fs.mkdirSync(STEMS_OUT, { recursive: true });
for (const n of ["narration", "dialogue", "music", "sfx", "ambience"])
  ff(["-i", STEM(n), "-af", `aresample=48000,atrim=0:${DUR}`, "-c:a", "flac", "-sample_fmt", "s16", path.join(STEMS_OUT, `${n}.flac`)]);
console.log(`wrote ${path.relative(ROOT, MASTER)}, ${path.relative(ROOT, SOUNDTRACK)}, stems/*.flac`);
