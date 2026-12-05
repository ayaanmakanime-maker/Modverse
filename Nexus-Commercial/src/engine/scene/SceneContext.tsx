import React, { createContext, useContext } from "react";
import { Sequence, useCurrentFrame } from "remotion";
import type { Timeline, SceneRange } from "../audio/timeline";

/**
 * Scene scaffolding. A scene receives its range from the narration-derived timeline and works in
 * local frames; `w()` converts a spoken word to a local frame so choreography is written as
 * "on the word 'hard'" rather than "at frame 77".
 */
type Ctx = { tl: Timeline; range: SceneRange };
const SceneCtx = createContext<Ctx | null>(null);

export const SceneSlot: React.FC<{ tl: Timeline; range: SceneRange; children: React.ReactNode; name?: string }> = ({ tl, range, children, name }) => (
  <Sequence from={range.from} durationInFrames={range.duration} name={name ?? range.id} layout="none">
    <SceneCtx.Provider value={{ tl, range }}>{children}</SceneCtx.Provider>
  </Sequence>
);

export function useScene() {
  const ctx = useContext(SceneCtx);
  if (!ctx) throw new Error("useScene outside SceneSlot");
  const f = useCurrentFrame();
  const { tl, range } = ctx;
  return {
    f,
    tl,
    dur: range.duration,
    /** local frame of a spoken word */
    w: (seg: string, word: number | string) => tl.word(seg, word) - range.from,
    /** local frame where a spoken word ends */
    we: (seg: string, word: number | string) => tl.wordEnd(seg, word) - range.from,
    /** local start/end frames of a narration segment */
    seg: (id: string) => {
      const s = tl.seg(id);
      return { start: s.startFrame - range.from, end: s.endFrame - range.from };
    },
    abs: (local: number) => local + range.from,
  };
}
