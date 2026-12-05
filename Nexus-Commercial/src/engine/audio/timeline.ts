/**
 * Audio synchronisation engine.
 *
 * The voiceover pipeline writes projects/<slug>/timeline.json with frame-accurate segment and word
 * timestamps measured from the *actual* generated audio. Scenes never hardcode times: they ask for
 * "the frame the word 'hard' is spoken", so regenerating the voice (new voice, new pacing, new
 * duration) re-times every animation automatically.
 */
export type Word = { w: string; start: number; end: number; frame: number };
export type Segment = {
  id: string;
  scene: string;
  text: string;
  delivery?: string;
  start: number;
  end: number;
  startFrame: number;
  endFrame: number;
  words: Word[];
};
export type TimelineJson = {
  project: string;
  fps: number;
  duration_s: number;
  durationInFrames: number;
  audio: string;
  segments: Segment[];
};

export type SceneRange = { id: string; from: number; to: number; duration: number };

export function createTimeline(tl: TimelineJson) {
  const byId = new Map(tl.segments.map((s) => [s.id, s]));
  const seg = (id: string): Segment => {
    const s = byId.get(id);
    if (!s) throw new Error(`timeline: unknown segment ${id}`);
    return s;
  };
  /** Absolute frame at which a word starts. `word` may be an index or (case-insensitive) text. */
  const word = (id: string, w: number | string): number => {
    const s = seg(id);
    const i = typeof w === "number" ? w : s.words.findIndex((x) => x.w.toLowerCase().replace(/[^a-z']/g, "") === w.toLowerCase());
    if (i < 0 || i >= s.words.length) throw new Error(`timeline: word ${w} not in ${id}`);
    return s.words[i].frame;
  };
  const wordEnd = (id: string, w: number | string): number => {
    const s = seg(id);
    const i = typeof w === "number" ? w : s.words.findIndex((x) => x.w.toLowerCase().replace(/[^a-z']/g, "") === w.toLowerCase());
    return Math.round(s.words[i].end * tl.fps);
  };

  /**
   * Derive scene ranges from narration: a scene starts `lead` frames before its first spoken word,
   * and overlaps the next scene by `overlap` frames for motivated transitions.
   */
  const scenes = (order: string[], opts: { lead?: number; overlap?: number; leads?: Record<string, number> } = {}): Record<string, SceneRange> => {
    const lead = opts.lead ?? 8;
    const overlap = opts.overlap ?? 12;
    const firstFrame = (sc: string) => Math.min(...tl.segments.filter((s) => s.scene === sc).map((s) => s.startFrame));
    const out: Record<string, SceneRange> = {};
    order.forEach((sc, i) => {
      const from = i === 0 ? 0 : firstFrame(sc) - (opts.leads?.[sc] ?? lead);
      const nextFrom = i === order.length - 1 ? tl.durationInFrames : firstFrame(order[i + 1]) - (opts.leads?.[order[i + 1]] ?? lead);
      const to = i === order.length - 1 ? tl.durationInFrames : nextFrom + overlap;
      out[sc] = { id: sc, from, to, duration: to - from };
    });
    return out;
  };

  return { tl, seg, word, wordEnd, scenes, fps: tl.fps, durationInFrames: tl.durationInFrames };
}
export type Timeline = ReturnType<typeof createTimeline>;
