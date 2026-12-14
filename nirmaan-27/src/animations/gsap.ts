/**
 * Seekable GSAP timelines. A timeline is built once, paused, and seeked to frame / fps on every render, so GSAP's
 * choreography (labels, overlaps, staggers, eases) is used without its ticker: the result depends only on the frame.
 */
import gsap from "gsap";
import { useMemo } from "react";

gsap.ticker.sleep(); // never let GSAP drive anything from the wall clock

export function useGsap<T extends Record<string, Record<string, number>>>(
  initial: T,
  build: (tl: gsap.core.Timeline, t: T) => void,
  deps: unknown[] = [],
) {
  return useMemo(() => {
    const targets = JSON.parse(JSON.stringify(initial)) as T;
    const tl = gsap.timeline({ paused: true, defaults: { ease: "expo.out" } });
    build(tl, targets);
    return (seconds: number): T => {
      tl.seek(Math.max(0, seconds), false);
      return targets;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, deps);
}
