// Typed access to the generated timeline (src/data/timeline.json): scenes, voice lines with
// word timings and lip-sync envelopes, named beats and subtitles. Scene components read their
// cues from here, so animation stays locked to the narration.
import { useCurrentFrame } from "remotion";
import raw from "../data/timeline.json";
import factsRaw from "../data/facts.json";

export type Word = { text: string; start: number; end: number };
export type Line = { id: string; who: string; start: number; end: number; pan: number; punch: boolean; file: string; words: Word[]; lip: number[] };
export type Caption = { text: string; start: number; end: number; who: string; line: string; punch: boolean; words: Word[] };
export type SceneData = {
  id: string; room: string; start: number; duration: number; startFrame: number; durationFrames: number;
  beats: Record<string, number>; lines: Line[]; captions: Caption[];
};
export type Timeline = {
  fps: number; width: number; height: number; duration: number; durationFrames: number; crossfade: number;
  cast: Record<string, { label: string | null; color: string; voice: string }>; scenes: SceneData[];
};

export const TIMELINE = raw as unknown as Timeline;
export const FACTS = factsRaw;
export const FPS = TIMELINE.fps;
export const W = TIMELINE.width;
export const H = TIMELINE.height;

export const scene = (id: string) => {
  const s = TIMELINE.scenes.find((x) => x.id === id);
  if (!s) throw new Error(`unknown scene ${id}`);
  return s;
};

/** Scene-relative seconds (inside a <Sequence>). */
export const useT = () => useCurrentFrame() / FPS;

/** Cue helper for one scene: beats, line timings, speaking state and lip-sync. */
export function cues(id: string) {
  const s = scene(id);
  const line = (lid: string) => {
    const l = s.lines.find((x) => x.id === lid);
    if (!l) throw new Error(`unknown line ${id}.${lid}`);
    return l;
  };
  const beat = (name: string) => {
    const b = s.beats[name];
    if (b === undefined) throw new Error(`unknown beat ${id}.${name}`);
    return b;
  };
  /** Mouth openness 0..1 for a character at scene time t (0 when not speaking). */
  const mouth = (who: string, t: number) => {
    for (const l of s.lines) {
      if (l.who !== who || t < l.start || t > l.end) continue;
      const x = (t - l.start) * 30, i = Math.floor(x), f = x - i;
      const a = l.lip[i] ?? 0, b = l.lip[i + 1] ?? 0;
      return (a + (b - a) * f) / 99;
    }
    return 0;
  };
  const speaking = (who: string, t: number) => s.lines.some((l) => l.who === who && t >= l.start - 0.05 && t <= l.end + 0.1);
  /** Onset (s) of the first word in a line matching `w`. */
  const word = (lid: string, w: string) => {
    const L = line(lid);
    const q = w.toLowerCase();
    const hit = L.words.find((x) => x.text.toLowerCase().split(" ").some((tok) => tok.replace(/[.,!?;:]+$/, "") === q)) ?? L.words.find((x) => x.text.toLowerCase().startsWith(q));
    if (!hit) throw new Error(`word ${w} not in ${id}.${lid}`);
    return hit.start;
  };
  return { s, duration: s.duration, beat, line, mouth, speaking, word };
}
