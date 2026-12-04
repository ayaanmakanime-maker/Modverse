// Generates the narration locally with Kokoro TTS (no paid APIs), one WAV per scene,
// plus word-level timings (from the model's own phoneme durations), subtitle chunks
// and the scene timeline that drives every animation in the Remotion composition.
//
//   node scripts/generate-narration.mjs
//
// Outputs:
//   public/audio/narration/<scene>.wav   24 kHz mono, 16-bit
//   src/data/timeline.json               scenes, frames, words, captions
import fs from "node:fs";
import path from "node:path";
import { KokoroTTS } from "kokoro-js";
import { phonemize } from "phonemizer";
import { SCENES, VOICE } from "./narration-script.mjs";
import { writeWav } from "./lib/wav.mjs";

const ROOT = path.resolve(import.meta.dirname, "..");
const OUT_AUDIO = path.join(ROOT, "public/audio/narration");
const OUT_DATA = path.join(ROOT, "src/data");
const FPS = 60;
const SR = 24000;
const CROSSFADE = 0.7; // seconds of overlap between consecutive scenes
const TARGET_MAX = 121; // seconds: keep the whole film in the 90-120 s window
const TARGET_MIN = 92;

fs.mkdirSync(OUT_AUDIO, { recursive: true });
fs.mkdirSync(OUT_DATA, { recursive: true });

console.log("Loading Kokoro-82M (timestamped ONNX export)...");
const tts = await KokoroTTS.from_pretrained("onnx-community/Kokoro-82M-v1.0-ONNX-timestamped", {
  dtype: "fp32",
  device: "cpu",
});

// Intercept the phoneme string and the model outputs (waveform + per-token durations).
let lastPhonemes = "";
let lastOutputs = null;
const tokenizer = tts.tokenizer;
tts.tokenizer = (p, o) => {
  lastPhonemes = p;
  return tokenizer(p, o);
};
const model = tts.model;
tts.model = async (inputs) => {
  lastOutputs = await model(inputs);
  return lastOutputs;
};

/** Parse "{Shown|spoken} words" markup into display units. */
function parseUnits(sentence) {
  const units = [];
  const re = /\{([^|}]+)\|([^}]+)\}(\S*)|(\S+)/g;
  let m;
  while ((m = re.exec(sentence))) {
    if (m[4]) units.push({ show: m[4], say: [m[4]] });
    else units.push({ show: m[1] + (m[3] || ""), say: (m[2] + (m[3] || "")).split(/\s+/) });
  }
  return units;
}


/**
 * Align spoken words to phoneme groups. espeak sometimes merges words ("in the" ->
 * one group) or splits them, so we run a small DP where one group may cover 1-3
 * words or one word may cover 1-3 groups, minimising the length mismatch.
 * Merged groups are split between their words by letter count.
 */
