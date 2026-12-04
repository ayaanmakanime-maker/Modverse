// QC: transcribe every scene's narration with a local Whisper model and compare it
// with the script (word error rate). Flags mispronounced / garbled words.
//   node scripts/verify-narration.mjs
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";
import { pipeline } from "@huggingface/transformers";
import { SCENES } from "./narration-script.mjs";

const ROOT = path.resolve(import.meta.dirname, "..");
const asr = await pipeline("automatic-speech-recognition", "onnx-community/whisper-small.en", { dtype: "fp32" });

const norm = (s) =>
  s.toLowerCase()
    .replace(/\{([^|}]+)\|([^}]+)\}/g, "$2")
    .replace(/thirty-eight/g, "38").replace(/-/g, " ")
    .replace(/[^a-z0-9' ]/g, " ").replace(/\b(g p s)\b/g, "gps")
    .split(/\s+/).filter(Boolean);

function wer(ref, hyp) {
  const d = Array.from({ length: ref.length + 1 }, (_, i) => [i, ...new Array(hyp.length).fill(0)]);
  for (let j = 1; j <= hyp.length; j++) d[0][j] = j;
  for (let i = 1; i <= ref.length; i++)
    for (let j = 1; j <= hyp.length; j++)
      d[i][j] = Math.min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + (ref[i - 1] === hyp[j - 1] ? 0 : 1));
  return d[ref.length][hyp.length] / ref.length;
}

let worst = 0;
const report = [];
for (const sc of SCENES) {
  const wav = path.join(ROOT, "public/audio/narration", `${sc.id}.wav`);
  const pcm = execFileSync("ffmpeg", ["-loglevel", "error", "-i", wav, "-ar", "16000", "-ac", "1", "-f", "f32le", "-"], { maxBuffer: 1 << 28 });
  const audio = new Float32Array(pcm.buffer, pcm.byteOffset, pcm.length / 4);
  const out = await asr(audio, { chunk_length_s: 30, stride_length_s: 5 });
  const ref = norm(sc.sentences.join(" "));
  const hyp = norm(out.text.replace(/\bv\b/gi, "vee").replace(/\bc\b/gi, "see"));
  const e = wer(ref, hyp);
  worst = Math.max(worst, e);
  report.push({ scene: sc.id, wer: +e.toFixed(3), heard: out.text.trim() });
  console.log(`${sc.id.padEnd(11)} WER ${(e * 100).toFixed(1).padStart(5)}%  | ${out.text.trim()}`);
}
// the final mix (voice + ducked music + SFX) must stay just as intelligible
const masterWav = path.join(ROOT, "public/audio/master.wav");
if (fs.existsSync(masterWav)) {
  const pcm = execFileSync("ffmpeg", ["-loglevel", "error", "-i", masterWav, "-ar", "16000", "-ac", "1", "-f", "f32le", "-"], { maxBuffer: 1 << 28 });
  const audio = new Float32Array(pcm.buffer, pcm.byteOffset, pcm.length / 4);
  const out = await asr(audio, { chunk_length_s: 30, stride_length_s: 5 });
  const ref = norm(SCENES.flatMap((s) => s.sentences).join(" "));
  const e = wer(ref, norm(out.text.replace(/\bv\b/gi, "vee").replace(/\bc\b/gi, "see")));
  worst = Math.max(worst, e);
  report.push({ scene: "MASTER MIX", wer: +e.toFixed(3), heard: out.text.trim() });
  console.log(`master mix  WER ${(e * 100).toFixed(1).padStart(5)}%`);
}
fs.writeFileSync(path.join(ROOT, "out/narration-qc.json"), JSON.stringify(report, null, 2));
console.log(worst > 0.12 ? "QC: some scenes need attention" : "QC: narration intelligible (all scenes WER <= 12%)");
