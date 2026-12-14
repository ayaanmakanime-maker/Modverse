/**
 * Kinetic typography: masked line reveals, staggered letters, tracking-in labels, and a directional motion blur
 * (SVG Gaussian blur along the axis of travel, scaled by the element's velocity).
 */
import React, { useId } from "react";
import { ease, Ease } from "../animations/easing";
import { clamp, inv, lerp } from "../animations/interp";
import { COLORS, FONTS } from "../config/theme";
import { useStoryFrame } from "../config/timeline";

/** Directional motion blur. bx / by are blur radii in px along x / y. */
export const MotionBlur: React.FC<{ bx?: number; by?: number; children: React.ReactNode; style?: React.CSSProperties }> = ({ bx = 0, by = 0, children, style }) => {
  const id = useId().replace(/:/g, "");
  const on = bx > 0.25 || by > 0.25;
  return (
    <div style={{ ...style, filter: on ? `url(#mb${id})` : undefined }}>
      {on && (
        <svg width={0} height={0} style={{ position: "absolute" }}>
          <filter id={`mb${id}`} x="-20%" y="-50%" width="140%" height="200%">
            <feGaussianBlur stdDeviation={`${bx.toFixed(2)} ${by.toFixed(2)}`} />
          </filter>
        </svg>
      )}
      {children}
    </div>
  );
};

type RevealProps = {
  at: number; // frame (scene-relative) the reveal starts
  dur?: number;
  out?: number; // frame the exit starts (optional)
  outDur?: number;
  from?: "below" | "above";
  e?: Ease;
  children: React.ReactNode;
  style?: React.CSSProperties;
  blur?: number; // max motion blur px
};

/** A line rises out of a mask (its own box), with motion blur while moving; exits upward. */
export const RevealLine: React.FC<RevealProps> = ({ at, dur = 26, out, outDur = 16, from = "below", e = ease.outExpo, children, style, blur = 14 }) => {
  const f = useStoryFrame();
  const p = e(inv(at, at + dur, f));
  const q = out !== undefined ? ease.in(inv(out, out + outDur, f)) : 0;
  const dir = from === "below" ? 1 : -1;
  const y = (1 - p) * 105 * dir - q * 105;
  const v = Math.abs(e(inv(at, at + dur, f + 1)) - e(inv(at, at + dur, f))) * 100 + (out !== undefined ? Math.abs(ease.in(inv(out, out + outDur, f + 1)) - q) * 100 : 0);
  if (f < at - 1 || q >= 1) return null;
  return (
    <div style={{ overflow: "hidden", padding: "0.12em 0.1em", margin: "-0.12em -0.1em", ...style }}>
      <MotionBlur by={Math.min(blur, v * 0.9)}>
        <div style={{ transform: `translateY(${y}%)`, opacity: clamp(p * 1.6) * (1 - q) }}>{children}</div>
      </MotionBlur>
    </div>
  );
};

/** Latin text with per-letter stagger (rise + de-blur + fade). Never use for Devanagari (conjuncts must stay shaped). */
export const Letters: React.FC<{
  text: string;
  at: number;
  stagger?: number;
  dur?: number;
  style?: React.CSSProperties;
  letterStyle?: (i: number) => React.CSSProperties;
  rise?: number;
}> = ({ text, at, stagger = 1.6, dur = 22, style, letterStyle, rise = 0.45 }) => {
  const f = useStoryFrame();
  return (
    <span style={{ display: "inline-block", whiteSpace: "pre", ...style }}>
      {[...text].map((ch, i) => {
        const p = ease.out(inv(at + i * stagger, at + i * stagger + dur, f));
        return (
          <span
            key={i}
            style={{
              display: "inline-block",
              transform: `translateY(${(1 - p) * rise}em)`,
              opacity: p,
              filter: p < 0.98 ? `blur(${(1 - p) * 10}px)` : undefined,
              ...(letterStyle ? letterStyle(i) : {}),
            }}
          >
            {ch === " " ? " " : ch}
          </span>
        );
      })}
    </span>
  );
};

/** Small tracked caps label that tracks in (letter-spacing closes) while fading up. */
export const Label: React.FC<{ text: string; at: number; color?: string; size?: number; track?: number; style?: React.CSSProperties; dur?: number; weight?: number; font?: string }> = ({
  text, at, color = COLORS.gold, size = 26, track = 0.42, style, dur = 34, weight = 600, font = FONTS.sans,
}) => {
  const f = useStoryFrame();
  const p = ease.out(inv(at, at + dur, f));
  return (
    <div
      style={{
        fontFamily: font, fontWeight: weight, fontSize: size, color, letterSpacing: `${lerp(track + 0.35, track, p)}em`,
        opacity: p, textTransform: "uppercase", whiteSpace: "nowrap", filter: p < 0.98 ? `blur(${(1 - p) * 6}px)` : undefined, ...style,
      }}
    >
      {text}
    </div>
  );
};

/** Gradient fill for headline words (gold, or violet-to-orange energy). */
export const gradText = (kind: "gold" | "energy" | "white"): React.CSSProperties => {
  const g =
    kind === "gold"
      ? `linear-gradient(180deg, #FFF4DA 0%, ${COLORS.gold} 38%, #E9B77A 62%, #FFE9C4 100%)`
      : kind === "energy"
        ? `linear-gradient(95deg, ${COLORS.violet} 0%, #B65CFF 40%, ${COLORS.orange} 100%)`
        : `linear-gradient(180deg, #FFFFFF 0%, ${COLORS.white} 55%, #D9D0F2 100%)`;
  return { backgroundImage: g, WebkitBackgroundClip: "text", backgroundClip: "text", color: "transparent" };
};
