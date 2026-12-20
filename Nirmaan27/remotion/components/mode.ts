/**
 * Which cut is rendering. The reference-format compositions set `format` before their children render; a render tab
 * only ever mounts one composition, so the flag is constant for the whole render.
 */
import { createContext, useContext } from "react";
import { useCurrentFrame } from "remotion";

export const MODE = { format: false };

/** The composition's real frame, for things that must keep moving inside a time-remapped (Sequence/Freeze) subtree. */
export const RealFrame = createContext<number | null>(null);
export const useRealFrame = () => {
  const f = useCurrentFrame();
  const r = useContext(RealFrame);
  return r ?? f;
};
