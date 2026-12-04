import { useCurrentFrame } from "remotion";
import timelineJson from "../data/timeline.json";

export type Word = { text: string; start: number; end: number; sentence: number };
export type Caption = { text: string; start: number; end: number; words: number[] };
export type SceneInfo = {
  id: string;
  audio: string;
  start: number;
  narrationStart: number;
  narrationDuration: number;
  end: number;
  startFrame: number;
  durationFrames: number;
  leadInFrames: number;
  sentences: { start: number; end: number }[];
  words: Word[];
  captions: Caption[];
};
export type Timeline = {
  fps: number;
  width: number;
  height: number;
  crossfade: number;
  duration: number;
  durationFrames: number;
  scenes: SceneInfo[];
};

export const TIMELINE = timelineJson as unknown as Timeline;
export const FPS = TIMELINE.fps;
export const W = TIMELINE.width;
export const H = TIMELINE.height;

export const scene = (id: string): SceneInfo => {
  const s = TIMELINE.scenes.find((x) => x.id === id);
  if (!s) throw new Error(`unknown scene ${id}`);
  return s;
};

/**
 * Cue lookup inside a scene, in seconds relative to the scene's start.
 * Cues come straight from the narration's word timings, so animation beats
 * follow the voice automatically if the script or voice changes.
 */
export function cues(id: string) {
  const s = scene(id);
  const lead = s.narrationStart - s.start;
  const norm = (w: string) => w.toLowerCase().replace(/[^a-z0-9δτ']/g, "");
  return {
    duration: s.durationFrames / FPS,
    narrationEnd: lead + s.narrationDuration,
    lead,
    /** start of the n-th sentence */
    sentence: (n: number) => lead + (s.sentences[n]?.start ?? 0),
    sentenceEnd: (n: number) => lead + (s.sentences[n]?.end ?? 0),
    /** start time of a word (k-th occurrence, optionally within sentence) */
    word: (w: string, k = 0, sentence?: number) => {
      const hits = s.words.filter((x) => norm(x.text) === norm(w) && (sentence === undefined || x.sentence === sentence));
      const hit = hits[k];
      if (!hit) throw new Error(`cue word "${w}" (#${k}) not found in scene ${id}`);
      return lead + hit.start;
    },
    wordEnd: (w: string, k = 0, sentence?: number) => {
      const hits = s.words.filter((x) => norm(x.text) === norm(w) && (sentence === undefined || x.sentence === sentence));
      const hit = hits[k];
      if (!hit) throw new Error(`cue word "${w}" (#${k}) not found in scene ${id}`);
      return lead + hit.end;
    },
  };
}

/** Seconds since the start of the current <Sequence>. */
export const useT = () => useCurrentFrame() / FPS;
