// Procedurally generated (royalty-free by construction) atmospheric score + SFX,
// laid out on the narration timeline.
//   node scripts/generate-audio-bed.mjs
// Outputs public/audio/music.wav and public/audio/sfx.wav (48 kHz stereo).
import fs from "node:fs";
import path from "node:path";
import { writeWav } from "./lib/wav.mjs";

const ROOT = path.resolve(import.meta.dirname, "..");
const TL = JSON.parse(fs.readFileSync(path.join(ROOT, "src/data/timeline.json"), "utf8"));
const SR = 48000;
const DUR = TL.duration + 1.5;
const N = Math.ceil(DUR * SR);
const scene = (id) => TL.scenes.find((s) => s.id === id);
const lead = (id) => scene(id).narrationStart;
const wordAt = (id, w, k = 0) => {
  const s = scene(id);
  const hits = s.words.filter((x) => x.text.toLowerCase().replace(/[^a-z0-9']/g, "") === w);
  return s.narrationStart + hits[k].start;
};

// deterministic RNG
let seed = 12345;
const rnd = () => ((seed = (seed * 1664525 + 1013904223) >>> 0) / 4294967296);
const midi = (m) => 440 * Math.pow(2, (m - 69) / 12);
const NOTE = { C: 0, "C#": 1, Db: 1, D: 2, "D#": 3, Eb: 3, E: 4, F: 5, "F#": 6, Gb: 6, G: 7, "G#": 8, Ab: 8, A: 9, "A#": 10, Bb: 10, B: 11 };
const n = (s) => { const m = s.match(/^([A-G][b#]?)(-?\d)$/); return 12 * (Number(m[2]) + 1) + NOTE[m[1]]; };

// --- chord per scene -----------------------------------------------------------
const CHORDS = {
  hook: ["D2", "A2", "D3", "F3", "E4", "A4"],
  relative: ["Bb1", "F2", "D3", "A3", "E4"],
  lightclock: ["F2", "C3", "A3", "E4", "G4"],
  math: ["A1", "E2", "A2", "D3", "E4", "B4"],
  gravity: ["G1", "D2", "G2", "Bb2", "A3", "D4"],
  gps: ["Bb1", "F2", "C3", "D3", "A3", "F4"],
  ending: ["D2", "A2", "D3", "F#3", "A3", "E4", "A4"],
};

const L = new Float32Array(N), R = new Float32Array(N);

// pads: band-limited "saw" via 7 harmonics, 3 detuned voices per note, slow swell
function addPad(notes, t0, t1, gain) {
  const fade = 2.2;
  const i0 = Math.max(0, Math.floor((t0 - fade) * SR)), i1 = Math.min(N, Math.ceil((t1 + fade) * SR));
  for (const [ni, note] of notes.entries()) {
    const f0 = midi(n(note));
    const voices = [-0.09, 0, 0.11].map((cents) => ({ f: f0 * Math.pow(2, cents / 12), ph: rnd() * 6.28, pan: rnd() * 2 - 1 }));
    const low = f0 < 120;
    const g = gain * (low ? 1.0 : 0.55) / Math.sqrt(notes.length);
    for (let i = i0; i < i1; i++) {
      const t = i / SR;
      const env = Math.min(1, (t - (t0 - fade)) / (2 * fade)) * Math.min(1, ((t1 + fade) - t) / (2 * fade));
      if (env <= 0) continue;
      const breathe = 0.75 + 0.25 * Math.sin(t * 0.21 + ni * 1.7);
      let sl = 0, sr = 0;
      for (const v of voices) {
        const p = v.ph + 2 * Math.PI * v.f * t;
        // brightness rises and falls slowly
        const bright = 0.35 + 0.25 * Math.sin(t * 0.07 + ni);
        let s = 0;
        for (let h = 1; h <= 7; h++) s += Math.sin(p * h) * Math.pow(bright, h - 1) / h;
        sl += s * (0.5 - 0.35 * v.pan);
        sr += s * (0.5 + 0.35 * v.pan);
      }
      const a = g * env * env * (3 - 2 * env) * breathe;
      L[i] += sl * a;
      R[i] += sr * a;
    }
  }
}

const order = TL.scenes;
order.forEach((s, k) => {
  const t0 = k === 0 ? 0 : s.start + TL.crossfade / 2;
  const t1 = k === order.length - 1 ? DUR : order[k + 1].start + TL.crossfade / 2;
  addPad(CHORDS[s.id], t0, t1, 0.11);
});

// sub drone that follows each chord's root
order.forEach((s, k) => {
  const t0 = k === 0 ? 0 : s.start, t1 = k === order.length - 1 ? DUR - 1 : order[k + 1].start + TL.crossfade;
  const f = midi(n(CHORDS[s.id][0])) / 2 < 30 ? midi(n(CHORDS[s.id][0])) : midi(n(CHORDS[s.id][0])) / 2;
  for (let i = Math.floor(t0 * SR); i < Math.min(N, t1 * SR); i++) {
    const t = i / SR;
    const env = Math.min(1, (t - t0) / 1.5, (t1 - t) / 1.5);
    const v = Math.sin(2 * Math.PI * f * t) * 0.06 * env * (0.8 + 0.2 * Math.sin(t * 0.5));
    L[i] += v; R[i] += v;
  }
});

// shimmer: sparse high bell tones from the current chord (glassy sines with decay)
order.forEach((s, k) => {
  const t0 = s.start + 0.5, t1 = k === order.length - 1 ? DUR - 2 : order[k + 1].start;
  const notes = CHORDS[s.id].map(n).filter((m) => m >= 60);
  for (let t = t0; t < t1; t += 0.9 + rnd() * 1.6) {
    const m = notes[Math.floor(rnd() * notes.length)] + 12 * (rnd() < 0.5 ? 1 : 0);
    const f = midi(m), pan = rnd() * 2 - 1, amp = 0.018 + rnd() * 0.018;
    const i0 = Math.floor(t * SR), len = Math.floor(3.5 * SR);
    for (let j = 0; j < len && i0 + j < N; j++) {
      const tt = j / SR;
      const env = Math.min(1, tt / 0.02) * Math.exp(-tt * 1.3);
      const v = (Math.sin(2 * Math.PI * f * tt) + 0.3 * Math.sin(2 * Math.PI * f * 2.01 * tt) * Math.exp(-tt * 3)) * amp * env;
      L[i0 + j] += v * (0.5 - 0.4 * pan); R[i0 + j] += v * (0.5 + 0.4 * pan);
    }
  }
});

// --- Freeverb-style stereo reverb on the music bed ------------------------------
function reverb(inL, inR, wet = 0.32, room = 0.86, damp = 0.35) {
  const combs = [1116, 1188, 1277, 1356, 1422, 1491, 1557, 1617].map((d) => Math.round((d * SR) / 44100));
  const alls = [556, 441, 341, 225].map((d) => Math.round((d * SR) / 44100));
  const run = (x, spread) => {
    const out = new Float32Array(x.length);
    for (const d0 of combs) {
      const d = d0 + spread, buf = new Float32Array(d);
      let idx = 0, filt = 0;
      for (let i = 0; i < x.length; i++) {
        const y = buf[idx];
        filt = y * (1 - damp) + filt * damp;
        buf[idx] = x[i] * 0.015 + filt * room;
        out[i] += y;
        idx = (idx + 1) % d;
      }
    }
    for (const d0 of alls) {
      const d = d0 + spread, buf = new Float32Array(d);
      let idx = 0;
      for (let i = 0; i < out.length; i++) {
        const b = buf[idx];
        const y = -out[i] + b;
        buf[idx] = out[i] + b * 0.5;
        out[i] = y;
        idx = (idx + 1) % d;
      }
    }
    return out;
  };
  const wl = run(inL, 0), wr = run(inR, 23);
  for (let i = 0; i < inL.length; i++) { inL[i] = inL[i] * (1 - wet * 0.5) + wl[i] * wet; inR[i] = inR[i] * (1 - wet * 0.5) + wr[i] * wet; }
}
reverb(L, R);

// gentle global fade in/out
for (let i = 0; i < N; i++) {
  const t = i / SR;
  const g = Math.min(1, t / 2.5, (DUR - t) / 3.0);
  L[i] *= g; R[i] *= g;
}
const norm = (a, b, peak) => {
  let m = 0;
  for (let i = 0; i < a.length; i++) m = Math.max(m, Math.abs(a[i]), Math.abs(b[i]));
  const k = peak / m;
  for (let i = 0; i < a.length; i++) { a[i] *= k; b[i] *= k; }
};
norm(L, R, 0.7);
writeWav(path.join(ROOT, "public/audio/music.wav"), [L, R], SR);
console.log(`music.wav  ${DUR.toFixed(1)} s`);

// --- SFX -----------------------------------------------------------------------
const SL = new Float32Array(N), SRt = new Float32Array(N);
/** filtered-noise whoosh: band sweeps up then down, centred on `t` */
function whoosh(t, len = 1.3, amp = 0.5, up = true) {
  const i0 = Math.floor((t - len / 2) * SR);
  let lp1 = 0, lp2 = 0, bp = 0;
  for (let j = 0; j < len * SR; j++) {
    const i = i0 + j;
    if (i < 0 || i >= N) continue;
    const x = j / (len * SR);
    const env = Math.pow(Math.sin(Math.PI * x), 2.2) * (up ? 1 : 1);
    const fc = 300 + 3500 * Math.sin(Math.PI * Math.min(1, x * 1.1));
    const a = 1 - Math.exp((-2 * Math.PI * fc) / SR);
    const w = rnd() * 2 - 1;
    lp1 += a * (w - lp1);
    lp2 += a * 0.5 * (lp1 - lp2);
    bp = lp1 - lp2;
    const pan = Math.sin(Math.PI * (x - 0.5)) * 0.7;
    SL[i] += bp * env * amp * (1 - pan); SRt[i] += bp * env * amp * (1 + pan);
  }
}
/** low cinematic impact */
function boom(t, amp = 0.9, f0 = 62) {
  const i0 = Math.floor(t * SR);
  let lp = 0;
  for (let j = 0; j < 4 * SR && i0 + j < N; j++) {
    const tt = j / SR;
    const f = f0 * (1 + 1.5 * Math.exp(-tt * 18));
    const body = Math.sin(2 * Math.PI * f * tt + 3 * Math.exp(-tt * 18)) * Math.exp(-tt * 1.4);
    lp += 0.08 * ((rnd() * 2 - 1) - lp);
    const v = (body * 0.9 + lp * 2.2 * Math.exp(-tt * 6)) * amp * Math.min(1, tt / 0.004);
    SL[i0 + j] += v; SRt[i0 + j] += v;
  }
}
/** rising tension into an event at time t */
function riser(t, len = 2.2, amp = 0.35) {
  const i0 = Math.floor((t - len) * SR);
  let lp = 0, ph = 0;
  for (let j = 0; j < len * SR; j++) {
    const i = i0 + j; if (i < 0 || i >= N) continue;
    const x = j / (len * SR);
    const fc = 200 + 5000 * x * x;
    const a = 1 - Math.exp((-2 * Math.PI * fc) / SR);
    lp += a * ((rnd() * 2 - 1) - lp);
    ph += (2 * Math.PI * (180 + 700 * x * x)) / SR;
    const v = (lp * 0.6 + Math.sin(ph) * 0.25) * Math.pow(x, 2.5) * amp;
    SL[i] += v; SRt[i] += v;
  }
}
/** soft mechanical clock tick */
function tick(t, amp = 0.16, pitch = 3200) {
  const i0 = Math.floor(t * SR);
  for (let j = 0; j < 0.05 * SR && i0 + j < N; j++) {
    const tt = j / SR;
    const v = (Math.sin(2 * Math.PI * pitch * tt) * 0.6 + (rnd() * 2 - 1) * 0.4) * Math.exp(-tt * 160) * amp;
    SL[i0 + j] += v; SRt[i0 + j] += v;
  }
}
/** glassy chime chord */
function chime(t, notes, amp = 0.12) {
  notes.forEach((m, k) => {
    const f = midi(m), i0 = Math.floor((t + k * 0.07) * SR), pan = (k / (notes.length - 1)) * 2 - 1;
    for (let j = 0; j < 6 * SR && i0 + j < N; j++) {
      const tt = j / SR;
      const v = (Math.sin(2 * Math.PI * f * tt) + 0.25 * Math.sin(2 * Math.PI * f * 3.01 * tt) * Math.exp(-tt * 2)) * Math.exp(-tt * 0.7) * Math.min(1, tt / 0.01) * amp;
      SL[i0 + j] += v * (1 - 0.5 * pan); SRt[i0 + j] += v * (1 + 0.5 * pan);
    }
  });
}

// transitions between scenes
order.slice(1).forEach((s) => whoosh(s.start + TL.crossfade * 0.5, 1.4, 0.45));
// hook: launch rumble, clock ticks while the two clocks are identical, title riser + impact
const hook = scene("hook");
const titleAt = wordAt("hook", "einstein's") - 0.45 + 0.55; // matches the title flare
riser(titleAt, 2.4, 0.3);
boom(titleAt, 0.85, 55);
whoosh(wordAt("hook", "travelled") + 0.6, 2.2, 0.3);
for (let s = 1; s < wordAt("hook", "discovered") - 0.2; s += 1) tick(hook.start + s, 0.12);
// relative: Newton's clock ticks
const rel = scene("relative");
for (let s = Math.ceil(rel.start + 0.5); s < wordAt("relative", "but") - 0.3; s += 1) tick(s, 0.1, 2700);
// gravity: deep impact as spacetime curves
boom(wordAt("gravity", "gravity") - 0.1, 0.7, 42);
// ending: chime on the final card
const endS = scene("ending");
chime(endS.narrationStart + endS.narrationDuration + 0.35, [n("D5"), n("A5"), n("E6"), n("F#6")], 0.07);
boom(endS.narrationStart + endS.narrationDuration + 0.35, 0.4, 48);

const sfxWetL = Float32Array.from(SL), sfxWetR = Float32Array.from(SRt);
reverb(sfxWetL, sfxWetR, 0.4, 0.8, 0.4);
norm(sfxWetL, sfxWetR, 0.8);
writeWav(path.join(ROOT, "public/audio/sfx.wav"), [sfxWetL, sfxWetR], SR);
console.log("sfx.wav    written");
void lead;
