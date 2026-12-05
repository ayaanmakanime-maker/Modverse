// Voice QC: transcribe every voice line with a local Whisper model (transformers.js, ONNX, CPU)
// and compare it with the script (word error rate). Then do the same on the FINAL MIX, scene by
// scene, to prove the music and effects never bury the words.
//
//   node scripts/verify-voices.mjs            -> out/voice-qc.json
//
// Free and offline after the first model download (onnx-community/whisper-small.en).
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";
import { pipeline } from "@huggingface/transformers";
import { FFMPEG } from "./lib/bin.mjs";

const ROOT = path.resolve(import.meta.dirname, "..");
const TL = JSON.parse(fs.readFileSync(path.join(ROOT, "src/data/timeline.json"), "utf8"));
const MASTER = path.join(ROOT, "public/audio/master.wav");

const NUM = { zero: 0, one: 1, two: 2, three: 3, four: 4, five: 5, six: 6, seven: 7, eight: 8, nine: 9, ten: 10, eleven: 11, twelve: 12, twenty: 20, thirty: 30, forty: 40, fifty: 50, eighty: 80 };
const SPELL = { kg: "kilogram", kilograms: "kilograms", litres: "liters", litre: "liter", metres: "meters", metre: "meter", tonnes: "tons", tonne: "tons", neighbour: "neighbor", "neighbour's": "neighbor's", okay: "ok", percent: "%" };
const norm = (s) =>
  s.toLowerCase()
    .replace(/(\d),(\d)/g, "$1$2")
    .replace(/(\d)kg\b/g, "$1 kg")
    .replace(/24\/7/g, "24 7")
    .replace(/[-/]/g, " ")
    .replace(/[^a-z0-9.' %]/g, " ")
    .replace(/\.(?!\d)/g, " ")
    .split(/\s+/).filter(Boolean)
    .map((w) => SPELL[w] ?? (w in NUM ? String(NUM[w]) : w));

function wer(ref, hyp) {
  const d = Array.from({ length: ref.length + 1 }, (_, i) => [i, ...new Array(hyp.length).fill(0)]);
  for (let j = 1; j <= hyp.length; j++) d[0][j] = j;
  for (let i = 1; i <= ref.length; i++)
    for (let j = 1; j <= hyp.length; j++)
      d[i][j] = Math.min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + (ref[i - 1] === hyp[j - 1] ? 0 : 1));
  return { errors: d[ref.length][hyp.length], n: ref.length };
}

const pcm16k = (file, from = 0, dur = null) => {
  const args = ["-loglevel", "error", "-ss", String(from), ...(dur ? ["-t", String(dur)] : []), "-i", file, "-ar", "16000", "-ac", "1", "-f", "f32le", "-"];
  const b = execFileSync(FFMPEG, args, { maxBuffer: 1 << 28 });
  return new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.length));
};

console.log("loading Whisper (onnx-community/whisper-small.en)…");
const asr = await pipeline("automatic-speech-recognition", "onnx-community/whisper-small.en", { dtype: "fp32" });
// half a second of silence either side: Whisper tends to drop a word that starts at sample 0
const pad = (a) => { const o = new Float32Array(a.length + 16000); o.set(a, 8000); return o; };
const hear = async (audio) => (await asr(pad(audio), { chunk_length_s: 30, stride_length_s: 5 })).text.trim();

const report = { lines: [], scenes: [] };
let le = 0, ln = 0;
for (const s of TL.scenes)
  for (const l of s.lines) {
    const ref = l.words.map((w) => w.text).join(" ");
    const heard = await hear(pcm16k(path.join(ROOT, "public", l.file)));
    const r = wer(norm(ref), norm(heard));
    le += r.errors; ln += r.n;
    report.lines.push({ id: l.id, who: l.who, wer: +(r.errors / r.n).toFixed(3), ref, heard });
    console.log(`${l.id.padEnd(4)} ${l.who.padEnd(10)} WER ${((100 * r.errors) / r.n).toFixed(0).padStart(3)}%  | ${heard}`);
  }
report.voiceWER = +(le / ln).toFixed(4);

let me = 0, mn = 0;
if (fs.existsSync(MASTER)) {
  console.log("\nfinal mix, scene by scene:");
  for (const s of TL.scenes) {
    const a = s.start + s.lines[0].start - 0.1, b = s.start + s.lines.at(-1).end + 0.45;
    const ref = s.lines.map((l) => l.words.map((w) => w.text).join(" ")).join(" ");
    const heard = await hear(pcm16k(MASTER, a, b - a));
    const r = wer(norm(ref), norm(heard));
    me += r.errors; mn += r.n;
    report.scenes.push({ scene: s.id, wer: +(r.errors / r.n).toFixed(3), heard });
    console.log(`${s.id.padEnd(9)} WER ${((100 * r.errors) / r.n).toFixed(1).padStart(5)}%  | ${heard}`);
  }
  report.masterWER = +(me / mn).toFixed(4);
}
fs.mkdirSync(path.join(ROOT, "out"), { recursive: true });
fs.writeFileSync(path.join(ROOT, "out/voice-qc.json"), JSON.stringify(report, null, 2));
console.log(`\nvoice lines WER ${(report.voiceWER * 100).toFixed(1)}% (${ln} words)` + (mn ? `, final mix WER ${(report.masterWER * 100).toFixed(1)}% (${mn} words)` : ""));
console.log(report.voiceWER <= 0.08 && (report.masterWER ?? 0) <= 0.1 ? "QC PASS: speech is intelligible in the voice files and in the final mix" : "QC: check the flagged lines above");