async function alignWords(words, groups) {
  const lens0 = [];
  for (const w of words) {
    const p = (await phonemize(w.replace(/[^\p{L}\p{N}']/gu, "") || "a", "en-us")).join(" ").replace(/[ˈˌ\s]/g, "");
    lens0.push(Math.max(1, p.length));
  }
  const est = (w) => lens0[words.indexOf(w)];
  const W = words.length, G = groups.length;
  const INF = 1e9;
  const cost = Array.from({ length: W + 1 }, () => new Array(G + 1).fill(INF));
  const back = Array.from({ length: W + 1 }, () => new Array(G + 1).fill(null));
  cost[0][0] = 0;
  for (let i = 0; i <= W; i++) for (let j = 0; j <= G; j++) {
    if (cost[i][j] >= INF) continue;
    for (let kw = 1; kw <= 3; kw++) for (let kg = 1; kg <= 3; kg++) {
      if (kw > 1 && kg > 1) continue;
      if (i + kw > W || j + kg > G) continue;
      let ew = 0, eg = 0;
      for (let a = 0; a < kw; a++) ew += est(words[i + a]);
      for (let b = 0; b < kg; b++) eg += groups[j + b].len;
      const c = cost[i][j] + Math.abs(ew - eg) / Math.max(ew, eg) + (kw + kg - 2) * 0.35;
      if (c < cost[i + kw][j + kg]) { cost[i + kw][j + kg] = c; back[i + kw][j + kg] = [kw, kg]; }
    }
  }
  if (cost[W][G] >= INF) throw new Error("word alignment failed: " + words.join(" "));
  const out = new Array(W);
  let i = W, j = G;
  while (i > 0) {
    const [kw, kg] = back[i][j];
    const st = groups[j - kg].start, en = groups[j - 1].end;
    if (kw === 1) out[i - 1] = { start: st, end: en };
    else {
      const lens = words.slice(i - kw, i).map(est);
      const L = lens.reduce((a, b) => a + b, 0);
      let acc = 0;
      lens.forEach((l, a) => { out[i - kw + a] = { start: st + ((en - st) * acc) / L, end: st + ((en - st) * (acc + l)) / L }; acc += l; });
      console.log(`    merged "${words.slice(i - kw, i).join(" ")}"`);
    }
    i -= kw; j -= kg;
  }
  return out;
}

const PUNCT = /[.,!?;:—–"'“”‘’()\-]/;

async function synthSentence(sentence, speed) {
  const units = parseUnits(sentence);
  const spokenWords = units.flatMap((u) => u.say);
  const text = spokenWords.join(" ");
  const raw = await tts.generate(text, { voice: VOICE, speed });
  const audio = raw.audio;
  const ph = lastPhonemes;
  const dur = Array.from(lastOutputs.durations.data).map((x) => Math.max(1, Math.round(x)));
  if (dur.length !== ph.length + 2) throw new Error(`duration/phoneme mismatch for: ${text}`);
  const total = dur.reduce((a, b) => a + b, 0);
  const spu = audio.length / total; // samples per duration unit (~600)
  const cum = [0];
  for (const d of dur) cum.push(cum.at(-1) + d);
  // char i of ph is token i+1 -> [cum[i+1], cum[i+2])
  const charStart = (i) => (cum[i + 1] * spu) / SR;
  const charEnd = (i) => (cum[i + 2] * spu) / SR;

  // word groups in the phoneme string
  const groups = [];
  let i = 0;
  while (i < ph.length) {
    if (ph[i] === " ") { i++; continue; }
    let j = i;
    while (j < ph.length && ph[j] !== " ") j++;
    let a = i, b = j - 1;
    while (a <= b && PUNCT.test(ph[a])) a++;
    while (b >= a && PUNCT.test(ph[b])) b--;
    if (a <= b) groups.push({ start: charStart(a), end: charEnd(b), len: ph.slice(a, b + 1).replace(/[ˈˌ]/g, "").length });
    i = j;
  }
  const wordTimes = await alignWords(spokenWords, groups);
  // trim silence around the sentence using the timings
  const t0 = Math.max(0, wordTimes[0].start - 0.05);
  const t1 = Math.min(audio.length / SR, wordTimes.at(-1).end + 0.2);
  const clip = audio.slice(Math.floor(t0 * SR), Math.ceil(t1 * SR));
  const fi = Math.floor(0.008 * SR), fo = Math.floor(0.05 * SR);
  for (let k = 0; k < fi && k < clip.length; k++) clip[k] *= k / fi;
  for (let k = 0; k < fo && k < clip.length; k++) clip[clip.length - 1 - k] *= k / fo;

  // map spoken words back to display units
  let w = 0;
  const unitTimes = units.map((u) => {
    const s = wordTimes[w].start - t0;
    const e = wordTimes[w + u.say.length - 1].end - t0;
    w += u.say.length;
    return { text: u.show, start: s, end: e };
  });
  return { clip, words: unitTimes, duration: clip.length / SR };
}

function sentenceGap(sentence) {
  const last = sentence.trim().slice(-1);
  return last === "?" ? 0.38 : last === ":" ? 0.2 : 0.28;
}

/**
 * Subtitle chunks: split into clauses (punctuation or pauses > 0.28 s), then split
 * each clause into the fewest balanced chunks of <= 28 characters.
 */
function makeCaptions(words) {
  const clauses = [];
  let cur = [];
  words.forEach((wd, i) => {
    cur.push(i);
    const next = words[i + 1];
    if (!next || /[,.?!:;]$/.test(wd.text) || next.start - wd.end > 0.28 || next.sentence !== wd.sentence) {
      clauses.push(cur);
      cur = [];
    }
  });
  const len = (ids) => ids.map((k) => words[k].text).join(" ").length;
  const caps = [];
  const pushChunk = (ids) => caps.push({ text: ids.map((k) => words[k].text).join(" "), start: words[ids[0]].start, end: words[ids.at(-1)].end, words: ids });
  for (const cl of clauses) {
    const total = len(cl);
    const n = Math.max(1, Math.ceil(total / 28));
    if (n === 1) { pushChunk(cl); continue; }
    // balanced split: choose cut points minimising the longest chunk
    let best = null;
    const rec = (startIdx, parts, acc) => {
      if (parts === 1) {
        const chunk = cl.slice(startIdx);
        if (!chunk.length) return;
        const all = [...acc, chunk];
        const score = Math.max(...all.map(len)) + (all.some((c) => c.length === 1) ? 6 : 0);
        if (!best || score < best.score) best = { score, all };
        return;
      }
      for (let k = startIdx + 1; k < cl.length; k++) rec(k, parts - 1, [...acc, cl.slice(startIdx, k)]);
    };
    rec(0, n, []);
    best.all.forEach(pushChunk);
  }
  // merge tiny single-word clauses into a neighbour when they fit
  for (let k = caps.length - 1; k > 0; k--) {
    const c = caps[k], p = caps[k - 1];
    if (c.words.length === 1 && (p.text + " " + c.text).length <= 30 && c.start - p.end < 0.3 && words[p.words[0]].sentence === words[c.words[0]].sentence) {
      p.text += " " + c.text; p.end = c.end; p.words.push(...c.words); caps.splice(k, 1);
    }
  }
  return caps;
}

async function buildAll(speed) {
  const scenes = [];
  for (const sc of SCENES) {
    const parts = [];
    const words = [];
    const sentences = [];
    let t = 0;
    for (let si = 0; si < sc.sentences.length; si++) {
      const s = sc.sentences[si];
      const r = await synthSentence(s, speed);
      parts.push({ clip: r.clip, at: t });
      sentences.push({ index: si, start: t, end: t + r.duration });
      for (const wd of r.words) words.push({ text: wd.text, start: +(wd.start + t).toFixed(3), end: +(wd.end + t).toFixed(3), sentence: si });
      t += r.duration + (si < sc.sentences.length - 1 ? sentenceGap(s) : 0);
    }
    const total = new Float32Array(Math.ceil(t * SR) + 1);
    for (const p of parts) total.set(p.clip, Math.floor(p.at * SR));
    scenes.push({ ...sc, audio: total, duration: t, words, sentences });
    console.log(`  ${sc.id.padEnd(11)} ${t.toFixed(2)} s, ${words.length} words`);
  }
  return scenes;
}

let speed = 1.0;
let scenes;
for (let attempt = 0; attempt < 3; attempt++) {
  console.log(`Synthesising narration (voice ${VOICE}, speed ${speed.toFixed(3)})`);
  scenes = await buildAll(speed);
  const total = scenes.reduce((a, s) => a + s.leadIn + s.duration + s.tail, 0) - CROSSFADE * (scenes.length - 1);
  console.log(`  -> film length ${total.toFixed(1)} s`);
  if (total <= TARGET_MAX && total >= TARGET_MIN) break;
  const speech = scenes.reduce((a, s) => a + s.duration, 0);
  const fixed = total - speech;
  const target = total > TARGET_MAX ? TARGET_MAX - 2 : TARGET_MIN + 4;
  speed = Math.min(1.12, Math.max(0.88, speed * (speech / (target - fixed))));
}

// Scene layout on the global timeline
let cursor = 0;
const timeline = { fps: FPS, width: 1080, height: 1920, voice: VOICE, speed: +speed.toFixed(3), crossfade: CROSSFADE, scenes: [] };
for (const sc of scenes) {
  const file = `audio/narration/${sc.id}.wav`;
  writeWav(path.join(ROOT, "public", file), [sc.audio], SR);
  const start = cursor;
  const narrationStart = start + sc.leadIn;
  const end = narrationStart + sc.duration + sc.tail;
  timeline.scenes.push({
    id: sc.id,
    audio: file,
    start: +start.toFixed(3),
    narrationStart: +narrationStart.toFixed(3),
    narrationDuration: +sc.duration.toFixed(3),
    end: +end.toFixed(3),
    startFrame: Math.round(start * FPS),
    durationFrames: Math.round((end - start) * FPS),
    leadInFrames: Math.round(sc.leadIn * FPS),
    sentences: sc.sentences.map((s) => ({ start: +s.start.toFixed(3), end: +s.end.toFixed(3) })),
    words: sc.words,
    captions: makeCaptions(sc.words),
  });
  cursor = end - CROSSFADE;
}
const last = timeline.scenes.at(-1);
timeline.durationFrames = last.startFrame + last.durationFrames;
timeline.duration = +(timeline.durationFrames / FPS).toFixed(3);
fs.writeFileSync(path.join(OUT_DATA, "timeline.json"), JSON.stringify(timeline, null, 1));
console.log(`Wrote timeline: ${timeline.duration} s, ${timeline.durationFrames} frames @ ${FPS} fps`);
