// Narration + character dialogue with Kokoro TTS (local, free), one WAV per line.
// Word timings come from the model's own phoneme durations (timestamped ONNX export).
// Lines are laid out with their pauses into scenes; named beats are resolved to exact
// times; captions, lip-sync envelopes and the narration/dialogue stems are written.
//
//   node scripts/generate-voices.mjs
//
// Outputs: public/audio/voice/*.wav (each line), public/audio/stems/{narration,dialogue}.wav,
//          src/data/timeline.json. Synthesis is cached in cache/voices (keyed by text+voice+settings).
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { execFileSync } from "node:child_process";
import { KokoroTTS } from "kokoro-js";
import { phonemize } from "phonemizer";
import { CAST, SCENES } from "./script.mjs";
import { writeWav, readWav } from "./lib/wav.mjs";
import { FFMPEG } from "./lib/bin.mjs";

const ROOT = path.resolve(import.meta.dirname, "..");
const CACHE = path.join(ROOT, "cache/voices");
const VOICE_DIR = path.join(ROOT, "public/audio/voice");
const STEMS = path.join(ROOT, "public/audio/stems");
const FPS = 60, SR = 24000;
const CROSSFADE = 0.35; // visual overlap between consecutive scenes (s)
const MAX_LEN = 179, MIN_LEN = 120; // keep under the 3-minute Shorts limit
for (const d of [CACHE, VOICE_DIR, STEMS, path.join(ROOT, "src/data")]) fs.mkdirSync(d, { recursive: true });

let tts = null, lastPhonemes = "", lastOutputs = null;
async function loadTTS() {
  if (tts) return tts;
  console.log("Loading Kokoro-82M (timestamped ONNX export)...");
  tts = await KokoroTTS.from_pretrained("onnx-community/Kokoro-82M-v1.0-ONNX-timestamped", { dtype: "fp32", device: "cpu" });
  const tok = tts.tokenizer, model = tts.model;
  tts.tokenizer = (p, o) => { lastPhonemes = p; return tok(p, o); };
  tts.model = async (inputs) => (lastOutputs = await model(inputs));
  return tts;
}

/** "{Shown|spoken}" markup -> display units with their spoken words. */
function parseUnits(text) {
  const units = [];
  const re = /\{([^|}]+)\|([^}]+)\}(\S*)|(\S+)/g;
  let m;
  while ((m = re.exec(text))) {
    if (m[4]) units.push({ show: m[4], say: [m[4]] });
    else units.push({ show: m[1] + (m[3] || ""), say: (m[2] + (m[3] || "")).split(/\s+/) });
  }
  return units;
}

