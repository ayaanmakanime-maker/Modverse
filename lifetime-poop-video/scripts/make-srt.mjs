// SubRip subtitles from the word timings Kokoro produced (the same data that drives the burned-in
// captions), so the SRT matches the audio to the millisecond.
//   node scripts/make-srt.mjs  ->  Your_Lifetime_Poop_And_Pee_Subtitles.srt
// Rules: at most 2 lines of at most 42 characters, cues of 1-6 s, breaks at sentence ends and
// pauses, a speaker label for every character line (the narrator is unlabelled).
import fs from "node:fs";
import path from "node:path";

const ROOT = path.resolve(import.meta.dirname, "..");
const TL = JSON.parse(fs.readFileSync(path.join(ROOT, "src/data/timeline.json"), "utf8"));
const OUT = path.join(ROOT, "Your_Lifetime_Poop_And_Pee_Subtitles.srt");
const MAX_LINE = 42, MAX_CUE = 6.0, MIN_CUE = 1.0;

const ts = (t) => {
  const ms = Math.max(0, Math.round(t * 1000));
  const p = (n, w = 2) => String(n).padStart(w, "0");
  return `${p(Math.floor(ms / 3600000))}:${p(Math.floor(ms / 60000) % 60)}:${p(Math.floor(ms / 1000) % 60)},${p(ms % 1000, 3)}`;
};

/** Wrap words into at most two balanced lines; null if they do not fit. */
function wrap(words) {
  const text = words.join(" ");
  if (text.length <= MAX_LINE) return [text];
  let best = null;
  for (let i = 1; i < words.length; i++) {
    const a = words.slice(0, i).join(" "), b = words.slice(i).join(" ");
    if (a.length > MAX_LINE || b.length > MAX_LINE) continue;
    const score = Math.abs(a.length - b.length) - (/[,.;:?!]$/.test(words[i - 1]) ? 16 : 0) + (/^(a|an|the|and|of|to|is|your)$/i.test(words[i - 1]) ? 6 : 0);
    if (!best || score < best.score) best = { score, lines: [a, b] };
  }
  return best?.lines ?? null;
}

// split each line into sentences; split a sentence that does not fit one cue at the best point
// (a comma near the middle, else the middle), recursively; merge very short neighbours
const tokens = (words, pfx) => (pfx ? [pfx.trim(), ...words] : words);
const fitsCue = (ws, pfx) => !!wrap(tokens(ws.map((w) => w.text), pfx)) && ws.at(-1).end - ws[0].start <= MAX_CUE;
function split(ws, pfx) {
  if (fitsCue(ws, pfx) || ws.length < 2) return [ws];
  const total = ws.map((w) => w.text).join(" ").length;
  let best = null, acc = 0;
  for (let i = 1; i < ws.length; i++) {
    acc += ws[i - 1].text.length + 1;
    const score = Math.abs(acc / total - 0.5) * 100 - (/[,;:]$/.test(ws[i - 1].text) ? 30 : 0) - (/^(and|or|but|while|becoming|that|which|with)$/i.test(ws[i].text) ? 25 : 0);
    if (!best || score < best.score) best = { score, i };
  }
  return [...split(ws.slice(0, best.i), pfx), ...split(ws.slice(best.i), "")];
}
const cues = [];
for (const s of TL.scenes)
  for (const l of s.lines) {
    const label = TL.cast[l.who]?.label;
    const sentences = [];
    let cur = [];
    for (const w of l.words) {
      cur.push(w);
      if (/[.?!]$/.test(w.text)) { sentences.push(cur); cur = []; }
    }
    if (cur.length) sentences.push(cur);
    const parts = [];
    for (const sn of sentences) {
      const pfx = parts.length ? "" : label ? `${label}: ` : "";
      const prev = parts.at(-1);
      if (prev && prev.at(-1).end - prev[0].start < 1.2 && fitsCue([...prev, ...sn], prev === parts[0] && label ? `${label}: ` : "")) {
        parts[parts.length - 1] = [...prev, ...sn];
        continue;
      }
      parts.push(...split(sn, pfx));
    }
    parts.forEach((ws, k) => cues.push({ start: s.start + ws[0].start, end: s.start + ws.at(-1).end, words: ws.map((w) => w.text), prefix: k === 0 && label ? `${label}: ` : "", line: l.id }));
  }

// readable timing: hold short cues a little longer, never overlap the next one
for (let i = 0; i < cues.length; i++) {
  const c = cues[i], next = cues[i + 1];
  c.end = Math.max(c.end + 0.25, c.start + MIN_CUE);
  if (next) c.end = Math.min(c.end, next.start - 0.02);
}
const srt = cues.map((c, i) => {
  const lines = wrap(tokens(c.words, c.prefix));
  if (!lines) throw new Error(`cue does not fit two lines: ${c.words.join(" ")}`);
  return `${i + 1}\n${ts(c.start)} --> ${ts(c.end)}\n${lines.join("\n")}\n`;
}).join("\n");
fs.writeFileSync(OUT, srt);
console.log(`wrote ${path.basename(OUT)}: ${cues.length} cues, last ends ${ts(cues.at(-1).end)}`);
