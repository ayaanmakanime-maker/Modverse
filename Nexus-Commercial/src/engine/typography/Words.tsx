import React from "react";
import { useCurrentFrame } from "remotion";
import { ease, Ease } from "../motion/easing";
import { tween } from "../motion/interp";

/**
 * Word-level kinetic typography. Each word arrives on its own frame (usually the narration
 * word timestamp) with an optical blur-to-focus — the reference's signature reveal.
 *
 * Exits:
 *  - trackOut: word spacing and letter spacing open up while defocusing (words drift apart)
 *  - defocus:  blur + fade in place
 *  - rise:     lift and fade (used sparingly)
 */
export type WordSpec = {
  t: string;
  at: number;
  style?: React.CSSProperties;
  /** Per-word override of the arrival duration in frames. */
  dur?: number;
};

export type EnterSpec = { blur?: number; y?: number; x?: number; dur?: number; ease?: Ease; scale?: number; fadeLead?: number };
export type ExitSpec = { at: number; dur?: number; mode?: "trackOut" | "defocus" | "rise"; stagger?: number; blur?: number };

export const Words: React.FC<{
  words: WordSpec[];
  enter?: EnterSpec;
  exit?: ExitSpec;
  style?: React.CSSProperties;
  gap?: string;
  className?: string;
}> = ({ words, enter = {}, exit, style, gap = "0.24em" }) => {
  const frame = useCurrentFrame();
  const { blur = 22, y = 0.18, x = 0, dur = 14, ease: e = ease.typeIn, scale = 1, fadeLead = 2 } = enter;

  let exitP = 0;
  if (exit) exitP = tween(frame, exit.at, exit.at + (exit.dur ?? 16), 0, 1, ease.exit);

  return (
    <div style={{ display: "flex", flexWrap: "nowrap", alignItems: "baseline", whiteSpace: "nowrap", ...style }}>
      {words.map((w, i) => {
        const d = w.dur ?? dur;
        const p = tween(frame, w.at, w.at + d, 0, 1, e);
        const op = tween(frame, w.at - fadeLead, w.at + d * 0.55, 0, 1, ease.quadInOut);
        let b = (1 - p) * blur;
        let o = op;
        let ty = (1 - p) * y;
        let tx = (1 - p) * x;
        let ls = 0;
        let wordGap = 0;
        if (exit && exitP > 0) {
          const st = exit.stagger ?? 0;
          const ep = tween(frame, exit.at + i * st, exit.at + i * st + (exit.dur ?? 16), 0, 1, ease.exit);
          const mode = exit.mode ?? "trackOut";
          b += ep * (exit.blur ?? 18);
          o *= 1 - ep;
          if (mode === "trackOut") {
            ls = ep * 0.12;
            wordGap = ep * 0.5;
          } else if (mode === "rise") {
            ty -= ep * 0.4;
          }
        }
        const sc = scale === 1 ? 1 : scale + (1 - scale) * p;
        return (
          <span
            key={i}
            style={{
              display: "inline-block",
              marginRight: i === words.length - 1 ? 0 : `calc(${gap} + ${wordGap}em)`,
              opacity: o,
              filter: b > 0.15 ? `blur(${b.toFixed(2)}px)` : undefined,
              transform: `translate(${tx}em, ${ty}em) scale(${sc})`,
              willChange: "transform, filter, opacity",
              ...w.style,
              ...(ls ? { letterSpacing: `${ls}em` } : {}),
            }}
          >
            {w.t}
          </span>
        );
      })}
    </div>
  );
};

/** Mask reveal: content rises (or slides) out from behind an invisible edge. */
export const MaskReveal: React.FC<{
  at: number;
  dur?: number;
  from?: "below" | "above" | "left" | "right";
  ease?: Ease;
  children: React.ReactNode;
  style?: React.CSSProperties;
  blur?: number;
  overscan?: string;
}> = ({ at, dur = 22, from = "below", ease: e = ease.expoOut, children, style, blur = 10, overscan = "0.12em" }) => {
  const frame = useCurrentFrame();
  const p = tween(frame, at, at + dur, 0, 1, e);
  const off = (1 - p) * 105;
  const t =
    from === "below" ? `translateY(${off}%)` : from === "above" ? `translateY(${-off}%)` : from === "left" ? `translateX(${-off}%)` : `translateX(${off}%)`;
  // motion blur follows the axis of travel
  const vel = (1 - p) * blur;
  return (
    <div style={{ overflow: "hidden", display: "inline-block", padding: `${overscan} ${overscan} 0 ${overscan}`, margin: `-${overscan} -${overscan} 0 -${overscan}`, ...style }}>
      <div style={{ transform: t, filter: vel > 0.2 ? `blur(${vel.toFixed(2)}px)` : undefined }}>{children}</div>
    </div>
  );
};

/** Counts a number up deterministically with an easing curve. */
export const CountUp: React.FC<{
  from?: number;
  to: number;
  at: number;
  dur?: number;
  decimals?: number;
  prefix?: string;
  suffix?: string;
  style?: React.CSSProperties;
  format?: (n: number) => string;
}> = ({ from = 0, to, at, dur = 30, decimals = 0, prefix = "", suffix = "", style, format }) => {
  const frame = useCurrentFrame();
  const v = tween(frame, at, at + dur, from, to, ease.quintOut);
  const s = format ? format(v) : v.toFixed(decimals);
  return <span style={{ fontVariantNumeric: "tabular-nums", ...style }}>{prefix + s + suffix}</span>;
};