/** Align spoken words to espeak word groups (which can merge or split words): small DP. */
async function alignWords(words, groups, lang) {
  const lens = [];
  for (const w of words) {
    const p = (await phonemize(w.replace(/[^\p{L}\p{N}']/gu, "") || "a", lang)).join(" ").replace(/[ˈˌ\s]/g, "");
    lens.push(Math.max(1, p.length));
  }
  const W = words.length, G = groups.length, INF = 1e9;
  const cost = Array.from({ length: W + 1 }, () => new Array(G + 1).fill(INF));
  const back = Array.from({ length: W + 1 }, () => new Array(G + 1).fill(null));
  cost[0][0] = 0;
  for (let i = 0; i <= W; i++) for (let j = 0; j <= G; j++) {
    if (cost[i][j] >= INF) continue;
    for (let kw = 1; kw <= 3; kw++) for (let kg = 1; kg <= 3; kg++) {
      if ((kw > 1 && kg > 1) || i + kw > W || j + kg > G) continue;
      let ew = 0, eg = 0;
      for (let a = 0; a < kw; a++) ew += lens[i + a];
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
    const ls = lens.slice(i - kw, i), L = ls.reduce((a, b) => a + b, 0);
    let acc = 0;
    ls.forEach((l, a) => { out[i - kw + a] = { start: st + ((en - st) * acc) / L, end: st + ((en - st) * (acc + l)) / L }; acc += l; });
    i -= kw; j -= kg;
  }
  return out;
}

const PUNCT = /[.,!?;:…—–"'“”‘’()\-]/;

/** Run a mono 24 kHz buffer through an FFmpeg filter chain. */
function ffFilter(samples, filter) {
  const tmpIn = path.join(CACHE, `_in_${process.pid}.wav`), tmpOut = path.join(CACHE, `_out_${process.pid}.wav`);
  writeWav(tmpIn, [samples], SR);
  execFileSync(FFMPEG, ["-loglevel", "error", "-y", "-i", tmpIn, "-af", filter, "-ar", String(SR), "-ac", "1", "-c:a", "pcm_s16le", tmpOut]);
  const r = readWav(tmpOut).channels[0];
  fs.rmSync(tmpIn); fs.rmSync(tmpOut);
  return r;
}

/** Synthesise one line (cached). Returns { audio, words:[{text,start,end}], duration }. */
async function synthLine(text, who, speedFactor) {
  const c = CAST[who];
  if (who !== "narrator") speedFactor = 1; // only the narrator's pace is auto-fitted
  const pitch = c.pitch ?? 0, p = 2 ** (pitch / 12);
  const speed = +(c.speed * speedFactor).toFixed(4);
  const key = crypto.createHash("sha1").update(JSON.stringify({ v: 5, text, voice: c.voice, speed, pitch, vib: !!c.vibrato })).digest("hex").slice(0, 16);
  const wavF = path.join(CACHE, key + ".wav"), jsonF = path.join(CACHE, key + ".json");
  if (fs.existsSync(wavF) && fs.existsSync(jsonF)) {
    const meta = JSON.parse(fs.readFileSync(jsonF, "utf8"));
    return { ...meta, audio: readWav(wavF).channels[0] };
  }
  await loadTTS();
  const units = parseUnits(text);
  const spoken = units.flatMap((u) => u.say);
  const lang = c.voice[0] === "a" ? "en-us" : "en";
  // the pitch shift below speeds speech up by p, so ask Kokoro for speed/p
  // a leading "..." gives the model a short run-up: without it, a line's first word is often
  // swallowed at fast narration speeds (Whisper QC heard "Your body" as "Our body"); the pause is trimmed below
  const raw = await tts.generate("... " + spoken.join(" "), { voice: c.voice, speed: speed / p });
  let audio = raw.audio;
  const ph = lastPhonemes;
  const dur = Array.from(lastOutputs.durations.data).map((x) => Math.max(1, Math.round(x)));
  if (dur.length !== ph.length + 2) throw new Error(`duration/phoneme mismatch: ${text}`);
  const spu = audio.length / dur.reduce((a, b) => a + b, 0);
  const cum = [0];
  for (const d of dur) cum.push(cum.at(-1) + d);
  const cs = (i) => (cum[i + 1] * spu) / SR, ce = (i) => (cum[i + 2] * spu) / SR;
  const groups = [];
  for (let i = 0; i < ph.length;) {
    if (ph[i] === " ") { i++; continue; }
    let j = i;
    while (j < ph.length && ph[j] !== " ") j++;
    let a = i, b = j - 1;
    while (a <= b && PUNCT.test(ph[a])) a++;
    while (b >= a && PUNCT.test(ph[b])) b--;
    if (a <= b) groups.push({ start: cs(a), end: ce(b), len: ph.slice(a, b + 1).replace(/[ˈˌ]/g, "").length });
    i = j;
  }
  let wt = await alignWords(spoken, groups, lang);
  // trim to the speech, but never into it: the predicted phoneme times can lag the real onset
  // (a soft "y" / "th" / "s" at the start of a line), so also look at the signal energy
  const win = Math.round(0.005 * SR), env = [];
  for (let k = 0; k + win <= audio.length; k += win) {
    let e = 0;
    for (let q = k; q < k + win; q++) e += audio[q] * audio[q];
    env.push(Math.sqrt(e / win));
  }
  const thr = Math.max(...env) * 0.025;
  const on = env.findIndex((e) => e > thr), off = env.length - 1 - [...env].reverse().findIndex((e) => e > thr);
  const t0 = Math.max(0, Math.min(wt[0].start - 0.1, (on * win) / SR - 0.04));
  const t1 = Math.min(audio.length / SR, Math.max(wt.at(-1).end + 0.13, ((off + 1) * win) / SR + 0.06));
  audio = audio.slice(Math.floor(t0 * SR), Math.ceil(t1 * SR));
  wt = wt.map((w) => ({ start: w.start - t0, end: w.end - t0 }));
  // character processing: pitch (also shortens by p), old-age wobble, gentle voice EQ
  const chain = [];
  if (pitch) chain.push(`asetrate=${Math.round(SR * p)}`, `aresample=${SR}`);
  chain.push("highpass=f=75", "equalizer=f=3000:t=q:w=1.2:g=1.5");
  // the old-age wobble goes last: FFmpeg's biquads after vibrato can go unstable (a full-scale burst)
  if (c.vibrato) chain.push("vibrato=f=5.2:d=0.14", "tremolo=f=4.6:d=0.12");
  audio = ffFilter(audio, chain.join(","));
  wt = wt.map((w) => ({ start: w.start / p, end: w.end / p }));
  const fi = Math.floor(0.006 * SR), fo = Math.floor(0.06 * SR);
  for (let k = 0; k < fi && k < audio.length; k++) audio[k] *= k / fi;
  for (let k = 0; k < fo && k < audio.length; k++) audio[audio.length - 1 - k] *= k / fo;
  let w = 0;
  const words = units.map((u) => {
    const s = wt[w].start, e = wt[w + u.say.length - 1].end;
    w += u.say.length;
    return { text: u.show, start: +s.toFixed(3), end: +e.toFixed(3) };
  });
  // pre-roll / tail kept around the words (they overlap the pauses, so the layout is unchanged)
  const lead = Math.max(0, wt[0].start - 0.04), trail = Math.max(0, audio.length / SR - (wt.at(-1).end + 0.13));
  const meta = { words, duration: audio.length / SR, lead: +lead.toFixed(4), trail: +trail.toFixed(4) };
  writeWav(wavF, [audio], SR);
  fs.writeFileSync(jsonF, JSON.stringify(meta));
  // use the stored 16-bit samples, so a fresh synthesis and a cache hit give bit-identical stems
  return { ...meta, audio: readWav(wavF).channels[0] };
}

/** Mouth-open envelope for lip sync, 30 values per second, 0..99. */
function lipEnvelope(audio) {
  const hop = SR / 30, n = Math.ceil(audio.length / hop), rms = [];
  for (let i = 0; i < n; i++) {
    let s = 0, c = 0;
    for (let k = Math.floor(i * hop); k < Math.min(audio.length, (i + 1) * hop); k++) { s += audio[k] ** 2; c++; }
    rms.push(Math.sqrt(s / Math.max(1, c)));
  }
  const ref = [...rms].sort((a, b) => a - b)[Math.floor(n * 0.9)] || 1;
  return rms.map((r) => Math.round(Math.min(1, Math.max(0, (r / ref - 0.08) / 0.92)) ** 0.7 * 99));
}

/** Clause-aware subtitle chunks (<= 30 chars, so at most two lines on screen). */
function makeCaptions(words, maxLen = 30) {
  const clauses = [];
  let cur = [];
  words.forEach((wd, i) => {
    cur.push(i);
    const next = words[i + 1];
    if (!next || /[,.?!:;]$/.test(wd.text) || next.start - wd.end > 0.3) { clauses.push(cur); cur = []; }
  });
  const len = (ids) => ids.map((k) => words[k].text).join(" ").length;
  const caps = [];
  for (const cl of clauses) {
    const n = Math.max(1, Math.ceil(len(cl) / maxLen));
    let best = null;
    const rec = (s, parts, acc) => {
      if (parts === 1) {
        const all = [...acc, cl.slice(s)];
        if (!all.at(-1).length) return;
        const score = Math.max(...all.map(len)) + (all.some((x) => x.length === 1) ? 8 : 0);
        if (!best || score < best.score) best = { score, all };
        return;
      }
      for (let k = s + 1; k < cl.length; k++) rec(k, parts - 1, [...acc, cl.slice(s, k)]);
    };
    rec(0, Math.min(n, cl.length), []);
    caps.push(...best.all);
  }
  // fold a dangling single word into its neighbour when it still fits
  for (let k = caps.length - 1; k > 0; k--) {
    if (caps[k].length === 1 && len([...caps[k - 1], ...caps[k]]) <= maxLen + 2 && words[caps[k][0]].start - words[caps[k - 1].at(-1)].end < 0.3) {
      caps[k - 1].push(...caps[k]); caps.splice(k, 1);
    }
  }
  return caps.map((ids) => ({
    text: ids.map((k) => words[k].text).join(" "),
    start: words[ids[0]].start, end: words[ids.at(-1)].end,
    words: ids.map((k) => words[k]),
  }));
}

const norm = (s) => s.toLowerCase().replace(/[.,!?;:'"’]+$/g, "").replace(/^['"]/, "");
function resolveBeats(sc, lines, duration) {
  const byId = Object.fromEntries(lines.map((l) => [l.id, l]));
  const beats = {};
  const evalExpr = (expr, name) => {
    const m = String(expr).match(/^(.*?)([+-]\d*\.?\d+)?$/);
    const base = m[1].trim(), off = m[2] ? Number(m[2]) : 0;
    let t;
    if (/^\d*\.?\d+$/.test(base)) t = Number(base);
    else if (base === "@end") t = duration;
    else if (beats[base] !== undefined) t = beats[base];
    else {
      const [lid, what] = base.split(/\.(.+)/);
      const L = byId[lid];
      if (!L) throw new Error(`beat ${sc.id}.${name}: unknown reference "${base}"`);
      if (what === "start") t = L.start;
      else if (what === "end") t = L.end;
      else if (what.startsWith("w:")) {
        const q = norm(what.slice(2));
        const hit = L.words.find((w) => w.text.split(" ").some((tok) => norm(tok) === q)) ?? L.words.find((w) => norm(w.text).startsWith(q));
        if (!hit) throw new Error(`beat ${sc.id}.${name}: word "${q}" not in ${lid}`);
        t = hit.start;
      } else throw new Error(`beat ${sc.id}.${name}: bad expression "${expr}"`);
    }
    return +(t + off).toFixed(3);
  };
  for (const [name, expr] of Object.entries(sc.beats ?? {})) beats[name] = evalExpr(expr, name);
  return beats;
}

async function layout(speedFactor) {
  const out = [];
  for (const sc of SCENES) {
    let t = sc.lead;
    const lines = [];
    for (const [i, ln] of sc.lines.entries()) {
      if (i > 0) t += ln.gap ?? 0.3;
      const r = await synthLine(ln.text, ln.who, speedFactor);
      const st = Math.max(0, t - (r.lead ?? 0)); // audio starts a little before the first word
      lines.push({
        id: ln.id, who: ln.who, start: +st.toFixed(3), end: +(st + r.duration).toFixed(3), pan: ln.pan ?? 0, punch: !!ln.punch,
        words: r.words.map((w) => ({ text: w.text, start: +(w.start + st).toFixed(3), end: +(w.end + st).toFixed(3) })),
        audio: r.audio,
      });
      t = st + r.duration - (r.trail ?? 0);
    }
    out.push({ id: sc.id, room: sc.room, duration: t + sc.tail, lines, sc });
  }
  return out;
}

let factor = 1.1, scenes;
for (let attempt = 0; attempt < 4; attempt++) {
  console.log(`Synthesising ${SCENES.reduce((a, s) => a + s.lines.length, 0)} lines (speed factor ${factor.toFixed(3)})`);
  scenes = await layout(factor);
  const total = scenes.reduce((a, s) => a + s.duration, 0) - CROSSFADE * (scenes.length - 1);
  const speech = scenes.reduce((a, s) => a + s.lines.reduce((b, l) => b + l.end - l.start, 0), 0);
  console.log(`  film ${total.toFixed(1)} s (speech ${speech.toFixed(1)} s)`);
  if (total <= MAX_LEN && total >= MIN_LEN) break;
  const target = total > MAX_LEN ? MAX_LEN - 1.5 : MIN_LEN + 5;
  const narr = scenes.reduce((a, s) => a + s.lines.filter((l) => l.who === "narrator").reduce((b, l) => b + l.end - l.start, 0), 0);
  const next = Math.min(1.1, Math.max(0.9, factor * (narr / (narr - (total - target)))));
  if (Math.abs(next - factor) < 1e-3) { console.warn("  speed limit reached; keeping this length"); break; }
  factor = next;
}

const timeline = { fps: FPS, width: 1080, height: 1920, crossfade: CROSSFADE, speedFactor: +factor.toFixed(3), cast: {}, scenes: [] };
for (const [k, c] of Object.entries(CAST)) timeline.cast[k] = { label: c.label, color: c.color, voice: c.voice };
let cursor = 0, lineNo = 0;
const all = [];
for (const s of scenes) {
  const startFrame = Math.round(cursor * FPS), durationFrames = Math.round(s.duration * FPS);
  const lines = s.lines.map((l) => {
    const file = `audio/voice/${String(++lineNo).padStart(2, "0")}_${s.id}_${l.id}_${l.who}.wav`;
    writeWav(path.join(ROOT, "public", file), [l.audio], SR);
    all.push({ at: startFrame / FPS + l.start, l });
    return { id: l.id, who: l.who, start: l.start, end: l.end, pan: l.pan, punch: l.punch, file, words: l.words, lip: lipEnvelope(l.audio) };
  });
  const captions = lines.flatMap((l) => makeCaptions(l.words).map((c) => ({ ...c, who: l.who, line: l.id, punch: l.punch })));
  timeline.scenes.push({
    id: s.id, room: s.room, start: +(startFrame / FPS).toFixed(3), duration: +(durationFrames / FPS).toFixed(3), startFrame, durationFrames,
    beats: resolveBeats(s.sc, s.lines, durationFrames / FPS), lines, captions,
  });
  cursor = (startFrame + durationFrames) / FPS - CROSSFADE;
}
const last = timeline.scenes.at(-1);
timeline.durationFrames = last.startFrame + last.durationFrames;
timeline.duration = +(timeline.durationFrames / FPS).toFixed(3);
fs.writeFileSync(path.join(ROOT, "src/data/timeline.json"), JSON.stringify(timeline));

// voice stems at 24 kHz: narration (mono, centred) and dialogue (stereo, panned by character position)
const N = Math.ceil(timeline.duration * SR) + SR;
const narr = new Float32Array(N), dl = new Float32Array(N), dr = new Float32Array(N);
for (const { at, l } of all) {
  const o = Math.round(at * SR);
  if (l.who === "narrator") l.audio.forEach((v, i) => (narr[o + i] += v));
  else {
    const a = ((l.pan + 1) * Math.PI) / 4, gl = Math.cos(a), gr = Math.sin(a); // constant-power pan, no clipping when hard-panned
    l.audio.forEach((v, i) => { dl[o + i] += v * gl; dr[o + i] += v * gr; });
  }
}
writeWav(path.join(STEMS, "narration.wav"), [narr], SR);
writeWav(path.join(STEMS, "dialogue.wav"), [dl, dr], SR);
console.log(`Timeline: ${timeline.duration} s, ${timeline.durationFrames} frames, ${lineNo} voice lines`);
for (const s of timeline.scenes) console.log(`  ${s.id.padEnd(9)} ${s.start.toFixed(2).padStart(7)}  ${s.duration.toFixed(2)} s`);
